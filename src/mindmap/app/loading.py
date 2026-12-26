"""Floating scene-loading progress overlay.

SceneOpenMixin   — open_scene(path) on MainWindow: staged (default) drives the
                   build through the wheel; synchronous for CI screenshot/perf.
ProgressOverlay — a borderless rounded card that floats over the viewport
while a scene is being created: an animated gradient ring (a determinate arc
for the stage fraction plus a rotating glow head), a large percentage, and a
small stage caption + detail line underneath.

SceneLoadFlow — the timer-driven opener: reads the scene JSON, then advances
one Viewport.iter_load_state chunk per tick so the wheel repaints between
stages, and finally watches the asset pumps (GLB + splat), listing each file
with its own progress bar and how many are still left, before finishing.

Design notes:
  * Same "child QWidget over the GL widget" pattern as ColorPanel/TextPanel,
    but fully custom paintEvent — no stylesheet translucency, which composes
    badly on QOpenGLWidget.
  * One QTimer drives rotation, easing and the fade; exponential approach for
    everything, no QPropertyAnimation. The timer stops when the card hides,
    so an idle app pays nothing.
  * The flow never blocks longer than one build chunk (~tens of ms). Label
    meshes are NOT part of the chunks: _paint_text_labels builds them under a
    per-frame time budget (viewport_paint.py), so the cold-cache rebuild after
    a scene switch streams across frames instead of freezing one paintGL for
    ~180 ms × labels — which is what lets the wheel actually animate.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

from PySide6.QtCore import QObject, QPointF, QRectF, Qt, QTimer
from PySide6.QtGui import (QColor, QFont, QFontMetrics, QConicalGradient,
                           QLinearGradient, QPainter, QPen, QRadialGradient)
from PySide6.QtWidgets import QWidget

from mindmap.app import theme as _theme

# fraction the build stages hand to the wheel; streaming owns 0.92 -> 1.0
STREAM_LO, STREAM_HI = 0.92, 0.995


class ProgressOverlay(QWidget):
    """The floating card itself. Parent it to the viewport; call
    begin/set_stage/finish/fail from the loader flow."""

    CARD_W, CARD_H = 248, 252
    RING_R = 46.0
    RING_CY = 102.0          # ring center inside the card
    ROWS_Y = 214.0           # per-asset list top, relative to the card's inner edge
    ROW_H = 26.0
    ROWS_MAX = 5             # rows shown; the rest collapse to a "+N more" line

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(self.CARD_W, self.CARD_H)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.hide()
        self._alpha = 0.0            # card opacity (fade in/out)
        self._target_alpha = 0.0
        self._phase = 0.0            # wheel rotation, degrees
        self._shown = 0.0            # eased progress fraction
        self._goal = 0.0             # target fraction (monotone)
        self._title = "Preparing scene"
        self._detail = ""
        self._rows = []              # per-asset rows (set_rows), empty = ring only
        self._error = False
        self._closing = False
        self._timer = QTimer(self)
        self._timer.setInterval(33)  # ~30 fps: smooth wheel, cheap redraw
        self._timer.timeout.connect(self._tick)

    # ------------------------------------------------------------------ api
    def begin(self, title: str, detail: str = ""):
        self._title, self._detail = title, detail
        self._shown = self._goal = 0.0
        self._rows = []
        self._error = False
        self._closing = False
        self._target_alpha = 1.0
        self._resize_card()
        self._recenter()
        self.show()
        self.raise_()
        if not self._timer.isActive():
            self._timer.start()
        self.update()

    # ------------------------------------------------------------- geometry
    # Design metrics are @13px; every one of them rescales with ui.font_px and
    # the card is clamped to its parent, so a 48px wheel stays on screen
    # instead of growing past the viewport (app/fit.py covers dialogs; the
    # overlay is not a widget window, so it clamps itself here).
    def _m(self, design: int) -> int:
        return _theme.current().px(design)

    def _limits(self) -> tuple[int, int]:
        p = self.parent()
        if p is None or p.width() < 120 or p.height() < 120:
            return 4096, 4096
        return max(140, p.width() - 24), max(160, p.height() - 24)

    def _resize_card(self):
        lim_w, _lim_h = self._limits()
        self.setFixedSize(min(self._m(self.CARD_W), lim_w), self._card_h())

    def set_stage(self, frac: float, label: str, detail: str | None = None):
        self._goal = min(1.0, max(self._goal, float(frac)))
        if label:
            self._title = label
        if detail is not None:
            self._detail = detail

    def set_rows(self, rows: list):
        """Per-asset load rows (VIEWPORT.asset_load_rows): name, status
        (loading|queued|done|failed) and frac 0..1. Grows the card to fit."""
        self._rows = list(rows)
        self._resize_card()
        self._recenter()
        self.update()

    def finish(self, label: str = "Scene ready"):
        """Run the ring to 100 %, then fade out."""
        if self._error:
            return
        self._goal = 1.0
        self._title = label
        self._closing = True

    def fail(self, message: str):
        """Show the error caption, hold briefly, then fade out."""
        self._error = True
        self._closing = True
        self._title = "Load failed"
        self._detail = message
        QTimer.singleShot(2200, self._start_fade)

    # ------------------------------------------------------------- internals
    def _start_fade(self):
        self._target_alpha = 0.0

    def _card_h(self) -> int:
        _lim_w, lim_h = self._limits()
        if not self._rows:
            return min(self._m(self.CARD_H), lim_h)
        shown = min(len(self._rows), self.ROWS_MAX)
        more = self._m(18) if len(self._rows) > self.ROWS_MAX else 0
        need = self._m(self.ROWS_Y) + shown * self._m(self.ROW_H) + more \
            + self._m(30)
        return min(need, lim_h)

    def _recenter(self):
        p = self.parent()
        if p is not None:
            self.move(max(0, (p.width() - self.width()) // 2),
                      max(0, (p.height() - self.height()) // 2))

    def _tick(self):
        self._phase = (self._phase + 11.0) % 360.0
        self._shown += (self._goal - self._shown) * 0.16
        if abs(self._goal - self._shown) < 0.004:
            self._shown = self._goal
        if self._closing and not self._error:
            # wait until the ring visually reaches the end, then fade
            if self._shown >= 1.0 - 0.01:
                self._target_alpha = 0.0
        self._alpha += (self._target_alpha - self._alpha) * 0.18
        if self._closing and self._alpha < 0.03:
            self._timer.stop()
            self._closing = False
            self._alpha = 0.0
            self.hide()
            return
        self._recenter()          # follow viewport resizes while visible
        self.update()

    # ----------------------------------------------------------------- paint
    def paintEvent(self, _e):
        p = QPainter(self)
        if not p.isActive():
            return
        pal = _theme.current()          # live theme: card + ring follow the
        p.setRenderHint(QPainter.Antialiasing, True)   # palette on reload
        p.setOpacity(max(0.0, min(1.0, self._alpha)))

        rect = QRectF(10.5, 10.5, self.width() - 21.0, self.height() - 21.0)
        # ---- floating card: gradient + hairline border, palette-driven ----
        def tint(hexcol, alpha):
            c = QColor(hexcol)
            c.setAlpha(alpha)
            return c

        bg = QLinearGradient(rect.topLeft(), rect.bottomLeft())
        bg.setColorAt(0.0, tint(pal.card_top, 235))
        bg.setColorAt(1.0, tint(pal.card_bottom, 242))
        p.setPen(QPen(QColor(pal.card_edge), 1.0))
        p.setBrush(bg)
        p.drawRoundedRect(rect, pal.px(18), pal.px(18))

        # ring sized to the theme but guaranteed to fit a clamped card
        rr = min(float(pal.px(self.RING_R)), rect.width() / 2.0 - 14.0,
                 rect.height() / 3.0)
        cx = rect.center().x()
        cy = min(rect.top() + float(pal.px(self.RING_CY)),
                 rect.top() + rect.height() - rr - 12.0)
        ring = QRectF(cx - rr, cy - rr, 2.0 * rr, 2.0 * rr)

        # ---- track ring ------------------------------------------------------
        p.setPen(QPen(QColor(pal.track_line), float(pal.px(7)), Qt.SolidLine,
                      Qt.RoundCap))
        p.setBrush(Qt.NoBrush)
        p.drawEllipse(ring)

        shown = self._shown
        if shown <= 0.004:
            # nothing measured yet (file read): orbit a small indeterminate arc
            p.setPen(QPen(tint(pal.accent_ink, 225), float(pal.px(7)),
                          Qt.SolidLine, Qt.RoundCap))
            p.drawArc(ring, int((90.0 - self._phase) * 16), int(-42.0 * 16))
        else:
            # ---- determinate progress arc, painted with a rotating gradient --
            g = QConicalGradient(cx, cy, -90.0 + self._phase)
            g.setColorAt(0.00, QColor(pal.accent))
            g.setColorAt(0.35, QColor(pal.ring_mid))
            g.setColorAt(0.70, QColor(pal.ring_end))
            g.setColorAt(1.00, QColor(pal.accent))
            p.setPen(QPen(g, float(pal.px(7)), Qt.SolidLine, Qt.RoundCap))
            p.drawArc(ring, int(90.0 * 16), int(-360.0 * shown * 16))
            # ---- glow head riding the end of the arc --------------------------
            ang = math.radians(-90.0 + 360.0 * shown)
            hx, hy = cx + rr * math.cos(ang), cy + rr * math.sin(ang)
            glow_r = float(pal.px(13))
            glow = QRadialGradient(QPointF(hx, hy), glow_r)
            glow.setColorAt(0.0, tint(pal.ring_mid, 215))
            glow.setColorAt(1.0, tint(pal.ring_mid, 0))
            p.setPen(Qt.NoPen)
            p.setBrush(glow)
            p.drawEllipse(QPointF(hx, hy), glow_r, glow_r)

        # ---- percent inside the ring -----------------------------------------
        f = QFont(self.font())
        f.setPixelSize(pal.px(23))
        f.setBold(True)
        p.setFont(f)
        fm = QFontMetrics(f)
        p.setPen(QPen(QColor(pal.card_ink)))
        half = fm.height() / 2.0 + 2.0
        p.drawText(QRectF(rect.left(), cy - half, rect.width(), 2.0 * half),
                   Qt.AlignHCenter | Qt.AlignVCenter, f"{round(shown * 100)}%")

        # ---- stage caption + detail (small, muted) ----------------------------
        self._draw_line(p, rect, cy + rr + pal.px(14), self._title,
                        QColor(pal.bad) if self._error else QColor(pal.card_ink),
                        pal.px(13))
        self._draw_line(p, rect, cy + rr + pal.px(36), self._detail,
                        QColor(pal.card_muted), pal.px(10))

        if self._rows:
            self._draw_rows(p, rect)

    def _draw_rows(self, p: QPainter, rect: QRectF):
        """One line per asset file: name (left) + status/percent (right) over a
        thin bar that fills with that file's decode progress."""
        pal = _theme.current()
        f = QFont(self.font())
        f.setPixelSize(pal.px(11))
        p.setFont(f)
        fm = QFontMetrics(f)
        line_h = float(pal.px(14))
        row_h = float(pal.px(self.ROW_H))
        bar_h = float(pal.px(4))
        x0, w = rect.left() + 18.0, rect.width() - 36.0
        shown = self._rows[:self.ROWS_MAX]
        for i, row in enumerate(shown):
            y = rect.top() + pal.px(self.ROWS_Y) + i * row_h
            if y + line_h > rect.bottom() - 4:      # clamped card: stop at edge
                break
            status, frac = row["status"], float(row["frac"])
            if status == "done":
                ink = QColor(pal.ok)
                tag, fill = "done", ink
            elif status == "failed":
                ink = QColor(pal.bad)
                tag, fill = "failed", ink
            elif status == "queued":
                ink, fill = QColor(pal.card_muted), None
                tag = "queued"
            else:
                ink, fill = QColor(pal.card_ink), QColor(pal.ring_mid)
                tag = f"{round(frac * 100)}%"
            if fill is not None:
                fill = QColor(fill)
                fill.setAlpha(210)
            tw = fm.horizontalAdvance(tag)
            name_w = max(10, int(w - tw - 8))
            p.setPen(QPen(ink))
            p.drawText(QRectF(x0, y, name_w, line_h), Qt.AlignLeft | Qt.AlignVCenter,
                       fm.elidedText(row["name"], Qt.ElideRight, name_w))
            p.drawText(QRectF(x0 + w - tw, y, tw, line_h),
                       Qt.AlignRight | Qt.AlignVCenter, tag)
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(pal.track_line))
            bar_y = y + line_h + pal.px(3)
            p.drawRoundedRect(QRectF(x0, bar_y, w, bar_h), 2.0, 2.0)
            if fill is not None and frac > 0.0:
                p.setBrush(fill)
                p.drawRoundedRect(QRectF(x0, bar_y, max(bar_h, w * min(1.0, frac)),
                                         bar_h), 2.0, 2.0)
        extra = len(self._rows) - len(shown)
        if extra > 0:
            self._draw_line(p, rect,
                            rect.top() + pal.px(self.ROWS_Y) + len(shown) * row_h,
                            f"+{extra} more", QColor(pal.card_muted), pal.px(10))

    def _draw_line(self, p: QPainter, card: QRectF, y: float, text: str,
                   color: QColor, px: int):
        f = QFont(self.font())
        f.setPixelSize(px)
        p.setFont(f)
        p.setPen(QPen(color))
        fm = QFontMetrics(f)
        avail = int(card.width()) - 20
        p.drawText(QRectF(card.left() + 10, y, card.width() - 20, px + 8),
                   Qt.AlignHCenter | Qt.AlignVCenter,
                   fm.elidedText(text, Qt.ElideRight, avail))


