"""Theme Editor dialog tests (app/theme_editor.py) — offscreen, headless.

The dialog previews LIVE through the theme singleton; these pin that the
preview never writes the file, Save merges only the ui section, Revert/close
restores the disk truth, and the drift gate stays honest.
"""

from __future__ import annotations

import json

import pytest

from mindmap.app import theme
from mindmap.app.theme import UiSpec


@pytest.fixture(scope="module")
def qapp():
    from PySide6.QtWidgets import QApplication
    return QApplication.instance() or QApplication([])


@pytest.fixture(autouse=True)
def _isolate_config(tmp_path, monkeypatch):
    """Every test boots against its own config file and restores defaults."""
    cfg = tmp_path / "mindmap.json"
    cfg.write_text(json.dumps({"splat": {"sh_degree": 1},
                               "ui": {"theme": "dark", "accent": "#2f7bff",
                                      "font_family": "Segoe UI",
                                      "font_px": 13}}), encoding="utf-8")
    monkeypatch.setenv("MINDMAP_CONFIG", str(cfg))
    for var in ("MINDMAP_THEME", "MINDMAP_ACCENT", "MINDMAP_FONT_PX",
                "MINDMAP_FONT_FAMILY"):
        monkeypatch.delenv(var, raising=False)
    theme.reload()
    yield cfg
    theme.apply(None, UiSpec())


def _dialog():
    from mindmap.app.theme_editor import ThemeEditorDialog
    return ThemeEditorDialog()


def test_preview_applies_live_without_touching_file(qapp, _isolate_config):
    cfg = _isolate_config
    before = cfg.read_text(encoding="utf-8")
    dlg = _dialog()
    dlg.light_btn.setChecked(True)
    qapp.processEvents()
    assert theme.current().mode == "light"        # live restyle happened
    assert cfg.read_text(encoding="utf-8") == before   # file untouched
    dlg.deleteLater()


def test_font_slider_previews_scale(qapp, _isolate_config):
    dlg = _dialog()
    assert dlg.size.maximum() == theme.FONT_PX_RANGE[1] == 48   # 2026-12-26 raise
    dlg.size.setValue(24)
    qapp.processEvents()
    assert theme.current().font_px == 24
    assert "font-size: 24px" in qapp.styleSheet()
    assert dlg.size_label.text() == "24 px"
    dlg.size.setValue(48)
    qapp.processEvents()
    assert theme.current().font_px == 48
    dlg.deleteLater()


def test_accent_chips_preview(qapp, _isolate_config):
    from mindmap.app.theme_editor import PRESET_ACCENTS
    dlg = _dialog()
    c = PRESET_ACCENTS[2]
    dlg._set_accent(c)
    qapp.processEvents()
    assert theme.current().accent == c
    assert dlg.chips[c].isChecked()
    dlg.deleteLater()


def test_save_merges_ui_and_preserves_splat(qapp, _isolate_config):
    cfg = _isolate_config
    dlg = _dialog()
    dlg.light_btn.setChecked(True)
    dlg.size.setValue(17)
    dlg._set_accent("#00b894")
    assert dlg.save() is True
    doc = json.loads(cfg.read_text(encoding="utf-8"))
    assert doc["splat"] == {"sh_degree": 1}                  # preserved
    assert doc["ui"] == {"theme": "light", "accent": "#00b894",
                         "font_family": dlg.current_spec().font_family,
                         "font_px": 17}
    assert not dlg._dirty()
    dlg.deleteLater()


def test_revert_restores_disk_truth(qapp, _isolate_config):
    dlg = _dialog()
    dlg.dark_btn.setChecked(False)               # unsaved light preview
    qapp.processEvents()
    dlg.revert()
    qapp.processEvents()
    assert theme.current().mode == "dark"        # back to file values
    assert dlg.dark_btn.isChecked()
    dlg.deleteLater()


def test_close_without_save_reverts(qapp, _isolate_config):
    dlg = _dialog()
    dlg._set_accent("#e64980")
    qapp.processEvents()
    dlg.close()                                   # closeEvent -> revert path
    qapp.processEvents()
    assert theme.current().accent == "#2f7bff"


def test_save_corrupt_file_raises_not_clobbers(qapp, _isolate_config, tmp_path):
    bad = tmp_path / "bad.json"
    bad.write_text("{ nope", encoding="utf-8")
    dlg = _dialog()
    import mindmap.config as mc
    orig = mc.config_path
    mc.config_path = lambda: bad
    try:
        assert dlg.save() is False
        assert bad.read_text(encoding="utf-8") == "{ nope"   # left alone
    finally:
        mc.config_path = orig
        dlg.deleteLater()


def test_manifest_lists_the_editor():
    from mindmap.app import ui_surfaces
    blob = " ".join(" ".join(r) for r in ui_surfaces.SURFACES)
    assert "ThemeEditorDialog" in blob
