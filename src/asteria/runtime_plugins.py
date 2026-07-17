"""Wire concrete plugins/providers from config (outside Core)."""

from __future__ import annotations

import logging

from asteria.config import AsteriaConfig
from asteria.runtime import EngineRuntime

logger = logging.getLogger(__name__)


def register_configured_plugins(engine: EngineRuntime, config: AsteriaConfig) -> None:
    # Text bridge first so Transcribed → SentenceCompleted is always wired.
    from asteria.audio.text_processing import TextProcessingBridge

    TextProcessingBridge(engine.bus, config.text)
    _register_stt(engine, config)
    _register_outputs(engine, config)
    _register_ai(engine, config)
    _register_input(engine, config)
    _register_api(engine, config)


def _register_stt(engine: EngineRuntime, config: AsteriaConfig) -> None:
    provider_name = config.stt.provider
    if provider_name in {"mock", "echo"}:
        from asteria.stt.mock import MockSTTProvider

        engine.register_stt(MockSTTProvider(engine.bus, language=config.stt.language))
        return
    if provider_name == "faster-whisper":
        from asteria.stt.faster_whisper import FasterWhisperProvider

        engine.register_stt(
            FasterWhisperProvider(
                engine.bus,
                model=config.stt.model,
                device=config.stt.device,
                compute_type=config.stt.compute_type,
                language=config.stt.language,
                vad_filter=config.stt.vad_filter,
            )
        )
        return
    raise ValueError(f"Unknown STT provider: {provider_name}")


def _register_outputs(engine: EngineRuntime, config: AsteriaConfig) -> None:
    from asteria.plugins.output.console import ConsoleOutputPlugin
    from asteria.plugins.output.json_file import JSONFileOutputPlugin
    from asteria.plugins.output.obs import OBSOutputPlugin

    for out in config.outputs:
        if not out.enabled:
            continue
        if out.type == "console":
            engine.register_output(ConsoleOutputPlugin(engine.bus))
        elif out.type == "json":
            engine.register_output(
                JSONFileOutputPlugin(engine.bus, path=out.path or "output/transcript.jsonl")
            )
        elif out.type == "obs":
            engine.register_output(
                OBSOutputPlugin(engine.bus, path=out.path or "output/obs_text.txt")
            )
        else:
            raise ValueError(f"Unknown output type: {out.type}")


def _register_ai(engine: EngineRuntime, config: AsteriaConfig) -> None:
    if config.translation.enabled:
        from asteria.plugins.ai.translation import TranslationPlugin

        engine.register_ai(
            TranslationPlugin(
                engine.bus,
                provider=config.translation.provider,
                target_language=config.translation.target_language,
            )
        )
    if config.summary.enabled:
        from asteria.plugins.ai.summary import SummaryPlugin

        engine.register_ai(SummaryPlugin(engine.bus, provider=config.summary.provider))
    if config.highlight.enabled:
        from asteria.plugins.ai.highlight import HighlightPlugin

        engine.register_ai(HighlightPlugin(engine.bus, provider=config.highlight.provider))


def _register_input(engine: EngineRuntime, config: AsteriaConfig) -> None:
    if config.input.type == "none":

        class _IdleInput:
            name = "idle"

            async def start(self) -> None:
                engine.mark_finished()

            async def stop(self) -> None:
                return None

        engine.register_input(_IdleInput())
        return

    if config.input.type == "file":
        from asteria.plugins.input.file import FileInputPlugin

        if not config.input.path:
            raise ValueError("input.path is required for file input")
        # When the API is up, keep the process alive after EOF so /live clients
        # can stay connected (Ctrl+C to stop). Batch runs still auto-finish.
        on_complete = None if config.api.enabled else engine.mark_finished
        engine.register_input(
            FileInputPlugin(
                engine.bus,
                path=config.input.path,
                chunk_ms=config.input.chunk_ms,
                on_complete=on_complete,
            )
        )
        return

    if config.input.type == "microphone":
        from asteria.plugins.input.microphone import MicrophoneInputPlugin

        # Normal mic runs until Ctrl+C; fatal capture errors finish batch-style runs.
        on_complete = None if config.api.enabled else engine.mark_finished
        engine.register_input(
            MicrophoneInputPlugin(
                engine.bus,
                device=config.input.device,
                chunk_ms=config.input.chunk_ms,
                host_api=config.input.host_api,
                on_complete=on_complete,
            )
        )
        return

    raise ValueError(f"Unknown input type: {config.input.type}")


def _register_api(engine: EngineRuntime, config: AsteriaConfig) -> None:
    if not config.api.enabled:
        return
    from asteria.api.server import APIServerPlugin

    engine.register_output(
        APIServerPlugin(engine.bus, host=config.api.host, port=config.api.port)
    )
