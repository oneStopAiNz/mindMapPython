"""Ctrl+double auto-walk's rise/sink-and-square-up path (app/walk.py).

The bug this guards: a pivot far off the eye's height left the walker on its
old level, tilting the gaze up at a high wall point (or down at a low one).
With a horizontal surface normal handed to walk_to, step() now glides the
eye to the standoff anchor ON that normal at the pivot's own height — climbing
OR sinking, whichever the height gap needs — and settles the gaze LEVEL onto
the pivot: the arrival view is orthogonal to the face, never tilted. Classic
(floor-level) arrivals keep their exact shipped kinematics — guarded here too.
Same MainWindow/offscreen pattern as tests/unit/test_walk_mode.py.
"""

import math
import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import QEvent, QPointF, Qt                # noqa: E402
from PySide6.QtGui import QKeyEvent, QMouseEvent              # noqa: E402

from mindmap.app.walk import (WALK_TO_MIN_ARRIVE,             # noqa: E402
                              WALK_TO_RISE, WALK_TO_STANDOFF)


def _win(qapp):
    from mindmap.app.window import MainWindow
    return MainWindow(boot_scene=False)


def _run(w, ticks=400, dt=0.05):
    """Step the controller until the auto-walk resolves, then coast to rest."""
    for _ in range(ticks):
        w.step(dt=dt)
        if w._walk_to is None:
            break
    for _ in range(120):                   # let the velocity glide settle
        w.step(dt=dt)


def _facing(w, point):
    """Unit gaze vector the rig actually renders (camera.target - position)."""
    c = w.vp.camera
    p = c.position()
    g = [c.target[i] - p[i] for i in range(3)]
    n = math.sqrt(sum(v * v for v in g))
    return [v / n for v in g]


def test_walk_to_with_normal_floats_the_anchor_on_it(qapp):
    """walk_to(point, normal): _wall parks STANDOFF back along the
    viewer-side normal at the PIVOT's height; _walk_to keeps the splat."""
    win = _win(qapp)
    w = win.viewport.walk
    w.enter()
    w.eye = [0.0, 0.0, 0.0]
    w.walk_to([80.0, 160.0, 0.0], (-1.0, 0.0, 0.0))
    assert w._walk_to == [80.0, 160.0, 0.0]
    assert w._wall == [80.0 - WALK_TO_STANDOFF, 160.0, 0.0]
    w.walk_to([80.0, 160.0, 0.0])          # no normal: classic, no anchor
    assert w._wall is None


def test_rise_mode_meets_the_pivot_level_and_square(qapp):
    """The shipped fix: a high wall point is met at its own height, short
    of the face, with the gaze settled horizontal onto it (orthogonal to a
    vertical wall) — not a look-up from the floor."""
    win = _win(qapp)
    w = win.viewport.walk
    w.enter()
    w.eye = [0.0, 0.0, 0.0]
    w.yaw = w._yaw_t = 0.0
    w.elev = w._elev_t = 0.0
    w._write_camera()
    w.walk_to([80.0, 160.0, 0.0], (-1.0, 0.0, 0.0))
    _run(w)
    assert w._walk_to is None and w._wall is None    # arrival resolved
    assert w.active                                  # still in walk mode
    assert w.eye[1] > 160.0 - WALK_TO_STANDOFF       # rose to the height band
    assert 80.0 - w.eye[0] > 1.0                     # stopped short, not through
    assert abs(w._elev_t) < 1e-9                     # final gaze target: level
    assert abs(w._yaw_t + math.pi / 2) < 0.05        # square onto the face
    assert w.elev < 0.02 and w.elev > -0.5           # easing lands near level
    g = _facing(w, (80.0, 160.0, 0.0))
    assert g[1] < 0.15                               # rendered gaze: not up


def test_classic_walk_to_a_high_point_keeps_floor_behaviour(qapp):
    """No normal (e.g. stubbed picks, floor-ish facets): the classic
    yaw-only stride is untouched — the eye does NOT climb."""
    win = _win(qapp)
    w = win.viewport.walk
    w.enter()
    w.eye = [0.0, 0.0, 0.0]
    w.yaw = w._yaw_t = -math.pi / 2
    w.elev = w._elev_t = 0.0
    w._write_camera()
    w.walk_to([80.0, 160.0, 0.0])
    _run(w)
    assert w._walk_to is None
    assert abs(w.eye[1]) < 1e-6                      # stayed on the floor
    assert w.eye[0] > 40.0                           # still covered ground


