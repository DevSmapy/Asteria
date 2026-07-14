# Config reference

YAML loaded by `asteria.config.load_config` into `AsteriaConfig` (Pydantic).

## Top-level keys

| Key | Description |
|-----|-------------|
| `stt` | STT provider settings (`provider`, `model`, `device`, `language`, …) |
| `input` | `file` / `microphone` / `none` |
| `outputs` | list of `{type, enabled, path?, url?}` — `console`, `json`, `obs` |
| `text` | `punctuation`, `timestamps`, `json_output` |
| `translation` / `summary` / `highlight` | AI feature toggles |
| `api` | REST/WS server |

Examples: [`config/default.yaml`](../../config/default.yaml), [`config/test.yaml`](../../config/test.yaml), [`config/api.yaml`](../../config/api.yaml).
