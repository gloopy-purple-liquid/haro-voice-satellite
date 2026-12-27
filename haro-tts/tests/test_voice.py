import pytest

from haro_tts.voice import OUT_RATE, haro_fx, synthesize_raw
from tests.conftest import sine_pcm

EXPECTED_RATIO = 1 / 1.6 / 0.72  # asetrate 1.6x then atempo 0.72 -> ~0.868


def duration(pcm: bytes, rate: int) -> float:
    return len(pcm) / 2 / rate


def test_out_rate_is_44100():
    assert OUT_RATE == 44100


def test_fx_output_rate_and_length():
    out = haro_fx(sine_pcm(1.0), in_rate=22050)
    assert duration(out, OUT_RATE) == pytest.approx(EXPECTED_RATIO, rel=0.05)


def test_fx_empty_input():
    assert haro_fx(b"") == b""


@pytest.mark.slow
def test_fx_long_text(voice_path):
    text = (
        "The office lights, the kitchen lights, the living room lamp, the hallway ceiling light, "
        "the bedroom lamp, the porch light, the garage light and the basement lights are all on. "
        "The thermostat is set to seventy one degrees and the front door is locked. "
        "Everything else in the house is off, and the washer finished twenty minutes ago."
    )
    assert len(text) >= 300
    raw = synthesize_raw(text, voice_path)
    out = haro_fx(raw)
    assert duration(raw, 22050) > 10
    assert duration(out, OUT_RATE) == pytest.approx(duration(raw, 22050) * EXPECTED_RATIO, rel=0.05)
