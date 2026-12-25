"""First-person WALK mode — '/' toggles it (keymap action ``toggle_walk``).

While active the orbit rig is driven from a free eye position + yaw/pitch
instead of a pivot the user orbits: camera.target stays a short fixed
distance ahead of the eye, so paintGL, picking, SAO and every splat pass keep
reading the same OrbitCamera state.

Controls (an app-level event filter captures the movement keys while walk is
active; the bare-key keymap keeps answering everything ELSE — walk mode never
locks the editor — and only shadows the plain letters it consumes itself):

    W / A / S / D   walk forward / strafe / back along the YAW heading
    Q / E           rise / sink
    Shift           sprint (x3)
    Ctrl+CLICK      pick the splat under the cursor: the helper floats there,
                    that point becomes the orbit pivot and the rig re-anchors
                    on it (at walk exit; immediately outside walk mode)
    Ctrl+DBL-CLICK  same gesture AND the walker faces the splat and WALKS to
                    it (§8); movement keys / a look-drag cancel it. A pivot
                    clearly off the eye's height (wall above/below) squares
                    up on its surface normal: climb or sink to the point's
                    height, stop STANDOFF out — arrive level, never tilted
    RIGHT-DRAG      look around — while held the cursor is warped back to
                    the viewport centre each move (poor-man's pointer lock).
                    Released = cursor free: left-click selects, gizmo drags,
                    double-click and every other edit action keep working.
    wheel or +/-.   tune walk speed (10..1200 u/s, default 150); walking
                    shadows the gizmo +/- resize keys for the walker
    Esc or /        exit; the camera is left EXACTLY where it stands

Motion is smoothed like the orbit rig (ControlsSpec damping): the mouse only
moves the yaw/pitch TARGET and step() eases toward it while the walk velocity
glides exponentially — taps never jerk, releases coast instead of snapping.

Camera math (shared with render/camera.py): with azimuth a and elevation e,
the orbit offset is (cos e·sin a, sin e, −cos e·cos a), so the gaze is
f = (−cos e·sin a, −sin e, cos e·cos a): positive e = "looking down" (orbit
convention, enter/exit stay continuous). fh = (−sin a, 0, cos a); r = (−cos a, 0, −sin a).

Deliberate quirks (see Functions.md §13):
  * No collisions and no floor snap — the eye keeps its start height and
    movement is yaw-only, EXCEPT the rise/sink-to-height Ctrl+double walk.
  * While walking, the letters W/E/Q/S/D drive the walker, so the matching
    gizmo/duplicate/select-mode hotkeys are shadowed (Transform & View menus
    still reach them; R for scale-gizmo does not clash). +/=/-/_ likewise:
    they step the WALK SPEED instead of resizing the gizmo (Ctrl chords do).
  * Esc while walking is swallowed by walk mode, so a modal dialog open at
    the time needs a second Esc.
  * If something else moves the camera (scene load, Camera Home tween…) the
    walker notices the rig no longer matches and quietly disarms next tick.
"""

from __future__ import annotations

import math
import time

from PySide6.QtCore import QCoreApplication, QEvent, QObject, QPoint, QTimer, Qt
from PySide6.QtGui import QCursor, QGuiApplication
from PySide6.QtWidgets import (QAbstractSpinBox, QComboBox, QLineEdit, QMenu,
                               QPlainTextEdit, QTextEdit, QWidget)

