import pytest
from pytermix import panel

def test_panel_contains_content_and_title():
    result = panel("Hello", title="Welcome")
    assert "Hello" in result
    assert "Welcome" in result
    assert "┌" in result and "└" in result

def test_panel_rejects_negative_padding():
    with pytest.raises(ValueError): panel("Hello", padding=-1)

def test_panel_rejects_too_small_width():
    with pytest.raises(ValueError): panel("Hello", width=3)
