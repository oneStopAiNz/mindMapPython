"""In-viewport snapshot/video overlay — the viewport glue of the F9 flow.

app/snapshot.py embeds the render camera into snapshot.png; the PNG is a
SELECTOR only — its pixels are never rendered. The replay runs inside the same
F12 fullscreen the capture used (windowed playback has a different projection
aspect — the "doesn't snap back to the same viewport" complaint), walks the
orbit camera to the stored pose, decodes the VIDEO's frame 0, DISSOLVES the
viewport into it over ``fade_seconds`` (embedded in the PNG, 3 s default, with
a floor so legacy 0.0 values still dissolve), plays the clip ONCE, then fades
back to the live scene and STAYS in the replay fullscreen (2026-12-23: F12/Esc
exit manually). Media end / Esc / a click dismisses.

The session core (shaders, OverlayState machine, VideoPlayer, SnapshotOverlay)
was split to app/overlay_session.py on 2026-12-22 to keep both modules under
the 500-line architecture gate; the names are re-exported here so every
existing import path keeps working.
"""

from __future__ import annotations

import time as _time

from PySide6.QtCore import QTimer

from mindmap.app.overlay_session import (FRAG_OVERLAY, VERT_OVERLAY,           # noqa: F401
                                         OverlayState, SnapshotOverlay,
                                         VideoPlayer)
from mindmap.app.snapshot import DEFAULT_FADE_SECONDS
from mindmap.render.tween import exponential_in_out

__all__ = ["OverlayMixin", "OverlayState", "SnapshotOverlay", "VideoPlayer",
           "VERT_OVERLAY", "FRAG_OVERLAY"]