# ---- tuning (world units: topics stand ~100 tall, home camera at d=447) ----
WALK_PIVOT = 4.0            # orbit pivot kept this far ahead of the eye
LOOK_SENS = 0.0042          # rad of yaw/pitch per pixel of mouse movement
LOOK_DEADZONE = 1.5         # px; also stops the warp -> move-event feedback
PITCH_LIMIT = math.radians(89.0)
SPEED_DEFAULT = 150.0       # units / second
SPEED_MIN, SPEED_MAX = 10.0, 1200.0
SPRINT_FACTOR = 3.0
WORLD_LIMIT = 20000.0       # far-plane ceiling rail so a walker is always findable
MOVE_TAU = 0.15             # s; velocity easing constant (accel/decel glide)
LOOK_TAU = 0.08             # s; mouse-look easing constant (taps never jerk)
GLIDE_MIN = 0.5             # u/s; below this a coasting axis snaps to rest
# Ctrl+double-click auto-walk (§8): the walker strides to the splat pivot and
# stops inside an arrival radius that swallows the glide overshoot. A pivot
# clearly off the eye's height squares up on its surface normal (see walk_to).
WALK_TO_MIN_ARRIVE = 3.0    # floor on the stop radius, world units
WALK_TO_COAST = 1.25        # × speed × MOVE_TAU: the exponential brake's run-off
WALK_TO_STANDOFF = 12.0     # anchor this far in front of the face (square mode)
WALK_TO_RISE = 8.0          # |pivot - eye| height gap arming climb OR sink

# Qt key -> movement flag held in self._keys while pressed. Space/Ctrl were
# rise/sink aliases until 2026-12-20: Ctrl had to be freed for the pivot click.
MOVE_KEYS = {
    Qt.Key_W: "fwd", Qt.Key_S: "back", Qt.Key_A: "left", Qt.Key_D: "right",
    Qt.Key_Q: "up", Qt.Key_E: "down",
    Qt.Key_Shift: "run",
}

# Qt key -> walk-speed step (2026-12-20): walking shadows gizmo grow/shrink;
# +/- (also = _ and the numpad ints) tune the stride like the wheel.
SPEED_KEYS = {
    Qt.Key_Plus: +1, Qt.Key_Equal: +1, 0x1000004: +1,        # + = Key_Add
    Qt.Key_Minus: -1, Qt.Key_Underscore: -1, 0x1000005: -1,  # - _ Key_Subtract
}

# widgets that must keep their keys (typing, menus, combo spinners)
_TEXT_WIDGETS = (QLineEdit, QTextEdit, QPlainTextEdit, QAbstractSpinBox,
                 QComboBox, QMenu)

WALK_HELP = ("walk — WASD move · right-drag look · Shift sprint · Q/E rise/"
             "sink · Ctrl+click = pivot, Ctrl+double walks to it & squares up "
             "on the face · wheel/+/- speed · Esc or / exits; edits live")


