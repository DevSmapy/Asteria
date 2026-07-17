from __future__ import annotations

from typing import Any


def resample_s16_mono(pcm: Any, src_rate: int, dst_rate: int = 16_000) -> Any:
    """Resample int16 mono PCM to dst_rate with anti-aliasing (numpy array in, array out)."""
    import numpy as np

    if src_rate == dst_rate or pcm.size == 0:
        return pcm.astype(np.int16, copy=False)

    # Convert to float32 for processing
    signal = pcm.astype(np.float32)

    # Apply anti-aliasing low-pass filter before resampling
    # Cutoff frequency is half the lower of the two sample rates (Nyquist limit)
    nyquist = min(src_rate, dst_rate) / 2.0
    cutoff = nyquist * 0.9  # 90% of Nyquist to allow transition band

    # Design windowed-sinc FIR low-pass filter
    filter_length = 65  # Odd length for symmetric filter
    half = filter_length // 2

    # Normalized cutoff frequency (fraction of src_rate)
    cutoff_norm = cutoff / src_rate

    # Create sinc filter kernel
    n = np.arange(filter_length) - half
    # Avoid division by zero at center
    with np.errstate(divide="ignore", invalid="ignore"):
        h = np.sinc(2 * cutoff_norm * n) * (2 * cutoff_norm)
    # Apply Blackman window to reduce ripple
    h *= np.blackman(filter_length)
    h /= np.sum(h)  # Normalize to maintain unity gain

    # Apply filter using convolution
    filtered = np.convolve(signal, h, mode="same")

    # Resample using linear interpolation
    duration = pcm.shape[0] / float(src_rate)
    target_len = max(1, int(round(duration * dst_rate)))
    x_old = np.linspace(0.0, 1.0, num=filtered.shape[0], endpoint=False)
    x_new = np.linspace(0.0, 1.0, num=target_len, endpoint=False)
    resampled = np.interp(x_new, x_old, filtered)

    return np.clip(resampled, -32768, 32767).astype(np.int16)
