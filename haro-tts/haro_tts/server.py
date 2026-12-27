"""Wyoming TTS server exposing a single voice, "Haro"."""

from __future__ import annotations

import asyncio
import logging
import random
from functools import partial
from pathlib import Path

from wyoming.audio import AudioChunk, AudioStart, AudioStop
from wyoming.event import Event
from wyoming.info import Attribution, Describe, Info, TtsProgram, TtsVoice
from wyoming.server import AsyncEventHandler, AsyncServer
from wyoming.tts import Synthesize

from .flavor import add_interjection
from .voice import OUT_RATE, haro_fx, load_voice, synthesize_raw

_LOGGER = logging.getLogger(__name__)
SAMPLES_PER_CHUNK = 4096
_ATTR = Attribution(name="rhasspy/piper (amy-medium) + haro filter", url="https://github.com/rhasspy/piper")

INFO = Info(
    tts=[
        TtsProgram(
            name="haro-tts",
            attribution=_ATTR,
            installed=True,
            description="Haro voice (Piper amy + robot filter)",
            version="0.1.0",
            voices=[
                TtsVoice(
                    name="Haro",
                    attribution=_ATTR,
                    installed=True,
                    description="Haro",
                    version="0.1.0",
                    languages=["en_US"],
                )
            ],
        )
    ]
)


def render(text: str, voice_path: Path, interjection_p: float, rng: random.Random) -> bytes:
    text = add_interjection(text, rng, p=interjection_p)
    if not text.strip():
        return b""
    return haro_fx(synthesize_raw(text, voice_path))


class HaroHandler(AsyncEventHandler):
    def __init__(self, voice_path: Path, interjection_p: float, rng: random.Random, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.voice_path = voice_path
        self.interjection_p = interjection_p
        self.rng = rng

    async def handle_event(self, event: Event) -> bool:
        if Describe.is_type(event.type):
            await self.write_event(INFO.event())
            return True
        if Synthesize.is_type(event.type):
            text = Synthesize.from_event(event).text or ""
            loop = asyncio.get_running_loop()
            try:
                pcm = await loop.run_in_executor(
                    None, render, text, self.voice_path, self.interjection_p, self.rng
                )
            except Exception:  # never take the server down on one bad request
                _LOGGER.exception("synthesis failed for %r", text)
                pcm = b""
            await self.write_event(AudioStart(rate=OUT_RATE, width=2, channels=1).event())
            step = SAMPLES_PER_CHUNK * 2
            for i in range(0, len(pcm), step):
                await self.write_event(
                    AudioChunk(rate=OUT_RATE, width=2, channels=1, audio=pcm[i : i + step]).event()
                )
            await self.write_event(AudioStop().event())
            return True
        return True


class HaroServer:
    def __init__(self, uri: str, voice_path: Path, interjection_p: float):
        self.voice_path = Path(voice_path)
        self.interjection_p = interjection_p
        self.rng = random.Random()
        self._server = AsyncServer.from_uri(uri)

    async def run_forever(self) -> None:
        await self._server.run(
            partial(HaroHandler, self.voice_path, self.interjection_p, self.rng)
        )

    async def stop(self) -> None:
        await self._server.stop()


def build_server(uri: str, voice_path: Path, interjection_p: float = 0.3) -> HaroServer:
    load_voice(Path(voice_path))  # preload so the first request isn't slow
    return HaroServer(uri, voice_path, interjection_p)
