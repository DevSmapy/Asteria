# Phase 01 — Audio → STT → Console

| | |
|--|--|
| Branch | `feat/mvp-01-audio-stt` |
| Tag | `v0.1.0` |

## Goals

- File + Microphone input plugins
- Faster-Whisper STT provider on **CPU** (`tiny` / `int8`) (+ `mock` for CI)
- Console output plugin
- `asteria run --config …`

Microphone needs `uv sync --extra mic` on the host; prefer file input in Docker.
When `input.device` is `ask` (or omitted), the CLI lists host input devices and
asks which one to use before capture starts.

## Verify

```bash
docker compose run --rm test
docker compose run --rm dev asteria run --config config/test.yaml
# real model (downloads tiny):
docker compose run --rm dev asteria run --config config/default.yaml
```

## Modules

- `asteria.plugins.input.file` / `microphone`
- `asteria.stt.faster_whisper` / `mock`
- `asteria.plugins.output.console`
