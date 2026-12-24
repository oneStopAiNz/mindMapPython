"""LOD budget OSD (`\\` key) — on-screen numbers, capture recording, playback.

While the panel is on the viewport ALSO records an evidence track: every paint
(throttled to 30 Hz) the camera pose is paired with a telemetry snapshot
(app/lod_osd_text.snap_from_viewport) and flag changes are logged on the
timeline. Toggling the OSD off auto-saves the capture to
``lodRecordings/lodcap_<utc>_<scene>.json`` (MINDMAP_LOD_REC_DIR overrides the
folder) — nothing to remember, nothing lost to a crash.

`.` replays the newest capture: the camera walks the recorded orbit path, the
wheel scrubs, ',' steps back, and the panel re-renders the RECORDED snapshot
through the same formatter — so the numbers shown are exactly what was on
screen then, not a re-derivation against a mutated scene. The eye path and
flag-event markers draw in world space (hooked from DiagMixin._paint_diag).

Rendering mirrors the snapshot overlay (app/overlay_session.py): QPainter
bakes the panel into an RGBA image OUTSIDE paint; the paint hook uploads it
and draws one screen-locked quad in the post chain (viewport_postfx) so the
screen AND F9 grabs carry it. No GL object is created outside a current
context (D24). Font size: config ``splat.osd_font_px`` (6..48, default 13) —
guide: docs/lodDiagnostics.md.
"""

from __future__ import annotations

import time as _time

import moderngl
import numpy as np
from PySide6.QtCore import Qt, QTimer

from mindmap.app.lod_osd_text import (BUDGET_FLOOR, _fmt_b, _fmt_n,        # noqa: F401
                                      flags_for_snap, lines_for_snap,
                                      snap_from_viewport)
from mindmap.app.lod_recorder import (REC_CAP_SAMPLES, REC_SAMPLE_HZ,       # noqa: F401
                                      LodTrack)
from mindmap.config import splat_osd_font_px

OSD_POLL_MS = 250          # text refresh cadence (cheap: rebuild only on change)
OSD_FONT_PX = 13           # default em; config splat.osd_font_px overrides it
OSD_PAD = 9                # panel padding, css px
OSD_LINE_GAP = 3           # extra line spacing, css px
OSD_X = 10                 # panel position, css px from the top-left
OSD_Y = 10
PLAY_TICK_MS = 16          # playback camera pump
PLAY_STEP_SAMPLES = -30    # ',' jumps a second back at 30 Hz sampling
PLAY_SCRUB_MS = 1000.0     # wheel notch while playing

# tone -> RGBA (the font raster carries the per-pixel alpha)
TONE_COLORS = {
    "head": (150, 220, 255, 255),   # cyan — section headers
    "val":  (225, 230, 236, 255),   # near-white — neutral numbers
    "dim":  (150, 156, 168, 255),   # grey — context lines
    "ok":   (140, 230, 140, 255),   # green — healthy
    "warn": (242, 190, 92, 255),    # amber — pressure, coarsening
    "bad":  (246, 104, 92, 255),    # red — the hole-makers
}

_OSD_VERT = """#version 330
in vec2 in_uv;
uniform vec4 u_rect;      // panel rect in device px (x, y from TOP, w, h)
uniform vec2 u_size;      // viewport in device px
out vec2 vUv;
void main() {
    vec2 p = u_rect.xy + in_uv * u_rect.zw;
    vec2 ndc = p / u_size * 2.0 - 1.0;
    gl_Position = vec4(ndc.x, -ndc.y, 0.0, 1.0);   // y: rows run top-down
    vUv = in_uv;                                    // tex row 0 = panel top
}
"""

_OSD_FRAG = """#version 330
in vec2 vUv;
out vec4 frag;
uniform sampler2D uTex;
void main() {
    vec4 c = texture(uTex, vUv);
    if (c.a < 0.02) { discard; }
    frag = c;
}
"""

# world-space path rendering lives in app/lod_path.py (module-size rule)


