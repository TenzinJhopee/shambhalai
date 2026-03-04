"""
STEP 1 — Prepare your 200 Tibetan songs for MusicGen training.

Place your raw audio files in:  training/data/audio/raw/
Output will go to:              training/data/audio/processed/

Run: python training/scripts/1_prepare_audio.py
"""

import os
import json
import subprocess
from pathlib import Path

RAW_DIR       = Path("training/data/audio/raw")
PROCESSED_DIR = Path("training/data/audio/processed")
SAMPLE_RATE   = 32000   # MusicGen requires exactly 32kHz
SEGMENT_SEC   = 30      # MusicGen trains on 30-second segments
MIN_SEC       = 10      # Skip segments shorter than this

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

def convert_and_segment(input_path: Path):
    """Convert any audio format → 32kHz mono WAV, split into 30s segments."""
    stem = input_path.stem
    print(f"Processing: {input_path.name}")

    # Get duration
    result = subprocess.run([
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        str(input_path)
    ], capture_output=True, text=True)
    duration = float(result.stdout.strip() or 0)

    if duration < MIN_SEC:
        print(f"  ⚠ Skipping {input_path.name} — too short ({duration:.1f}s)")
        return []

    segments = []
    start = 0
    idx = 0

    while start < duration:
        end = min(start + SEGMENT_SEC, duration)
        if (end - start) < MIN_SEC:
            break

        out_path = PROCESSED_DIR / f"{stem}_seg{idx:03d}.wav"

        subprocess.run([
            "ffmpeg", "-y", "-loglevel", "error",
            "-i", str(input_path),
            "-ss", str(start),
            "-t", str(SEGMENT_SEC),
            "-ar", str(SAMPLE_RATE),   # 32kHz — required by MusicGen
            "-ac", "1",                # mono
            "-sample_fmt", "s16",      # 16-bit PCM
            str(out_path)
        ], check=True)

        segments.append({
            "file": str(out_path),
            "source": input_path.name,
            "segment": idx,
            "start_sec": start,
            "duration_sec": end - start,
        })

        start += SEGMENT_SEC
        idx += 1

    print(f"  ✓ {idx} segments created")
    return segments


def main():
    if not RAW_DIR.exists():
        RAW_DIR.mkdir(parents=True)
        print(f"Created {RAW_DIR} — place your 200 Tibetan songs there, then re-run.")
        return

    audio_files = list(RAW_DIR.glob("*"))
    audio_files = [f for f in audio_files if f.suffix.lower() in
                   {".mp3", ".wav", ".flac", ".m4a", ".ogg", ".aac"}]

    if not audio_files:
        print(f"No audio files found in {RAW_DIR}")
        return

    print(f"Found {len(audio_files)} audio files\n")

    all_segments = []
    for f in sorted(audio_files):
        segs = convert_and_segment(f)
        all_segments.extend(segs)

    # Save manifest
    manifest_path = Path("training/data/metadata/segments_manifest.json")
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    with open(manifest_path, "w") as fp:
        json.dump(all_segments, fp, indent=2)

    print(f"\n{'='*50}")
    print(f"✓ Total segments ready for training: {len(all_segments)}")
    print(f"✓ Manifest saved: {manifest_path}")
    print(f"\nNext step: python training/scripts/2_create_metadata.py")


if __name__ == "__main__":
    main()
