from __future__ import annotations

import logging
import re

from asteria.core.bus import EventBus
from asteria.core.events import HighlightDetected, SentenceCompleted

logger = logging.getLogger(__name__)

_EMPHASIS = re.compile(
    r"\b(important|urgent|breaking|wow|amazing|critical|키워드|중요|긴급)\b",
    re.IGNORECASE,
)


class HighlightPlugin:
    name = "highlight"

    def __init__(self, bus: EventBus, *, provider: str = "echo") -> None:
        self.bus = bus
        self.provider = provider
        self._started = False

    async def start(self) -> None:
        self.bus.subscribe(SentenceCompleted, self._on_sentence)
        self._started = True

    async def stop(self) -> None:
        if self._started:
            self.bus.unsubscribe(SentenceCompleted, self._on_sentence)
        self._started = False

    async def process(self, text: str) -> str:
        match = _EMPHASIS.search(text)
        if match:
            return match.group(0)
        return ""

    async def _on_sentence(self, event: SentenceCompleted) -> None:
        hit = await self.process(event.text)
        if not hit:
            return
        await self.bus.publish(
            HighlightDetected(
                highlight=hit,
                reason="keyword match",
                source_text=event.text,
                provider=self.provider,
            )
        )
        logger.info("HighlightDetected: %s", hit)
