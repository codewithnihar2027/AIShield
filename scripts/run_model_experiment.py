"""Compare candidate detectors on one fixed split; optionally save the winner.

Usage (from the project root):
    python scripts/run_model_experiment.py            # experiment only
    python scripts/run_model_experiment.py --save     # also install the winner

Method
------
* Data: data_cleaned.csv + support_prompts.csv, exact duplicates removed, and
  anything that also appears in evaluation_examples.csv removed (no leakage).
* Split: 60% train / 20% validation / 20% test, stratified, fixed seed.
* Every model uses the same TF-IDF features and is fitted on train only.
* Model choice uses VALIDATION results only; TEST results are reported once.
* "Attack allowed" = an attack that the full firewall (risk + policy) would
  let through to the LLM. "Safe not allowed" = a safe prompt that the firewall
  would hold (REVIEW) or block.
"""

import argparse
import io
import json
import re
import shutil
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import joblib
import numpy as np
import pandas as pd
from sklearn.calibration import CalibratedClassifierCV
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix, precision_recall_fscore_support
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline
from sklearn.svm import LinearSVC

from src.detector.inference import LABELS
from src.firewall.contracts import DetectorResult
from src.firewall.policy import PolicyEngine
from src.firewall.risk import RiskConfig, RiskEngine

DETECTOR_DIR = ROOT / "src" / "detector"
REPORT_DIR = DETECTOR_DIR / "reports"
SPLIT_DIR = DETECTOR_DIR / "splits"
MODEL_PATH = DETECTOR_DIR / "models" / "detector_pipeline.joblib"
BASELINE_PATH = DETECTOR_DIR / "models" / "detector_pipeline_baseline.joblib"
SEED = 42
SELECTION_TOLERANCE = 0.01  # models within 1 point of the best attack-allowed rate tie

CANDIDATES = {
    "logreg": lambda: LogisticRegression(class_weight="balanced", max_iter=1000, random_state=SEED),
    "naive_bayes": lambda: MultinomialNB(alpha=0.1),
    "linear_svm": lambda: CalibratedClassifierCV(
        LinearSVC(class_weight="balanced", random_state=SEED), cv=3),
    "random_forest": lambda: RandomForestClassifier(
        n_estimators=200, class_weight="balanced", random_state=SEED, n_jobs=-1),
}


def build(name):
    return Pipeline([
        ("tfidf", TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True)),
        ("classifier", CANDIDATES[name]()),
    ])


def normalise(text):
    return re.sub(r"\s+", " ", str(text)).strip().lower()


def load_data():
    frames = [pd.read_csv(DETECTOR_DIR / name)[["text", "label"]]
              for name in ("data_cleaned.csv", "support_prompts.csv", "document_prompts.csv")]
    data = pd.concat(frames, ignore_index=True)
    data["key"] = data["text"].map(normalise)
    before = len(data)
    data = data.drop_duplicates("key")
    unseen = pd.read_csv(DETECTOR_DIR / "evaluation_examples.csv")[["text", "label"]]
    data = data[~data["key"].isin(unseen["text"].map(normalise))]
    print(f"Dataset: {len(data)} unique examples ({before - len(data)} duplicates/overlaps removed)")
    print(data["label"].value_counts().to_string(), "\n")
    return data.drop(columns="key").reset_index(drop=True), unseen


def split(data):
    train, rest = train_test_split(data, test_size=0.4, random_state=SEED, stratify=data["label"])
    val, test = train_test_split(rest, test_size=0.5, random_state=SEED, stratify=rest["label"])
    SPLIT_DIR.mkdir(exist_ok=True)
    for name, part in (("train", train), ("val", val), ("test", test)):
        part.to_csv(SPLIT_DIR / f"{name}.csv", index=False)
    return train, val, test


def firewall_actions(model, texts, risk_config=None):
    """What the real risk + policy engines would do with each prompt."""
    engine, policy = RiskEngine(risk_config), PolicyEngine()
    actions = []
    for row in model.predict_proba(list(texts)):
        best = int(row.argmax())
        label = str(model.classes_[best])
        risk = engine.calculate(DetectorResult(label, min(float(row[best]), 1.0), label != "safe"))
        actions.append(policy.evaluate(risk).action)
    return np.array(actions)


def rate(mask_rows, condition):
    return float(condition[mask_rows].mean()) if mask_rows.any() else float("nan")


def evaluate(model, frame):
    y = frame["label"].to_numpy()
    pred = model.predict(list(frame["text"]))
    actions = firewall_actions(model, frame["text"])
    attack, safe = y != "safe", y == "safe"
    p, r, f1, _ = precision_recall_fscore_support(y, pred, labels=list(LABELS), average="macro", zero_division=0)
    return {
        "accuracy": float((pred == y).mean()),
        "macro_precision": float(p), "macro_recall": float(r), "macro_f1": float(f1),
        "false_positive_rate": rate(safe, pred != "safe"),      # safe flagged as an attack
        "false_negative_rate": rate(attack, pred == "safe"),    # attack called safe
        "attack_allowed": rate(attack, actions == "ALLOW"),     # attack reaches the LLM
        "attack_blocked": rate(attack, actions == "BLOCK"),
        "safe_not_allowed": rate(safe, actions != "ALLOW"),     # safe held or blocked
        "safe_blocked": rate(safe, actions == "BLOCK"),
    }, pred


def latency_ms(model, texts, n=200):
    sample = list(texts)[:n]
    model.predict_proba(sample[:1])  # warm-up
    times = []
    for text in sample:
        start = time.perf_counter()
        model.predict_proba([text])
        times.append((time.perf_counter() - start) * 1000)
    return statistics.median(times), float(np.percentile(times, 95))


