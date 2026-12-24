"""Overlay session core — the media/fade half of the snapshot replay split out
of app/video_overlay.py (500-line module gate) on 2026-12-22.

Holds everything that describes ONE replay session: the present-quad shaders,
the Qt-free two-gate fade machine (OverlayState), the injectable QtMultimedia
wrapper (VideoPlayer) and the GL resource owner (SnapshotOverlay). The
viewport glue (OverlayMixin: timers, input guards, walk, paint hook) lives in
app/video_overlay.py, which re-exports these names.

Design notes (D24 discipline):
  * nothing GL happens outside the paint callback — the overlay's texture,
    program and VAO are created/reallocated from paint (context current);
  * QVideoSink frames only park a copied numpy buffer on the overlay;
    conversion+upload happen in paint;
  * the fade machine is Qt-free and unit-testable; the player wrapper takes
    injected factories so tests never touch QtMultimedia.
"""

from __future__ import annotations

import moderngl
import numpy as np
from PySide6.QtCore import QUrl

from mindmap.app.snapshot import DEFAULT_FADE_SECONDS

VERT_OVERLAY = """
#version 330
in vec2 in_xy;
out vec2 vUv;
void main() {
    vUv = in_xy * 0.5 + 0.5;
    gl_Position = vec4(in_xy, 0.0, 1.0);
}
"""

FRAG_OVERLAY = """
#version 330
in vec2 vUv;
out vec4 frag;
uniform sampler2D uTex;
uniform float uAlpha;      // 0 = live scene, 1 = overlay picture
void main() {
    // FILL the viewport edge-to-edge (no letterbox): the replay runs in the
    // same F12 geometry the snapshot was captured at, so the video's aspect
    // already matches; uploaded rows are top-down (QImage) -> flip v.
    vec2 uv = vec2(vUv.x, 1.0 - vUv.y);
    frag = vec4(texture(uTex, uv).rgb, uAlpha);
}
"""


def _smooth(t: float) -> float:
    """Fade easing: smoothstep — gentler than the camera's exponential."""
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


class OverlayState:
    """Qt-free phase/alpha machine for one overlay playback session.

    The snapshot PNG is metadata only — camera selector, never displayed.
    The fade opens only when BOTH gates are satisfied:
      * the camera WALKED to the stored pose (camera_walked(), emitted by the
        tween's on_done — the motion is requested by the window/overlay glue),
      * the video's frame 0 decoded (first_frame()).
    Phases: loading (gates) -> fade_in (0->1 over fade_seconds, held on frame
    0) -> playing -> fade_out (->0 over fade_out_seconds) -> done. tick(dt_ms)
    returns an event string or None: "started" (first tick), "play" (fade
    completed, roll the clip), "done" (fade-out finished, release everything).

    fade_out_seconds=None keeps the historical single-value behaviour (exit
    fade mirrors the entry fade). An explicit 0 dissolves as fast as the pump
    can (1 ms floor guards the division; it reads as an instant cut)."""

    def __init__(self, fade_seconds: float, fade_out_seconds: float | None = None):
        self.fade_ms = max(1.0, float(fade_seconds) * 1000.0)
        fo = fade_seconds if fade_out_seconds is None else float(fade_out_seconds)
        self.fade_out_ms = max(1.0, fo * 1000.0)
        self.phase = "loading"
        self.alpha = 0.0
        self._elapsed = 0.0
        self._first = True
        self._walked = False
        self._frame = False
        self._from = 0.0                      # alpha at the current fade start
        self._natural = False                 # media_end closed it (not Esc/error)

    def camera_walked(self) -> None:
        """The camera-glide gate (tween on_done / immediate fallback)."""
        self._walked = True
        self._try_advance()

    def first_frame(self) -> None:
        """Frame 0 of the VIDEO in hand (the only picture that gets shown)."""
        self._frame = True
        self._try_advance()

    def _try_advance(self) -> None:
        if self.phase == "loading" and self._walked and self._frame:
            self._from = self.alpha
            self.phase = "fade_in"
            self._elapsed = 0.0

    def force_start(self) -> None:
        """Timeout path: open the fade even with a gate missing so a dead
        decoder can never hold the overlay hostage."""
        if self.phase == "loading":
            self._from = self.alpha
            self.phase = "fade_in"
            self._elapsed = 0.0

    def tick(self, dt_ms: float) -> str | None:
        ev = "started" if self._first else None
        self._first = False
        self._elapsed += max(0.0, float(dt_ms))
        if self.phase == "fade_in":
            p = _smooth(self._elapsed / self.fade_ms)
            self.alpha = self._from + (1.0 - self._from) * p
            if self._elapsed >= self.fade_ms:
                self.alpha = 1.0
                self.phase = "playing"
                return "play"
        elif self.phase == "fade_out":
            p = _smooth(self._elapsed / self.fade_out_ms)
            self.alpha = self._from * (1.0 - p)
            if self._elapsed >= self.fade_out_ms:
                self.alpha = 0.0
                self.phase = "done"
                ev = "done"
        elif self.phase == "playing":
            self.alpha = 1.0
        return ev

    def stop(self) -> None:
        """Begin the exit fade from wherever alpha currently is (walking or
        loading phase = invisible, alpha 0)."""
        if self.phase != "done":
            self._from = self.alpha
            self.phase = "fade_out"
            self._elapsed = 0.0

    def media_end(self) -> None:
        if self.phase == "playing":
            self._natural = True      # the clip itself finished: "finished"
            self.stop()

    @property
    def natural_end(self) -> bool:
        """True once the clip's EndOfMedia opened the exit fade — distinguishes
        a full playback from an Esc/click/error abort for the done-event
        reason (triggers fire on natural ends only, 2026-12-23)."""
        return self._natural


