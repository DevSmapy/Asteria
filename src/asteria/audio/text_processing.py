from __future__ import annotations

import logging

from asteria.config import TextProcessingConfig
from asteria.core.bus import EventBus
from asteria.core.events import SentenceCompleted, Transcribed

logger = logging.getLogger(__name__)


def ensure_punctuation(text: str) -> str:
    cleaned = " ".join(text.strip().split())
    if not cleaned:
        return cleaned
    if cleaned[-1] not in ".!?":
        cleaned = cleaned + "."
    if cleaned[0].isalpha() and cleaned[0].islower():
        cleaned = cleaned[0].upper() + cleaned[1:]
    return cleaned


class TextProcessingBridge:
    """
    Convert Transcribed → SentenceCompleted.

    Applies optional punctuation and timestamp pass-through once (no republish loops).
    """

    def __init__(self, bus: EventBus, config: TextProcessingConfig) -> None:
        self.bus = bus
        self.config = config
        bus.subscribe(Transcribed, self._on_transcribed)

    async def _on_transcribed(self, event: Transcribed) -> None:
        if event.is_partial:
            return
        text = ensure_punctuation(event.text) if self.config.punctuation else event.text.strip()
        if not text:
            return
        meta: dict = {}
        if self.config.punctuation:
            meta["punctuation"] = True
        await self.bus.publish(
            SentenceCompleted(
                text=text,
                confidence=event.confidence,
                start_ms=event.start_ms if self.config.timestamps else None,
                end_ms=event.end_ms if self.config.timestamps else None,
                language=event.language,
                metadata=meta,
            )
        )
