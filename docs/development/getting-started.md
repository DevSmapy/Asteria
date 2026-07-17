# Getting started

Asteria’s supported development path is **Docker Compose**. You do not need a
local Python install to contribute.

## Prerequisites

- Docker Engine or Docker Desktop
- Git

## Clone & verify

```bash
git clone <repo-url> Asteria
cd Asteria
docker compose run --rm test
```

That builds `docker/Dockerfile.dev`, syncs dependencies with `uv`, runs `ruff`,
and runs `pytest` via `uv run` (reliable on Windows Docker Desktop).

## Interactive shell

```bash
docker compose run --rm dev
# inside the container:
uv sync --all-extras --group dev
uv run asteria info
uv run asteria run --config config/test.yaml
```

## CPU captions (file → Whisper)

Default config uses **CPU** Faster-Whisper (`tiny` / `int8`). First run downloads the model.

```bash
docker compose run --rm dev bash -c "uv sync --all-extras --group dev && uv run asteria run --config config/default.yaml"
```

Prefer **16 kHz mono** WAV. For better quality on CPU, set `stt.model: base` in YAML.

## Live demo (API + Chrome popup)

```bash
# publish port 8000 to the host
docker compose run --rm --service-ports dev bash -c "uv sync --all-extras --group dev && uv run asteria run --config config/api.yaml"
```

1. Open Chrome → Extensions → Developer mode → **Load unpacked** → `extensions/chrome`
2. Open the extension popup → Connect to `ws://127.0.0.1:8000/live`
3. Captions appear while the popup stays open (this is a **popup**, not a page overlay)

OBS: add a Text (GDI+) source → **Read from file** → `output/obs_text.txt` (created when OBS output is enabled).

## Host microphone (optional)

Docker usually cannot reach the host mic. On the host with `uv`:

```bash
uv sync --extra stt --extra mic --extra api --group dev
uv run asteria run --config config/demo-live.yaml
```

On start, Asteria lists audio **input** devices and asks which to use
(`input.device: ask` in `demo-live.yaml`). Pick a number, or press Enter for the
Windows default. To skip the menu later, set e.g. `device: 1` in the YAML.

Latency on CPU is expected; the capture queue keeps recording while Whisper catches up.

## Host Python (optional)

```bash
uv sync --all-extras --group dev
uv run pytest -q
```

Docker remains the path documented for onboarding and CI.

Next: [Docker details](docker.md) · [Config reference](../reference/config.md) · [Phase 00](../phases/00-bootstrap.md)