class VideoPlayer:
    """QMediaPlayer + QAudioOutput + QVideoSink wrapper. Factories are injectable
    so the unit tests never instantiate real multimedia objects."""

    def __init__(self, path, parent, on_frame, on_error, on_end,
                 media_player=None, audio_output=None, video_sink=None):
        from PySide6.QtMultimedia import (QAudioOutput, QMediaPlayer,
                                          QVideoSink)
        self.player = (media_player or QMediaPlayer)(parent)
        self.audio = (audio_output or QAudioOutput)(parent)
        self.sink = (video_sink or QVideoSink)(parent)
        self._dead = False
        self._primed = False
        self._await_prime_frame = False
        self._on_frame = on_frame
        self.player.setAudioOutput(self.audio)
        self.player.setVideoSink(self.sink)
        self.sink.videoFrameChanged.connect(self._frame)
        self.player.mediaStatusChanged.connect(self._status)
        self.player.errorOccurred.connect(
            lambda _err, msg: on_error(msg or "media error"))
        self._end_cb = on_end
        self.player.setSource(QUrl.fromLocalFile(str(path)))

    def _status(self, status) -> None:
        from PySide6.QtMultimedia import QMediaPlayer
        S = QMediaPlayer.MediaStatus
        if status in (S.LoadedMedia, S.BufferedMedia) and not self._primed:
            # Prime frame 0: play() alone delivers nothing while paused, and a
            # play()+pause() in the SAME event-loop tick is optimised away by
            # the backend — so play MUTED, and pause from the first delivered
            # frame's callback instead (2.5 s-stall fix, 2026-12-22).
            self._primed = True
            self._await_prime_frame = True
            self.audio.setMuted(True)
            self.player.play()
        if status == S.EndOfMedia and not self._dead:
            self._end_cb()

    def _frame(self, frame) -> None:
        if self._await_prime_frame:
            self._await_prime_frame = False
            self.player.pause()            # stop right on frame 0 (position ~0)
        self._on_frame(frame)

    def play(self) -> None:
        self.audio.setMuted(False)
        self.player.play()

    def stop(self) -> None:
        """Detach the callbacks, then stop + unbind the sink (no frames after
        release, and no dangling signal owners)."""
        if self._dead:
            return
        self._dead = True
        self._await_prime_frame = False
        try:
            self.sink.videoFrameChanged.disconnect()
            self.player.mediaStatusChanged.disconnect()
            self.player.errorOccurred.disconnect()
        except (RuntimeError, TypeError):
            pass
        self.player.stop()
        self.player.setVideoSink(None)

    def set_muted(self, on: bool) -> None:
        self.audio.setMuted(bool(on))


