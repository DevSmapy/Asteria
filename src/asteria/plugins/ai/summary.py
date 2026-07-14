from __future__ import annotations

import logging

from asteria.core.bus import EventBus
from asteria.core.events import SentenceCompleted, SummaryGenerated

logger = logging.getLogger(__name__)


class SummaryPlugin:
    name = "summary"

    def __init__(self, bus: EventBus, *, provider: str = "echo") -> None:
        self.bus = bus
        self.provider = provider
        self._buffer: list[str] = []
        self._started = False

    async def start(self) -> None:
        self.bus.subscribe(SentenceCompleted, self._on_sentence)
        self._started = True

    async def stop(self) -> None:
        if self._started:
            self.bus.unsubscribe(SentenceCompleted, self._on_sentence)
        if self._buffer:
            source = " ".join(self._buffer)
            summary = await self.process(source)
            await self.bus.publish(
                SummaryGenerated(summary=summary, source_text=source, provider=self.provider)
            )
        self._started = False

    async def process(self, text: str) -> str:
        if self.provider == "echo":
            words = text.split()
            preview = " ".join(words[:24])
            return f"Summary: {preview}{'…' if len(words) > 24 else ''}"
        raise ValueError(f"Unknown summary provider: {self.provider}")

    async def _on_sentence(self, event: SentenceCompleted) -> None:
        self._buffer.append(event.text)
        if len(self._buffer) >= 5:
            source = " ".join(self._buffer)
            self._buffer.clear()
            summary = await self.process(source)
            await self.bus.publish(
                SummaryGenerated(summary=summary, source_text=source, provider=self.provider)
            )
            logger.info("SummaryGenerated: %s", summary)
