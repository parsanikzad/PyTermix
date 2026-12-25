"""ANSI color and text-style helpers."""
from __future__ import annotations
from enum import Enum

class Color(str, Enum):
    BLACK="30"; RED="31"; GREEN="32"; YELLOW="33"; BLUE="34"; MAGENTA="35"; CYAN="36"; WHITE="37"
    BRIGHT_BLACK="90"; BRIGHT_RED="91"; BRIGHT_GREEN="92"; BRIGHT_YELLOW="93"; BRIGHT_BLUE="94"; BRIGHT_MAGENTA="95"; BRIGHT_CYAN="96"; BRIGHT_WHITE="97"

class Style(str, Enum):
    BOLD="1"; DIM="2"; ITALIC="3"; UNDERLINE="4"; BLINK="5"; REVERSE="7"; STRIKETHROUGH="9"

RESET = "\033[0m"

def paint(value: object, *, color: Color | str | None = None,
          background: Color | str | None = None,
          styles: tuple[Style | str, ...] = (), enabled: bool = True) -> str:
    """Return value wrapped in ANSI codes."""
    text = str(value)
    if not enabled: return text
    codes: list[str] = []
    if color is not None: codes.append(str(color.value if isinstance(color, Color) else color))
    if background is not None:
        raw = background.value if isinstance(background, Color) else str(background)
        if raw.isdigit():
            code = int(raw)
            if 30 <= code <= 37 or 90 <= code <= 97: raw = str(code + 10)
        codes.append(raw)
    for style in styles: codes.append(style.value if isinstance(style, Style) else str(style))
    if not codes: return text
    return f"\033[{';'.join(codes)}m{text}{RESET}"
