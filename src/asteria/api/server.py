from __future__ import annotations

import asyncio
import logging
from typing import Any

from asteria.core.bus import EventBus
from asteria.core.events import (
    HighlightDetected,
    OutputGenerated,
    SentenceCompleted,
    SummaryGenerated,
    Translated,
)

logger = logging.getLogger(__name__)


class APIServerPlugin:
    """
    FastAPI REST + WebSocket /live output surface.

    Implements OutputPlugin protocol so Engine can manage lifecycle.
    """

    name = "api"

    def __init__(self, bus: EventBus, *, host: str = "0.0.0.0", port: int = 8000) -> None:
        self.bus = bus
        self.host = host
        self.port = port
        self._server: Any = None
        self._task: asyncio.Task[None] | None = None
        self._clients: set[Any] = set()
        self._latest_text = ""

    async def start(self) -> None:
        import uvicorn
        from fastapi import FastAPI, WebSocket, WebSocketDisconnect

        app = FastAPI(title="Asteria API", version="0.4.0")
        plugin = self

        @app.get("/health")
        async def health() -> dict[str, str]:
            return {"status": "ok"}

        @app.post("/transcribe")
        async def transcribe(body: dict[str, Any]) -> dict[str, Any]:
            return {"accepted": True, "note": "live path uses /live; body ignored in MVP"}

        @app.post("/translate")
        async def translate(body: dict[str, Any]) -> dict[str, Any]:
            text = str(body.get("text", ""))
            return {"translated_text": f"[en] {text}"}

        @app.post("/summarize")
        async def summarize(body: dict[str, Any]) -> dict[str, Any]:
            text = str(body.get("text", ""))
            return {"summary": f"Summary: {text[:120]}"}

        @app.get("/latest")
        async def latest() -> dict[str, str]:
            return {"text": plugin._latest_text}

        @app.websocket("/live")
        async def live(ws: WebSocket) -> None:
            await ws.accept()
            plugin._clients.add(ws)
            try:
                while True:
                    await ws.receive_text()
            except WebSocketDisconnect:
                pass
            finally:
                plugin._clients.discard(ws)

        config = uvicorn.Config(app, host=self.host, port=self.port, log_level="info")
        self._server = uvicorn.Server(config)
        self._task = asyncio.create_task(self._server.serve())

        self.bus.subscribe(SentenceCompleted, self._on_sentence)
        self.bus.subscribe(Translated, self._on_translated)
        self.bus.subscribe(SummaryGenerated, self._on_summary)
        self.bus.subscribe(HighlightDetected, self._on_highlight)
        logger.info("API listening on http://%s:%s (WS /live)", self.host, self.port)

    async def stop(self) -> None:
        self.bus.unsubscribe(SentenceCompleted, self._on_sentence)
        self.bus.unsubscribe(Translated, self._on_translated)
        self.bus.unsubscribe(SummaryGenerated, self._on_summary)
        self.bus.unsubscribe(HighlightDetected, self._on_highlight)
        if self._server is not None:
            self._server.should_exit = True
        if self._task is not None:
            await asyncio.sleep(0.1)
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
        self._task = None
        self._server = None

    async def send(self, text: str) -> None:
        self._latest_text = text
        dead: list[Any] = []
        for ws in list(self._clients):
            try:
                await ws.send_json({"type": "sentence", "text": text})
            except Exception:  # noqa: BLE001
                dead.append(ws)
        for ws in dead:
            self._clients.discard(ws)
        await self.bus.publish(OutputGenerated(channel=self.name, text=text))

    async def _on_sentence(self, event: SentenceCompleted) -> None:
        await self.send(event.text)

    async def _on_translated(self, event: Translated) -> None:
        await self._broadcast({"type": "translated", "text": event.translated_text})

    async def _on_summary(self, event: SummaryGenerated) -> None:
        await self._broadcast({"type": "summary", "text": event.summary})

    async def _on_highlight(self, event: HighlightDetected) -> None:
        await self._broadcast({"type": "highlight", "text": event.highlight})

    async def _broadcast(self, payload: dict[str, Any]) -> None:
        dead: list[Any] = []
        for ws in list(self._clients):
            try:
                await ws.send_json(payload)
            except Exception:  # noqa: BLE001
                dead.append(ws)
        for ws in dead:
            self._clients.discard(ws)
