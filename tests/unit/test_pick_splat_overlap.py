"""Topic / GLB asset vs splat AABB overlap picking.

Design contract (app extension, 2026-12-20): a splat asset's pick box is the
coarse robust AABB around a point cloud, so pure nearest-ENTRY made every
topic/GLB asset INTERSECTING a cluster unselectable — the box front always
won. pick() now lets a splat box win only when it FULLY occludes the nearest
non-splat hit (that hit's t behind the box EXIT). An embedded hit keeps the
selection; splats remain click-selectable where nothing else is hit, and
fully-in-front splats still select. mm-pick.js mirrors this rule.
"""

import math
import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np

from mindmap.app.viewport_pick import PickMixin
from mindmap.spec_constants import CAMERA

# Straight-on rig: eye on +Z looking at the origin, centre pixel ray travels
# along -Z so t = 500 - z for every box (no perspective skew on the axis).
EYE = (0.0, 0.0, 500.0)


class _Cam:
    near, far = CAMERA.near, 2000.0

    def __init__(self):
        self.target = [0.0, 0.0, 0.0]

    def position(self):
        return np.array(EYE, "f8")


class _Host(PickMixin):
    """Bare PickMixin host: exactly the attributes pick() touches."""

    def __init__(self, topics=(), asset_nodes=()):
        self.topics = [dict(t) for t in topics]
        self.fillers = []
        self.asset_nodes = list(asset_nodes)
        self.camera = _Cam()

    def width(self):
        return 800

    def height(self):
        return 600


def _topic(uid="t1", z=0.0, x=0.0, s=50.0):
    return {"uid": uid, "pos": [x, 0.0, z], "rot": [0, 0, 0],
            "scale": [s, s, s], "_box_y": 0.0}


def _asset(center, half, kind="glb", name="a", visible=True, state="ready"):
    return {"name": name, "kind": kind, "state": state, "visible": visible,
            "center": list(center), "half": list(half),
            "transform": {"position": list(center), "rotation": [0, 0, 0],
                          "scale": [1, 1, 1]}}


SPLAT = _asset([0.0, 0.0, 100.0], [200.0, 200.0, 200.0], kind="splat",
               name="cloud")           # spans z -100..300 → t 200..600
TOPIC_BACK = _topic("t1", z=-50.0)     # spans z -75..-25 → entry t 525 (inside)


def _pick(host):
    return host.pick(host.width() / 2.0, host.height() / 2.0)


# ------------------------------------------------------------------ the fix
def test_topic_inside_splat_box_is_selectable():
    host = _Host(topics=[TOPIC_BACK], asset_nodes=[dict(SPLAT)])
    sel = _pick(host)
    assert sel is not None and sel[0] == "topic"
    assert sel[1] == "t1"


def test_glb_asset_intersecting_splat_beats_the_splat():
    glb = _asset([0.0, 0.0, 200.0], [30.0, 30.0, 30.0])   # entry t 270, inside
    host = _Host(topics=[TOPIC_BACK], asset_nodes=[dict(SPLAT), glb])
    sel = _pick(host)
    assert sel is not None and sel[0] == "asset" and sel[1] is glb


# --------------------------------------------------- preserved old behaviour
def test_splat_fully_in_front_still_wins():
    front = _asset([0.0, 0.0, 400.0], [50.0, 50.0, 50.0], kind="splat",
                   name="front")        # t 50..150 — occludes the topic at 525
    host = _Host(topics=[TOPIC_BACK], asset_nodes=[front, dict(SPLAT)])
    sel = _pick(host)
    assert sel is not None and sel[0] == "asset" and sel[1] is front


def test_splat_selected_when_nothing_else_hit():
    off = _topic("side", x=5000.0)      # misses every box on this ray
    host = _Host(topics=[off], asset_nodes=[dict(SPLAT)])
    sel = _pick(host)
    assert sel is not None and sel[0] == "asset" and sel[1] is host.asset_nodes[0]


def test_topic_closer_than_splat_front_unaffected():
    near = _topic("near", z=400.0)      # entry t ~50, in front of the box
    host = _Host(topics=[near], asset_nodes=[dict(SPLAT)])
    sel = _pick(host)
    assert sel is not None and sel[0] == "topic" and sel[1] == "near"


def test_hidden_splat_box_never_steals():
    hid = dict(SPLAT, visible=False)
    host = _Host(topics=[TOPIC_BACK], asset_nodes=[hid])
    sel = _pick(host)
    assert sel is not None and sel[0] == "topic"


def test_pending_splat_node_ignored():
    pending = dict(SPLAT, state="pending")
    host = _Host(topics=[TOPIC_BACK], asset_nodes=[pending])
    sel = _pick(host)
    assert sel is not None and sel[0] == "topic"


# ---------------------------------------------------------------- slab pair
def test_slab_pair_entry_exit():
    o = np.array([0.0, 0.0, 500.0], "f8")
    d = np.array([0.0, 0.0, -1.0], "f8")
    mn, mx = np.array([[-10.0, -10.0, -10.0]]), np.array([[10.0, 10.0, 10.0]])
    t0, t1 = PickMixin._slab_pair(o, d, mn, mx)
    assert float(t0[0]) == 490.0 and float(t1[0]) == 510.0
    # a miss reports inf on BOTH halves
    t0, t1 = PickMixin._slab_pair(o, d, mn + [500.0, 0.0, 0.0], mx + [500.0, 0.0, 0.0])
    assert math.isinf(float(t0[0])) and math.isinf(float(t1[0]))
    # origin inside: entry 0, real exit
    t0, t1 = PickMixin._slab_pair(np.zeros(3), d, mn, mx)
    assert float(t0[0]) == 0.0 and float(t1[0]) == 10.0
