"""Snapshots ▸ Edit… — video-overlay fade-in/fade-out (§6.18, added 2026-12-24).

The exit dissolve rides its own clock: OverlayState timing (Qt-free), the
embedded fade_out_seconds metadata round-trip, the in-place PNG rewrite
(snap.embed_fades), the remembered capture default on act_snapshot, and the
headless half of the menu action (SnapshotMixin.apply_snapshot_fades). Lives in
its own file because both home modules sat at the 500-line architecture gate.
"""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest                                     # noqa: E402
from PySide6.QtCore import QObject                # noqa: E402
from PySide6.QtWidgets import QFileDialog         # noqa: E402

from mindmap.app import snapshot as snap          # noqa: E402
from mindmap.app.overlay_session import OverlayState, SnapshotOverlay   # noqa: E402
from mindmap.app.video_overlay import OverlayMixin                      # noqa: E402
from mindmap.render.camera import OrbitCamera     # noqa: E402


def _moved_camera():
    c = OrbitCamera()
    c.set_free_zoom(True)
    c.set_clipping(0.5, 5000.0)
    c.set_state([12.5, 260.0, -310.5], [4.0, 12.0, -8.0])
    return c


class _StubVP:
    """Enough Viewport for the capture/load state machine tests."""

    def __init__(self, w=800, h=600):
        self.camera = OrbitCamera()
        self.fog_enabled = True
        self.sao_enabled = True
        self.updates = 0
        self._wh = (w, h)

    def width(self):
        return self._wh[0]

    def height(self):
        return self._wh[1]

    def set_fog(self, on):
        self.fog_enabled = bool(on)

    def set_sao(self, on):
        self.sao_enabled = bool(on)

    def update(self):
        self.updates += 1

    def grab_next(self, path, on_done, meta=None):
        self._grab = (path, on_done, meta)

    def overlay_active(self):
        return False

    def walk_to_pose(self, meta, on_done=None):
        return False


class _StubWin(snap.SnapshotMixin):
    def __init__(self, vp):
        self.viewport = vp
        self._fullscreen = True
        self._snap = None
        self._snap_dir = None
        self.scene_path = "s/scene.json"
        self.statuses = []

    def set_status(self, msg):
        self.statuses.append(msg)

    def fullscreen_geometry(self):
        return None

    def _fs_enter(self):
        pass

    def _fs_leave(self):
        pass


# ------------------------------------------------------- fade machine timing
def test_fade_out_defaults_to_fade_in():
    st = OverlayState(1.0)                  # no explicit exit fade = legacy
    assert st.fade_out_ms == pytest.approx(st.fade_ms)


def test_independent_fade_out_clock():
    st = OverlayState(1.0, 0.2)             # 1 s in, 0.2 s out
    st.camera_walked()
    st.first_frame()
    ev = None
    for _ in range(12):
        ev = st.tick(100)
        if ev == "play":
            break
    assert ev == "play" and st.phase == "playing"
    st.media_end()
    assert st.phase == "fade_out"
    ev = st.tick(100)                       # 100 of 200 ms: still dissolving
    assert ev is None and 0.0 < st.alpha < 1.0
    ev = st.tick(100)                       # exactly at the exit-fade end
    assert ev == "done" and st.phase == "done" and st.alpha == 0.0


def test_embedded_fade_out_seconds_win():
    """A PNG edited via Snapshots ▸ Edit carries its own exit dissolve; the
    entry fade keeps the embedded fade_seconds."""
    ov = SnapshotOverlay(object(), {"fade_seconds": 0.2,
                                    "fade_out_seconds": 5.0}, "x.mp4")
    assert ov.state.fade_ms == pytest.approx(200.0)
    assert ov.state.fade_out_ms == pytest.approx(5000.0)
    # metadata absent -> the exit fade mirrors the entry fade (legacy)
    legacy = SnapshotOverlay(object(), {"fade_seconds": 0.4}, "x.mp4")
    assert legacy.state.fade_out_ms == pytest.approx(400.0)


class _FakeOverlayPlayer:
    def __init__(self, path, parent, on_frame, on_error, on_end):
        self.on_frame, self.on_error, self.on_end = on_frame, on_error, on_end
        self.played = self.stopped = 0

    def play(self):
        self.played += 1

    def stop(self):
        self.stopped += 1


class _RigVP(OverlayMixin, QObject):
    """QObject base so QTimer(self) works; no GL, no paint."""

    def __init__(self):
        super().__init__()
        self.on_status_msgs = []
        self.updates = 0

    def on_status(self, m):
        self.on_status_msgs.append(m)

    def update(self):
        self.updates += 1


def test_fade_out_override_argument(tmp_path, qapp):
    """The explicit fade_out_seconds=0 argument floors at a 1 ms cut — an
    instant dissolve, NOT the legacy 3 s default."""
    vp = _RigVP()

    def factory(path, parent, on_frame, on_error, on_end):
        return _FakeOverlayPlayer(path, parent, on_frame, on_error, on_end)

    started = vp.start_snapshot_overlay({"fade_seconds": 0.2},
                                        str(tmp_path / "clip.mp4"),
                                        player_factory=factory,
                                        fade_out_seconds=0.0)
    vp._ov_timer.stop()
    assert started
    st = vp._overlay.state
    assert st.fade_ms == pytest.approx(200.0)
    assert st.fade_out_ms == pytest.approx(1.0)


