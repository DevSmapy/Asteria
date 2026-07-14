from __future__ import annotations

import logging

from asteria.core.bus import EventBus
from asteria.core.events import OutputGenerated, SentenceCompleted, Translated

logger = logging.getLogger(__name__)


class ConsoleOutputPlugin:
    name = "console"

    def __init__(self, bus: EventBus) -> None:
        self.bus = bus
        self._started = False

    async def start(self) -> None:
        self.bus.subscribe(SentenceCompleted, self._on_sentence)
        self.bus.subscribe(Translated, self._on_translated)
        self._started = True

    async def stop(self) -> None:
        if self._started:
            self.bus.unsubscribe(SentenceCompleted, self._on_sentence)
            self.bus.unsubscribe(Translated, self._on_translated)
        self._started = False

    async def send(self, text: str) -> None:
        print(text, flush=True)
        await self.bus.publish(OutputGenerated(channel=self.name, text=text))

    async def _on_sentence(self, event: SentenceCompleted) -> None:
        ts = ""
        if event.start_ms is not None and event.end_ms is not None:
            ts = f"[{event.start_ms}-{event.end_ms}ms] "
        await self.send(f"{ts}{event.text}")

    async def _on_translated(self, event: Translated) -> None:
        await self.send(f"[translated/{event.target_language}] {event.translated_text}")
