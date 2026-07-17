from __future__ import annotations

import asyncio
import logging
from collections.abc import Callable
from typing import Any

from asteria.audio import resample_s16_mono
from asteria.core.bus import EventBus
from asteria.core.events import AudioCaptured
from asteria.plugins.input.devices import (
    HostApiFilter,
    resolve_capture_settings,
    should_prompt_for_device,
)

logger = logging.getLogger(__name__)

# Keep a few chunks while STT catches up; drop oldest on overflow.
_DEFAULT_QUEUE_SIZE = 8
_WHISPER_RATE = 16_000


class MicrophoneInputPlugin:
    """Capture microphone PCM via sounddevice if available.

    Capture and STT are decoupled: a recorder task enqueues PCM while a
    consumer publishes to the bus (and may await Whisper). Latency may grow
    under CPU load, but audio between chunks is not dropped solely because
    STT is slow — only when the queue overflows.

    When ``device`` is omitted / ``ask``, an interactive terminal menu lists
    host input devices before capture starts (TTY only).

    Audio is captured at the device-native sample rate (required on many
    Windows endpoints) and resampled to 16 kHz for Whisper.
    """

    name = "microphone"

    def __init__(
        self,
        bus: EventBus,
        *,
        device: int | str | None = None,
        chunk_ms: int = 1000,
        sample_rate: int = _WHISPER_RATE,
        queue_size: int = _DEFAULT_QUEUE_SIZE,
        host_api: HostApiFilter = "mme",
        on_complete: Callable[[], None] | None = None,
    ) -> None:
        self.bus = bus
        self.device = device
        self.chunk_ms = chunk_ms
        # Output rate published on the bus (Whisper). Capture may use another rate.
        self.sample_rate = sample_rate
        self.queue_size = max(1, queue_size)
        self.host_api = host_api
        self.on_complete = on_complete
        self._capture_rate = sample_rate
        self._capture_channels = 1
        self._recorder: asyncio.Task[None] | None = None
        self._consumer: asyncio.Task[None] | None = None
        self._stop = asyncio.Event()
        self._queue: asyncio.Queue[bytes | None] | None = None

    async def start(self) -> None:
        if should_prompt_for_device(self.device):
            from asteria.plugins.input.devices import prompt_input_device

            self.device = await asyncio.to_thread(
                prompt_input_device, host_api=self.host_api
            )
            logger.info("Microphone device selected: %s", self.device)

        device_index, capture_rate, channels = await asyncio.to_thread(
            resolve_capture_settings, self.device
        )
        self.device = device_index
        self._capture_rate = capture_rate
        self._capture_channels = channels

        self._stop.clear()
        self._queue = asyncio.Queue(maxsize=self.queue_size)
        self._consumer = asyncio.create_task(self._consume())
        self._recorder = asyncio.create_task(self._record())

    async def stop(self) -> None:
        self._stop.set()
        await self._signal_consumer_stop()
        for task in (self._recorder, self._consumer):
            if not task:
                continue
            try:
                await asyncio.wait_for(task, timeout=5.0)
            except TimeoutError:
                task.cancel()
                try:
                    await task
                except asyncio.CancelledError:
                    pass
            except asyncio.CancelledError:
                pass
        self._recorder = None
        self._consumer = None
        self._queue = None

    async def _signal_consumer_stop(self) -> None:
        """Enqueue the None sentinel, dropping queued audio if needed.

        A single drop+retry can still lose the race with the recorder and leave
        the consumer blocked forever on ``queue.get()``.
        """
        if self._queue is None:
            return
        while True:
            try:
                self._queue.put_nowait(None)
                return
            except asyncio.QueueFull:
                try:
                    _ = self._queue.get_nowait()
                except asyncio.QueueEmpty:
                    await asyncio.sleep(0)

    async def _record(self) -> None:
        assert self._queue is not None
        try:
            import numpy as np
            import sounddevice as sd
        except ImportError as exc:
            raise RuntimeError(
                "Microphone input requires the 'sounddevice' package. "
                "Install with: uv sync --extra mic   "
                "(or use file input inside Docker)."
            ) from exc

        frames = int(self._capture_rate * (self.chunk_ms / 1000.0))
        logger.info(
            "MicrophoneInputPlugin listening "
            "(device=%s, capture_rate=%s → %s, chunk_ms=%s, queue=%s)",
            self.device,
            self._capture_rate,
            self.sample_rate,
            self.chunk_ms,
            self.queue_size,
        )

        failures = 0
        fatal = False
        while not self._stop.is_set():
            try:
                recording: Any = await asyncio.to_thread(
                    sd.rec,
                    frames,
                    samplerate=self._capture_rate,
                    channels=self._capture_channels,
                    dtype="int16",
                    device=self.device,
                )
                await asyncio.to_thread(sd.wait)
                failures = 0
            except Exception as exc:
                if self._stop.is_set():
                    break
                failures += 1
                logger.error(
                    "Microphone capture failed (%s). "
                    "Try another device from the menu — prefer MME/DirectSound, "
                    "and enter the [bracket] number not the pa# index. (%s)",
                    type(exc).__name__,
                    exc,
                )
                if failures >= 3:
                    logger.error("Giving up after repeated microphone open failures")
                    fatal = True
                    break
                await asyncio.sleep(1.0)
                continue

            mono = np.asarray(recording)
            if mono.ndim > 1:
                mono = mono.reshape(-1, mono.shape[-1]).mean(axis=1)
            mono = mono.astype("int16").reshape(-1)
            if self._capture_rate != self.sample_rate:
                mono = resample_s16_mono(mono, self._capture_rate, self.sample_rate)
            await self._enqueue(mono.tobytes())

        await self._enqueue(None)
        if fatal and self.on_complete:
            self.on_complete()

    async def _enqueue(self, item: bytes | None) -> None:
        assert self._queue is not None
        while True:
            if self._stop.is_set() and item is not None:
                return
            try:
                self._queue.put_nowait(item)
                return
            except asyncio.QueueFull:
                if item is None:
                    try:
                        _ = self._queue.get_nowait()
                    except asyncio.QueueEmpty:
                        await asyncio.sleep(0)
                    continue
                try:
                    _ = self._queue.get_nowait()
                    logger.warning("Microphone queue full; dropping oldest audio chunk")
                except asyncio.QueueEmpty:
                    await asyncio.sleep(0)

    async def _consume(self) -> None:
        assert self._queue is not None
        while True:
            item = await self._queue.get()
            if item is None:
                return
            await self.bus.publish(
                AudioCaptured(
                    pcm_s16le=item,
                    sample_rate=self.sample_rate,
                    channels=1,
                    source="microphone",
                )
            )
