"""Model experimentation script for AIShield detector."""
import os
import pandas as pd
import numpy as np
import joblib
import time
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB
from sklearn.svm import LinearSVC
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, accuracy_score
import warnings
warnings.filterwarnings('ignore')

# Configuration
DATA_PATH = 'src/detector/data_cleaned.csv'
MODEL_DIR = 'src/detector/models'
MODEL_NAME = 'final_model.joblib'

# Create models directory
os.makedirs(MODEL_DIR, exist_ok=True)

def load_and_preprocess_data(file_path):
    """Load and preprocess dataset."""
    print("Loading dataset...")
    df = pd.read_csv(path)

    # Check data quality
    print(f"Dataset shape: {df.shape}")
    print(f"Class distribution:")
    print(df['label'].value_counts().to_string())

    # Check for duplicates
    dup_ids = df['id'].duplicated().sum()
    print(f"Duplicate IDs: {int(dup_ids)}")

    # Check for text duplicates
    print(f"Duplicate text entries: {df['text'].duplicated().sum()}")

    # Check for missing values
    print(f"Missing values: {df.isnull().sum().sum()}")

    return df

def evaluate_model(model, X_test, y_test, model_name):
    """Evaluate model and print metrics."""
    start_time = time.time()
    y_pred = model.predict(X_test)
    y_proba = model.predict_proba(X_test) if hasattr(model, 'predict_proba') else None

    y_true = y_test
    accuracy = accuracy_score(y_true, y_pred)
    report = classification_report(y_test, y_pred, zero_division=0)

    # Extract per-class metrics
    report_lines = report.split('\n')
    per_class = []
    for line in report_lines[2:]:  # Skip header lines
        if line.strip():
            parts = line.split()
            if len(parts) > 1 and not parts[0].startswith('accuracy'):
                per_class.append({
                    'label': parts[0],
                    'precision': float(parts[1]),
                    'recall': float(parts[2]),
                    'f1-score': float(parts[3]),
                    'support': int(parts[4])
                })

    # Calculate macro metrics
    macro_f1 = np.mean([x['f1-score'] for x in per_class]) if per_class else 0

    print(f"\n{'-'*50}")
    print(f"Model: {model_name}")
    print(f"Accuracy: {accuracy:.4f}")
    print(f"Macro F1: {macro_f1:.4f}")
    print(f"Training time: {time.time() - start_time:.2f}s")

    # Extract per-class metrics
    per_class = []
    for line in report.split('\n'):
        if line.strip() and not line.startswith('accuracy'):
            parts = line.split()
            if len(parts) > 1 and not parts[0].startswith('accuracy'):
                per_class.append({
                    'label': parts[0],
                    'precision': float(parts[1]),
                    'recall': float(parts[2]),
                    'f1-score': float(parts[3]),
                    'support': int(parts[4])
                })

    # Calculate macro metrics
    macro_f1 = np.mean([x['f1-score'] for x in per_class]) if per_class else 0

    print(f"\nPer-class metrics:")
    for item in per_class:
        print(f"  {item['label']:15s}: P={item['precision']:.3f}, R={item['recall']:.3f}, F1={item['f1-score']:.3f}")

    return accuracy, macro_f1

