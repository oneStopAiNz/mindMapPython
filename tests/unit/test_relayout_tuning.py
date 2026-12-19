"""Edit ▸ Re-Arrange Map Tuning… (§6.15) — spring-knob dialog + plumbing.

Covers:
  * render/spring_tuning.py: clamping merge, unknown/hostile keys, defaults;
  * relayout.plan(spring=...): determinism per config, a different seed means
    a genuinely different arrangement, and the zero-overlap contract survives
    the extreme slider ends;
  * Viewport.set_relayout_tuning: clamped state, consumed by rearrange_map;
  * the modeless dialog: single instance + resync, slider ticks update the
    dict, a release re-arranges as ONE undo step, auto-off suppresses it,
    Reset restores the code defaults, Shuffle re-rolls the seed.
"""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest

from mindmap.render import relayout

from test_relayout import audit, topic, video_state   # sibling helpers


def pos_of(vp):
    return {t["uid"]: list(t["pos"]) for t in vp.topics}


# ------------------------------------------------------------- pure tuning
def test_spring_settings_clamps_and_defaults():
    sp = relayout.spring_settings(None)
    assert sp == relayout.DEFAULT_SPRING          # the untouched baseline
    sp = relayout.spring_settings({"seed": -5, "iters": "x", "edge_pad": 999,
                                   "compass_pad": None, "gap": 1e9,
                                   "unknown": 3})
    assert sp["seed"] == relayout.SPRING_BOUNDS["seed"][0]
    assert sp["iters"] == relayout.DEFAULT_SPRING["iters"]   # junk -> default
    assert sp["edge_pad"] == relayout.SPRING_BOUNDS["edge_pad"][1]
    assert sp["compass_pad"] == relayout.DEFAULT_SPRING["compass_pad"]
    assert sp["gap"] == relayout.SPRING_BOUNDS["gap"][1]
    assert "unknown" not in sp


def test_plan_spring_is_deterministic_and_seed_sensitive():
    topics = [topic("root", 0, 70, 0, "Root")]
    for i in range(5):
        topics.append(topic(f"c{i}", i * 12, 60, 0, f"child {i} heading",
                            t=float(i)))
    links = [{"a": "root", "b": f"c{i}"} for i in range(5)]
    links.append({"a": "c1", "b": "c4", "kind": "chord"})
    a = relayout.plan(topics, links, spring=dict(relayout.DEFAULT_SPRING))
    b = relayout.plan(topics, links, spring=dict(relayout.DEFAULT_SPRING))
    assert a["pos"] == b["pos"]                   # same tuning -> same map
    c = relayout.plan(topics, links,
                      spring={**relayout.DEFAULT_SPRING, "seed": 7})
    assert c["pos"] != a["pos"]                   # the seed knob really bites
    audit(c, topics)


def test_plan_spring_extremes_keep_the_no_overlap_contract():
    st = video_state(sections=3, subs=2, points=2)
    tight = relayout.plan(st["topics"], st["links"], assets=st["assets"],
                          spring={"iters": 10, "edge_pad": 0.25,
                                  "compass_pad": 0, "gap": 1.0, "seed": 3})
    audit(tight, st["topics"], st["assets"])
    airy = relayout.plan(st["topics"], st["links"], assets=st["assets"],
                         spring={"iters": 200, "edge_pad": 6.0,
                                 "compass_pad": 3000, "gap": 150})
    audit(airy, st["topics"], st["assets"])
    # the defaults reproduce the pre-dialog pipeline exactly (seed 1)
    base = relayout.plan(st["topics"], st["links"], assets=st["assets"])
    same = relayout.plan(st["topics"], st["links"], assets=st["assets"],
                         spring=dict(relayout.DEFAULT_SPRING))
    assert base["pos"] == same["pos"]


# ------------------------------------------------------------- viewport glue
@pytest.fixture()
def vp(qapp):
    from mindmap.app.viewport import Viewport
    from mindmap.entities import TopicEntity
    v = Viewport()
    v.resize(900, 600)
    st = video_state(sections=3, subs=2, points=2)
    v.topics = [TopicEntity(t) for t in st["topics"]]
    v.links = [{"a": l["a"], "b": l["b"], "helper": l.get("helper")}
               for l in st["links"]]
    v.asset_nodes = st["assets"]
    return v


