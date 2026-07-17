"""Audio helpers (chunking / sample-rate). Expanded in MVP phases."""

from __future__ import annotations

from asteria.audio.resample import resample_s16_mono

__all__ = ["estimate_duration_ms", "pcm_chunk_size", "resample_s16_mono"]


def pcm_chunk_size(sample_rate: int, channels: int, chunk_ms: int) -> int:
    """Return byte length of an s16le PCM chunk."""
    samples = int(sample_rate * (chunk_ms / 1000.0))
    return samples * channels * 2


def estimate_duration_ms(pcm_s16le: bytes, sample_rate: int, channels: int = 1) -> int:
    if sample_rate <= 0 or channels <= 0:
        return 0
    samples = len(pcm_s16le) // (2 * channels)
    return int(samples * 1000 / sample_rate)
