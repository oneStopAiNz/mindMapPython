"""Single-splat click picking + the splat-pivot gesture (app/viewport_splat_pick.py).

The heart of the bug this file guards: a splat asset's ROOT (node origin) sits
at the capture median — clicking the visible surface must resolve to the ONE
Gaussian under the cursor, in world space, with its node transform applied.
Tests run Qt-free: the pure `splat_ray_hit` directly, and the mixin through a
stub composing PickMixin + SplatPickMixin with a real OrbitCamera (the ray math
must match what paintGL renders, so no fake camera).
"""

import math

import numpy as np

from mindmap.app.viewport_actions import ActionsMixin
from mindmap.app.viewport_pick import PickMixin
from mindmap.app.viewport_splat_pick import SplatPickMixin, splat_ray_hit
from mindmap.render.camera import OrbitCamera
from mindmap.render.matrix import look_at, perspective
from mindmap.spec_constants import CAMERA


def _payload(centers, scale=0.5, alpha=1.0, mask=None):
    C = np.asarray(centers, "f4")
    n = len(C)
    al = np.full(n, alpha, "f4") if mask is None else np.asarray(mask, "f4")
    return {"n": n, "fmt": "test", "center": C,
            "scale": np.full((n, 3), scale, "f4"), "alpha": al,
            "bbox_min": C.min(0) - 2.0, "bbox_max": C.max(0) + 2.0}


def _model(tx=0.0, ty=0.0, tz=0.0, s=1.0):
    M = np.eye(4)
    M[:3, :3] *= s
    M[0, 3], M[1, 3], M[2, 3] = tx, ty, tz
    return M


# --------------------------------------------------------------- pure core

def test_hit_is_the_face_splat_not_the_root():
    # grid on y=5, 10-unit spacing, sigmas 0.5 (hit radius 1.0): a ray through
    # one column hits exactly that splat, and NOT the node origin (0,0,0)
    pts = [(ix, 5.0, iz) for ix in (-10.0, 0.0, 10.0)
           for iz in (-10.0, 0.0, 10.0)]
    p = _payload(pts)
    hit = splat_ray_hit(p, _model(), (0.0, 60.0, 0.0), (0.0, -1.0, 0.0), 500.0)
    assert hit is not None
    t, idx, point, perp = hit
    assert math.isclose(t, 55.0, rel_tol=1e-6)
    assert np.allclose(point, (0.0, 5.0, 0.0))
    assert perp < 1e-6
    assert np.linalg.norm(np.asarray(point)) > 1.0     # not the asset root


def test_node_transform_is_applied():
    p = _payload([(0.0, 5.0, 0.0)])
    M = _model(tx=100.0, ty=-7.0, tz=-50.0, s=2.0)
    hit = splat_ray_hit(p, M, (0.0, 20.0, -50.0), (0.0, 0.0, 1.0), 500.0)
    # local (0,5,0) -> world (100, 3, -50); ray along +z at x=0,y=20 misses.
    assert hit is None
    hit = splat_ray_hit(p, M, (100.0, 3.0, -400.0), (0.0, 0.0, 1.0), 500.0)
    assert hit is not None
    assert np.allclose(hit[2], (100.0, 3.0, -50.0), atol=1e-5)


def test_nearest_along_wins():
    # two splats stacked along the ray: the front one is the visible surface
    p = _payload([(0.0, 10.0, 0.0), (0.0, 2.0, 0.0)])
    hit = splat_ray_hit(p, _model(), (0.0, 60.0, 0.0), (0.0, -1.0, 0.0), 500.0)
    assert hit[1] == 0
    p2 = _payload([(0.0, 2.0, 0.0), (0.0, 10.0, 0.0)])
    assert splat_ray_hit(p2, _model(), (0.0, 60.0, 0.0),
                         (0.0, -1.0, 0.0), 500.0)[1] == 1


def test_transparent_splat_is_not_pickable():
    # alpha below the PICK floor (0.25, not the 0.008 draw cut — faint
    # floaters must not steal the visible surface) -> the splat behind answers
    p = _payload([(0.0, 10.0, 0.0), (0.0, 2.0, 0.0)], mask=[0.005, 1.0])
    hit = splat_ray_hit(p, _model(), (0.0, 60.0, 0.0), (0.0, -1.0, 0.0), 500.0)
    assert hit is not None and hit[1] == 1


def test_faint_front_floater_does_not_steal_the_click():
    # alpha 0.1: drawn (above the 0.008 cut) but visually gossamer; the solid
    # surface behind must win the pick
    p = _payload([(0.0, 10.0, 0.0), (0.0, 5.0, 0.0)], mask=[0.1, 1.0])
    hit = splat_ray_hit(p, _model(), (0.0, 60.0, 0.0), (0.0, -1.0, 0.0), 500.0)
    assert hit is not None and hit[1] == 1


