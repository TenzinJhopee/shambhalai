# 🎵 Tibetan MusicGen Training Pipeline

## Prerequisites
- Azure GPU VM (NC6s_v3 — 1x V100 16GB) or better
- Python 3.11, audiocraft installed
- Your 200 Tibetan songs in any format (mp3, wav, flac, m4a)

---

## Full Pipeline — Run In Order

```
Step 1 → Prepare audio      (convert + segment into 30s clips)
Step 2 → Create metadata    (auto-generate text captions)
Step 2b→ Apply manual labels (improve captions in Excel/Sheets)
Step 3 → Train              (fine-tune MusicGen on your GPU)
Step 4 → Evaluate           (compare base vs fine-tuned model)
```

---

## Step 1 — Prepare Audio

```bash
# Put your 200 songs here:
mkdir -p training/data/audio/raw
cp /path/to/your/songs/* training/data/audio/raw/

# Run preprocessing (converts to 32kHz mono WAV, splits into 30s segments)
python training/scripts/1_prepare_audio.py
```

200 songs × ~3 min avg = ~600 segments of 30 seconds each ✓

---

## Step 2 — Create & Improve Metadata

```bash
# Auto-generate captions from filenames
python training/scripts/2_create_metadata.py

# Open this file in Excel/Google Sheets and fill in column E:
# training/data/metadata/review_labels.csv

# Apply your improved captions
python training/scripts/2b_apply_manual_labels.py
```

### Writing good captions matters most

| ❌ Bad | ✅ Good |
|--------|---------|
| `tibetan song 1` | `Buddhist monks chanting Om Mani Padme Hum, singing bowls, monastery ambience, peaceful meditative` |
| `bowl music` | `Crystal singing bowls sustained resonance, healing frequency 432Hz, deep meditation, serene` |
| `ceremony` | `Tibetan puja ceremony with drilbu bells and damaru drum, sacred ritual, devotional, spiritual` |

---

## Step 3 — Train on Azure GPU VM

```bash
# SSH into your Azure NC6s_v3 VM
ssh azureuser@YOUR_VM_IP

# Clone your repo
git clone https://github.com/YOUR_USERNAME/tibetan-ai-music
cd tibetan-ai-music

# Install deps
pip install audiocraft soundfile librosa frechet-audio-distance

# Copy your processed data to the VM
scp -r training/data/ azureuser@YOUR_VM_IP:~/tibetan-ai-music/training/

# Start training (takes ~2-4 hours on V100)
python training/scripts/3_train.py

# Monitor GPU usage in another terminal
watch -n1 nvidia-smi
```

### Expected training output
```
2024-01-01 10:00:00 Loading base model: facebook/musicgen-small
2024-01-01 10:02:00 Dataset: 612 valid segments
2024-01-01 10:02:00 Trainable params: 42,891,264 / 300,374,528 (14.3%)
2024-01-01 10:02:10 Epoch 1/30  Batch 0/153  Loss: 4.2341
2024-01-01 10:02:45 Epoch 1/30  Batch 10/153 Loss: 3.8921
...
2024-01-01 12:30:00 Training complete! Model saved to: training/finetuned_model
```

### If you run out of GPU memory (OOM)
Edit `training/scripts/3_train.py`:
```python
CONFIG = {
    "base_model": "facebook/musicgen-small",  # use small not medium
    "batch_size": 2,                           # reduce from 4 to 2
    "max_duration": 20,                        # reduce from 30 to 20
}
```

---

## Step 4 — Evaluate

```bash
python training/scripts/4_evaluate.py
```

This generates audio samples from both the base model and your fine-tuned model
using 8 different Tibetan prompts, then computes FAD scores.

**What to look for:**
- FAD score of fine-tuned < FAD score of base = improvement ✓
- Listen to `training/evaluation/samples/` — does it sound more Tibetan?
- Share the listening_test.json with your friend for a blind A/B test

---

## Step 5 — Deploy to your platform

Once happy with the model:

```bash
# Copy model to your backend
scp -r training/finetuned_model/ ./backend/models/tibetan-musicgen/

# Update .env
echo "FINETUNED_MODEL_PATH=./models/tibetan-musicgen" >> backend/.env

# Restart the Celery worker
docker-compose restart celery
```

---

## Model Size Guide

| Model | VRAM needed | Training time | Quality |
|-------|------------|---------------|---------|
| `musicgen-small`  | 6GB  | ~2h  | Good for prototype |
| `musicgen-medium` | 16GB | ~6h  | Recommended ✓      |
| `musicgen-large`  | 32GB | ~12h | Best quality        |

Start with `small` to verify your pipeline works, then upgrade to `medium`.

---

## Tips for better results with only 200 songs

1. **Data augmentation** — pitch shift ±2 semitones, time stretch 0.9-1.1x gives you 3x more data
2. **Caption quality** — spend 1 hour improving your captions in the CSV, it matters more than extra epochs
3. **Freeze strategy** — the script freezes the audio encoder and only trains the LM (14% of params). This prevents overfitting on small datasets
4. **Early stopping** — watch the loss; if it stops decreasing for 5 epochs, stop training
5. **Checkpoint selection** — use `best_model.pt` not the final epoch — the best checkpoint is often epoch 15-20
