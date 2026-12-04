"""Radial widget layout/pick helpers — Qt-free utilities (spec §3.6 constants).

Half-disc splash: CircleGeometry(50, 25, 0, pi), black @0.95 opacity,
billboarded; buttons fanned at radius 30, arc step pi/4, center (0, 9, 0)
in splash-local space.

STATUS (decision D26, 2026-12-04): the radial menu UI component
(app/viewport_widget.py + its GL/texture/paint wiring) has been RETIRED —
the user plans a different interaction. These pure helpers are kept and
unit-tested for that future implementation.

NOTE (decision D17): the web app ships no capture of the OPENED fan, so the
angular ORDER of the buttons on the arc is reconstructed from the bundle code
(mainMenuButtons push order: color, typography, dimensions, back) starting at
angle 0; the gear (menu toggle) parks at the bbox corner when open and floats
upper-right when closed. Actions/behaviour/textures ARE exactly recovered.
"""

from __future__ import annotations

import math

import numpy as np

SPLASH_RADIUS = 50.0
SPLASH_SEGMENTS = 25
SPLASH_OPACITY = 0.95
ARC_CENTER = (0.0, 9.0, 0.0)
ARC_RADIUS = 30.0
ARC_STEP = math.pi / 4
BUTTON_SIZE = 16.0                     # quad half-extent guess (visual scale)

# fan order when opened (code-recovered list order)
FAN_BUTTONS = ("color", "typography", "dimensions", "back", "light")

CLOSED_GEAR = (42.0, 34.0)             # splash-local offsets when menu closed
OPEN_GEAR = (-30.0, -2.0)


def fan_positions(names=FAN_BUTTONS, center=ARC_CENTER, radius=ARC_RADIUS,
                  step=ARC_STEP):
    """Splash-local (x, y) for each fanned button, starting at angle 0 CCW."""
    out = []
    for i, nm in enumerate(names):
        a = i * step
        out.append((nm, (center[0] + radius * math.cos(a), center[1] + radius * math.sin(a))))
    return out


def billboard_basis(cam_eye: np.ndarray, anchor: np.ndarray):
    """Orthonormal (right, up) of a plane facing the camera at `anchor`."""
    n = cam_eye - np.asarray(anchor, "f8")
    ln = np.linalg.norm(n)
    n = n / ln if ln > 1e-9 else np.array([0.0, 0.0, -1.0])
    up_hint = np.array([0.0, 1.0, 0.0])
    right = np.cross(up_hint, n)
    if np.linalg.norm(right) < 1e-6:
        right = np.array([1.0, 0.0, 0.0])
    right /= np.linalg.norm(right)
    up = np.cross(n, right)
    up /= np.linalg.norm(up)
    return right, up, n


def world_button_pos(anchor, right, up, local_xy):
    a = np.asarray(anchor, "f8")
    return a + right * local_xy[0] + up * local_xy[1]


def pick_button(o, d, button_worlds, radius_frac=0.65, size=BUTTON_SIZE):
    """Nearest billboard button whose quad contains the ray hit (sphere approx).

    button_worlds: [(name, np.array xyz)]. Returns name or None.
    """
    best, best_t = None, 1e18
    o = np.asarray(o, "f8")
    d = np.asarray(d, "f8")
    r = size * radius_frac
    for name, pos in button_worlds:
        op = o - pos
        b = float(d @ op)
        c = float(op @ op) - r * r
        disc = b * b - c
        if disc < 0:
            continue
        t = -b - math.sqrt(disc)
        if t < 0:
            t = -b + math.sqrt(disc)
            if t < 0:
                continue
        if t < best_t:
            best, best_t = name, t
    return best


def splash_mesh():
    """Half-disc fan (CircleGeometry(50, 25, 0, pi) equivalent) in LOCAL plane."""
    tris = []
    for i in range(SPLASH_SEGMENTS):
        a0 = math.pi * i / SPLASH_SEGMENTS
        a1 = math.pi * (i + 1) / SPLASH_SEGMENTS
        tris.append((0.0, 0.0))
        tris.append((SPLASH_RADIUS * math.cos(a0), SPLASH_RADIUS * math.sin(a0)))
        tris.append((SPLASH_RADIUS * math.cos(a1), SPLASH_RADIUS * math.sin(a1)))
    return np.array(tris, "f4")
