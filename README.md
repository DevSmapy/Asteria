# Asteria

**AI Audio Middleware** — one audio input, many AI-powered outputs.

Asteria is a plugin-driven realtime engine: audio comes in through input adapters,
flows through an event bus, and fans out to STT, translation, LLM, and output
plugins (console, OBS file bridge, WebSocket, Chrome popup, and more).

## Principles

- **Core knows nothing** about Whisper, OBS, or HTTP — only events and interfaces
- **Everything is a plugin** (input / output / AI) or a **provider** (STT / translation / LLM)
- Asyncio event bus, YAML config, Docker-first development
- **CPU-first STT** for MVP (`faster-whisper` + `tiny` / `int8`)

## Quick start

```bash
docker compose run --rm test
docker compose run --rm dev bash -c "uv sync --all-extras --group dev && uv run asteria --help"
docker compose run --rm dev bash -c "uv sync --all-extras --group dev && uv run asteria run --config config/default.yaml"
```

Full setup guide: [docs/development/getting-started.md](docs/development/getting-started.md)

## Documentation

| Area | Link |
|------|------|
| Docs index | [docs/README.md](docs/README.md) |
| Product vision | [docs/product/vision.md](docs/product/vision.md) |
| Roadmap | [docs/product/roadmap.md](docs/product/roadmap.md) |
| Architecture | [docs/architecture/overview.md](docs/architecture/overview.md) |
| Phases | [docs/phases/](docs/phases/) |

## License

TBD
