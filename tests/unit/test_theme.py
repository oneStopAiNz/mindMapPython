"""Tests for the config-driven theme engine (app/theme.py + theme_qss.py).

Covers: ui.* config parsing/validation, env overrides, accent derivation,
dark vs light palettes, font scaling through the stylesheet, and the live
reload path (apply -> file edit -> reload -> new sheet on the QApplication).
"""

from __future__ import annotations

import json

import pytest

from mindmap.app import theme
from mindmap.app.theme import UiSpec, build_palette, load_spec
from mindmap.app import theme_qss


@pytest.fixture(scope="module")
def qapp():
    from PySide6.QtWidgets import QApplication
    app = QApplication.instance() or QApplication([])
    yield app


@pytest.fixture(autouse=True)
def _restore_default_theme():
    """Never leak a mutated singleton into sibling test modules."""
    yield
    theme.apply(None, UiSpec())

CFG = {"splat": {}, "ui": {"theme": "dark", "accent": "#2f7bff",
                           "font_family": "Segoe UI", "font_px": 13}}
NO_ENV = {}


def test_defaults_when_section_missing():
    spec = load_spec({"splat": {}}, NO_ENV)
    assert spec == UiSpec()
    assert spec.mode == "dark" and spec.accent == "#2f7bff" and spec.font_px == 13


def test_file_values_and_normalisation():
    cfg = json.loads(json.dumps(CFG))
    cfg["ui"] = {"theme": "Light", "accent": "ff8800", "font_family": " Arial ",
                 "font_px": 17}
    spec = load_spec(cfg, NO_ENV)
    assert spec.mode == "light"
    assert spec.accent == "#ff8800"          # '#' added, lowercased
    assert spec.font_family == "Arial"       # trimmed
    assert spec.font_px == 17


@pytest.mark.parametrize("bad", ["bright", "DAY", ""])
def test_invalid_theme_raises(bad):
    cfg = {"ui": {"theme": bad}}
    with pytest.raises(ValueError):
        load_spec(cfg, NO_ENV)


@pytest.mark.parametrize("bad", ["nope", "#12", "#gggggg", "#1234567"])
def test_invalid_accent_raises(bad):
    with pytest.raises(ValueError):
        load_spec({"ui": {"accent": bad}}, NO_ENV)


@pytest.mark.parametrize("bad", [8, 49, "big", 13.5])
def test_invalid_font_px_raises(bad):
    with pytest.raises(ValueError):
        load_spec({"ui": {"font_px": bad}}, NO_ENV)


def test_font_px_ceiling_48_accepted():
    """Raised (2026-12-26) from 32 to 48 so the Theme Editor slider reaches a
    presentation-scale UI; 48 must validate end to end."""
    spec = load_spec({"ui": {"font_px": 48}}, NO_ENV)
    assert spec.font_px == 48
    pal = build_palette(spec)
    assert pal.px(13) == 48
    assert "font-size: 48px" in theme_qss.base_qss(pal)


def test_env_overrides_win(monkeypatch):
    monkeypatch.setenv("MINDMAP_THEME", "light")
    monkeypatch.setenv("MINDMAP_ACCENT", "#00b894")
    monkeypatch.setenv("MINDMAP_FONT_PX", "20")
    spec = load_spec(CFG)                    # file says dark/#2f7bff/13
    assert spec.mode == "light" and spec.accent == "#00b894" and spec.font_px == 20


def test_palette_accent_family_dark_light():
    dark = build_palette(UiSpec(mode="dark", accent="#2f7bff"))
    light = build_palette(UiSpec(mode="light", accent="#2f7bff"))
    assert dark.accent == light.accent == "#2f7bff"
    assert dark.accent_hover != dark.accent
    assert dark.accent_pressed != dark.accent
    assert dark.accent_soft.startswith("rgba(")
    # hover lifts in dark, sinks in light
    assert theme.luminance(dark.accent_hover) > theme.luminance(dark.accent)
    assert theme.luminance(light.accent_hover) < theme.luminance(light.accent)
    assert theme.luminance(light.bg) > theme.luminance(dark.bg)


