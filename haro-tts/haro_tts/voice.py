"""Piper synthesis + the approved "robot amy slow1" Haro filter chain."""

from __future__ import annotations

import subprocess
from functools import lru_cache
from pathlib import Path

from piper import PiperVoice, SynthesisConfig

OUT_RATE = 44100

# Verbatim from the design doc (approved by ear 2026-11-09). Input rate is substituted.
FILTER_CHAIN = (
    "asetrate={in_rate}*1.6,aresample=44100,atempo=0.72,"
    "acrusher=bits=10:mix=0.35:mode=log,"
    "flanger=delay=1:depth=1:regen=40:speed=8,"
    "vibrato=f=11:d=0.12,"
    "highpass=f=250,volume=1.4"
)

_SYN_CONFIG = SynthesisConfig(length_scale=1.0)


@lru_cache(maxsize=4)
def load_voice(voice_path: Path) -> PiperVoice:
    return PiperVoice.load(str(voice_path))


def synthesize_raw(text: str, voice_path: Path) -> bytes:
    """16-bit mono PCM at the voice's native rate (22050 Hz for amy-medium)."""
    voice = load_voice(Path(voice_path))
    return b"".join(chunk.audio_int16_bytes for chunk in voice.synthesize(text, _SYN_CONFIG))


def haro_fx(pcm: bytes, in_rate: int = 22050) -> bytes:
    """Apply the Haro filter chain. Returns 16-bit mono PCM at OUT_RATE."""
    if not pcm:
        return b""
    proc = subprocess.run(
        [
            "ffmpeg", "-hide_banner", "-loglevel", "error",
            "-f", "s16le", "-ar", str(in_rate), "-ac", "1", "-i", "pipe:0",
            "-af", FILTER_CHAIN.format(in_rate=in_rate),
            "-f", "s16le", "-ar", str(OUT_RATE), "-ac", "1", "pipe:1",
        ],
        input=pcm,
        capture_output=True,
        check=True,
    )
    return proc.stdout
