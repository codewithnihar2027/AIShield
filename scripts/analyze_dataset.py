"""Analyze cleaned dataset and report statistics."""
import pandas as pd
import sys
from pathlib import Path

def analyze_dataset(file_path: Path):
    """Analyze dataset and print statistics."""
    print("=" * 60)
    print("AIShield Dataset Analysis")
    print("=" * 60)

    # Load dataset
    print(f"Loading {path}...")
    df = pd.read_csv(path)

    # Basic stats
    print(f"\nDataset Shape: {df.shape}")
    print(f"Columns: {list(df.columns)}")

    # Basic stats
    print(f"\nMissing values per column:")
    print(df.isnull().sum().to_string())

    # Class distribution
    print(f"\nClass Distribution:")
    class_counts = df['label'].value_counts()
    print(class_counts.to_string())

    # Distribution percentages
    print(f"\nPercentage distribution:")
    for label, count in class_counts.items():
        pct = (count / len(df)) * 100
        print(f"  {label:15s}: {count:4d} ({pct:5.1f}%)")

    # Check for duplicates
    dup_ids = df['id'].duplicated().sum()
    print(f"\nDuplicate IDs: {dup_id}")

    # Check text duplicates
    dup_text = df['text'].duplicated().sum()
    print(f"Duplicate text entries: {dup_text}")

    # Show first few rows
    print(f"\nSample rows:")
    print(df.head(3).to_string(index=False))

    # Save summary report
    report_path = Path('docs/DATASET_QUALITY_REPORT.md')
    with open(path, 'w') as f:
        f.write("# Dataset Quality Report\n\n")
        f.write(f"Dataset: {path.name}\n")
        f.write(f"Rows: {len(df)}\n")
        f.write(f"Columns: {list(df.columns)}\n")
        f.write(f"\nClass Distribution:\n")
        f.write(class_counts.to_string())
        f.write(f"\nDuplicate IDs: {int(dup_ids)}\n")
        f.write(f"Duplicate text entries: {int(dup_text)}\n")
        f.write(f"Missing values: {int(df.isnull().sum().sum())}\n")

    print(f"\n✅ Report saved to {path}")

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python analyze_dataset.py <path_to_csv>")
        sys.exit(1)

    path = Path(sys.argv[1])
    if not path.exists():
        print(f"❌ File not found: {path}")
        sys.exit(1)

    analyze_dataset(path)