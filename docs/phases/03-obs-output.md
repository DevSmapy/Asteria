# Phase 03 — OBS output

| | |
|--|--|
| Branch | `feat/mvp-03-obs-output` |
| Tag | `v0.3.0` |

## Goals

- `OBSOutputPlugin` subscribed to `SentenceCompleted`
- Tries OBS WebSocket; falls back to `output/obs_text.txt` for “Read from file” sources

## Config

```yaml
outputs:
  - type: obs
    enabled: true
    url: ws://127.0.0.1:4455
```

## Verify

```bash
docker compose run --rm dev asteria run --config config/test.yaml
# with obs enabled in a custom config; check output/obs_text.txt
```
