from __future__ import annotations

import logging
from pathlib import Path

from asteria.core.bus import EventBus
from asteria.core.events import OutputGenerated, SentenceCompleted

logger = logging.getLogger(__name__)


class OBSOutputPlugin:
    """
    OBS Text Source bridge via file.

    Writes captions to a UTF-8 text file that an OBS Text (GDI+) source can
    poll with “Read from file”. Full obs-websocket protocol is out of scope
    for this MVP.
    """

    name = "obs"

    def __init__(self, bus: EventBus, *, path: str = "output/obs_text.txt") -> None:
        self.bus = bus
        self.path = Path(path)
        self._started = False

    async def start(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        # Create immediately so OBS "Read from file" has a path before first caption.
        if not self.path.exists():
            self.path.write_text("", encoding="utf-8")
        self.bus.subscribe(SentenceCompleted, self._on_sentence)
        self._started = True
        logger.info("OBSOutputPlugin ready (file=%s)", self.path.resolve())

    async def stop(self) -> None:
        if self._started:
            self.bus.unsubscribe(SentenceCompleted, self._on_sentence)
        self._started = False

    async def send(self, text: str) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(text + "\n", encoding="utf-8")
        await self.bus.publish(OutputGenerated(channel=self.name, text=text))

    async def _on_sentence(self, event: SentenceCompleted) -> None:
        await self.send(event.text)
