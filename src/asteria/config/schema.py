from __future__ import annotations

from pathlib import Path
from typing import Any, Literal

import yaml
from pydantic import BaseModel, Field


class STTConfig(BaseModel):
    provider: str = "faster-whisper"
    model: str = "tiny"
    device: str = "cpu"
    language: str | None = "en"
    compute_type: str = "int8"
    # Streaming/mic chunks: keep false. Silero VAD often wipes short live chunks.
    vad_filter: bool = False


class TranslationConfig(BaseModel):
    enabled: bool = False
    provider: str = "echo"
    target_language: str = "en"


class SummaryConfig(BaseModel):
    enabled: bool = False
    provider: str = "echo"


class HighlightConfig(BaseModel):
    enabled: bool = False
    provider: str = "echo"


class InputConfig(BaseModel):
    type: Literal["file", "microphone", "none"] = "file"
    path: str | None = None
    device: int | str | None = None
    chunk_ms: int = 1000
    # Menu filter when device=ask. "mme" avoids duplicate DS/WASAPI/WDM entries.
    # DirectSound/WASAPI usually work too; use "all" to list every openable API.
    host_api: Literal["mme", "all"] = "mme"


class OutputConfig(BaseModel):
    type: str
    path: str | None = None
    url: str | None = None
    enabled: bool = True


class APIConfig(BaseModel):
    enabled: bool = False
    host: str = "0.0.0.0"
    port: int = 8000


class TextProcessingConfig(BaseModel):
    punctuation: bool = False
    timestamps: bool = True


class AsteriaConfig(BaseModel):
    stt: STTConfig = Field(default_factory=STTConfig)
    translation: TranslationConfig = Field(default_factory=TranslationConfig)
    summary: SummaryConfig = Field(default_factory=SummaryConfig)
    highlight: HighlightConfig = Field(default_factory=HighlightConfig)
    input: InputConfig = Field(default_factory=InputConfig)
    outputs: list[OutputConfig] = Field(default_factory=lambda: [OutputConfig(type="console")])
    api: APIConfig = Field(default_factory=APIConfig)
    text: TextProcessingConfig = Field(default_factory=TextProcessingConfig)
    extra: dict[str, Any] = Field(default_factory=dict)


def load_config(path: str | Path) -> AsteriaConfig:
    config_path = Path(path)
    raw = yaml.safe_load(config_path.read_text(encoding="utf-8")) or {}
    return AsteriaConfig.model_validate(raw)
