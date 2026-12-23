"""Ambient + SFX playback for the game-trigger layer (§6.20).

Two channels, deliberately simple (Steam-ready later, spatial audio isn't):

  * ONE ambient slot — a looping track with a timer-ramped volume fade when a
    trigger swaps tracks (``set_ambient(file, volume, fade_ms)``; empty file
    stops, fading out).
  * a small POOL of one-shot SFX players recycled after EndOfMedia; when all
    are busy the oldest is stolen (a game drop is short — better than silence).

Pattern of overlay_session.VideoPlayer: the QMediaPlayer/QAudioOutput
factories are injectable, so unit tests drive the ramp and recycling logic
with fakes and never open a real output device. ``MINDMAP_NO_SOUND=1`` mutes
the whole bus (CI default + a user knob); everything then no-ops silently.

QtMultimedia has no native fade, so a single QTimer steps volumes on a wall
clock: each tick moves the new track up and the outgoing one down toward
their targets within ``fade_ms``. ``_step()`` is public-ish for tests.
"""

from __future__ import annotations

import os
from pathlib import Path

_POOL = 4                 # concurrent one-shot voices
_STEP_MS = 50             # ramp tick


def sound_disabled() -> bool:
    """MINDMAP_NO_SOUND=1/true/yes — tested at bus construction."""
    return os.environ.get("MINDMAP_NO_SOUND", "").strip().lower() \
        in ("1", "true", "yes")


