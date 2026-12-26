"""Camera ▸ Black Fog + Fog Settings… (§2 menu, §9 rendering, 2026-12-26).

Covers: the viewport flag + set_fog (never an undo step — a render setting,
not a scene edit); the full fog uniform set (render/fog.py) present in every
fog program; the paint-side uniform fan-out with its change-guard; the fog
attribute clamps; and the checkable Camera-menu contract (label, Ctrl+B,
viewport sync). Fog was originally a View-menu toggle with baked constants.
"""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest

from mindmap.app import shaders
from mindmap.render.fog import FOG_GLSL

pytest.importorskip("PySide6")


@pytest.fixture()
def vp(qapp):
    from mindmap.app.viewport import Viewport
    v = Viewport()
    v.resize(900, 600)
    return v


# --------------------------------------------------------------------- state
def test_fog_enabled_by_default(vp):
    assert vp.fog_enabled is True


def test_fog_shape_defaults_are_the_original_look(vp):
    """Old scenes never touched these: the spec defaults must reproduce the
    pre-feature exp2-black fog exactly."""
    s = vp.fog_settings()
    assert s == {"enabled": True, "color": [0.0, 0.0, 0.0],
                 "density": 0.002, "falloff": 2.0, "opacity": 1.0,
                 "min_distance": 0.0, "max_distance": 0.0}


def test_set_fog_flips_flag_and_records_nothing(vp):
    assert vp.set_fog(False) is False and vp.fog_enabled is False
    assert vp.set_fog(True) is True and vp.fog_enabled is True
    assert not vp.can_undo()          # render setting, not a scene edit


def test_set_fog_attr_clamps_and_records_nothing(vp):
    assert vp.set_fog_attr("fog_density", 5.0) == 1.0        # top of the band
    assert vp.set_fog_attr("fog_density", -3.0) == 0.0
    assert vp.set_fog_attr("fog_opacity", 42.0) == 1.0
    assert vp.set_fog_attr("fog_falloff", 0.0) == 0.05       # min guard > 0
    assert vp.set_fog_attr("fog_color", (2.0, -1.0, 0.5)) == (1.0, 0.0, 0.5)
    assert not vp.can_undo()


def test_apply_fog_settings_roundtrips(vp):
    rec = {"enabled": False, "color": [0.2, 0.4, 0.6], "density": 0.01,
           "falloff": 3.0, "opacity": 0.5, "min_distance": 50.0,
           "max_distance": 900.0}
    got = vp.apply_fog_settings(rec)
    assert got == rec | {"enabled": False}
    assert vp.fog_enabled is False
    # partial records keep untouched attributes
    vp.apply_fog_settings({"density": 0.004})
    assert vp.fog_density == pytest.approx(0.004)
    assert vp.fog_opacity == 0.5 and vp.fog_max_distance == 900.0


# -------------------------------------------------------------------- shaders
FOG_PROGS = ("FRAG_LAMBERT", "FRAG_TEXT", "FRAG_BASIC", "FRAG_GROUND",
             "FRAG_TEX", "FRAG_SPLAT")


@pytest.mark.parametrize("name", FOG_PROGS)
def test_every_fog_program_uses_the_shared_chunk(name):
    body = getattr(shaders, name)
    for uni in ("uniform float u_fog_off;", "uniform vec3 u_fog_color;",
                "uniform float u_fog_density;", "uniform float u_fog_falloff;",
                "uniform float u_fog_opacity;", "uniform float u_fog_min;",
                "uniform float u_fog_max;"):
        assert uni in body, f"{name} lost {uni!r}"
    # exactly one fog computation per main(), routed through the shared helper
    # (the chunk itself carries the definition, so count the CALLS)
    assert body.count("float fog =") == 1
    assert "mindmap_fog(depth)" in body or "mindmap_fog(v_fogd)" in body
    assert "u_fog_color, fog)" in body
    assert "FOG_DENSITY" not in body and "FOG_COLOR" not in body


def test_stochastic_splat_program_shares_the_chunk():
    from mindmap.render import splatstoch_shaders
    body = splatstoch_shaders.FRAG_STOCH
    assert "uniform vec3 u_fog_color;" in body
    assert "float fog = mindmap_fog(" in body
    assert "FOG_DENSITY" not in body


def test_chunk_gate_math_matches_the_classic_exp2():
    """The shipped look: density 0.002, falloff 2, open window, black colour
    must equal the pre-2026 formula (1 - exp(-(D*d)^2)) toward black."""
    assert "float f = 1.0 - exp(-pow(max(u_fog_density * d, 0.0), u_fog_falloff));" \
        in FOG_GLSL
    assert "(1.0 - u_fog_off)" in FOG_GLSL


