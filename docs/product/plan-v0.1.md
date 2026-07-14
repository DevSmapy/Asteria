좋다. 나는 이 프로젝트를 단순히 **"Whisper를 감싼 래퍼"**로 만들지는 않을 것 같아.

네가 바이브코딩(Cursor AI)을 사용할 거라면, **처음부터 플랫폼 독립적인 AI 엔진**으로 설계하는 것이 훨씬 좋다.

프로젝트 이름도 임시로 하나 붙여보자.

> **Project Codename : Asteria**
> *AI Streaming Transcription Engine & Realtime Intelligent Assistant*

---

# Asteria Engine 기획서 v0.1

## 1. 프로젝트 목표

Asteria는 **실시간 오디오를 입력받아 AI를 이용한 다양한 기능을 제공하는 코어 엔진**이다.

초기 목표는 실시간 자막(STT)이지만,
장기적으로는 AI 방송 보조 플랫폼을 목표로 한다.

핵심 원칙은

> **"입력은 오디오 하나, 출력은 원하는 형태 모두."**

---

# 2. 전체 구조

```text
                 Audio Input
                      │
──────────────────────────────────────────
        Input Adapter Layer
──────────────────────────────────────────
 OBS
 Browser
 Microphone
 File
 Virtual Audio Cable
 RTMP
──────────────────────────────────────────
                      │
                      ▼
           Audio Processing Layer
──────────────────────────────────────────
 Voice Activity Detection
 Noise Reduction
 Audio Chunking
 Sample Rate Conversion
──────────────────────────────────────────
                      │
                      ▼
               STT Engine Layer
──────────────────────────────────────────
 Whisper.cpp
 Faster-Whisper
 Whisper Live
 OpenAI API
 Deepgram
 Google STT
──────────────────────────────────────────
                      │
                      ▼
             Text Processing Layer
──────────────────────────────────────────
 Sentence Merge
 Punctuation
 Timestamp
 Speaker Detection
 Confidence Score
──────────────────────────────────────────
                      │
                      ▼
              AI Processing Layer
──────────────────────────────────────────
 Translation
 Summary
 Highlight Detection
 Keyword Extraction
 Moderation
 LLM Rewrite
──────────────────────────────────────────
                      │
                      ▼
              Output Adapter Layer
──────────────────────────────────────────
 OBS
 Browser Overlay
 REST API
 WebSocket
 Subtitle
 JSON
 CLI
 File
```

---

# 3. 핵심 철학

## 모든 기능은 Plugin 형태

절대로

```python
if obs:
    ...
```

같은 코드를 작성하지 않는다.

항상

```text
Core

↓

Plugin
```

으로 구성한다.

---

예를 들어

```
Input Plugin

OBS Input

Browser Input

File Input

Microphone Input
```

---

Output도

```
Output Plugin

OBS Output

Subtitle Output

REST Output

Browser Output

Discord Output
```

---

AI도

```
AI Plugin

Translation

Summary

Highlight

Profanity

QA

Keyword
```

---

즉

Core는

**아무 것도 모른다.**

---

# 4. 디렉토리 구조

```
asteria/

    core/

    audio/

    stt/

    llm/

    plugins/

        input/

        output/

        ai/

    api/

    ui/

    config/

    models/

    tests/
```

---

# 5. Core Event System

Core는 이벤트만 발행한다.

```
AudioCaptured

↓

VoiceDetected

↓

Transcribed

↓

SentenceCompleted

↓

Translated

↓

OutputGenerated
```

이벤트 기반으로 만들면

OBS도

브라우저도

CLI도

모두 동일한 코드를 사용한다.

---

# 6. Plugin 인터페이스

Input

```python
class InputPlugin:

    async def start():

    async def stop()
```

Output

```python
class OutputPlugin:

    async def send(text)
```

AI

```python
class AIPlugin:

    async def process(text)
```

Cursor AI가 구현하기 쉬운 구조다.

---

# 7. STT Provider

처음부터 여러 엔진을 지원한다.

```
Whisper.cpp

Faster Whisper

OpenAI Whisper API

Google STT

Azure STT

Deepgram
```

사용자는

```
provider:
    whispercpp
```

만 바꾸면 된다.

---

# 8. Translation Provider

