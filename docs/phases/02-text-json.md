# Phase 02 — Text processing & JSON

| | |
|--|--|
| Branch | `feat/mvp-02-text-json` |
| Tag | `v0.2.0` |

## Goals

- Punctuation + timestamp pass-through via `TextProcessingBridge`
- JSONL output plugin (`outputs: [{type: json, path: ...}]`)

## Verify

```bash
docker compose run --rm dev asteria run --config config/test.yaml
cat output/test-transcript.jsonl   # or the path in config
```

## Modules

- `asteria.audio.text_processing`
- `asteria.plugins.output.json_file`
