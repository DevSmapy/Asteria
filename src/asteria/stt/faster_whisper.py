from __future__ import annotations

import asyncio
import logging
from typing import Any

from asteria.core.bus import EventBus
from asteria.core.events import AudioCaptured, Transcribed

logger = logging.getLogger(__name__)
_WHISPER_RATE = 16_000


class FasterWhisperProvider:
    """Local Faster-Whisper STT provider."""

    name = "faster-whisper"

    def __init__(
        self,
        bus: EventBus,
        *,
        model: str = "tiny",
        device: str = "cpu",
        compute_type: str = "int8",
        language: str | None = "en",
        vad_filter: bool = False,
    ) -> None:
        self.bus = bus
        self.model_size = model
        self.device = device
        self.compute_type = compute_type
        self.language = language
        self.vad_filter = vad_filter
        self._model: Any = None
        self._started = False
        self._offset_ms = 0

    async def start(self) -> None:
        self._model = await asyncio.to_thread(self._load_model)
        self.bus.subscribe(AudioCaptured, self._on_audio)
        self._started = True
        logger.info("FasterWhisperProvider ready (model=%s)", self.model_size)

    async def stop(self) -> None:
        if self._started:
            self.bus.unsubscribe(AudioCaptured, self._on_audio)
        self._started = False
        self._model = None

    def _load_model(self) -> Any:
        from faster_whisper import WhisperModel

        return WhisperModel(
            self.model_size,
            device=self.device,
            compute_type=self.compute_type,
        )

    async def transcribe(self, audio: AudioCaptured) -> list[Transcribed]:
        if self._model is None:
            raise RuntimeError("STT provider not started")
        return await asyncio.to_thread(self._transcribe_sync, audio)

    def _transcribe_sync(self, audio: AudioCaptured) -> list[Transcribed]:
        import numpy as np

        from asteria.audio import estimate_duration_ms, resample_s16_mono

        pcm_i16 = np.frombuffer(audio.pcm_s16le, dtype=np.int16)
        if audio.channels > 1:
            pcm_i16 = pcm_i16.reshape(-1, audio.channels).mean(axis=1).astype(np.int16)

        sample_rate = audio.sample_rate
        if sample_rate != _WHISPER_RATE:
            logger.info(
                "Resampling audio from %s Hz to %s Hz for Whisper",
                sample_rate,
                _WHISPER_RATE,
            )
            pcm_i16 = resample_s16_mono(pcm_i16, sample_rate, _WHISPER_RATE)
            sample_rate = _WHISPER_RATE

        pcm = pcm_i16.astype(np.float32) / 32768.0

        segments, _info = self._model.transcribe(
            pcm,
            language=self.language,
            vad_filter=self.vad_filter,
        )
        results: list[Transcribed] = []
        base = self._offset_ms
        for segment in segments:
            text = segment.text.strip()
            if not text:
                continue
            start_ms = base + int(segment.start * 1000)
            end_ms = base + int(segment.end * 1000)
            results.append(
                Transcribed(
                    text=text,
                    is_partial=False,
                    start_ms=start_ms,
                    end_ms=end_ms,
                    language=self.language,
                    provider=self.name,
                )
            )
        self._offset_ms += estimate_duration_ms(
            pcm_i16.tobytes(), sample_rate, channels=1
        )
        return results

    async def _on_audio(self, event: AudioCaptured) -> None:
        results = await self.transcribe(event)
        if not results:
            logger.info(
                "No transcript for %.1fs chunk from %s (silence or unclear speech)",
                len(event.pcm_s16le) / (2 * max(event.sample_rate, 1) * max(event.channels, 1)),
                event.source,
            )
            return
        for result in results:
            await self.bus.publish(result)