동일하다.

```
OpenAI

Gemini

DeepL

NLLB

Google Translate
```

---

# 9. LLM Provider

```
OpenAI

Claude

Gemini

Ollama

LM Studio
```

---

# 10. Output

모든 Output은 동일한 이벤트를 받는다.

예를 들어

OBS Plugin은

```
SentenceCompleted

↓

OBS Text Source 변경
```

브라우저는

```
SentenceCompleted

↓

Overlay
```

SRT는

```
SentenceCompleted

↓

Subtitle 저장
```

---

# 11. API

Core는 REST와 WebSocket을 둘 다 지원한다.

예를 들어

```
POST

/transcribe
```

```
POST

/translate
```

```
POST

/summarize
```

그리고

```
WebSocket

/live
```

실시간 이벤트 송출.

---

# 12. Config

모든 기능은 YAML.

예를 들어

```yaml
stt:

  provider: faster-whisper

translation:

  enabled: true

  provider: deepl

summary:

  enabled: false

highlight:

  enabled: true
```

---

# 13. MVP

Cursor에게는 이것만 먼저 만들라고 시킨다.

## Step 1

오디오 입력

↓

Whisper

↓

문장 출력

---

## Step 2

문장부호

↓

Timestamp

↓

JSON

---

## Step 3

Plugin

OBS Output

---

## Step 4

WebSocket

---

## Step 5

Chrome Extension

---

## Step 6

Translation

---

## Step 7

LLM

---

# 14. 앞으로 추가될 기능

* Speaker Diarization
* Emotion Detection
* Clip Detection
* Live Translation
* AI Meeting Minutes
* Podcast Transcript
* Subtitle Editor
* Voice Commands
* TTS
* Avatar Integration

---

# 15. Cursor AI를 위한 개발 원칙

이 부분은 가장 중요하다. Cursor에게 아래 원칙을 명확히 전달하면, 유지보수하기 쉬운 구조를 만들 가능성이 높아진다.

1. **Clean Architecture**를 따른다. UI, Core, Plugin, Provider 계층을 명확히 분리한다.
2. **의존성 역전(DIP)**을 적용한다. Core는 Whisper나 OBS를 직접 참조하지 않고 인터페이스만 의존한다.
3. **비동기(asyncio)** 기반으로 구현하여 오디오 입력, STT, 번역, 출력이 병렬로 동작하도록 한다.
4. **Provider 패턴**을 사용해 STT, 번역, LLM 엔진을 쉽게 교체할 수 있게 한다.
5. **Plugin Discovery**를 지원하여 새로운 입력·출력 플러그인을 코드 수정 없이 추가할 수 있게 한다.
6. **이벤트 버스(Event Bus)**를 중심으로 데이터가 흐르게 하여 각 모듈의 결합도를 낮춘다.
7. **타입 힌트와 Pydantic**을 적극 활용해 설정과 이벤트 모델을 검증한다.
8. **pytest 기반 테스트**를 기본으로 작성하며, CI에서 자동 실행할 수 있도록 설계한다.
9. **Docker 개발 환경**과 **uv** 기반 패키지 관리를 기본으로 한다.
10. **Python을 Core 언어**로 선택하고, 플랫폼별 인터페이스(OBS 플러그인, 브라우저 확장 등)는 각각 적합한 언어(C++, TypeScript 등)로 구현하되 모두 동일한 Core API를 사용하도록 한다.

---

## 내가 마지막으로 추가하고 싶은 방향

이 프로젝트는 **'실시간 자막 엔진'**보다 **'AI Audio Middleware'**라는 정체성을 갖는 것이 장기적으로 훨씬 강력하다.

즉, Asteria는 "Whisper를 실행하는 프로그램"이 아니라, **오디오를 입력받아 다양한 AI 기능을 조합해 어떤 애플리케이션에도 연결할 수 있는 플랫폼**이 되는 것이다. 그러면 OBS 플러그인과 브라우저 확장뿐 아니라 Discord 봇, Zoom 보조 도구, 팟캐스트 편집기, 회의 기록 시스템 등으로도 자연스럽게 확장할 수 있고, 프로젝트의 기술적 가치와 포트폴리오 가치도 크게 높아질 것이다.
