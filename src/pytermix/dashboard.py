"""Composable terminal dashboards for PyTermix."""

from __future__ import annotations

import re
import shutil
import sys
import textwrap
from contextlib import contextmanager
from typing import Iterator, TextIO

from wcwidth import wcswidth

from .colors import Color, Style, paint
from .panel import panel
from .progress import progress

_ANSI_RE = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]")


def _visible_width(value: str) -> int:
    return max(0, wcswidth(_ANSI_RE.sub("", value)))


def _pad_visible(value: str, width: int) -> str:
    return value + " " * max(0, width - _visible_width(value))


class DashboardPanel:
    """A panel whose content can be changed after the dashboard starts."""

    def __init__(
        self,
        dashboard: "Dashboard",
        title: str,
        content: object,
        *,
        width: int | None = None,
        border_color: str | None = None,
        content_color: str | None = None,
        bold: bool = False,
    ) -> None:
        self._dashboard = dashboard
        self.title = title
        self.content = content
        self.width = width
        self.border_color = border_color
        self.content_color = content_color
        self.bold = bold

    def update(self, content: object) -> None:
        """Replace the panel content and schedule a dashboard redraw."""
        self.content = content
        self._dashboard._request_refresh()


class DashboardProgress:
    """A progress bar that updates as part of its parent dashboard."""

    def __init__(
        self, dashboard: "Dashboard", label: str, current: int | float,
        total: int | float, *, width: int, color: str | None,
    ) -> None:
        if total <= 0:
            raise ValueError("total must be greater than zero")
        if width < 1:
            raise ValueError("width must be at least 1")
        self._dashboard = dashboard
        self.label = label
        self.current = current
        self.total = total
        self.width = width
        self.color = color

    def update(self, current: int | float, *, total: int | float | None = None) -> None:
        """Update progress and schedule a dashboard redraw."""
        next_total = self.total if total is None else total
        if next_total <= 0:
            raise ValueError("total must be greater than zero")
        self.current = current
        self.total = next_total
        self._dashboard._request_refresh()


class Dashboard:
    """Build a multi-column terminal dashboard with live components."""

    STATUS_COLORS = {
        "success": Color.GREEN,
        "warning": Color.YELLOW,
        "error": Color.RED,
        "info": Color.CYAN,
    }

    def __init__(
        self, title: str, *, file: TextIO | None = None,
        columns: int = 2, width: int | None = None, gap: int = 2,
    ) -> None:
        if not isinstance(title, str) or not title.strip():
            raise ValueError("title must be a non-empty string")
        if columns < 1:
            raise ValueError("columns must be at least 1")
        if width is not None and width < 20:
            raise ValueError("width must be at least 20")
        if gap < 0:
            raise ValueError("gap must be zero or greater")
        self.title = title
        self.file: TextIO = sys.stdout if file is None else file
        self.columns = columns
        self.width = width
        self.gap = gap
        self._components: list[DashboardPanel | DashboardProgress] = []
        self._running = False
        self._batch_depth = 0
        self._dirty = False
        self._last_line_count = 0

    def add_panel(
        self, title: str, content: object, *, width: int | None = None,
        border_color: str | None = None,
    ) -> DashboardPanel:
        """Add a regular information panel."""
        component = DashboardPanel(
            self, title, content, width=width, border_color=border_color
        )
        self._components.append(component)
        self._request_refresh()
        return component

    def add_status(
        self, label: str, value: str, *, status: str = "info",
    ) -> DashboardPanel:
        """Add a colored status card. status: success, warning, error, or info."""
        if status not in self.STATUS_COLORS:
            raise ValueError("status must be success, warning, error, or info")
        component = DashboardPanel(
            self, label, value, border_color=self.STATUS_COLORS[status],
            content_color=self.STATUS_COLORS[status], bold=True,
        )
        self._components.append(component)
        self._request_refresh()
        return component

    def add_progress(
        self, label: str, current: int | float = 0,
        total: int | float = 100, *, width: int = 24,
        color: str | None = None,
    ) -> DashboardProgress:
        """Add a progress bar."""
        component = DashboardProgress(
            self, label, current, total, width=width, color=color
        )
        self._components.append(component)
        self._request_refresh()
        return component

    def _render_panel(self, component: DashboardPanel, width: int) -> str:
        inner = max(1, width - 4)
        content = str(component.content)
        wrapped = []
        for line in content.splitlines() or [""]:
            wrapped.extend(textwrap.wrap(line, inner) or [""])
        if component.content_color is not None:
            wrapped = [
                paint(line, color=component.content_color,
                      styles=(Style.BOLD,) if component.bold else ())
                for line in wrapped
            ]
        return panel(
            "\n".join(wrapped), title=component.title,
            width=width, border_color=component.border_color,
        )

    def render(self) -> str:
        """Return the dashboard as terminal text."""
        terminal_width = self.width or shutil.get_terminal_size((80, 24)).columns
        panel_items = [c for c in self._components if isinstance(c, DashboardPanel)]
        progress_items = [c for c in self._components if isinstance(c, DashboardProgress)]
        cell_width = max(10, (terminal_width - self.gap * (self.columns - 1)) // self.columns)
        rows = []
        for start in range(0, len(panel_items), self.columns):
            group = panel_items[start:start + self.columns]
            rendered = [self._render_panel(item, cell_width) for item in group]
            split = [item.splitlines() for item in rendered]
            height = max(map(len, split))
            row = []
            for line_index in range(height):
                cells = []
                for lines in split:
                    line = lines[line_index] if line_index < len(lines) else ""
                    cells.append(_pad_visible(line, cell_width))
                row.append((" " * self.gap).join(cells).rstrip())
            rows.append("\n".join(row))
        output = [panel(self.title, title="PyTermix Dashboard", padding=1)]
        output.extend(rows)
        output.extend(
            progress(c.current, c.total, width=c.width, label=c.label, color=c.color)
            for c in progress_items
        )
        return "\n\n".join(output)

    def run(self, *, clear: bool = True) -> "Dashboard":
        """Display the dashboard and enable automatic TTY redraws."""
        self._running = True
        self.refresh(clear=clear)
        return self

    def refresh(self, *, clear: bool = True) -> None:
        """Render in place on TTYs, or write a snapshot to non-interactive streams."""
        stream = self.file
        is_tty = bool(getattr(stream, "isatty", lambda: False)())
        rendered = self.render()
        line_count = len(rendered.splitlines())
        if is_tty:
            if self._running and self._last_line_count:
                stream.write(f"\r\033[{self._last_line_count}A\033[J")
            elif clear:
                stream.write("\033[2J\033[H")
        stream.write(rendered + "\n")
        stream.flush()
        self._last_line_count = line_count

    def stop(self) -> None:
        """Disable automatic redraws and leave the final frame on screen."""
        self._running = False
        self._dirty = False

    @contextmanager
    def batch_update(self) -> Iterator["Dashboard"]:
        """Group component changes and redraw once when the block exits."""
        self._batch_depth += 1
        try:
            yield self
        finally:
            self._batch_depth -= 1
            if self._batch_depth == 0 and self._dirty:
                self._dirty = False
                self._refresh_if_interactive()

    def _request_refresh(self) -> None:
        if not self._running:
            return
        self._dirty = True
        if self._batch_depth == 0:
            self._dirty = False
            self._refresh_if_interactive()

    def _refresh_if_interactive(self) -> None:
        if bool(getattr(self.file, "isatty", lambda: False)()):
            self.refresh(clear=False)