def test_bright_accent_flips_on_accent_ink():
    pal = build_palette(UiSpec(mode="dark", accent="#ffe066"))   # bright yellow
    assert pal.on_accent == "#111317"        # dark ink for legibility


def test_font_px_scales_the_whole_sheet():
    small = theme_qss.build(build_palette(UiSpec(font_px=13)))
    big = theme_qss.build(build_palette(UiSpec(font_px=26)))
    assert "font-size: 26px" in big          # base text doubled
    assert "font-size: 13px" in small
    assert "font-size: 26px" not in small
    p = build_palette(UiSpec(font_px=26))
    assert p.px(13) == 26 and p.px(11) == 22


def test_sections_and_selectors_present():
    pal = build_palette(UiSpec())
    sheet = theme_qss.build(pal)
    for needle in ("#header QPushButton", "#navBack", "#colorPanel",
                   "#textPanel", "#tonePanel", "#outlinerDock", "#outlineTree",
                   "#attrBody", "#galleryRoot", "QMenu", "QDockWidget::title",
                   "QScrollBar::handle"):
        assert needle in sheet, needle
    # the white-panel guard: the scroll CONTENT widget keeps its explicit rule
    assert "QWidget#attrBody { background: #14161a; }" in sheet
    # the outliner regression: NO ::branch rule anywhere in the app sheet
    assert "::branch" not in sheet


def test_labels_get_explicit_ink():
    """Regression (2026-12-26): QSS parent color does not cascade to child
    QLabels — the bare QLabel rule must set ink + transparent background, or
    every dialog label renders base-style dark on the dark theme."""
    for mode in ("dark", "light"):
        pal = build_palette(UiSpec(mode=mode))
        sheet = theme_qss.base_qss(pal)
        assert f"QLabel {{ color: {pal.text}; background: transparent; }}" \
            in sheet


def test_light_sheet_recolours_surfaces():
    dark = theme_qss.build(build_palette(UiSpec(mode="dark")))
    light = theme_qss.build(build_palette(UiSpec(mode="light")))
    assert dark != light
    assert "#17181c" in dark and "#17181c" not in light


def test_apply_sets_font_and_sheet(qapp):
    pal = theme.apply(qapp, UiSpec(mode="dark", accent="#ff0000", font_px=15,
                                   font_family="Segoe UI"))
    assert theme.current() is pal
    assert "#ff0000" in qapp.styleSheet()
    assert qapp.font().pixelSize() == 15


def test_reload_picks_up_the_config_file(qapp, tmp_path, monkeypatch):
    cfg = tmp_path / "mindmap.json"
    cfg.write_text(json.dumps({"ui": {"theme": "dark", "accent": "#2f7bff"}}),
                   encoding="utf-8")
    monkeypatch.setenv("MINDMAP_CONFIG", str(cfg))
    for var in ("MINDMAP_THEME", "MINDMAP_ACCENT", "MINDMAP_FONT_PX",
                "MINDMAP_FONT_FAMILY"):
        monkeypatch.delenv(var, raising=False)
    theme.reload(qapp)
    assert theme.current().mode == "dark"
    before = qapp.styleSheet()

    cfg.write_text(json.dumps({"ui": {"theme": "light", "accent": "#00b894",
                                      "font_px": 18}}), encoding="utf-8")
    pal = theme.reload(qapp)
    assert pal.mode == "light" and pal.accent == "#00b894" and pal.font_px == 18
    assert qapp.styleSheet() != before
    assert "#00b894" in qapp.styleSheet()


def test_invalid_config_reload_raises_not_applies(qapp, tmp_path, monkeypatch):
    monkeypatch.setenv("MINDMAP_CONFIG", str(tmp_path / "bad.json"))
    (tmp_path / "bad.json").write_text(json.dumps({"ui": {"theme": "sepia"}}),
                                       encoding="utf-8")
    for var in ("MINDMAP_THEME", "MINDMAP_ACCENT", "MINDMAP_FONT_PX",
                "MINDMAP_FONT_FAMILY"):
        monkeypatch.delenv(var, raising=False)
    with pytest.raises(ValueError):
        theme.reload(qapp)
