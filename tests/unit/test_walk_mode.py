"""'/' walk mode behaviour (app/walk.py).

Covers the camera hand-off (enter keeps the pose, exit restores the orbit
band), the smoothed kinematics (look eases toward its target, walk velocity
glides through accel/coast/settle), and the event-filter key capture incl.
Q/E vertical. Uses the real MainWindow under the offscreen platform (qapp
from pytest-qt), same pattern as tests/unit/test_fullscreen.py.
"""

import math
import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import QEvent, QPointF, Qt                # noqa: E402
from PySide6.QtGui import QKeyEvent, QMouseEvent              # noqa: E402
from PySide6.QtWidgets import QLineEdit                       # noqa: E402

from mindmap.app.walk import (LOOK_SENS, PITCH_LIMIT, SPEED_MAX,  # noqa: E402
                              SPEED_MIN, SPRINT_FACTOR, WALK_PIVOT)


def _win(qapp):
    from mindmap.app.window import MainWindow
    return MainWindow(boot_scene=False)


def _key(ev_type, qkey, text=""):
    return QKeyEvent(ev_type, qkey, Qt.KeyboardModifier.NoModifier, text)


def test_window_wires_the_handler(qapp):
    win = _win(qapp)
    assert "toggle_walk" in win.keymap.handlers
    assert win.keymap.state["walk_active"] is False
    # '/' through the normal key-press chain enters walk, again exits
    win.keyPressEvent(_key(QEvent.KeyPress, Qt.Key_Slash, "/"))
    assert win.viewport.walk.active
    assert win.keymap.state["walk_active"] is True
    win.keyPressEvent(_key(QEvent.KeyPress, Qt.Key_Slash, "/"))
    assert not win.viewport.walk.active
    assert win.keymap.state["walk_active"] is False


def test_enter_keeps_pose_and_pivots_ahead(qapp):
    win = _win(qapp)
    c = win.viewport.camera
    before_pos = c.position()
    g0 = [c.target[i] - before_pos[i] for i in range(3)]
    n0 = math.sqrt(sum(v * v for v in g0))
    win.viewport.walk.enter()
    assert c.distance == WALK_PIVOT
    after_pos = c.position()
    assert max(abs(after_pos[i] - before_pos[i]) for i in range(3)) < 1e-6
    g1 = [c.target[i] - after_pos[i] for i in range(3)]
    n1 = math.sqrt(sum(v * v for v in g1))
    # gaze direction unchanged (pivot 4 units ahead along the same line)
    assert max(abs(g1[i] / n1 - g0[i] / n0) for i in range(3)) < 1e-9


def test_look_eases_toward_mouse_target(qapp):
    win = _win(qapp)
    w = win.viewport.walk
    w.enter()
    yaw0 = w.yaw
    # look_pixels only drives the TARGET — the camera follows on the ticks
    w.look_pixels(50.0, 0.0)
    assert w.yaw == yaw0
    assert w._yaw_t - yaw0 == 50.0 * LOOK_SENS
    w.step(dt=0.016)
    assert yaw0 < w.yaw < w._yaw_t          # partial move: smoothed, no snap
    for _ in range(60):
        w.step(dt=0.05)
    assert abs(w.yaw - w._yaw_t) < 1e-5     # converges
    # mouse down -> pitch target clamps, never a full flip; easing follows
    w.look_pixels(0.0, 10000.0)
    assert w._elev_t == PITCH_LIMIT
    w.step(dt=0.016)
    assert w.elev < PITCH_LIMIT
    for _ in range(60):
        w.step(dt=0.05)
    assert abs(w.elev - PITCH_LIMIT) < 1e-5