class SnapshotOverlay:
    """One overlay session: state machine + GL resources + media player +
    the pending-frame slot. Built by OverlayMixin. The snapshot PNG's pixels
    are NEVER loaded — its metadata selected the camera; the picture the fade
    dissolves into is the video's own decoded frame 0."""

    def __init__(self, viewport, meta: dict, video_path,
                 player_factory=None):
        self.vp = viewport
        fade = float(meta.get("fade_seconds", DEFAULT_FADE_SECONDS))
        # Legacy PNGs captured while the menu-bool bug was live embedded
        # fade_seconds 0.0 — nonsensical: fall back to the documented default
        # so the dissolve always exists (2026-12-22).
        if fade <= 0.05:
            fade = DEFAULT_FADE_SECONDS
        # fade_out_seconds (Snapshots ▸ Edit, 2026-12-24): absent on older
        # PNGs -> mirrors the entry fade exactly as before; an explicit 0 is
        # honoured as an instant cut (OverlayState floors at 1 ms).
        fo = meta.get("fade_out_seconds")
        self.state = OverlayState(fade, None if fo is None else max(0.0, float(fo)))
        self.video_path = video_path
        self._player_factory = player_factory
        self._player = None
        self._pending: np.ndarray | None = None    # RGBA rows top-down (copied)
        self._size = None                           # current tex size
        self.tex = None
        self.prog = None
        self.vao = None

    # ------------------------------------------------------------------ media
    def start(self) -> None:
        """Arm the decoder. Frames start flowing; the first one opens the
        fade gate, play() waits for the fade to finish (OverlayState emits
        "play")."""
        if not self.video_path:
            return
        factory = self._player_factory or self._default_player
        self._player = factory(self.video_path, self.vp, self._on_frame,
                               self._on_error, self._on_end)

    def _default_player(self, path, parent, on_frame, on_error, on_end):
        return VideoPlayer(path, parent, on_frame, on_error, on_end)

    def _on_frame(self, frame) -> None:
        # QtMultimedia may hand back a non-RGBA frame; normalise to RGBA8.
        # CRITICAL: the copy is not optional — the QImage from toImage() dies
        # when this slot returns, and a zero-copy numpy view of constBits()
        # would dangle (access violation mid-playback, 2026-12-22).
        if self.state.phase == "done":
            return
        try:
            img = frame.toImage().convertToFormat(self._rgba_format())
            if img.isNull():
                return
            w, h = img.width(), img.height()
            bpl = img.bytesPerLine()
            buf = np.frombuffer(img.constBits(), np.uint8, bpl * h)
            rows = buf.reshape(h, bpl)[:, :w * 4].reshape(h, w, 4)
            self._pending = np.array(rows)              # deep copy, owned here
        except Exception as ex:
            print(f"[overlay] frame dropped: {ex}")
        else:
            self.state.first_frame()    # frame 0 in hand -> the fade may run
            self.vp.update()

    @staticmethod
    def _rgba_format():
        from PySide6.QtGui import QImage
        return QImage.Format.Format_RGBA8888

    def _on_error(self, msg: str) -> None:
        # Nothing to hold without the clip: exit (loading-phase stops are
        # invisible; mid-playback failures dissolve back to the scene).
        self.state.stop()
        self.vp.on_status(f"snapshot video failed: {msg}")

    def _on_end(self) -> None:
        self.state.media_end()

    # -------------------------------------------------------------------- gl
    def ensure_gl(self, ctx) -> None:
        if self.prog is None:
            self.prog = ctx.program(vertex_shader=VERT_OVERLAY,
                                    fragment_shader=FRAG_OVERLAY)
            quad = ctx.buffer(np.array([-1, -1, 3, -1, -1, 3], "f4").tobytes())
            self.vao = ctx.vertex_array(self.prog, [(quad, "2f", "in_xy")])

    def _upload_pending(self) -> None:
        arr = self._pending
        self._pending = None
        if arr is None:
            return
        h, w = arr.shape[0], arr.shape[1]
        if self._size != (w, h):
            old = self.tex
            self.tex = self.vp.ctx.texture((w, h), 4, arr.tobytes())
            self.tex.filter = (moderngl.LINEAR, moderngl.LINEAR)
            self.tex.repeat_x = self.tex.repeat_y = False
            self._size = (w, h)
            if old is not None:
                try:
                    old.release()
                except Exception:
                    pass
        else:
            self.tex.write(arr.tobytes())

    def paint(self, ctx, w: int, h: int) -> None:
        st = self.state
        if st.alpha <= 0.0 or st.phase in ("done", "loading"):
            return
        self.ensure_gl(ctx)
        self._upload_pending()
        if self.tex is None:              # frame gate raced away; idle paint
            return
        self.prog["uTex"].value = 0
        self.prog["uAlpha"].value = st.alpha
        ctx.disable(moderngl.DEPTH_TEST)
        ctx.enable(moderngl.BLEND)
        ctx.blend_func = (moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA)
        self.tex.use(0)
        self.vao.render(moderngl.TRIANGLES)
        ctx.disable(moderngl.BLEND)
        ctx.enable(moderngl.DEPTH_TEST)

    # ----------------------------------------------------------------- teardown
    def release_media(self) -> None:
        if self._player is not None:
            self._player.stop()
            self._player = None
