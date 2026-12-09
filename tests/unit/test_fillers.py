"""Phase 3 filler tests: generation spec, JSON codec, slab raycast math,
and the edit actions (Delete now removes topics/assets/filler cubes; 'd' duplicates
topics, filler cubes and assets — the original D15 'topics are not deletable/
duplicable' rules were lifted when webApp parity stopped being an enforced
contract, D25)."""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np
import pytest

from mindmap.render.sceneops import fillers_from_json, fillers_to_json

pytest.importorskip("PySide6")


@pytest.fixture(scope="module")
def vp(qapp):
    from mindmap.app.viewport import Viewport
    return Viewport()


# ------------------------------------------------------------------ generation
def test_boot_fillers_structure():
    from mindmap.app.viewport import boot_fillers
    fl = boot_fillers(np.random.default_rng(7))
    assert len(fl) == 3
    assert all(len(c["cubes"]) == 500 for c in fl)
    for c, spec in zip(fl, [(0.0, (0.73, 0.73, 0.73)), (1.9, (1, 2, 0)), (3.8, (2, 0, 0))]):
        assert c["gridPoint"] == spec[0]
        assert c["colors"] == spec[1]        # NOT clamped
        for q in c["cubes"][:50]:
            assert -800 <= q["pos"][0] <= 800
            assert -800 + 800 * c["gridPoint"] <= q["pos"][2] <= 800 + 800 * c["gridPoint"]
            assert 10 <= q["scale"][1] <= 90
            assert abs(q["pos"][1] - q["scale"][1] / 2) < 1e-6
            assert q["_box_y"] == 0.0


def test_fillers_codec_roundtrip():
    from mindmap.app.viewport import boot_fillers
    src = boot_fillers(np.random.default_rng(3))
    back = fillers_from_json(fillers_to_json(src))
    assert len(back) == 3
    for a, b in zip(src, back):
        assert len(b["cubes"]) == len(a["cubes"])
        assert np.allclose([q["pos"] for q in b["cubes"]], [q["pos"] for q in a["cubes"]])
        assert tuple(b["colors"]) == tuple(a["colors"])


# ------------------------------------------------------------------ slab math
def test_slabs_hit_and_miss():
    from mindmap.app.viewport import Viewport
    o = np.array([0.0, 0.0, -10.0])
    d = np.array([0.0, 0.0, 1.0])
    mn = np.array([[-0.5, -1.0, 5.0], [-100.0, -1.0, -100.0]])
    mx = np.array([[0.5, 1.0, 7.0], [-90.0, 1.0, -90.0]])
    t = Viewport._slabs(o, d, mn, mx)
    assert abs(t[0] - 15.0) < 1e-6          # front face of box A
    assert t[1] == np.inf                    # box B far off the ray


def test_slabs_parallel_outside():
    from mindmap.app.viewport import Viewport
    o = np.array([0.0, 50.0, -10.0])       # above the box, ray straight down
    d = np.array([0.0, -1.0, 0.0])
    mn = np.array([[-1.0, -1.0, -11.0]])
    mx = np.array([[1.0, 1.0, -9.0]])
    t = Viewport._slabs(o, d, mn, mx)
    assert abs(t[0] - 49.0) < 1e-6


# ------------------------------------------------------------ delete / duplicate
def _select_filler(vp, ci=0, idx=5):
    obj = vp.fillers[ci]["cubes"][idx]
    vp._set_selection("filler", obj, None, (ci, idx))
    return obj


def test_delete_topic_removes_it_and_prunes_links(vp):
    """D15 (topics are not deletable) was lifted: 'Delete' now removes a selected
    topic, prunes any links that touched it, and clears the selection — just like
    assets and filler cubes. Uses a throwaway topic + restores the shared fixture."""
    uid = "del_me"
    saved, saved_links = list(vp.topics), list(vp.links)
    n_fill = sum(len(c["cubes"]) for c in vp.fillers)
    try:
        vp.topics.append({"uid": uid, "pos": [0, 70, 0], "rot": [0, 0, 0],
                          "scale": [50, 100, 50], "color": (1, 1, 1), "message": "X",
                          "light_off": False, "_box_y": -20.0})
        vp.links.append({"a": uid, "b": "topic2"})          # link to prune
        vp._set_selection("topic", vp._topic(uid), uid, None)
        res = vp.delete_selected()
        assert res == ("topic", uid)
        assert uid not in [x["uid"] for x in vp.topics]
        assert not any(lk.get("a") == uid or lk.get("b") == uid for lk in vp.links)
        assert vp._sel["kind"] is None and vp.nodes_selected == []
        assert sum(len(c["cubes"]) for c in vp.fillers) == n_fill   # fillers untouched
        assert "topic1" in [x["uid"] for x in vp.topics]            # boot topics safe
    finally:
        vp.topics, vp.links = saved, saved_links