def test_walk_velocity_glides(qapp):
    win = _win(qapp)
    w = win.viewport.walk
    w.enter()
    w.yaw = w._yaw_t = 0.0                  # heading: fh = (0, 0, 1)
    w._write_camera()
    eye0 = list(w.eye)
    w._keys.add("fwd")
    w.step(dt=0.016)
    first = w.eye[2] - eye0[2]
    assert 0.0 < first < w.speed * 0.016    # eased start, not instant full speed
    for _ in range(80):                     # ~4 s of hold
        w.step(dt=0.05)
    assert abs(w.vel[2] - w.speed) < w.speed * 0.01   # terminal speed
    assert w.vel[0] == 0.0 and w.vel[1] == 0.0       # yaw-only: no drift
    p = win.viewport.camera.position()
    assert max(abs(p[i] - w.eye[i]) for i in range(3)) < 1e-6  # rig invariant
    # release: the walker coasts, decaying, then settles silently at rest
    w._keys.clear()
    d0 = list(w.eye)
    w.step(dt=0.05)
    assert w.eye[2] > d0[2] and abs(w.vel[2]) < w.speed
    for _ in range(200):
        w.step(dt=0.05)
    assert w.vel == [0.0, 0.0, 0.0]
    rest = list(w.eye)
    w.step(dt=0.05)
    assert w.eye == rest                    # idle tick: no move, no write


def test_sprint_reaches_triple_terminal_speed(qapp):
    win = _win(qapp)
    w = win.viewport.walk
    w.enter()
    w.yaw = w._yaw_t = 0.0
    w._write_camera()
    w._keys.update({"fwd", "run"})
    for _ in range(120):
        w.step(dt=0.05)
    assert abs(w.vel[2] - w.speed * SPRINT_FACTOR) < w.speed * SPRINT_FACTOR * 0.02


def test_strafe_right_uses_screen_right_vector(qapp):
    win = _win(qapp)
    w = win.viewport.walk
    w.enter()
    w.yaw = w._yaw_t = 0.6
    w.eye = [10.0, 20.0, 30.0]
    w._write_camera()                     # keep the rig in sync by hand
    sa, ca = math.sin(w.yaw), math.cos(w.yaw)
    w._keys.add("right")
    for _ in range(80):
        w.step(dt=0.05)
    w._keys.clear()
    # terminal velocity along screen right r = (-cos a, 0, -sin a)
    assert abs(w.vel[0] - (-ca * w.speed)) < w.speed * 0.02
    assert abs(w.vel[2] - (-sa * w.speed)) < w.speed * 0.02


def test_exit_leaves_camera_untouched(qapp):
    """The Esc-snap bug guard: exit must NOT move or tilt the camera. The eye
    position and gaze direction survive exactly; only the orbit arm is
    re-anchored (along the current view ray) so later dolly/pan work."""
    win = _win(qapp)
    w = win.viewport.walk
    w.enter()
    w.yaw = w._yaw_t = 0.7
    w.elev = w._elev_t = -0.25            # mid-air, looking up-left of straight
    w.eye = [15.0, 220.0, -340.0]
    w._write_camera()                     # rig now sits at this eye/gaze
    c = win.viewport.camera
    pos0 = c.position()
    g0 = [c.target[i] - pos0[i] for i in range(3)]
    n0 = math.sqrt(sum(v * v for v in g0))
    saved = w._saved_dist
    w.exit()
    assert not w.active
    pos1 = c.position()
    assert max(abs(pos1[i] - pos0[i]) for i in range(3)) < 1e-9   # eye unchanged
    g1 = [c.target[i] - pos1[i] for i in range(3)]
    n1 = math.sqrt(sum(v * v for v in g1))
    assert max(abs(g1[i] / n1 - g0[i] / n0) for i in range(3)) < 1e-9  # gaze unchanged
    # elevation preserved (not clamped) — that clamp was the tilt source
    assert abs(c.elevation - (-0.25)) < 1e-9
    # the arm becomes the saved orbit distance so the wheel doesn't jump
    assert abs(c.distance - max(c._clamp_dist(saved), WALK_PIVOT)) < 1e-9
    # and target sits on the same ray: eye + gaze_unit * distance
    gu = [g0[i] / n0 for i in range(3)]
    for i in range(3):
        assert abs(c.target[i] - (pos1[i] + gu[i] * c.distance)) < 1e-6


