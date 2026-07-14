# Phase 01 — Audio → STT → Console

| | |
|--|--|
| Branch | `feat/mvp-01-audio-stt` |
| Tag | `v0.1.0` |

## Goals

- File + Microphone input plugins
- Faster-Whisper STT provider (+ `mock` for CI)
- Console output plugin
- `asteria run --config …`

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