# ------------------------------------------------------------- metadata edit
def test_build_meta_fade_out_mirrors_and_honours_explicit():
    cam = _moved_camera()
    meta = snap.build_meta(cam, fade_seconds=2.0)
    assert meta["fade_out_seconds"] == 2.0          # absent -> mirrors entry fade
    meta = snap.build_meta(cam, fade_seconds=2.0, fade_out_seconds=0.5)
    assert meta["fade_seconds"] == 2.0 and meta["fade_out_seconds"] == 0.5


def test_embed_fades_rewrites_png_in_place(tmp_path):
    png = tmp_path / "snapshot.png"
    meta = snap.build_meta(_moved_camera(), fade_seconds=4.5,
                           fade_out_seconds=4.5)
    meta.update(width=8, height=4, device_pixel_ratio=1.0)
    rgba = bytes((i * 7) % 256 for i in range(8 * 4 * 4))
    snap.save_rgba_png(png, rgba, 8, 4, meta)
    back = snap.embed_fades(png, 1.25, 0.0)
    assert back["fade_seconds"] == 1.25 and back["fade_out_seconds"] == 0.0
    got = snap.load_meta(png)
    assert got["fade_seconds"] == 1.25 and got["fade_out_seconds"] == 0.0
    assert got["position"] == meta["position"]      # every other key survives
    w, h, raw = snap.load_rgba(png)
    assert (w, h, raw) == (8, 4, rgba)              # pixels survive
    # clamps: entry fade rises to the replay floor, both cap at 120 s
    snap.embed_fades(png, 0.0, 999.0)
    got = snap.load_meta(png)
    assert got["fade_seconds"] == pytest.approx(0.05)
    assert got["fade_out_seconds"] == pytest.approx(120.0)


def test_embed_fades_rejects_non_snapshots(tmp_path):
    from PIL import Image
    p = tmp_path / "plain.png"
    Image.new("RGBA", (2, 2)).save(p)
    assert snap.embed_fades(p, 1.0, 1.0) is None
    assert snap.embed_fades(tmp_path / "missing.png", 1.0, 1.0) is None


# ------------------------------------------------------------- window glue
def test_remembered_fade_defaults_embedded_on_capture(monkeypatch):
    """Snapshots ▸ Edit's remember box -> _snap_fade -> both values travel
    into the next F9 capture's metadata; an explicit fade_seconds arg wins."""
    monkeypatch.setattr(QFileDialog, "getSaveFileName",
                        staticmethod(lambda *a, **k: ("x.png", "")))
    win = _StubWin(_StubVP())
    win._snap_fade = (2.0, 6.0)
    win.act_snapshot(False)
    assert win._snap["fade"] == 2.0 and win._snap["fade_out"] == 6.0
    win._snap_settle(0)
    _path, _done, meta = win.viewport._grab
    assert meta["fade_seconds"] == 2.0 and meta["fade_out_seconds"] == 6.0
    win2 = _StubWin(_StubVP())
    win2._snap_fade = (2.0, 6.0)
    win2.act_snapshot(False, fade_seconds=1.0)      # explicit beats remembered
    assert win2._snap["fade"] == 1.0 and win2._snap["fade_out"] is None


def test_load_snapshot_carries_fade_out(tmp_path):
    """The edited exit fade rides inside the meta dict handed to the overlay,
    and the status line reports both durations."""
    seen = {}

    class _VP(_StubVP):
        def start_snapshot_overlay(self, meta, video_path, fade_seconds=None,
                                   player_factory=None, **kw):
            seen.update(meta=meta, fade=fade_seconds)
            return True

    png = tmp_path / "snapshot.png"
    meta = snap.build_meta(_moved_camera(), fade_seconds=4.5,
                           fade_out_seconds=0.5)
    meta.update(width=8, height=4, device_pixel_ratio=1.0)
    snap.save_rgba_png(png, b"\x00" * 8 * 4 * 4, 8, 4, meta)
    (tmp_path / "snapshot.mp4").write_bytes(b"x")
    win = _StubWin(_VP())
    win.scene_path = str(tmp_path / "scene.json")
    win.act_load_snapshot(path=str(png))            # _fullscreen -> no F12 wait
    assert seen["fade"] == 4.5
    assert seen["meta"]["fade_out_seconds"] == 0.5
    assert any("0.5s out" in s for s in win.statuses)


def test_apply_snapshot_fades_rewrites_and_remembers(tmp_path):
    """The dialog-free half of Snapshots ▸ Edit: rewrite the file, optionally
    store the capture default; a metadata-less file reports and changes nothing."""
    png = tmp_path / "snapshot.png"
    meta = snap.build_meta(_moved_camera())
    meta.update(width=2, height=2, device_pixel_ratio=1.0)
    snap.save_rgba_png(png, b"\x00" * 16, 2, 2, meta)
    win = _StubWin(_StubVP())
    assert win.apply_snapshot_fades(str(png), 1.5, 0.0, remember=True)
    got = snap.load_meta(png)
    assert got["fade_seconds"] == 1.5 and got["fade_out_seconds"] == 0.0
    assert win._snap_fade == (1.5, 0.0)
    assert any("remembered" in s for s in win.statuses)
    assert not win.apply_snapshot_fades(tmp_path / "nope.png", 1.0, 1.0)
    assert any("no MindMapCamera metadata" in s for s in win.statuses)
