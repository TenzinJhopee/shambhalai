#!/usr/bin/env python3
"""
Tibetan Songs YouTube Downloader & MP3 Converter
=================================================
Downloads Tibetan songs from YouTube and saves them as MP3 files.

Requirements (install once):
    pip install yt-dlp
    # ffmpeg must also be installed:
    # macOS:   brew install ffmpeg
    # Ubuntu:  sudo apt install ffmpeg
    # Windows: https://ffmpeg.org/download.html

Usage:
    python tibetan_music_downloader.py
"""

import os
import sys
import subprocess

# ── CONFIG ────────────────────────────────────────────────────────────────────

OUTPUT_FOLDER = "Tibetan_Songs_MP3"   # folder where MP3s are saved

# List of Tibetan songs / playlists / search terms to download.
# You can mix:
#   • Direct YouTube video URLs
#   • YouTube playlist URLs
#   • "ytsearch5:tibetan songs"  → searches YT and takes first 5 results
SOURCES = [
    # ── Direct video examples ──────────────────────────────────────────────
    "https://www.youtube.com/watch?v=example1",   # ← replace with real URLs
    "https://www.youtube.com/watch?v=example2",

    # ── Playlist example ──────────────────────────────────────────────────
    # "https://www.youtube.com/playlist?list=PLxxxxxxxxxxxxxxxx",

    # ── Search & grab top N results ───────────────────────────────────────
    "ytsearch10:tibetan traditional songs",
    "ytsearch5:tibetan Buddhist chanting music",
    "ytsearch5:tibetan folk songs 2024",
]

AUDIO_QUALITY = "192"   # kbps  (e.g. "128", "192", "256", "320")

# ── HELPERS ───────────────────────────────────────────────────────────────────

def check_dependencies():
    """Make sure yt-dlp and ffmpeg are available."""
    missing = []
    for tool in ("yt-dlp", "ffmpeg"):
        result = subprocess.run(
            ["which", tool], capture_output=True, text=True
        )
        if result.returncode != 0:
            missing.append(tool)

    if missing:
        print("❌  Missing dependencies:", ", ".join(missing))
        print()
        print("Install them with:")
        if "yt-dlp" in missing:
            print("    pip install yt-dlp")
        if "ffmpeg" in missing:
            print("    macOS:  brew install ffmpeg")
            print("    Ubuntu: sudo apt install ffmpeg")
            print("    Win:    https://ffmpeg.org/download.html")
        sys.exit(1)

    print("✅  Dependencies OK  (yt-dlp + ffmpeg found)\n")


def build_yt_dlp_command(source: str, output_dir: str) -> list:
    """Return the yt-dlp shell command for one source."""
    output_template = os.path.join(output_dir, "%(title)s.%(ext)s")

    return [
        "yt-dlp",
        "--extract-audio",               # extract audio only
        "--audio-format", "mp3",         # convert to MP3
        "--audio-quality", AUDIO_QUALITY,# bitrate
        "--embed-thumbnail",             # embed album art (optional)
        "--add-metadata",                # embed title/artist metadata
        "--output", output_template,     # save path pattern
        "--no-playlist",                  # skip auto playlist expansion for single videos
        "--ignore-errors",               # skip unavailable videos instead of stopping
        "--progress",
        source,
    ]


def download(source: str, output_dir: str):
    print(f"{'─'*60}")
    print(f"📥  Source : {source}")
    print(f"{'─'*60}")

    cmd = build_yt_dlp_command(source, output_dir)
    result = subprocess.run(cmd)

    if result.returncode == 0:
        print(f"✅  Done\n")
    else:
        print(f"⚠️  Some errors occurred (exit code {result.returncode}) – continuing…\n")


# ── MAIN ──────────────────────────────────────────────────────────────────────

def main():
    print("=" * 60)
    print("  🎵  Tibetan Songs Downloader → MP3 Converter")
    print("=" * 60)
    print()

    check_dependencies()

    # Create output folder
    os.makedirs(OUTPUT_FOLDER, exist_ok=True)
    print(f"📁  Saving MP3s to : {os.path.abspath(OUTPUT_FOLDER)}\n")

    # Download each source
    total = len(SOURCES)
    for idx, source in enumerate(SOURCES, 1):
        print(f"[{idx}/{total}]", end="  ")
        download(source, OUTPUT_FOLDER)

    # Summary
    mp3_files = [f for f in os.listdir(OUTPUT_FOLDER) if f.endswith(".mp3")]
    print("=" * 60)
    print(f"🎉  Finished!  {len(mp3_files)} MP3 file(s) saved in '{OUTPUT_FOLDER}/'")
    print("=" * 60)
    if mp3_files:
        for f in sorted(mp3_files):
            size_mb = os.path.getsize(os.path.join(OUTPUT_FOLDER, f)) / (1024 * 1024)
            print(f"    🎵  {f}  ({size_mb:.1f} MB)")


if __name__ == "__main__":
    main()