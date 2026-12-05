"""Scene Outliner (app/outliner.py): naming rules, tree breakdown, sync.

The rules under test:
  * rows are named by the assigned text (topic/asset ``message``),
  * entities without text fall back to "<Type> <ordinal>",
  * clicking a row routes through the same viewport selection path a 3D pick
    uses, and viewport selection highlights the row back,
  * the dock spawns floating beside the main window and toggles from the
    header button / View menu (Ctrl+G).

monkeyPaw.json (repo root) is the reference scene: 1 topic + 4 labelled GLB
assets + 3 skyline clusters.
"""

import json
import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from pathlib import Path

import pytest
from PySide6.QtCore import QEvent, QObject, Qt, Signal
from PySide6.QtGui import QKeyEvent

from mindmap.app.outliner import (R_DESC, OutlinePanel, OutlinerDock,
                                  display_name, one_line, scene_signature)
from mindmap.io.scene_json import decode_scene

ROOT = Path(__file__).resolve().parents[2]
MONKEYPAW = ROOT / "monkeyPaw.json"


@pytest.fixture(autouse=True)
def _qt(qapp):                      # every test needs the QApplication first
    return qapp


class FakeViewport(QObject):
    """Only the surface the outliner touches: scene lists + selection api."""

    selection_changed = Signal()

    def __init__(self, topics=(), links=(), fillers=(), assets=()):
        super().__init__()
        self.topics = list(topics)
        self.links = list(links)
        self.fillers = list(fillers)
        self.asset_nodes = list(assets)
        self._sel = {"kind": None, "uid": None, "obj": None, "filler": None,
                     "adapter": None}
        self.picked = []
        self.flew = 0
        self.on_status = lambda msg: None

    def _topic(self, uid):
        return next((t for t in self.topics if t.get("uid") == uid), None)

    def _select_at(self, sel):
        self.picked.append(sel)
        kind = sel[0] if sel else None
        uid = obj = None
        filler = tuple(sel[1]) if kind == "filler" else None
        if kind == "topic":
            uid = sel[1]
            obj = self._topic(uid)
        elif kind == "asset":
            obj = sel[1]
        elif kind == "filler":
            obj = self.fillers[filler[0]]["cubes"][filler[1]]
        self._sel = {"kind": kind, "uid": uid, "obj": obj, "filler": filler,
                     "adapter": None}
        self.selection_changed.emit()
        return f"selected {kind}" if kind else None

    def focus_selection(self):
        self.flew += 1
        return "somewhere"


def _topic(uid, msg):
    return {"uid": uid, "pos": [0.0, 70.0, 0.0], "scale": [50.0, 100.0, 50.0],
            "message": msg}


def _asset(uid, name, msg, state="ready", visible=True):
    return {"uid": uid, "name": name, "file": f"assets/{name}.glb",
            "message": msg, "state": state, "visible": visible}


@pytest.fixture
def vp():
    return FakeViewport(
        topics=[_topic("t1", "Characters"), _topic("t2", "")],
        links=[{"a": "t1", "b": "t2"}],
        assets=[_asset("a1", "cemetery_00001", "Cemetery Plot"),
                _asset("a2", "parlour_00001", "Parlour Room\nChess Game"),
                _asset("a3", "lonely-road_00001", "", state="pending")],
        fillers=[{"gridPoint": 0.0, "colors": (0.73, 0.73, 0.73),
                  "cubes": [{"pos": [j * 20.0, 0.0, 0.0], "scale": [20, 40, 20]}
                            for j in range(5)]},
                 {"gridPoint": 1.9, "colors": (1.0, 2.0, 0.0), "cubes": []}],
    )


def _rows(panel):
    out = []

    def walk(item):
        for i in range(item.childCount()):
            child = item.child(i)
            out.append((child.text(0), child.data(0, R_DESC)))
            walk(child)
    walk(panel.tree.invisibleRootItem())
    return out


# ------------------------------------------------------------------- naming
def test_assigned_text_wins_otherwise_type_and_number():
    assert display_name("Characters", "topic", 4) == "Characters"
    assert display_name("  spaced \n out ", "asset", 2) == "spaced out"
    assert display_name("", "topic", 3) == "Topic 3"
    assert display_name(None, "asset", 2) == "Asset 2"
    assert display_name("", "filler", 117) == "Cube 117"
    assert one_line("Parlour Room\nChess Game") == "Parlour Room Chess Game"