class OverlayMixin:
    """Mixed into Viewport (app/viewport.py). Needs self.camera + self.tweens
    (orbit rig), ctx, on_status, update; owns self._overlay (None when idle),
    self._ov_timer and self._ov_walk.

    Replay sequence (Qt-pumped, never blocking): the orbit camera GLIDES to
    the stored pose (walk_to_pose — unclamped, mirroring tween_camera's math),
    the player primes the VIDEO's frame 0 (the PNG never renders); when both
    gates land the viewport fades into frame 0 over fade_seconds, the clip
    plays ONCE, and media end / Esc / click fades back to the live scene —
    then on_overlay_closed(reason) fires for the window glue (the replay
    fullscreen is KEPT since 2026-12-23; the hook only does bookkeeping +
    game events via the optional on_overlay_event(name, payload) callback).
    Natural media end reports reason "finished"; Esc/click/error "aborted" —
    the scene trigger system reacts to finished replays only."""

    WALK_MS = 1150.0          # camera glide duration ("walk to the pose")
    LOAD_TIMEOUT_MS = 2500.0  # no frame 0 by now -> fade anyway
    _ov_walk = None           # active camera glide (dict) or None
    _overlay = None           # live SnapshotOverlay or None

    # ------------------------------------------------------------- public api
    def overlay_active(self) -> bool:
        ov = getattr(self, "_overlay", None)
        return ov is not None and ov.state.phase != "done"

    def start_snapshot_overlay(self, meta: dict, video_path: str,
                               fade_seconds: float | None = None,
                               player_factory=None,
                               fade_out_seconds: float | None = None) -> bool:
        """Arm a replay: walk to the stored pose + decode the video's frame 0;
        when both are in, fade viewport -> frame 0 over fade_seconds (default:
        the PNG's embedded value), then play the clip once. True = started;
        False = media backend failed to arm (status line reported, camera
        still walks to the pose, no overlay guards left armed).

        fade_out_seconds overrides the exit dissolve; default is the PNG's
        embedded fade_out_seconds, else the entry fade (Snapshots ▸ Edit,
        2026-12-24 — an explicit 0 means an instant cut, not the legacy floor)."""
        if not video_path:
            return False
        fade = meta.get("fade_seconds")
        fade = float(fade_seconds if fade_seconds is not None
                     else (fade if fade is not None else DEFAULT_FADE_SECONDS))
        if fade <= 0.05:                 # legacy zero fades -> default (2026-12-22)
            fade = DEFAULT_FADE_SECONDS
        fo = meta.get("fade_out_seconds")
        if fade_out_seconds is not None:
            fo = float(fade_out_seconds)
        elif fo is not None:
            fo = float(fo)
        self.stop_overlay()                     # any previous session frees now
        ov = SnapshotOverlay(self, dict(meta, fade_seconds=fade,
                                        fade_out_seconds=fo), video_path,
                             player_factory=player_factory)
        now = _time.perf_counter() * 1000.0
        self._ov_attach_ms = now                # frame-0 timeout origin
        self._ov_last_ms = now                  # fresh clock: no stale-tick jump
        try:
            ov.start()                          # priming starts decoding frame 0
        except Exception as ex:
            # Media backend missing (a packaged build without QtMultimedia
            # raised ModuleNotFoundError here, 2026-12-23): NEVER leave a
            # half-armed overlay — its input guards would swallow every
            # viewport mouse event while nothing pumps the state machine,
            # which the user experienced as a frozen exe. Degrade to the
            # walk-only restore (no _overlay set, no guards).
            self.on_status(f"snapshot video unavailable: {ex}")
            self.walk_to_pose(meta)             # camera still honours the PNG
            return False
        self._overlay = ov
        self.walk_to_pose(meta, on_done=ov.state.camera_walked)
        self._ov_start_timer()
        self.update()
        return True

    def walk_to_pose(self, meta: dict, on_done=None) -> bool:
        """GLIDE the orbit camera to the stored position/target (the user asked
        for a WALK, not a snap). Driven by the overlay pump timer in capped-dt
        steps with exponential.InOut easing — never through the shared tween
        system, whose irregular dt collapsed a 96-unit move into one frame
        (the reported "moves away then jumps", 2026-12-22). Writes distance
        DIRECTLY (no band clamp) so an in-splat pose at d<100 is reachable.
        Returns True when a walk is running or the pose already matches
        (on_done fires synchronously in that case)."""
        self._cancel_walk()
        c = getattr(self, "camera", None)
        if c is None or "position" not in meta:
            if on_done:
                on_done()
            return False
        import math
        tx, ty, tz = meta.get("target") or [0.0, 0.0, 0.0]
        px, py, pz = meta["position"]
        dx, dy, dz = px - tx, py - ty, pz - tz
        d = math.sqrt(dx * dx + dy * dy + dz * dz)
        el = math.asin(max(-1.0, min(1.0, dy / max(d, 1e-9))))
        # ORBIT WRAP GUARD: camera.orbit() accumulates azimuth without wrapping
        # while meta stores the atan2 principal branch — identical looks can
        # differ by 2*pi. Normalising to the shortest arc stops the "already
        # there" test from failing and sweeping a pointless half-turn.
        da = (math.atan2(dx, -dz) - c.azimuth + math.pi) % (2.0 * math.pi) - math.pi
        to_ = (c.azimuth + da, el, d, float(tx), float(ty), float(tz))
        cur = (c.azimuth, c.elevation, c.distance,
               float(c.target[0]), float(c.target[1]), float(c.target[2]))
        if max(abs(a - b) for a, b in zip(cur, to_)) < 1e-3:
            if on_done:                          # already there: gate opens now
                on_done()
            return True
        self._ov_walk = {"from": cur, "to": to_, "t": 0.0,
                         "dur": self.WALK_MS, "done": on_done}
        self._ov_start_timer()          # a video-less restore still animates
        return True

    def _step_walk(self, dt_ms: float) -> None:
        """Advance the camera glide by a (capped) dt; ease with the app's
        exponential.InOut so it matches every other programmatic move."""
        w = self._ov_walk
        c = self.camera
        w["t"] = min(w["t"] + dt_ms, w["dur"])
        k = exponential_in_out(w["t"] / w["dur"]) if w["dur"] > 0 else 1.0
        v = tuple(a + (b - a) * k for a, b in zip(w["from"], w["to"]))
        c.azimuth, c.elevation, c.distance = v[0], v[1], v[2]
        c.target[:] = [v[3], v[4], v[5]]
        if w["t"] >= w["dur"]:
            self._ov_walk = None
            if w["done"]:
                w["done"]()

    def _cancel_walk(self) -> None:
        if getattr(self, "_ov_walk", None) is not None:
            self._ov_walk = None

    def _ov_start_timer(self) -> None:
        if not hasattr(self, "_ov_timer"):
            self._ov_timer = QTimer(self)
            self._ov_timer.setInterval(16)
            self._ov_timer.timeout.connect(self._ov_tick)
        self._ov_timer.start()

    def stop_overlay(self) -> None:
        """Instant teardown (re-attach, scene reload): no exit fade."""
        self._cancel_walk()
        ov = getattr(self, "_overlay", None)
        if ov is None:
            if getattr(self, "_ov_timer", None) is not None:
                self._ov_timer.stop()
            return
        timer = getattr(self, "_ov_timer", None)   # start can fail pre-timer
        if timer is not None:
            timer.stop()
        ov.release_media()
        self._overlay = None
        self.update()

    def abort_overlay(self) -> bool:
        """Esc / click close: cancel any pending walk, dissolve the overlay
        back to the live viewport (invisible while still loading/fading)."""
        ov = getattr(self, "_overlay", None)
        if ov is None or ov.state.phase == "done":
            return False
        self._cancel_walk()
        ov.state.stop()
        self.update()
        return True

    # ----------------------------------------------------------------- ticking
    def _ov_tick(self) -> None:
        """One pump: advance the camera glide and, if an overlay is live, the
        fade machine. The timer runs while EITHER is active (a video-less
        snapshot restore still needs to animate the walk)."""
        import time
        now = time.perf_counter() * 1000.0
        dt = now - getattr(self, "_ov_last_ms", now) or 16.0
        self._ov_last_ms = now
        dt = min(dt, 100.0)                     # capped: lag spikes never skip
        ov = getattr(self, "_overlay", None)
        if getattr(self, "_ov_walk", None) is not None:
            self._step_walk(dt)                 # forward frames while gliding
        if ov is None:
            if self._ov_walk is None:
                self._ov_timer.stop()           # nothing left to animate
            self.update()
            return
        if (ov.state.phase == "loading"         # the fade itself
                and now - getattr(self, "_ov_attach_ms", now)
                > self.LOAD_TIMEOUT_MS):
            ov.state.force_start()              # frame 0 never decoded -> go
        ev = ov.state.tick(dt)
        if ev == "play" and ov._player is not None:
            ov._player.play()
            started = getattr(self, "on_overlay_event", None)
            if started is not None:
                started("overlay.started", {"video": str(ov.video_path)})
        elif ev == "done":
            reason = "finished" if ov.state.natural_end else "aborted"
            self.stop_overlay()
            self.on_status("snapshot overlay closed — camera at the "
                           "snapshot pose")
            hook = getattr(self, "on_overlay_closed", None)
            if hook is not None:
                hook(reason)
            fire = getattr(self, "on_overlay_event", None)
            if fire is not None:
                fire("overlay.closed", {"reason": reason,
                                        "video": str(ov.video_path)})
            return
        self.update()

    # ------------------------------------------------------------ paint hook
    def _paint_overlay(self, ctx, w: int, h: int) -> None:
        """Called from the post chain with _final_rt bound, right before the
        present blit, so the overlay lands on screen AND in frame grabs.
        Guarded: an exception escaping paintGL is an abort, not a traceback —
        a broken overlay must never take the window down with it."""
        ov = getattr(self, "_overlay", None)
        if ov is None:
            return
        try:
            ov.paint(ctx, w, h)
        except Exception as ex:
            print(f"[overlay] disabled after paint error: {ex}")
            self.stop_overlay()

    # ------------------------------------------------------ input interceptors
    def _ov_guard_press(self, e) -> bool:
        """True = the click was consumed (dismiss the overlay)."""
        if self.overlay_active():
            self.abort_overlay()
            return True
        return False

    def _ov_guard_move(self) -> bool:
        return self.overlay_active()

    def _ov_guard_wheel(self) -> bool:
        return self.overlay_active()
