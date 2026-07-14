from __future__ import annotations

import asyncio
import logging
from typing import Any

from asteria.core.bus import EventBus
from asteria.core.events import AudioCaptured

logger = logging.getLogger(__name__)


class MicrophoneInputPlugin:
    """Capture microphone PCM via sounddevice if available."""

    name = "microphone"

    def __init__(
        self,
        bus: EventBus,
        *,
        device: int | str | None = None,
        chunk_ms: int = 1000,
        sample_rate: int = 16_000,
    ) -> None:
        self.bus = bus
        self.device = device
        self.chunk_ms = chunk_ms
        self.sample_rate = sample_rate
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
            import numpy as np
            import sounddevice as sd
        except ImportError as exc:
            raise RuntimeError(
                "Microphone input requires the 'sounddevice' package. "
                "Install it on the host or use file input inside Docker."
            ) from exc

        frames = int(self.sample_rate * (self.chunk_ms / 1000.0))
        logger.info("MicrophoneInputPlugin listening (rate=%s)", self.sample_rate)

        while not self._stop.is_set():
            recording: Any = await asyncio.to_thread(
                sd.rec,
                frames,
                samplerate=self.sample_rate,
                channels=1,
                dtype="int16",
                device=self.device,
            )
            await asyncio.to_thread(sd.wait)
            pcm = np.asarray(recording).reshape(-1).astype("int16").tobytes()
            await self.bus.publish(
                AudioCaptured(
                    pcm_s16le=pcm,
                    sample_rate=self.sample_rate,
                    channels=1,
                    source="microphone",
                )
            )