def test_rise_mode_cancels_clear_the_anchor_everywhere(qapp):
    win = _win(qapp)
    w = win.viewport.walk
    vp = win.viewport
    w.enter()
    w.eye = [0.0, 0.0, 0.0]
    w.walk_to([80.0, 160.0, 0.0], (-1.0, 0.0, 0.0))
    assert w._wall is not None
    # sprint alone keeps the auto-walk (and its anchor) alive
    shift = QKeyEvent(QEvent.KeyPress, Qt.Key_Shift, Qt.NoModifier)
    assert w.eventFilter(vp, shift) is True
    assert w._wall is not None
    # a real movement key hands the controls back: both clear together
    a = QKeyEvent(QEvent.KeyPress, Qt.Key_A, Qt.NoModifier)
    assert w.eventFilter(vp, a) is True
    assert w._walk_to is None and w._wall is None
    w.eventFilter(vp, QKeyEvent(QEvent.KeyRelease, Qt.Key_A, Qt.NoModifier))
    w.eventFilter(vp, QKeyEvent(QEvent.KeyRelease, Qt.Key_Shift, Qt.NoModifier))
    # grabbing the gaze with a look cancels both too
    w.walk_to([80.0, 160.0, 0.0], (-1.0, 0.0, 0.0))
    w.prime_look()
    assert w._walk_to is None and w._wall is None
    # and disarming (external camera change) drops the pending rise walk
    w.walk_to([80.0, 160.0, 0.0], (-1.0, 0.0, 0.0))
    vp.camera.set_state((0.0, 300.0, -300.0), (0.0, 0.0, 0.0))
    w.step(dt=0.016)
    assert not w.active
    assert w._walk_to is None and w._wall is None


def test_double_click_high_wall_pivot_arms_rise_mode(qapp):
    """End-to-end gesture: Ctrl+double on a HIGH splat whose pick reported a
    wall-like normal queues the classic pivot AND arms the rise anchor."""
    win = _win(qapp)
    vp = win.viewport
    w = vp.walk
    w.enter()
    w.eye = [0.0, 0.0, 0.0]
    w.yaw = w._yaw_t = 0.0
    w.elev = w._elev_t = 0.0
    w._write_camera()
    vp.pick_splat = lambda x, y: {"payload": {}, "index": 7,
                                  "point": (80.0, 200.0, 0.0),
                                  "dist": 215.0, "perp": 0.0,
                                  "normal": (-1.0, 0.0, 0.0)}
    w.face((80.0, 200.0, 0.0))            # look at the wall so the pixel hit
    w.yaw, w.elev = w._yaw_t, w._elev_t   #   projects in front, like real use
    w._write_camera()
    e = QMouseEvent(QEvent.Type.MouseButtonDblClick, QPointF(400.0, 300.0),
                    QPointF(400.0, 300.0), Qt.LeftButton, Qt.NoButton,
                    Qt.ControlModifier)
    vp.mouseDoubleClickEvent(e)
    assert w.pivot == [80.0, 200.0, 0.0]
    assert w.pivot_normal == (-1.0, 0.0, 0.0)
    assert w._walk_to == [80.0, 200.0, 0.0]
    assert w._wall == [80.0 - WALK_TO_STANDOFF, 200.0, 0.0]
    assert abs(w._yaw_t + math.pi / 2) < 1e-9        # turned toward the wall
    assert w._elev_t < 0.0                           # toward the anchor up there


def test_double_click_below_rise_threshold_stays_classic(qapp):
    """A pivot only slightly above the eye keeps the shipped floor walk: no
    anchor, gaze straight at the point (test_walk_mode guards the rest)."""
    win = _win(qapp)
    vp = win.viewport
    w = vp.walk
    w.enter()
    w.eye = [0.0, 0.0, 0.0]
    w.yaw = w._yaw_t = 0.0
    w.elev = w._elev_t = 0.0
    w._write_camera()
    vp.pick_splat = lambda x, y: {"payload": {}, "index": 7,
                                  "point": (80.0, WALK_TO_RISE - 1.0, 0.0),
                                  "dist": 80.0, "perp": 0.0,
                                  "normal": (-1.0, 0.0, 0.0)}
    w.face((80.0, WALK_TO_RISE - 1.0, 0.0))     # keep the pivot in front of
    w.yaw, w.elev = w._yaw_t, w._elev_t         #   the camera, like a real hit
    w._write_camera()
    e = QMouseEvent(QEvent.Type.MouseButtonDblClick, QPointF(400.0, 300.0),
                    QPointF(400.0, 300.0), Qt.LeftButton, Qt.NoButton,
                    Qt.ControlModifier)
    vp.mouseDoubleClickEvent(e)
    assert w._walk_to == [80.0, WALK_TO_RISE - 1.0, 0.0]
    assert w._wall is None                           # classic stride


