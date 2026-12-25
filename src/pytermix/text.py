"""Convenience functions for styled terminal text."""
from __future__ import annotations
from .colors import Color, Style, paint

def red(value: object, *, enabled: bool = True) -> str:
    return paint(value, color=Color.RED, enabled=enabled)
def green(value: object, *, enabled: bool = True) -> str:
    return paint(value, color=Color.GREEN, enabled=enabled)
def yellow(value: object, *, enabled: bool = True) -> str:
    return paint(value, color=Color.YELLOW, enabled=enabled)
def blue(value: object, *, enabled: bool = True) -> str:
    return paint(value, color=Color.BLUE, enabled=enabled)
def cyan(value: object, *, enabled: bool = True) -> str:
    return paint(value, color=Color.CYAN, enabled=enabled)
def bold(value: object, *, enabled: bool = True) -> str:
    return paint(value, styles=(Style.BOLD,), enabled=enabled)
def underline(value: object, *, enabled: bool = True) -> str:
    return paint(value, styles=(Style.UNDERLINE,), enabled=enabled)
