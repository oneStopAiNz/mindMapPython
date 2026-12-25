"""Single-splat click picking + the splat-pivot gesture (app/viewport_splat_pick.py).

The heart of the bug this file guards: a splat asset's ROOT (node origin) sits
at the capture median — clicking the visible surface must resolve to the ONE
Gaussian under the cursor, in world space, with its node transform applied.
Tests run Qt-free: the pure `splat_ray_hit`/`splat_face_normal` directly, and
the mixin through a stub composing PickMixin + SplatPickMixin with a real
OrbitCamera (the ray math must match what paintGL renders, so no fake camera).
Gesture tests synthesise QMouseEvents + a walk stub — no widgets, no app.
"""

import math

import numpy as np

from PySide6.QtCore import QEvent, QPointF, Qt
from PySide6.QtGui import QMouseEvent

from mindmap.app.history import HistoryMixin
from mindmap.app.viewport_actions import ActionsMixin
from mindmap.app.viewport_pick import PickMixin
from mindmap.app.viewport_splat_pick import (SplatPickMixin, splat_face_normal,
                                             splat_ray_hit)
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
        self.walk = type("W", (), {"pivot": None, "pivot_normal": None,
                                   "active": True})()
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


class _AddHost(ActionsMixin, HistoryMixin):
    """add_topic needs only the marker state + topic bookkeeping; the
    record_edit scope is a no-op without hist_init()."""

    def __init__(self, marker, y, floats):
        self.axis_marker = marker
        self.axis_marker_y = y
        self.axis_marker_floats = floats
        self.topics = []
        self.next_topic_idx = 0

    def _rebuild_dynamic(self):
        pass

    def _set_selection(self, *args):
        pass

    def update(self):
        pass


def test_add_topic_lands_at_floated_helper():
    """Regression: after a splat pivot snapped the axis helper mid-air onto a
    splat face, Add Topic must create the topic AT the helper — the floated
    height was silently dropped and the topic fell to the default y=70."""
    t = _AddHost([8.0, -2.0], 143.5, True).add_topic("on the splat", (1, 0, 0), False)
    assert list(t["pos"]) == [8.0, 143.5, -2.0]


def test_add_topic_ground_marker_keeps_default_height():
    """Web §7.5 parity stays: with the marker seated on the ground the topic
    keeps the default insertion height (y=70) at the marker's x/z."""
    t = _AddHost([8.0, -2.0], 0.5, False).add_topic("ground", (1, 0, 0), False)
    assert list(t["pos"]) == [8.0, 70.0, -2.0]


def test_add_topic_stub_without_float_attr_is_safe():
    """Hosts predating the float flag (light test stubs) must keep working."""
    h = _AddHost([8.0, -2.0], 143.5, False)
    del h.axis_marker_floats
    t = h.add_topic("legacy", (1, 0, 0), False)
    assert list(t["pos"]) == [8.0, 70.0, -2.0]


def test_pivot_splat_at_moves_helper_and_queues_walk_pivot():
    vp = _VP()
    vp._add_splat("sha1", _payload([(0.0, 0.0, 0.0), (8.0, 0.0, 0.0)]),
                  _model(ty=5.0))
    x, y = _project(vp, (8.0, 5.0, 0.0))
    assert vp.pivot_splat_at(x, y) is True
    assert vp.axis_marker == [8.0, 0.0]
    assert vp.axis_marker_y == 5.0
    assert vp.axis_marker_floats is True   # Add Topic must honour the height
    assert vp.walk.pivot is not None
    assert np.allclose(vp.walk.pivot, (8.0, 5.0, 0.0), atol=0.2)
    assert vp.updates == 1 and "splat pivot" in vp.status[0]
    # a sky click reports False so the gesture falls through to selection
    sx, sy = _project(vp, (900.0, 5.0, 900.0))
    assert vp.pivot_splat_at(sx, sy) is False
    assert vp.axis_marker == [8.0, 0.0]


