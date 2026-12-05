"""Scene-open progress: boot-scene skip + staged loader + floating wheel.

Covers:
  * Viewport(boot_scene=False) creates no default map (CLI scene-file mode),
  * iter_load_state yields ascending (fraction, label) stages and leaves the
    exact state load_state() does,
  * load_boot_scene() rebuilds the default map (failed-CLI-file fallback),
  * ProgressOverlay state machine (monotone goal, finish/fail closing),
  * SceneLoadFlow: end-to-end staged open of a real scene file, and the
    error path (missing file) calling on_error.
"""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest

pytest.importorskip("PySide6")


@pytest.fixture()
def vp(qapp):
    from mindmap.app.viewport import Viewport
    v = Viewport()
    v.resize(900, 600)
    return v


# ------------------------------------------------------------ boot-scene skip
def test_boot_scene_skipped(qapp):
    """CLI mode: a scene file was given, so the default map is never built."""
    from mindmap.app.viewport import Viewport
    v = Viewport(boot_scene=False)
    assert v.topics == []
    assert v.links == []
    assert v.fillers == []
    assert v.selected_uid is None
    assert v._sel["obj"] is None
    assert v._sel["kind"] is None
    assert v.gizmo is not None          # gizmo exists, just unattached


def test_boot_scene_default_unchanged(vp):
    """Default construction still boots the parity map (4 topics + skyline)."""
    assert [t["uid"] for t in vp.topics] == ["topic1", "subtopic1", "topic2", "topic3"]
    assert len(vp.links) == 2
    assert sum(len(c["cubes"]) for c in vp.fillers) == 1500
    assert vp.selected_uid == "topic1"


def test_main_window_boot_scene_flag(qapp):
    pytest.importorskip("PySide6.QtWidgets")
    from mindmap.app.window import MainWindow
    w = MainWindow(boot_scene=False)
    assert w.viewport.topics == []
    assert w.loading is not None and not w.loading.isVisible()


# ------------------------------------------------------------- staged loading
def test_iter_load_state_stage_sequence(qapp):
    from mindmap.app.viewport import Viewport
    src = Viewport()
    src.resize(800, 600)
    saved = src.save_state()

    dst = Viewport(boot_scene=False)
    dst.resize(800, 600)
    stages = list(dst.iter_load_state(saved))
    fracs = [f for f, _ in stages]
    assert all(isinstance(lbl, str) and lbl for _, lbl in stages)
    assert fracs == sorted(fracs) and len(set(fracs)) == len(fracs)
    assert fracs[0] > 0 and fracs[-1] <= 0.92 + 1e-9
    assert len(dst.topics) == len(src.topics)
    assert dst.selected_uid == dst.topics[0]["uid"]
    assert len(dst.links) == len(src.links)


def test_iter_load_state_matches_load_state(qapp):
    from mindmap.app.viewport import Viewport
    src = Viewport()
    saved = src.save_state()

    a = Viewport(boot_scene=False)
    n_sync = a.load_state(saved)                      # sync wrapper intact

    b = Viewport(boot_scene=False)
    for _stage in b.iter_load_state(saved):           # staged to exhaustion
        pass
    assert n_sync == len(src.topics) == len(b.topics)
    assert [t["uid"] for t in a.topics] == [t["uid"] for t in b.topics]
    assert [(l["a"], l["b"]) for l in a.links] == [(l["a"], l["b"]) for l in b.links]


def test_load_state_heals_empty_fillers(qapp):
    """A staged load of a filler-less save must still generate a skyline."""
    from mindmap.app.viewport import Viewport
    src = Viewport()
    saved = src.save_state()
    saved["fillers"] = []
    dst = Viewport(boot_scene=False)
    stages = list(dst.iter_load_state(saved))
    assert any("skyline" in lbl.lower() for _, lbl in stages)
    assert sum(len(c["cubes"]) for c in dst.fillers) > 0


def test_load_boot_scene_fallback(qapp):
    """Failed CLI file: the empty viewport can restore the default map."""
    from mindmap.app.viewport import Viewport
    v = Viewport(boot_scene=False)
    n = v.load_boot_scene()
    assert n == 4 and len(v.topics) == 4
    assert v.selected_uid == "topic1"
    assert v._sel["obj"] is v.topics[0]
    assert len(v.links) == 2 and v._links_dirty is True


# -------------------------------------------------------------------- overlay
def test_overlay_goal_and_stages(qapp):
    from PySide6.QtWidgets import QWidget
    from mindmap.app.loading import ProgressOverlay
    host = QWidget()
    host.resize(800, 600)
    ov = ProgressOverlay(host)
    ov.begin("Reading scene file", "scene.json")
    assert not ov.isHidden()          # (host is never shown: isVisible() is False)
    assert ov._target_alpha == 1.0 and not ov._closing
    ov.set_stage(0.4, "Building topics")
    assert ov._goal == pytest.approx(0.4) and ov._title == "Building topics"
    ov.set_stage(0.1, "Backwards")                     # monotone guard
    assert ov._goal == pytest.approx(0.4)
    ov.finish()
    assert ov._goal == 1.0 and ov._closing
    ov.fail("boom")                                     # error overrides finish
    assert ov._error and ov._detail == "boom"


def test_overlay_tick_fades_out(qapp):
    from mindmap.app.loading import ProgressOverlay
    ov = ProgressOverlay(None)
    ov.begin("x")
    ov._shown = ov._goal = 1.0
    ov._closing = True
    for _ in range(120):
        ov._tick()
    assert ov._alpha < 0.03 and not ov._timer.isActive()


# ----------------------------------------------------------------------- flow
def test_flow_end_to_end(qapp, tmp_path):
    from PySide6.QtTest import QTest
    from mindmap.app.loading import ProgressOverlay, SceneLoadFlow
    from mindmap.app.viewport import Viewport
    from PySide6.QtWidgets import QWidget

    src = Viewport()
    scene = tmp_path / "flow_scene.json"
    import json
    scene.write_text(json.dumps(src.save_state()), encoding="utf-8")

    vp = Viewport(boot_scene=False)
    vp.resize(800, 600)
    host = QWidget()
    host.resize(800, 600)
    ov = ProgressOverlay(host)
    done = {}

    def on_done(n):
        done["n"] = n

    flow = SceneLoadFlow(vp, ov, on_done=on_done)
    flow.start(str(scene))
    assert not ov.isHidden()          # wheel is up while the file streams in
    for _ in range(600):                    # up to ~6 s wall time
        QTest.qWait(10)
        if flow.finished:
            break
    assert flow.finished and done.get("n") == len(src.topics)
    assert len(vp.topics) == len(src.topics)
    assert ov._goal == 1.0                  # wheel reached the end


def test_flow_missing_file(qapp):
    from PySide6.QtTest import QTest
    from mindmap.app.loading import ProgressOverlay, SceneLoadFlow
    from mindmap.app.viewport import Viewport
    from PySide6.QtWidgets import QWidget

    vp = Viewport(boot_scene=False)
    host = QWidget()
    ov = ProgressOverlay(host)
    errors = []
    flow = SceneLoadFlow(vp, ov, on_error=lambda: errors.append(1))
    flow.start(os.devnull + "/definitely-not-a-scene.json")
    for _ in range(200):
        QTest.qWait(10)
        if flow.finished:
            break
    assert flow.finished and errors
    assert ov._error and not vp.topics      # empty; caller restores boot map
