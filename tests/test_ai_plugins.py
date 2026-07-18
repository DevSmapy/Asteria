from __future__ import annotations

import pytest

from asteria.config import AsteriaConfig, TranslationConfig
from asteria.core.events import Translated
from asteria.plugins.ai.translation import TranslationPlugin
from asteria.runtime import EngineRuntime


@pytest.mark.asyncio
async def test_translation_plugin_echo() -> None:
    engine = EngineRuntime()
    plugin = TranslationPlugin(engine.bus, provider="echo", target_language="ko")
    engine.register_ai(plugin)

    got: list[Translated] = []

    async def capture(event: Translated) -> None:
        got.append(event)

    engine.bus.subscribe(Translated, capture)
    await plugin.start()
    from asteria.core.events import SentenceCompleted

    await engine.bus.publish(SentenceCompleted(text="hello"))
    await plugin.stop()

    assert len(got) == 1
    assert got[0].translated_text == "[ko] hello"


@pytest.mark.asyncio
async def test_translation_plugin_reverse() -> None:
    engine = EngineRuntime()
    plugin = TranslationPlugin(engine.bus, provider="reverse", target_language="ko")
    engine.register_ai(plugin)

    got: list[Translated] = []

    async def capture(event: Translated) -> None:
        got.append(event)

    engine.bus.subscribe(Translated, capture)
    await plugin.start()
    from asteria.core.events import SentenceCompleted

    await engine.bus.publish(SentenceCompleted(text="hello"))
    await plugin.stop()

    assert len(got) == 1
    assert got[0].translated_text == "olleh"


def test_config_translation_defaults() -> None:
    cfg = AsteriaConfig(translation=TranslationConfig(enabled=True, target_language="ja"))
    assert cfg.translation.enabled is True
    assert cfg.translation.target_language == "ja"