def osd_image(lines, dpr: float = 1.0, font_px: float = OSD_FONT_PX) -> np.ndarray:
    """Bake (text, tone) lines -> (h, w, 4) uint8 RGBA, device pixels.
    ``font_px`` is the css-pixel em (config ``splat.osd_font_px``); the bake is
    rendered at devicePixelRatio so it stays crisp on HiDPI. QPainter-side only;
    no GL (D24 — the paint hook uploads the result)."""
    from PySide6.QtGui import QColor, QFont, QFontMetrics, QImage, QPainter
    dpr = max(float(dpr), 1.0)
    font = QFont("Consolas")
    font.setStyleHint(QFont.Monospace)
    font.setPixelSize(max(6, int(round(float(font_px) * dpr))))
    fm = QFontMetrics(font)
    pad, gap = int(OSD_PAD * dpr), int(OSD_LINE_GAP * dpr)
    lh = fm.height() + gap
    if not lines:
        lines = [("LOD OSD", "head")]
    w = max((fm.horizontalAdvance(t) for t, _ in lines), default=100) + 2 * pad
    h = len(lines) * lh + 2 * pad
    img = QImage(w, h, QImage.Format.Format_RGBA8888)
    img.fill(QColor(10, 12, 16, 190))
    p = QPainter(img)
    p.setFont(font)
    p.setPen(QColor(96, 104, 122, 230))
    p.setBrush(Qt.BrushStyle.NoBrush)
    p.drawRect(0, 0, w - 1, h - 1)
    y = pad + fm.ascent()
    for text, tone in lines:
        p.setPen(QColor(*TONE_COLORS.get(tone, TONE_COLORS["val"])))
        p.drawText(pad, y, text)
        y += lh
    p.end()
    bpl = img.bytesPerLine()
    buf = np.frombuffer(img.constBits(), np.uint8, bpl * h).reshape(h, bpl)
    return np.ascontiguousarray(buf[:, :w * 4].reshape(h, w, 4).copy())


