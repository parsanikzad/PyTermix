"""Progress bar rendering."""
from __future__ import annotations
from .colors import Color, paint

def progress(current: int | float, total: int | float, *, width: int = 30,
             label: str | None = None, fill: str = "█", empty: str = "░",
             color: Color | str | None = Color.GREEN) -> str:
    """Return a single-line progress bar."""
    if total <= 0: raise ValueError("total must be greater than zero")
    if width < 1: raise ValueError("width must be at least 1")
    if len(fill) != 1 or len(empty) != 1:
        raise ValueError("fill and empty must each be one character")
    ratio = max(0.0, min(float(current) / float(total), 1.0))
    done = int(ratio * width)
    bar = fill * done + empty * (width - done)
    if color is not None: bar = paint(bar, color=color)
    prefix = f"{label} " if label else ""
    return f"{prefix}[{bar}] {ratio:.0%}"
