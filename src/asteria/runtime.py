"""Assemble Engine from config. Concrete plugins registered without Core imports."""

from __future__ import annotations

import asyncio
import logging

from asteria.config import AsteriaConfig
from asteria.core import EventBus
from asteria.core.engine import Engine

logger = logging.getLogger(__name__)


class EngineRuntime(Engine):
    """Engine with a finish signal for batch (file) runs."""

    def __init__(self, bus: EventBus | None = None) -> None:
        super().__init__(bus=bus)
        self._finished = asyncio.Event()

    def mark_finished(self) -> None:
        self._finished.set()

    async def wait_finished(self) -> None:
        await self._finished.wait()


def build_engine(config: AsteriaConfig) -> EngineRuntime:
    """Build a runnable engine from YAML config."""
    bus = EventBus()
    engine = EngineRuntime(bus=bus)

    from asteria.runtime_plugins import register_configured_plugins

    register_configured_plugins(engine, config)
    return engine
