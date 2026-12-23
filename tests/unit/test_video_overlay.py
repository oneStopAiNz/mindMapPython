"""Snapshot overlay playback machine (app/video_overlay.py) — Qt-core tests.

The snapshot PNG is metadata-only: the fade target is the VIDEO's frame 0, so
the machine starts in "loading" and only dissolves once that frame decodes.
The fade/phase machine and the player wrapper are exercised without a GL
context and without real QtMultimedia objects; the paint hook is covered by
the GUI smokes (tmp/gui_*_video*.py) and the golden harness.
"""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest                                     # noqa: E402
from PySide6.QtCore import QObject                # noqa: E402
from PySide6.QtGui import QImage                  # noqa: E402

from mindmap.app import snapshot as snap          # noqa: E402
from mindmap.app.video_overlay import (OverlayMixin, OverlayState,           # noqa: E402
                                       SnapshotOverlay, VideoPlayer)


class _Frame:
    """Minimal QVideoFrame stand-in: one RGBA image, top-down."""

    def __init__(self, w=4, h=3, argb=0xFF050403):
        self._img = QImage(w, h, QImage.Format.Format_RGBA8888)
        self._img.fill(argb)

    def toImage(self):
        return self._img


def _state(fade_s=1.0):
    st = OverlayState(fade_s)
    st.camera_walked()
    st.first_frame()
    return st


def test_loading_phase_never_fades():
    st = OverlayState(1.0)
    assert st.phase == "loading"
    for _ in range(20):
        assert st.tick(100) in (None, "started")
    assert st.alpha == 0.0 and st.phase == "loading"
    st.first_frame()                     # frame 0 alone is not enough…
    assert st.phase == "loading"
    st.camera_walked()                   # …the camera walk gate must also land
    assert st.phase == "fade_in"


def test_fade_in_reaches_one_then_play_event():
    st = _state(fade_s=1.0)
    assert st.tick(0) == "started"          # first tick announces itself
    st.tick(500)
    assert 0.3 < st.alpha < 0.7             # smoothstep midpoint-ish
    ev = st.tick(500)                       # exactly at 1000 ms -> roll clip
    assert ev == "play" and st.alpha == 1.0 and st.phase == "playing"


def test_media_end_and_fade_out_to_done():
    st = _state()
    for _ in range(12):
        st.tick(100)                        # -> playing
    assert st.phase == "playing"
    st.media_end()
    assert st.phase == "fade_out"
    ev = None
    for _ in range(14):
        ev = st.tick(100)
        if ev == "done":
            break
    assert ev == "done" and st.phase == "done" and st.alpha == 0.0


def test_stop_mid_fade_in_still_completes():
    st = _state(fade_s=2.0)
    st.tick(400)
    st.stop()
    assert st.phase == "fade_out"
    st.media_end()                          # must NOT resurrect a fading overlay
    for _ in range(24):
        st.tick(100)
    assert st.phase == "done"


class _Rig(OverlayMixin, QObject):
    """Real OverlayMixin over a real OrbitCamera + TweenSystem."""

    def __init__(self):
        super().__init__()
        from mindmap.render.camera import OrbitCamera
        from mindmap.render.tween import TweenSystem
        self.camera = OrbitCamera()
        self.tweens = TweenSystem()
        self.on_status_msgs = []

    def on_status(self, m):
        self.on_status_msgs.append(m)

    def update(self):
        pass


def test_walk_azimuth_wrap_recognises_same_orientation():
    """Regression (2026-12-22 'snaps elsewhere then walks'): orbit() accumulates
    azimuth unbounded while meta stores the atan2 principal branch. The same
    physical look must NOT read as a multi-turn move."""
    import math
    vp = _Rig()
    meta = {"position": [0.0, 200.0, -400.0], "target": [0.0, 0.0, 0.0]}
    vp.camera.azimuth = 6.0 * math.pi       # same look as 0 — just wrapped
    done = []
    hit = lambda: done.append(None)         # noqa: E731 — zero-arg callback
    vp.walk_to_pose(meta, on_done=hit)
    assert len(done) == 1 and vp._ov_walk is None     # no spurious sweep
    done.clear()
    vp.camera.azimuth = 0.0
    vp.camera.elevation = 0.5
    vp.walk_to_pose(meta, on_done=hit)                # real delta: shortest arc
    assert vp._ov_walk is not None and not done
    end_az = vp._ov_walk["to"][0]
    assert abs(end_az - vp.camera.azimuth) <= math.pi  # never a full turn
    vp._ov_timer.stop()


