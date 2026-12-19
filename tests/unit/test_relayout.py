"""Edit ▸ Re-Arrange Map (§6.15) — layout heuristics + viewport integration.

Covers the contract in render/relayout.py:
  * deterministic output for the same scene,
  * NO topic/prop bounding box ever overlaps after plan(),
  * siblings and the PageDown tour (link order) follow video timestamps,
  * unstamped scenes keep their creation order,
  * hostile structures (forests, cycles, coincident nodes) survive,
  * non-tree links (chords) cluster their endpoints in the spring seed,
  * inputs are never mutated and Y is preserved,
and the viewport action: one undo step restoring positions + link order.
"""

import copy
import math
import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest

from mindmap.render import relayout

pytest.importorskip("numpy")   # tree2scene dependency (Qt-free path)


def topic(uid, x=0.0, y=50.0, z=0.0, msg="", t=None, scale=(50, 100, 50),
          color=(1.0, 0.5, 0.5)):
    d = {"uid": uid, "pos": [x, y, z], "spawn": [x, y, z], "rot": [0.0, 0.0, 0.0],
         "scale": list(scale), "color": list(color), "message": msg,
         "text_size": 1.0}
    if t is not None:
        d["time"] = t
    return d


def audit(res, topics, assets=None, width_fn=None):
    """Pairwise XZ bbox check over the OUTPUT positions — must be zero hits."""
    width_fn = width_fn or relayout.default_label_width
    boxes = []
    for t in topics:
        x, _, z = res["pos"][t["uid"]]
        rx, rz = relayout.footprint(t, width_fn)
        boxes.append((x, z, rx, rz))
    for a in assets or []:
        p = res["assets"].get(a["uid"]) or a["transform"]["position"]
        ar = relayout._asset_extent(a)
        boxes.append((p[0], p[2], ar, ar))
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            xi, zi, rxi, rzi = boxes[i]
            xj, zj, rxj, rzj = boxes[j]
            assert not (abs(xi - xj) < rxi + rxj and abs(zi - zj) < rzi + rzj), \
                f"overlap between box {i} and {j}: {boxes[i]} {boxes[j]}"


def video_state(sections=5, subs=3, points=3):
    plan = {"subject": "Restoration ecology", "sections": [
        {"id": f"S{i}", "title": f"Section {i}", "summary": "summary text " * 6,
         "t": 90.0 * i, "prop": {"name": f"Prop {i}"},
         "subsections": [
            {"id": f"S{i}U{j}", "title": f"Sub {i}.{j} with a longish heading",
             "t": 90.0 * i + 20.0 + j,
             "points": [{"id": f"S{i}U{j}P{q}", "title": f"Point {i}.{j}.{q}",
                         "note": "note sentence " * 5,
                         "t": 90.0 * i + 21.0 + j * 3 + q} for q in range(points)]}
            for j in range(subs)]} for i in range(sections)],
        "relations": [{"from": "S0U0P0", "to": f"S{sections-1}U1P1",
                       "kind": "causes", "note": "why"}]}
    from mindmap.ai.tree2scene import build_state
    state, _counts = build_state(plan, scene_dir="analysis")
    return state


# ------------------------------------------------------------- pure algorithm
def test_plan_is_deterministic():
    st = video_state(sections=3, subs=2, points=2)
    a = relayout.plan(st["topics"], st["links"], assets=st["assets"])
    b = relayout.plan(st["topics"], st["links"], assets=st["assets"])
    assert a["pos"] == b["pos"] and a["assets"] == b["assets"]


def test_dense_video_scene_has_no_overlap():
    st = video_state(sections=6, subs=3, points=4)     # 1 + 6 + 18 + 72 + connectors
    res = relayout.plan(st["topics"], st["links"], assets=st["assets"])
    assert res["moved"] > 0
    assert len(res["assets"]) == len(st["assets"])     # every prop matched its section
    audit(res, st["topics"], st["assets"])


def test_y_preserved_and_inputs_unmutated():
    st = video_state(sections=2, subs=2, points=2)
    snap_topics = copy.deepcopy(st["topics"])
    snap_links = copy.deepcopy(st["links"])
    res = relayout.plan(st["topics"], st["links"], assets=st["assets"])
    for t in st["topics"]:
        assert res["pos"][t["uid"]][1] == t["pos"][1]
    assert st["topics"] == snap_topics and st["links"] == snap_links


def test_siblings_and_tour_follow_video_time():
    # children created OUT of time order on purpose
    topics = [topic("root", 0, 70, 0, "Root")]
    for i, tsec in enumerate((90.0, 10.0, 50.0)):
        topics.append(topic(f"c{i}", i * 40, 60, 0, f"child {i}", t=tsec))
    links = [{"a": "root", "b": f"c{i}", "helper": None} for i in range(3)]
    res = relayout.plan(topics, links)
    order = [l["b"] for l in res["links"] if l["a"] == "root"]
    assert order == ["c1", "c2", "c0"]                 # 10 < 50 < 90
    # subtree min: an unstamped parent sorts by its earliest stamped child
    fam = [topic("r"), topic("a", msg="A", t=None), topic("b", msg="B", t=None),
           topic("a1", t=5.0), topic("b1", t=1.0)]
    fam_links = [{"a": "r", "b": "a"}, {"a": "r", "b": "b"},
                 {"a": "a", "b": "a1"}, {"a": "b", "b": "b1"}]
    res2 = relayout.plan(fam, fam_links)
    assert [l["b"] for l in res2["links"] if l["a"] == "r"] == ["b", "a"]