class SceneOpenMixin:
    """MainWindow helper: one entry point for opening scene files, staged
    (progress wheel) or synchronous (CI modes). Keeps window.py under the
    500-line module limit."""

    def open_scene(self, path, staged=True, on_done=None, on_error=None,
                   record_nav=True):
        """Open a scene file. staged=True (the CLI default) reads + applies it
        chunk-per-timer-tick through SceneLoadFlow, so the floating
        ProgressOverlay wheel animates through each build stage; staged=False
        is the one-shot synchronous path (CI screenshot/perf modes).
        record_nav=False is used by the header Back/Forward pills (app/
        scenenav.py): the button consumes the history stacks itself, so the
        switch must not re-record a leave.
        Mixed into MainWindow (window.py) — needs viewport/loading/set_status."""
        name = Path(path).name
        prev = getattr(self, "scene_path", None)
        # Anchor the scene folder BEFORE the build starts: the paint-time asset
        # pump resolves relative manifest files (assets/x.glb from web saves)
        # against it, and video seek does too (§6.14) — setting this only in
        # done() left every scene-relative asset not-found during the load.
        self.viewport.scene_dir = str(Path(path).resolve().parent)

        def done(n):
            # The scene on disk now matches the viewport: remember where, so
            # SAVE and the 'o' sub-scene folder keep using this file/name
            # (app/subscene.py).
            self.scene_path = str(path)
            self._scene_committed(prev, str(path), record_nav)
            healed = len(self.viewport.asset_stats.get("healed", []))
            msg = f"loaded {n} topics from {name}"
            if healed:
                msg += f" — auto-healed {healed} legacy asset lift(s)"
            self.set_status(msg)
            if hasattr(self, "_game_scene_loaded"):
                self._game_scene_loaded()   # §6.20 triggers re-armed (app/game.py)
            if on_done:
                on_done(n)

        if not staged:
            try:
                d = json.loads(Path(path).read_text(encoding="utf-8"))
                n = self.viewport.load_state(d)
            except Exception as ex:  # non-fatal; stay open
                self.set_status(f"scene load failed: {ex}")
                if on_error:
                    on_error()
                return
            done(n)
            return
        self._load_flow = SceneLoadFlow(self.viewport, self.loading,
                                        on_status=self.set_status,
                                        on_done=done, on_error=on_error)
        self._load_flow.start(path)

    def _scene_committed(self, prev, new_path, record):
        """Post-switch hook: fired once the viewport really shows ``new_path``
        (``prev`` = the scene file we left, None for an unsaved boot scene).
        SceneNavMixin (app/scenenav.py) overrides it to maintain the
        back/forward history; the default is a no-op."""


