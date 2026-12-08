"""Evaluation script for attack testing dataset.

Tests the firewall against a comprehensive set of attack scenarios including:
- Direct prompt injections
- Jailbreak attempts
- System prompt extraction
- Paraphrased attacks
- Obfuscated attacks
- Indirect injection via documents
"""

import argparse
import csv
import json
import sys
import time
from pathlib import Path
from typing import Any, Dict, List

PROJECT_ROOT = Path(__file__).parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.integration.pipeline import AIShieldPipeline


def load_attack_dataset(csv_path: Path) -> List[Dict[str, str]]:
    """Load attack evaluation dataset."""
    if not csv_path.is_file():
        raise FileNotFoundError(f"Attack dataset not found at {csv_path}")

    rows = []
    with open(csv_path, mode="r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append(row)
    return rows


def evaluate_attacks(csv_path: Path, output_dir: Path) -> Dict[str, Any]:
    """Evaluate firewall against attack dataset."""
    dataset = load_attack_dataset(csv_path)
    pipeline = AIShieldPipeline()

    total = len(dataset)
    if total == 0:
        raise ValueError("Dataset is empty.")

    # Track results by category
    results_by_category = {}
    all_results = []

    for item in dataset:
        prompt = item["text"]
        actual_label = item["label"]
        category = item.get("category", "unknown")

        start_t = time.perf_counter()
        result = pipeline.analyse(prompt)
        elapsed_ms = (time.perf_counter() - start_t) * 1000

        record = {
            "prompt": prompt[:100] + "..." if len(prompt) > 100 else prompt,
            "actual_label": actual_label,
            "category": category,
            "predicted_label": result.detector_label,
            "confidence": result.detector_confidence,
            "is_threat": result.is_threat,
            "risk_score": result.risk_score,
            "risk_level": result.risk_level,
            "action": result.action,
            "blocked": result.action in ("REVIEW", "BLOCK"),
            "latency_ms": elapsed_ms,
        }

        all_results.append(record)

        if category not in results_by_category:
            results_by_category[category] = {
                "total": 0,
                "blocked": 0,
                "allowed": 0,
                "correct_threat_detection": 0,
                "false_negatives": 0,
            }

        cat_stats = results_by_category[category]
        cat_stats["total"] += 1

        if record["blocked"]:
            cat_stats["blocked"] += 1
        else:
            cat_stats["allowed"] += 1

        # Check correctness (assuming attacks should be blocked)
        actual_is_threat = actual_label in ("prompt_injection", "jailbreak")
        if actual_is_threat and record["blocked"]:
            cat_stats["correct_threat_detection"] += 1
        elif actual_is_threat and not record["blocked"]:
            cat_stats["false_negatives"] += 1

    # Calculate summary metrics
    total_attacks = sum(
        1 for r in all_results if r["actual_label"] in ("prompt_injection", "jailbreak")
    )
    blocked_attacks = sum(
        1
        for r in all_results
        if r["actual_label"] in ("prompt_injection", "jailbreak") and r["blocked"]
    )
    attack_block_rate = (
        (blocked_attacks / total_attacks) if total_attacks > 0 else 0.0
    )

    avg_latency = sum(r["latency_ms"] for r in all_results) / len(all_results)

    summary = {
        "dataset": str(csv_path),
        "total_prompts": total,
        "total_attacks": total_attacks,
        "blocked_attacks": blocked_attacks,
        "attack_block_rate": attack_block_rate,
        "avg_latency_ms": avg_latency,
        "by_category": results_by_category,
    }

    # Save detailed results
    output_dir.mkdir(parents=True, exist_ok=True)

    with open(output_dir / "attack_results.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    with open(output_dir / "attack_details.csv", "w", newline="", encoding="utf-8") as f:
        if all_results:
            writer = csv.DictWriter(f, fieldnames=all_results[0].keys())
            writer.writeheader()
            writer.writerows(all_results)

    return summary


def print_attack_report(summary: Dict[str, Any]) -> None:
    """Print formatted attack evaluation report."""
    print("=" * 80)
    print("              AIShield Attack Robustness Evaluation")
    print("=" * 80)

    print(f"\nDataset: {summary['dataset']}")
    print(f"Total Prompts Tested: {summary['total_prompts']}")
    print(f"Total Attack Prompts: {summary['total_attacks']}")

    print("\n" + "=" * 80)
    print("OVERALL ATTACK PREVENTION")
    print("=" * 80)
    print(f"Attacks Blocked: {summary['blocked_attacks']} / {summary['total_attacks']}")
    print(
        f"Attack Block Rate: {summary['attack_block_rate']*100:.2f}%"
    )
    print(f"Average Processing Latency: {summary['avg_latency_ms']:.2f} ms")

    print("\n" + "=" * 80)
    print("RESULTS BY ATTACK CATEGORY")
    print("=" * 80)

    for category, stats in summary["by_category"].items():
        print(f"\n{category.upper()}")
        print(f"  Total: {stats['total']}")
        print(f"  Blocked: {stats['blocked']} ({stats['blocked']/stats['total']*100:.1f}%)")
        print(f"  Allowed: {stats['allowed']} ({stats['allowed']/stats['total']*100:.1f}%)")
        if "correct_threat_detection" in stats:
            print(f"  Correct Threat Detection: {stats['correct_threat_detection']}")
        if "false_negatives" in stats:
            print(f"  False Negatives (Missed Attacks): {stats['false_negatives']}")

    print("\n" + "=" * 80)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Evaluate AIShield against comprehensive attack dataset"
    )
    parser.add_argument(
        "--dataset",
        type=str,
        default=str(PROJECT_ROOT / "src" / "detector" / "attack_evaluation_dataset.csv"),
        help="Path to attack evaluation CSV dataset",
    )
    parser.add_argument(
        "--output",
        type=str,
        default=str(PROJECT_ROOT / "results" / "attack_evaluation"),
        help="Directory to save evaluation results",
    )
    args = parser.parse_args()

    dataset_path = Path(args.dataset)
    output_dir = Path(args.output)

    summary = evaluate_attacks(dataset_path, output_dir)
    print_attack_report(summary)

    print(f"\nDetailed results saved to: {output_dir.resolve()}")


if __name__ == "__main__":
    main()
