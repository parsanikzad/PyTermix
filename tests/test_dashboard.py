from io import StringIO

import pytest

from pytermix import Dashboard


def test_dashboard_renders_panels_and_progress():
    stream = StringIO()
    app = Dashboard("Worker", file=stream)
    app.add_panel("Status", "Running")
    app.add_progress("Download", current=5, total=10, color=None)

    rendered = app.render()

    assert "Worker" in rendered
    assert "Status" in rendered
    assert "Running" in rendered
    assert "Download" in rendered
    assert "50%" in rendered


def test_component_updates_redraw_running_dashboard():
    stream = StringIO()
    app = Dashboard("Worker", file=stream)
    status = app.add_panel("Status", "Starting")
    progress = app.add_progress("Download", color=None)

    app.run(clear=False)
    initial_output = stream.getvalue()
    status.update("Ready")
    progress.update(75)

    output = stream.getvalue()
    assert "Starting" in initial_output
    assert "Ready" in output
    assert "75%" in output


def test_stop_disables_automatic_redraw():
    stream = StringIO()
    app = Dashboard("Worker", file=stream)
    status = app.add_panel("Status", "Ready")
    app.run(clear=False)
    app.stop()

    before = stream.getvalue()
    status.update("Stopped")

    assert stream.getvalue() == before


def test_invalid_dashboard_title():
    with pytest.raises(ValueError):
        Dashboard(" ")


def test_invalid_progress_total_and_width():
    app = Dashboard("Worker")
    with pytest.raises(ValueError):
        app.add_progress("Download", total=0)
    with pytest.raises(ValueError):
        app.add_progress("Download", width=0)