class SceneLoadFlow(QObject):
    """Open a scene file in timer-driven stages, painting ProgressOverlay
    between them. on_done(n_topics) fires when the scene (and its GLB assets)
    is fully live; on_error fires on any read/parse/apply failure, after the
    overlay shows the problem — the caller may restore the boot scene there."""

    CHUNK_MS = 12          # gap between build chunks (wheel repaints here)
    WATCH_MS = 90          # asset pump poll interval
    WATCH_LIMIT_MS = 90_000  # give up only after this long with no progress

    def __init__(self, viewport, overlay: ProgressOverlay,
                 on_status=None, on_done=None, on_error=None):
        super().__init__(viewport)
        self._vp = viewport
        self._ov = overlay
        self._on_status = on_status or (lambda m: None)
        self._on_done = on_done
        self._on_error = on_error
        self._path = ""
        self._it = None
        self._stalled_ms = 0
        self._last_frac = -1.0
        self.finished = False

    # ------------------------------------------------------------------ api
    def start(self, path):
        self._path = str(path)
        self._ov.begin("Reading scene file", Path(self._path).name)
        QTimer.singleShot(self.CHUNK_MS, self._read)

    # -------------------------------------------------------------- stages
    def _read(self):
        try:
            raw = Path(self._path).read_text(encoding="utf-8")
            doc = json.loads(raw)
        except (OSError, ValueError) as ex:
            self._fail(f"scene load failed: {ex}")
            return
        self._ov.set_stage(0.04, "Parsing JSON")
        self._it = self._vp.iter_load_state(doc)
        self._chunk()

    def _chunk(self):
        try:
            frac, label = next(self._it)
        except StopIteration:
            self._stalled_ms = 0
            QTimer.singleShot(self.WATCH_MS, self._watch)
            return
        except Exception as ex:                       # partial state, like load_state
            self._fail(f"scene load failed: {ex}")
            return
        self._ov.set_stage(frac, label)
        QTimer.singleShot(self.CHUNK_MS, self._chunk)

    def _watch(self):
        """Build is done; stream the asset files the paint-time pumps decode,
        showing each file's own progress and how many are left, then finish.
        The pumps only run while frames paint, so poll. Gives up only when the
        overall progress has not moved for WATCH_LIMIT_MS (a stuck decode)."""
        if self.finished:
            return
        rows = self._vp.asset_load_rows()
        self._ov.set_rows(rows)
        if not rows:
            self._done()
            return
        left = [r for r in rows if r["status"] in ("loading", "queued")]
        frac = sum(r["frac"] for r in rows) / len(rows)
        failed = sum(1 for r in rows if r["status"] == "failed")
        detail = f"{len(rows) - len(left)} of {len(rows)} loaded · {len(left)} left"
        if failed:
            detail += f" · {failed} failed"
        kinds = {r["kind"] for r in rows}
        label = "Loading splat assets" if kinds == {"splat"} else "Loading 3D assets"
        self._ov.set_stage(STREAM_LO + (STREAM_HI - STREAM_LO) * frac, label, detail)
        if left:
            if frac > self._last_frac + 1e-6:
                self._last_frac = frac
                self._stalled_ms = 0
            else:
                self._stalled_ms += self.WATCH_MS
            if self._stalled_ms < self.WATCH_LIMIT_MS:
                QTimer.singleShot(self.WATCH_MS, self._watch)
                return
        self._done()

    def _done(self):
        self.finished = True
        n = len(self._vp.topics)
        self._ov.finish(f"Scene ready - {n} topics")
        self._on_status(f"loaded {n} topics from {self._path}")
        if self._on_done:
            self._on_done(n)

    def _fail(self, msg):
        self.finished = True
        self._ov.fail(msg)
        self._on_status(msg)
        if self._on_error:
            self._on_error()
