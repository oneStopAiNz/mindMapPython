"""Attribute Editor dock: shell wiring, transform mirroring, live write-back
with one-undo-step scoping, and the per-kind read-only rows. Qt widgets via
the pytest-qt `qapp` fixture — same shell route as tests/unit/test_outliner.py.
"""

import math

import pytest
from PySide6.QtCore import QEvent, Qt
from PySide6.QtGui import QKeyEvent
from PySide6.QtWidgets import QApplication, QPushButton

from mindmap.app.attr_editor import (ATTR_EDITOR_QSS, AttributeDock,
                                     AttributePanel)


@pytest.fixture
def win(qapp):
    from mindmap.app.window import MainWindow
    return MainWindow()


def _select_topic(win, i=0):
    vp = win.viewport
    t = vp.topics[i]
    vp._set_selection("topic", t, t["uid"], None)
    return t


# ------------------------------------------------------------------ shell glue
def test_dock_starts_hidden_and_toggles_like_outliner(win, qapp):
    d = win.attr_editor
    assert isinstance(d, AttributeDock) and isinstance(d.panel, AttributePanel)
    assert d.isHidden()
    win.act_attributes()
    qapp.processEvents()                               # let the settle run
    assert not d.isHidden() and d.isFloating()
    assert d.windowFlags() & Qt.WindowMaximizeButtonHint
    win.act_attributes()
    assert d.isHidden()
    assert "attribute editor" in win.statusBar().currentMessage()


def test_view_menu_toggle_tracks_the_dock(win):
    view = next(a for a in win.menuBar().actions()
                if a.text().startswith("&View")).menu()
    toggle = next(a for a in view.actions() if "Attribute" in a.text())
    assert toggle.isCheckable() and win.attr_editor.isHidden()
    toggle.trigger()
    assert not win.attr_editor.isHidden() and toggle.isChecked()
    win.attr_editor.hide()
    assert not toggle.isChecked()                      # window X stays in sync


def test_header_button_exists(win):
    assert "ATTRIBUTES" in [b.text() for b in win.header.findChildren(QPushButton)]


# ----------------------------------------------------------------- transform io
def test_fields_mirror_the_selected_topic(win):
    t = _select_topic(win)
    p = win.attr_editor.panel
    t["rot"] = [0.0, math.pi / 2, 0.0]
    p.rebuild()
    assert math.isclose(p._fields[("pos", 0)].value(), t["pos"][0], abs_tol=1e-3)
    # rotation shows DEGREES (the scene stores radians)
    assert math.isclose(p._fields[("rot", 1)].value(), 90.0, abs_tol=1e-3)
    assert p.name_label.text() != "No selection"


def test_spin_edit_writes_back_as_one_undo_step(win):
    vp = win.viewport
    t = _select_topic(win)
    p = win.attr_editor.panel
    before = list(t["pos"])
    n0 = len(vp.undo_stack)
    p._fields[("pos", 0)].setValue(before[0] + 7.5)    # one gesture
    p._fields[("pos", 2)].setValue(before[2] - 2.0)    # same focus session
    assert t["pos"][0] == pytest.approx(before[0] + 7.5, abs=1e-3)
    assert t["pos"][2] == pytest.approx(before[2] - 2.0, abs=1e-3)
    p._close_scope()
    assert len(vp.undo_stack) == n0 + 1                # ONE entry, not two
    assert vp.undo()                                   # restores fresh copies
    assert vp.topics[0]["pos"] == pytest.approx(before, abs=1e-3)


def test_rotation_writeback_stores_radians(win):
    t = _select_topic(win)
    p = win.attr_editor.panel
    p._fields[("rot", 0)].setValue(-90.0)
    p._close_scope()
    assert math.isclose(t["rot"][0], -math.pi / 2, abs_tol=1e-3)


def test_selection_change_rebuilds_via_signal(win):
    p = win.attr_editor.panel
    _select_topic(win)
    assert p._target is win.viewport.topics[0]
    win.viewport._set_selection(None, None, None, None)
    assert p._target is None
    assert p.name_label.text() == "No selection"
    assert all(not s.isEnabled() for s in p._fields.values())


def test_link_arrows_keep_rot_and_scale_insensitive(win):
    vp = win.viewport
    lk = vp.links[0]
    vp._set_selection("link", lk, None, None, adapter=vp._link_adapter(lk))
    p = win.attr_editor.panel
    assert p._fields[("pos", 0)].isEnabled()           # anchor is draggable
    assert not p._fields[("rot", 0)].isEnabled()
    assert not p._fields[("scale", 2)].isEnabled()


