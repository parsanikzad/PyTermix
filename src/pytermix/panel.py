"""Simple terminal panels."""
from __future__ import annotations
from .colors import Color, paint

def panel(content: object, *, title: str | None = None,
          width: int | None = None, border_color: Color | str | None = None,
          padding: int = 1, align: str = "left") -> str:
    """Render content inside a Unicode box."""
    if padding < 0: raise ValueError("padding must be zero or greater")
    if align not in {"left", "center", "right"}:
        raise ValueError("align must be 'left', 'center' or 'right'")
    lines = str(content).splitlines() or [""]
    title_text = f" {title} " if title else ""
    natural_width = max(max(map(len, lines), default=0) + padding * 2, len(title_text))
    inner_width = natural_width
    if width is not None:
        if width < 4: raise ValueError("width must be at least 4")
        inner_width = max(natural_width, width - 2)
    top = "┌" + title_text + "─" * max(0, inner_width - len(title_text)) + "┐"
    body = []
    available = max(0, inner_width - padding * 2)
    for line in lines:
        visible = line[:available]
        if align == "right": formatted = visible.rjust(available)
        elif align == "center": formatted = visible.center(available)
        else: formatted = visible.ljust(available)
        body.append("│" + (" " * padding) + formatted + (" " * padding) + "│")
    bottom = "└" + "─" * inner_width + "┘"
    rendered = "\n".join([top, *body, bottom])
    return paint(rendered, color=border_color) if border_color is not None else rendered
