"""Haro flavor for HA's plain built-in-agent replies."""

from __future__ import annotations

import random

INTERJECTION = "Haro! Haro! "


def add_interjection(text: str, rng: random.Random, p: float = 0.3) -> str:
    stripped = text.strip()
    if not stripped:
        return text
    lowered = stripped.lower()
    if lowered.startswith("sorry") or lowered.startswith("haro"):
        return text
    if rng.random() < p:
        return INTERJECTION + text
    return text
