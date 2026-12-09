"""Phase 14: undo/redo stack over every scene edit.

Covers the contract in app/history.py:
  * one undo step per USER gesture (add/delete/duplicate/link/light/message/
    glitch/gizmo drag/popup lifetime/import),
  * no-ops record nothing (handle click without moving, Esc/cancel popups),
  * snapshots never alias live dicts (in-place gizmo drags are safe),
  * undo restores selection, redo re-applies, new edits clear redo,
  * load_state starts a fresh timeline.
"""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import math

import pytest

from mindmap.app.history import HISTORY_LIMIT
from mindmap.entities import TopicEntity

pytest.importorskip("PySide6")


@pytest.fixture()
def vp(qapp):
    from mindmap.app.viewport import Viewport
    v = Viewport()
    v.resize(900, 600)
    return v


# ------------------------------------------------------------- viewport actions
def test_add_topic_undo_redo_roundtrip(vp):
    n = len(vp.topics)
    t = vp.add_topic("undo me", (1.0, 0.0, 0.0), False)
    assert vp.can_undo()
    assert vp.undo() and len(vp.topics) == n
    assert vp._topic(t["uid"]) is None
    assert vp.can_redo()
    assert vp.redo() and len(vp.topics) == n + 1
    back = vp._topic(t["uid"])
    assert back["message"] == "undo me"
    assert list(back["color"]) == pytest.approx([1.0, 0.0, 0.0])


def test_empty_scope_records_nothing(vp):
    """The gizmo handle-click-without-drag case: press opens the scope,
    release closes it — no mutation means no entry."""
    vp.begin_edit()
    vp.end_edit()
    assert not vp.can_undo()


def test_transform_edit_undo_redo(vp):
    """Movement (pos), rotation (rot) and scaling (scale) via begin/end —
    exactly what the gizmo drag wraps."""
    t = vp.topics[0]
    old = {"pos": list(t["pos"]), "rot": list(t["rot"]), "scale": list(t["scale"])}
    vp.begin_edit()
    t["pos"] = [old["pos"][0] + 50.0, old["pos"][1], old["pos"][2]]
    t["rot"] = [0.0, 0.5, 0.0]
    t["scale"] = [60.0, 110.0, 55.0]
    vp.end_edit()
    assert vp.undo()
    live = vp.topics[0]
    assert list(live["pos"]) == pytest.approx(old["pos"])
    assert list(live["rot"]) == pytest.approx(old["rot"])
    assert list(live["scale"]) == pytest.approx(old["scale"])
    # the stack entry is never aliased to the live dict it restored
    vp.redo()
    live2 = vp.topics[0]
    assert live2["pos"][0] == pytest.approx(old["pos"][0] + 50.0)
    live2["pos"][0] += 1000.0               # mutate the redo source
    vp.undo()
    assert vp.topics[0]["pos"][0] == pytest.approx(old["pos"][0])


def test_gizmo_drag_gesture_is_one_undo_step(vp, monkeypatch):
    """End-to-end through the Qt handlers: press on a (stubbed) handle hit,
    drag, release -> the drag records one step and undo reverts the move."""
    t = vp._topic("topic1")
    old = list(t["pos"])
    vp.ctx = vp.ctx or object()             # press() bails without a context;
    vp.select_mode = True                   # everything below the guard is
    vp.gizmo.attach(t)                      # Qt/GL-free math
    vp.gizmo.visible = True
    vp.gizmo.set_mode("translate")
    monkeypatch.setattr(vp.gizmo, "pick", lambda o, d, eye: ("axis", "x"))
    from PySide6.QtCore import QPointF, Qt
    from PySide6.QtGui import QMouseEvent

    def ev(kind, x, y):
        typ = (QMouseEvent.Type.MouseButtonPress if kind == "press" else
               QMouseEvent.Type.MouseMove if kind == "move" else
               QMouseEvent.Type.MouseButtonRelease)
        pos = QPointF(x, y)
        return QMouseEvent(typ, pos, pos, Qt.MouseButton.LeftButton,
                           Qt.MouseButton.LeftButton if kind != "release"
                           else Qt.MouseButton.NoButton,
                           Qt.KeyboardModifier.NoModifier)

    vp.mousePressEvent(ev("press", 450, 300))
    assert vp._hist_depth == 1                     # scope opened on hit
    vp.mouseMoveEvent(ev("move", 470, 300))
    vp.mouseMoveEvent(ev("move", 490, 300))
    vp.mouseReleaseEvent(ev("release", 490, 300))
    assert vp._hist_depth == 0
    assert vp.topics[0]["pos"] != old              # the drag actually moved it
    assert vp.undo()
    assert list(vp.topics[0]["pos"]) == pytest.approx(old)


