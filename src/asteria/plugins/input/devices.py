from __future__ import annotations

import sys
from dataclasses import dataclass
from typing import Any, Literal

# WDM-KS often passes check_input_settings but fails on real InputStream open
# for some physical mics (e.g. fifine on this host).
_SKIP_HOSTAPI_SUBSTRINGS = ("wdm-ks",)
HostApiFilter = Literal["mme", "all"]


@dataclass(frozen=True)
class AudioInputDevice:
    index: int
    name: str
    channels: int
    sample_rate: int
    hostapi_name: str
    is_default: bool


def _require_sounddevice() -> Any:
    try:
        import sounddevice as sd
    except ImportError as exc:
        raise RuntimeError(
            "Microphone input requires the 'sounddevice' package. "
            "Install with: uv sync --extra mic"
        ) from exc
    return sd


def _hostapi_name(sd: Any, hostapi_index: int) -> str:
    try:
        return str(sd.query_hostapis(hostapi_index).get("name", hostapi_index))
    except Exception:  # noqa: BLE001
        return str(hostapi_index)


def _skip_hostapi(name: str) -> bool:
    lowered = name.lower()
    return any(token in lowered for token in _SKIP_HOSTAPI_SUBSTRINGS)


def _matches_host_api_filter(name: str, host_api: HostApiFilter) -> bool:
    if host_api == "all":
        return True
    # PortAudio reports "MME" on Windows.
    return name.strip().lower() == "mme"


_FALLBACK_SAMPLE_RATES = (48_000, 44_100, 16_000)


def _candidate_sample_rates(native: int) -> tuple[int, ...]:
    seen: set[int] = set()
    ordered: list[int] = []
    for rate in (native, *_FALLBACK_SAMPLE_RATES):
        if rate not in seen:
            seen.add(rate)
            ordered.append(rate)
    return tuple(ordered)


def probe_input_device(
    device: int | str,
    *,
    samplerate: int,
    channels: int = 1,
    frames: int = 1024,
) -> bool:
    """Return True if a short real recording can be opened on this device."""
    sd = _require_sounddevice()
    try:
        sd.rec(
            frames,
            samplerate=samplerate,
            channels=channels,
            dtype="int16",
            device=device,
        )
        sd.wait()
        return True
    except Exception:  # noqa: BLE001
        return False


def probe_openable_sample_rate(
    device: int | str,
    native_rate: int,
    *,
    channels: int = 1,
) -> int | None:
    """Return the first openable sample rate, using the same fallback order as capture."""
    for rate in _candidate_sample_rates(native_rate):
        if probe_input_device(device, samplerate=rate, channels=channels):
            return rate
    return None


def list_input_devices(
    *,
    openable_only: bool = True,
    host_api: HostApiFilter = "mme",
) -> list[AudioInputDevice]:
    """Return host input devices that can actually be opened for capture."""
    sd = _require_sounddevice()
    devices = sd.query_devices()
    default = sd.default.device
    default_in = default[0] if isinstance(default, (list, tuple)) else default
    result: list[AudioInputDevice] = []
    for index, info in enumerate(devices):
        max_in = int(info.get("max_input_channels", 0))
        if max_in <= 0:
            continue
        hostapi_name = _hostapi_name(sd, int(info.get("hostapi", 0)))
        if _skip_hostapi(hostapi_name):
            continue
        if not _matches_host_api_filter(hostapi_name, host_api):
            continue
        channels = 1
        native = int(float(info.get("default_samplerate", 44_100)))
        if openable_only:
            sample_rate = probe_openable_sample_rate(index, native, channels=channels)
            if sample_rate is None:
                continue
        else:
            sample_rate = native
        result.append(
            AudioInputDevice(
                index=index,
                name=str(info.get("name", f"device-{index}")),
                channels=max_in,
                sample_rate=sample_rate,
                hostapi_name=hostapi_name,
                is_default=index == default_in,
            )
        )
    return result


def format_device_menu(devices: list[AudioInputDevice], *, host_api: HostApiFilter) -> str:
    lines = [
        "Available audio input devices:",
        "Enter the number in [brackets] (not the pa# index).",
    ]
    if host_api == "mme":
        lines.append(
            "Showing MME only (same mics also exist under DirectSound/WASAPI; "
            "set input.host_api: all to list them)."
        )
    else:
        lines.append("Showing all openable APIs except WDM-KS.")
    lines.append("")
    for i, device in enumerate(devices, start=1):
        marker = " (default)" if device.is_default else ""
        lines.append(
            f"  [{i}] {device.name}{marker}\n"
            f"      api={device.hostapi_name}  pa=#{device.index}  "
            f"rate={device.sample_rate}  in={device.channels}"
        )
    lines.append("")
    return "\n".join(lines)


