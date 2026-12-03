"""Phase 10 radial widget tests: layout math, picking, and dispatch semantics."""

import math
import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np
import pytest

from mindmap.render.widget import (ARC_CENTER, ARC_RADIUS, CLOSED_GEAR, FAN_BUTTONS,
                                   OPEN_GEAR, billboard_basis, fan_positions,
                                   pick_button, splash_mesh)

pytest.importorskip("PySide6")


def test_fan_layout_matches_spec_arc():
    pts = fan_positions()
    assert [n for n, _ in pts] == list(FAN_BUTTONS)
    for i, (_n, (x, y)) in enumerate(pts):
        a = i * math.pi / 4
        assert abs(x - ARC_RADIUS * math.cos(a)) < 1e-9
        assert abs(y - (9.0 + ARC_RADIUS * math.sin(a))) < 1e-9


def test_billboard_basis_faces_camera():
    eye = np.array([0.0, 200.0, -400.0])
    anchor = np.array([100.0, 50.0, 0.0])
    right, up, n = billboard_basis(eye, anchor)
    to_eye = eye - anchor
    to_eye /= np.linalg.norm(to_eye)
    assert abs(float(n @ to_eye) - 1.0) < 1e-6       # normal points at camera
    assert abs(float(right @ up)) < 1e-9
    assert abs(float(np.linalg.norm(right)) - 1) < 1e-9


def test_pick_button_nearest():
    o = np.array([0.0, 0.0, -100.0])
    d = np.array([0.0, 0.0, 1.0])
    color = np.array([80.0, 0.0, 20.0])
    worlds = [("light", np.array([0.0, 0.0, 0.0])), ("color", color)]
    assert pick_button(o, d, worlds) == "light"
    d2 = color - o
    d2 = d2 / np.linalg.norm(d2)          # aim exactly at the color button
    assert pick_button(o, d2, worlds) == "color"
    d3 = np.array([0.0, 500.0, -100.0]) - o
    d3 = d3 / np.linalg.norm(d3)
    assert pick_button(o, d3, worlds) is None


def test_splash_mesh_half_disc():
    m = splash_mesh()
    assert len(m) == 25 * 3                       # 25 segments x 3 verts
    r = np.linalg.norm(m, axis=1)
    assert r.max() <= 50.0 + 1e-4
    assert m[:, 1].min() >= -1e-4                 # y >= 0 => half disc


@pytest.fixture(scope="module")
def vp(qapp):
    from mindmap.app.viewport import Viewport
    return Viewport()


def test_widget_gear_present_when_selected(vp):
    eye = np.array(vp.camera.position())
    vp.select_mode = True
    t = vp._topic("topic1")
    vp._set_selection("topic", t, "topic1", None)
    st = vp._widget_frame(eye)
    assert st is not None
    names = [n for n, _ in vp._widget_worlds]
    assert "settings" in names            # gear always visible w/ selection
    assert "color" not in names           # fan hidden while closed


def test_widget_open_shows_fan(vp):
    eye = np.array(vp.camera.position())
    vp.widget_open = True
    vp._widget_anim = 1.0
    vp._widget_frame(eye)
    names = [n for n, _ in vp._widget_worlds]
    assert set(FAN_BUTTONS) <= set(names)


def test_widget_light_toggle_and_stub(vp):
    vp.widget_open = True
    vp._widget_anim = 1.0
    eye = np.array(vp.camera.position())
    st = vp._widget_frame(eye)
    anchor, right, up = st["anchor"], st["right"], st["up"]
    idx = list(FAN_BUTTONS).index("light")
    a = idx * math.pi / 4
    lx = ARC_CENTER[0] + ARC_RADIUS * math.cos(a)
    ly = ARC_CENTER[1] + ARC_RADIUS * math.sin(a)
    pos = anchor + right * lx + up * ly
    origin = eye.copy()
    d = pos - origin
    d /= np.linalg.norm(d)
    t = vp._topic("topic1")
    vp._sel = {"kind": "topic", "uid": "topic1", "obj": t, "filler": None}
    before = t["light_off"]
    assert vp.widget_click(origin, d, eye)
    assert t["light_off"] != before


def test_widget_stub_buttons_report(vp):
    vp.widget_open = True
    vp._widget_anim = 1.0
    vp._widget_worlds = [("typography", np.array([0.0, 0.0, 0.0]))]
    msgs = []
    vp.on_status = msgs.append
    o = np.array([0.0, 0.0, -100.0])
    d = np.array([0.0, 0.0, 1.0])
    assert vp.widget_click(o, d, np.array([0.0, 0.0, -100.0]))
    assert "stub" in msgs[-1]