def test_tree_breaks_down_groups_and_names_every_row(vp):
    panel = OutlinePanel(vp)
    panel.refresh(force=True)
    rows = dict((d, t) for t, d in _rows(panel))
    assert rows[("group", "topic")].startswith("TOPICS")
    assert rows[("topic", "t1")] == "Characters"
    assert rows[("topic", "t2")] == "Topic 2"          # no text -> fallback
    assert rows[("asset", "a1")] == "Cemetery Plot"
    assert rows[("asset", "a2")] == "Parlour Room Chess Game"
    assert rows[("asset", "a3")] == "Asset 3 · loading"
    assert rows[("cluster", 0)].startswith("Skyline 1")
    # links nest the topic tree: t2 hangs under t1
    item = panel._index[("topic", "t2")]
    assert item.parent() is panel._index[("topic", "t1")]


def test_skyline_cubes_populate_lazily(vp):
    panel = OutlinePanel(vp)
    panel.refresh(force=True)
    cluster = panel._index[("cluster", 0)]
    assert cluster.childCount() == 0                   # collapsed -> no rows
    cluster.setExpanded(True)
    texts = [cluster.child(j).text(0) for j in range(cluster.childCount())]
    assert texts == [f"Cube {j + 1}" for j in range(5)]
    assert panel._index[("cluster", 1)].childCount() == 0   # empty cluster


# ------------------------------------------------------------- two-way select
def test_clicking_a_row_selects_through_the_viewport(vp):
    panel = OutlinePanel(vp)
    panel.refresh(force=True)
    panel.tree.setCurrentItem(panel._index[("topic", "t2")])
    assert vp.picked[-1] == ("topic", "t2")
    node = vp.asset_nodes[0]
    panel.tree.setCurrentItem(panel._index[("asset", "a1")])
    assert vp.picked[-1] == ("asset", node)


def test_viewport_selection_highlights_the_row(vp):
    panel = OutlinePanel(vp)
    panel.refresh(force=True)
    vp._select_at(("topic", "t1"))
    assert panel.tree.currentItem().text(0) == "Characters"
    # a cube in a collapsed cluster still lands on its Skyline row
    vp._select_at(("filler", (0, 2)))
    assert panel.tree.currentItem().data(0, R_DESC) == ("cluster", 0)


def test_activating_a_row_flies_the_camera(vp):
    panel = OutlinePanel(vp)
    panel.refresh(force=True)
    panel._on_item_activated(panel._index[("asset", "a1")], 0)
    assert vp.picked[-1][0] == "asset"
    assert vp.flew == 1


def test_renames_propagate_on_the_next_poll(vp):
    panel = OutlinePanel(vp)
    panel.refresh(force=True)
    vp.topics[1]["message"] = "Renamed"
    assert scene_signature(vp) != panel._signature
    panel.refresh()                                    # no force: signature moved
    assert panel._index[("topic", "t2")].text(0) == "Renamed"


# ------------------------------------------------------------------ test scene
@pytest.mark.skipif(not MONKEYPAW.exists(), reason="monkeyPaw.json fixture")
def test_monkeypaw_scene_outlines_by_assigned_text():
    from mindmap.assets.manifest import normalize
    from mindmap.entities import AssetEntity, TopicEntity

    scene = decode_scene(json.loads(MONKEYPAW.read_text(encoding="utf-8-sig")))
    topics = [TopicEntity(t) for t in scene["topics"]]
    assets = []
    for e in normalize(scene["assets"]):
        node = AssetEntity(e)
        node["state"] = "ready"
        assets.append(node)
    vp = FakeViewport(topics=topics, links=scene["links"],
                      fillers=scene["fillers"], assets=assets)
    panel = OutlinePanel(vp)
    panel.refresh(force=True)
    names = [t for t, d in _rows(panel) if d[0] in ("topic", "asset")]
    assert "Characters" in names
    for want in ("Cemetery Plot", "Parlour Room Chess Game", "Main House",
                 "Enterance Hall"):
        assert want in names, want
    # every asset row is message-named: no "Asset n" fallbacks needed here
    assert not any(n.startswith("Asset ") for n in names)
    # skyline: 3 clusters, 470 + 500 + 500 cubes, cube rows fall back by type
    counts = [t for t, d in _rows(panel) if d[0] == "cluster"]
    assert counts == ["Skyline 1  (470 cubes)", "Skyline 2  (500 cubes)",
                      "Skyline 3  (500 cubes)"]
    panel._populate_cluster(panel._index[("cluster", 2)], 2)
    assert panel._index[("cluster", 2)].child(0).text(0) == "Cube 1"


