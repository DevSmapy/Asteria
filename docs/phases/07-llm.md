# Phase 07 — LLM plugins

| | |
|--|--|
| Branch | `feat/mvp-07-llm` |
| Tag | `v0.7.0` |

## Goals

- `SummaryPlugin` — rolling summary every N sentences / on stop
- `HighlightPlugin` — keyword/emphasis detection → `HighlightDetected`
- Provider field reserved for OpenAI/Claude/Ollama later (`echo` for now)

## Config

```yaml
summary:
  enabled: true
  provider: echo

highlight:
  enabled: true
  provider: echo
```

Events are also forwarded on WebSocket `/live` when the API is enabled.
