import asyncio
import socket

import pytest
from wyoming.audio import AudioChunk, AudioStart, AudioStop
from wyoming.client import AsyncTcpClient
from wyoming.info import Describe, Info
from wyoming.tts import Synthesize

from haro_tts.server import build_server

pytestmark = pytest.mark.slow


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@pytest.fixture
async def server(voice_path):
    port = free_port()
    srv = build_server(f"tcp://127.0.0.1:{port}", voice_path, interjection_p=0.0)
    task = asyncio.create_task(srv.run_forever())
    for _ in range(50):
        try:
            async with AsyncTcpClient("127.0.0.1", port):
                break
        except OSError:
            await asyncio.sleep(0.05)
    yield port
    task.cancel()
    await srv.stop()


async def describe(port):
    async with AsyncTcpClient("127.0.0.1", port) as c:
        await c.write_event(Describe().event())
        while True:
            ev = await c.read_event()
            if Info.is_type(ev.type):
                return Info.from_event(ev)


async def synth(port, text):
    """Returns (AudioStart, total_bytes, saw_stop)."""
    async with AsyncTcpClient("127.0.0.1", port) as c:
        await c.write_event(Synthesize(text=text).event())
        start, total = None, 0
        while True:
            ev = await asyncio.wait_for(c.read_event(), timeout=30)
            if AudioStart.is_type(ev.type):
                start = AudioStart.from_event(ev)
            elif AudioChunk.is_type(ev.type):
                total += len(AudioChunk.from_event(ev).audio)
            elif AudioStop.is_type(ev.type):
                return start, total, True


async def test_describe_lists_haro_voice(server):
    info = await describe(server)
    voices = [v for p in info.tts for v in p.voices]
    assert [v.name for v in voices] == ["Haro"]
    assert info.tts[0].name == "haro-tts"
    assert voices[0].languages == ["en_US"]


async def test_synthesize_streams_audio(server):
    start, total, stopped = await synth(server, "Turned on the office lights")
    assert start.rate == 44100 and start.width == 2 and start.channels == 1
    assert total > 44100  # > 0.5 s of audio
    assert stopped


async def test_synthesize_empty_text(server):
    start, total, stopped = await synth(server, "")
    assert start is not None and stopped
    assert total == 0
    assert (await describe(server)).tts  # still alive


async def test_two_concurrent_requests(server):
    results = await asyncio.gather(
        synth(server, "Turned on the office lights"),
        synth(server, "Turned off the kitchen lights"),
    )
    for start, total, stopped in results:
        assert start.rate == 44100 and total > 44100 and stopped
