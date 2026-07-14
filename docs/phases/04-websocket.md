# Phase 04 — REST + WebSocket

| | |
|--|--|
| Branch | `feat/mvp-04-websocket` |
| Tag | `v0.4.0` |

## Goals

- FastAPI endpoints: `/health`, `/transcribe`, `/translate`, `/summarize`, `/latest`
- WebSocket `/live` broadcasting sentence (and AI) events

## Config

```yaml
api:
  enabled: true
  host: 0.0.0.0
  port: 8000
```

## Verify

```bash
docker compose run --rm --service-ports dev \
  asteria run --config config/api.yaml
# GET http://127.0.0.1:8000/health
# WS  ws://127.0.0.1:8000/live
```

See also [API reference](../reference/api.md).