def test_walk_glide_is_smooth_and_lands_exactly(qapp):
    """The 100->4 in-splat restore must EASE, never yank: max per-step move
    stays small, distance is monotonic, final pose is exact, gate fires."""
    import math
    vp = _Rig()
    vp.camera.distance = 100.0
    vp.camera.target[:] = [0.0, 0.0, 0.0]
    meta = {"position": [0.0, 200.0, -400.0], "target": [0.0, 0.0, 0.0]}
    # d(meta)=447.2 — use the user's close-in case instead: capture at 4
    import numpy as np
    p = np.array([0.0, 3.0, 4.0])            # ~5 units from origin
    meta = {"position": p.tolist(), "target": [0.0, 0.0, 0.0]}
    done = []
    assert vp.walk_to_pose(meta, on_done=lambda: done.append(1))
    assert vp._ov_walk is not None
    ds = [vp.camera.distance]
    for _ in range(400):
        if vp._ov_walk is None:
            break
        vp._step_walk(16.0)
        ds.append(vp.camera.distance)
    assert done == [1] and vp._ov_walk is None
    assert all(b <= a + 1e-6 for a, b in zip(ds, ds[1:]))      # monotonic in
    assert max(a - b for a, b in zip(ds, ds[1:])) < 15.0       # no yank steps
    assert math.isclose(vp.camera.distance, 5.0, rel_tol=1e-6)
    err = max(abs(a - b) for a, b in zip(vp.camera.position(), p))
    assert err < 1e-6
    vp._ov_timer.stop()


def test_walk_without_overlay_still_animates_and_stops(qapp):
    """No-video snapshot restore: walk_to_pose must run on its own pump and
    the timer must stop when the glide lands (no idle repaint churn)."""
    import numpy as np
    vp = _Rig()
    vp.camera.distance = 300.0
    meta = {"position": [0.0, 20.0, -60.0], "target": [0.0, 0.0, 0.0]}
    done = []
    assert vp.walk_to_pose(meta, on_done=lambda: done.append(1))
    assert vp._ov_timer.isActive()
    for _ in range(200):
        if vp._ov_walk is None:
            break
        vp._step_walk(16.0)
    assert done == [1]
    vp._ov_tick()                         # no overlay, no walk -> timer stops
    assert not vp._ov_timer.isActive()


# ------------------------------------------------------- player wrapper fake
class _Sig:
    def __init__(self):
        self.slots = []

    def connect(self, fn):
        self.slots.append(fn)

    def disconnect(self):
        self.slots.clear()


class _FakePlayer(QObject):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.mediaStatusChanged = _Sig()
        self.errorOccurred = _Sig()
        self.source = None
        self.played = self.stopped = 0
        self.sink = self.audio = None

    def setAudioOutput(self, a):
        self.audio = a

    def setVideoSink(self, s):
        self.sink = s

    def setSource(self, url):
        self.source = url

    def play(self):
        self.played += 1

    def pause(self):
        self.paused = getattr(self, "paused", 0) + 1

    def stop(self):
        self.stopped += 1


class _FakeSink(QObject):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.videoFrameChanged = _Sig()


class _FakeAudio(QObject):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.muted = None

    def setMuted(self, m):
        self.muted = m


def _mk_player(tmp_path):
    frames, errs, ends = [], [], []
    p = VideoPlayer(str(tmp_path / "v.mp4"), None, frames.append, errs.append,
                    lambda: ends.append(1), media_player=_FakePlayer,
                    audio_output=_FakeAudio, video_sink=_FakeSink)
    return p, frames, errs, ends


def test_player_wiring_and_end_of_media(tmp_path):
    p, frames, errs, ends = _mk_player(tmp_path)
    assert p.player.source.toString().endswith("v.mp4")
    p.play()
    assert p.player.played == 1
    from PySide6.QtMultimedia import QMediaPlayer
    for fn in p.player.mediaStatusChanged.slots:      # routed end signal
        fn(QMediaPlayer.MediaStatus.EndOfMedia)
    assert ends == [1]
    p.stop()
    assert p.player.stopped == 1
    for fn in p.player.mediaStatusChanged.slots:      # disconnected by stop()
        fn(QMediaPlayer.MediaStatus.EndOfMedia)
    assert ends == [1]


def test_player_error_routes_to_callback(tmp_path):
    p, frames, errs, ends = _mk_player(tmp_path)
    for fn in p.player.errorOccurred.slots:
        fn(1, "bad stream")
    assert errs == ["bad stream"]


def test_player_primes_frame_zero_on_load(tmp_path):
    """LoadedMedia primes a MUTED play(); the pause comes from the first
    delivered frame's callback (a same-tick play+pause is optimised away by
    the backend — the 2.5 s-stall bug, 2026-12-22). Real play() un-mutes."""
    p, frames, errs, ends = _mk_player(tmp_path)
    from PySide6.QtMultimedia import QMediaPlayer
    for fn in p.player.mediaStatusChanged.slots:
        fn(QMediaPlayer.MediaStatus.LoadedMedia)
    assert p.player.played == 1 and p.audio.muted is True
    assert getattr(p.player, "paused", 0) == 0        # pause waits for frame 0
    for fn in p.sink.videoFrameChanged.slots:         # frame 0 delivered
        fn(_Frame())
    assert p.player.paused == 1 and len(frames) == 1  # paused AND forwarded
    for fn in p.player.mediaStatusChanged.slots:
        fn(QMediaPlayer.MediaStatus.BufferedMedia)    # never re-primes
    assert p.player.played == 1
    p.play()                                          # fade done -> real play
    assert p.audio.muted is False and p.player.played == 2