def test_delete_topic_undo_restores_links_and_selection(vp):
    uid = "undo_del"
    vp.topics.append(TopicEntity(uid=uid, pos=[0.0, 70.0, 0.0], rot=[0.0, 0.0, 0.0],
                                 scale=[50.0, 100.0, 50.0], color=[1.0, 1.0, 1.0],
                                 message="X", light_off=False, _box_y=-20.0))
    vp.links.append({"a": uid, "b": "topic2"})
    n_links = len(vp.links)
    vp._set_selection("topic", vp._topic(uid), uid, None)
    assert vp.delete_selected() == ("topic", uid)
    assert len(vp.links) == n_links - 1            # pruned
    assert vp.undo()
    assert vp._topic(uid) is not None
    assert len(vp.links) == n_links
    assert vp.selected_uid == uid and vp._sel["obj"] is vp._topic(uid)


def test_duplicate_topic_undo_redo(vp):
    """A topic duplicate is one undo step: undo removes the copy (selection
    returns to the original), redo brings it back."""
    uid = "dup_undo"
    vp.topics.append(TopicEntity(uid=uid, pos=[0.0, 70.0, 0.0], rot=[0.0, 0.0, 0.0],
                                 scale=[50.0, 100.0, 50.0], color=[1.0, 1.0, 1.0],
                                 message="X", light_off=False, _box_y=-20.0))
    n = len(vp.topics)
    vp._set_selection("topic", vp._topic(uid), uid, None)
    res = vp.duplicate_selected()
    assert res and res[0] == "topic" and len(vp.topics) == n + 1
    assert vp.undo() and len(vp.topics) == n
    assert vp._topic(uid) is not None and vp.selected_uid == uid
    assert vp.redo() and len(vp.topics) == n + 1
    assert vp._topic(res[1]) is not None


def test_filler_delete_duplicate_and_move_undo(vp):
    ci, idx = 1, 7
    n = len(vp.fillers[ci]["cubes"])
    vp._set_selection("filler", vp.fillers[ci]["cubes"][idx], None, (ci, idx))
    vp.delete_selected()
    assert len(vp.fillers[ci]["cubes"]) == n - 1
    assert vp.undo() and len(vp.fillers[ci]["cubes"]) == n
    # duplicate then move the copy, then undo both steps
    vp._set_selection("filler", vp.fillers[ci]["cubes"][idx], None, (ci, idx))
    vp.duplicate_selected()
    dup = vp.fillers[ci]["cubes"][-1]
    vp.begin_edit()
    dup["pos"][0] += 12.0
    vp.end_edit()
    assert vp.undo() and len(vp.fillers[ci]["cubes"]) == n + 1
    assert vp.fillers[ci]["cubes"][-1]["pos"][0] == pytest.approx(
        vp.fillers[ci]["cubes"][idx]["pos"][0])
    assert vp.undo() and len(vp.fillers[ci]["cubes"]) == n


def test_link_and_light_toggles_undo(vp):
    t = vp._topic("topic1")
    before_light = t["light_off"]
    vp.nodes_selected = [("topic", "topic1")]
    vp.light_or_link()
    assert vp._topic("topic1")["light_off"] != before_light
    assert vp.undo()
    assert vp._topic("topic1")["light_off"] == before_light
    n_links = len(vp.links)
    vp.nodes_selected = [("topic", "topic1"), ("topic", "subtopic1")]
    vp.light_or_link()
    assert len(vp.links) == n_links + 1
    assert vp.undo() and len(vp.links) == n_links


def test_message_and_glitch_undo(vp):
    t = vp._topic("topic1")
    old_msg = t["message"]
    vp.set_message("topic1", "rewritten")
    assert vp.undo() and vp._topic("topic1")["message"] == old_msg
    vp.apply_glitch("topic1")
    assert vp._topic("topic1")["glitch"] is True
    assert vp.undo() and not vp._topic("topic1").get("glitch")


def test_repeated_edit_clears_redo(vp):
    vp.add_topic("a", (1, 0, 0), False)
    vp.undo()
    assert vp.can_redo()
    vp.set_message("topic1", "fresh edit")
    assert not vp.can_redo()


def test_history_capped(vp):
    for i in range(HISTORY_LIMIT + 10):
        vp.begin_edit()
        vp.topics[0]["pos"][1] = 70.0 + i
        vp.end_edit()
    assert len(vp.undo_stack) == HISTORY_LIMIT


