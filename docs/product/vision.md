# Vision

Asteria is **AI Audio Middleware**.

Not “a Whisper GUI”, but a platform that accepts one audio stream and fans it out
into many AI capabilities and application adapters:

- Live captions / subtitles
- Translation
- Summaries and highlights
- OBS and browser overlays
- Meeting notes, podcast tooling, Discord/Zoom assistants (future)

## Principle

> One audio input. Outputs in whatever form you need.

## Core ideas

1. **Event bus** — Core publishes events; nothing hard-codes OBS or Whisper.
2. **Plugins** — input / output / AI modules are hot-swappable.
3. **Providers** — STT, translation, and LLM engines are replaceable behind interfaces.
4. **Docker-first development** — contributors share the same environment via Compose.
