"""
STEP 4 — Evaluate your fine-tuned model against the base model.

Tests:
  1. Generate samples from both models with the same prompts
  2. Compute FAD score (Fréchet Audio Distance) — lower is better
  3. Save side-by-side audio files for human listening test

Run: python training/scripts/4_evaluate.py
"""

import os
import torch
import json
import logging
from pathlib import Path

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
logger = logging.getLogger(__name__)

FINETUNED_PATH = Path("training/finetuned_model")
OUTPUT_DIR     = Path("training/evaluation/samples")
DEVICE         = "cuda" if torch.cuda.is_available() else "cpu"

# ── Test prompts — cover the range of Tibetan music styles ─────────────────
TEST_PROMPTS = [
    "Buddhist monks chanting Om Mani Padme Hum with singing bowls, monastery, peaceful",
    "Tibetan dungchen long horns ceremonial ritual, sacred, powerful",
    "Crystal singing bowls meditation, healing frequency, sustained resonance, calm",
    "Tibetan festival celebration music with drums and cymbals, joyful, energetic",
    "High Himalayan mountain wind, prayer flags, ambient, meditative",
    "Damaru hand drum shamanic ritual, spiritual, trance-like",
    "Gyaling woodwind melody, traditional Tibetan folk, beautiful",
    "Monastery morning puja ceremony, bells and chanting, devotional",
]


def generate_samples(model, prompts: list, label: str, output_dir: Path):
    """Generate one audio file per prompt and save to disk."""
    from audiocraft.data.audio import audio_write

    output_dir.mkdir(parents=True, exist_ok=True)
    paths = []

    model.set_generation_params(use_sampling=True, top_k=250, duration=10)

    for i, prompt in enumerate(prompts):
        logger.info("[%s] Generating %d/%d: %s", label, i + 1, len(prompts), prompt[:50])
        wav = model.generate([prompt])

        out_path = output_dir / f"{label}_prompt_{i+1:02d}"
        audio_write(str(out_path), wav[0].cpu(), model.sample_rate, strategy="loudness")
        paths.append(str(out_path) + ".wav")
        logger.info("  Saved: %s.wav", out_path)

    return paths


def compute_fad(real_dir: str, generated_dir: str) -> float:
    """
    Compute Fréchet Audio Distance.
    Lower FAD = generated audio is more similar to real Tibetan music.

    Requires: pip install frechet-audio-distance
    """
    try:
        from frechet_audio_distance import FrechetAudioDistance
        fad = FrechetAudioDistance(verbose=True)
        score = fad.score(real_dir, generated_dir)
        return score
    except ImportError:
        logger.warning("frechet-audio-distance not installed — skipping FAD score")
        logger.warning("Install with: pip install frechet-audio-distance")
        return -1.0


def human_eval_report(base_paths: list, ft_paths: list):
    """Print a listening guide for human evaluation."""
    report = {
        "instructions": (
            "Listen to each pair (base vs fine-tuned) and rate 1-5 on:\n"
            "  - Tibetan authenticity\n"
            "  - Audio quality\n"
            "  - Prompt relevance"
        ),
        "pairs": []
    }

    for i, (base, ft) in enumerate(zip(base_paths, ft_paths)):
        report["pairs"].append({
            "prompt": TEST_PROMPTS[i],
            "base_model": base,
            "finetuned_model": ft,
        })

    report_path = Path("training/evaluation/listening_test.json")
    report_path.parent.mkdir(parents=True, exist_ok=True)
    with open(report_path, "w") as f:
        json.dump(report, f, indent=2)

    logger.info("\n%s", "=" * 55)
    logger.info("LISTENING TEST GUIDE")
    logger.info("=" * 55)
    for i, pair in enumerate(report["pairs"]):
        logger.info("\nPrompt %d: %s", i + 1, pair["prompt"])
        logger.info("  Base model:      %s", pair["base_model"])
        logger.info("  Fine-tuned:      %s", pair["finetuned_model"])

    logger.info("\nFull report: %s", report_path)


def main():
    from audiocraft.models import MusicGen

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # ── Load base model ────────────────────────────────────────────────────
    logger.info("Loading base model: facebook/musicgen-small")
    base_model = MusicGen.get_pretrained("facebook/musicgen-small")
    base_model = base_model.to(DEVICE)

    # ── Load fine-tuned model ──────────────────────────────────────────────
    logger.info("Loading fine-tuned model: %s", FINETUNED_PATH)
    ft_model = MusicGen.get_pretrained(str(FINETUNED_PATH))
    ft_model = ft_model.to(DEVICE)

    # ── Generate samples from both ─────────────────────────────────────────
    base_paths = generate_samples(
        base_model, TEST_PROMPTS, "base",
        OUTPUT_DIR / "base_model"
    )
    ft_paths = generate_samples(
        ft_model, TEST_PROMPTS, "finetuned",
        OUTPUT_DIR / "finetuned"
    )

    # ── FAD score ──────────────────────────────────────────────────────────
    logger.info("\nComputing FAD score...")
    fad_base = compute_fad("training/data/audio/processed", str(OUTPUT_DIR / "base_model"))
    fad_ft   = compute_fad("training/data/audio/processed", str(OUTPUT_DIR / "finetuned"))

    logger.info("\n%s", "=" * 55)
    logger.info("RESULTS")
    logger.info("=" * 55)
    if fad_base >= 0:
        logger.info("FAD Score — Base model:      %.2f", fad_base)
        logger.info("FAD Score — Fine-tuned:      %.2f", fad_ft)
        improvement = ((fad_base - fad_ft) / fad_base) * 100
        if improvement > 0:
            logger.info("Improvement: %.1f%% better than base ✓", improvement)
        else:
            logger.info("Fine-tuned is %.1f%% worse — needs more training", abs(improvement))

    # ── Listening test guide ───────────────────────────────────────────────
    human_eval_report(base_paths, ft_paths)

    logger.info("\nAll samples saved to: %s", OUTPUT_DIR)


if __name__ == "__main__":
    main()