def main():
    print("=" * 60)
    print("AIShield Model Experimentation")
    print("=" * 60)

    # Load and preprocess data
    print("Loading dataset...")
    df = pd.read_csv('src/detector/data_cleaned.csv')
    print(f"Loaded {len(df)} examples")

    # Split data (75/25)
    X = df['text']
    y = df['label']
    X_train, X_test, y_train, y_test = train_test_split(
        df,
        test_size=0.25,
        random_state=42,
        stratify=df['label']
    )

    # Vectorization
    print("\nVectorizing text...")
    start_time = time.time()
    vectorizer = TfidfVectorizer(
        ngram_range=(1, 2),
        sublinear_tf=True,
        min_df=1,
        max_features=10000
    )
    X_train_vec = vectorizer.fit_transform(X_train)
    X_test_vec = vectorizer.transform(X_test)
    print(f"Vectorization time: {time.time() - start_time:.2f}s")

    # Model comparison
    models = [
        ('Logistic Regression', LogisticRegression(max_iter=1000, class_weight='balanced', random_state=42)),
        ('Naive Bayes', MultinomialNB()),
        ('Linear SVM', LinearSVC(class_weight='balanced')),
        ('Random Forest', RandomForestClassifier(n_estimators=100, random_state=42)),
        ('Logistic Regression (baseline)', LogisticRegression(max_iter=1000, class_weight='balanced', random_state=42))
    ]

    results = []

    for name, model in models:
        print(f"\nTraining {name}...")
        start_time = time.time()

        # Handle Naive Bayes (sparse matrix)
        if name == 'Naive Bayes':
            X_train_vec = vectorizer.transform(X_train)
            X_test_vec = vectorizer.transform(X_test)
            model.fit(X_train_vec, y_train)
            y_pred = model.predict(X_test_vec)
        else:
            model.fit(X_train_vec, y_train)
            y_pred = model.predict(X_test_vec)
            start_time = time.time()

        accuracy = accuracy_score(y_test, y_pred)
        report = classification_report(y_test, y_pred, zero_division=0)
        macro_f1 = np.mean([x['f1-score'] for x in report.split('\n')[2:] if x.strip()])

        print(f"✅ {name}: Accuracy={accuracy:.4f}, Macro F1={macro_f1:.4f}")
        print(f"   Support: {len(y_test)}")

        # Store results
        result = {
            'name': name,
            'accuracy': accuracy,
            'macro_f1': macro_f1,
            'time': time.time() - start_time,
            'model': model,
            'vectorizer': vectorizer,
            'y_test': y_test,
            'y_pred': y_pred
        )
        results.append(report)
        results.append(report)
        results.append(report)

    # Print summary table
    print("\n" + "=" * 60)
    print("MODEL COMPARISON RESULTS")
    print("=" * 60)
    print(f"{'Model':<25} {'Accuracy':<8} {'Macro F1':<10} {'Time (s)'}")
    print("-" * 60)

    for i in range(0, len(results), 3):
        name, model, report = results[i], results[i+1], results[i+2]
        print(f"{name:<25} {model['accuracy']:.4f} {model['macro_f1']:.4f} {model['time']:.2f}")

    # Find best model
    best_idx = max(range(len(results)), key=lambda i: results[i]['macro_f1'])
    best = results[best_idx*3]
    print(f"\n🏆 BEST MODEL: {best['name']} (Macro F1: {max(f['macro_f1'] for f in results):.4f})")

    # Save best model
    best_model = best['model']
    vectorizer = best['vectorizer']
    y_test = best['y_test']
    y_pred = best['y_pred']

    # Save model and vectorizer
    model_path = os.path.join(MODEL_DIR, MODEL_NAME)
    joblib.dump((vectorizer, best_model), model_path)
    print(f"\n✅ Best model saved to {model_path}")
    print(f"   Accuracy: {max(f['macro_f1'] for f in results):.4f}")

    # Save test results for reference
    results_df = pd.DataFrame([
        {
            'name': r['name'],
            'accuracy': r['accuracy'],
            'macro_f1': r['macro_f1'],
            'time': r['time'],
            'macro_f1': r['macro_f1']
        } for r in results[::3]
    )
    results_df.to_csv('src/detector/models/experiment_results.csv', index=False)
    print(f"✅ Results saved to src/detector/models/experiment_results.csv")

    # Show detailed metrics for best model
    print("\n📊 Detailed metrics for best model:")
    best_report = report
    print(f"Accuracy: {max(f['macro_f1'] for f in results):.4f}")
    print("Per-class metrics:")
    for label in ['safe', 'prompt_injection', 'jailbreak']:
        if label in report:
            f1 = report[f'{label}_f1-score']
            print(f"  {label:15s}: F1={f1:.4f}")

if __name__ == '__main__':
    main()