def test_edit_keys_fire_while_walking(qapp):
    """The walk event filter shadows only its OWN keys (movement letters and
    the +/- speed keys); unrelated edit shortcuts still reach the keymap when
    walking (issue 2)."""
    win = _win(qapp)
    w = win.viewport.walk
    vp = win.viewport
    w.enter()
    # r (scale gizmo) is not a movement key -> passes through unconsumed
    assert w.eventFilter(vp, _key(QEvent.KeyPress, Qt.Key_R)) is False
    # ... and lands on the real keymap handler:
    fired = []
    win.keymap.handlers["gizmo_scale"] = lambda: fired.append("scale")
    win.keyPressEvent(_key(QEvent.KeyPress, Qt.Key_R, "r"))
    assert fired == ["scale"]
    # w IS a movement key -> the filter CONSUMES it, so in the live chain the
    # event never reaches MainWindow.keyPressEvent and gizmo_translate cannot
    # fire (Qt stops delivery when an eventFilter returns True).
    assert w.eventFilter(vp, _key(QEvent.KeyPress, Qt.Key_W)) is True
    assert w._keys == {"fwd"}


def test_escape_and_capture_scope(qapp):
    win = _win(qapp)
    w = win.viewport.walk
    vp = win.viewport
    w.enter()
    # W press/release are captured and feed the held-key set
    assert w.eventFilter(vp, _key(QEvent.KeyPress, Qt.Key_W)) is True
    assert "fwd" in w._keys
    assert w.eventFilter(vp, _key(QEvent.KeyRelease, Qt.Key_W)) is True
    assert "fwd" not in w._keys
    # Q raises, E lowers — and ONLY Q/E: Space/Ctrl were dropped as rise/sink
    # aliases when Ctrl+click became the splat-pivot gesture (2026-12-20)
    assert w.eventFilter(vp, _key(QEvent.KeyPress, Qt.Key_Q)) is True
    assert "up" in w._keys
    w.eventFilter(vp, _key(QEvent.KeyRelease, Qt.Key_Q))
    assert w.eventFilter(vp, _key(QEvent.KeyPress, Qt.Key_E)) is True
    assert "down" in w._keys
    w.eventFilter(vp, _key(QEvent.KeyRelease, Qt.Key_E))
    assert w.eventFilter(vp, _key(QEvent.KeyPress, Qt.Key_Space)) is False
    assert "up" not in w._keys
    assert w.eventFilter(vp, _key(QEvent.KeyPress, Qt.Key_Control)) is False
    assert "down" not in w._keys
    # typed widgets never lose their keys to the walker
    le = QLineEdit()
    assert w.eventFilter(le, _key(QEvent.KeyPress, Qt.Key_W)) is False
    # unbound keys pass through
    assert w.eventFilter(vp, _key(QEvent.KeyPress, Qt.Key_P)) is False
    # Escape exits the mode (and is consumed)
    assert w.eventFilter(vp, _key(QEvent.KeyPress, Qt.Key_Escape)) is True
    assert not w.active
    # inert again afterwards
    assert w.eventFilter(vp, _key(QEvent.KeyPress, Qt.Key_W)) is False


def test_external_camera_change_disarms(qapp):
    win = _win(qapp)
    w = win.viewport.walk
    w.enter()
    win.viewport.camera.set_state((0.0, 300.0, -300.0), (0.0, 0.0, 0.0))
    w._keys.add("fwd")
    w.step(dt=0.016)
    assert not w.active                    # walker gave up the rig
    assert abs(win.viewport.camera.distance -
               win.viewport.camera._clamp_dist(
                   math.dist((0.0, 300.0, -300.0), (0.0, 0.0, 0.0)))) < 1e-6


