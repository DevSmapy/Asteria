from __future__ import annotations

import json
import logging
from pathlib import Path

from asteria.core.bus import EventBus
from asteria.core.events import OutputGenerated, SentenceCompleted

logger = logging.getLogger(__name__)


class JSONFileOutputPlugin:
    """Append SentenceCompleted events as JSON Lines."""

    name = "json"

    def __init__(self, bus: EventBus, *, path: str = "output/transcript.jsonl") -> None:
        self.bus = bus
        self.path = Path(path)
        self._started = False

    async def start(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.bus.subscribe(SentenceCompleted, self._on_sentence)
        self._started = True
        logger.info("JSONFileOutputPlugin writing to %s", self.path)

    async def stop(self) -> None:
        if self._started:
            self.bus.unsubscribe(SentenceCompleted, self._on_sentence)
        self._started = False

    async def send(self, text: str) -> None:
        await self._write({"text": text})

    async def _on_sentence(self, event: SentenceCompleted) -> None:
        record = {
            "text": event.text,
            "start_ms": event.start_ms,
            "end_ms": event.end_ms,
            "language": event.language,
            "confidence": event.confidence,
            "metadata": event.metadata,
            "timestamp": event.timestamp.isoformat(),
        }
        await self._write(record)
        await self.bus.publish(OutputGenerated(channel=self.name, payload=record, text=event.text))

    async def _write(self, record: dict) -> None:
        with self.path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(record, ensure_ascii=False) + "\n")