def test_unstamped_scene_keeps_creation_order():
    topics = [topic("root"), topic("x", 10, 60, 0, "X"), topic("y", -10, 60, 0, "Y")]
    links = [{"a": "root", "b": "x"}, {"a": "root", "b": "y"}]
    res = relayout.plan(topics, links)
    assert [l["b"] for l in res["links"]] == ["x", "y"]
    assert res["roots"] == ["root"]


def test_scene_order_mode_ignores_timestamps():
    # children created OUT of time order; use_time=False must keep that order
    topics = [topic("root", 0, 70, 0, "Root")]
    for i, tsec in enumerate((90.0, 10.0, 50.0)):
        topics.append(topic(f"c{i}", i * 40, 60, 0, f"child {i} wide label "
                            f"number {i}", t=tsec))
    links = [{"a": "root", "b": f"c{i}"} for i in range(3)]
    res = relayout.plan(topics, links, use_time=False)
    assert [(l["a"], l["b"]) for l in res["links"]] == \
           [(l["a"], l["b"]) for l in links]          # tour untouched
    # the timestamped run DOES reorder the tour
    res_t = relayout.plan(topics, links, use_time=True)
    assert [l["b"] for l in res_t["links"]] == ["c1", "c2", "c0"]   # 10<50<90
    # and both runs still separate every bounding box
    audit(res, topics)
    audit(res_t, topics)
    assert res["pos"] != res_t["pos"]                 # genuinely different layouts


def test_scene_order_mode_dense_still_no_overlap():
    st = video_state(sections=4, subs=2, points=3)
    res = relayout.plan(st["topics"], st["links"], assets=st["assets"],
                        use_time=False)
    assert res["moved"] > 0
    assert res["links"] == list(st["links"])          # same objects, same order
    audit(res, st["topics"], st["assets"])


def test_cross_links_cluster_topics():
    # networkx spring seed reads EVERY link, not just the spanning tree: a
    # chord between two sibling branches must pull its endpoints closer than
    # an equal-rung pair with no chord.
    topics = [topic("root", 0, 70, 0, "Root")]
    for name, x in (("a1", -300), ("a2", -100), ("b1", 100), ("b2", 300)):
        topics.append(topic(name, x, 60, 0, name))
    links = [{"a": "root", "b": n} for n in ("a1", "a2", "b1", "b2")]
    links.append({"a": "a2", "b": "b1", "kind": "chord"})   # non-tree edge
    res = relayout.plan(topics, links)
    audit(res, topics)

    def dist(p, q):
        return math.hypot(res["pos"][p][0] - res["pos"][q][0],
                          res["pos"][p][2] - res["pos"][q][2])

    assert dist("a2", "b1") < dist("a1", "b2")          # chorded pair is nearer
    assert res["roots"] == ["root"]                      # chord never re-parents


def test_forest_cycle_and_coincident_inputs_survive():
    topics = [topic("r1"), topic("r2", 5, 0, 5),          # two roots
              topic("c1", 0, 0, 0), topic("c2", 0, 0, 0),  # cycle c1<->c2
              topic("lonely", 0, 0, 0, "exact duplicate spot")]
    links = [{"a": "r1", "b": "c1"}, {"a": "c1", "b": "c2"},
             {"a": "c2", "b": "c1"}]                       # second edge of the cycle
    res = relayout.plan(topics, links)
    assert set(res["pos"]) == {t["uid"] for t in topics}
    audit(res, topics)


def test_empty_and_degenerate_scenes():
    res = relayout.plan([], [])
    assert res["pos"] == {} and res["moved"] == 0
    res = relayout.plan([topic("only")], [])
    assert res["pos"]["only"] == pytest.approx((0.0, 50.0, 0.0), abs=1e-9)
    assert res["roots"] == ["only"]


def test_label_width_heuristic_and_face_callback():
    w = relayout.default_label_width
    assert w("hello", 1.0) == pytest.approx(5 * relayout.CHAR_EM * relayout.TEXT_UNIT)
    assert w("short\n" + "x" * 400) == relayout.LABEL_CAP   # capped, never ∞
    assert relayout.face_label_width(None) is None


# ------------------------------------------------------------- viewport action
@pytest.fixture()
def vp(qapp):
    from mindmap.app.viewport import Viewport
    v = Viewport()
    v.resize(900, 600)
    return v


def _load_video_scene(vp):
    from mindmap.entities import TopicEntity
    st = video_state(sections=4, subs=3, points=3)
    vp.topics = [TopicEntity(t) for t in st["topics"]]
    vp.links = [{"a": l["a"], "b": l["b"], "helper": l.get("helper")}
                for l in st["links"]]
    vp.asset_nodes = st["assets"]
    return st