# ------------------------------------------------------------------- shell glue
def test_outliner_dock_spawns_floats_and_toggles(qapp):
    from mindmap.app.window import MainWindow

    win = MainWindow()
    d = win.outliner
    assert isinstance(d, OutlinerDock) and d.isHidden()
    win.act_outliner()                                 # spawn out of the window
    qapp.processEvents()                               # let the settle run
    assert not d.isHidden() and d.isFloating()
    assert d.windowFlags() & Qt.WindowMaximizeButtonHint
    assert d.windowFlags() & Qt.WindowMinimizeButtonHint
    win.act_outliner()                                 # and closes again
    assert d.isHidden()
    # the boot scene outlines itself: 4 topics, each text-named
    # (the boot map's own messages literally start with "Topic n —", the
    #  one-line fold is what proves text-naming vs fallback)
    rows = dict((desc, text) for text, desc in _rows(d.panel))
    assert rows[("group", "topic")].startswith("TOPICS  ·  4")
    assert rows[("topic", "topic1")] == "Topic 1 Edited Stuff"
    assert rows[("topic", "subtopic1")] == "SubTopic 1"


def test_view_menu_toggle_tracks_the_dock(qapp):
    from mindmap.app.window import MainWindow

    win = MainWindow()
    acts = [a for a in win.menuBar().actions() if a.text().startswith("&View")]
    view = acts[0].menu()
    toggle = next(a for a in view.actions() if "Outliner" in a.text())
    assert toggle.isCheckable() and win.outliner.isHidden()
    toggle.trigger()
    assert not win.outliner.isHidden() and toggle.isChecked()
    win.outliner.hide()
    assert not toggle.isChecked()                      # X/button stay in sync


# --------------------------------------------------------- keyboard routing
# The tree holds focus the moment a row is clicked; QAbstractItemView would
# normally eat 'w/e/r/...' for type-ahead and arrows for navigation, killing
# the viewport shortcuts (the bug this guards).

def _key(widget, qkey, text="", mods=Qt.KeyboardModifier.NoModifier):
    e = QKeyEvent(QEvent.Type.KeyPress, qkey, mods, text)
    widget.keyPressEvent(e)
    return e


@pytest.fixture
def win_open(qapp):
    from mindmap.app.window import MainWindow
    win = MainWindow()
    win.act_outliner()
    qapp.processEvents()
    return win


def test_bare_keymap_keys_reach_the_viewport_from_the_tree(win_open):
    tree = win_open.outliner.panel.tree
    vp = win_open.viewport
    assert _key(tree, Qt.Key.Key_W, "w").isAccepted()
    assert vp.gizmo.mode == "translate"
    assert _key(tree, Qt.Key.Key_S, "s").isAccepted()
    assert vp.select_mode is False
    # Delete applies to the current (tree-selected) topic
    assert vp._sel["kind"] == "topic"
    n = len(vp.topics)
    assert _key(tree, Qt.Key.Key_Delete, "").isAccepted()
    assert len(vp.topics) == n - 1


def test_navigation_keys_stay_in_the_tree(win_open):
    tree = win_open.outliner.panel.tree
    first = tree.topLevelItem(0).child(0)          # a topic row
    tree.setCurrentItem(first)
    assert tree.currentItem() is first
    _key(tree, Qt.Key.Key_Down, "")
    assert tree.currentItem() is not first         # arrows still navigate
    _key(tree, Qt.Key.Key_Right, "")               # and expand/collapse


def test_ctrl_chords_fire_from_the_outliner_tree(win_open):
    vp = win_open.viewport
    vp.add_topic("chord test", (1, 0, 0), True)    # one undo step
    before = len(vp.undo_stack)
    tree = win_open.outliner.panel.tree
    e = _key(tree, Qt.Key.Key_Z, "", Qt.KeyboardModifier.ControlModifier)
    assert e.isAccepted()
    assert len(vp.undo_stack) == before - 1 and vp.can_redo()
