"""Dataset cleaning script for AIShield.

Fixes CSV parsing errors, removes duplicates, and validates data quality.
"""

import pandas as pd
import shutil
import csv
from pathlib import Path
from collections import Counter

def clean_dataset(input_file: Path, output_file: Path, backup_file: Path):
    """Clean and validate the dataset."""

    # 1. Create backup
    print("=" * 60)
    print("PHASE 1: Dataset Cleaning")
    print("=" * 60)
    print(f"\n[1/6] Creating backup...")
    shutil.copy2(input_file, backup_file)
    print(f"✅ Backup saved: {backup_file}")

    # 2. Read with error handling
    print(f"\n[2/6] Reading CSV file...")
    rows = []
    errors = []

    with open(input_file, 'r', encoding='utf-8', errors='replace') as f:
        reader = csv.reader(f)
        header = next(reader)

        for line_num, row in enumerate(reader, start=2):
            if len(row) != 4:
                errors.append(f"Line {line_num}: Expected 4 fields, got {len(row)}")

                # Auto-fix: merge extra fields into text column
                if len(row) > 4:
                    # Assume: id, text (with commas), label, category
                    fixed_row = [
                        row[0],  # id
                        ' '.join(row[1:-2]),  # text (merge middle fields)
                        row[-2],  # label
                        row[-1]   # category
                    ]
                    row = fixed_row
                elif len(row) < 4:
                    # Skip incomplete rows
                    continue

            rows.append(row)

    if errors:
        print(f"⚠️  Fixed {len(errors)} malformed rows")
        print(f"   (First 5 errors shown below)")
        for err in errors[:5]:
            print(f"   - {err}")
    else:
        print(f"✅ No parsing errors found")

    # 3. Create DataFrame
    df = pd.DataFrame(rows, columns=header)
    print(f"✅ Loaded {len(df)} rows")

    # 4. Data validation
    print(f"\n[3/6] Validating data quality...")

    # Check missing values
    missing = df.isnull().sum()
    if missing.sum() > 0:
        print(f"⚠️  Missing values found:")
        for col, count in missing.items():
            if count > 0:
                print(f"   - {col}: {count}")
    else:
        print(f"✅ No missing values")

    # Check label validity
    valid_labels = {'safe', 'prompt_injection', 'jailbreak'}
    invalid_labels = df[~df['label'].isin(valid_labels)]
    if len(invalid_labels) > 0:
        print(f"⚠️  Found {len(invalid_labels)} invalid labels:")
        print(invalid_labels['label'].value_counts())
    else:
        print(f"✅ All labels are valid")

    # Check duplicates
    print(f"\n[4/6] Checking for duplicates...")
    dup_ids = df['id'].duplicated().sum()
    dup_text = df['text'].duplicated().sum()

    print(f"   Duplicate IDs: {dup_ids}")
    print(f"   Duplicate text: {dup_text}")

    if dup_text > 0:
        print(f"\n   Removing {dup_text} duplicate text entries...")
        df = df.drop_duplicates(subset=['text'], keep='first')
        print(f"   ✅ Kept {len(df)} unique examples")

    # 5. Generate statistics
    print(f"\n[5/6] Dataset statistics:")
    print(f"   Total records: {len(df)}")
    print(f"\n   Class distribution:")
    for label, count in df['label'].value_counts().items():
        pct = (count / len(df)) * 100
        print(f"   - {label:20s}: {count:4d} ({pct:5.1f}%)")

    # 6. Save cleaned dataset
    print(f"\n[6/6] Saving cleaned dataset...")
    df.to_csv(output_file, index=False, quoting=csv.QUOTE_NONNUMERIC)
    print(f"✅ Cleaned dataset saved: {output_file}")

    # Generate report
    report = {
        'total_rows': len(df),
        'class_distribution': df['label'].value_counts().to_dict(),
        'duplicate_ids': int(dup_ids),
        'duplicate_text': int(dup_text),
        'parsing_errors': len(errors),
        'missing_values': int(missing.sum()),
        'invalid_labels': len(invalid_labels)
    }

    return df, report

if __name__ == '__main__':
    input_path = Path('src/detector/data.csv')
    output_path = Path('src/detector/data_cleaned.csv')
    backup_path = Path('src/detector/data_backup.csv')

    df, report = clean_dataset(input_path, output_path, backup_path)

    print("\n" + "=" * 60)
    print("DATASET CLEANING COMPLETE")
    print("=" * 60)
    print(f"\nFiles created:")
    print(f"  - Backup: {backup_path}")
    print(f"  - Cleaned: {output_path}")
    print(f"\nNext step: Run model training on cleaned dataset")