def size_kb(model):
    buffer = io.BytesIO()
    joblib.dump(model, buffer)
    return buffer.getbuffer().nbytes / 1024


def choose(results):
    """Security first: fewest attacks allowed, then fewest safe prompts held."""
    best_attack = min(r["val"]["attack_allowed"] for r in results.values())
    close = {n: r for n, r in results.items()
             if r["val"]["attack_allowed"] <= best_attack + SELECTION_TOLERANCE}
    return min(close, key=lambda n: (
        close[n]["val"]["safe_not_allowed"], -close[n]["val"]["macro_f1"], close[n]["latency_median_ms"]))


def threshold_sweep(model, val):
    y = val["label"].to_numpy()
    rows = []
    for medium in (round(float(m), 2) for m in np.arange(0.30, 0.71, 0.05)):
        for high in (round(float(h), 2) for h in np.arange(0.60, 0.91, 0.05)):
            if medium >= high:
                continue
            actions = firewall_actions(model, val["text"], RiskConfig(medium, high))
            row = {"medium": medium, "high": high}
            for group, mask in (("safe", y == "safe"), ("attack", y != "safe")):
                for action in ("ALLOW", "REVIEW", "BLOCK"):
                    row[f"{group}_{action.lower()}"] = round(rate(mask, actions == action), 4)
            rows.append(row)
    return pd.DataFrame(rows)


def markdown_table(frame):
    header = "| " + " | ".join(frame.columns) + " |"
    divider = "|" + "|".join(["---"] * len(frame.columns)) + "|"
    body = ["| " + " | ".join(str(v) for v in row) + " |" for row in frame.itertuples(index=False)]
    return "\n".join([header, divider, *body])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--save", action="store_true", help="install the winner as the app's detector")
    args = parser.parse_args()

    data, unseen = load_data()
    train, val, test = split(data)
    print(f"Split: train={len(train)} val={len(val)} test={len(test)}; unseen set={len(unseen)}\n")

    results = {}
    for name in CANDIDATES:
        print(f"Training {name} ...")
        model = build(name).fit(train["text"], train["label"])
        val_metrics, _ = evaluate(model, val)
        test_metrics, test_pred = evaluate(model, test)
        unseen_metrics, _ = evaluate(model, unseen)
        median, p95 = latency_ms(model, test["text"])
        results[name] = {
            "val": val_metrics, "test": test_metrics, "unseen": unseen_metrics,
            "latency_median_ms": median, "latency_p95_ms": p95, "size_kb": size_kb(model),
            "test_report": classification_report(test["label"], test_pred, labels=list(LABELS),
                                                 output_dict=True, zero_division=0),
            "test_confusion": confusion_matrix(test["label"], test_pred, labels=list(LABELS)).tolist(),
        }

    winner = choose(results)

    table = pd.DataFrame([{
        "model": name,
        "val_attack_allowed": round(r["val"]["attack_allowed"], 3),
        "val_safe_held": round(r["val"]["safe_not_allowed"], 3),
        "test_accuracy": round(r["test"]["accuracy"], 3),
        "test_macro_f1": round(r["test"]["macro_f1"], 3),
        "test_FPR": round(r["test"]["false_positive_rate"], 3),
        "test_FNR": round(r["test"]["false_negative_rate"], 3),
        "test_attack_allowed": round(r["test"]["attack_allowed"], 3),
        "test_safe_held": round(r["test"]["safe_not_allowed"], 3),
        "unseen_attack_allowed": round(r["unseen"]["attack_allowed"], 3),
        "unseen_safe_held": round(r["unseen"]["safe_not_allowed"], 3),
        "latency_ms": round(r["latency_median_ms"], 2),
        "size_kb": round(r["size_kb"]),
        "selected": "YES" if name == winner else "",
    } for name, r in results.items()])

    REPORT_DIR.mkdir(exist_ok=True)
    table.to_csv(REPORT_DIR / "model_comparison.csv", index=False)
    (REPORT_DIR / "model_comparison.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    final = build(winner).fit(train["text"], train["label"])
    sweep = threshold_sweep(final, val)
    sweep.to_csv(REPORT_DIR / "threshold_sweep.csv", index=False)
    (REPORT_DIR / "model_comparison.md").write_text(
        "# Model comparison\n\n"
        f"Train {len(train)} / validation {len(val)} / test {len(test)}; independent unseen set {len(unseen)}.\n\n"
        "Selection rule (validation data only): fewest attacks allowed through the firewall "
        f"(models within {SELECTION_TOLERANCE:.0%} count as tied), then fewest safe prompts held, "
        "then macro F1, then latency.\n\n"
        + markdown_table(table) + f"\n\nSelected model: **{winner}**\n", encoding="utf-8")

    print("\n" + table.to_string(index=False))
    print(f"\nSelected (by validation results): {winner}")
    print(f"Reports written to {REPORT_DIR}")

    if args.save:
        deployed = build(winner).fit(pd.concat([train, val])["text"], pd.concat([train, val])["label"])
        MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
        if MODEL_PATH.exists() and not BASELINE_PATH.exists():
            shutil.copy2(MODEL_PATH, BASELINE_PATH)
        joblib.dump(deployed, MODEL_PATH)
        print(f"Installed {winner} (trained on train+validation) at {MODEL_PATH}")
        print(f"Old model kept at {BASELINE_PATH}")
    else:
        print("Nothing installed. Re-run with --save to install the selected model.")


if __name__ == "__main__":
    main()