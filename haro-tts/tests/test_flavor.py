import random

from haro_tts.flavor import add_interjection

PLAIN = "Turned on the office lights"


def test_interjection_never_on_error():
    for seed in range(100):
        rng = random.Random(seed)
        assert add_interjection("Sorry, I couldn't understand that", rng, p=1.0) == "Sorry, I couldn't understand that"
        assert add_interjection("  sorry, I am not aware of any device called spaceship", rng, p=1.0).startswith("  sorry")


def test_interjection_not_doubled():
    assert add_interjection("Haro! Haro! Done.", random.Random(0), p=1.0) == "Haro! Haro! Done."


def test_interjection_probability():
    rng = random.Random(0)
    results = [add_interjection(PLAIN, rng, p=0.3) for _ in range(1000)]
    prefixed = [r for r in results if r != PLAIN]
    assert 250 <= len(prefixed) <= 350
    assert all(r == "Haro! Haro! " + PLAIN for r in prefixed)


def test_interjection_p_zero_never():
    rng = random.Random(0)
    assert all(add_interjection(PLAIN, rng, p=0.0) == PLAIN for _ in range(100))


def test_empty_text_untouched():
    assert add_interjection("  ", random.Random(0), p=1.0) == "  "
