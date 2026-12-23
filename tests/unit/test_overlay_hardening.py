"""Frozen-exe hardening (2026-12-23): arming the video overlay must never
strand the viewport with dead input guards.

The packaged MindMapApp.exe had PySide6.QtMultimedia in the spec's excludes,
so VideoPlayer's lazy in-function import raised ModuleNotFoundError INSIDE
the QTimer slot that arms the replay. `self._overlay` had already been set,
the pump timer had not — the state machine sat in "loading" forever while
overlay_active() swallowed every viewport mouse event: the reported freeze.
These tests pin the three-layer recovery (mixin, window glue, spec) so this
failure mode can neither ship nor regress silently.
"""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import QObject                # noqa: E402,F401

from mindmap.app.video_overlay import SnapshotOverlay            # noqa: E402
from test_snapshot import _StubWin                # noqa: E402
from test_video_overlay import _Rig               # noqa: E402


def _boom_factory(path, parent, on_frame, on_error, on_end):
    raise ModuleNotFoundError("No module named 'PySide6.QtMultimedia'")


def test_start_failure_leaves_no_armed_overlay(qapp):
    """The freeze regression itself: a raising media factory must return False
    with NO overlay attached, input guards inert, camera walk still running."""
    vp = _Rig()
    vp.camera.distance = 300.0
    meta = {"position": [0.0, 200.0, -400.0], "target": [0.0, 0.0, 0.0],
            "fade_seconds": 0.2}
    ok = vp.start_snapshot_overlay(meta, "clip.mp4", player_factory=_boom_factory)
    assert ok is False
    assert vp._overlay is None and not vp.overlay_active()
    assert vp._ov_guard_press(None) is False       # mouse NOT consumed anymore
    assert vp._ov_guard_move() is False and vp._ov_guard_wheel() is False
    assert vp._ov_walk is not None                 # graceful: camera still walks
    assert any("unavailable" in m for m in vp.on_status_msgs)
    vp.stop_overlay()
    assert not vp._ov_timer.isActive()


def test_stop_overlay_before_the_timer_exists(qapp):
    """stop_overlay ran self._ov_timer.stop() unconditionally: with the fixed
    ordering it can be reached after a start failure, before the pump exists."""
    vp = _Rig()
    assert getattr(vp, "_ov_timer", None) is None
    vp._overlay = SnapshotOverlay(vp, {"fade_seconds": 0.2}, "x.mp4")
    vp.stop_overlay()                              # must not raise AttributeError
    assert vp._overlay is None


class _BoomVP(QObject):
    """Viewport whose arming raises — the slot must fall back, not strand F12."""

    def __init__(self):
        super().__init__()
        self.closed = []

    def start_snapshot_overlay(self, meta, video_path, fade_seconds=None,
                               player_factory=None):
        raise RuntimeError("media backend exploded")

    def on_status(self, m):
        pass


def test_replay_settle_survives_a_raising_viewport(tmp_path):
    """Layer 2 (window glue): any exception from start_snapshot_overlay lands
    on the close hook + a visible status instead of an invisible slot
    traceback (console=False hides stderr in the exe)."""
    vp = _BoomVP()
    win = _StubWin(vp)
    win.closed = []
    win._snap_job = {"meta": {"fade_seconds": 1.0}, "video": "v.mp4",
                     "fade": 1.0}
    win._snap_replay_closed = lambda reason="finished": win.closed.append(reason)
    win._snap_replay_settle(0)
    assert win._snap_job is None
    assert win.closed == ["finished"]
    assert any("replay error" in s for s in win.statuses)
    assert any("replay failed" in s for s in win.statuses)


def test_replay_settle_reports_a_false_start(tmp_path):
    """The harden-ed mixin returns False (no exception): same landing, but
    the status line is the viewport's own 'unavailable' one upstream — here
    the window still closes the job cleanly."""
    class _FalseVP(_BoomVP):
        def start_snapshot_overlay(self, *a, **k):
            return False

    win = _StubWin(_FalseVP())
    win.closed = []
    win._snap_job = {"meta": {}, "video": "v.mp4", "fade": 1.0}
    win._snap_replay_closed = lambda reason="finished": win.closed.append(reason)
    win._snap_replay_settle(0)
    assert win.closed == ["finished"]


def _spec_excludes() -> list:
    import ast
    from pathlib import Path
    root = Path(__file__).resolve().parents[2]
    tree = ast.parse((root / "packaging" / "mindmapapp.spec").read_text(
        encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and any(
                getattr(t, "id", "") == "excludes" for t in node.targets):
            return list(ast.literal_eval(node.value))
    return []


def test_spec_keeps_qtmultimedia_bundled():
    """Layer 3 (packaging): the actual root cause — QtMultimedia (and its
    Qt6SpatialAudio DLL dependency) must never sit in the spec's excludes,
    or the exe replays freeze exactly like the mixin tests above defend."""
    ex = _spec_excludes()
    assert "PySide6.QtMultimedia" not in ex, (
        "the snapshot video overlay + game audio import PySide6.QtMultimedia "
        "lazily; excluding it produces an invisible ModuleNotFoundError and "
        "an input-swallowing overlay in the frozen exe (2026-12-23)")
