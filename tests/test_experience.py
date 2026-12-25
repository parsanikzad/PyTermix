from io import StringIO
import pytest
from pytermix import LiveBorder, Termi, celebration, particles, rainbow, typing, wave

def test_termi_is_explicit_and_non_intrusive():
    stream = StringIO()
    pet = Termi(file=stream)
    pet.hello()
    assert "Termi" in stream.getvalue()
    assert "Ready to code" in stream.getvalue()

def test_termi_can_be_hidden():
    stream = StringIO()
    pet = Termi(file=stream)
    pet.hide()
    pet.celebrate()
    assert stream.getvalue() == ""

def test_termi_can_be_disabled():
    stream = StringIO()
    Termi(enabled=False, file=stream).hello()
    assert stream.getvalue() == ""

def test_rainbow_returns_text():
    result = rainbow("PyTermix")
    assert all(char in result for char in "PyTermix")
    assert "\x1b[" in result

def test_rainbow_can_be_disabled():
    assert rainbow("plain", enabled=False) == "plain"

def test_typing_writes_without_sleep_when_speed_zero():
    stream = StringIO()
    typing("hello", speed=0, file=stream)
    assert stream.getvalue() == "hello\n"

def test_wave_returns_multiple_lines():
    assert wave("hi", frames=3).splitlines() == ["hi", " hi", "  hi"]

def test_particles_is_deterministic():
    assert particles(count=10) == particles(count=10)

def test_celebration_contains_message():
    assert "SUCCESS" in celebration()

def test_live_border_styles():
    for style in ("single", "double", "rounded"):
        rendered = LiveBorder(style=style).render("hello", enabled=False)
        assert "hello" in rendered
        assert "\033[" not in rendered

def test_live_border_animated_frames_change_color():
    border = LiveBorder(animated=True)
    first = border.next_frame("x")
    second = border.next_frame("x")
    assert first != second

def test_live_border_rejects_unknown_style():
    with pytest.raises(ValueError): LiveBorder(style="neon")
