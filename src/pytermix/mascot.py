"""Termi, a small optional terminal companion."""

from __future__ import annotations

import sys
from typing import TextIO


_ART = {
    "idle": ("  /\\_/\\\\", " ( o.o )", "  > ^ <"),
    "happy": ("  /\\_/\\\\", " ( ^.^ )", "  > ✦ <"),
    "thinking": ("  /\\_/\\\\", " ( o.O )", "  > ... <"),
    "oops": ("  /\\_/\\\\", " ( x.x )", "  > ! <"),
}

_MESSAGES = {
    "hello": "Hi! I'm Termi. Ready to code?",
    "happy": "Nice work! That worked!",
    "thinking": "Hmm... let me think.",
    "oops": "Something needs a little debugging.",
    "idle": "I'll stay quietly nearby.",
}


class Termi:
    """A non-intrusive mascot that only writes when explicitly called.

    Termi never starts a background thread and never intercepts input.
    """

    def __init__(
        self,
        *,
        enabled: bool = True,
        name: str = "Termi",
        show_message: bool = True,
        file: TextIO | None = None,
    ) -> None:
        self.enabled = bool(enabled)
        self.name = str(name)
        self.show_message = bool(show_message)
        self.file = file or sys.stdout
        self.visible = True

    def _draw(self, mood: str, message: str | None = None) -> None:
        if not self.enabled or not self.visible:
            return
        self.file.write(f"\n{self.name}\n")
        self.file.write("\n".join(_ART[mood]) + "\n")
        text = message if message is not None else _MESSAGES[mood]
        if self.show_message and text:
            self.file.write(text + "\n")
        self.file.flush()

    def hello(self) -> None:
        self._draw("happy", _MESSAGES["hello"])

    def idle(self) -> None:
        self._draw("idle")

    def thinking(self) -> None:
        self._draw("thinking")

    def celebrate(self, message: str | None = None) -> None:
        self._draw("happy", message or _MESSAGES["happy"])

    def error(self, message: str | None = None) -> None:
        self._draw("oops", message or _MESSAGES["oops"])

    def say(self, message: str) -> None:
        if self.enabled and self.visible:
            self.file.write(f"{self.name}: {message}\n")
            self.file.flush()

    def hide(self) -> None:
        self.visible = False

    def show(self) -> None:
        self.visible = True
