from __future__ import annotations

import json
import logging
from typing import Any

from asteria.core.bus import EventBus
from asteria.core.events import OutputGenerated, SentenceCompleted

logger = logging.getLogger(__name__)


class OBSOutputPlugin:
    """
    OBS Text Source bridge.

    Prefer WebSocket push to a local companion; if websockets lib / OBS is
    unavailable, fall back to writing `output/obs_text.txt` that an OBS Text
    (GDI+/Read from file) source can poll.
    """

    name = "obs"

    def __init__(self, bus: EventBus, *, url: str = "ws://127.0.0.1:4455") -> None:
        self.bus = bus
        self.url = url
        self._started = False
        self._fallback_path = "output/obs_text.txt"
        self._ws: Any = None

    async def start(self) -> None:
        self.bus.subscribe(SentenceCompleted, self._on_sentence)
        self._started = True
        logger.info("OBSOutputPlugin ready (url=%s, fallback=%s)", self.url, self._fallback_path)

    async def stop(self) -> None:
        if self._started:
            self.bus.unsubscribe(SentenceCompleted, self._on_sentence)
        self._started = False
        if self._ws is not None:
            try:
                await self._ws.close()
            except Exception:  # noqa: BLE001
                pass
            self._ws = None

    async def send(self, text: str) -> None:
        written = await self._try_websocket(text)
        if not written:
            await self._write_fallback(text)
        await self.bus.publish(OutputGenerated(channel=self.name, text=text))

    async def _on_sentence(self, event: SentenceCompleted) -> None:
        await self.send(event.text)

    async def _try_websocket(self, text: str) -> bool:
        try:
            import websockets
        except ImportError:
            return False
        try:
            async with websockets.connect(self.url, open_timeout=0.5) as ws:
                payload = json.dumps({"op": 6, "d": {"requestType": "SetInputSettings", "text": text}})
                await ws.send(payload)
            return True
        except Exception:  # noqa: BLE001
            logger.debug("OBS WebSocket unavailable; using file fallback", exc_info=True)
            return False

    async def _write_fallback(self, text: str) -> None:
        from pathlib import Path

        path = Path(self._fallback_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text + "\n", encoding="utf-8")
