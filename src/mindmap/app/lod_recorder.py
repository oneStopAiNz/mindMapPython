"""LOD capture track: the camera path + telemetry the OSD records while the
`\\` panel is open, and plays back later (`.` key).

The evidence model: every paint (throttled to REC_SAMPLE_HZ) the viewport
mints a snapshot (app/lod_osd_text.snap_from_viewport) and pairs it with the
orbit camera pose and eye position, time-stamped in ms since record start.
Consecutive distinct flag strings are logged as ``flag_events`` — a timeline
of "at +12.4s the pipeline went over-budget", which is the diagnosis-slice of
the capture. Toggling the OSD off AUTO-SAVES the whole thing to
``lodRecordings/lodcap_<utc>_<scene>.json`` (folder beside the repo root /
exe; ``MINDMAP_LOD_REC_DIR`` overrides) so nothing is lost to a crash.

Playback (LodOsdMixin in app/viewport_lod_osd.py) drives the camera from
``camera_at`` between samples and re-renders the panel through the SAME
lines_for_snap formatter, so the numbers shown are the recorded ones.

Qt-free and numpy-only by design — unit-testable without a window.
"""

from __future__ import annotations

import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

REC_SAMPLE_HZ = 30         # camera+telemetry sample cap (paints come faster)
REC_CAP_SAMPLES = 20000    # ~11 min at 30 Hz; then the track stops appending
KIND = "mindmap.lod-capture"
VERSION = 1


def _now_ms() -> float:
    return time.monotonic() * 1000.0


def recordings_dir() -> Path:
    """lodRecordings/ beside the repo root (dev) or the exe (frozen) — same
    rule as config._default_path. Tests/CI point MINDMAP_LOD_REC_DIR elsewhere."""
    env = os.environ.get("MINDMAP_LOD_REC_DIR") if "os" in globals() else None
    if env:
        return Path(env)
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent / "lodRecordings"
    return Path(__file__).resolve().parents[3] / "lodRecordings"


def stamp_name(scene: str) -> str:
    ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    safe = "".join(ch if ch.isalnum() or ch in "-_" else "_" for ch in (scene or "boot"))
    return f"lodcap_{ts}_{safe[:40]}.json"


class LodTrack:
    """One recording: samples [{t, frame, cam[6], eye[3], snap}], flag-event
    timeline, and the meta block. ``take`` enforces the rate cap and the size
    cap; ``camera_at``/``sample_at`` serve playback."""

    def __init__(self, meta=None):
        self.meta = dict(meta or {})
        self.samples = []
        self.flag_events = []
        self.truncated = False
        self._t0 = None
        self._last_flags = None

    # ------------------------------------------------------------- recording
    def take(self, snap, cam, eye, frame, flags, t_ms=None) -> bool:
        """Append one sample; False when skipped (cap reached). ``flags`` is
        the joined flag string ('' when none) for the event timeline."""
        if len(self.samples) >= REC_CAP_SAMPLES:
            self.truncated = True
            return False
        now = _now_ms() if t_ms is None else float(t_ms)
        if self._t0 is None:
            self._t0 = now
        t = now - self._t0
        flags = flags or ""
        if flags != self._last_flags:
            self.flag_events.append({"t": int(round(t)), "flags": flags})
            self._last_flags = flags
        self.samples.append({
            "t": int(round(t)), "frame": int(frame),
            "cam": [float(v) for v in cam], "eye": [float(v) for v in eye],
            "snap": snap})
        return True

    def duration_ms(self) -> int:
        return int(self.samples[-1]["t"]) if self.samples else 0

    # ------------------------------------------------------------- playback
    def camera_at(self, t_ms: float) -> list:
        """Orbit pose [az, el, d, tx, ty, tz] linearly interpolated between
        neighbouring samples (clamped at the ends). Sample cadence is ~33 ms,
        so playback is smoother than the recording itself."""
        s = self.samples
        if not s:
            return [0.0, 0.0, 300.0, 0.0, 0.0, 0.0]
        if t_ms <= s[0]["t"]:
            return list(s[0]["cam"])
        if t_ms >= s[-1]["t"]:
            return list(s[-1]["cam"])
        lo, hi = 0, len(s) - 1
        while hi - lo > 1:
            mid = (lo + hi) // 2
            if s[mid]["t"] <= t_ms:
                lo = mid
            else:
                hi = mid
        a, b = s[lo], s[hi]
        span = max(1, b["t"] - a["t"])
        k = (t_ms - a["t"]) / span
        return [a["cam"][i] + (b["cam"][i] - a["cam"][i]) * k for i in range(6)]

    def sample_index(self, t_ms: float) -> int:
        """Index of the last sample at or before t_ms (panel source)."""
        s = self.samples
        if not s:
            return 0
        lo, hi = 0, len(s) - 1
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if s[mid]["t"] <= t_ms:
                lo = mid
            else:
                hi = mid - 1
        return lo

    def eyes(self) -> list:
        return [smp["eye"] for smp in self.samples]

    # ------------------------------------------------------------- storage
    def to_dict(self) -> dict:
        meta = dict(self.meta)
        meta.update(kind=KIND, version=VERSION, samples=len(self.samples),
                    truncated=bool(self.truncated),
                    duration_ms=self.duration_ms())
        return {"meta": meta, "flag_events": self.flag_events,
                "track": self.samples}

    def save(self, path: Path | None = None) -> Path:
        d = recordings_dir()
        d.mkdir(parents=True, exist_ok=True)
        p = Path(path) if path else d / stamp_name(str(self.meta.get("scene", "")))
        p.write_text(json.dumps(self.to_dict(), separators=(",", ":")),
                     encoding="utf-8")
        return p

    @classmethod
    def from_dict(cls, doc: dict) -> "LodTrack":
        if doc.get("meta", {}).get("kind") != KIND:
            raise ValueError(f"not a {KIND} capture")
        tr = cls(meta=doc.get("meta", {}))
        tr.samples = doc.get("track", [])
        tr.flag_events = doc.get("flag_events", [])
        tr.truncated = bool(tr.meta.get("truncated"))
        return tr

    @classmethod
    def load(cls, path) -> "LodTrack":
        return cls.from_dict(json.loads(Path(path).read_text(encoding="utf-8")))

    @classmethod
    def latest(cls, directory: Path | None = None) -> "LodTrack | None":
        d = Path(directory) if directory else recordings_dir()
        if not d.is_dir():
            return None
        files = sorted(d.glob("lodcap_*.json"), key=lambda p: p.stat().st_mtime)
        for p in reversed(files):
            try:
                return cls.load(p)
            except (OSError, ValueError):
                continue               # a half-written newest file: fall back
        return None


def load_capture(arg) -> LodTrack:
    """Resolve a ``--play-lod`` value into a track: a lodcap JSON path, or a
    folder whose newest readable capture is used. Raises FileNotFoundError /
    ValueError (bad JSON, wrong kind) like LodTrack.load — the CLI reports it."""
    p = Path(arg)
    if p.is_dir():
        tr = LodTrack.latest(p)
        if tr is None:
            raise FileNotFoundError(f"no readable lodcap_*.json in {p}")
        return tr
    if not p.exists():
        raise FileNotFoundError(p)
    return LodTrack.load(p)
