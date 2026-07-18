# Phase 06 — Translation

| | |
|--|--|
| Branch | `feat/mvp-06-translation` |
| Tag | `v0.6.0` |

## Goals

- `TranslationPlugin` AI plugin (wired when `translation.enabled: true`)
- Providers: `echo` (language prefix), `reverse` (demo). Real APIs (DeepL/OpenAI) are later.

## Config

```yaml
translation:
  enabled: true
  provider: echo
  target_language: ko
```

| Provider | Behavior |
|----------|----------|
| `echo` | `[{target_language}] {text}` |
| `reverse` | Unicode-reversed text |

Console prints `[translated/{lang}] …` when enabled. `Translated` events are also forwarded on WebSocket `/live` when the API is up.
