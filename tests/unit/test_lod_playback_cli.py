"""CLI `--play-lod` boot path: LodOsdMixin.start_lod_playback (programmatic
replay of a given capture — panel on, no live recording armed) and
lod_recorder.load_capture (`REC` as a file or a folder -> newest). Headless Qt.
Feature docs: Functions.md §7.1a / §1."""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import json                                          # noqa: E402
import pytest                                        # noqa: E402
from mindmap.app.lod_recorder import LodTrack        # noqa: E402
from mindmap.app.lod_recorder import load_capture    # noqa: E402

from tests.unit.test_lod_osd import _Host, _one_bundle, _track  # noqa: E402


# ------------------------------------------------- CLI playback entry
def test_start_lod_playback_arms_panel_with_the_given_track(qapp):
    """Programmatic entry (gui()): plays THIS track, switches the panel on,
    arms no live capture (nothing records while playing)."""
    h = _Host(bundles={"b": _one_bundle()})
    before = (h.camera.azimuth, h.camera.elevation, h.camera.distance)
    assert h.start_lod_playback(_track()) is True
    assert h.lod_osd_on and h._lod_rec is None       # no live recording armed
    assert h._lod_play_tmr.isActive()
    assert "PLAYBACK 1/3" in h.lod_osd_text()
    h._lod_play_scrub(1)                             # pump/scrub engine reused
    assert h.camera.distance != before[2]
    assert any("LOD playback: 3 samples" in m for m in h.statuses)


def test_start_lod_playback_rejects_useless_tracks(qapp):
    h = _Host()
    assert h.start_lod_playback(None) is False
    tr = _track()
    assert h.start_lod_playback(LodTrack()) is False          # empty
    tr.samples = tr.samples[:1]
    assert h.start_lod_playback(tr) is False                  # 1 sample
    assert h._lod_play is None and not h.lod_osd_on
    assert any("no camera path" in m for m in h.statuses)


def test_cli_playback_never_falls_back_to_the_latest_file(tmp_path, qapp):
    """start_lod_playback is explicit: no on-disk newest-capture search, no
    in-memory replay of another session's track."""
    other = _track()
    other.meta["scene"] = "other"
    other.save(tmp_path / "lodcap_other.json")       # newest file on disk
    h = _Host()
    assert h.start_lod_playback(None) is False
    assert h._lod_play is None


def test_start_lod_playback_restores_camera_on_osd_off(qapp):
    """`\\` off after a CLI playback ends replay and restores the view, and
    the never-armed live capture saves nothing on disk."""
    h = _Host(bundles={"b": _one_bundle()})
    before = (h.camera.azimuth, h.camera.elevation, h.camera.distance)
    assert h.start_lod_playback(_track()) is True
    h._lod_play_scrub(1)
    assert h.camera.distance != before[2]
    h.toggle_lod_osd()                               # \\ off: ends + restores
    assert h._lod_play is None and h._lod_rec is None
    assert (h.camera.azimuth, h.camera.elevation,
            h.camera.distance) == before


# ---------------------------------------------------- --play-lod resolver
def test_load_capture_file_folder_and_errors(tmp_path):
    tr = LodTrack(meta={"scene": "unit"})
    for i in range(2):
        tr.take({"frame": i}, [0] * 6, [0, 0, 0], i, "", t_ms=i * 100.0)
    p = tr.save(tmp_path / "lodcap_x.json")
    assert len(load_capture(p).samples) == 2         # explicit file
    assert len(load_capture(tmp_path).samples) == 2  # folder -> newest
    with pytest.raises(FileNotFoundError):
        load_capture(tmp_path / "missing.json")
    (tmp_path / "empty").mkdir()
    with pytest.raises(FileNotFoundError):
        load_capture(tmp_path / "empty")             # dir with no captures
    bad = tmp_path / "other.json"
    bad.write_text(json.dumps({"meta": {"kind": "nope"}}), encoding="utf-8")
    with pytest.raises(ValueError):
        load_capture(bad)
