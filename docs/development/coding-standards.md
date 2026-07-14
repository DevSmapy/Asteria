# Coding standards

1. **Clean Architecture** — UI/API, Core, plugins, providers stay separated.
2. **DIP** — Core depends on protocols only.
3. **asyncio** — I/O and STT calls should not block the loop (`asyncio.to_thread` for heavy work).
4. **Provider pattern** — swap STT/LLM via config.
5. **Event bus** — prefer events over hard dependencies between plugins.
6. **Pydantic** — configs and events are validated models.
7. **pytest** — unit-test bus/config; integration-test pipelines with `mock` STT.
8. **No model binaries in git** — store under `models/` (ignored except `.gitkeep`).
9. **Ruff** for lint; keep type hints on public APIs.