# ------------------------------------------------------------ overlay fake
class _FakeOverlayPlayer:
    """Stands in for VideoPlayer inside SnapshotOverlay (the factory seam)."""

    def __init__(self, path, parent, on_frame, on_error, on_end):
        self.path = path
        self.on_frame, self.on_error, self.on_end = on_frame, on_error, on_end
        self.played = self.stopped = 0

    def play(self):
        self.played += 1

    def stop(self):
        self.stopped += 1

    def feed(self, frame):
        self.on_frame(frame)

    def fail(self, msg):
        self.on_error(msg)       # VideoPlayer adapts Qt's (code, msg) to this

    def finish(self):
        self.on_end()


# ----------------------------------------------------------- mixin lifecycle
class _StubVP(OverlayMixin, QObject):
    """QObject base so QTimer(self) works; no GL, no paint."""

    def __init__(self):
        super().__init__()
        self.on_status_msgs = []
        self.updates = 0

    def on_status(self, m):
        self.on_status_msgs.append(m)

    def update(self):
        self.updates += 1


@pytest.fixture
def meta():
    return {"v": 1, "position": [0.0, 0.0, 0.0], "fade_seconds": 0.2}


def _mk(meta, tmp_path, qapp, player=None):
    """Start an overlay with an injected fake player; returns (vp, ov, fake)."""
    vp = _StubVP()
    box = {}

    def factory(path, parent, on_frame, on_error, on_end):
        box["p"] = (player or _FakeOverlayPlayer)(path, parent, on_frame,
                                                  on_error, on_end)
        return box["p"]

    started = vp.start_snapshot_overlay(meta, str(tmp_path / "clip.mp4"),
                                        player_factory=factory)
    vp._ov_timer.stop()                    # tests drive ticks by hand
    assert started and vp.overlay_active()
    return vp, vp._overlay, box["p"]


def test_requires_a_video(tmp_path, qapp):
    vp = _StubVP()
    assert vp.start_snapshot_overlay({"fade_seconds": 1.0}, "") is False
    assert not vp.overlay_active()


def test_gate_play_end_to_end(qapp, meta, tmp_path):
    vp, ov, fake = _mk(meta, tmp_path, qapp)
    assert ov.state.phase == "loading" and fake.played == 0
    vp._ov_tick()
    assert ov.state.phase == "loading"     # timer alone never fades
    fake.feed(_Frame())                    # frame 0 decoded -> gate opens
    assert ov.state.phase == "fade_in" and ov._pending is not None
    ov.state._elapsed = 1e9
    vp._ov_tick()                          # fade done -> "play" -> play()
    assert ov.state.phase == "playing" and fake.played == 1
    fake.finish()                          # EndOfMedia -> exit fade
    assert ov.state.phase == "fade_out"
    ov.state._elapsed = 1e9
    vp._ov_tick()
    assert not vp.overlay_active() and vp._overlay is None
    assert fake.stopped == 1               # teardown released the media
    assert any("snapshot pose" in m for m in vp.on_status_msgs)


def test_loading_timeout_fallback(qapp, meta, tmp_path):
    """If frame 0 never arrives (odd stream, slow backend) the fade starts
    anyway after 2.5 s — the overlay can never hang the viewport open."""
    import time
    vp, ov, fake = _mk(meta, tmp_path, qapp)
    vp._ov_attach_ms = time.perf_counter() * 1000.0 - 3000.0
    vp._ov_tick()
    assert ov.state.phase == "fade_in" and fake.played == 0


def test_legacy_zero_fade_floors_to_default(qapp, tmp_path):
    """PNGs captured while the menu-bool bug was live embedded fade_seconds
    0.0 — replay must still dissolve over the documented default (3 s)."""
    vp, ov, fake = _mk({"fade_seconds": 0.0}, tmp_path, qapp)
    assert ov.state.fade_ms == pytest.approx(3000.0)


def test_tick_deltas_are_capped(qapp, meta, tmp_path):
    """A long stall between overlay ticks must not skip the fade forward:
    dt is capped, so alpha advances by at most cap/fade of the ramp."""
    import time
    vp, ov, fake = _mk(meta, tmp_path, qapp)      # meta fade = 0.2 s
    fake.feed(_Frame())                           # gates open -> fade_in
    vp._ov_last_ms = time.perf_counter() * 1000.0 - 10000.0
    vp._ov_tick()                                 # stale gap must count 100 ms
    assert ov.state.phase == "fade_in"
    assert ov.state.alpha < 1.0                   # NOT jumped to the end