class WalkController(QObject):
    """Viewport-owned first-person mode. Lives on Viewport.walk; the keymap
    handler (window.py ``toggle_walk``) calls toggle()."""

    # Class-level defaults: GC can strip the instance dict of a torn-down test
    # window while Qt still routes events/ticks here — these keep them no-ops.
    active = False
    _ready = False
    pivot = None
    pivot_normal = None         # camera-side facet normal of the picked pivot
    _walk_to = None
    _wall = None                # square-up stop anchor [x, y, z], see walk_to

    def __init__(self, viewport):
        super().__init__(viewport)
        self.vp = viewport
        self.active = False
        self.speed = SPEED_DEFAULT
        self.eye = [0.0, 0.0, 0.0]
        self.yaw = 0.0
        self.elev = 0.0
        self.pivot = None                   # ctrl+click splat: the world point
                                            #   exit() re-anchors the orbit on
        self.pivot_normal = None            # its camera-side facet normal
        self._walk_to = None                # ctrl+double-click auto-walk target
        self._wall = None                   # climb/sink anchor on the normal
        self.vel = [0.0, 0.0, 0.0]        # smoothed walk velocity (u/s, world axes)
        self._yaw_t = 0.0                 # look targets the mouse drives; step()
        self._elev_t = 0.0                #   eases the real angles toward these
        self._keys: set[str] = set()
        self._saved_dist = 0.0
        self._warp: tuple[float, float] | None = None
        self._last = 0.0
        self._old_cursor = None
        self._timer = QTimer(viewport)
        self._timer.setInterval(16)
        self._timer.timeout.connect(self.step)
        app = QCoreApplication.instance()
        self._ready = True
        if app is not None:
            app.installEventFilter(self)   # inert until enter(); never removed

    # ------------------------------------------------------------------ toggle
    def toggle(self) -> bool:
        """'/' handler. Returns the new active state."""
        if self.active:
            self.exit()
        else:
            self.enter()
        return self.active

    def enter(self) -> None:
        vp = self.vp
        if self.active:
            return
        c = vp.camera
        self.eye = list(c.position())
        self.yaw, self.elev = c.azimuth, c.elevation
        self._yaw_t, self._elev_t = self.yaw, self.elev   # start settled
        self.vel = [0.0, 0.0, 0.0]
        self._saved_dist = max(c.distance, WALK_PIVOT)
        # a fly-to in flight would fight the walker: drop camera tweens now
        vp.tweens.active = [t for t in vp.tweens.active
                            if getattr(t, "key", None) != "camera"]
        self._write_camera()
        self.active = True
        self._keys.clear()
        self._last = time.perf_counter()
        self._warp = self._cursor_xy()          # seed so the first delta is small
        vp.setMouseTracking(True)               # buttonless moves keep hover/look live
        self._old_cursor = vp.cursor()
        vp.setCursor(Qt.CrossCursor)
        km = getattr(vp.window(), "keymap", None)
        if km is not None:
            km.state["walk_active"] = True
        vp.on_status("walk mode ON — " + WALK_HELP)
        self._timer.start(16)
        vp.update()

    def exit(self) -> None:
        """Leave walk mode WITHOUT moving the camera: the eye and gaze match
        the last _write_camera, so instead of re-deriving an orbit pose from
        a clamped pitch and a horizontal pivot (the view-jerking bug this
        replaced) we re-anchor the orbit ON the current gaze ray at the saved
        distance — position() still evaluates to the eye, only the dolly arm
        grows so later wheel-dolly / pan behave normally. A splat pivot
        queued by ctrl+click (see ``pivot``) anchors on it: no jump, orbits
        circle the splat."""
        vp = self.vp
        if not self.active:
            return
        c = vp.camera
        piv = self.pivot
        self.pivot = self.pivot_normal = None
        if piv is not None:
            dx = self.eye[0] - piv[0]
            dy = self.eye[1] - piv[1]
            dz = self.eye[2] - piv[2]
            # Deliberately NOT _clamp_dist: the spec 100-unit floor would
            # teleport a nearby walker; the first wheel dolly re-clamps (§13).
            d = max(math.sqrt(dx * dx + dy * dy + dz * dz), WALK_PIVOT)
            c.azimuth = math.atan2(dx, -dz)
            c.elevation = math.asin(max(-1.0, min(1.0, dy / d)))
            c.distance = d
            c.target = [piv[0], piv[1], piv[2]]
            self._disarm()
            vp.on_status("walk mode off — orbit pivots on the splat you picked")
            vp.update()
            return
        ce = math.cos(self.elev)
        fx, fy, fz = (-ce * math.sin(self.yaw), -math.sin(self.elev),
                      ce * math.cos(self.yaw))
        d = max(c._clamp_dist(self._saved_dist), WALK_PIVOT)
        c.azimuth = self.yaw
        c.elevation = self.elev            # preserved (even if negative) — no tilt snap
        c.distance = d
        c.target = [self.eye[0] + fx * d, self.eye[1] + fy * d,
                    self.eye[2] + fz * d]
        self._disarm()
        vp.on_status("walk mode off — camera left where you stood")
        vp.update()

    def _disarm(self) -> None:
        self.active = False
        self._timer.stop()
        self._keys.clear()
        self.vel = [0.0, 0.0, 0.0]
        self._walk_to = self._wall = None
        # a pending splat pivot belongs to THIS walking session only: dying
        # any other way, the point may not exist in the new state anymore
        self.pivot = self.pivot_normal = None
        vp = self.vp
        vp.setMouseTracking(False)
        if self._old_cursor is not None:
            vp.setCursor(self._old_cursor)
            self._old_cursor = None
        km = getattr(vp.window(), "keymap", None)
        if km is not None:
            km.state["walk_active"] = False

    # ------------------------------------------------------------------ camera
    def _write_camera(self) -> None:
        """target = eye + gaze·pivot, so position() comes back as the eye."""
        c = self.vp.camera
        ce = math.cos(self.elev)
        c.azimuth = self.yaw
        c.elevation = self.elev
        c.distance = WALK_PIVOT
        c.target = [self.eye[0] - ce * math.sin(self.yaw) * WALK_PIVOT,
                    self.eye[1] - math.sin(self.elev) * WALK_PIVOT,
                    self.eye[2] + ce * math.cos(self.yaw) * WALK_PIVOT]

    def _rig_moved_externally(self) -> bool:
        """Scene loads / camera tweens write the rig behind our back; notice
        that at the next tick instead of silently owning a stale camera."""
        c = self.vp.camera
        if abs(c.distance - WALK_PIVOT) > 1e-6:
            return True
        px, py, pz = c.position()
        return math.dist((px, py, pz), self.eye) > 1e-4

    # ------------------------------------------------------------------ input
    def eventFilter(self, obj, ev):           # noqa: N802 — Qt naming
        if not getattr(self, "_ready", False) or not getattr(self, "active", False):
            return False
        et = ev.type()
        if et not in (QEvent.KeyPress, QEvent.KeyRelease):
            return False
        if not self._capturable(obj):
            return False
        key = ev.key()
        if et == QEvent.KeyPress and key == Qt.Key_Escape:
            self.exit()
            return True
        mods = ev.modifiers()
        bump = (None if mods & (Qt.ControlModifier | Qt.AltModifier | Qt.MetaModifier)
                else SPEED_KEYS.get(key))
        if bump is not None:
            # +/- = walk speed while walking (Ctrl/Alt chords keep their owners)
            if et == QEvent.KeyPress:
                self.speed_step(bump)
            return True
        move = MOVE_KEYS.get(key)
        if move is None:
            return False
        if move != "run":
            # any real movement key takes over from a Ctrl+double auto-walk;
            # Shift alone only changes the stride, so sprint stays usable
            self._walk_to = self._wall = None
        if et == QEvent.KeyPress:
            self._keys.add(move)
        else:
            self._keys.discard(move)
        return True

    def _capturable(self, obj) -> bool:
        """Capture only inside the main window's widget chain (outliner
        included); never text editors, menus, spinners or foreign top-levels."""
        if not isinstance(obj, QWidget) or isinstance(obj, _TEXT_WIDGETS):
            return False
        mw = self.vp.window()
        if mw is obj or mw.isAncestorOf(obj):
            return True
        return any(d is not None and d.isAncestorOf(obj) for d in
                   (getattr(mw, a, None) for a in ("outliner", "attr_editor")))

    def prime_look(self) -> None:
        """Call when a right-drag look starts: seed the warp reference from the
        cursor's live position so the first delta is small, not a jump.
        Taking over the gaze also ends any Ctrl+double auto-walk."""
        self._walk_to = self._wall = None
        self._warp = self._cursor_xy()

    def look(self, ev) -> bool:
        """Right-drag move entry (viewport.mouseMoveEvent); True when the view
        changed. The cursor is re-centred after every real look so travel
        never runs out at the screen edge; the synthetic move hits the dead zone."""
        gp = ev.globalPosition()
        cur = (float(gp.x()), float(gp.y()))
        if self._warp is None:
            self._warp = cur
            return False
        dx, dy = cur[0] - self._warp[0], cur[1] - self._warp[1]
        if abs(dx) < LOOK_DEADZONE and abs(dy) < LOOK_DEADZONE:
            return False
        cx, cy = self._centre()
        self.look_pixels(dx, dy)
        self._warp = (cx, cy)
        if QGuiApplication.instance() is not None:
            QCursor.setPos(QPoint(round(cx), round(cy)))
        return True

    def look_pixels(self, dx: float, dy: float) -> None:
        """Mouse right looks right, mouse down looks down (e positive = down).
        Only the TARGET angles move; step() eases the real ones each tick."""
        self._yaw_t += dx * LOOK_SENS
        self._elev_t = max(-PITCH_LIMIT,
                           min(PITCH_LIMIT, self._elev_t + dy * LOOK_SENS))

    def face(self, point) -> bool:
        """Aim the gaze TARGET at a world point (Ctrl+double-click, §8): the
        eye stays put and step()'s look-easing swings the head over — a fast
        mouse-look, not a snap. Yaw unwraps onto the nearest branch so turning
        behind takes the short way. False for a zero-length gaze vector."""
        dx = point[0] - self.eye[0]
        dy = point[1] - self.eye[1]
        dz = point[2] - self.eye[2]
        L = math.sqrt(dx * dx + dy * dy + dz * dz)
        if L < 1e-6:
            return False
        # gaze convention (module docstring): f = (-cos e sin a, -sin e,
        # cos e cos a)  ->  a = atan2(-dx, dz), e = asin(-dy / L)
        a = math.atan2(-dx, dz) if math.hypot(dx, dz) > 1e-9 else self._yaw_t
        a = self._yaw_t + (a - self._yaw_t + math.pi) % (2.0 * math.pi) - math.pi
        self._yaw_t = a
        self._elev_t = max(-PITCH_LIMIT,
                           min(PITCH_LIMIT, math.asin(max(-1.0, min(1.0,
                                                 -dy / L)))))
        if self.active:
            self.vp.update()
        return True

    def walk_to(self, point, normal=None) -> None:
        """Auto-walk steering for the Ctrl+double-click gesture (§8): step()
        re-aims at `point` each tick and drives toward it, coasting to rest
        inside an arrival radius that swallows the brake's run-off. With the
        pivot's horizontal surface `normal` it squares up instead: the stop
        anchor floats WALK_TO_STANDOFF off the face ON that normal at the
        pivot's own height — a wall point far above OR below the eye is met
        eye-to-eye, looking straight into it. Keys / look-drag / disarm cancel."""
        self._walk_to = [float(v) for v in point]
        self._wall = None if normal is None else [
            self._walk_to[0] + normal[0] * WALK_TO_STANDOFF, self._walk_to[1],
            self._walk_to[2] + normal[2] * WALK_TO_STANDOFF]
        self.face(point)
        self.vp.update()

    def speed_step(self, delta: float) -> None:
        """One speed notch (wheel tick or +/- press while walking): positive
        speeds up, negative slows down, clamped to the SPEED_MIN..MAX rails."""
        f = 1.15 if delta > 0 else (1.0 / 1.15 if delta < 0 else 1.0)
        self.speed = max(SPEED_MIN, min(SPEED_MAX, self.speed * f))
        self.vp.on_status(f"walk speed {self.speed:.0f} u/s")

    def _centre(self) -> tuple[float, float]:
        vp = self.vp
        p = vp.mapToGlobal(vp.rect().center())
        return (float(p.x()), float(p.y()))

    @staticmethod
    def _cursor_xy() -> tuple[float, float] | None:
        if QGuiApplication.instance() is None:
            return None
        p = QCursor.pos()
        return (float(p.x()), float(p.y()))

    # ------------------------------------------------------------------ motion
    def step(self, dt: float | None = None) -> None:
        """16 ms tick while active (tests pass an explicit dt): ease yaw/pitch
        toward their targets, glide the velocity toward the desired vector
        (both exponential, tau-tuned), then integrate. Idle ticks stay silent."""
        if not getattr(self, "_ready", False) or not getattr(self, "active", False):
            return
        now = time.perf_counter()
        if dt is None:
            dt = min(max(now - self._last, 0.0), 0.05)
        self._last = now
        if self._rig_moved_externally():
            self._disarm()
            self.vp.on_status("walk mode off (camera moved externally)")
            return
        if dt <= 0.0:
            return
        moved = False

        # ---- look: exponential approach to the targeted angles ----
        k = 1.0 - math.exp(-dt / LOOK_TAU)
        for attr, t in (("yaw", self._yaw_t), ("elev", self._elev_t)):
            gap = t - getattr(self, attr)
            if abs(gap) < 1e-5:
                continue
            setattr(self, attr, getattr(self, attr) + gap * k)
            moved = True

        # ---- velocity: desired from held keys, damped both ways ----
        keys = self._keys
        wt = self._walk_to
        wall = self._wall
        if wt is not None and wall is None:
            # Classic Ctrl+double auto-walk (§8): stride toward the pivot,
            # releasing when the gap fits the brake's |vel|·MOVE_TAU run-off
            # plus a floor — parks AT the helper; faked keys, real presses cancel.
            self.face(wt)
            gd = math.hypot(wt[0] - self.eye[0], wt[2] - self.eye[2])
            hv = math.hypot(self.vel[0], self.vel[2])
            if gd <= WALK_TO_MIN_ARRIVE + hv * MOVE_TAU * WALK_TO_COAST:
                self._walk_to = None
                self.vp.on_status("walk: arrived at the splat pivot")
            else:
                keys = keys | {"fwd"}
        v = self.speed * (SPRINT_FACTOR if "run" in keys else 1.0)
        sa, ca = math.sin(self.yaw), math.cos(self.yaw)
        dx = dz = 0.0
        if "fwd" in keys:
            dx, dz = -sa, ca
        elif "back" in keys:
            dx, dz = sa, -ca
        if "right" in keys:
            dx, dz = dx - ca, dz - sa
        elif "left" in keys:
            dx, dz = dx + ca, dz + sa
        hl = math.hypot(dx, dz)
        if hl > 1e-9:                           # diagonal keeps the same speed
            dx, dz = dx / hl * v, dz / hl * v
        dy = (v if "up" in keys else 0.0) + (-v if "down" in keys else 0.0)
        if wt is not None and wall is not None:
            # rise/sink-and-square-up (§8): the gaze rides the pivot while
            # the eye glides to the standoff anchor ON the surface normal —
            # faked up/down covers BOTH heights, each axis released inside
            # its brake window; at rest the gaze settles LEVEL onto the
            # pivot: orthogonal to the face, never tilted at it from height.
            self.face(wt)
            cb = MOVE_TAU * WALK_TO_COAST
            xb = WALK_TO_MIN_ARRIVE + cb * math.hypot(self.vel[0], self.vel[2])
            yb = WALK_TO_MIN_ARRIVE + cb * abs(self.vel[1])
            gx, gz = wall[0] - self.eye[0], wall[2] - self.eye[2]
            gy, hl = wall[1] - self.eye[1], math.hypot(gx, gz)
            if hl <= xb and abs(gy) <= yb:
                self._walk_to = self._wall = None
                self.face((wt[0], self.eye[1], wt[2]))   # level onto the face
                self.vp.on_status("walk: arrived at the splat pivot")
                dx = dy = dz = 0.0
            else:
                dx = v * gx / hl if hl > xb else 0.0
                dz = v * gz / hl if hl > xb else 0.0
                dy = v if gy > yb else (-v if gy < -yb else 0.0)
        kv = 1.0 - math.exp(-dt / MOVE_TAU)
        resting = (dx, dy, dz) == (0.0, 0.0, 0.0)
        for i, want in enumerate((dx, dy, dz)):
            nv = self.vel[i] + (want - self.vel[i]) * kv
            if resting and abs(nv) < GLIDE_MIN:
                nv = 0.0                        # settle coasting axes at rest
            if nv != self.vel[i]:
                moved = True
            self.vel[i] = nv
        if any(self.vel):
            for i in range(3):
                self.eye[i] = max(-WORLD_LIMIT, min(
                    WORLD_LIMIT, self.eye[i] + self.vel[i] * dt))
            moved = True

        if moved:
            self._write_camera()
            self.vp.update()