def test_double_click_floor_normal_falls_back_to_classic(qapp):
    """A flat FLOOR facet under a high click (e.g. a tall shelf's top) has
    no horizontal normal to square up against: no anchor is armed."""
    win = _win(qapp)
    vp = win.viewport
    w = vp.walk
    w.enter()
    w.eye = [0.0, 0.0, 0.0]
    vp.pick_splat = lambda x, y: {"payload": {}, "index": 7,
                                  "point": (80.0, 200.0, 0.0),
                                  "dist": 215.0, "perp": 0.0,
                                  "normal": (0.02, 1.0, 0.0)}
    e = QMouseEvent(QEvent.Type.MouseButtonDblClick, QPointF(400.0, 300.0),
                    QPointF(400.0, 300.0), Qt.LeftButton, Qt.NoButton,
                    Qt.ControlModifier)
    vp.mouseDoubleClickEvent(e)
    assert w._walk_to == [80.0, 200.0, 0.0]
    assert w._wall is None


def test_sink_mode_meets_a_low_pivot_level_and_square(qapp):
    """The mirror of test_rise_mode: hovering ABOVE a wall point, the walk
    SINKS to its height, stops short of the face and settles the gaze
    level — no staring down at the pivot from hover."""
    win = _win(qapp)
    w = win.viewport.walk
    w.enter()
    w.eye = [0.0, 260.0, 0.0]
    w.yaw = w._yaw_t = 0.0
    w.elev = w._elev_t = 0.0
    w._write_camera()
    w.walk_to([80.0, 100.0, 0.0], (-1.0, 0.0, 0.0))
    assert w._wall == [80.0 - WALK_TO_STANDOFF, 100.0, 0.0]
    _run(w)
    assert w._walk_to is None and w._wall is None    # arrival resolved
    assert w.active
    assert w.eye[1] < 260.0 - WALK_TO_RISE           # actually descended
    assert w.eye[1] < 100.0 + WALK_TO_STANDOFF       # sank into the band
    assert 80.0 - w.eye[0] > 1.0                     # stopped short of the face
    assert abs(w._elev_t) < 1e-9                     # gaze target: level again
    assert abs(w._yaw_t + math.pi / 2) < 0.05        # square onto the face
    g = _facing(w, (80.0, 100.0, 0.0))
    assert g[1] > -0.15                              # rendered gaze: not down


def test_double_click_low_wall_pivot_arms_sink_mode(qapp):
    """End-to-end mirror: hovering, Ctrl+double on a LOWER wall splat arms
    the same anchor machinery (the gate is |pivot - eye|, not just above)."""
    win = _win(qapp)
    vp = win.viewport
    w = vp.walk
    w.enter()
    w.eye = [0.0, 300.0, 0.0]
    w.yaw = w._yaw_t = 0.0
    w.elev = w._elev_t = 0.35                        # looking down the wall
    w._write_camera()
    vp.pick_splat = lambda x, y: {"payload": {}, "index": 9,
                                  "point": (80.0, 90.0, 0.0),
                                  "dist": 215.0, "perp": 0.0,
                                  "normal": (-1.0, 0.0, 0.0)}
    w.face((80.0, 90.0, 0.0))                        # keep the pivot in front
    w.yaw, w.elev = w._yaw_t, w._elev_t
    w._write_camera()
    e = QMouseEvent(QEvent.Type.MouseButtonDblClick, QPointF(400.0, 300.0),
                    QPointF(400.0, 300.0), Qt.LeftButton, Qt.NoButton,
                    Qt.ControlModifier)
    vp.mouseDoubleClickEvent(e)
    assert w._walk_to == [80.0, 90.0, 0.0]
    assert w._wall == [80.0 - WALK_TO_STANDOFF, 90.0, 0.0]
    assert w._elev_t > 0.0                           # gaze dipped toward it


def test_double_click_small_height_gap_stays_classic_downwards(qapp):
    """The symmetric dead band: a pivot only slightly BELOW the eye keeps
    the classic stride — no needless sink."""
    win = _win(qapp)
    vp = win.viewport
    w = vp.walk
    w.enter()
    w.eye = [0.0, 100.0, 0.0]
    w.yaw = w._yaw_t = 0.0
    w.elev = w._elev_t = 0.0
    w._write_camera()
    vp.pick_splat = lambda x, y: {"payload": {}, "index": 9,
                                  "point": (80.0, 100.0 - WALK_TO_RISE + 1.0, 0.0),
                                  "dist": 80.0, "perp": 0.0,
                                  "normal": (-1.0, 0.0, 0.0)}
    w.face((80.0, 100.0 - WALK_TO_RISE + 1.0, 0.0))  # keep the pivot in front
    w.yaw, w.elev = w._yaw_t, w._elev_t
    w._write_camera()
    e = QMouseEvent(QEvent.Type.MouseButtonDblClick, QPointF(400.0, 300.0),
                    QPointF(400.0, 300.0), Qt.LeftButton, Qt.NoButton,
                    Qt.ControlModifier)
    vp.mouseDoubleClickEvent(e)
    assert w._wall is None                           # classic stride, no sink
