"""F9 viewport snapshot: PNG + embedded MindMapCamera metadata (§6.18).

Qt-free round-trips (build/save/load/apply) plus the capture state machine on
a stub window — no GL context, no dialogs.
"""

import json
import math
import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest                                     # noqa: E402
from PySide6.QtWidgets import QFileDialog        # noqa: E402

from mindmap.app import snapshot as snap          # noqa: E402
from mindmap.render.camera import OrbitCamera     # noqa: E402


class _StubVP:
    """Enough Viewport for build_meta / apply_meta."""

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
        return self.fog_enabled

    def set_sao(self, on):
        self.sao_enabled = bool(on)
        return self.sao_enabled

    def update(self):
        self.updates += 1

    def grab_next(self, path, on_done, meta=None):
        self._grab = (path, on_done, meta)

    def overlay_active(self):
        return False

    def walk_to_pose(self, meta, on_done=None):
        return False                      # stub rig: caller snaps instead


def _moved_camera():
    c = OrbitCamera()
    c.set_free_zoom(True)
    c.set_clipping(0.5, 5000.0)
    c.set_state([12.5, 260.0, -310.5], [4.0, 12.0, -8.0])
    return c


def test_default_fade_is_three_seconds(monkeypatch):
    monkeypatch.delenv("MINDMAP_SNAPSHOT_FADE", raising=False)
    assert snap.DEFAULT_FADE_SECONDS == 3.0
    assert snap.default_fade_seconds() == 3.0
    monkeypatch.setenv("MINDMAP_SNAPSHOT_FADE", "0.5")
    assert snap.default_fade_seconds() == 0.5


def test_build_meta_captures_full_state():
    vp = _StubVP()
    vp.camera = _moved_camera()
    meta = snap.build_meta(vp.camera, scene="a/scene.json", video="a/v.mp4",
                           fade_seconds=2.5)
    assert meta["v"] == snap.META_SCHEMA_V
    c = vp.camera
    assert meta["position"] == list(map(float, c.position()))
    assert meta["target"] == list(map(float, c.target))
    assert meta["near"] == 0.5 and meta["far"] == 5000.0
    assert meta["free_zoom"] is True
    assert meta["fov"] == 60.0
    assert meta["fade_seconds"] == 2.5
    assert meta["scene"] == "a/scene.json" and meta["video"] == "a/v.mp4"


def test_png_roundtrip(tmp_path):
    w, h = 7, 5
    rgba = bytes(range(256))[:w * h * 4] + b"\x00" * (w * h * 4 - 256)
    meta = snap.build_meta(_moved_camera(), fade_seconds=1.25)
    meta.update(width=w, height=h, device_pixel_ratio=1.5)
    path = tmp_path / "snapshot.png"
    assert snap.save_rgba_png(path, rgba, w, h, meta)
    back = snap.load_meta(path)
    assert back == json.loads(json.dumps(meta))
    lw, lh, lrgba = snap.load_rgba(path)
    assert (lw, lh, lrgba) == (w, h, rgba)


def test_load_meta_absent_or_bogus(tmp_path):
    from PIL import Image
    p1 = tmp_path / "plain.png"
    Image.new("RGBA", (2, 2)).save(p1)
    assert snap.load_meta(p1) is None
    p2 = tmp_path / "junk.png"
    from PIL import PngImagePlugin
    pi = PngImagePlugin.PngInfo()
    pi.add_text(snap.META_KEYWORD, "not json {")
    Image.new("RGBA", (2, 2)).save(p2, "PNG", pnginfo=pi)
    assert snap.load_meta(p2) is None


def test_apply_meta_band_widens_for_out_of_band_pose():
    """Regression (2026-12-22 'camera moves away then walks in'): a splat-close
    capture (distance 4) recorded free_zoom=false; restoring must NOT clamp
    the live camera to the spec band first. The band widens instead, is
    assigned without clamping, and the exact pose stays reachable + stable."""
    src = _StubVP()
    src.camera = _moved_camera()
    meta = snap.build_meta(src.camera)
    meta.update(free_zoom=False, distance=4.0)
    meta["position"] = [-1360.3225, 53.0479, -59.5910]
    meta["target"] = [-1357.5585, 53.5386, -56.7416]

    dst = _StubVP()
    dst.camera.set_free_zoom(True)
    dst.camera.distance = 6.0                    # user zoomed into the splat
    snap.apply_meta(dst, meta, animate=True)     # replay path
    assert dst.camera.free_zoom is True          # band widened, never narrowed
    assert dst.camera.distance == pytest.approx(6.0)   # NO yank to 100

    dst2 = _StubVP()
    dst2.camera.set_free_zoom(True)
    dst2.camera.distance = 6.0
    m6 = dict(meta)
    m6["distance"] = 6.0
    m6["position"] = [0.0, 4.0, 4.4721]           # d≈6 from origin
    m6["target"] = [0.0, 0.0, 0.0]
    snap.apply_meta(dst2, m6)                      # snap mode reaches it exactly
    err = max(abs(a - b) for a, b in zip(dst2.camera.position(), m6["position"]))
    assert err < 1e-6


