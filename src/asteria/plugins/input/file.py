from __future__ import annotations

import asyncio
import logging
from collections.abc import Callable
from pathlib import Path

from asteria.audio import pcm_chunk_size
from asteria.core.bus import EventBus
from asteria.core.events import AudioCaptured

logger = logging.getLogger(__name__)


class FileInputPlugin:
    """Read a WAV/audio file and emit AudioCaptured chunks."""

    name = "file"

    def __init__(
        self,
        bus: EventBus,
        *,
        path: str,
        chunk_ms: int = 1000,
        on_complete: Callable[[], None] | None = None,
    ) -> None:
        self.bus = bus
        self.path = Path(path)
        self.chunk_ms = chunk_ms
        self.on_complete = on_complete
        self._task: asyncio.Task[None] | None = None
        self._stop = asyncio.Event()

    async def start(self) -> None:
        self._stop.clear()
        self._task = asyncio.create_task(self._run())

    async def stop(self) -> None:
        self._stop.set()
        if self._task:
            await self._task
            self._task = None

    async def _run(self) -> None:
        try:
            pcm, sample_rate, channels = await asyncio.to_thread(self._load_pcm)
            chunk = pcm_chunk_size(sample_rate, channels, self.chunk_ms)
            for i in range(0, len(pcm), chunk):
                if self._stop.is_set():
                    break
                piece = pcm[i : i + chunk]
                if not piece:
                    break
                await self.bus.publish(
                    AudioCaptured(
                        pcm_s16le=piece,
                        sample_rate=sample_rate,
                        channels=channels,
                        source=str(self.path),
                    )
                )
                await asyncio.sleep(0)
        except Exception:
            logger.exception("FileInputPlugin failed for %s", self.path)
            raise
        finally:
            if self.on_complete:
                self.on_complete()

    def _load_pcm(self) -> tuple[bytes, int, int]:
        import numpy as np
        import soundfile as sf

        if not self.path.exists():
            raise FileNotFoundError(f"Audio file not found: {self.path}")
        data, sample_rate = sf.read(str(self.path), always_2d=True)
        # Convert to mono s16le by averaging channels
        mono = data.mean(axis=1)
        pcm = (np.clip(mono, -1.0, 1.0) * 32767.0).astype(np.int16).tobytes()
        return pcm, int(sample_rate), 1
