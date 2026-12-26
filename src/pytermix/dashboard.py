"""Composable terminal dashboards for PyTermix."""

from __future__ import annotations

import sys
from contextlib import contextmanager
from typing import Iterator, TextIO

from .panel import panel
from .progress import progress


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
    ) -> None:
        self._dashboard = dashboard
        self.title = title
        self.content = content
        self.width = width
        self.border_color = border_color

    def update(self, content: object) -> None:
        """Replace the panel content and schedule a dashboard redraw."""
        self.content = content
        self._dashboard._request_refresh()


class DashboardProgress:
    """A progress bar that updates as part of its parent dashboard."""

    def __init__(
        self,
        dashboard: "Dashboard",
        label: str,
        current: int | float,
        total: int | float,
        *,
        width: int,
        color: str | None,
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

    def update(
        self,
        current: int | float,
        *,
        total: int | float | None = None,
    ) -> None:
        """Update progress and schedule a dashboard redraw."""
        next_total = self.total if total is None else total
        if next_total <= 0:
            raise ValueError("total must be greater than zero")
        self.current = current
        self.total = next_total
        self._dashboard._request_refresh()


class Dashboard:
    """Build a terminal dashboard from reusable UI components.

    Updates redraw in place when the output stream is an interactive TTY.
    Use batch_update() to group several component updates into one redraw.

    Example:
        app = Dashboard("My Application")
        status = app.add_panel("Status", "Starting...")
        download = app.add_progress("Download", total=100)
        app.run()

        with app.batch_update():
            status.update("Connected")
            download.update(75)

        app.stop()
    """

    def __init__(self, title: str, *, file: TextIO | None = None) -> None:
        if not isinstance(title, str) or not title.strip():
            raise ValueError("title must be a non-empty string")
        self.title = title
        # Resolve the default stream once so callers can inspect app.file and
        # every TTY check/write uses the same stream.
        self.file: TextIO = sys.stdout if file is None else file
        self._components: list[DashboardPanel | DashboardProgress] = []
        self._running = False
        self._batch_depth = 0
        self._dirty = False
        self._last_line_count = 0

    def add_panel(
        self,
        title: str,
        content: object,
        *,
        width: int | None = None,
        border_color: str | None = None,
    ) -> DashboardPanel:
        """Add an information panel and return its update handle."""
        component = DashboardPanel(
            self, title, content, width=width, border_color=border_color
        )
        self._components.append(component)
        self._request_refresh()
        return component

    def add_progress(
        self,
        label: str,
        current: int | float = 0,
        total: int | float = 100,
        *,
        width: int = 24,
        color: str | None = None,
    ) -> DashboardProgress:
        """Add a progress bar and return its update handle."""
        component = DashboardProgress(
            self, label, current, total, width=width, color=color
        )
        self._components.append(component)
        self._request_refresh()
        return component

    def render(self) -> str:
        """Return the dashboard as plain terminal text."""
        output = [panel(self.title, title="PyTermix Dashboard", padding=1)]
        for component in self._components:
            if isinstance(component, DashboardPanel):
                output.append(
                    panel(
                        component.content,
                        title=component.title,
                        width=component.width,
                        border_color=component.border_color,
                    )
                )
            else:
                output.append(
                    progress(
                        component.current,
                        component.total,
                        width=component.width,
                        label=component.label,
                        color=component.color,
                    )
                )
        return "\n\n".join(output)

    def run(self, *, clear: bool = True) -> "Dashboard":
        """Display the dashboard and enable automatic TTY redraws."""
        self._running = True
        self.refresh(clear=clear)
        return self

    def refresh(self, *, clear: bool = True) -> None:
        """Render the current state.

        Interactive terminals are updated in place. Non-interactive streams
        receive a snapshot; component updates do not spam redirected output.
        Call refresh() explicitly when a new snapshot is wanted.
        """
        stream = self.file
        is_tty = bool(getattr(stream, "isatty", lambda: False)())
        rendered = self.render()
        line_count = len(rendered.splitlines())

        if is_tty:
            if self._running and self._last_line_count:
                # The cursor is on the line after the previous frame.
                # Move to its first line and clear the old frame.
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
