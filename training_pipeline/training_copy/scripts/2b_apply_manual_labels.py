"""
STEP 2b — Apply your manually improved captions from the CSV back to metadata.jsonl

Run AFTER editing review_labels.csv:
  python training/scripts/2b_apply_manual_labels.py
"""

import json
import csv
from pathlib import Path

METADATA_PATH = Path("training/data/metadata/metadata.jsonl")
REVIEW_CSV    = Path("training/data/metadata/review_labels.csv")
OUTPUT_PATH   = Path("training/data/metadata/metadata_final.jsonl")


def main():
    # Load manual labels from CSV
    manual = {}
    with open(REVIEW_CSV, newline="") as f:
        for row in csv.DictReader(f):
            improved = row["your_improved_caption"].strip()
            if improved:
                manual[row["file"]] = improved

    print(f"Found {len(manual)} manually improved captions")

    updated = 0
    records = []

    with open(METADATA_PATH) as f:
        for line in f:
            rec = json.loads(line)
            if rec["path"] in manual:
                rec["description"] = manual[rec["path"]]
                updated += 1
            records.append(rec)

    with open(OUTPUT_PATH, "w") as f:
        for rec in records:
            f.write(json.dumps(rec) + "\n")

    print(f"✓ Updated {updated} / {len(records)} descriptions")
    print(f"✓ Final metadata: {OUTPUT_PATH}")
    print(f"\nNext: python training/scripts/3_train.py")


if __name__ == "__main__":
    main()
