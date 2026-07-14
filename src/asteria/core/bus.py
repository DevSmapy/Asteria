from __future__ import annotations

import asyncio
from collections import defaultdict
from collections.abc import Awaitable, Callable
from typing import Any, TypeVar

from asteria.core.events import Event

T = TypeVar("T", bound=Event)
Handler = Callable[[Any], Awaitable[None]]


class EventBus:
    """Async publish/subscribe bus. Core modules talk only through events."""

    def __init__(self) -> None:
        self._handlers: dict[type[Event], list[Handler]] = defaultdict(list)

    def subscribe(self, event_type: type[T], handler: Callable[[T], Awaitable[None]]) -> None:
        self._handlers[event_type].append(handler)  # type: ignore[arg-type]

    def unsubscribe(self, event_type: type[T], handler: Callable[[T], Awaitable[None]]) -> None:
        handlers = self._handlers.get(event_type, [])
        if handler in handlers:  # type: ignore[operator]
            handlers.remove(handler)  # type: ignore[arg-type]

    async def publish(self, event: Event) -> None:
        handlers = list(self._handlers.get(type(event), []))
        if type(event) is not Event:
            handlers.extend(self._handlers.get(Event, []))
        if not handlers:
            return
        await asyncio.gather(*(handler(event) for handler in handlers))
