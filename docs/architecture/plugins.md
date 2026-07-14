# Plugins & providers

## Protocols (`asteria.core.plugins`)

- `InputPlugin` — `start` / `stop`
- `OutputPlugin` — `start` / `stop` / `send(text)`
- `AIPlugin` — `start` / `stop` / `process(text)`
- `STTProvider` — `start` / `stop` / `transcribe(audio)`

## Rules

1. Add capabilities by registering a new plugin/provider + YAML — not `if obs:` in Core.
2. Wire concrete types in `asteria.runtime_plugins`, never inside `asteria.core`.
3. Prefer event subscriptions over direct calls between plugins.