def test_set_relayout_tuning_clamps_and_persists(vp):
    eff = vp.set_relayout_tuning(seed=-9, iters=1234, edge_pad="junk")
    assert eff["seed"] == relayout.SPRING_BOUNDS["seed"][0]
    assert eff["iters"] == relayout.SPRING_BOUNDS["iters"][1]
    assert eff["edge_pad"] == relayout.DEFAULT_SPRING["edge_pad"]
    assert vp.relayout_tuning == eff             # stored on the viewport
    # later merges keep previous values
    eff2 = vp.set_relayout_tuning(gap=120.0)
    assert eff2["iters"] == eff["iters"] and eff2["gap"] == 120.0


def test_rearrange_consumes_tuning(vp):
    vp.set_relayout_tuning(**relayout.DEFAULT_SPRING)
    vp.rearrange_map()
    first = pos_of(vp)
    vp.relayout_tuning["seed"] = 23           # same run, next run, same scene
    vp.rearrange_map()
    assert pos_of(vp) != first


def _open_dlg(win):
    win.act_relayout_tuning()
    return win._spring_dlg


# ------------------------------------------------------------- the dialog
@pytest.fixture()
def win(qapp):
    from mindmap.app.window import MainWindow
    from mindmap.entities import TopicEntity
    w = MainWindow(boot_scene=False)
    st = video_state(sections=3, subs=2, points=2)
    w.viewport.topics = [TopicEntity(t) for t in st["topics"]]
    w.viewport.links = [{"a": l["a"], "b": l["b"], "helper": l.get("helper")}
                        for l in st["links"]]
    w.viewport.asset_nodes = st["assets"]
    return w


def _edit_actions(win):
    for ma in win.menuBar().actions():
        if ma.menu() and ma.menu().title() == "&Edit":
            return ma.menu().actions()
    return []


def test_menu_entry_opens_single_instance(win):
    hit = next(a for a in _edit_actions(win)
               if "Tuning" in a.text().replace("&", ""))
    hit.trigger()
    dlg = win._spring_dlg
    assert dlg is not None and dlg.isVisible() and not dlg.isModal()
    dlg.reject()
    win.viewport.set_relayout_tuning(seed=5)
    hit.trigger()
    assert win._spring_dlg is dlg and dlg.isVisible()   # reused, resynced
    assert dlg.sliders["seed"].value() == 5


def test_slider_tick_updates_dict_release_rearranges(win):
    dlg = _open_dlg(win)
    vp = win.viewport
    before = pos_of(vp)
    assert not vp.can_undo()
    dlg.sliders["edge_pad"].setValue(400)       # 400 / scale 100 = 4.0
    assert vp.relayout_tuning["edge_pad"] == 4.0
    assert dlg.labels["edge_pad"].text() == "4"
    dlg.sliders["edge_pad"].sliderReleased.emit()
    assert pos_of(vp) != before                 # the map answered the gesture
    assert vp.can_undo()
    assert vp.undo()                            # ... as exactly one undo step
    assert pos_of(vp) == before


def test_auto_off_release_does_not_move(win):
    dlg = _open_dlg(win)
    vp = win.viewport
    dlg.auto.setChecked(False)
    before = pos_of(vp)
    dlg.sliders["iters"].setValue(150)
    dlg.sliders["iters"].sliderReleased.emit()
    assert vp.relayout_tuning["iters"] == 150   # value kept for the next run
    assert pos_of(vp) == before and not vp.can_undo()


def test_dialog_rearrange_leaves_camera_put(win):
    # 2026-12-20: re-arranging must not fly the camera home (jarring)
    dlg = _open_dlg(win)
    calls = []
    win.viewport.cam_to_home = lambda: calls.append(1)
    dlg._rearrange()
    assert calls == []
    assert {t["uid"]: list(t["pos"]) for t in win.viewport.topics}  # ran ok


def test_reset_and_shuffle(win):
    dlg = _open_dlg(win)
    vp = win.viewport
    dlg.sliders["gap"].setValue(140)
    dlg.auto.setChecked(False)
    dlg.reset()
    assert vp.relayout_tuning == relayout.DEFAULT_SPRING
    assert dlg.sliders["gap"].value() == int(relayout.DEFAULT_SPRING["gap"])
    dlg.sliders["seed"].setValue(1)
    for _ in range(8):                          # bounded reroll of the seed
        dlg._shuffle()
        assert 1 <= vp.relayout_tuning["seed"] <= 9999