def test_q_rises_e_lowers(qapp):
    win = _win(qapp)
    w = win.viewport.walk
    w.enter()
    w.yaw = w._yaw_t = 0.0
    w._write_camera()
    y0 = w.eye[1]
    w._keys.add("up")
    for _ in range(20):
        w.step(dt=0.05)
    w._keys.clear()
    w.vel = [0.0, 0.0, 0.0]                  # stop coasting for a clean read
    assert w.eye[1] > y0                      # Q raises
    hi = w.eye[1]
    w._keys.add("down")
    for _ in range(20):
        w.step(dt=0.05)
    w._keys.clear()
    w.vel = [0.0, 0.0, 0.0]
    assert w.eye[1] < hi                      # E lowers


def test_wheel_tunes_speed_within_rails(qapp):
    win = _win(qapp)
    w = win.viewport.walk
    for _ in range(30):
        w.speed_step(120)
    assert w.speed <= SPEED_MAX
    for _ in range(60):
        w.speed_step(-120)
    assert w.speed >= SPEED_MIN


def test_plus_minus_keys_step_walk_speed(qapp):
    """2026-12-20: while walking, +/- (with =/_ and numpad aliases) shadow the
    gizmo grow/shrink keys and tune the WALK SPEED instead — the event filter
    consumes them before the keymap ever sees them."""
    win = _win(qapp)
    w, vp = win.viewport.walk, win.viewport
    assert w.eventFilter(vp, _key(QEvent.KeyPress, Qt.Key_Plus)) is False  # pre-walk: gizmo key
    w.enter()
    s0 = w.speed
    assert w.eventFilter(vp, _key(QEvent.KeyPress, Qt.Key_Equal, "=")) is True
    assert w.speed == s0 * 1.15                       # same notch as the wheel
    assert w.eventFilter(vp, _key(QEvent.KeyRelease, Qt.Key_Equal, "=")) is True
    assert w.eventFilter(vp, _key(QEvent.KeyPress, Qt.Key_Plus, "+")) is True
    assert w.speed == s0 * 1.15 * 1.15
    assert w.eventFilter(vp, _key(QEvent.KeyPress, 0x1000004)) is True    # numpad Key_Add
    s1 = w.speed
    assert w.eventFilter(vp, _key(QEvent.KeyPress, Qt.Key_Minus, "-")) is True
    assert abs(w.speed - s1 / 1.15) < 1e-9
    assert w.eventFilter(vp, _key(QEvent.KeyPress, Qt.Key_Underscore, "_")) is True
    assert w.eventFilter(vp, _key(QEvent.KeyPress, 0x1000005)) is True    # numpad Key_Subtract
    assert abs(w.speed - s1 / 1.15 / 1.15 / 1.15) < 1e-9
    w.walk_to([50.0, 0.0, 0.0])             # wheel-alike: no auto-walk cancel
    w.eventFilter(vp, _key(QEvent.KeyPress, Qt.Key_Plus))
    assert w._walk_to is not None
    w._walk_to = None
    ctrl_plus = QKeyEvent(QEvent.KeyPress, Qt.Key_Plus, Qt.ControlModifier)
    assert w.eventFilter(vp, ctrl_plus) is False      # menu Gizmo Bigger lives
    le = QLineEdit()                                  # spinners keep typed +/-
    assert w.eventFilter(le, _key(QEvent.KeyPress, Qt.Key_Plus)) is False
    w.exit()
    assert w.eventFilter(vp, _key(QEvent.KeyPress, Qt.Key_Plus)) is False


def test_walk_only_moves_when_keys_held(qapp):
    win = _win(qapp)
    w = win.viewport.walk
    w.enter()
    eye0 = list(w.eye)
    updates0 = w._keys.copy()
    assert w.step(dt=0.5) is None          # idle tick is a silent no-op
    assert w.eye == eye0
    # sprint alone must not move either
    w._keys.add("run")
    w.step(dt=0.5)
    assert w.eye == eye0
    assert updates0 == set()


