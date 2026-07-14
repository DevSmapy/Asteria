from __future__ import annotations

import logging
from typing import Any

from asteria.core.bus import EventBus
from asteria.core.plugins import AIPlugin, InputPlugin, OutputPlugin, STTProvider

logger = logging.getLogger(__name__)


class Engine:
    """Orchestrates plugins and providers against a shared event bus."""

    def __init__(self, bus: EventBus | None = None) -> None:
        self.bus = bus or EventBus()
        self._inputs: list[InputPlugin] = []
        self._outputs: list[OutputPlugin] = []
        self._ai: list[AIPlugin] = []
        self._stt: list[STTProvider] = []
        self._running = False

    @property
    def running(self) -> bool:
        return self._running

    def register_input(self, plugin: InputPlugin) -> None:
        self._inputs.append(plugin)

    def register_output(self, plugin: OutputPlugin) -> None:
        self._outputs.append(plugin)

    def register_ai(self, plugin: AIPlugin) -> None:
        self._ai.append(plugin)

    def register_stt(self, provider: STTProvider) -> None:
        self._stt.append(provider)

    async def start(self) -> None:
        if self._running:
            return
        logger.info("Starting Asteria engine")
        for provider in self._stt:
            await provider.start()
        for plugin in [*self._ai, *self._outputs, *self._inputs]:
            await plugin.start()
        self._running = True

    async def stop(self) -> None:
        if not self._running:
            return
        logger.info("Stopping Asteria engine")
        for plugin in [*self._inputs, *self._outputs, *self._ai]:
            await plugin.stop()
        for provider in self._stt:
            await provider.stop()
        self._running = False

    def snapshot(self) -> dict[str, Any]:
        return {
            "running": self._running,
            "inputs": [p.name for p in self._inputs],
            "outputs": [p.name for p in self._outputs],
            "ai": [p.name for p in self._ai],
            "stt": [p.name for p in self._stt],
        }