class LodOsdMixin:
    """Viewport mixin (composed after the splat mixins). Needs: asset_stats,
    _splat_bundles, asset_nodes, camera, on_status, the SplatLodMixin fields,
    update(), and a QObject host for the timers."""

    lod_osd_on = False

    # ------------------------------------------------------------------ toggle
    def toggle_lod_osd(self) -> bool:
        """`\\`: show/hide the panel — and record the camera + telemetry track
        for as long as it is visible (the capture auto-saves on hide)."""
        self.lod_osd_on = not self.lod_osd_on
        if self.lod_osd_on:
            self._lod_rec_begin()
            self._lod_osd_refresh()
            self._lod_osd_timer().start(OSD_POLL_MS)
        else:
            self._lod_play_stop()
            self._lod_rec_end()
            t = getattr(self, "_lod_osd_tmr", None)
            if t is not None:
                t.stop()
        self.update()
        return self.lod_osd_on

    def _lod_osd_timer(self) -> QTimer:
        if getattr(self, "_lod_osd_tmr", None) is None:
            self._lod_osd_tmr = QTimer(self)
            self._lod_osd_tmr.timeout.connect(self._lod_osd_tick)
        return self._lod_osd_tmr

    def _lod_osd_tick(self) -> None:
        if not self.lod_osd_on:
            return
        self._lod_osd_refresh()
        self.update()          # repaint even when the scene is idle

    def _lod_osd_font_px(self) -> int:
        """Config ``splat.osd_font_px`` (6..48, default 13), read once per
        session at first use — same startup rule as every other config key,
        and the same lazy-cache pattern as splat_lod_behind_penalty. A broken
        config value falls back to the default with a console note; the panel
        must never be the reason the app refuses to start."""
        px = getattr(self, "_lod_osd_font_cache", None)
        if px is None:
            try:
                px = splat_osd_font_px()
            except ValueError as ex:
                print(f"[lod-osd] {ex} — using {OSD_FONT_PX}px")
                px = OSD_FONT_PX
            self._lod_osd_font_cache = px
        return px

    def _lod_osd_refresh(self) -> None:
        """Re-bake only when the text, the pixel ratio or the font size
        changed."""
        lines = self.lod_osd_lines()
        dpr = float(getattr(self, "devicePixelRatio", lambda: 1.0)()) or 1.0
        font_px = self._lod_osd_font_px()
        key = (tuple(lines), round(dpr, 3), font_px)
        if getattr(self, "_lod_osd_key", None) == key:
            return
        self._lod_osd_key = key
        try:
            self._lod_osd_img = osd_image(lines, dpr, font_px)
            self._lod_osd_dirty = True
        except Exception as ex:                       # no font engine, etc.
            self._lod_osd_img = None
            print(f"[lod-osd] bake failed: {ex}")

    # ------------------------------------------------------------------- text
    def lod_osd_text(self) -> str:
        """The panel as plain text (tests + CI probes read the numbers)."""
        return "\n".join(t for t, _tone in self.lod_osd_lines())

    def lod_osd_lines(self) -> list[tuple[str, str]]:
        """Live: a fresh snapshot of this viewport. Playing: the recorded
        snapshot at the playhead, through the SAME formatter."""
        play = getattr(self, "_lod_play", None)
        if play is not None:
            tr = play["tr"]
            i = play["last_i"] if play["last_i"] >= 0 else tr.sample_index(play["t"])
            return lines_for_snap(tr.samples[i]["snap"],
                                  playback=(i, len(tr.samples), play["t"]))
        return lines_for_snap(snap_from_viewport(self))

    # -------------------------------------------------------------- recording
    def _lod_rec_begin(self) -> None:
        scene = ""
        try:
            from pathlib import Path
            scene = Path(str(getattr(self, "scene_dir", "") or "")).name
        except Exception:
            scene = ""
        self._lod_rec = LodTrack(meta={
            "scene": scene or "boot",
            "config": {"lod_budget": int(getattr(self, "splat_lod_budget", 0)),
                       "lod_cpu_bytes": int(getattr(self, "splat_lod_cpu_bytes", 0)),
                       "detail_mode": str(getattr(self, "splat_detail_mode", "")),
                       "lod_cap": getattr(self, "splat_lod_max_level", None),
                       "atlas": str(getattr(self, "splat_atlas", ""))},
            "viewport": [int(getattr(self, "width", lambda: 0)()),
                         int(getattr(self, "height", lambda: 0)()),
                         float(getattr(self, "devicePixelRatio", lambda: 1.0)())]})
        self._lod_rec_clock = _time.monotonic()
        self._lod_rec_gap_at = None

    def _lod_rec_end(self):
        """Stop + auto-save; the track stays in memory (_lod_rec_last) so '.'
        can replay it without touching the disk."""
        tr = getattr(self, "_lod_rec", None)
        self._lod_rec = None
        if tr is None or not tr.samples:
            return None
        try:
            path = tr.save()
        except OSError as ex:
            self.on_status(f"LOD capture save failed: {ex}")
            return None
        self._lod_rec_last = tr
        msg = (f"LOD capture saved: {path.name}  ({len(tr.samples)} samples, "
               f"{tr.duration_ms() / 1000.0:.0f}s, "
               f"{len(tr.flag_events)} flag events)")
        if tr.truncated:
            msg += " [sample cap reached]"
        self.on_status(msg)
        print(f"[lod-rec] {path}")
        return path

    def _lod_rec_sample(self) -> None:
        """One throttled camera+telemetry pair per paint (from the OSD post
        hook). Never records during playback — the track is evidence about the
        live session."""
        if getattr(self, "_lod_play", None) is not None:
            return
        tr = getattr(self, "_lod_rec", None)
        if tr is None:
            return
        now = _time.monotonic()
        if now - getattr(self, "_lod_rec_clock", 0.0) < 1.0 / REC_SAMPLE_HZ:
            return
        self._lod_rec_clock = now
        snap = snap_from_viewport(self)
        flags = "  ".join(name for name, _t in flags_for_snap(snap))
        c = self.camera
        cam = [float(c.azimuth), float(c.elevation), float(c.distance),
               float(c.target[0]), float(c.target[1]), float(c.target[2])]
        eye = [float(v) for v in c.position()]
        tr.take(snap, cam, eye, snap["frame"], flags)

    # --------------------------------------------------------------- playback
    def toggle_lod_playback(self) -> bool:
        """`.` start / pause / resume a capture replay (walking the recorded
        orbit path, panel = recorded snapshot at the playhead). `\\` toggling
        the OSD off ends playback and restores the camera."""
        play = getattr(self, "_lod_play", None)
        if play is None:
            tr = getattr(self, "_lod_rec", None) or getattr(self, "_lod_rec_last", None)
            if tr is None or len(tr.samples) < 2:
                tr = LodTrack.latest()
            if tr is None or len(tr.samples) < 2:
                self.on_status("no LOD capture to play — press \\ to record one")
                return False
            c = self.camera
            self._lod_play = {
                "tr": tr, "t": 0.0, "paused": False, "last_i": -1,
                "restore": [float(c.azimuth), float(c.elevation),
                            float(c.distance), float(c.target[0]),
                            float(c.target[1]), float(c.target[2])]}
            self._lod_play_clock = _time.monotonic()
            self._lod_play_timer().start(PLAY_TICK_MS)
            self.on_status(f"LOD playback: {len(tr.samples)} samples / "
                           f"{tr.duration_ms() / 1000.0:.0f}s — '.' pause, "
                           "wheel scrub, '\\' ends")
        elif not play["paused"]:
            play["paused"] = True
            self.on_status("playback paused — '.' resumes, ',' steps back, "
                           "'\\' ends")
        else:
            if play["t"] >= play["tr"].duration_ms():
                play["t"] = 0.0            # hit the recorded end: '.' replays
            play["paused"] = False
            self._lod_play_clock = _time.monotonic()
            self.on_status("LOD playback resumed")
        self._lod_osd_refresh()
        self.update()
        return getattr(self, "_lod_play", None) is not None

    def start_lod_playback(self, tr) -> bool:
        """Programmatic start (CLI ``--play-lod``): replay THIS track — the
        panel is switched on, no live capture is armed (nothing records while
        playing), and `\\` off restores the camera. Same pump/scrub controls
        as `.` playback; unlike `.` it never falls back to the newest file."""
        if tr is None or len(tr.samples) < 2:
            self.on_status("LOD playback: capture has no camera path")
            return False
        self._lod_play_stop()
        if not self.lod_osd_on:
            self.toggle_lod_osd()           # panel + refresh loop on
        self._lod_rec = None                # playback-only session
        c = self.camera
        self._lod_play = {
            "tr": tr, "t": 0.0, "paused": False, "last_i": -1,
            "restore": [float(c.azimuth), float(c.elevation),
                        float(c.distance), float(c.target[0]),
                        float(c.target[1]), float(c.target[2])]}
        self._lod_play_clock = _time.monotonic()
        self._lod_play_timer().start(PLAY_TICK_MS)
        self.on_status(f"LOD playback: {len(tr.samples)} samples / "
                       f"{tr.duration_ms() / 1000.0:.0f}s — '.' pause, "
                       "wheel scrub, '\\' ends")
        self._lod_osd_refresh()
        self.update()
        return True

    def lod_playback_step(self, delta: int = PLAY_STEP_SAMPLES) -> bool:
        """`,` while playing/paused: pause and jump (default a second back)."""
        play = getattr(self, "_lod_play", None)
        if play is None:
            return False
        play["paused"] = True
        s = play["tr"].samples
        i = max(0, min(len(s) - 1, play["tr"].sample_index(play["t"]) + (delta or PLAY_STEP_SAMPLES)))
        play["t"] = float(s[i]["t"])
        self._lod_apply_pose(play)
        self._lod_osd_refresh()
        self.update()
        return True

    def _lod_play_scrub(self, angle: int) -> bool:
        """Wheel during playback consumes the event: scrub +/- 1 second."""
        play = getattr(self, "_lod_play", None)
        if play is None:
            return False
        play["paused"] = True
        dur = float(play["tr"].duration_ms())
        play["t"] = max(0.0, min(dur, play["t"] + (PLAY_SCRUB_MS if angle > 0
                                                  else -PLAY_SCRUB_MS)))
        self._lod_apply_pose(play)
        self._lod_osd_refresh()
        self.update()
        return True

    def _lod_play_timer(self) -> QTimer:
        if getattr(self, "_lod_play_tmr", None) is None:
            self._lod_play_tmr = QTimer(self)
            self._lod_play_tmr.timeout.connect(self._lod_play_tick)
        return self._lod_play_tmr

    def _lod_play_tick(self) -> None:
        play = getattr(self, "_lod_play", None)
        if play is None or play["paused"]:
            return
        now = _time.monotonic()
        dt = min((now - self._lod_play_clock) * 1000.0, 100.0)   # capped dt
        self._lod_play_clock = now
        play["t"] += dt
        if play["t"] >= play["tr"].duration_ms():
            play["t"] = float(play["tr"].duration_ms())
            play["paused"] = True
            self.on_status("playback reached the recorded end pose — "
                           "'.' restores your view")
        self._lod_apply_pose(play)
        self.update()

    def _lod_apply_pose(self, play: dict) -> None:
        c = self.camera
        p = play["tr"].camera_at(play["t"])
        c.azimuth, c.elevation, c.distance = p[0], p[1], p[2]
        c.target[:] = [p[3], p[4], p[5]]
        i = play["tr"].sample_index(play["t"])
        if i != play["last_i"]:
            play["last_i"] = i
            self._lod_osd_refresh()

    def _lod_play_stop(self) -> None:
        play = getattr(self, "_lod_play", None)
        if play is None:
            return
        self._lod_play = None
        t = getattr(self, "_lod_play_tmr", None)
        if t is not None:
            t.stop()
        c = self.camera
        r = play["restore"]
        c.azimuth, c.elevation, c.distance = r[0], r[1], r[2]
        c.target[:] = [r[3], r[4], r[5]]
        self.on_status("LOD playback ended — camera restored")

    # -------------------------------------------------------------------- gl
    def _paint_lod_osd(self, ctx, w: int, h: int) -> None:
        """Post-chain hook (app/viewport_postfx), same slot contract as
        _paint_overlay: runs with _final_rt bound; an exception here must
        never take the window down."""
        if not getattr(self, "lod_osd_on", False):
            return
        try:
            self._lod_rec_sample()
        except Exception as ex:
            print(f"[lod-rec] sample dropped: {ex}")
            self._lod_rec = None
        try:
            self._paint_lod_osd_gl(ctx, w, h)
        except Exception as ex:
            print(f"[lod-osd] disabled after paint error: {ex}")
            self.lod_osd_on = False
            t = getattr(self, "_lod_osd_tmr", None)
            if t is not None:
                t.stop()

    def _paint_lod_osd_gl(self, ctx, w: int, h: int) -> None:
        img = getattr(self, "_lod_osd_img", None)
        tex = getattr(self, "_lod_osd_tex", None)
        if img is None and tex is None:
            return                      # never baked (or the bake failed)
        prog = getattr(self, "_lod_osd_prog", None)
        if prog is None:
            prog = self._lod_osd_prog = ctx.program(
                vertex_shader=_OSD_VERT, fragment_shader=_OSD_FRAG)
            self._lod_osd_vbo = ctx.buffer(
                np.array([[0, 0], [1, 0], [0, 1], [1, 1]], "f4").tobytes())
            self._lod_osd_vao = ctx.vertex_array(
                prog, [(self._lod_osd_vbo, "2f", "in_uv")])
        if img is not None and getattr(self, "_lod_osd_dirty", False):
            ph, pw = img.shape[0], img.shape[1]
            if tex is None or getattr(self, "_lod_osd_tex_size", None) != (pw, ph):
                if tex is not None:
                    tex.release()
                tex = self._lod_osd_tex = ctx.texture(
                    (pw, ph), 4, np.ascontiguousarray(img).tobytes())
                tex.filter = (moderngl.LINEAR, moderngl.LINEAR)
                tex.repeat_x = tex.repeat_y = False
                self._lod_osd_tex_size = (pw, ph)
            else:
                tex.write(np.ascontiguousarray(img).tobytes())
            self._lod_osd_px = (pw, ph)
            self._lod_osd_dirty = False
        if tex is None:
            return
        pw, ph = getattr(self, "_lod_osd_px", (0, 0))
        dpr = max(float(getattr(self, "devicePixelRatio", lambda: 1.0)()), 1.0)
        prog["uTex"].value = 0
        prog["u_size"].value = (float(w), float(h))
        prog["u_rect"].value = (OSD_X * dpr, OSD_Y * dpr, float(pw), float(ph))
        ctx.disable(moderngl.DEPTH_TEST)
        ctx.enable(moderngl.BLEND)
        ctx.blend_func = (moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA)
        tex.use(0)
        self._lod_osd_vao.render(moderngl.TRIANGLE_STRIP, vertices=4)
        ctx.disable(moderngl.BLEND)
        ctx.enable(moderngl.DEPTH_TEST)

    def _paint_lod_path(self, mvp) -> None:
        """World-space hook (called from DiagMixin._paint_diag while the splat
        scene paints): the recorded eye polyline, a box at the playhead and
        red boxes where the flags changed. No-op outside playback; the actual
        pass is app/lod_path.paint_eye_path."""
        play = getattr(self, "_lod_play", None)
        if play is None or getattr(self, "ctx", None) is None:
            return
        tr = play["tr"]
        if len(tr.eyes()) < 2:
            return
        from mindmap.app.lod_path import paint_eye_path
        cache = getattr(self, "_lod_path_gl", None)
        if cache is None:
            cache = self._lod_path_gl = {}
        paint_eye_path(self.ctx, np.asarray(mvp, "f4"), tr,
                       tr.sample_index(play["t"]), cache)
