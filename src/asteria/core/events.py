from __future__ import annotations

from datetime import UTC, datetime
from typing import Any
from uuid import uuid4

from pydantic import BaseModel, Field


def _utcnow() -> datetime:
    return datetime.now(UTC)


def _new_id() -> str:
    return str(uuid4())


class Event(BaseModel):
    """Base event published on the Asteria event bus."""

    event_id: str = Field(default_factory=_new_id)
    timestamp: datetime = Field(default_factory=_utcnow)


class AudioCaptured(Event):
    pcm_s16le: bytes
    sample_rate: int = 16_000
    channels: int = 1
    source: str = "unknown"


class VoiceDetected(Event):
    active: bool
    source: str = "unknown"


class Transcribed(Event):
    text: str
    confidence: float | None = None
    is_partial: bool = False
    start_ms: int | None = None
    end_ms: int | None = None
    language: str | None = None
    provider: str | None = None


class SentenceCompleted(Event):
    text: str
    confidence: float | None = None
    start_ms: int | None = None
    end_ms: int | None = None
    language: str | None = None
    speaker: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class Translated(Event):
    source_text: str
    translated_text: str
    source_language: str | None = None
    target_language: str
    provider: str | None = None


class OutputGenerated(Event):
    channel: str
    payload: Any = None
    text: str | None = None


class SummaryGenerated(Event):
    summary: str
    source_text: str
    provider: str | None = None


class HighlightDetected(Event):
    highlight: str
    reason: str | None = None
    source_text: str
    provider: str | None = None
