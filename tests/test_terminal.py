from io import StringIO

import pytest

from pytermix import Terminal, Theme, THEMES


def test_classic_mode_prints_plain_content():
    stream = StringIO()
    terminal = Terminal(mode="classic", file=stream, color=False)
    terminal.print("Hello", "world")
    assert stream.getvalue() == "Hello world\n"


def test_window_mode_renders_controls_and_frame():
    stream = StringIO()
    terminal = Terminal(
        mode="window", title="Demo", file=stream, color=False, width=40
    )
    terminal.print("Hello PyTermix")
    output = stream.getvalue()
    assert "Demo" in output
    assert "●" in output
    assert "Hello PyTermix" in output
    assert "╭" in output and "╰" in output


def test_window_controls_can_be_disabled():
    terminal = Terminal(mode="window", window_controls=False, color=False)
    output = terminal.render("content")
    assert "●" not in output


def test_named_themes_exist():
    assert {"midnight", "dracula", "cyberpunk", "forest", "sunset", "nord", "monokai"} <= set(THEMES)


def test_custom_theme_validates_colors():
    custom = Theme().with_overrides(primary="#123ABC")
    assert custom.primary == "#123ABC"
    with pytest.raises(ValueError):
        Theme().with_overrides(primary="blue")


def test_invalid_mode_is_rejected():
    with pytest.raises(ValueError):
        Terminal(mode="browser")


def test_invalid_theme_is_rejected():
    with pytest.raises(ValueError):
        Terminal(theme="unknown-theme")


def test_invalid_width_is_rejected():
    with pytest.raises(ValueError):
        Terminal(width=5)
