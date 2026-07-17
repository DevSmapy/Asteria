# Phase 03 — OBS output

| | |
|--|--|
| Branch | `feat/mvp-03-obs-output` |
| Tag | `v0.3.0` |

## Goals

- `OBSOutputPlugin` subscribed to `SentenceCompleted`
- Writes `output/obs_text.txt` (or configured `path`) for OBS Text “Read from file”

**MVP note:** Full obs-websocket is out of scope. File bridge is the only supported path.

## Config

```yaml
outputs:
  - type: obs
    enabled: true
    path: output/obs_text.txt
```

## Verify

```bash
docker compose run --rm dev asteria run --config config/api.yaml
# check output/obs_text.txt; point OBS Text (GDI+) → Read from file
```
