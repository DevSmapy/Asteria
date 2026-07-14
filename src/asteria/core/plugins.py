from __future__ import annotations

from typing import Protocol, runtime_checkable

from asteria.core.events import AudioCaptured, Transcribed


@runtime_checkable
class Plugin(Protocol):
    name: str

    async def start(self) -> None: ...

    async def stop(self) -> None: ...


@runtime_checkable
class InputPlugin(Protocol):
    name: str

    async def start(self) -> None: ...

    async def stop(self) -> None: ...


@runtime_checkable
class OutputPlugin(Protocol):
    name: str

    async def start(self) -> None: ...

    async def stop(self) -> None: ...

    async def send(self, text: str) -> None: ...


@runtime_checkable
class AIPlugin(Protocol):
    name: str

    async def start(self) -> None: ...

    async def stop(self) -> None: ...

    async def process(self, text: str) -> str: ...


@runtime_checkable
class STTProvider(Protocol):
    name: str

    async def start(self) -> None: ...

    async def stop(self) -> None: ...

    async def transcribe(self, audio: AudioCaptured) -> list[Transcribed]: ...