# --------------------------------------------------------------------- paint
class _Uni:
    """moderngl uniform proxy: program["name"].value = x"""

    def __init__(self):
        self.value = None


class _Prog(dict):
    def __getitem__(self, key):
        return dict.setdefault(self, key, _Uni())


FOG_UNIS = ("u_fog_off", "u_fog_color", "u_fog_density", "u_fog_falloff",
            "u_fog_opacity", "u_fog_min", "u_fog_max")


def test_apply_fog_uniform_fans_out_and_skips_unchanged(vp):
    progs = {n: _Prog() for n in ("p_lambert", "p_text", "p_basic", "p_ground",
                                  "p_tex", "p_splat")}
    for n, p in progs.items():
        setattr(vp, n, p)
    vp.fog_enabled = False
    vp._apply_fog_uniform()
    assert all(p["u_fog_off"].value == 1.0 for p in progs.values())
    assert all(all(p[u].value is not None for u in FOG_UNIS)
               for p in progs.values())
    vp._apply_fog_uniform()                  # unchanged -> no rewrite
    for p in progs.values():
        p.clear()
    vp._apply_fog_uniform()
    assert all(not p for p in progs.values())
    # any fog knob (not just the gate) re-arms the fan-out
    vp.fog_density = 0.004
    vp._apply_fog_uniform()
    assert all(p["u_fog_density"].value == 0.004 for p in progs.values())
    assert all(p["u_fog_off"].value == 1.0 for p in progs.values())


# ---------------------------------------------------------------------- menu
def _camera_actions(win):
    for ma in win.menuBar().actions():
        if ma.menu() and ma.menu().title() == "&Camera":
            return ma.menu().actions()
    raise AssertionError("no Camera menu")


def test_camera_menu_fog_toggle_contract(qapp):
    from mindmap.app.window import MainWindow
    win = MainWindow(boot_scene=False)
    try:
        hit = next(a for a in _camera_actions(win)
                   if "Black Fog" in a.text().replace("&", ""))
        assert hit.isCheckable() and hit.isChecked()
        assert hit.shortcut().toString() == "Ctrl+B"
        hit.trigger()                         # user click path
        assert win.viewport.fog_enabled is False
        assert hit.isChecked() is False
        hit.trigger()
        assert win.viewport.fog_enabled is True
        assert hit.isChecked() is True
        # the old View menu no longer carries it
        for ma in win.menuBar().actions():
            if ma.menu() and ma.menu().title() == "&View":
                assert not any("Black Fog" in a.text()
                               for a in ma.menu().actions())
    finally:
        win.close()


def test_act_fog_keeps_checkable_in_sync(qapp):
    """Programmatic flip (e.g. a scene load) keeps the menu tick honest."""
    from mindmap.app.window import MainWindow
    win = MainWindow(boot_scene=False)
    try:
        hit = next(a for a in _camera_actions(win)
                   if "Black Fog" in a.text().replace("&", ""))
        win.viewport.set_fog(False)           # state flips without the menu
        # the viewport hook re-ticks it (on_view_settings -> _sync_camera_ui)
        assert win.viewport.fog_enabled is False
        assert hit.isChecked() is False
        win.act_fog()                          # menu action flips from state
        assert win.viewport.fog_enabled is True
        assert hit.isChecked() is True
    finally:
        win.close()


def test_fog_settings_menu_entry_opens_dialog(qapp):
    from mindmap.app.window import MainWindow
    win = MainWindow(boot_scene=False)
    try:
        hit = next(a for a in _camera_actions(win)
                   if "Fog Settings" in a.text().replace("&", ""))
        hit.trigger()
        assert win._fog_dlg is not None and win._fog_dlg.isVisible()
        assert not win._fog_dlg.isModal()
        # sliders mirror the viewport state
        win.viewport.apply_fog_settings({"density": 0.01, "opacity": 0.25})
        win._fog_dlg.sync()
        assert win._fog_dlg.density.value() == 1000
        assert win._fog_dlg.opacity.value() == 25
        # a slider tick writes back live
        win._fog_dlg.falloff.setValue(35)
        assert win.viewport.fog_falloff == pytest.approx(3.5)
        win._fog_dlg.reset()
        assert win.viewport.fog_density == pytest.approx(0.002)
        assert win.viewport.fog_falloff == pytest.approx(2.0)
    finally:
        win.close()
