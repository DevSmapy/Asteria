from __future__ import annotations

from asteria.core.bus import EventBus
from asteria.core.events import AudioCaptured, Transcribed


class MockSTTProvider:
    """Deterministic STT for tests/CI — no model download."""

    name = "mock"

    def __init__(self, bus: EventBus, language: str | None = "en") -> None:
        self.bus = bus
        self.language = language
        self._started = False

    async def start(self) -> None:
        self._started = True
        self.bus.subscribe(AudioCaptured, self._on_audio)

    async def stop(self) -> None:
        if self._started:
            self.bus.unsubscribe(AudioCaptured, self._on_audio)
        self._started = False

    async def transcribe(self, audio: AudioCaptured) -> list[Transcribed]:
        text = f"[mock transcript from {audio.source} bytes={len(audio.pcm_s16le)}]"
        return [
            Transcribed(text=text, is_partial=False, language=self.language, provider=self.name),
        ]

    async def _on_audio(self, event: AudioCaptured) -> None:
        for result in await self.transcribe(event):
            await self.bus.publish(result)
