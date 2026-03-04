"""
STEP 3 — Fine-tune MusicGen on your Tibetan dataset.

Requirements:
  - GPU with 16GB+ VRAM (NVIDIA A100/V100 recommended — Azure NC series)
  - audiocraft installed
  - 200 processed audio segments in training/data/audio/processed/

Run: python training/scripts/3_train.py
"""

import os
import json
import torch
import logging
from pathlib import Path
from torch.utils.data import Dataset, DataLoader
from torch.optim import AdamW
from torch.optim.lr_scheduler import CosineAnnealingLR

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)

# ── Config ─────────────────────────────────────────────────────────────────
CONFIG = {
    "base_model":       "facebook/musicgen-small",   # start with small, upgrade later
    "metadata_path":    "training/data/metadata/metadata_final.jsonl",
    "checkpoint_dir":   "training/checkpoints",
    "output_model_dir": "training/finetuned_model",
    "epochs":           30,
    "batch_size":       4,     # reduce to 2 if OOM
    "learning_rate":    1e-5,  # low LR for fine-tuning
    "max_duration":     30,    # seconds
    "save_every":       5,     # save checkpoint every N epochs
    "sample_rate":      32000,
    "device":           "cuda" if torch.cuda.is_available() else "cpu",
}


class TibetanMusicDataset(Dataset):
    """Dataset of (audio_tensor, text_description) pairs."""

    def __init__(self, metadata_path: str, sample_rate: int, max_duration: int):
        import soundfile as sf

        self.sample_rate  = sample_rate
        self.max_samples  = sample_rate * max_duration
        self.records      = []

        with open(metadata_path) as f:
            for line in f:
                rec = json.loads(line.strip())
                if Path(rec["path"]).exists():
                    self.records.append(rec)
                else:
                    logger.warning("Missing file: %s", rec["path"])

        logger.info("Dataset: %d valid segments", len(self.records))

    def __len__(self):
        return len(self.records)

    def __getitem__(self, idx):
        import soundfile as sf
        import numpy as np

        rec = self.records[idx]
        audio, sr = sf.read(rec["path"], dtype="float32")

        # Ensure mono
        if audio.ndim > 1:
            audio = audio.mean(axis=1)

        # Pad or trim to max_samples
        if len(audio) < self.max_samples:
            audio = np.pad(audio, (0, self.max_samples - len(audio)))
        else:
            audio = audio[:self.max_samples]

        return {
            "audio":       torch.tensor(audio, dtype=torch.float32),
            "description": rec["description"],
        }


def train():
    logger.info("Device: %s", CONFIG["device"])
    logger.info("Loading base model: %s", CONFIG["base_model"])

    from audiocraft.models import MusicGen
    from audiocraft.modules.conditioners import ClassifierFreeGuidanceDropout

    model = MusicGen.get_pretrained(CONFIG["base_model"])
    model = model.to(CONFIG["device"])

    # ── Freeze encoder, only train the language model ──────────────────────
    # This is the standard approach for fine-tuning with limited data
    for name, param in model.named_parameters():
        if "lm" in name:
            param.requires_grad = True   # train the language model
        else:
            param.requires_grad = False  # freeze audio encoder

    trainable = sum(p.numel() for p in model.parameters() if p.requires_grad)
    total     = sum(p.numel() for p in model.parameters())
    logger.info("Trainable params: %s / %s (%.1f%%)",
                f"{trainable:,}", f"{total:,}", 100 * trainable / total)

    # ── Dataset ────────────────────────────────────────────────────────────
    dataset = TibetanMusicDataset(
        CONFIG["metadata_path"],
        CONFIG["sample_rate"],
        CONFIG["max_duration"],
    )
    loader = DataLoader(dataset, batch_size=CONFIG["batch_size"],
                        shuffle=True, num_workers=2, pin_memory=True)

    # ── Optimizer ──────────────────────────────────────────────────────────
    optimizer = AdamW(
        [p for p in model.parameters() if p.requires_grad],
        lr=CONFIG["learning_rate"],
        weight_decay=0.01,
    )
    scheduler = CosineAnnealingLR(optimizer, T_max=CONFIG["epochs"])

    # ── Training loop ──────────────────────────────────────────────────────
    Path(CONFIG["checkpoint_dir"]).mkdir(parents=True, exist_ok=True)
    best_loss = float("inf")

    for epoch in range(1, CONFIG["epochs"] + 1):
        model.train()
        epoch_loss = 0.0

        for batch_idx, batch in enumerate(loader):
            audio       = batch["audio"].to(CONFIG["device"])
            descriptions = batch["description"]

            optimizer.zero_grad()

            # Encode audio to tokens
            with torch.no_grad():
                audio_tokens, _ = model.compression_model.encode(
                    audio.unsqueeze(1)  # add channel dim
                )

            # Get text conditioning
            attributes, _ = model.lm.prepare_tokens_and_attributes(descriptions, None)

            # Forward pass through language model
            conditions = model.lm.cfg_dropout(attributes)
            condition_tensors = model.lm.condition_provider(conditions)
            lm_output = model.lm.compute_predictions(
                audio_tokens, [], condition_tensors
            )

            loss = lm_output.loss
            loss.backward()

            # Gradient clipping for stability
            torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)

            optimizer.step()
            epoch_loss += loss.item()

            if batch_idx % 10 == 0:
                logger.info("Epoch %d/%d  Batch %d/%d  Loss: %.4f",
                            epoch, CONFIG["epochs"], batch_idx,
                            len(loader), loss.item())

        avg_loss = epoch_loss / len(loader)
        scheduler.step()
        logger.info("Epoch %d complete — Avg Loss: %.4f  LR: %.2e",
                    epoch, avg_loss, scheduler.get_last_lr()[0])

        # Save checkpoint
        if epoch % CONFIG["save_every"] == 0:
            ckpt_path = Path(CONFIG["checkpoint_dir"]) / f"epoch_{epoch:03d}.pt"
            torch.save({
                "epoch":       epoch,
                "loss":        avg_loss,
                "model_state": model.lm.state_dict(),
                "optim_state": optimizer.state_dict(),
            }, ckpt_path)
            logger.info("Checkpoint saved: %s", ckpt_path)

        # Save best model
        if avg_loss < best_loss:
            best_loss = avg_loss
            best_path = Path(CONFIG["checkpoint_dir"]) / "best_model.pt"
            torch.save(model.lm.state_dict(), best_path)
            logger.info("New best model saved (loss: %.4f)", best_loss)

    # ── Save final model ───────────────────────────────────────────────────
    out_dir = Path(CONFIG["output_model_dir"])
    out_dir.mkdir(parents=True, exist_ok=True)
    model.lm.load_state_dict(torch.load(Path(CONFIG["checkpoint_dir"]) / "best_model.pt"))
    model.save_pretrained(str(out_dir))

    logger.info("=" * 50)
    logger.info("Training complete! Model saved to: %s", out_dir)
    logger.info("Set FINETUNED_MODEL_PATH=%s in your .env", out_dir)


if __name__ == "__main__":
    train()
