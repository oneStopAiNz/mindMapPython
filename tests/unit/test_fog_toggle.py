"""View ▸ Black Fog toggle (§2 menu, §9 rendering).

Covers: the viewport flag + set_fog (never an undo step — a render setting,
not a scene edit); the u_fog_off gate present (and complete) in every fog
program; the paint-side uniform fan-out with its change-guard; and the
checkable View-menu contract (label, Ctrl+B, viewport sync).
"""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest

from mindmap.app import shaders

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


def test_set_fog_flips_flag_and_records_nothing(vp):
    assert vp.set_fog(False) is False and vp.fog_enabled is False
    assert vp.set_fog(True) is True and vp.fog_enabled is True
    assert not vp.can_undo()          # render setting, not a scene edit


# -------------------------------------------------------------------- shaders
FOG_PROGS = ("FRAG_LAMBERT", "FRAG_TEXT", "FRAG_BASIC", "FRAG_GROUND",
             "FRAG_TEX", "FRAG_SPLAT")


@pytest.mark.parametrize("name", FOG_PROGS)
def test_every_fog_program_gates_the_blend(name):
    body = getattr(shaders, name)
    assert "uniform float u_fog_off;" in body
    # every fog computation must carry the gate (no half-converted program)
    assert body.count("float fog =") == body.count("(1.0 - u_fog_off)")


# --------------------------------------------------------------------- paint
class _Uni:
    """moderngl uniform proxy: program["name"].value = x"""

    def __init__(self):
        self.value = None


class _Prog(dict):
    def __getitem__(self, key):
        return dict.setdefault(self, key, _Uni())


def test_apply_fog_uniform_fans_out_and_skips_unchanged(vp):
    progs = {n: _Prog() for n in ("p_lambert", "p_text", "p_basic", "p_ground",
                                  "p_tex", "p_splat")}
    for n, p in progs.items():
        setattr(vp, n, p)
    vp.fog_enabled = False
    vp._apply_fog_uniform()
    assert all(p["u_fog_off"].value == 1.0 for p in progs.values())
    assert vp._fog_off_applied == 1.0
    for p in progs.values():
        p.clear()
    vp._apply_fog_uniform()                  # unchanged -> no rewrite
    assert all(not p for p in progs.values())
    vp.fog_enabled = True
    vp._apply_fog_uniform()
    assert all(p["u_fog_off"].value == 0.0 for p in progs.values())


# ---------------------------------------------------------------------- menu
def _view_actions(win):
    for ma in win.menuBar().actions():
        if ma.menu() and ma.menu().title() == "&View":
            return ma.menu().actions()
    raise AssertionError("no View menu")


def test_view_menu_fog_toggle_contract(qapp):
    from mindmap.app.window import MainWindow
    win = MainWindow(boot_scene=False)
    try:
        hit = next(a for a in _view_actions(win)
                   if "Black Fog" in a.text().replace("&", ""))
        assert hit.isCheckable() and hit.isChecked()
        assert hit.shortcut().toString() == "Ctrl+B"
        hit.trigger()                         # user click path
        assert win.viewport.fog_enabled is False
        assert hit.isChecked() is False
        hit.trigger()
        assert win.viewport.fog_enabled is True
        assert hit.isChecked() is True
    finally:
        win.close()


def test_act_fog_keeps_checkable_in_sync(qapp):
    """Programmatic flip (e.g. future key binding) keeps the menu tick honest."""
    from mindmap.app.window import MainWindow
    win = MainWindow(boot_scene=False)
    try:
        hit = next(a for a in _view_actions(win)
                   if "Black Fog" in a.text().replace("&", ""))
        win.viewport.set_fog(False)           # state flips without the menu
        win.act_fog()                          # menu action re-syncs from state
        assert win.viewport.fog_enabled is True
        assert hit.isChecked() is True
    finally:
        win.close()
