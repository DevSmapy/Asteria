from __future__ import annotations

from pathlib import Path

import pytest

from asteria.config import load_config
from asteria.core.events import SentenceCompleted
from asteria.runtime import build_engine


@pytest.mark.asyncio
async def test_file_to_mock_stt_pipeline(tmp_path: Path) -> None:
    config = load_config("config/test.yaml")
    out = tmp_path / "out.jsonl"
    # Point JSON output at temp path
    for item in config.outputs:
        if item.type == "json":
            item.path = str(out)

    sentences: list[str] = []

    engine = build_engine(config)

    async def capture(event: SentenceCompleted) -> None:
        sentences.append(event.text)

    engine.bus.subscribe(SentenceCompleted, capture)

    await engine.start()
    await engine.wait_finished()
    await engine.stop()

    assert sentences, "expected at least one SentenceCompleted"
    assert sentences[0].startswith("Hello") or "[" in sentences[0]
    assert out.exists()
    assert out.read_text(encoding="utf-8").strip()
