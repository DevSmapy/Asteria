from __future__ import annotations

import logging

from asteria.core.bus import EventBus
from asteria.core.events import SentenceCompleted, Translated

logger = logging.getLogger(__name__)


class TranslationPlugin:
    """AI translation plugin with swappable providers (echo / simple dictionary)."""

    name = "translation"

    def __init__(
        self,
        bus: EventBus,
        *,
        provider: str = "echo",
        target_language: str = "en",
    ) -> None:
        self.bus = bus
        self.provider = provider
        self.target_language = target_language
        self._started = False

    async def start(self) -> None:
        self.bus.subscribe(SentenceCompleted, self._on_sentence)
        self._started = True

    async def stop(self) -> None:
        if self._started:
            self.bus.unsubscribe(SentenceCompleted, self._on_sentence)
        self._started = False

    async def process(self, text: str) -> str:
        if self.provider == "echo":
            return f"[{self.target_language}] {text}"
        if self.provider == "reverse":
            return text[::-1]
        raise ValueError(f"Unknown translation provider: {self.provider}")

    async def _on_sentence(self, event: SentenceCompleted) -> None:
        translated = await self.process(event.text)
        await self.bus.publish(
            Translated(
                source_text=event.text,
                translated_text=translated,
                source_language=event.language,
                target_language=self.target_language,
                provider=self.provider,
            )
        )
