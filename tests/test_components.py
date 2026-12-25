import pytest
from pytermix import banner, panel, progress, table

def test_banner_contains_text():
    result = banner("PyTermix")
    assert "PyTermix" in result
    assert "╔" in result

def test_table_renders_rows():
    result = table(["Name", "Language"], [["Parsa", "Python"]])
    assert "Parsa" in result
    assert "Python" in result

def test_table_rejects_bad_row():
    with pytest.raises(ValueError): table(["A", "B"], [["only one"]])

def test_progress_percentage():
    assert "75%" in progress(3, 4)

def test_progress_rejects_zero_total():
    with pytest.raises(ValueError): progress(1, 0)

def test_panel_right_alignment_option():
    result = panel("abc", width=12, align="right")
    assert "abc" in result
