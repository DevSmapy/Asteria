# Events

All events subclass `asteria.core.events.Event` (Pydantic) with `event_id` and `timestamp`.

| Event | Meaning |
|-------|---------|
| `AudioCaptured` | PCM s16le chunk from an input plugin |
| `VoiceDetected` | VAD signal (reserved) |
| `Transcribed` | Raw STT hypothesis (partial or final) |
| `SentenceCompleted` | finalized sentence for outputs/AI |
| `Translated` | translation of a sentence |
| `SummaryGenerated` | rolling summary |
| `HighlightDetected` | keyword/importance hit |
| `OutputGenerated` | ack that an output channel emitted |

Publish via `await bus.publish(event)`. Handlers are awaited concurrently.
