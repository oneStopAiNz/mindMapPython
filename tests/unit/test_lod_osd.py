"""LOD budget OSD (`\\` key, app/viewport_lod_osd.py): text panel, budget
math, disappearance flags, config font size, and the D24 paint discipline.
Headless Qt. Field guide for the whole panel: docs/lodDiagnostics.md."""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import json                                          # noqa: E402
import numpy as np                                   # noqa: E402
import pytest                                        # noqa: E402
import time as _time                                 # noqa: E402
from PySide6.QtCore import QObject                   # noqa: E402

from mindmap import config as cfgmod                 # noqa: E402
from mindmap.app.lod_osd_text import snap_from_viewport   # noqa: E402
from mindmap.app.lod_recorder import LodTrack        # noqa: E402
from mindmap.app.viewport_lod_osd import (BUDGET_FLOOR, LodOsdMixin,  # noqa: E402
                                          OSD_FONT_PX, _fmt_n, osd_image)


class _Cam:
    """OrbitCamera surface the recorder reads."""

    def __init__(self):
        self.azimuth, self.elevation, self.distance = 0.0, 0.3, 300.0
        self.target = [0.0, 0.0, 0.0]

    def position(self):
        import math
        ce = math.cos(self.elevation)
        return [self.target[0] + self.distance * ce * math.sin(self.azimuth),
                self.target[1] + self.distance * math.sin(self.elevation),
                self.target[2] + self.distance * ce * math.cos(self.azimuth)]


class _St:
    """Stand-in for viewport_splat_bundle._Bundle state (the fields the OSD
    reads; counts is (blocks, levels) splat counts, -1 = no slice)."""

    def __init__(self, key, counts, drawn, visible=None, prev=None, chunks=None,
                 futures=None, failed=None, prefetch=None, blend=None,
                 cpu_bytes=None, ramp_q=0.5, over=False, budget=0, error=None,
                 summary="ok"):
        self.key = key
        self.counts = np.array(counts, np.int64)
        self.total = self.counts.shape[0]
        self.level = self.counts.shape[1] - 1
        self.drawn = np.array(drawn, np.int64)
        self.visible = (None if visible is None
                        else np.array(visible, bool))
        self.prev = None if prev is None else np.array(prev, np.int64)
        self.chunks = chunks if chunks is not None else {}
        self.futures = futures if futures is not None else {}
        self.failed = failed if failed is not None else set()
        self.prefetch = prefetch if prefetch is not None else {}
        self.blend = blend if blend is not None else {}
        self.blend_prefetch = {}
        self.fade = {}
        self.cpu_bytes = cpu_bytes if cpu_bytes is not None else {}
        self.ramp_q = ramp_q
        self.over_budget = over
        self.budget = budget
        self.error = error
        self.summary = summary
        self.switch_total = 0

    def complete(self):
        return self.error is None and self.summary is not None

    def progress(self):
        return 1.0 if self.complete() else 0.5


class _Host(LodOsdMixin, QObject):
    """Minimum viewport surface the OSD reads (no GL, no paint history)."""

    def __init__(self, bundles=None, stats=None, scale=1.0, nodes=None):
        super().__init__()
        self._splat_bundles = bundles or {}
        self.asset_stats = stats if stats is not None else {}
        self.asset_nodes = nodes or []
        self.splat_lod_budget = 6_000_000
        self._splat_budget_scale = scale
        self.splat_lod_max_level = None
        self.splat_detail_mode = "adaptive60"
        self.splat_min_px = 0.85
        self.splat_lod_cpu_bytes = 2 * 1024 ** 3
        self.splat_atlas = "off"
        self._splat_queue = []
        self._splat_decoders = {}
        self._frame_no = 42
        self.updates = 0
        self._lod_osd_font_cache = OSD_FONT_PX   # pin: no repo-config reads
        self.camera = _Cam()
        self.statuses = []
        self._lod_rec = None
        self._lod_rec_last = None
        self._lod_play = None

    def update(self):
        self.updates += 1

    def on_status(self, msg):
        self.statuses.append(msg)

    def width(self):
        return 800

    def height(self):
        return 600


def _one_bundle():
    """4 blocks x 3 levels; blocks 0-1 visible, drawn L1/L2 -> 4000+2000 splats."""
    counts = [[8000, 4000, 2000], [8000, 4000, 2000],
              [4000, 2000, 500], [4000, 2000, 500]]
    st = _St("assets/splats/scene/lod-meta.json", counts,
             drawn=[1, 2, 0, 0], visible=[True, True, False, False],
             prev=[1, 1, -1, -1],
             chunks={(0, 1): {"sha": "a"}, (1, 2): {"sha": "b"},
                     (1, 1): {"sha": "c"}},
             cpu_bytes={(0, 1): 1024, (1, 2): 512, (1, 1): 2048})
    return st


