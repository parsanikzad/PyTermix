"""Composable terminal dashboards for PyTermix."""

from __future__ import annotations

import sys
from typing import TextIO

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
        """Replace the panel content and redraw a running dashboard."""
        self.content = content
        self._dashboard._refresh_if_running()


class DashboardProgress:
    """A progress bar that redraws its parent dashboard when updated."""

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
        """Update progress and redraw the dashboard if it is running."""
        next_total = self.total if total is None else total
        if next_total <= 0:
            raise ValueError("total must be greater than zero")
        self.current = current
        self.total = next_total
        self._dashboard._refresh_if_running()


class Dashboard:
    """Build a simple terminal dashboard from reusable UI components.

    Example:
        app = Dashboard("My Application")
        status = app.add_panel("Status", "Starting...")
        download = app.add_progress("Download", total=100)
        app.run()

        status.update("Connected")
        download.update(75)
    """

    def __init__(self, title: str, *, file: TextIO | None = None) -> None:
        if not isinstance(title, str) or not title.strip():
            raise ValueError("title must be a non-empty string")
        self.title = title
        self.file = file
        self._components: list[DashboardPanel | DashboardProgress] = []
        self._running = False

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
        """Render the dashboard and enable automatic redraws on updates."""
        self._running = True
        self.refresh(clear=clear)
        return self

    def refresh(self, *, clear: bool = True) -> None:
        """Redraw the dashboard using the configured output stream."""
        stream = self.file if self.file is not None else sys.stdout
        if clear and hasattr(stream, "isatty") and stream.isatty():
            stream.write("\033[2J\033[H")
        stream.write(self.render() + "\n")
        stream.flush()

    def stop(self) -> None:
        """Disable automatic redraws. The last dashboard remains on screen."""
        self._running = False

    def _refresh_if_running(self) -> None:
        if self._running:
            self.refresh()