def test_apply_meta_restores_exact_pose():
    src = _StubVP()
    src.camera = _moved_camera()
    meta = snap.build_meta(src.camera, fog=False, shadow=False)
    dst = _StubVP()
    warns = snap.apply_meta(dst, meta)
    got, want = dst.camera, src.camera
    assert math.isclose(got.distance, want.distance, rel_tol=1e-9)
    assert all(math.isclose(a, b, rel_tol=1e-9)
               for a, b in zip(got.position(), want.position()))
    assert got.target == pytest.approx(list(want.target), rel=1e-9)
    assert got.near == meta["near"] and got.far == meta["far"]
    assert dst.fog_enabled is False and dst.sao_enabled is False
    assert dst.updates == 1


def test_free_zoom_ordering_keeps_out_of_band_distance():
    """A snapshot taken with free zoom ON may sit below the spec 100 clamp;
    restoring must flip the band BEFORE set_state clamps (build_meta order)."""
    src = _StubVP()
    src.camera = _moved_camera()          # free zoom ON, clipping 0.5..5000
    src.camera.distance = 40.0            # below the spec 100 minimum
    meta = snap.build_meta(src.camera)
    dst = _StubVP()
    snap.apply_meta(dst, meta)
    assert dst.camera.free_zoom is True
    assert dst.camera.distance == pytest.approx(40.0, rel=1e-6)


def test_apply_meta_animate_defers_pose_to_walk():
    """animate=True (the replay path): clip planes / flags / toggles land
    immediately, but the POSE is left to the camera WALK — no snap. Without
    it the windowed aspect made the restored view differ from the capture."""
    src = _StubVP()
    src.camera = _moved_camera()
    meta = snap.build_meta(src.camera, fog=False)
    dst = _StubVP()
    snap.apply_meta(dst, meta, animate=True)
    assert dst.camera.free_zoom is True              # flags: applied
    assert dst.camera.near == meta["near"]
    assert dst.fog_enabled is False
    assert dst.camera.distance != pytest.approx(     # pose: NOT snapped yet
        meta["distance"], rel=1e-3)
    snap.apply_meta(dst, meta)                       # snap mode completes it
    assert all(abs(a - b) < 1e-6 for a, b in
               zip(dst.camera.position(), meta["position"]))


# ------------------------------------------------------------- file helpers
def test_unique_dest(tmp_path):
    first = snap.unique_dest(tmp_path)
    assert first.endswith("snapshot.png")
    (tmp_path / "snapshot.png").write_bytes(b"x")
    assert snap.unique_dest(tmp_path).endswith("snapshot-2.png")


def test_find_sibling_video(tmp_path):
    png = tmp_path / "snapshot.png"
    png.write_bytes(b"x")
    assert snap.find_sibling_video(png) is None
    mp4 = tmp_path / "snapshot.mp4"
    mp4.write_bytes(b"x")
    assert snap.find_sibling_video(png) == str(mp4)


# --------------------------------------------------- capture state machine
class _StubWin(snap.SnapshotMixin):
    def __init__(self, vp):
        self.viewport = vp
        self._fullscreen = True               # skip the F12 dance here
        self._snap = None
        self._snap_dir = None
        self.scene_path = "s/scene.json"
        self.statuses = []
        self.entered = 0
        self.left = 0

    def set_status(self, msg):
        self.statuses.append(msg)

    def fullscreen_geometry(self):
        return None

    def _fs_enter(self):
        self.entered += 1

    def _fs_leave(self):
        self.left += 1


def test_settle_arms_metadata_grab(tmp_path):
    vp = _StubVP()
    win = _StubWin(vp)
    win._snap = {"dest": str(tmp_path / "snapshot.png"), "was_fs": True,
                 "fade": 3.0}
    win._snap_settle(0)
    path, done, meta = vp._grab
    assert meta["fade_seconds"] == 3.0
    assert meta["scene"] == "s/scene.json"
    win._snap_done(path, True)
    assert win._snap is None
    assert any("camera embedded" in s for s in win.statuses)


def test_overlay_blocks_snapshot(tmp_path, monkeypatch):
    class _VP(_StubVP):
        def overlay_active(self):
            return True

    win = _StubWin(_VP())
    win.act_snapshot()
    assert getattr(win, "_snap", None) is None
    assert any("close the playing overlay" in s for s in win.statuses)


def test_load_snapshot_flow(tmp_path, monkeypatch):
    """PNG + sibling mp4: metadata applied, overlay started with the embedded
    fade seconds and the discovered video."""
    started = {}

    class _VP(_StubVP):
        def start_snapshot_overlay(self, meta, video_path, fade_seconds=None,
                                   player_factory=None):
            started.update(video=video_path, fade=fade_seconds)
            return True

        def overlay_active(self):
            return False

    png = tmp_path / "snapshot.png"
    meta = snap.build_meta(_moved_camera(), fade_seconds=4.5)
    meta.update(width=800, height=600, device_pixel_ratio=1.0)
    snap.save_rgba_png(png, b"\x00" * 800 * 600 * 4, 800, 600, meta)
    (tmp_path / "snapshot.mp4").write_bytes(b"x")

    win = _StubWin(_VP())
    win.scene_path = str(tmp_path / "scene.json")
    win.act_load_snapshot(path=str(png))
    assert started["video"].endswith("snapshot.mp4")
    assert started["fade"] == 4.5
    got = win.viewport.camera
    assert got.free_zoom is True
    assert got.near == 0.5 and got.far == 5000.0
    assert any("fading" in s for s in win.statuses)