def resolve_capture_settings(device: int | str) -> tuple[int | str, int, int]:
    """
    Return (device, capture_sample_rate, channels) verified with a real open.

    Whisper still receives 16 kHz after resampling in the microphone plugin.
    """
    sd = _require_sounddevice()
    info = sd.query_devices(device)
    max_in = int(info.get("max_input_channels", 0))
    if max_in <= 0:
        raise RuntimeError(f"Device {device!r} has no input channels")
    hostapi_name = _hostapi_name(sd, int(info.get("hostapi", 0)))
    if _skip_hostapi(hostapi_name):
        raise RuntimeError(
            f"Device {device!r} uses {hostapi_name}, which is unreliable for some mics. "
            "Pick the same mic under MME (or DirectSound/WASAPI) in the menu."
        )
    channels = 1
    native = int(float(info.get("default_samplerate", 44_100)))
    rate = probe_openable_sample_rate(device, native, channels=channels)
    if rate is not None:
        return device, rate, channels
    raise RuntimeError(
        f"Cannot open input device {device!r}. "
        "Choose another menu entry — prefer MME for physical mics."
    )


def prompt_input_device(
    *,
    host_api: HostApiFilter = "mme",
    prompt_stream: Any = None,
    input_fn: Any = None,
) -> int:
    """
    Print input devices and ask the user to pick one.

    Returns a PortAudio device index. If stdin is not interactive, returns the
    system default input device index (when present in the filtered list).
    """
    print(
        f"Probing audio input devices (host_api={host_api}; may take a few seconds)…",
        file=sys.stderr,
        flush=True,
    )
    devices = list_input_devices(openable_only=True, host_api=host_api)
    if not devices and host_api != "all":
        print(
            f"No openable {host_api.upper()} devices; retrying with host_api=all…",
            file=sys.stderr,
            flush=True,
        )
        devices = list_input_devices(openable_only=True, host_api="all")
        host_api = "all"
    if not devices:
        raise RuntimeError(
            "No openable audio input devices found. "
            "Check Windows privacy settings for microphone access."
        )

    out = prompt_stream or sys.stderr
    read = input_fn or input

    default = next((d for d in devices if d.is_default), devices[0])
    if default not in devices:
        default = devices[0]

    if not sys.stdin.isatty() and input_fn is None:
        print(
            f"No TTY; using default input device pa=#{default.index}: {default.name}",
            file=out,
            flush=True,
        )
        return default.index

    print(format_device_menu(devices, host_api=host_api), file=out, flush=True)
    print(
        f"Select [1-{len(devices)}] (Enter = default [{devices.index(default) + 1}]): ",
        file=out,
        end="",
        flush=True,
    )
    raw = str(read()).strip()
    if not raw:
        print(f"Using pa=#{default.index}: {default.name}", file=out, flush=True)
        return default.index

    try:
        choice = int(raw)
    except ValueError as exc:
        raise RuntimeError(f"Invalid device selection: {raw!r}") from exc

    if 1 <= choice <= len(devices):
        selected = devices[choice - 1]
    else:
        matches = [d for d in devices if d.index == choice]
        if len(matches) != 1:
            raise RuntimeError(
                f"Device selection out of range: {choice}. "
                f"Enter a menu number [1-{len(devices)}]."
            )
        selected = matches[0]

    resolve_capture_settings(selected.index)
    print(
        f"Using pa=#{selected.index}: {selected.name} ({selected.hostapi_name})",
        file=out,
        flush=True,
    )
    return selected.index


def should_prompt_for_device(device: int | str | None) -> bool:
    if device is None:
        return True
    if isinstance(device, str) and device.strip().lower() in {"", "ask", "prompt", "select"}:
        return True
    return False


def resample_s16_mono(pcm: Any, src_rate: int, dst_rate: int = 16_000) -> Any:
    """Backward-compatible alias; prefer ``asteria.audio.resample_s16_mono``."""
    from asteria.audio.resample import resample_s16_mono as _resample

    return _resample(pcm, src_rate, dst_rate)
