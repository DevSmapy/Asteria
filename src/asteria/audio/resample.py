from __future__ import annotations

from typing import Any


def resample_s16_mono(pcm: Any, src_rate: int, dst_rate: int = 16_000) -> Any:
    """Linear-resample int16 mono PCM to dst_rate (numpy array in, array out)."""
    import numpy as np

    if src_rate == dst_rate or pcm.size == 0:
        return pcm.astype(np.int16, copy=False)
    duration = pcm.shape[0] / float(src_rate)
    target_len = max(1, int(round(duration * dst_rate)))
    x_old = np.linspace(0.0, 1.0, num=pcm.shape[0], endpoint=False)
    x_new = np.linspace(0.0, 1.0, num=target_len, endpoint=False)
    resampled = np.interp(x_new, x_old, pcm.astype(np.float32))
    return np.clip(resampled, -32768, 32767).astype(np.int16)