# ------------------------------------------------------------------ numbers
def test_budget_lines_show_effective_budget_and_consumption():
    st = _one_bundle()
    h = _Host(bundles={"b": st}, scale=0.5)          # eff = 3.00M
    text = h.lod_osd_text()
    assert "budget cfg 6.00M x gov 0.50 -> eff 3.00M" in text
    assert "drawn 6k = 0% of eff  want 8k" in text
    assert "TOTAL drawn 6k / eff 3.00M = 0% of the ramp budget" in text
    assert "[scene]" in text                        # short bundle label
    assert "want L [0 2 0]" in text and "drawn L [0 1 1]" in text


def test_floor_clamps_tiny_governor_scale():
    h = _Host(scale=0.001)                          # 6M x 0.001 = 6k < 100k
    assert f"-> eff {_fmt_n(BUDGET_FLOOR)}" in h.lod_osd_text()


def test_over_budget_and_failed_records_raise_flags():
    counts = [[8000, 4000, 2000], [8000, 4000, 2000]]
    st = _St("x/lod-meta.json", counts, drawn=[2, 2], visible=[True, True],
             prev=[0, 0],
             chunks={(0, 2): {"sha": "a"}, (1, 2): {"sha": "b"}},
             failed={(0, 0), (0, 1)}, over=True)
    h = _Host(bundles={"x": st})
    text = h.lod_osd_text()
    assert "failed 2" in text
    assert "over-budget" in text and "decode-failed:2" in text
    assert "flags: none" not in text


def test_wanted_record_nobody_queues_is_stuck():
    counts = [[8000, 4000], [8000, 4000]]
    st = _St("y/lod-meta.json", counts, drawn=[1, 1], visible=[True, True],
             prev=[0, 1], chunks={(1, 1): {"sha": "b"}, (0, 1): {"sha": "a"}})
    h = _Host(bundles={"y": st})
    text = h.lod_osd_text()
    # (0, 0) is wanted, never placed, never queued, not failed -> stranded
    assert "stuck 1" in text and "stuck:1" in text


def test_hidden_and_error_nodes_are_flagged():
    nodes = [{"kind": "splat", "visible": False, "state": "ready"},
             {"kind": "splat", "visible": True, "state": "error"}]
    h = _Host(nodes=nodes)
    text = h.lod_osd_text()
    assert "hidden 1" in text and "error 1" in text
    assert "hidden-node" in text and "node-error" in text


def test_plain_splat_scene_reports_no_bundles():
    h = _Host(stats={"splat_kept": 1_200_000})
    text = h.lod_osd_text()
    assert "no LOD bundles open" in text


# --------------------------------------------------------------------- bake
def test_osd_image_bakes_rgba_panel(qapp):
    img = osd_image([("LOD OSD", "head"), ("budget 6.00M", "warn")], dpr=1.0)
    assert img.dtype == np.uint8 and img.ndim == 3 and img.shape[2] == 4
    assert img.shape[0] >= 2 * 16 and img.shape[1] >= 40
    assert int(img[..., 3].max()) > 200             # text pixels opaque
    assert int(img[0, 0, 3]) >= 150                 # background is translucent-dark


def test_osd_image_scales_with_font_px(qapp):
    """config splat.osd_font_px flows straight into the bake."""
    small = osd_image([("LOD OSD  budget 6.00M", "head")], dpr=1.0, font_px=8)
    big = osd_image([("LOD OSD  budget 6.00M", "head")], dpr=1.0, font_px=24)
    assert big.shape[0] > small.shape[0] and big.shape[1] > small.shape[1]


def test_font_size_change_rebakes(qapp):
    h = _Host(bundles={"b": _one_bundle()})
    h._lod_osd_refresh()
    small = h._lod_osd_img
    h._lod_osd_font_cache = 26                      # config + restart effect
    h._lod_osd_refresh()
    big = h._lod_osd_img
    assert big is not small and big.shape[0] > small.shape[0]


# ------------------------------------------------------------------ config
def _write_cfg(tmp_path, body):
    p = tmp_path / "mindmap.json"
    p.write_text(json.dumps(body), encoding="utf-8")
    return p


