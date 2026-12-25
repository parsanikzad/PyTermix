"""Hybrid terminal renderer: standard output or framed terminal-style output."""

from __future__ import annotations

import os
import shutil
import sys
from typing import TextIO

from .theme import Theme, colorize, get_theme, rgb_escape


class Terminal:
    """Render terminal content in classic or framed-window mode.

    The ``window`` mode draws a terminal-window illusion inside the current
    terminal. It does not create or control a native OS window.
    """

    def __init__(
        self,
        *,
        mode: str = "classic",
        title: str = "PyTermix",
        theme: str | Theme = "midnight",
        border_color: str | None = None,
        window_controls: bool = True,
        width: int | None = None,
        color: bool | None = None,
        file: TextIO | None = None,
    ) -> None:
        if mode not in {"classic", "window"}:
            raise ValueError("mode must be 'classic' or 'window'")
        if width is not None and width < 12:
            raise ValueError("width must be at least 12")
        self.mode = mode
        self.title = str(title)
        self.theme = get_theme(theme)
        self.border_color = border_color or self.theme.border
        # Validate custom border color immediately.
        rgb_escape(self.border_color)
        self.window_controls = bool(window_controls)
        self.width = width
        self.file = file or sys.stdout
        self.color = (
            bool(getattr(self.file, "isatty", lambda: False)())
            if color is None else bool(color)
        )

    def _paint(self, value: str, color: str) -> str:
        return colorize(value, color, enabled=self.color)

    def print(self, *values: object, sep: str = " ", end: str = "\n") -> None:
        """Print content; in window mode each call gets a compact frame."""
        text = sep.join(str(value) for value in values)
        if self.mode == "classic":
            self.file.write(text + end)
            self.file.flush()
            return
        self.file.write(self.render(text) + end)
        self.file.flush()

    def render(self, content: object) -> str:
        """Return content wrapped in a terminal-window frame."""
        text = str(content)
        lines = text.splitlines() or [""]
        try:
            from wcwidth import wcswidth
            measure = lambda s: max(0, wcswidth(s))
        except ImportError:
            measure = len

        controls = ""
        if self.window_controls:
            controls = " " + " ".join(
                self._paint("●", c)
                for c in ("#FF5F57", "#FEBC2E", "#28C840")
            ) + "  "
        title = f"{controls}{self.title}"
        content_width = max(measure(line) for line in lines)
        requested = self.width - 2 if self.width else 0
        inner = max(content_width, measure(title), requested)
        if self.width:
            inner = max(inner, self.width - 2)

        title_pad = max(0, inner - measure(title))
        top = "╭" + title + (" " * title_pad) + "╮"
        body = []
        for line in lines:
            padding = max(0, inner - measure(line))
            body.append("│" + line + (" " * padding) + "│")
        bottom = "╰" + "─" * inner + "╯"
        frame = "\n".join([top, *body, bottom])
        return self._paint(frame, self.border_color)

    def clear(self) -> None:
        """Clear the current terminal screen."""
        if self.color:
            self.file.write("\033[2J\033[H")
        else:
            self.file.write("\n" * max(1, shutil.get_terminal_size((80, 24)).lines))
        self.file.flush()

    def close(self) -> None:
        """Reserved for symmetry with context-manager usage."""
        self.file.flush()

    def __enter__(self) -> "Terminal":
        return self

    def __exit__(self, exc_type, exc, tb) -> bool:
        self.close()
        return False
