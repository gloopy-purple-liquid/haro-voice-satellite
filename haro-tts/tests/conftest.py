import math
import struct
from pathlib import Path

import pytest

VOICE = Path(__file__).resolve().parent.parent / "voices" / "en_US-amy-medium.onnx"


def sine_pcm(seconds: float, rate: int = 22050, freq: float = 440.0) -> bytes:
    n = int(seconds * rate)
    return struct.pack(f"<{n}h", *(int(8000 * math.sin(2 * math.pi * freq * i / rate)) for i in range(n)))


@pytest.fixture
def voice_path() -> Path:
    if not VOICE.exists():
        pytest.skip("Piper voice not downloaded")
    return VOICE
