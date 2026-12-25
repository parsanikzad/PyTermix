"""Small, terminal-friendly text animations.

Animation functions accept an output stream and can be disabled with
enabled=False for logs, tests, and non-interactive environments.
"""
from __future__ import annotations
import itertools
import sys
import time
from collections.abc import Callable
from typing import TextIO
from .theme import colorize

_RAINBOW = ("#FF5555", "#FFB86C", "#F1FA8C", "#50FA7B", "#8BE9FD", "#BD93F9")

def typing(text: object, *, speed: float = 0.035, file: TextIO | None = None,
           enabled: bool = True, sleep: Callable[[float], None] = time.sleep) -> None:
    """Print text one character at a time."""
    if speed < 0: raise ValueError("speed must be zero or greater")
    stream = file or sys.stdout
    value = str(text)
    if not enabled or speed == 0:
        stream.write(value + "\n"); stream.flush(); return
    for char in value:
        stream.write(char); stream.flush(); sleep(speed)
    stream.write("\n"); stream.flush()

def rainbow(text: object, *, enabled: bool = True) -> str:
    """Return text colored with a repeating rainbow palette."""
    value = str(text)
    if not enabled: return value
    return "".join(colorize(char, _RAINBOW[index % len(_RAINBOW)])
                   for index, char in enumerate(value))

def wave(text: object, *, frames: int = 2, enabled: bool = True) -> str:
    """Return a compact multi-line wave effect as text."""
    value = str(text)
    if frames < 1: raise ValueError("frames must be at least 1")
    if not enabled: return value
    return "\n".join(" " * offset + value for offset in range(frames))

def particles(*, count: int = 24, seed: int = 7) -> str:
    """Return a deterministic decorative particle field."""
    import random
    if count < 0: raise ValueError("count must be zero or greater")
    rng = random.Random(seed)
    symbols = ("·", "✦", "⋆", "｡", "✧")
    return " ".join(rng.choice(symbols) for _ in range(count))

def celebration(message: str = "SUCCESS!", *, enabled: bool = True) -> str:
    """Return a small celebratory banner without taking over the screen."""
    if not enabled: return message
    return f"✦  {message}  ✦\n" + "🎉  " + "  ".join(("✨", "🎊", "✨"))

def frames(text: object, *, duration: float = 0.6, interval: float = 0.08,
           file: TextIO | None = None, enabled: bool = True,
           sleep: Callable[[float], None] = time.sleep) -> None:
    """Pulse a short message in-place for a bounded duration."""
    if duration < 0 or interval <= 0:
        raise ValueError("duration must be >= 0 and interval must be > 0")
    stream = file or sys.stdout
    value = str(text)
    if not enabled or duration == 0:
        stream.write(value + "\n"); stream.flush(); return
    palette = itertools.cycle(_RAINBOW)
    end_at = time.monotonic() + duration
    while time.monotonic() < end_at:
        stream.write("\r" + colorize(value, next(palette))); stream.flush()
        sleep(min(interval, max(0, end_at - time.monotonic())))
    stream.write("\r" + value + "\n"); stream.flush()
