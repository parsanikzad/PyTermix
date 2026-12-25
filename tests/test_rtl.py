import builtins
import sys
import types

import pytest

from pytermix import rtl


def test_format_text_reports_missing_optional_dependencies(monkeypatch):
    real_import = builtins.__import__

    def fake_import(name, *args, **kwargs):
        if name == "arabic_reshaper" or name.startswith("bidi"):
            raise ImportError("not installed")
        return real_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", fake_import)
    with pytest.raises(ImportError, match=r'pytermix\[persian\]'):
        rtl.format_text("سلام")


def test_format_text_uses_reshaper_and_bidi(monkeypatch):
    reshaper = types.SimpleNamespace(reshape=lambda value: f"SHAPED:{value}")
    bidi_algorithm = types.SimpleNamespace(
        get_display=lambda value, base_dir="L": f"{base_dir}:{value}"
    )
    bidi = types.ModuleType("bidi")
    bidi.__path__ = []
    bidi.algorithm = bidi_algorithm
    monkeypatch.setitem(sys.modules, "arabic_reshaper", reshaper)
    monkeypatch.setitem(sys.modules, "bidi", bidi)
    monkeypatch.setitem(sys.modules, "bidi.algorithm", bidi_algorithm)

    assert rtl.format_text("سلام") == "R:SHAPED:سلام"
    assert rtl.format_text("سلام", base_dir="L") == "L:SHAPED:سلام"