def test_load_snapshot_without_metadata(tmp_path):
    from PIL import Image
    p = tmp_path / "plain.png"
    Image.new("RGBA", (2, 2)).save(p)

    class _VP(_StubVP):
        def overlay_active(self):
            return False

    win = _StubWin(_VP())
    win.act_load_snapshot(path=str(p))
    assert any("no MindMapCamera metadata" in s for s in win.statuses)


# Qt hands every QAction.triggered slot the action's checked bool as first
# positional argument. Before the _checked parameters landed (crash report
# 2026-12-22) the menu load became act_load_snapshot(path=False) ->
# FileNotFoundError 'False', and the menu save embedded fade_seconds=0.0.
def test_menu_triggered_bool_is_not_a_path(tmp_path, monkeypatch):
    started = {}

    class _VP(_StubVP):
        def start_snapshot_overlay(self, meta, video_path, fade_seconds=None,
                                   player_factory=None):
            started.update(png=video_path)
            return True

    png = tmp_path / "snapshot.png"
    snap.save_rgba_png(png, b"\x00" * 4, 1, 1,
                       {"v": 1, "position": [0.0, 0.0, 0.0],
                        "fade_seconds": 3.0})
    (tmp_path / "snapshot.mp4").write_bytes(b"x")   # sibling: no dialog needed
    win = _StubWin(_VP())
    win.act_load_snapshot(False, str(png))          # positional like the menu
    assert started["png"].endswith("snapshot.mp4")
    win2 = _StubWin(_VP())                          # checked bool ALONE: the
    monkeypatch.setattr(QFileDialog, "getOpenFileName",  # real menu signature
                        staticmethod(lambda *a, **k: (str(png), "")))
    win2.act_load_snapshot(False)
    assert started["png"].endswith("snapshot.mp4")
    assert not any("FAILED" in s or "Traceback" in s for s in win.statuses)


def test_no_video_restores_camera_only(tmp_path, monkeypatch):
    """The PNG is a selector: without a clip there is nothing to render, so
    no overlay starts — but the camera still snaps to the captured pose."""
    started = []

    class _VP(_StubVP):
        def start_snapshot_overlay(self, meta, video_path, fade_seconds=None,
                                   player_factory=None):
            started.append(video_path)

    png = tmp_path / "snapshot.png"
    meta = snap.build_meta(_moved_camera())
    meta.update(width=800, height=600, device_pixel_ratio=1.0)
    snap.save_rgba_png(png, b"\x00" * 800 * 600 * 4, 800, 600, meta)
    monkeypatch.setattr(QFileDialog, "getOpenFileName",
                        staticmethod(lambda *a, **k: ("", "")))   # user cancels
    win = _StubWin(_VP())
    win.act_load_snapshot(path=str(png))
    assert started == []
    assert win.viewport.camera.free_zoom is True      # pose WAS restored
    assert any("no video picked" in s for s in win.statuses)


def test_menu_triggered_bool_keeps_default_fade(monkeypatch):
    from PySide6.QtWidgets import QFileDialog
    monkeypatch.setattr(QFileDialog, "getSaveFileName",
                        staticmethod(lambda *a, **k: ("x.png", "")))
    win = _StubWin(_StubVP())
    win.act_snapshot(False)                         # menu signature
    assert win._snap["fade"] == snap.DEFAULT_FADE_SECONDS


def test_replay_close_keeps_fullscreen(tmp_path):
    """2026-12-23: after the video overlay closes the app STAYS in the replay
    fullscreen — _snap_replay_closed only does bookkeeping, never _fs_leave."""
    class _VP(_StubVP):
        def start_snapshot_overlay(self, meta, video_path, fade_seconds=None,
                                   player_factory=None):
            return True

        def overlay_active(self):
            return False

    png = tmp_path / "snapshot.png"
    meta = snap.build_meta(_moved_camera())
    meta.update(width=8, height=4, device_pixel_ratio=1.0)
    snap.save_rgba_png(png, b"\x00" * 8 * 4 * 4, 8, 4, meta)
    (tmp_path / "snapshot.mp4").write_bytes(b"x")

    win = _StubWin(_VP())
    win._fullscreen = False               # windowed: the replay enters F12
    win.act_load_snapshot(path=str(png))
    assert win.entered == 1 and win._snap_fs is True
    win._snap_replay_settle(0)            # the QTimer arm beat, run by hand
    vp = win.viewport
    hook = vp.on_overlay_closed           # armed by _snap_replay_settle
    hook("finished")
    assert win.left == 0                  # never leaves
    assert win._snap_fs is False
    hook("aborted")                       # idempotent, still stays
    assert win.left == 0
