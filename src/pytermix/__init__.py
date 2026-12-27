"""PyTermix: beautiful terminals, simple Python."""
from . import rtl
from .animations import celebration, particles, rainbow, typing, wave
from .dashboard import Dashboard, DashboardPanel, DashboardProgress
from .effects import LiveBorder
from .mascot import Termi
from .banner import banner
from .colors import Color, Style, paint
from .menu import menu
from .panel import panel
from .progress import progress
from .prompt import confirm, prompt, select
from .spinner import Spinner
from .table import table
from .terminal import Terminal
from .theme import PRESETS as THEMES, Theme
from .text import bold, blue, cyan, green, red, underline, yellow

__version__ = "0.5.0"
__all__ = ["Termi", "LiveBorder", "Dashboard", "DashboardPanel",
"DashboardProgress", "typing", "rainbow", "wave", "particles",
"celebration", "Terminal", "Theme", "THEMES", "Color", "Style", "paint",
"panel", "banner", "table", "progress", "Spinner", "prompt", "confirm",
"select", "menu", "rtl", "red", "green", "yellow", "blue", "cyan",
"bold", "underline"]
