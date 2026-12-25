"""Decorative live border rendering."""
from __future__ import annotations
import itertools
import sys
import time
from collections.abc import Callable
from typing import TextIO
from .theme import colorize

_PULSE = ("#58A6FF", "#79C0FF", "#A5D6FF", "#79C0FF")

class LiveBorder:
    """Render a framed message with optional animated border colors."""
    def __init__(self, *, color: str = "#58A6FF", style: str = "single",
                 animated: bool = False) -> None:
        if style not in {"single", "double", "rounded"}:
            raise ValueError("style must be single, double, or rounded")
        self.color = color
        self.style = style
        self.animated = bool(animated)
        self._palette = itertools.cycle(_PULSE)
    def render(self, content: object, *, color: str | None = None,
               enabled: bool = True) -> str:
        line = str(content)
        chosen = color or self.color
        if self.style == "double":
            tl, tr, side, bl, br, horizontal = "╔", "╗", "║", "╚", "╝", "═"
        elif self.style == "rounded":
            tl, tr, side, bl, br, horizontal = "╭", "╮", "│", "╰", "╯", "─"
        else:
            tl, tr, side, bl, br, horizontal = "┌", "┐", "│", "└", "┘", "─"
        try:
            from wcwidth import wcswidth
            width = max(0, wcswidth(line))
        except ImportError: width = len(line)
        top = tl + horizontal * (width + 2) + tr
        middle = side + " " + line + " " + side
        bottom = bl + horizontal * (width + 2) + br
        return colorize("\n".join((top, middle, bottom)), chosen, enabled=enabled)
    def next_frame(self, content: object, *, enabled: bool = True) -> str:
        color = next(self._palette) if self.animated else self.color
        return self.render(content, color=color, enabled=enabled)
    def animate(self, content: object, *, duration: float = 0.8,
                interval: float = 0.12, file: TextIO | None = None,
                enabled: bool = True,
                sleep: Callable[[float], None] = time.sleep) -> None:
        if duration < 0 or interval <= 0:
            raise ValueError("duration must be >= 0 and interval must be > 0")
        stream = file or sys.stdout
        if not enabled or duration == 0:
            stream.write(self.render(content, enabled=enabled) + "\n"); stream.flush(); return
        end_at = time.monotonic() + duration
        while time.monotonic() < end_at:
            stream.write("\033[H\033[2J" + self.next_frame(content)); stream.flush()
            sleep(min(interval, max(0, end_at - time.monotonic())))
        stream.write("\033[H\033[2J" + self.render(content) + "\n"); stream.flush()