def test_pivot_splat_at_outside_walk_anchors_orbit_now():
    """2026-12-25: the Ctrl+click pivot is live in EVERY mode. Outside walk
    nothing is queued on the walker — the orbit rig is re-anchored on the
    splat immediately with walk.exit's no-jump math: the eye stays put and
    target becomes the splat, so later drags circle it."""
    vp = _VP()
    vp.walk.active = False
    vp._add_splat("sha1", _payload([(0.0, 0.0, 0.0), (8.0, 0.0, 0.0)]),
                  _model(ty=5.0))
    x, y = _project(vp, (8.0, 5.0, 0.0))
    eye0 = list(vp.camera.position())
    assert vp.pivot_splat_at(x, y) is True
    assert vp.walk.pivot is None                 # no queued walk pivot
    assert vp.axis_marker == [8.0, 0.0]          # helper still floats
    assert vp.axis_marker_floats is True
    c = vp.camera
    assert np.allclose(c.target, (8.0, 5.0, 0.0), atol=0.2)
    assert math.dist(c.position(), eye0) < 1e-6  # the eye did not move
    assert "orbit centred on the splat now" in vp.status[0]


# ------------------------------------------------- surface normals (rise walk)

def _disc(scale=(1.0, 0.02, 1.0), quat=(1.0, 0.0, 0.0, 0.0)):
    """One-centre payload carrying the quat/scale rows splat_face_normal needs."""
    return {"n": 1, "fmt": "test",
            "center": np.array([(0.0, 0.0, 0.0)], "f4"),
            "scale": np.array([scale], "f4"),
            "quat": np.array([quat], "f4"),
            "alpha": np.ones(1, "f4"),
            "bbox_min": (-2.0, -2.0, -2.0), "bbox_max": (2.0, 2.0, 2.0)}


def test_face_normal_is_the_thin_axis_of_a_flat_disc():
    n = splat_face_normal(_disc(), _model(), 0)
    assert n is not None
    assert np.allclose(np.abs(n), (0.0, 1.0, 0.0), atol=1e-6)


def test_face_normal_follows_the_quat_and_the_node_transform():
    # _QX90: (x,y,z) -> (x,z,-y); a disc thin in local y -> world thin in -z
    q = (math.sqrt(0.5), -math.sqrt(0.5), 0.0, 0.0)
    n = splat_face_normal(_disc(quat=q), _model(), 0)
    assert n is not None
    assert np.allclose(np.abs(n), (0.0, 0.0, 1.0), atol=1e-6)
    # a node rotation enters too: Rx(90) maps that -z onto the y axis
    M = np.eye(4)
    M[1, 1], M[1, 2], M[2, 1], M[2, 2] = 0.0, -1.0, 1.0, 0.0
    n2 = splat_face_normal(_disc(quat=q), M, 0)
    assert n2 is not None and abs(n2[1]) > 0.99


def test_face_normal_rejects_blob_needle_and_missing_rows():
    assert splat_face_normal(_disc(scale=(1.0, 1.0, 1.0)), _model(), 0) is None
    assert splat_face_normal(_disc(scale=(1.0, 1.0, 0.9)), _model(), 0) is None
    assert splat_face_normal(_disc(scale=(1.0, 0.02, 0.02)), _model(), 0) is None
    assert splat_face_normal(_payload([(0.0, 0.0, 0.0)]), _model(), 0) is None
    assert splat_face_normal({"scale": np.ones((1, 3))}, _model(), 0) is None


def test_pick_splat_queues_camera_side_normal():
    """The hit dict carries the disc's thin-axis normal flipped TOWARD the
    camera (two-sided normals: the visible face is the viewer's side)."""
    vp = _VP()
    vp._add_splat("sha1", _disc(scale=(6.0, 0.02, 6.0)), _model(ty=5.0))
    x, y = _project(vp, (0.0, 5.0, 0.0))
    hit = vp.pick_splat(x, y)
    assert hit is not None and hit["normal"] is not None
    nx, ny, nz = hit["normal"]
    assert abs(abs(ny) - 1.0) < 1e-3 and nx * nx + nz * nz < 1e-3
    assert ny > 0.0                       # camera floats above: normal points up
    assert vp.pivot_splat_at(x, y) is True
    assert vp.walk.pivot_normal == hit["normal"]


