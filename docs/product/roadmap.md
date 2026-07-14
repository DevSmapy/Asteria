# Roadmap

Trunk-based development on `main`. Each MVP step is a short-lived feature branch.

| Branch | Tag | Theme |
|--------|-----|--------|
| `chore/bootstrap` | `v0.0.1` | Scaffold, docs, Docker, EventBus |
| `feat/mvp-01-audio-stt` | `v0.1.0` | File/Mic → Faster-Whisper → Console |
| `feat/mvp-02-text-json` | `v0.2.0` | Punctuation, timestamps, JSONL |
| `feat/mvp-03-obs-output` | `v0.3.0` | OBS text bridge |
| `feat/mvp-04-websocket` | `v0.4.0` | REST + `/live` WebSocket |
| `feat/mvp-05-chrome-ext` | `v0.5.0` | Chrome overlay extension |
| `feat/mvp-06-translation` | `v0.6.0` | Translation AI plugin |
| `feat/mvp-07-llm` | `v0.7.0` | Summary / Highlight LLM plugins |

PR checklist: tests green via `docker compose run --rm test`, and the matching
`docs/phases/` page updated.