def test_osd_font_px_config_default_and_validation(tmp_path):
    absent = cfgmod.load_config(tmp_path / "absent.json")
    assert cfgmod.splat_osd_font_px(absent) == OSD_FONT_PX == 13
    cfg = cfgmod.load_config(_write_cfg(tmp_path, {"splat": {"osd_font_px": 22}}))
    assert cfgmod.splat_osd_font_px(cfg) == 22
    for bad in (5, 49, "13", 13.5, True, None):
        bad_cfg = cfgmod.load_config(_write_cfg(tmp_path,
                                                {"splat": {"osd_font_px": bad}}))
        with pytest.raises(ValueError, match="osd_font_px"):
            cfgmod.splat_osd_font_px(bad_cfg)


def test_shipped_osd_font_config_is_valid():
    px = cfgmod.splat_osd_font_px(cfgmod.load_config(cfgmod.DEFAULT_PATH))
    assert cfgmod.OSD_FONT_PX_RANGE[0] <= px <= cfgmod.OSD_FONT_PX_RANGE[1]


def test_broken_font_config_falls_back(qapp, monkeypatch):
    """A typo must degrade to the default size, not kill the OSD or the app."""
    import mindmap.app.viewport_lod_osd as mod
    h = _Host()
    h._lod_osd_font_cache = None
    monkeypatch.setattr(mod, "splat_osd_font_px",
                        lambda cfg=None: (_ for _ in ()).throw(ValueError(
                            "splat.osd_font_px must be an integer from 6 to 48")))
    assert h._lod_osd_font_px() == OSD_FONT_PX
    assert h._lod_osd_font_cache == OSD_FONT_PX


def test_refresh_only_rebakes_on_change(qapp):
    h = _Host(bundles={"b": _one_bundle()})
    h._lod_osd_refresh()
    first = h._lod_osd_img
    assert first is not None and h._lod_osd_dirty
    h._lod_osd_refresh()                            # same text, same dpr
    assert h._lod_osd_img is first                  # no re-bake
    h._splat_budget_scale = 0.75                    # budget line changes
    h._lod_osd_refresh()
    assert h._lod_osd_img is not first and h._lod_osd_dirty


# ------------------------------------------------------------------- paint
class _Rec:
    """Records every attribute call — touching it means GL work happened."""

    def __init__(self, log, name="gl"):
        self.log, self.name = log, name

    def __getattr__(self, item):
        def call(*a, **k):
            self.log.append(f"{self.name}.{item}")
            return _Rec(self.log, f"{self.name}.{item}")
        return call

    def __getitem__(self, item):
        self.log.append(f"{self.name}[{item}]")
        return _Rec(self.log, f"{self.name}[{item}]")


def test_paint_is_silent_when_off():
    h = _Host()
    log = []
    h._paint_lod_osd(_Rec(log), 800, 600)
    assert log == [] and h.lod_osd_on is False


def test_toggle_bakes_text_but_touches_no_gl(qapp):
    """D24: the toggle runs from a key handler — GL objects may not be made."""
    h = _Host(bundles={"b": _one_bundle()})
    log = []
    h.ctx = _Rec(log)
    assert h.toggle_lod_osd() is True
    assert h._lod_osd_img is not None and h._lod_osd_dirty
    assert log == []
    assert h._lod_osd_tmr.isActive()
    h._paint_lod_osd(_Rec(log), 800, 600)           # GL objects born in paint
    assert "gl.program" in log and any(c.endswith("texture") for c in log)
    assert any(c.endswith("render") for c in log)
    assert not h._lod_osd_dirty                     # uploaded this paint
    assert h.toggle_lod_osd() is False              # off: timer stops
    assert not h._lod_osd_tmr.isActive()
    log.clear()
    h._paint_lod_osd(_Rec(log), 800, 600)
    assert log == []


def test_paint_error_disables_the_osd_instead_of_crashing(qapp):
    class _Boom:
        def program(self, *a, **k):
            raise RuntimeError("shader exploded")

    h = _Host()
    h.lod_osd_on = True
    h._lod_osd_refresh()
    h._paint_lod_osd(_Boom(), 800, 600)             # must NOT raise
    assert h.lod_osd_on is False

# ---------------------------------------------------------------- recording
def _track():
    """3 samples 1s apart; distance grows 300 -> 302 along a fake orbit."""
    h = _Host(bundles={"b": _one_bundle()})
    snap = snap_from_viewport(h)
    tr = LodTrack(meta={"scene": "unit"})
    for i in range(3):
        tr.take(snap, [i * 0.1, 0.3, 300.0 + i, 0.0, 0.0, 0.0],
                [float(i), 1.0, 2.0], frame=i, flags="stuck:1" if i else "",
                t_ms=i * 1000.0)
    return tr