class _StubWalk:
    """Walk-controller face for the gesture hook: records what was queued."""

    def __init__(self, eye=(0.0, 0.0, 0.0)):
        self.active = True
        self.eye = list(eye)
        self.pivot = None
        self.pivot_normal = None
        self.to = None
        self.normal = None

    def face(self, point):
        return True

    def walk_to(self, point, normal=None):
        self.to, self.normal = list(point), normal


def test_double_click_arms_rise_only_for_high_wall_pivots():
    vp = _VP()
    vp.walk = _StubWalk()
    vp.pick_splat = lambda x, y: {"payload": {}, "index": 0,
                                  "point": (80.0, 200.0, 40.0),
                                  "dist": 215.0, "perp": 0.0,
                                  "normal": (-1.0, 0.0, 0.0)}
    e = QMouseEvent(QEvent.Type.MouseButtonDblClick, QPointF(400.0, 300.0),
                    QPointF(400.0, 300.0), Qt.LeftButton, Qt.NoButton,
                    Qt.ControlModifier)
    assert vp.splat_pivot_double(e) is True
    assert vp.walk.to == [80.0, 200.0, 40.0]          # pivot walked to
    assert vp.walk.normal == (-1.0, 0.0, 0.0)         # rise mode armed
    # below the WALK_TO_RISE band the classic stride is kept
    vp.pick_splat = lambda x, y: {"payload": {}, "index": 0,
                                  "point": (80.0, 4.0, 40.0),
                                  "dist": 80.0, "perp": 0.0,
                                  "normal": (-1.0, 0.0, 0.0)}
    assert vp.splat_pivot_double(e) is True
    assert vp.walk.normal is None
    # a floor-flat facet (vertical normal) offers nothing to square up to
    vp.pick_splat = lambda x, y: {"payload": {}, "index": 0,
                                  "point": (80.0, 200.0, 40.0),
                                  "dist": 215.0, "perp": 0.0,
                                  "normal": (0.05, 1.0, 0.0)}
    assert vp.splat_pivot_double(e) is True
    assert vp.walk.normal is None


def test_double_click_below_eye_arms_sink_mode():
    """The mirror: hovering ABOVE a wall pivot arms the same anchor gate —
    step() then fakes its SINK until the eye meets the point's height."""
    vp = _VP()
    vp.walk = _StubWalk(eye=(0.0, 300.0, 0.0))
    vp.pick_splat = lambda x, y: {"payload": {}, "index": 0,
                                  "point": (80.0, 40.0, 40.0),
                                  "dist": 215.0, "perp": 0.0,
                                  "normal": (-1.0, 0.0, 0.0)}
    e = QMouseEvent(QEvent.Type.MouseButtonDblClick, QPointF(400.0, 300.0),
                    QPointF(400.0, 300.0), Qt.LeftButton, Qt.NoButton,
                    Qt.ControlModifier)
    assert vp.splat_pivot_double(e) is True
    assert vp.walk.to == [80.0, 40.0, 40.0]
    assert vp.walk.normal == (-1.0, 0.0, 0.0)         # sink mode armed


def test_double_click_falls_back_to_the_reverse_ray():
    """No splat normal available (puffy facet / old stub payloads): the
    approach direction degrades to the horizontal reverse pick ray."""
    vp = _VP()
    vp.walk = _StubWalk()
    vp.camera.elevation = math.radians(30.0)   # gaze INTO the scene, not straight down
    vp.pick_splat = lambda x, y: {"payload": {}, "index": 0,
                                  "point": (0.0, 200.0, 0.0),
                                  "dist": 215.0, "perp": 0.0}
    e = QMouseEvent(QEvent.Type.MouseButtonDblClick, QPointF(400.0, 300.0),
                    QPointF(400.0, 300.0), Qt.LeftButton, Qt.NoButton,
                    Qt.ControlModifier)
    assert vp.splat_pivot_double(e) is True
    n = vp.walk.normal
    assert n is not None and n[1] == 0.0
    assert abs(math.hypot(n[0], n[2]) - 1.0) < 1e-9
