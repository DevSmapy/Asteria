# Architecture overview

```text
Input Plugin → AudioCaptured → STT Provider → Transcribed
                                        ↓
                              TextProcessingBridge
                                        ↓
                               SentenceCompleted
                        ↙         ↓         ↘
                 Output plugins  AI plugins  API /live
```

## Layers

| Layer | Package | Responsibility |
|-------|---------|----------------|
| Core | `asteria.core` | EventBus, Engine, protocols, events only |
| Audio | `asteria.audio` | Chunk helpers, text processing bridge |
| STT | `asteria.stt` | Providers (mock, faster-whisper) |
| Plugins | `asteria.plugins.*` | Input / output / AI implementations |
| API | `asteria.api` | FastAPI REST + WebSocket |
| Runtime | `asteria.runtime*` | Config → wiring (outside Core) |

Core never imports Whisper, OBS, FastAPI, or Chrome code.
