"""Right-to-left text helpers for Persian and Arabic terminal output.

Requires the optional ``persian`` dependencies:
    pip install "pytermix[persian]"
"""

from __future__ import annotations

import sys
from typing import TextIO

from .panel import panel as _panel


def format_text(value: object, *, base_dir: str = "R") -> str:
    """Shape and reorder text for visual display in a terminal.

    This prepares text for terminals that display characters in visual order.
    It does not add missing Unicode glyphs or fix unsupported terminal fonts.
    """
    try:
        import arabic_reshaper
        from bidi.algorithm import get_display
    except ImportError as exc:
        raise ImportError(
            "Persian/RTL support requires optional dependencies. "
            'Install them with: pip install "pytermix[persian]"'
        ) from exc

    text = str(value)
    reshaped = arabic_reshaper.reshape(text)
    return get_display(reshaped, base_dir=base_dir)


def print(
    *objects: object,
    sep: str = " ",
    end: str = "\n",
    file: TextIO | None = None,
    flush: bool = False,
    base_dir: str = "R",
) -> None:
    """Print Persian/Arabic text with shaping and bidirectional ordering.

    The objects are joined before processing so mixed Persian/English
    phrases can be handled as one bidirectional paragraph.
    """
    output = sep.join(str(obj) for obj in objects)
    sys_print = __builtins__["print"] if isinstance(__builtins__, dict) else __builtins__.print
    sys_print(format_text(output, base_dir=base_dir), end=end, file=file, flush=flush)


def panel(
    content: object,
    *,
    title: str | None = None,
    width: int | None = None,
    border_color=None,
    padding: int = 1,
    base_dir: str = "R",
    align: str = "right",
) -> str:
    """Render a panel with RTL-aware content and title."""
    formatted_content = "\n".join(
        format_text(line, base_dir=base_dir)
        for line in str(content).splitlines()
    )
    formatted_title = (
        format_text(title, base_dir=base_dir) if title is not None else None
    )
    return _panel(
        formatted_content,
        title=formatted_title,
        width=width,
        border_color=border_color,
        padding=padding,
    )
