# Config reference

YAML loaded by `asteria.config.load_config` into `AsteriaConfig` (Pydantic).

## Top-level keys

| Key | Description |
|-----|-------------|
| `stt` | STT provider (`provider`, `model`, `device`, `language`, `compute_type`) |
| `input` | `file` / `microphone` / `none` |
| `outputs` | list of `{type, enabled, path?}` — `console`, `json`, `obs` |
| `text` | `punctuation` (heuristic), `timestamps` |
| `translation` | `enabled`, `provider` (`echo` / `reverse`), `target_language` |
| `summary` / `highlight` | AI toggles (`provider: echo` stubs) |
| `api` | REST/WS server |

Examples: [`config/default.yaml`](../../config/default.yaml), [`config/test.yaml`](../../config/test.yaml), [`config/api.yaml`](../../config/api.yaml), [`config/demo-live.yaml`](../../config/demo-live.yaml).

## STT (CPU-first)

| Field | MVP default | Notes |
|-------|-------------|--------|
| `provider` | `faster-whisper` | `mock` for CI |
| `model` | `tiny` | Use `base` for better quality on CPU; avoid `small`+ without GPU |
| `device` | `cpu` | Official path for MVP |
| `compute_type` | `int8` | Matches CPU |

Audio should be **16 kHz mono** when possible. Non-16 kHz input logs a warning; automatic resampling is not in MVP.

### Optional GPU (post-MVP)

```yaml
stt:
  provider: faster-whisper
  model: small
  device: cuda
  compute_type: float16
```

## Text processing

- `timestamps: true` — pass through STT start/end ms onto `SentenceCompleted`
- `punctuation: true` — capitalize first letter and append `.` if missing (**not** a punctuation restoration model)
- Each `Transcribed` segment becomes one `SentenceCompleted` (no linguistic sentence split)

## Outputs

| Type | Behavior |
|------|----------|
| `console` | Print captions |
| `json` | Append JSONL (`path`, default `output/transcript.jsonl`) |
| `obs` | Write latest caption to `path` (default `output/obs_text.txt`) for OBS “Read from file” |

OBS WebSocket protocol is **not** supported in MVP.

## API

When `api.enabled: true`, file input does **not** exit the process after EOF (so Chrome `/live` clients can stay connected). Stop with Ctrl+C.

Microphone input always runs until interrupted. Install with `uv sync --extra mic`.