def test_load_state_starts_fresh_timeline(vp):
    vp.add_topic("x", (1, 0, 0), False)
    assert vp.can_undo()
    saved = vp.save_state()
    vp.load_state(saved)
    assert not vp.can_undo() and not vp.can_redo()
    # and the scene survived the load
    assert vp._topic("topic1") is not None


# ------------------------------------------------------------------ popups
def test_text_popup_commit_is_one_undo_step_esc_records_nothing(qapp):
    from mindmap.app.window import MainWindow
    win = MainWindow()
    vp = win.viewport
    t = vp.topics[0]
    uid, old_msg = t["uid"], t["message"]
    vp._set_selection("topic", t, uid, None)

    win.act_text()
    win.text_panel.set_deltas(size_pct=150, offset=(0, 40, 0))
    win.on_text_commit("Renamed", win.text_panel.state())
    assert vp._topic(uid)["message"] == "Renamed"
    assert vp.undo()
    back = vp._topic(uid)
    assert back["message"] == old_msg
    assert abs(back.get("text_size", 1.0) - 1.0) < 1e-6
    assert not back.get("text_offset") or all(abs(v) < 1e-6 for v in back["text_offset"])
    # Esc after scrubbing: preview is reverted by the popup itself, no entry
    depth0 = len(vp.undo_stack)
    win.act_text()
    win.text_panel.set_deltas(size_pct=300)
    assert vp._topic(uid)["text_size"] == pytest.approx(3.0)   # live preview
    win.on_text_commit(None)                                    # Esc
    assert abs(vp._topic(uid).get("text_size", 1.0) - 1.0) < 1e-6
    assert len(vp.undo_stack) == depth0


def test_text_popup_apply_rebases_undo_steps(qapp):
    """Two Applies + a final commit = three undo entries; each Ctrl+Z rolls
    back exactly one bake (or the text change)."""
    from mindmap.app.window import MainWindow
    win = MainWindow()
    vp = win.viewport
    t = vp.topics[0]
    uid, old_msg = t["uid"], t["message"]
    vp._set_selection("topic", t, uid, None)
    win.act_text()
    win.text_panel.set_deltas(size_pct=200)
    win.text_panel.apply()
    win.text_panel.set_deltas(size_pct=200)
    win.text_panel.apply()
    assert vp._topic(uid)["text_size"] == pytest.approx(4.0)
    win.on_text_commit("done", win.text_panel.state())     # close (no new delta)
    # undo #1: text change reverted, last baked size kept
    assert vp.undo() and vp._topic(uid)["text_size"] == pytest.approx(4.0)
    assert vp._topic(uid)["message"] == old_msg
    # undo #2/#3: the two bakes
    assert vp.undo() and vp._topic(uid)["text_size"] == pytest.approx(2.0)
    assert vp.undo() and vp._topic(uid).get("text_size", 1.0) == pytest.approx(1.0)
    # redo brings them back in order
    assert vp.redo() and vp._topic(uid)["text_size"] == pytest.approx(2.0)
    assert vp.redo() and vp._topic(uid)["text_size"] == pytest.approx(4.0)
    assert vp.redo() and vp._topic(uid)["message"] == "done"


def test_filler_to_topic_conversion_undoes_as_one_step(qapp):
    """§7.8: commit on a selected filler deletes the cube AND adds a topic —
    a single Ctrl+Z must roll both halves back."""
    from mindmap.app.window import MainWindow
    win = MainWindow()
    vp = win.viewport
    ci, idx = 0, 3
    n_topics, n_cubes = len(vp.topics), len(vp.fillers[ci]["cubes"])
    vp._set_selection("filler", vp.fillers[ci]["cubes"][idx], None, (ci, idx))
    win.act_text()
    win.on_text_commit("spawned")
    assert len(vp.topics) == n_topics + 1
    assert len(vp.fillers[ci]["cubes"]) == n_cubes - 1
    assert vp.undo()
    assert len(vp.topics) == n_topics
    assert len(vp.fillers[ci]["cubes"]) == n_cubes
    assert vp.redo()                                      # and re-does as one
    assert len(vp.topics) == n_topics + 1
    assert len(vp.fillers[ci]["cubes"]) == n_cubes - 1


