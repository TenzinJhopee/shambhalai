"""
MusicGen wrapper for Tibetan AI Music.
Falls back to a mock sine-wave generator when audiocraft is unavailable
(e.g. running backend locally without the GPU worker image).
"""
import os
import logging
import tempfile

logger = logging.getLogger(__name__)

TIBETAN_CONTEXT = (
    "Tibetan traditional music, Buddhist spiritual, "
    "singing bowls, Himalayan soundscape, meditative, sacred"
)


class TibetanMusicGenerator:
    def __init__(self):
        try:
            from audiocraft.models import MusicGen
            model_path = os.environ.get("FINETUNED_MODEL_PATH", "facebook/musicgen-small")
            logger.info("Loading MusicGen: %s", model_path)
            self.model = MusicGen.get_pretrained(model_path)
            self._mock = False
            logger.info("MusicGen loaded OK")
        except Exception as e:
            logger.warning("audiocraft unavailable (%s) — using mock generator", e)
            self._mock = True

    def generate(self, prompt: str, duration: int = 30, temperature: float = 1.0) -> str:
        if self._mock:
            return self._mock_generate(duration)
        return self._real_generate(prompt, duration, temperature)

    # ── Real generation ────────────────────────────────────────────────
    def _real_generate(self, prompt: str, duration: int, temperature: float) -> str:
        from audiocraft.data.audio import audio_write

        self.model.set_generation_params(
            use_sampling=True,
            top_k=250,
            duration=min(duration, 120),
            temperature=temperature,
        )

        enhanced = f"{TIBETAN_CONTEXT}, {prompt}"
        logger.info("Generating: %s", enhanced[:80])

        wav = self.model.generate([enhanced])

        out = tempfile.mktemp(suffix=".wav")
        audio_write(
            out.replace(".wav", ""),
            wav[0].cpu(),
            self.model.sample_rate,
            strategy="loudness",
        )
        return out

    # ── Mock generation (no GPU needed) ───────────────────────────────
    def _mock_generate(self, duration: int) -> str:
        """Generates a real .wav file with a sine wave — useful for local dev."""
        import wave, struct, math
        sample_rate = 44100
        frequency   = 432          # 432 Hz — used in meditation/Tibetan music
        num_samples = sample_rate * duration
        out = tempfile.mktemp(suffix=".wav")

        with wave.open(out, "w") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(sample_rate)
            for i in range(num_samples):
                # Fade in/out over first and last 2 seconds
                fade = min(1.0, i / (sample_rate * 2), (num_samples - i) / (sample_rate * 2))
                val  = int(32767 * fade * math.sin(2 * math.pi * frequency * i / sample_rate))
                wf.writeframes(struct.pack("<h", val))

        logger.info("Mock audio written: %s (%ds)", out, duration)
        return out