def test_splat_pivot_exit_anchors_orbit(qapp):
    """Ctrl+click splat → walk.pivot; exit() must re-anchor the orbit rig ON
    that point without moving the eye: position() stays put, target becomes
    the splat, and the dolly arm is the real eye→splat distance (the spec
    100-unit floor is deliberately bypassed, see walk.exit())."""
    win = _win(qapp)
    w = win.viewport.walk
    w.enter()
    w.eye = [12.0, 5.0, -30.0]
    w._write_camera()
    piv = [15.0, 6.0, -22.0]
    w.pivot = piv
    eye0 = list(w.eye)
    w.exit()
    c = win.viewport.camera
    assert not w.active
    assert w.pivot is None
    assert max(abs(a - b) for a, b in zip(c.target, piv)) < 1e-9
    assert math.dist(c.position(), eye0) < 1e-6
    assert abs(c.distance - math.dist(eye0, piv)) < 1e-9
    # the orbit now circles the splat: a right-drag changes azimuth only,
    # the target survives
    c.orbit(12.0, 6.0, 600)
    assert max(abs(a - b) for a, b in zip(c.target, piv)) < 1e-9


def test_pivot_exit_with_standing_on_the_splat(qapp):
    """Closer than WALK_PIVOT the dolly arm floors at 4 units: position() may
    drift a few units along the target→eye line, but the rig stays usable
    (no zero-distance NaN spherical)."""
    win = _win(qapp)
    w = win.viewport.walk
    w.enter()
    w.eye = [0.0, 1.0, 0.0]
    w._write_camera()
    w.pivot = [0.5, 1.0, 0.0]
    w.exit()
    c = win.viewport.camera
    assert c.distance >= WALK_PIVOT - 1e-9
    assert math.isfinite(c.elevation) and math.isfinite(c.azimuth)


def test_external_disarm_drops_pending_pivot(qapp):
    """A scene load / camera tween behind the walker's back invalidates a
    queued splat pivot — exit later must fall back to the plain gaze anchor."""
    win = _win(qapp)
    w = win.viewport.walk
    w.enter()
    w.pivot = [1.0, 2.0, 3.0]
    win.viewport.camera.set_state((0.0, 300.0, -300.0), (0.0, 0.0, 0.0))
    w.step(dt=0.016)
    assert not w.active
    assert w.pivot is None


def test_face_aims_gaze_targets(qapp):
    """walk.face(): targets only — the eye stays planted, step() eases."""
    win = _win(qapp)
    w = win.viewport.walk
    w.enter()
    w.eye = [0.0, 0.0, 0.0]
    w._write_camera()                              # keep the rig in sync
    w.yaw = w._yaw_t = 0.0
    w.elev = w._elev_t = 0.0
    assert w.face((10.0, 0.0, 0.0)) is True        # due east (+x)
    assert abs(w._yaw_t + math.pi / 2) < 1e-9
    assert abs(w._elev_t) < 1e-9
    assert w.face((0.0, 0.0, 0.0)) is False        # standing on the point
    assert w.face((10.0, -10.0, 0.0)) is True      # below the horizon
    assert w._elev_t > 0                           # positive e = looking down
    eye0 = list(w.eye)
    for _ in range(40):                            # ~10 tau: head arrives
        w.step(dt=0.05)
    assert abs(w.yaw - w._yaw_t) < 1e-3
    assert w.eye == eye0                           # the eye never moved
    assert w.vel == [0.0, 0.0, 0.0]                  # no movement requested


def test_face_takes_the_short_way_round(qapp):
    """Facing behind across the ±π seam must ease the short way: the new
    target stays within pi of the current one, raw."""
    win = _win(qapp)
    w = win.viewport.walk
    w.enter()
    w.eye = [0.0, 0.0, 0.0]
    w._yaw_t = -math.pi + 0.05
    w.yaw = w._yaw_t
    w.face((-0.1, 0.0, -10.0))             # heading ~ +π on the other branch
    assert abs(w._yaw_t - (-math.pi + 0.05)) < math.pi
    # and it is the right physical direction: +pi branch equivalent
    assert (w._yaw_t - math.atan2(0.1, -10.0)) % (2 * math.pi) < 1e-6