def test_osd_toggle_records_and_auto_saves(tmp_path, monkeypatch, qapp):
    monkeypatch.setenv("MINDMAP_LOD_REC_DIR", str(tmp_path))
    h = _Host(bundles={"b": _one_bundle()})
    h.toggle_lod_osd()                              # \\ on -> recording armed
    assert h._lod_rec is not None
    for _ in range(2):
        h._lod_rec_clock = _time.monotonic() - 1.0  # bypass the 30 Hz gate
        h._lod_rec_sample()
        h.camera.distance += 1.0
    assert len(h._lod_rec.samples) == 2
    assert h._lod_rec.samples[0]["cam"][2] == 300.0    # live camera pose...
    assert h._lod_rec.samples[1]["cam"][2] == 301.0    # ...follows the orbit
    assert h._lod_rec.samples[0]["snap"]["eff"] == 6_000_000
    h.toggle_lod_osd()                              # \\ off -> auto-save
    files = list(tmp_path.glob("lodcap_*.json"))
    assert len(files) == 1
    doc = json.loads(files[0].read_text(encoding="utf-8"))
    assert doc["meta"]["kind"] == "mindmap.lod-capture"
    assert len(doc["track"]) == 2
    assert doc["flag_events"][0]["flags"] == ""       # first sample event
    assert any("LOD capture saved" in m for m in h.statuses)
    assert h._lod_rec_last is not None                # kept for instant replay


def test_recorder_never_runs_without_an_armed_track():
    h = _Host()
    h._lod_rec_sample()                             # no track -> no-op
    h._lod_rec = LodTrack()
    h._lod_play = {"tr": _track(), "t": 0.0, "paused": True, "last_i": 0}
    n = len(h._lod_rec.samples)
    h._lod_rec_clock = _time.monotonic() - 1.0
    h._lod_rec_sample()                             # playing -> never records
    assert len(h._lod_rec.samples) == n


def test_sample_throttle_one_per_tick():
    h = _Host(bundles={"b": _one_bundle()})
    h._lod_rec = LodTrack()
    h._lod_rec_clock = _time.monotonic() - 1.0
    h._lod_rec_sample()
    h._lod_rec_sample()                             # same tick -> throttled
    assert len(h._lod_rec.samples) == 1


# ---------------------------------------------------------------- playback
def test_playback_walks_camera_and_renders_recorded_panel(qapp):
    h = _Host(bundles={"b": _one_bundle()})
    h._lod_rec_last = _track()
    assert h.toggle_lod_playback() is True
    play = h._lod_play
    assert play is not None and h._lod_play_tmr.isActive()
    text = h.lod_osd_text()
    assert "PLAYBACK 1/3" in text and "wheel scrub" in text
    h._lod_play_clock = _time.monotonic() - 0.5     # one capped tick = 100 ms
    h._lod_play_tick()
    assert play["t"] == 100.0                       # dt is capped (no skips)
    for _ in range(6):                              # ~6 more capped ticks
        h._lod_play_clock = _time.monotonic() - 0.09
        h._lod_play_tick()
    assert play["t"] >= 500.0
    assert 300.4 <= h.camera.distance <= 301.6      # interpolated along track
    assert h.toggle_lod_playback() is True and play["paused"]   # '.' pauses
    assert h.toggle_lod_playback() is True and not play["paused"]  # resumes
    # capped dt: a stalled event loop never fast-forwards the replay
    h._lod_play_clock = _time.monotonic() - 5.0
    t_before = play["t"]
    h._lod_play_tick()
    assert play["t"] - t_before <= 100.0


def test_scrub_and_step_drive_the_pose(qapp):
    h = _Host(bundles={"b": _one_bundle()})
    h._lod_rec_last = _track()
    h.toggle_lod_playback()
    assert h._lod_play_scrub(1) is True             # wheel forward one notch
    assert h._lod_play["t"] == 1000.0 and h._lod_play["paused"]
    assert h.camera.distance == 301.0               # pose follows the playhead
    assert "t +1.0s" in h.lod_osd_text()
    assert h.lod_playback_step() is True            # ',' steps back
    assert h._lod_play["t"] == 0.0
    assert h._lod_play_scrub(-1) is True            # clamped at the start
    assert h._lod_play["t"] == 0.0


