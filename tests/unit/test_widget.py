"""Core utility tests for mindmap.render.widget (spec §3.6 layout maths).

The radial menu UI component was retired whole on 2026-12-04 (decision D26);
these Qt-free helpers stay — they back whatever replaces the widget. The
former Viewport-level tests (frame build, fan visibility, click dispatch on
the billboarded buttons) left with the UI.
"""

import math

import numpy as np

from mindmap.render.widget import (ARC_CENTER, ARC_RADIUS, CLOSED_GEAR, FAN_BUTTONS,
                                   OPEN_GEAR, billboard_basis, fan_positions,
                                   pick_button, splash_mesh)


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


def test_gear_anchor_points_defined():
    # kept for the replacement UI: gear parks corner vs upper-right
    assert CLOSED_GEAR == (42.0, 34.0) and OPEN_GEAR == (-30.0, -2.0)
    assert ARC_CENTER == (0.0, 9.0, 0.0)
