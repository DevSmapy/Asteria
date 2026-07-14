# Phase 05 — Chrome extension

| | |
|--|--|
| Branch | `feat/mvp-05-chrome-ext` |
| Tag | `v0.5.0` |

## Goals

- MV3 extension under `extensions/chrome/`
- Popup connects to Asteria `ws://127.0.0.1:8000/live` and shows captions

## Load unpacked

1. Start Asteria with `api.enabled: true`
2. Chrome → Extensions → Developer mode → Load unpacked → select `extensions/chrome`
3. Open the popup, click Connect

## Files

- `manifest.json`, `popup.html`, `popup.js`, `background.js`
