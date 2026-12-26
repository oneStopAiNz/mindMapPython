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
from mindmap.app.viewport_splat_pick import SplatPickMixin, _near_ray_rows
from mindmap.spec_constants import CAMERA

# Straight-on rig: eye on +Z looking at the origin, centre pixel ray travels
# along -Z so t = 500 - z for every box (no perspective skew on the axis).
EYE = (0.0, 0.0, 500.0)


class _Cam:
    near, far = CAMERA.near, 2000.0
    fov = CAMERA.fov          # _ray reads the live focal length (Camera menu, §6.16)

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


# ------------------------------------------- splat in front of another splat
class _SplatHost(SplatPickMixin, _Host):
    """Host whose splats carry real Gaussians (world-space, identity model)."""

    ctx = None

    def __init__(self, clouds, **kw):
        super().__init__(asset_nodes=[c[0] for c in clouds], **kw)
        self._splat_payloads = {}
        for node, pts in clouds:
            node["file"], node["sha"] = node["name"] + ".ply", node["name"]
            if pts is None:
                continue                      # not resident on the CPU
            C = np.asarray(pts, "f4")
            self._splat_payloads[node["sha"]] = {
                "center": C, "scale": np.full((len(C), 3), 2.0, "f4"),
                "alpha": np.ones(len(C), "f4"),
                "bbox_min": C.min(0) - 5.0, "bbox_max": C.max(0) + 5.0}

    def _splat_model(self, node):
        return np.eye(4)

    def _bundle_draw_nodes(self):
        return []


def _room():                                  # encloses the eye at z=500
    return _asset([0.0, 0.0, 0.0], [900.0] * 3, kind="splat", name="room")


def _prop(z=200.0):
    return _asset([0.0, 0.0, z], [20.0] * 3, kind="splat", name="prop")


def _precise(host):
    return host.pick(host.width() / 2.0, host.height() / 2.0, precise=True)


def test_prop_inside_environment_box_wins_on_boxes_alone():
    host = _Host(asset_nodes=[_room(), _prop()])
    assert _pick(host)[1]["name"] == "prop"


def test_front_gaussian_surface_decides_between_splats():
    wall = [[0.0, 0.0, -300.0]]
    host = _SplatHost([(_room(), wall), (_prop(), [[0.0, 0.0, 200.0]])])
    assert _precise(host)[1]["name"] == "prop"
    # the same prop BEHIND the environment's wall is hidden: the wall is picked
    host = _SplatHost([(_room(), wall), (_prop(-600.0), [[0.0, 0.0, -600.0]])])
    assert _precise(host)[1]["name"] == "room"


def test_gap_in_the_prop_selects_the_environment_behind():
    host = _SplatHost([(_room(), [[0.0, 0.0, -300.0]]),
                       (_prop(), [[18.0, 0.0, 200.0]])])
    assert _precise(host)[1]["name"] == "room"


def test_partly_covered_prop_still_wins_the_click():
    host = _SplatHost([(_room(), [[0.0, 0.0, 205.0]]),
                       (_prop(), [[0.0, 0.0, 200.0]])])
    host._splat_payloads["room"]["alpha"][:] = 0.5       # thin veil in front
    assert _precise(host)[1]["name"] == "prop"


def test_prop_beats_topic_behind_it_and_gap_shows_the_topic():
    host = _SplatHost([(_room(), [[0.0, 0.0, -300.0]]),
                       (_prop(), [[0.0, 0.0, 200.0]])], topics=[TOPIC_BACK])
    assert _precise(host)[1]["name"] == "prop"
    host = _SplatHost([(_prop(), [[18.0, 0.0, 200.0]])], topics=[TOPIC_BACK])
    assert _precise(host) == ("topic", "t1")


def test_non_resident_or_unhit_splats_fall_back_to_boxes():
    host = _SplatHost([(_room(), None), (_prop(), None)])
    assert _precise(host)[1]["name"] == "prop"
    host = _SplatHost([(_room(), [[500.0, 0.0, 0.0]]),
                       (_prop(), [[18.0, 0.0, 200.0]])])
    assert _precise(host)[1]["name"] == "prop"


def test_float32_prefilter_never_drops_an_exact_hit():
    rng = np.random.default_rng(3)
    n = 20000
    p = {"center": rng.normal(0, 8, (n, 3)).astype("f4"),
         "scale": np.exp(rng.normal(-3, 1, (n, 3))).astype("f4"),
         "alpha": rng.random(n).astype("f4")}
    M = np.eye(4)
    M[:3, :3] = np.linalg.qr(rng.normal(size=(3, 3)))[0] * 11.0
    M[:3, 3] = (-1000.0, 60.0, 35.0)
    for _ in range(20):
        o = M[:3, 3] + rng.normal(0, 150, 3)
        d = M[:3, 3] + rng.normal(0, 40, 3) - o
        d /= np.linalg.norm(d)
        w = p["center"].astype("f8") @ M[:3, :3].T + M[:3, 3] - o
        along = w @ d
        perp2 = np.maximum((w * w).sum(1) - along ** 2, 0.0)
        r = 2.0 * np.cbrt((p["scale"].astype("f8") @ np.abs(M[:3, :3]).T).prod(1))
        exact = np.flatnonzero((along > 0.05) & (p["alpha"] > 0.25) & (
            perp2 <= np.maximum(r, 4.0 * along / 600.0) ** 2))
        rows = _near_ray_rows(p["center"], p["scale"], p["alpha"], M[:3, :3],
                              M[:3, 3], o, d, 600.0, 4.0, 2.0, 0.25)
        assert set(exact) <= set(rows)


def test_near_but_invisible_splats_do_not_steal_the_click():
    # tiny environment splat 3 px off the ray, in front: contributes nothing
    host = _SplatHost([(_room(), [[1.5, 0.0, 300.0], [0.0, 0.0, -300.0]]),
                       (_prop(), [[0.0, 0.0, 200.0]])])
    host._splat_payloads["room"]["scale"][0] = 0.01
    assert _precise(host)[1]["name"] == "prop"


def test_clicking_again_reaches_the_buried_splat():
    host = _SplatHost([(_room(), [[0.0, 0.0, 300.0]] * 6),
                       (_prop(), [[0.0, 0.0, 200.0]])])
    host._sel = {"obj": None}

    def click(cycle=True):
        sel = host.pick_click(400.0, 300.0, cycle)
        host._sel = {"obj": sel[1]}
        return sel[1]["name"]
    assert [click(), click(), click(False), click()] == ["room", "prop", "prop", "room"]
    host.camera.target = [0.0, 0.0, 1.0]        # view changed: starts over
    assert click() == "room"