def test_poll_follows_gizmo_drag(win):
    t = _select_topic(win)
    p = win.attr_editor.panel
    t["pos"] = [t["pos"][0] + 12.0, t["pos"][1], t["pos"][2]]   # drag mutates
    p._poll()                                            # in-place, no signal
    assert math.isclose(p._fields[("pos", 0)].value(), t["pos"][0], abs_tol=1e-3)


def test_poll_rebuilds_when_target_swapped(win):
    p = win.attr_editor.panel
    _select_topic(win)
    other = win.viewport.topics[1]
    win.viewport.gizmo.attach(other)      # swapped dict without a signal
    p._poll()
    assert p._target is other


# ------------------------------------------------------- focus + palette rules
def test_dock_never_activates_over_the_viewport(win):
    """Opening (spawn, raise, re-show) must not yank window activation."""
    assert win.attr_editor.testAttribute(Qt.WA_ShowWithoutActivating)
    # chrome is un-focusable; fields only take focus on click
    p = win.attr_editor.panel
    assert p.focusPolicy() == Qt.NoFocus
    assert p.scroll.focusPolicy() == Qt.NoFocus
    for s in p._fields.values():
        assert s.focusPolicy() == Qt.ClickFocus


def test_bare_letters_reach_the_app_from_a_field(win):
    """Keyboard-safe focus (outliner chain): 'e' from a focused spinbox
    rotates the gizmo mode; the field's value is untouched."""
    t = _select_topic(win)
    spin = win.attr_editor.panel._fields[("pos", 0)]
    before = spin.value()
    e = QKeyEvent(QEvent.Type.KeyPress, Qt.Key.Key_E,
                  Qt.KeyboardModifier.NoModifier, "e")
    assert QApplication.sendEvent(spin, e)
    assert e.isAccepted()
    assert win.viewport.gizmo.mode == "rotate"
    assert spin.value() == pytest.approx(before)
    assert t["pos"][0] == pytest.approx(before, abs=1e-3)


def test_editing_keys_stay_in_the_field(win):
    """Up/Down step the number instead of orbiting; no app shortcut fires."""
    t = _select_topic(win)
    p = win.attr_editor.panel
    spin = p._fields[("scale", 0)]
    before = spin.value()
    mode0 = win.viewport.gizmo.mode
    e = QKeyEvent(QEvent.Type.KeyPress, Qt.Key.Key_Up,
                  Qt.KeyboardModifier.NoModifier, "")
    QApplication.sendEvent(spin, e)
    assert spin.value() != before
    assert win.viewport.gizmo.mode == mode0
    p._close_scope()


def test_ctrl_chords_fire_from_a_field(win):
    """While floating it is a second window, so Ctrl+chords route through the
    menu-bar matcher (outline_view._trigger_menu_chord), same as the tree."""
    _select_topic(win)
    spin = win.attr_editor.panel._fields[("pos", 0)]
    e = QKeyEvent(QEvent.Type.KeyPress, Qt.Key.Key_G,
                  Qt.KeyboardModifier.ControlModifier, "")
    assert QApplication.sendEvent(spin, e)
    assert not win.outliner.isHidden()             # Ctrl+G fired from the spin


def test_edit_done_closes_scope_and_releases_field(win):
    t = _select_topic(win)
    p = win.attr_editor.panel
    spin = p._fields[("pos", 1)]
    spin.setValue(t["pos"][1] + 4.0)               # focus-in/step opened scope
    assert p._scope_open
    p._edit_done(spin)                             # Enter path
    assert not p._scope_open
    assert len(win.viewport.undo_stack) >= 1


def test_form_background_is_pinned_dark(win):
    """The white-panel report: QScrollArea's CONTENT widget is a grandchild,
    so `> QWidget` misses it — #attrBody must carry its own dark rule.
    2026-12-26: the rule now ships in the ONE app-wide theme sheet
    (theme_qss.attr_editor_qss), not a per-dock stylesheet."""
    from PySide6.QtWidgets import QApplication
    rule = "QWidget#attrBody { background: #14161a; }"
    assert rule in ATTR_EDITOR_QSS
    assert rule in QApplication.instance().styleSheet()
