from io import StringIO

import pytest

from pytermix import Dashboard


class TTYStream(StringIO):
    def isatty(self):
        return True


def test_dashboard_defaults_to_current_stdout(monkeypatch):
    stream = TTYStream()
    monkeypatch.setattr("sys.stdout", stream)
    app = Dashboard("Worker")
    status = app.add_panel("Status", "Starting")
    assert app.file is stream
    app.run(clear=False)
    initial = stream.getvalue()
    status.update("Ready")
    output = stream.getvalue()[len(initial):]
    assert "Ready" in output
    assert "\x1b[" in output


def test_dashboard_renders_panels_and_progress():
    stream = StringIO()
    app = Dashboard("Worker", file=stream, width=60)
    app.add_panel("Status", "Running")
    app.add_progress("Download", current=5, total=10, color=None)
    rendered = app.render()
    assert "Worker" in rendered and "Status" in rendered
    assert "Running" in rendered and "Download" in rendered
    assert "50%" in rendered


def test_panels_render_side_by_side():
    app = Dashboard("Overview", file=StringIO(), columns=2, width=60)
    app.add_panel("API", "Online")
    app.add_panel("Database", "Connected")
    rendered = app.render()
    lines = rendered.splitlines()
    assert any("API" in line and "Database" in line for line in lines)
    assert any("Online" in line and "Connected" in line for line in lines)


@pytest.mark.parametrize(
    ("status", "value"),
    [("success", "Online"), ("warning", "Busy"),
     ("error", "Failed"), ("info", "Starting")],
)
def test_status_cards_render(status, value):
    app = Dashboard("Service", file=StringIO(), width=60)
    card = app.add_status("API", value, status=status)
    assert value in app.render()
    card.update("Updated")
    assert "Updated" in app.render()


def test_invalid_status_and_layout():
    with pytest.raises(ValueError):
        Dashboard("Worker", columns=0)
    with pytest.raises(ValueError):
        Dashboard("Worker", width=10)
    with pytest.raises(ValueError):
        Dashboard("Worker").add_status("API", "Unknown", status="critical")


def test_tty_updates_redraw_in_place():
    stream = TTYStream()
    app = Dashboard("Worker", file=stream)
    status = app.add_panel("Status", "Starting")
    app.run(clear=False)
    initial = stream.getvalue()
    status.update("Ready")
    output = stream.getvalue()[len(initial):]
    assert "Ready" in output and "\x1b[" in output
    assert "Starting" not in output


def test_batch_update_redraws_only_once():
    stream = TTYStream()
    app = Dashboard("Worker", file=stream)
    status = app.add_panel("Status", "Starting")
    progress = app.add_progress("Download")
    app.run(clear=False)
    initial_length = len(stream.getvalue())
    with app.batch_update():
        status.update("Ready")
        progress.update(75)
    output = stream.getvalue()[initial_length:]
    assert output.count("\x1b[J") == 1
    assert "Ready" in output and "75%" in output


def test_non_tty_updates_do_not_spam_output():
    stream = StringIO()
    app = Dashboard("Worker", file=stream)
    status = app.add_panel("Status", "Starting")
    app.run(clear=False)
    initial = stream.getvalue()
    status.update("Ready")
    assert stream.getvalue() == initial
    assert "Ready" in app.render()
    app.refresh(clear=False)
    assert "Ready" in stream.getvalue()


def test_stop_disables_automatic_redraw():
    stream = TTYStream()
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
