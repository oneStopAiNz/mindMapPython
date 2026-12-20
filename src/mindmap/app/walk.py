"""First-person WALK mode — '/' toggles it (keymap action ``toggle_walk``).

While active the orbit rig is driven from a free eye position + yaw/pitch
instead of a pivot the user orbits: camera.target is kept a short fixed
distance straight ahead of the eye, so paintGL, picking, the SAO chain and
every LOD/splat pass keep reading the same OrbitCamera state.

Controls (an app-level event filter captures the movement keys while walk is
active; the bare-key keymap keeps answering everything ELSE — walk mode never
locks the editor — and only shadows the plain letters it consumes itself):

    W / A / S / D   walk forward / strafe / back along the YAW heading
    Q / E           rise / sink
    Shift           sprint (x3)
    Ctrl+CLICK      pick the splat under the cursor: the insertion helper
                    floats there and that point becomes the orbit pivot the
                    NEXT walk exit re-anchors on (see `pivot`; walk stays on)
    Ctrl+DBL-CLICK  same pivot gesture, AND the walker turns to face the splat
                    and WALKS TO it (§8): any movement key or a right-drag
                    look takes the controls back; it coasts to rest inside an
                    arrival radius around the helper
    RIGHT-DRAG      look around — while the button is held the cursor is
                    warped back to the viewport centre each move (a
                    poor-man's pointer lock). Released = the cursor is free
                    again: left-click selects, the gizmo drags, double-click
                    and every other edit action keep working normally.
    wheel or +/-.   tune walk speed (10..1200 u/s, default 150); walking
                    shadows the gizmo +/- resize keys for the walker
    Esc or /        exit; the camera is left EXACTLY where it stands

Motion is smoothed like the orbit rig (ControlsSpec damping): the mouse only
moves the yaw/pitch TARGET and step() eases the camera toward it, while the
walk velocity glides exponentially toward the key-desired vector — so taps
never jerk the view and releases coast to a stop instead of snapping.

Camera math (shared with render/camera.py): with azimuth a and elevation e,
the orbit offset is (cos e·sin a, sin e, −cos e·cos a), so the gaze direction
is f = (−cos e·sin a, −sin e, cos e·cos a). Positive e therefore means
"looking down" — exactly the orbit convention, which keeps the enter/exit
hand-off continuous. Horizontal forward is fh = (−sin a, 0, cos a) and the
screen-right vector is r = (−cos a, 0, −sin a) (matches pan()).

Deliberate quirks (see Functions.md §13):
  * No collisions and no floor snap — the eye keeps the height it had when
    walk started; movement is yaw-only (looking down doesn't slow you).
  * While walking, the letters W/E/Q/S/D drive the walker, so the matching
    gizmo/duplicate/select-mode hotkeys are shadowed (Transform & View menus
    still reach them; R for scale-gizmo does not clash and keeps working).
    +/=/-/_ likewise: while walking they step the WALK SPEED instead of
    growing/shrinking the gizmo (Ctrl chords keep resizing it).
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
# Ctrl+double-click auto-walk (§8): after the head turn the walker strides to
# the splat pivot and stops at an arrival radius wide enough that the
# velocity-glide overshoot never walks through the helper it was sent to.
WALK_TO_MIN_ARRIVE = 3.0    # floor on the stop radius, world units
WALK_TO_COAST = 1.25        # × speed × MOVE_TAU: the exponential brake's run-off

# Qt key -> movement flag held in self._keys while pressed.
# Space (rise) and Ctrl (sink) were aliases until 2026-12-20: Ctrl had to be
# freed so Ctrl+LEFT-CLICK can pick a splat pivot without the walker sinking
# while the modifier is held (Q/E cover rise/sink on their own).
MOVE_KEYS = {
    Qt.Key_W: "fwd", Qt.Key_S: "back", Qt.Key_A: "left", Qt.Key_D: "right",
    Qt.Key_Q: "up", Qt.Key_E: "down",
    Qt.Key_Shift: "run",
}

# Qt key -> walk-speed step (2026-12-20): walking shadows gizmo grow/shrink —
# +/- (also = / _ and the numpad ints; PySide6 lacks those Qt enum members)
# tune the stride like the wheel.
SPEED_KEYS = {
    Qt.Key_Plus: +1, Qt.Key_Equal: +1, 0x1000004: +1,        # + = Key_Add
    Qt.Key_Minus: -1, Qt.Key_Underscore: -1, 0x1000005: -1,  # - _ Key_Subtract
}

# widgets that must keep their keys (typing, menus, combo spinners)
_TEXT_WIDGETS = (QLineEdit, QTextEdit, QPlainTextEdit, QAbstractSpinBox,
                 QComboBox, QMenu)

WALK_HELP = ("walk — WASD move · right-drag look · Shift sprint · Q/E rise/"
             "sink · Ctrl+click a splat = new pivot on exit · Ctrl+double "
             "faces and walks to it · wheel or +/- speed · "
             "click/gizmo/keys still edit · Esc or / exits")


class WalkController(QObject):
    """Viewport-owned first-person mode. Lives on Viewport.walk; the keymap
    handler (window.py ``toggle_walk``) calls toggle()."""

    # Class-level defaults: when a test tears its window down, Python GC can
    # strip the instance dict while PySide6 still routes app-level events or
    # timer ticks into this QObject — the guards below (and _ready) then keep
    # the callbacks silent no-ops instead of raising inside the Qt event loop.
    active = False
    _ready = False
    pivot = None
    _walk_to = None

    def __init__(self, viewport):
        super().__init__(viewport)
        self.vp = viewport
        self.active = False
        self.speed = SPEED_DEFAULT
        self.eye = [0.0, 0.0, 0.0]
        self.yaw = 0.0
        self.elev = 0.0
        self.pivot = None                   # ctrl+click splat during walk: the
                                            #   world point exit() re-anchors the
                                            #   orbit rig on (consumed/cleared)
        self._walk_to = None                # ctrl+double-click: auto-walk
                                            #   steering target (see walk_to)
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
        """Leave walk mode WITHOUT moving the camera.

        The eye position and gaze direction are already what the last
        _write_camera produced, so instead of re-deriving an orbit pose from a
        clamped pitch and a horizontal pivot (which jerked the view — the bug
        this replaces) we re-anchor the orbit pivot ON the current gaze ray at
        the saved orbit distance, keeping the same azimuth/elevation.
        OrbitCamera.position() then evaluates back to exactly the eye we were
        standing at, so the rendered camera is unchanged; only the dolly arm
        grows so the next wheel-dolly / pan behave at a normal distance.

        A splat pivot queued by ctrl+click (see ``pivot``) takes the anchor
        point from the clicked splat instead of the gaze ray: target = that
        point, azimuth/elevation/distance solved from the target→eye offset so
        position() STILL evaluates back to the eye — the view never jumps, but
        every orbit from now on circles the splat."""
        vp = self.vp
        if not self.active:
            return
        c = vp.camera
        piv = self.pivot
        self.pivot = None
        if piv is not None:
            dx = self.eye[0] - piv[0]
            dy = self.eye[1] - piv[1]
            dz = self.eye[2] - piv[2]
            # Deliberately NOT _clamp_dist: the spec 100-unit floor would
            # teleport a walker standing close to their splat. The first wheel
            # dolly after exit clamps normally (see Functions.md §13).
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
        self._walk_to = None
        # a pending splat pivot belongs to THIS walking session only: if the
        # mode died any other way (external camera change, scene load) the
        # point may not even exist in the new state anymore
        self.pivot = None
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
        """Project walk state onto the OrbitCamera: target = eye + gaze·pivot
        so position() comes back exactly as the eye."""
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
            self._walk_to = None
        if et == QEvent.KeyPress:
            self._keys.add(move)
        else:
            self._keys.discard(move)
        return True

    def _capturable(self, obj) -> bool:
        """Capture only inside the main window's widget chain (docked or
        floating outliner included); never in text editors, menus, spinners,
        combos or foreign top-levels such as the gallery or file dialogs."""
        if not isinstance(obj, QWidget) or isinstance(obj, _TEXT_WIDGETS):
            return False
        mw = self.vp.window()
        if mw is obj or mw.isAncestorOf(obj):
            return True
        outliner = getattr(mw, "outliner", None)
        return outliner is not None and outliner.isAncestorOf(obj)

    def prime_look(self) -> None:
        """Call when a right-drag look starts: seed the warp reference with the
        cursor's live position so the first move yields a small delta instead
        of a jump from wherever the last look left it. Taking over the gaze
        also ends any Ctrl+double auto-walk — the user has the controls now."""
        self._walk_to = None
        self._warp = self._cursor_xy()

    def look(self, ev) -> bool:
        """Right-drag mouse-move entry point (viewport.mouseMoveEvent). Returns
        True when the view changed. The cursor is re-centred after every real
        look so travel never runs out at the screen edge; the synthetic
        move-event that follows hits the dead zone below."""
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
        """Mouse right looks right, mouse down looks down (e = orbit
        elevation, positive = down). Only the TARGET angles move here; the
        per-tick easing in step() turns raw event streams into smooth motion."""
        self._yaw_t += dx * LOOK_SENS
        self._elev_t = max(-PITCH_LIMIT,
                           min(PITCH_LIMIT, self._elev_t + dy * LOOK_SENS))

    def face(self, point) -> bool:
        """Aim the gaze TARGET at a world point (the Ctrl+double-click
        gesture, §8): the eye stays put and step()'s existing look-easing
        swings the head over, so the turn reads like a fast mouse-look,
        not a snap. Yaw unwraps onto the branch nearest the current TARGET,
        so turning behind never takes the long way round.
        Returns False (no change) for a degenerate zero-length gaze vector."""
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

    def walk_to(self, point) -> None:
        """Auto-walk steering for the Ctrl+double-click gesture (§8): each
        tick step() re-aims at `point` and drives forward, coasting to rest
        inside an arrival radius (speed-dependent so the exponential brake's
        run-off never walks past the helper). Any movement key press or a
        right-drag look cancels it; so does leaving/disarming walk mode."""
        self._walk_to = [float(v) for v in point]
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
        toward the mouse targets, glide the velocity toward the key-desired
        vector (both exponential, tau-tuned), then integrate. A tick with no
        movement on any front stays silent — no repaint, no camera write."""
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
        if wt is not None:
            # Ctrl+double-click auto-walk (§8): keep re-aiming at the splat
            # pivot and stride toward it. Arrival: the exponential brake's
            # remaining run-off is exactly |vel|·MOVE_TAU, so stopping when
            # the horizontal gap fits that plus a small floor parks us AT
            # the helper — sprint included (a faster approach simply starts
            # the glide earlier). Desired velocity is faked, NOT self._keys;
            # any real key press cancels this in eventFilter anyway.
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
