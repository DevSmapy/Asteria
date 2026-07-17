from __future__ import annotations

from pathlib import Path

from asteria.audio import pcm_chunk_size
from asteria.audio.text_processing import ensure_punctuation
from asteria.config import load_config


def test_load_default_config() -> None:
    config = load_config("config/default.yaml")
    assert config.stt.provider == "faster-whisper"
    assert config.stt.device == "cpu"
    assert config.stt.compute_type == "int8"
    assert config.outputs[0].type == "console"


def test_load_demo_live_config() -> None:
    config = load_config("config/demo-live.yaml")
    assert config.input.type == "microphone"
    assert config.input.device == "ask"
    assert config.api.enabled is True
    assert config.stt.device == "cpu"


def test_load_test_config() -> None:
    config = load_config("config/test.yaml")
    assert config.stt.provider == "mock"
    assert config.text.punctuation is True


def test_pcm_chunk_size() -> None:
    assert pcm_chunk_size(16000, 1, 1000) == 32000


def test_ensure_punctuation() -> None:
    assert ensure_punctuation("hello world") == "Hello world."
    assert ensure_punctuation("Already done!") == "Already done!"


def test_sample_fixture_exists() -> None:
    assert Path("tests/fixtures/sample.wav").exists()
