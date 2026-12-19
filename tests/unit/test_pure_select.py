"""'q' pure selection mode (2026-12-19): the transform gizmo hides while
selection + every edit key stay live.

Contract pinned here:
  * toggle_pure_select hides the gizmo even with a target attached,
  * re-selecting (PickMixin._set_selection) keeps it hidden,
  * q again — or w/e/r via gizmo_set_mode — brings it back,
  * select-mode (s) off/on still obeys pure_select,
  * a gizmo drag never survives the hide.
"""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest

pytest.importorskip("PySide6")


@pytest.fixture()
def vp(qapp):
    from mindmap.app.viewport import Viewport
    v = Viewport()
    v.resize(900, 600)
    if v.topics:                       # gizmo normally attaches in initializeGL
        v.gizmo.attach(v.topics[0])
        v.gizmo.visible = True
    return v


def test_q_hides_and_shows_the_gizmo(vp):
    assert vp.toggle_pure_select() is True
    assert vp.gizmo.visible is False
    assert vp.toggle_pure_select() is False
    assert vp.gizmo.visible is True


def test_selection_still_works_hidden(vp):
    vp.toggle_pure_select()
    t = vp.topics[1]
    vp._set_selection("topic", t, t["uid"], None)
    assert vp._sel["obj"] is t and vp.selected_uid == t["uid"]
    assert vp.gizmo.visible is False   # re-picking must not reveal the gizmo


def test_transform_modes_leave_pure_select(vp):
    for mode in ("rotate", "translate", "scale"):
        vp.toggle_pure_select()
        assert vp.gizmo.visible is False
        vp.gizmo_set_mode(mode)        # w/e/r: gizmo wanted again
        assert vp.pure_select is False and vp.gizmo.visible is True
        assert vp.gizmo.mode == mode


def test_select_mode_off_on_obeys_pure_select(vp):
    vp.toggle_pure_select()
    vp.toggle_select_mode()            # s off: everything hides
    assert vp.gizmo.visible is False
    vp.toggle_select_mode()            # s on: still pure selection
    assert vp.gizmo.visible is False
    vp.toggle_pure_select()            # exit mode with s still on
    assert vp.gizmo.visible is True


def test_entering_pure_select_drops_hover_and_drag(vp):
    vp.gizmo.hover = ("x", "axis")
    vp._gizmo_dragging = True          # q pressed mid-drag (button still down)
    vp.toggle_pure_select()            # entering pure select must cancel it
    assert vp.gizmo.hover is None
    assert vp._gizmo_dragging is False and vp.gizmo.active_handle() is None
    assert vp.gizmo.visible is False
