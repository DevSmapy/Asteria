# Phase 06 — Translation

| | |
|--|--|
| Branch | `feat/mvp-06-translation` |
| Tag | `v0.6.0` |

## Goals

- `TranslationPlugin` AI plugin
- Providers: `echo` (prefix), `reverse` (demo). Swap via YAML later (DeepL/OpenAI…)

## Config

```yaml
translation:
  enabled: true
  provider: echo
  target_language: ko
```

Console prints `[translated/ko] …` when enabled.
