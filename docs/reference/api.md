# API reference

Enabled when `api.enabled: true`.

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Liveness |
| GET | `/latest` | Last caption text |
| POST | `/transcribe` | **MVP stub** — accepts body, ignored; use `/live` |
| POST | `/translate` | **MVP stub** — echo-style |
| POST | `/summarize` | **MVP stub** — echo-style |
| WS | `/live` | JSON events: `sentence`, `translated`, `summary`, `highlight` |

Default bind: `0.0.0.0:8000`.

When the API is enabled, batch file input keeps the process alive after EOF so clients can remain connected. Stop with Ctrl+C.
