# API reference

Enabled when `api.enabled: true`.

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Liveness |
| GET | `/latest` | Last caption text |
| POST | `/transcribe` | Stub accept |
| POST | `/translate` | Echo-style translate |
| POST | `/summarize` | Echo-style summary |
| WS | `/live` | JSON events: `sentence`, `translated`, `summary`, `highlight` |

Default bind: `0.0.0.0:8000`.