def test_rearrange_moves_and_deoverlaps(vp):
    st = _load_video_scene(vp)
    res = vp.rearrange_map()
    assert res["topics"] > 0 and res["assets"] > 0
    audit({"pos": {t["uid"]: t["pos"] for t in vp.topics},
           "assets": {a["uid"]: a["transform"]["position"] for a in vp.asset_nodes}},
          st["topics"], st["assets"])
    # link set preserved, tour order follows time (root's children sorted)
    assert sorted((l["a"], l["b"]) for l in vp.links) == \
           sorted((l["a"], l["b"]) for l in st["links"])
    times = [vp._topic(l["b"]).get("time") for l in vp.links if l["a"] == "ROOT"]
    assert times == sorted(times)
    # asset manifest folded (save_state must persist the new transforms)
    assert vp.asset_manifest and \
        {m["uid"]: m["transform"]["position"] for m in vp.asset_manifest} == \
        {a["uid"]: a["transform"]["position"] for a in vp.asset_nodes}


def test_rearrange_is_one_undo_step(vp):
    _load_video_scene(vp)
    before = {t["uid"]: list(t["pos"]) for t in vp.topics}
    links_before = list(vp.links)
    vp.rearrange_map()
    assert vp.can_undo()
    assert any(list(t["pos"]) != before[t["uid"]] for t in vp.topics)
    assert vp.undo()
    assert {t["uid"]: list(t["pos"]) for t in vp.topics} == before
    assert [(l["a"], l["b"]) for l in vp.links] == \
           [(l["a"], l["b"]) for l in links_before]
    assert vp.redo()
    assert {t["uid"]: list(t["pos"]) for t in vp.topics} != before


def test_rearrange_empty_scene_noop(vp):
    vp.topics, vp.links, vp.asset_nodes = [], [], []
    res = vp.rearrange_map()
    assert res == {"topics": 0, "assets": 0, "roots": [], "use_time": True}
    assert not vp.can_undo()          # fingerprint unchanged -> no history entry


def test_rearrange_recentres_arrow_anchors(vp):
    # saved scenes materialise a concrete helperPosition per link, so stale
    # pinned anchors used to strand arrows after a re-placement (2026-12-20)
    _load_video_scene(vp)
    vp.links[0]["helper"] = [1234.0, 56.0, -789.0]
    vp.rearrange_map()
    assert all(l.get("helper") is None for l in vp.links)
    assert vp.undo()
    assert vp.links[0]["helper"] == [1234.0, 56.0, -789.0]   # one step back
    assert vp.redo()
    assert all(l.get("helper") is None for l in vp.links)


def test_rearrange_scene_order_keeps_tour(vp):
    st = _load_video_scene(vp)
    links_before = [(l["a"], l["b"]) for l in vp.links]
    pos_before = {t["uid"]: list(t["pos"]) for t in vp.topics}
    res = vp.rearrange_map(use_time=False)
    assert res["use_time"] is False
    assert res["topics"] > 0
    assert [(l["a"], l["b"]) for l in vp.links] == links_before   # tour kept
    assert any(list(t["pos"]) != pos_before[t["uid"]] for t in vp.topics)
    audit({"pos": {t["uid"]: t["pos"] for t in vp.topics},
           "assets": {a["uid"]: a["transform"]["position"] for a in vp.asset_nodes}},
          st["topics"], st["assets"])
    assert vp.undo()                  # one step back to the original map too


def test_act_rearrange_does_not_move_camera(qapp):
    from mindmap.app.window import MainWindow
    from mindmap.entities import TopicEntity
    st = video_state(sections=2, subs=2, points=2)
    win = MainWindow(boot_scene=False)
    try:
        win.viewport.topics = [TopicEntity(t) for t in st["topics"]]
        win.viewport.links = [{"a": l["a"], "b": l["b"], "helper": l.get("helper")}
                              for l in st["links"]]
        win.viewport.asset_nodes = st["assets"]
        calls = []
        win.viewport.cam_to_home = lambda: calls.append(1)
        win.act_rearrange(True)
        assert calls == []          # the view stays where the user left it
    finally:
        win.close()


def test_edit_menu_has_rearrange_with_ctrl_r(qapp):
    from mindmap.app.window import MainWindow
    win = MainWindow(boot_scene=False)
    try:
        acts = []
        for ma in win.menuBar().actions():
            if ma.menu() and ma.menu().title() == "&Edit":
                acts = ma.menu().actions()
        hits = [a for a in acts if "Re-Arrange" in a.text()]
        assert len(hits) == 3                     # two runs + the tuning popup
        assert (hits[0].shortcut().toString(), hits[1].shortcut().toString()) \
            == ("Ctrl+R", "Ctrl+Shift+R")
        assert "video time" in hits[0].text() and "scene order" in hits[1].text()
        assert "Tuning" in hits[2].text() and hits[2].shortcut().isEmpty()
        assert all(a.isEnabled() for a in hits)
    finally:
        win.close()
