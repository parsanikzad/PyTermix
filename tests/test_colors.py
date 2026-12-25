from pytermix import Color, Style, paint

def test_paint_adds_ansi_codes():
    result = paint("hello", color=Color.RED, styles=(Style.BOLD,))
    assert result.startswith("\033[31;1m")
    assert result.endswith("\033[0m")

def test_paint_can_be_disabled():
    assert paint("hello", color=Color.RED, enabled=False) == "hello"

def test_paint_without_options_is_plain():
    assert paint("hello") == "hello"