def test_grazing_needle_yields_to_the_splat_under_the_cursor():
    # a flat needle splat IN FRONT whose long axis (3.0) points sideways at
    # the ray: its centre is 0.9 units off the ray. Volume-equivalent radius
    # 2·cbrt(3·.05·.05)=0.39 excludes it — the centred splat behind is the
    # face the user actually sees under the cursor. (The shipped first cut
    # used the MAX axis: sphere 6.0 -> the needle won, marker far off px.)
    p = {"center": np.array([(0.9, 10.0, 0.0), (0.0, 5.0, 0.0)], "f4"),
         "scale": np.array([[3.0, 0.05, 0.05], [0.5, 0.5, 0.5]], "f4"),
         "alpha": np.ones(2, "f4"), "n": 2, "fmt": "test",
         "bbox_min": (-2.0, 3.0, -2.0), "bbox_max": (3.0, 12.0, 2.0)}
    hit = splat_ray_hit(p, _model(), (0.0, 60.0, 0.0), (0.0, -1.0, 0.0), 500.0)
    assert hit is not None
    assert hit[1] == 1
    assert np.allclose(hit[2], (0.0, 5.0, 0.0))


def test_centred_splat_wins_inside_the_front_shell():
    # two OPAQUE hits: the nearer one grazes the ray (perp 0.7 of radius 1.0),
    # a slightly deeper one sits dead-centred. Within the band (6 % of t) the
    # centred splat must be picked — "under my mouse", not "in front of it".
    p = _payload([(0.7, 8.0, 0.0), (0.0, 5.0, 0.0)])
    hit = splat_ray_hit(p, _model(), (0.0, 60.0, 0.0), (0.0, -1.0, 0.0), 500.0)
    assert hit is not None and hit[1] == 1


def test_subpixel_splat_still_hits_via_pixel_floor():
    # tiny splat, deep ray: world radius ~0, but the pixel floor
    # (4 px * along / focal) must still grab a dead-centre click
    p = _payload([(0.0, 5.0, 0.0)], scale=0.001)
    focal = 0.5 * 600.0 / math.tan(math.radians(CAMERA.fov) / 2.0)
    assert splat_ray_hit(p, _model(), (0.0, 60.0, 0.0), (0.0, -1.0, 0.0),
                         focal) is not None
    # ...and an offset ray outside the floor misses: tol = 4*t/focal ≈ 0.42
    assert splat_ray_hit(p, _model(), (0.8, 60.0, 0.0), (0.0, -1.0, 0.0),
                         focal) is None


def test_chunked_scan_matches_unchunked():
    rng = np.random.default_rng(7)
    # one centre exactly on the ray path (o -> origin) guarantees a hit
    pts = [(0.0, 0.0, 0.0)] + [tuple(rng.uniform(-30, 30, 3)) for _ in range(17)]
    p = _payload(pts)
    o, d = (3.0, 40.0, -2.0), np.array([-3.0, -40.0, 2.0])
    d = d / np.linalg.norm(d)
    a = splat_ray_hit(p, _model(), o, d, 500.0, chunk_rows=1 << 20)
    b = splat_ray_hit(p, _model(), o, d, 500.0, chunk_rows=4)
    assert a is not None and b is not None
    assert a[1] == b[1] and math.isclose(a[0], b[0], rel_tol=1e-9)


def test_ray_behind_camera_misses():
    p = _payload([(0.0, 5.0, 0.0)])
    assert splat_ray_hit(p, _model(), (0.0, 60.0, 0.0), (0.0, 1.0, 0.0),
                         500.0) is None


# ----------------------------------------------------------------- mixin

class _VP(PickMixin, SplatPickMixin):
    """Bare stub: real OrbitCamera (the _ray math must be the shipped one),
    plain call counters for the rest."""

    def __init__(self):
        self.camera = OrbitCamera()
        self.camera.distance = 60.0
        self.camera.azimuth = 0.0
        self.camera.elevation = math.radians(85.0)
        self.camera.target = [0.0, 0.0, 0.0]
        self.asset_nodes = []
        self._splat_payloads = {}
        self.ctx = None
        self.axis_marker = [0.0, 0.0]
        self.axis_marker_y = 0.5
        self.walk = type("W", (), {"pivot": None})()
        self.status = []
        self.updates = 0

    def width(self):
        return 800

    def height(self):
        return 600

    def on_status(self, msg):
        self.status.append(msg)

    def update(self):
        self.updates += 1

    def _splat_model(self, node):
        return node["_model"]

    def _bundle_draw_nodes(self):
        return []

    def _add_splat(self, sha, payload, model):
        self._splat_payloads[sha] = payload
        self.asset_nodes.append({"kind": "splat", "state": "ready",
                                 "visible": True, "file": "cap.splat",
                                 "sha": sha, "_model": model})