def test_duplicate_on_topic_is_noop(vp):
    """'d' now works on topics (D15 no-op lifted). Keep a guard: a STALE topic
    selection whose uid no longer exists still does nothing."""
    saved = list(vp.topics)
    try:
        vp._set_selection("topic", None, "ghost-uid", None)
        assert vp.duplicate_selected() is None
        assert vp.topics == saved
    finally:
        vp.topics = saved


def test_duplicate_topic_adds_copy(vp):
    """'d' clones a selected topic: fresh uid, +160 x, annotations copied, links
    NOT copied, selection/gizmo move to the copy, fillers untouched."""
    saved, saved_links = list(vp.topics), list(vp.links)
    n_fill = sum(len(c["cubes"]) for c in vp.fillers)
    try:
        uid = "dup_me"
        vp.topics.append({"uid": uid, "pos": [0, 70, 0], "rot": [0, 0, 0],
                          "scale": [50, 100, 50], "color": (1, 1, 1), "message": "X",
                          "light_off": True, "glitch": True, "_box_y": -20.0,
                          "childViewIndex": 3})
        vp.links.append({"a": uid, "b": "topic2"})
        n_links = len(vp.links)
        vp._set_selection("topic", vp._topic(uid), uid, None)
        res = vp.duplicate_selected()
        assert res and res[0] == "topic" and res[1] != uid
        new_uid = res[1]
        dup = vp._topic(new_uid)
        assert dup is not None
        assert dup["pos"][0] == pytest.approx(160.0) and dup["pos"][1:] == [70, 0]
        assert dup["message"] == "X" and dup["light_off"] is True
        assert dup["glitch"] is True                      # annotations copied
        assert "childViewIndex" not in dup                # tour state not copied
        assert vp._topic(uid)["pos"][0] == 0              # original untouched
        assert len(vp.links) == n_links                   # no links cloned
        assert vp._sel["uid"] == new_uid and vp.selected_uid == new_uid
        assert sum(len(c["cubes"]) for c in vp.fillers) == n_fill
        assert new_uid not in [x["uid"] for x in saved]
    finally:
        vp.topics, vp.links = saved, saved_links


def test_delete_filler_removes_cube(vp):
    _select_filler(vp, 1, 10)
    n_before = len(vp.fillers[1]["cubes"])
    res = vp.delete_selected()
    assert res == (1, 10)
    assert len(vp.fillers[1]["cubes"]) == n_before - 1
    assert vp._sel["kind"] is None


def test_duplicate_filler_adds_copy(vp):
    obj = _select_filler(vp, 2, 3)
    n_before = len(vp.fillers[2]["cubes"])
    res = vp.duplicate_selected()
    assert res[0] == 2 and len(vp.fillers[2]["cubes"]) == n_before + 1
    dup = vp.fillers[2]["cubes"][-1]
    assert dup["pos"] == obj["pos"] and dup["scale"] == obj["scale"]
    assert vp._sel["kind"] == "filler" and vp._sel["obj"] is dup


def test_light_or_link_arity_rules(vp):
    vp.nodes_selected = [("topic", "topic1"), ("topic", "topic3")]
    before = len(vp.links)
    msg = vp.light_or_link()
    assert "link created" in msg and len(vp.links) == before + 1
    vp.nodes_selected = [("topic", "topic2")]
    t = vp._topic("topic2")
    state = t["light_off"]
    assert "light ->" in vp.light_or_link()
    assert t["light_off"] != state
    vp.nodes_selected = [("filler", (0, 0))]
    assert "no-op" in vp.light_or_link()


def test_focus_records_pose_and_tweens(vp):
    t = vp._topic("topic1")
    vp._set_selection("topic", t, "topic1", None)
    n_poses = len(vp.pose_hist.poses)
    vp.focus_selection()
    assert len(vp.pose_hist.poses) == n_poses + 1
    assert vp.tweens.active                     # fly started