def test_osd_off_ends_playback_and_restores_camera(qapp):
    h = _Host(bundles={"b": _one_bundle()})
    before = (h.camera.azimuth, h.camera.elevation, h.camera.distance)
    h._lod_rec_last = _track()
    h.lod_osd_on = True
    h.toggle_lod_playback()
    h._lod_play_scrub(1)
    assert h.camera.distance != before[2]
    h.toggle_lod_osd()                              # \\ off: ends + restores
    assert h._lod_play is None
    assert (h.camera.azimuth, h.camera.elevation, h.camera.distance) == before
    assert not h._lod_play_tmr.isActive()
    assert any("restored" in m for m in h.statuses)


def test_playback_without_any_capture(monkeypatch, tmp_path, qapp):
    monkeypatch.setenv("MINDMAP_LOD_REC_DIR", str(tmp_path))
    h = _Host()
    assert h.toggle_lod_playback() is False
    assert any("no LOD capture" in m for m in h.statuses)
    assert h._lod_play is None


# ------------------------------------------------------------- world path
def test_path_paint_needs_playback_and_uses_only_paint_gl():
    h = _Host(bundles={"b": _one_bundle()})
    log = []
    h.ctx = _Rec(log)
    h._paint_lod_path(np.eye(4, dtype="f4"))        # no playback -> silent
    assert log == []
    h._lod_rec_last = _track()
    h._lod_play = {"tr": h._lod_rec_last, "t": 500.0, "paused": True,
                   "last_i": 0, "restore": [0, 0, 0, 0, 0, 0]}
    h._paint_lod_path(np.eye(4, dtype="f4"))        # builds + draws lines
    assert any(c.endswith("program") for c in log)
    assert any(c.endswith("buffer") for c in log)
    assert any(c.endswith("render") for c in log)
    assert any(c.endswith("release") for c in log)   # cleaned up same paint


# ------------------------------------------------------------------- track
def test_track_flag_events_and_sample_cap(monkeypatch):
    import mindmap.app.lod_recorder as lr
    monkeypatch.setattr(lr, "REC_CAP_SAMPLES", 2)
    tr = lr.LodTrack()
    assert tr.take({"frame": 1}, [0] * 6, [0, 0, 0], 1, "over-budget", t_ms=0)
    assert tr.take({"frame": 2}, [0] * 6, [0, 0, 0], 2, "over-budget", t_ms=10)
    assert tr.take({"frame": 3}, [0] * 6, [0, 0, 0], 3, "", t_ms=20) is False
    assert tr.truncated and len(tr.samples) == 2
    # unchanged flags log no event; the change to "" never got recorded (cap)
    assert [e["flags"] for e in tr.flag_events] == ["over-budget"]
    assert tr.duration_ms() == 10


def test_track_camera_interp_and_index():
    tr = LodTrack()
    for i, t in enumerate((0, 1000, 2000)):
        tr.take({"frame": i}, [i, 0.0, 100.0 + i, 0, 0, 0], [i, 0, 0], i, "",
                t_ms=t)
    assert tr.camera_at(-5)[2] == 100.0             # clamped at the start
    assert tr.camera_at(500)[2] == 100.5            # linear between samples
    assert tr.camera_at(9999)[2] == 102.0           # clamped at the end
    assert tr.sample_index(0) == 0 and tr.sample_index(1999) == 1
    assert tr.sample_index(2000) == 2


def test_track_save_load_roundtrip(tmp_path, monkeypatch):
    monkeypatch.setenv("MINDMAP_LOD_REC_DIR", str(tmp_path))
    tr = LodTrack(meta={"scene": "unit"})
    tr.take({"frame": 1, "x": 2}, [1, 2, 3, 4, 5, 6], [7, 8, 9], 1, "stuck:2",
            t_ms=0)
    tr.take({"frame": 2, "x": 3}, [1, 2, 4, 4, 5, 6], [7, 8, 9], 2, "stuck:2",
            t_ms=33)
    p = tr.save()
    assert p.parent == tmp_path and p.name.startswith("lodcap_")
    back = LodTrack.load(p)
    assert back.samples == tr.samples
    assert [e["flags"] for e in back.flag_events] == ["stuck:2"]
    (tmp_path / "lodcap_junk.json").write_text("nope", encoding="utf-8")
    newest = LodTrack.latest()                      # junk skipped, ours found
    assert newest is not None and newest.samples == tr.samples


def test_load_rejects_other_json(tmp_path):
    p = tmp_path / "not_a_capture.json"
    p.write_text(json.dumps({"meta": {"kind": "other"}}), encoding="utf-8")
    with pytest.raises(ValueError, match="lod-capture"):
        LodTrack.load(p)