def test_ctrl_double_click_walk_faces_splat_pivot(qapp):
    """The shipped gesture: Ctrl+double in walk mode = pivot + helper + the
    head turns to face it (mouseDoubleClickEvent wiring)."""
    win = _win(qapp)
    vp = win.viewport
    w = vp.walk
    w.enter()
    w.eye = [0.0, 0.0, 0.0]
    w.yaw = w._yaw_t = 0.0
    w.elev = w._elev_t = 0.0
    vp.pick_splat = lambda x, y: {"payload": {}, "index": 3,
                                  "point": (10.0, 2.0, 0.0),
                                  "dist": 10.2, "perp": 0.0}
    e = QMouseEvent(QEvent.Type.MouseButtonDblClick, QPointF(400.0, 300.0),
                    QPointF(400.0, 300.0), Qt.LeftButton, Qt.NoButton,
                    Qt.ControlModifier)
    vp.mouseDoubleClickEvent(e)
    assert w.pivot == [10.0, 2.0, 0.0]
    assert vp.axis_marker == [10.0, 0.0] and vp.axis_marker_y == 2.0
    assert abs(w._yaw_t + math.pi / 2) < 1e-9      # turned east
    assert w._elev_t < 0                           # slight look-UP at y=2
    assert w._walk_to == [10.0, 2.0, 0.0]          # and started walking to it


def test_walk_to_approaches_and_stops_at_the_helper(qapp):
    """Auto-walk drives toward the pivot and the arrival rule (|vel|·tau
    brake run-off + floor) parks the eye near it — never walking through."""
    win = _win(qapp)
    w = win.viewport.walk
    w.enter()
    w.eye = [0.0, 0.0, 0.0]
    w._write_camera()
    w.yaw = w._yaw_t = -math.pi / 2              # already facing east, like
    w.elev = w._elev_t = 0.0                     # the face() step leaves it
    w._write_camera()
    w.walk_to([80.0, 0.0, 0.0])                   # east
    for _ in range(120):
        w.step(dt=0.05)
    assert w._walk_to is None                      # arrived + cleared
    assert w.active                                # still walking, not disarmed
    assert w.eye[0] > 40.0                         # actually covered ground
    gap = math.dist((w.eye[0], w.eye[2]), (80.0, 0.0))
    assert 0.0 <= gap < 25.0                       # parked near the helper
    assert w.eye[0] <= 80.0                        # never through it
    assert abs(w.yaw + math.pi / 2) < 1e-2         # still facing it
    assert w.vel[0] == 0.0 and w.vel[2] == 0.0     # coasted to rest


def test_walk_to_cancelled_by_movement_key_but_not_sprint(qapp):
    win = _win(qapp)
    w = win.viewport.walk
    w.enter()
    w.eye = [0.0, 0.0, 0.0]
    w._write_camera()
    w.walk_to([50.0, 0.0, 0.0])
    w.step(dt=0.05)
    assert w._walk_to is not None
    # Shift only changes the stride — auto-walk survives it
    assert w.eventFilter(win.viewport, _key(QEvent.KeyPress, Qt.Key_Shift)) is True
    assert w._walk_to is not None
    w.eventFilter(win.viewport, _key(QEvent.KeyRelease, Qt.Key_Shift))
    # any real movement key takes the controls back
    assert w.eventFilter(win.viewport, _key(QEvent.KeyPress, Qt.Key_A)) is True
    assert w._walk_to is None
    w.eventFilter(win.viewport, _key(QEvent.KeyRelease, Qt.Key_A))
    w.step(dt=0.05)                                # coasts, no re-aim
    assert w._walk_to is None


def test_walk_to_cancelled_by_look_drag_and_disarm(qapp):
    win = _win(qapp)
    w = win.viewport.walk
    w.enter()
    w.walk_to([50.0, 0.0, 0.0])
    w.prime_look()                                 # grabbing the gaze cancels
    assert w._walk_to is None
    w.walk_to([50.0, 0.0, 0.0])
    win.viewport.camera.set_state((0.0, 300.0, -300.0), (0.0, 0.0, 0.0))
    w.step(dt=0.016)                               # external rig change
    assert not w.active
    assert w._walk_to is None                      # disarm drops it too