def test_embedded_fade_seconds_win(tmp_path, qapp):
    """The metadata's own fade_seconds is authoritative (the replay honours
    what was embedded at capture)."""
    vp, ov, fake = _mk({"fade_seconds": 0.2}, tmp_path, qapp)
    assert ov.state.fade_ms == pytest.approx(200.0)


def test_stop_overlay_is_idempotent(qapp, meta, tmp_path):
    vp, ov, fake = _mk(meta, tmp_path, qapp)
    vp.stop_overlay()
    assert not vp.overlay_active()
    vp.stop_overlay()                      # idempotent
    assert vp.abort_overlay() is False


def test_done_hooks_report_finished_vs_aborted(qapp, meta, tmp_path):
    """2026-12-23: the close hook + on_overlay_event carry the REASON — the
    clip running to its end is "finished" (triggers may fire), everything
    else (Esc/click/error) is "aborted" and must stay silent for triggers."""
    vp, ov, fake = _mk(meta, tmp_path, qapp)
    closed, events = [], []
    vp.on_overlay_closed = lambda reason=None: closed.append(reason)
    vp.on_overlay_event = lambda name, payload: events.append((name, payload))
    fake.feed(_Frame())
    ov.state._elapsed = 1e9
    vp._ov_tick()                          # fade done -> "play"
    vid = str(tmp_path / "clip.mp4")       # started event carries the clip
    assert events == [("overlay.started", {"video": vid})]
    fake.finish()                          # EndOfMedia -> natural exit fade
    ov.state._elapsed = 1e9
    vp._ov_tick()
    assert closed == ["finished"]          # closed event, reason on the hook
    assert events[1] == ("overlay.closed", {"reason": "finished", "video": vid})
    vp2, ov2, fake2 = _mk(meta, tmp_path, qapp)
    closed2 = []
    vp2.on_overlay_closed = lambda reason=None: closed2.append(reason)
    fake2.feed(_Frame())
    ov2.state._elapsed = 1e9
    vp2._ov_tick()                         # -> playing
    assert vp2.abort_overlay() is True     # Esc mid-playback
    ov2.state._elapsed = 1e9
    vp2._ov_tick()                         # exit fade lands
    assert closed2 == ["aborted"]


def test_video_error_fades_the_overlay_away(qapp, meta, tmp_path):
    vp, ov, fake = _mk(meta, tmp_path, qapp)
    fake.feed(_Frame())
    ov.state.phase = "playing"             # pretend the fade completed
    fake.fail("no decoder")
    assert ov.state.phase == "fade_out"    # nothing to hold; dissolve back
    assert any("no decoder" in m for m in vp.on_status_msgs)
    ov.state._elapsed = 1e9
    vp._ov_tick()
    assert not vp.overlay_active()


def test_pending_frame_owns_its_bytes(qapp):
    """Regression (2026-12-22 mid-playback access violation): the pending
    upload buffer must be an independent COPY. A plain view chain into
    QImage.constBits() dangles the moment the slot returns — with
    bytesPerLine == width*4 (always true for RGBA8888) even
    np.ascontiguousarray is a no-op, so the copy must be explicit."""
    import gc
    import numpy as np

    class _VP(_StubVP):
        pass

    vp = _VP()
    ov = SnapshotOverlay(vp, {"fade_seconds": 0.2}, "x.mp4")
    frame = _Frame(w=4, h=3)
    ov._on_frame(frame)
    arr = ov._pending
    assert arr is not None and isinstance(arr, np.ndarray)
    assert arr.shape == (3, 4, 4)
    assert arr.flags.owndata, "pending frame must own its bytes (no aliasing)"
    del frame
    gc.collect()                           # the source QImage is long gone
    assert arr.tobytes()[:4] == b"\x03\x04\x05\xff"


def test_pending_survives_toImage_temporary(qapp):
    """Stronger form: the QImage is produced by a chained expression, so it
    has NO other owner once _on_frame returns; reading _pending after a gc
    must still yield the pixel data (pre-fix this was a use-after-free)."""
    import gc

    class _Chained:
        def toImage(self):
            img = QImage(6, 2, QImage.Format.Format_RGBA8888)
            img.fill(0xFF010203)
            return img

    vp = _StubVP()
    ov = SnapshotOverlay(vp, {"fade_seconds": 0.5}, "x.mp4")
    ov._on_frame(_Chained())
    arr = ov._pending
    gc.collect()
    # fill(0xFF010203) is ARGB; RGBA8888 memory on LE is B,G,R,A
    assert arr.tobytes()[-4:] == b"\x03\x02\x01\xff"
