from __future__ import annotations

import pytest

from asteria.core import AudioCaptured, EventBus, SentenceCompleted, Transcribed


@pytest.mark.asyncio
async def test_event_bus_delivers_to_subscriber() -> None:
    bus = EventBus()
    received: list[Transcribed] = []

    async def handler(event: Transcribed) -> None:
        received.append(event)

    bus.subscribe(Transcribed, handler)
    await bus.publish(Transcribed(text="hello", is_partial=False))
    assert len(received) == 1
    assert received[0].text == "hello"


@pytest.mark.asyncio
async def test_event_bus_ignores_other_types() -> None:
    bus = EventBus()
    received: list[SentenceCompleted] = []

    async def handler(event: SentenceCompleted) -> None:
        received.append(event)

    bus.subscribe(SentenceCompleted, handler)
    await bus.publish(Transcribed(text="x"))
    assert received == []


@pytest.mark.asyncio
async def test_audio_captured_bytes() -> None:
    event = AudioCaptured(pcm_s16le=b"\x00\x01", sample_rate=16000, source="test")
    assert event.channels == 1
    assert len(event.pcm_s16le) == 2
