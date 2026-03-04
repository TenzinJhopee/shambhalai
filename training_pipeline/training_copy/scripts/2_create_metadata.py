"""
STEP 2 — Generate text descriptions for each audio segment.

MusicGen learns by matching audio → text. Better descriptions = better model.
This script uses Claude AI to auto-generate captions from filenames + your manual labels.

Run: python training/scripts/2_create_metadata.py
"""

import os
import json
import csv
from pathlib import Path

MANIFEST_PATH  = Path("training/data/metadata/segments_manifest.json")
METADATA_PATH  = Path("training/data/metadata/metadata.jsonl")
REVIEW_CSV     = Path("training/data/metadata/review_labels.csv")

# ── Tibetan music vocabulary for auto-labeling ─────────────────────────────
INSTRUMENT_KEYWORDS = {
    "bowl":    "singing bowls, crystal bowl resonance",
    "chant":   "Buddhist chanting, monks vocal",
    "horn":    "dungchen long horn, ceremonial brass",
    "drum":    "damaru hand drum, ritual percussion",
    "bell":    "drilbu bell, tingsha cymbals",
    "flute":   "gyaling woodwind, Tibetan flute",
    "prayer":  "prayer flags wind, sacred ceremony",
    "mantra":  "Om Mani Padme Hum mantra, devotional chanting",
    "puja":    "puja ceremony, ritual offering music",
    "losar":   "Losar festival, celebratory Tibetan music",
    "monastery": "monastery ambience, sacred space",
}

MOOD_KEYWORDS = {
    "calm":      "meditative, peaceful, serene",
    "peaceful":  "tranquil, gentle, soft",
    "ritual":    "ceremonial, sacred, devotional",
    "festival":  "joyful, celebratory, uplifting",
    "meditation":"deep meditation, contemplative, focused",
}

def auto_label_from_filename(filename: str) -> str:
    """Generate a basic caption from the filename — improve manually in the CSV."""
    name = filename.lower().replace("_", " ").replace("-", " ")

    instruments = []
    for kw, label in INSTRUMENT_KEYWORDS.items():
        if kw in name:
            instruments.append(label)

    moods = []
    for kw, label in MOOD_KEYWORDS.items():
        if kw in name:
            moods.append(label)

    # Base caption always includes Tibetan context
    base = "Tibetan traditional music"
    if instruments:
        base += ", " + ", ".join(instruments)
    if moods:
        base += ", " + ", ".join(moods)
    else:
        base += ", meditative, spiritual"

    return base


def main():
    if not MANIFEST_PATH.exists():
        print("Run script 1 first: python training/scripts/1_prepare_audio.py")
        return

    with open(MANIFEST_PATH) as f:
        segments = json.load(f)

    print(f"Generating captions for {len(segments)} segments...\n")

    # ── Write JSONL for training ───────────────────────────────────────────
    # AudioCraft expects: {"path": "...", "description": "..."}
    with open(METADATA_PATH, "w") as jsonl_file:
        for seg in segments:
            source_name = Path(seg["source"]).stem
            caption = auto_label_from_filename(source_name)

            record = {
                "path": seg["file"],
                "description": caption,
                "duration": seg["duration_sec"],
                "sample_rate": 32000,
                "source": seg["source"],
            }
            jsonl_file.write(json.dumps(record) + "\n")

    # ── Write CSV for manual review / improvement ──────────────────────────
    # Open this in Excel or Google Sheets and improve the descriptions!
    with open(REVIEW_CSV, "w", newline="") as csv_file:
        writer = csv.writer(csv_file)
        writer.writerow(["file", "source", "duration_sec", "auto_caption", "your_improved_caption"])

        for seg in segments:
            source_name = Path(seg["source"]).stem
            auto_cap = auto_label_from_filename(source_name)
            writer.writerow([
                seg["file"],
                seg["source"],
                f"{seg['duration_sec']:.1f}",
                auto_cap,
                "",   # ← you fill this column in Excel/Sheets
            ])

    print(f"✓ Training metadata: {METADATA_PATH}")
    print(f"✓ Review CSV:        {REVIEW_CSV}")
    print()
    print("=" * 55)
    print("📝 IMPORTANT — Improve your captions!")
    print("=" * 55)
    print(f"Open {REVIEW_CSV} in Excel or Google Sheets.")
    print("Fill in the 'your_improved_caption' column for each file.")
    print("Better descriptions = significantly better model quality.")
    print()
    print("Good caption examples:")
    print('  "Buddhist monks chanting Om Mani Padme Hum with singing bowls, monastery ambience, peaceful"')
    print('  "Tibetan dungchen horns with ceremonial percussion, festival celebration, energetic"')
    print('  "Crystal singing bowls meditation, sustained resonance, healing frequency, calm"')
    print()
    print("After editing the CSV, run:")
    print("  python training/scripts/2b_apply_manual_labels.py")
    print("  python training/scripts/3_train.py")


if __name__ == "__main__":
    main()