def test_color_apply_undo_cancel_no_entry(qapp):
    from PySide6.QtGui import QColor

    from mindmap.app.window import MainWindow
    from mindmap.io.scene_json import component_colors
    win = MainWindow()
    vp = win.viewport
    t = vp.topics[0]
    vp.selected_uid = t["uid"]
    vp._set_selection("topic", t, t["uid"], None)
    base = component_colors(t)

    win.act_color()
    win.on_color_apply({"light": QColor("#0000ff"), "text": QColor("#00ff00"),
                        "box": QColor("#ff00ff")})
    assert vp._topic(t["uid"])["color"] != base["box"]
    assert vp.undo()
    c = component_colors(vp._topic(t["uid"]))
    assert c["light"] == pytest.approx(base["light"])
    assert c["text"] == pytest.approx(base["text"])
    assert c["box"] == pytest.approx(base["box"])

    depth0 = len(vp.undo_stack)
    win.act_color()
    win.on_color_change("text", QColor("#000000"))        # live preview
    win.on_color_cancel()                                 # reverts itself
    assert component_colors(vp._topic(t["uid"]))["text"] == pytest.approx(base["text"])
    assert len(vp.undo_stack) == depth0                   # cancel records nothing


def test_undo_blocked_while_popup_open(qapp):
    from mindmap.app.window import MainWindow
    win = MainWindow()
    vp = win.viewport
    vp.add_topic("seed", (1, 1, 1), False)      # an entry exists to undo
    win.act_text()
    assert not vp.undo()                        # refused mid-gesture
    assert len(vp.undo_stack) == 1              # stack untouched
    win.on_text_commit(None)                    # Esc closes
    assert vp.undo()                            # now it works
    win.act_undo()                              # window-level path still fine
    win.act_redo()


def test_menu_actions_track_stack_state(qapp):
    from mindmap.app.window import MainWindow
    win = MainWindow()
    assert not win.menu_actions["undo"].isEnabled()
    win.viewport.add_topic("x", (1, 0, 0), False)
    assert win.menu_actions["undo"].isEnabled()      # via viewport.on_history
    win.act_undo()
    assert not win.menu_actions["undo"].isEnabled()
    assert win.menu_actions["redo"].isEnabled()


# -------------------------------------------------------------------- assets
import pathlib

GLBS = sorted(str(p) for p in pathlib.Path(__file__).resolve().parents[2].glob("assets/*.glb"))


@pytest.mark.skipif(not GLBS, reason="no sample glbs")
def test_asset_annotation_and_import_undo(qapp):
    from mindmap.app.viewport import Viewport
    vp = Viewport()
    n0 = len(vp.asset_nodes)
    vp.add_asset_paths([GLBS[0]])
    vp._asset_pump(budget=10)
    node = vp.asset_nodes[-1]
    assert node["state"] == "ready"
    vp.annotate_asset(node, message="Hello", has_light=True, brightness=1.7)
    assert node["message"] == "Hello"
    assert vp.undo()
    assert len(vp.asset_nodes) == n0 + 1
    m = vp.asset_nodes[n0]
    assert m["message"] == "" and not m["has_light"]     # pre-annotate state
    assert m["state"] == "ready" and m["center"] is not None
    assert vp.undo() and len(vp.asset_nodes) == n0
    assert vp.asset_manifest == []
    assert vp.redo() and vp.redo()                       # re-add + re-annotate
    assert vp.asset_nodes[-1]["message"] == "Hello"


@pytest.mark.skipif(not GLBS, reason="no sample glbs")
def test_asset_transform_undo_syncs_manifest(qapp):
    from mindmap.app.viewport import Viewport
    from mindmap.render.gizmo import TransformAdapter
    vp = Viewport()
    vp.add_asset_paths([GLBS[1]])
    vp._asset_pump(budget=10)
    node = vp.asset_nodes[-1]
    vp._set_selection("asset", node, None, None, adapter=TransformAdapter(node))
    old = list(node["transform"]["position"])
    vp.begin_edit()                                     # the drag wrapper
    vp._sel["adapter"]["pos"] = [old[0] + 80.0, old[1], old[2]]
    vp._asset_recompute(node)
    vp.end_edit()
    # the manifest is lazily synced (save path folds it); undo restore DOES
    # rebuild it — assert both halves through the reader the app actually uses
    assert vp.save_state()["assets"][-1]["transform"]["position"][0] == pytest.approx(old[0] + 80.0)
    assert vp.undo()
    r = vp.asset_nodes[-1]
    assert list(r["transform"]["position"]) == pytest.approx(old)
    assert vp.asset_manifest[-1]["transform"]["position"] == pytest.approx(old)
    assert vp._sel["kind"] == "asset" and vp._sel["obj"] is r   # selection re-attached
