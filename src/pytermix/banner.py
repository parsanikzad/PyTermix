"""Terminal banners."""
from __future__ import annotations
from .colors import Color, paint

def banner(text: object, *, width: int | None = None, fill: str = "═",
           color: Color | str | None = Color.CYAN, centered: bool = True) -> str:
    """Render a simple framed banner."""
    if len(fill) != 1: raise ValueError("fill must be exactly one character")
    value = str(text)
    inner_width = max(len(line) for line in value.splitlines() or [""])
    if width is not None:
        if width < 4: raise ValueError("width must be at least 4")
        inner_width = max(inner_width, width - 4)
    lines = value.splitlines() or [""]
    content = ["╔" + fill * (inner_width + 2) + "╗",
        *["║ " + (line.center(inner_width) if centered else line.ljust(inner_width)) + " ║" for line in lines],
        "╚" + fill * (inner_width + 2) + "╝"]
    result = "\n".join(content)
    return paint(result, color=color) if color is not None else result