def _project(vp, p):
    """World point -> viewport pixel with the very matrices _ray inverts."""
    proj = perspective(CAMERA.fov, vp.width() / vp.height(),
                       vp.camera.near, vp.camera.far)
    view = look_at(vp.camera.position(), vp.camera.target)
    clip = proj @ view @ np.array([p[0], p[1], p[2], 1.0], "f8")
    ndc = clip[:3] / clip[3]
    return ((ndc[0] + 1) / 2 * vp.width(), (1 - ndc[1]) / 2 * vp.height())


def test_pick_splat_resolves_one_face_world_point():
    vp = _VP()
    pts = [(ix, 0.0, iz) for ix in (-10.0, 0.0, 10.0)
           for iz in (-10.0, 0.0, 10.0)]
    vp._add_splat("sha1", _payload(pts), _model(tx=3.0, ty=1.0, tz=-4.0))
    # aim at a surface splat that is far from the node origin
    target = (10.0 + 3.0, 0.0 + 1.0, 10.0 - 4.0)
    x, y = _project(vp, target)
    hit = vp.pick_splat(x, y)
    assert hit is not None
    assert np.allclose(hit["point"], target, atol=0.2)
    assert hit["index"] == pts.index((10.0, 0.0, 10.0))


def test_pick_splat_bbox_reject_and_miss():
    vp = _VP()
    vp._add_splat("sha1", _payload([(0.0, 0.0, 0.0)]), _model())
    # a pixel looking at empty sky beside the tiny capture: no hit at all
    x, y = _project(vp, (600.0, 0.0, 600.0))
    assert vp.pick_splat(x, y) is None


def test_pick_splat_multi_node_nearest_wins():
    """Regression: two overlapping captures must compare hit DISTANCES
    (the tuple-nesting slip shipped a float-vs-tuple TypeError here; single
    payload tests never reached the comparison). Both centres sit exactly on
    the eye->target ray, so one click hits them both across two payloads."""
    vp = _VP()
    o = np.asarray(vp.camera.position(), "f8")
    t = np.asarray(vp.camera.target, "f8")
    c_near = o + (t - o) * 0.4
    c_far = o + (t - o) * 0.9
    vp._add_splat("far", _payload([c_far]), _model())
    vp._add_splat("near", _payload([c_near]), _model())
    x, y = _project(vp, c_far)          # collinear: the ray passes through both
    hit = vp.pick_splat(x, y)
    assert hit is not None
    assert hit["payload"] is vp._splat_payloads["near"]
    assert hit["index"] == 0
    assert np.allclose(hit["point"], c_near, atol=0.2)


class _A(ActionsMixin):
    def __init__(self):
        self.axis_marker = [0.0, 0.0]
        self.axis_marker_y = 42.0          # floated by a splat pivot
        self.flies = []

    def fly_to(self, center, duration=0, record=False):
        self.flies.append(center)

    def update(self):
        pass


def test_ground_doubleclick_reseats_marker_height():
    a = _A()
    assert a.move_marker_to_ground((0.0, 50.0, 0.0), (0.0, -1.0, 0.0)) is not None
    assert a.axis_marker_y == 0.5
    assert a.axis_marker == [0.0, 0.0]


def test_pivot_splat_at_moves_helper_and_queues_walk_pivot():
    vp = _VP()
    vp._add_splat("sha1", _payload([(0.0, 0.0, 0.0), (8.0, 0.0, 0.0)]),
                  _model(ty=5.0))
    x, y = _project(vp, (8.0, 5.0, 0.0))
    assert vp.pivot_splat_at(x, y) is True
    assert vp.axis_marker == [8.0, 0.0]
    assert vp.axis_marker_y == 5.0
    assert vp.walk.pivot is not None
    assert np.allclose(vp.walk.pivot, (8.0, 5.0, 0.0), atol=0.2)
    assert vp.updates == 1 and "splat pivot" in vp.status[0]
    # a sky click reports False so the gesture falls through to selection
    sx, sy = _project(vp, (900.0, 5.0, 900.0))
    assert vp.pivot_splat_at(sx, sy) is False
    assert vp.axis_marker == [8.0, 0.0]
