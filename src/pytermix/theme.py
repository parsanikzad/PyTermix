"""Theme definitions and ANSI color helpers."""
from __future__ import annotations
from dataclasses import dataclass, replace
from typing import Mapping

@dataclass(frozen=True)
class Theme:
    name: str = "midnight"
    foreground: str = "#E6EDF3"
    background: str = "#0D1117"
    primary: str = "#58A6FF"
    success: str = "#3FB950"
    warning: str = "#D29922"
    error: str = "#F85149"
    border: str = "#30363D"
    muted: str = "#8B949E"
    def with_overrides(self, **values: str) -> "Theme":
        allowed = set(self.__dataclass_fields__) - {"name"}
        unknown = set(values) - allowed
        if unknown: raise ValueError(f"Unknown theme color(s): {', '.join(sorted(unknown))}")
        for key, value in values.items():
            if not _is_hex(value): raise ValueError(f"{key} must be a #RRGGBB color")
        return replace(self, **values)

PRESETS: Mapping[str, Theme] = {
"midnight": Theme(),
"dracula": Theme(name="dracula", foreground="#F8F8F2", background="#282A36", primary="#BD93F9", success="#50FA7B", warning="#F1FA8C", error="#FF5555", border="#6272A4", muted="#BFBFBF"),
"cyberpunk": Theme(name="cyberpunk", foreground="#F2F4FF", background="#090B18", primary="#00E5FF", success="#39FF14", warning="#FFE66D", error="#FF3864", border="#A855F7", muted="#9CA3AF"),
"forest": Theme(name="forest", foreground="#E8F5E9", background="#102018", primary="#81C784", success="#00E676", warning="#FFD54F", error="#FF6E6E", border="#356B4A", muted="#A5B5A8"),
"sunset": Theme(name="sunset", foreground="#FFF4E8", background="#21131B", primary="#FF9E64", success="#A6E3A1", warning="#F9E2AF", error="#F38BA8", border="#A65D70", muted="#C7A6A9"),
"nord": Theme(name="nord", foreground="#ECEFF4", background="#2E3440", primary="#88C0D0", success="#A3BE8C", warning="#EBCB8B", error="#BF616A", border="#4C566A", muted="#D8DEE9"),
"monokai": Theme(name="monokai", foreground="#F8F8F2", background="#272822", primary="#66D9EF", success="#A6E22E", warning="#E6DB74", error="#F92672", border="#75715E", muted="#AEAE9A"),
}
def _is_hex(value: str) -> bool:
    if not isinstance(value, str) or len(value) != 7 or not value.startswith("#"): return False
    try: int(value[1:], 16); return True
    except ValueError: return False
def rgb_escape(color: str, *, background: bool = False) -> str:
    if not _is_hex(color): raise ValueError("Color must use #RRGGBB format")
    r, g, b = (int(color[i:i + 2], 16) for i in (1, 3, 5))
    code = 48 if background else 38
    return f"\033[{code};2;{r};{g};{b}m"
def colorize(text: str, color: str, *, enabled: bool = True) -> str:
    if not enabled: return text
    return f"{rgb_escape(color)}{text}\033[0m"
def get_theme(value: str | Theme | None) -> Theme:
    if value is None: return PRESETS["midnight"]
    if isinstance(value, Theme): return value
    try: return PRESETS[value.lower()]
    except (KeyError, AttributeError):
        raise ValueError(f"Unknown theme {value!r}. Available themes: {', '.join(PRESETS)}") from None
