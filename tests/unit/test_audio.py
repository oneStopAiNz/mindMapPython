"""AudioBus (app/audio.py §6.20) — ambient channel + SFX pool on fake players.

Same injection discipline as the overlay's VideoPlayer: the factories hand out
fakes, so the ramp/pool logic runs headless and no audio device is opened. The
volume ramp is stepped by calling _step() directly (the QTimer needs a live
event loop; tests own the clock by back-dating fade_t0).
"""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest                                     # noqa: E402

from mindmap.app.audio import AudioBus            # noqa: E402


class _Sig:
    def __init__(self):
        self.slots = []

    def connect(self, fn):
        self.slots.append(fn)

    def disconnect(self):
        self.slots.clear()


class FakePlayer:
    def __init__(self, parent=None):
        self.source = None
        self.played = self.stopped = 0
        self.mediaStatusChanged = _Sig()
        self.audio = None
        self.loops = None

    def setAudioOutput(self, a):
        self.audio = a

    def setLoops(self, n):
        self.loops = n

    def setSource(self, url):
        self.source = url

    def play(self):
        self.played += 1

    def stop(self):
        self.stopped += 1


class FakeAudio:
    def __init__(self, parent=None):
        self.volume = None

    def set_volume(self, v):
        self.volume = v


@pytest.fixture
def bus(qapp):
    b = AudioBus(parent=None, muted=False, player_factory=FakePlayer,
                 audio_factory=FakeAudio)
    yield b
    b.stop_all()


@pytest.fixture
def clip(tmp_path):
    f = tmp_path / "forest.ogg"
    f.write_bytes(b"OggS\x00fake")
    return str(f)


# ----------------------------------------------------------------- ambient
def test_ambient_starts_looping_and_fades_in(bus, clip):
    bus.set_ambient(clip, volume=0.5, fade_ms=1000)
    ch = bus._ambient
    assert ch is not None and ch["player"].played == 1
    assert ch["player"].loops is not None        # infinite loop requested
    assert ch["audio"].volume == pytest.approx(0.0)
    import time
    ch["fade_t0"] = time.perf_counter() - 2.0    # way past the 1 s fade
    bus._step()                                   # one tick completes it
    assert ch["vol"] == pytest.approx(0.5)
    assert ch["audio"].volume == pytest.approx(0.5)


def test_ambient_same_request_is_ignored(bus, clip):
    bus.set_ambient(clip, volume=0.5, fade_ms=1000)
    first = bus._ambient["player"]
    bus.set_ambient(clip, volume=0.5, fade_ms=1000)
    assert bus._ambient["player"] is first


def test_ambient_swap_crossfades_and_frees_old(bus, clip, tmp_path):
    other = tmp_path / "cave.ogg"
    other.write_bytes(b"OggS\x00fake2")
    bus.set_ambient(clip, volume=0.4, fade_ms=500)
    old = bus._ambient
    bus.set_ambient(str(other), volume=0.6, fade_ms=500)
    assert bus._fading is old and bus._ambient is not old
    assert old["target"] == 0.0
    import time
    for ch in (old, bus._ambient):
        ch["fade_t0"] = time.perf_counter() - 1.0
        ch["fade_v0"] = ch["vol"]
    bus._step()
    assert old["player"].stopped == 1            # faded out -> released
    assert bus._fading is None
    assert bus._ambient["audio"].volume == pytest.approx(0.6)


def test_ambient_stop_and_missing_files(bus, clip, tmp_path):
    bus.set_ambient(clip, fade_ms=0)
    assert bus._ambient["vol"] == pytest.approx(0.6)
    bus.stop_ambient(fade_ms=0)
    assert bus._ambient is None
    bus.set_ambient(str(tmp_path / "ghost.ogg"))          # missing: log, no-op
    assert bus._ambient is None


def test_muted_bus_creates_nothing(bus, clip):
    bus.muted = True
    bus.set_ambient(clip)
    bus.sfx(clip)
    assert bus._ambient is None and bus._pool == []


# --------------------------------------------------------------------- sfx
def test_sfx_pool_recycles_and_frees_on_end(bus, clip, qapp):
    from PySide6.QtMultimedia import QMediaPlayer
    S = QMediaPlayer.MediaStatus
    bus.sfx(clip)
    bus.sfx(clip)
    assert len(bus._pool) == 2
    assert all(slot["busy"] for slot in bus._pool)
    for slot in bus._pool:                       # deliver EndOfMedia
        for fn in slot["player"].mediaStatusChanged.slots:
            fn(S.EndOfMedia)
    assert all(not slot["busy"] for slot in bus._pool)
    bus.sfx(clip)                                # reuse, not a new voice
    assert len(bus._pool) == 2
    assert bus._pool[0]["audio"].volume == pytest.approx(1.0)


def test_sfx_steals_oldest_voice_when_full(bus, clip):
    for _ in range(4):
        bus.sfx(clip)
    assert len(bus._pool) == 4 and all(s["busy"] for s in bus._pool)
    bus.sfx(clip)                                # pool cap: steal slot 0
    assert len(bus._pool) == 4
    assert bus._pool[0]["player"].played == 2 and bus._pool[0]["player"].stopped == 1


def test_sfx_missing_file_logs(bus, tmp_path):
    logs = []
    bus._log = logs.append
    bus.sfx(str(tmp_path / "gone.wav"))
    assert bus._pool == [] and any("not found" in m for m in logs)
