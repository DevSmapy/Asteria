# Docker

## Images

| File | Role |
|------|------|
| `docker/Dockerfile.dev` | Dev/test image with `uv`, ffmpeg, libsndfile |
| `docker/Dockerfile` | Slim runtime image (CLI entrypoint) |

## Compose services (`compose.yaml`)

| Service | Purpose |
|---------|---------|
| `dev` | Interactive container, bind-mounts the repo |
| `test` | One-shot `uv sync` + ruff + pytest |

## Volumes

- `asteria-venv` — container virtualenv (survives rebuilds of code mount)
- `asteria-uv-cache` — uv download cache
- `asteria-models` — Whisper / HF model cache (`HF_HOME=/workspace/models`)

## Common commands

```bash
docker compose build
docker compose run --rm test
docker compose run --rm dev asteria run --config config/test.yaml
docker compose run --rm dev asteria run --config config/default.yaml
```

## Microphone note

USB/mic passthrough is host-specific and often awkward in Docker Desktop.
Prefer **file input** for reproducible demos; use host `uv`/microphone plugin when
you need live capture.