class AudioBus:
    """Parented to the MainWindow (Qt ownership); no GL, no viewport refs.
    The trigger engine calls set_ambient()/sfx(); scene reloads stop_ambient().
    ``muted=None`` reads the env; pass True/False explicitly in tests."""

    def __init__(self, parent=None, muted=None, player_factory=None,
                 audio_factory=None, log=None):
        self._parent = parent
        self.muted = sound_disabled() if muted is None else bool(muted)
        self._player_factory = player_factory
        self._audio_factory = audio_factory
        self._log = log or (lambda m: None)
        self._ambient = None        # {"file","player","audio","vol","target"}
        self._fading = None         # outgoing ambient during a crossfade
        self._pool = []             # [{"player","audio","busy","tick"}]
        self._timer = None
        try:
            from PySide6.QtCore import QTimer
            self._timer = QTimer(parent if parent is not None else None)
            self._timer.setInterval(_STEP_MS)
            self._timer.timeout.connect(self._step)
        except Exception as ex:      # headless import oddities: ramp degrades
            self._log(f"audio ramp timer unavailable: {ex}")
            self._timer = None

    # ------------------------------------------------------------- factories
    def _mk_player(self):
        if self._player_factory is not None:
            return self._player_factory(self._parent)
        from PySide6.QtMultimedia import QMediaPlayer
        return QMediaPlayer(self._parent)

    def _mk_audio(self):
        if self._audio_factory is not None:
            return self._audio_factory(self._parent)
        from PySide6.QtMultimedia import QAudioOutput
        return QAudioOutput(self._parent)

    def _new_channel(self, path: str, volume: float, loop: bool):
        p = self._mk_player()
        a = self._mk_audio()
        p.setAudioOutput(a)
        if loop:
            try:
                from PySide6.QtMultimedia import QMediaPlayer
                p.setLoops(QMediaPlayer.Loops.Infinite)
            except Exception:
                pass                 # fakes without setLoops still ramp in tests
        from PySide6.QtCore import QUrl
        p.setSource(QUrl.fromLocalFile(str(path)))
        ch = {"file": str(path), "player": p, "audio": a,
              "vol": 0.0, "target": float(volume)}
        a.set_volume(0.0)
        p.play()
        return ch

    # ---------------------------------------------------------------- ambient
    def set_ambient(self, file, volume: float = 0.6, fade_ms: float = 1200.0):
        """Start (or crossfade to) a looping ambience; file='' stops it.
        Re-requesting the same track+volume is ignored."""
        if self.muted:
            return
        if not file:
            self.stop_ambient()
            return
        path = Path(file)
        if not path.is_file():
            self._log(f"ambient file not found: {file}")
            return
        cur = self._ambient
        if cur is not None and cur["file"] == str(path) \
                and abs(cur["target"] - float(volume)) < 1e-6 and \
                self._fading is None:
            return
        prev = self._ambient
        ch = self._new_channel(path, volume, loop=True)
        if fade_ms > 0:
            self._ambient = ch
            self._fading = prev            # old track ramps to zero and frees
            if prev is not None:
                prev["target"] = 0.0
                prev["fade_ms"] = float(fade_ms)
            ch["fade_ms"] = float(fade_ms)  # new track ramps up from silence
        else:                               # no fade: instant swap
            self._release(prev)
            self._ambient = ch
            ch["vol"] = float(volume)
            ch["audio"].set_volume(float(volume))
        self._start_timer()

    def stop_ambient(self, fade_ms: float = 800.0):
        if self._ambient is None:
            return
        if self.muted or not fade_ms:
            self._release(self._ambient)
            self._ambient = None
            self._check_timer()
            return
        self._ambient["target"] = 0.0
        self._ambient["fade_ms"] = float(fade_ms)
        self._start_timer()

    # ------------------------------------------------------------------- sfx
    def sfx(self, file, volume: float = 1.0):
        """One-shot; fire-and-forget. Missing files log and no-op."""
        if self.muted or not file:
            return
        path = Path(file)
        if not path.is_file():
            self._log(f"sfx file not found: {file}")
            return
        from PySide6.QtCore import QUrl
        for slot in self._pool:
            if not slot["busy"]:
                slot["busy"] = True
                slot["player"].setSource(QUrl.fromLocalFile(str(path)))
                slot["audio"].set_volume(max(0.0, min(1.0, float(volume))))
                slot["player"].play()
                return
        if len(self._pool) < _POOL:
            p = self._mk_player()
            a = self._mk_audio()
            p.setAudioOutput(a)
            p.setSource(QUrl.fromLocalFile(str(path)))
            a.set_volume(max(0.0, min(1.0, float(volume))))
            slot = {"player": p, "audio": a, "busy": True}
            self._pool.append(slot)
            p.play()
            self._watch_end(p, slot)
            return
        # all voices busy: steal the oldest (short drops overlap invisibly)
        slot = self._pool[0]
        slot["player"].stop()
        slot["player"].setSource(QUrl.fromLocalFile(str(path)))
        slot["audio"].set_volume(max(0.0, min(1.0, float(volume))))
        slot["player"].play()

    @staticmethod
    def _watch_end(player, slot):
        from PySide6.QtMultimedia import QMediaPlayer
        S = QMediaPlayer.MediaStatus

        def _st(status):
            if status == S.EndOfMedia or status == S.StoppedMedia:
                slot["busy"] = False
        try:
            player.mediaStatusChanged.connect(_st)
        except Exception:
            pass                     # fakes without the signal: stay busy=auto-idle

    # ------------------------------------------------------------------ ramp
    def _start_timer(self):
        if self._timer is not None:
            self._timer.start()

    def _check_timer(self):
        if self._timer is not None and self._ambient is None \
                and self._fading is None:
            self._timer.stop()

    def _release(self, ch):
        if ch is None:
            return
        try:
            ch["player"].stop()
        except Exception:
            pass

    def _step(self):
        """One ramp tick: each channel volume moves toward its target over the
        channel's own fade_ms. Tests call this with the real clock by
        back-dating 'fade_t0' or drive it directly with dt_ms."""
        import time
        now = time.perf_counter()
        for ch in (self._ambient, self._fading):
            if ch is None:
                continue
            fade = max(1.0, float(ch.get("fade_ms", 1200.0))) / 1000.0
            t0 = ch.get("fade_t0")
            if t0 is None:
                ch["fade_t0"] = now
                continue
            k = min(1.0, (now - t0) / fade)
            v0 = ch.get("fade_v0")
            if v0 is None:
                ch["fade_v0"] = ch["vol"]
                v0 = ch["vol"]
            ch["vol"] = v0 + (ch["target"] - v0) * k
            try:
                ch["audio"].set_volume(max(0.0, min(1.0, ch["vol"])))
            except Exception:
                pass
        if self._fading is not None and self._fading["vol"] <= 0.001 \
                and self._fading.get("fade_t0") is not None:
            self._release(self._fading)
            self._fading = None
        if self._ambient is not None and self._ambient["target"] <= 0.0 \
                and self._ambient["vol"] <= 0.001:
            self._release(self._ambient)
            self._ambient = None
        self._check_timer()

    def stop_all(self):
        """Window close / scene reload hard-stop."""
        self._release(self._ambient)
        self._ambient = None
        self._release(self._fading)
        self._fading = None
        for slot in self._pool:
            self._release(slot)
            slot["busy"] = False
        self._check_timer()
