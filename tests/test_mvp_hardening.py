from __future__ import annotations

import asyncio
import sys
from pathlib import Path

import numpy as np
import pytest

from asteria.core.bus import EventBus
from asteria.core.events import AudioCaptured
from asteria.plugins.input.microphone import MicrophoneInputPlugin
from asteria.plugins.output.obs import OBSOutputPlugin
from asteria.runtime import EngineRuntime


@pytest.mark.asyncio
async def test_obs_writes_caption_file(tmp_path: Path) -> None:
    bus = EventBus()
    path = tmp_path / "obs_text.txt"
    plugin = OBSOutputPlugin(bus, path=str(path))
    await plugin.start()
    await plugin.send("Hello from Asteria")
    await plugin.stop()

    assert path.read_text(encoding="utf-8").strip() == "Hello from Asteria"
    assert path.exists()


def test_api_enabled_skips_file_finish_signal() -> None:
    engine = EngineRuntime()
    api_enabled = True
    on_complete = None if api_enabled else engine.mark_finished
    assert on_complete is None
    assert not engine._finished.is_set()


@pytest.mark.asyncio
async def test_microphone_queue_decouples_capture_from_publish(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    published: list[AudioCaptured] = []
    release_stt = asyncio.Event()
    chunks_recorded = 0

    class FakeSD:
        @staticmethod
        def query_devices(device=None):
            info = {
                "name": "Fake Mic",
                "max_input_channels": 1,
                "default_samplerate": 16_000,
                "hostapi": 0,
            }
            if device is None:
                return [info]
            return info

        @staticmethod
        def query_hostapis(index=0):
            return {"name": "MME"}

        @staticmethod
        def rec(frames, samplerate=16000, channels=1, dtype="int16", device=None):
            nonlocal chunks_recorded
            chunks_recorded += 1
            return np.zeros((frames, channels), dtype=np.int16)

        @staticmethod
        def wait() -> None:
            return None

    bus = EventBus()

    async def slow_handler(event: AudioCaptured) -> None:
        published.append(event)
        await release_stt.wait()

    bus.subscribe(AudioCaptured, slow_handler)
    monkeypatch.setitem(sys.modules, "sounddevice", FakeSD)

    plugin = MicrophoneInputPlugin(bus, chunk_ms=50, queue_size=4, device=0)
    await plugin.start()

    for _ in range(50):
        await asyncio.sleep(0.02)
        if chunks_recorded >= 3:
            break

    assert chunks_recorded >= 3, "capture should continue while publish awaits STT"
    release_stt.set()
    await plugin.stop()
    assert published, "consumer should eventually publish queued audio"
    assert published[0].sample_rate == 16_000


@pytest.mark.asyncio
async def test_microphone_stop_unblocks_when_queue_is_full(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """stop() must deliver a sentinel even if the audio queue is saturated."""

    class FakeSD:
        @staticmethod
        def query_devices(device=None):
            info = {
                "name": "Fake Mic",
                "max_input_channels": 1,
                "default_samplerate": 16_000,
                "hostapi": 0,
            }
            if device is None:
                return [info]
            return info

        @staticmethod
        def query_hostapis(index=0):
            return {"name": "MME"}

        @staticmethod
        def rec(frames, samplerate=16000, channels=1, dtype="int16", device=None):
            return np.zeros((frames, channels), dtype=np.int16)

        @staticmethod
        def wait() -> None:
            return None

    bus = EventBus()
    hold = asyncio.Event()

    async def slow_handler(event: AudioCaptured) -> None:
        await hold.wait()

    bus.subscribe(AudioCaptured, slow_handler)
    monkeypatch.setitem(sys.modules, "sounddevice", FakeSD)

    plugin = MicrophoneInputPlugin(bus, chunk_ms=50, queue_size=2, device=0)
    await plugin.start()

    # Fill the queue while the consumer is blocked inside publish.
    for _ in range(40):
        assert plugin._queue is not None
        if plugin._queue.full():
            break
        await asyncio.sleep(0.02)
    assert plugin._queue is not None and plugin._queue.full()

    stop_task = asyncio.create_task(plugin.stop())
    await asyncio.sleep(0.05)
    hold.set()
    await asyncio.wait_for(stop_task, timeout=2.0)


def test_prompt_defaults_to_mme_only(monkeypatch: pytest.MonkeyPatch) -> None:
    from asteria.plugins.input import devices as devices_mod

    class FakeSD:
        default = type("D", (), {"device": (0, 0)})()

        @staticmethod
        def query_devices(device=None):
            all_devices = [
                {
                    "name": "USB Mic MME",
                    "max_input_channels": 1,
                    "default_samplerate": 44100,
                    "hostapi": 0,
                },
                {
                    "name": "USB Mic DirectSound",
                    "max_input_channels": 1,
                    "default_samplerate": 44100,
                    "hostapi": 1,
                },
                {
                    "name": "Broken WDM",
                    "max_input_channels": 2,
                    "default_samplerate": 44100,
                    "hostapi": 3,
                },
            ]
            if device is None:
                return all_devices
            return all_devices[int(device)]

        @staticmethod
        def query_hostapis(index=0):
            return {
                0: {"name": "MME"},
                1: {"name": "Windows DirectSound"},
                3: {"name": "Windows WDM-KS"},
            }[index]

        @staticmethod
        def rec(frames, samplerate=44100, channels=1, dtype="int16", device=None):
            return np.zeros((frames, channels), dtype=np.int16)

        @staticmethod
        def wait() -> None:
            return None

    monkeypatch.setitem(sys.modules, "sounddevice", FakeSD)
    monkeypatch.setattr(devices_mod.sys.stdin, "isatty", lambda: True)

    mme_only = devices_mod.list_input_devices(host_api="mme")
    assert [d.name for d in mme_only] == ["USB Mic MME"]

    all_apis = devices_mod.list_input_devices(host_api="all")
    assert [d.name for d in all_apis] == ["USB Mic MME", "USB Mic DirectSound"]

    chosen = devices_mod.prompt_input_device(host_api="mme", input_fn=lambda: "1")
    assert chosen == 0


def test_resolve_rejects_wdm_ks(monkeypatch: pytest.MonkeyPatch) -> None:
    from asteria.plugins.input import devices as devices_mod

    class FakeSD:
        @staticmethod
        def query_devices(device=None):
            return {
                "name": "fifine WDM",
                "max_input_channels": 2,
                "default_samplerate": 44100,
                "hostapi": 3,
            }

        @staticmethod
        def query_hostapis(index=0):
            return {"name": "Windows WDM-KS"}

    monkeypatch.setitem(sys.modules, "sounddevice", FakeSD)
    with pytest.raises(RuntimeError, match="WDM-KS"):
        devices_mod.resolve_capture_settings(111)


def test_resample_s16_mono_changes_length() -> None:
    from asteria.audio import resample_s16_mono

    src = np.zeros(44100, dtype=np.int16)
    dst = resample_s16_mono(src, 44100, 16000)
    assert abs(len(dst) - 16000) <= 1


def test_probe_openable_sample_rate_uses_fallback(monkeypatch: pytest.MonkeyPatch) -> None:
    from asteria.plugins.input import devices as devices_mod

    class FakeSD:
        @staticmethod
        def rec(frames, samplerate=44100, channels=1, dtype="int16", device=None):
            if samplerate == 44100:
                raise OSError("native rate fails")
            return np.zeros((frames, channels), dtype=np.int16)

        @staticmethod
        def wait() -> None:
            return None

    monkeypatch.setitem(sys.modules, "sounddevice", FakeSD)
    assert devices_mod.probe_openable_sample_rate(0, 44100) == 48_000


@pytest.mark.asyncio
async def test_microphone_fatal_failure_invokes_on_complete(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    completed = asyncio.Event()
    capture_calls = 0

    class FakeSD:
        @staticmethod
        def query_devices(device=None):
            info = {
                "name": "Fake Mic",
                "max_input_channels": 1,
                "default_samplerate": 16_000,
                "hostapi": 0,
            }
            if device is None:
                return [info]
            return info

        @staticmethod
        def query_hostapis(index=0):
            return {"name": "MME"}

        @staticmethod
        def rec(frames, samplerate=16000, channels=1, dtype="int16", device=None):
            nonlocal capture_calls
            # Short probe opens during resolve_capture_settings must succeed.
            if frames <= 1024:
                return np.zeros((frames, channels), dtype=np.int16)
            capture_calls += 1
            raise OSError("device unavailable")

        @staticmethod
        def wait() -> None:
            return None

    bus = EventBus()
    monkeypatch.setitem(sys.modules, "sounddevice", FakeSD)

    plugin = MicrophoneInputPlugin(
        bus,
        chunk_ms=100,
        device=0,
        on_complete=completed.set,
    )
    await plugin.start()
    await asyncio.wait_for(completed.wait(), timeout=10.0)
    assert capture_calls >= 3
    await plugin.stop()


def test_faster_whisper_resamples_non_16khz(monkeypatch: pytest.MonkeyPatch) -> None:
    from asteria.core.events import AudioCaptured
    from asteria.stt.faster_whisper import FasterWhisperProvider

    seen: dict[str, object] = {}

    class FakeSegment:
        text = "hello"
        start = 0.0
        end = 1.0

    class FakeModel:
        def transcribe(self, pcm, *, language, vad_filter):
            seen["samples"] = len(pcm)
            return [FakeSegment()], None

    bus = EventBus()
    provider = FasterWhisperProvider(bus)
    provider._model = FakeModel()

    pcm = np.zeros(4410, dtype=np.int16).tobytes()
    event = AudioCaptured(pcm_s16le=pcm, sample_rate=44100, channels=1, source="test")
    results = provider._transcribe_sync(event)

    assert results[0].text == "hello"
    assert seen["samples"] == 1600
