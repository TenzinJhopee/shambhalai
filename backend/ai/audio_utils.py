"""Audio post-processing utilities."""
import numpy as np

def compute_waveform_peaks(audio_path: str, num_bars: int = 60) -> list[float]:
    """Compute waveform peaks for frontend visualizer."""
    import librosa
    y, sr = librosa.load(audio_path, mono=True)
    chunk_size = max(len(y) // num_bars, 1)
    peaks = []
    for i in range(num_bars):
        chunk = y[i * chunk_size : (i + 1) * chunk_size]
        peaks.append(float(np.abs(chunk).mean()) if len(chunk) else 0.0)
    # Normalize to 0-100
    max_val = max(peaks) or 1.0
    return [round(p / max_val * 100, 1) for p in peaks]
