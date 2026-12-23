"""Scene Outliner (app/outliner.py): naming rules, tree breakdown, sync.

The rules under test:
  * rows are Icon | Label | Type | Time columns in a QTreeWidget; linked
    topics nest under their parent, Type names the family (Topic / Sub-scene /
    GLB / Splat / Skyline / Cube) and Time carries the orange seek stamp,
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

from mindmap.app.outliner import (R_DESC, R_ICON, OutlinePanel, OutlinerDock,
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

    def __init__(self, topics=(), links=(), fillers=(), assets=(), plane=None):
        super().__init__()
        self.topics = list(topics)
        self.links = list(links)
        self.fillers = list(fillers)
        self.asset_nodes = list(assets)
        self.image_plane = plane           # §6.19 imagePlane record (or None)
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
        elif kind == "plane":
            obj = sel[1]
            uid = sel[1].get("uid")
        elif kind == "filler":
            obj = self.fillers[filler[0]]["cubes"][filler[1]]
        self._sel = {"kind": kind, "uid": uid, "obj": obj, "filler": filler,
                     "adapter": None}
        self.selection_changed.emit()
        return f"selected {kind}" if kind else None

    def frame_selection(self):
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
            out.append((child.text(2), child.data(0, R_DESC)))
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
    texts = [cluster.child(j).text(2) for j in range(cluster.childCount())]
    assert texts == [f"Cube {j + 1}" for j in range(5)]
    assert panel._index[("cluster", 1)].childCount() == 0   # empty cluster


# ------------------------------------------- tree | Icon | Label | Type | Time
def test_tree_has_five_named_columns(vp):
    panel = OutlinePanel(vp)
    assert panel.tree.columnCount() == 5
    labels = [panel.tree.headerItem().text(c) for c in range(5)]
    assert labels == ["", "Icon", "Label", "Type", "Time"]


def test_type_column_names_each_family(vp):
    vp.topics[0]["subscene"] = "chars/Cave.json"       # portal owner
    vp.topics[1]["time"] = 83.0                        # seekable
    vp.asset_nodes[1]["kind"] = "splat"
    panel = OutlinePanel(vp)
    panel.refresh(force=True)
    assert panel._index[("topic", "t1")].text(3) == "Sub-scene"
    assert panel._index[("topic", "t2")].text(3) == "Topic"
    assert panel._index[("asset", "a1")].text(3) == "GLB"
    assert panel._index[("asset", "a2")].text(3) == "Splat"
    assert panel._index[("cluster", 0)].text(3) == "Skyline"
    panel._populate_cluster(panel._index[("cluster", 0)], 0)
    assert panel._index[("cluster", 0)].child(0).text(3) == "Cube"
    # the seek stamp moved from the badge column into the Time column
    assert panel._index[("topic", "t2")].text(4) == "▶ 1:23"
    assert panel._index[("topic", "t1")].text(4) == ""


def test_icon_column_glyph_differentiates_families(vp):
    from mindmap.app.outliner import R_ICON, row_visual

    vp.topics[0]["subscene"] = "chars/Cave.json"
    vp.asset_nodes[0]["kind"] = "splat"
    panel = OutlinePanel(vp)
    panel.refresh(force=True)
    for desc in [("topic", "t1"), ("topic", "t2"), ("asset", "a1"),
                 ("asset", "a3"), ("cluster", 0)]:
        icon = panel._index[desc].data(1, R_ICON)
        assert icon is not None and not icon.isNull(), desc
    icons = {row_visual(k, n)[0] for k, n in (
        ("topic", {"subscene": "a"}), ("topic", {}), ("asset", {"kind": "splat"}),
        ("asset", {"kind": "glb"}), ("plane", {}), ("cluster", None),
        ("filler", None))}
    assert len(icons) == 7                             # seven distinct glyphs


def test_glyph_icons_keep_transparent_margins(vp):
    """Regression: wrapping the painted pixmap straight into QIcon at exactly
    the style icon size made the tree paint an uninitialized white box."""
    panel = OutlinePanel(vp)
    panel.refresh(force=True)
    img = panel._index[("topic", "t2")].data(1, R_ICON).pixmap(16, 16).toImage()
    assert img.hasAlphaChannel()
    assert img.pixelColor(0, 0).alpha() == 0           # corner is clear, not white
    assert img.pixelColor(8, 8).alpha() > 200          # glyph body is opaque


def test_glyph_delegate_paints_the_icon_column(vp, qapp):
    """End-to-end: the family glyph must land on the VIEWPORT pixels of the
    dedicated Icon column. The windowsvista style silently drops
    DecorationRole icons under a QSS'd tree (the 'no icons at all' report),
    which the _GlyphDelegate bypasses."""
    from mindmap.app.outline_data import OUTLINER_QSS

    panel = OutlinePanel(vp)
    panel.setStyleSheet(OUTLINER_QSS)
    panel.resize(360, 260)
    panel.show()
    panel.refresh(force=True)
    qapp.processEvents()
    img = panel.tree.viewport().grab().toImage()
    idx = panel.tree.indexFromItem(panel._index[("asset", "a1")], 1)
    r = panel.tree.visualRect(idx)
    near = lambda c: abs(c.red() - 0x58) < 70 and abs(c.green() - 0xc9) < 70 \
        and abs(c.blue() - 0x7b) < 70 and c.green() > c.red() + 30
    hit = sum(1 for dy in range(max(1, r.height())) for dx in range(max(1, r.width()))
              if near(img.pixelColor(r.x() + dx, r.y() + dy)))
    assert hit >= 6, f"GLB glyph not painted in Icon column ({hit} px)"
    panel.deleteLater()


def test_columns_are_user_resizable(vp):
    from PySide6.QtWidgets import QHeaderView

    panel = OutlinePanel(vp)
    hdr = panel.tree.header()
    assert all(hdr.sectionResizeMode(c) == QHeaderView.Interactive
               for c in range(4))
    assert hdr.stretchLastSection()


def test_branch_cells_stay_dark(vp, qapp):
    """Regression: styling `::branch` in QSS made the style engine paint every
    expand-arrow cell as a solid white box (the 'white icons' report)."""
    from mindmap.app.outline_data import OUTLINER_QSS

    panel = OutlinePanel(vp)
    panel.setStyleSheet(OUTLINER_QSS)
    panel.resize(360, 260)
    panel.show()
    panel.refresh(force=True)
    qapp.processEvents()
    img = panel.tree.viewport().grab().toImage()
    for desc in [("group", "topic"), ("topic", "t1")]:   # both expandable
        r = panel.tree.visualItemRect(panel._index[desc])
        rows = max(1, r.height())
        white = sum(1 for dy in range(rows) for dx in range(14)
                    if (c := img.pixelColor(r.x() + dx, r.y() + dy)).lightness() > 235
                    and c.saturation() < 30)
        assert white < rows * 14 * 0.4, desc
    panel.deleteLater()


def test_rows_with_children_get_a_shaded_band(vp):
    from PySide6.QtGui import QColor
    from mindmap.app.outliner import PARENT_BG

    panel = OutlinePanel(vp)
    panel.refresh(force=True)
    shaded = {d: panel._index[d].background(1).color() == QColor(PARENT_BG)
              for d in [("group", "topic"), ("topic", "t1"), ("topic", "t2"),
                        ("cluster", 0), ("cluster", 1), ("asset", "a1")]}
    assert shaded[("group", "topic")]                  # group headers
    assert shaded[("topic", "t1")]                     # has the linked child
    assert not shaded[("topic", "t2")]                 # leaf
    assert shaded[("cluster", 0)]                      # 5 cubes waiting
    assert not shaded[("cluster", 1)]                  # empty cluster
    assert not shaded[("asset", "a1")]


def test_signature_notices_portals_and_asset_kinds(vp):
    panel = OutlinePanel(vp)
    panel.refresh(force=True)
    vp.asset_nodes[0]["kind"] = "splat"
    assert scene_signature(vp) != panel._signature
    del vp.asset_nodes[0]["kind"]
    vp.topics[0]["subscene"] = "chars/Cave.json"
    panel.refresh()
    assert panel._index[("topic", "t1")].text(3) == "Sub-scene"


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
    assert panel.tree.currentItem().text(2) == "Characters"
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
    assert panel._index[("topic", "t2")].text(2) == "Renamed"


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
    # skyline: 3 clusters, 466 + 500 + 500 cubes, cube rows fall back by type
    counts = [t for t, d in _rows(panel) if d[0] == "cluster"]
    assert counts == ["Skyline 1  (466 cubes)", "Skyline 2  (500 cubes)",
                      "Skyline 3  (500 cubes)"]
    panel._populate_cluster(panel._index[("cluster", 2)], 2)
    assert panel._index[("cluster", 2)].child(0).text(2) == "Cube 1"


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


# ------------------------------------------------------ imagePlane rows (§6.19)
PLANE = {"uid": "p1", "name": "snapshot.png", "file": "shots/snapshot.png",
         "opacity": 0.4, "visible": True, "w": 3840, "h": 2160}


def test_camera_group_nests_the_image_plane(vp):
    vp.image_plane = dict(PLANE)
    panel = OutlinePanel(vp)
    panel.refresh(force=True)
    grp, item = panel._index[("group", "camera")], panel._index[("plane", "p1")]
    assert grp.text(2).startswith("CAMERA")
    assert grp.child(0) is item                     # child of the camera node
    assert item.text(2) == "snapshot.png"           # row name == PNG name
    assert item.text(3) == "Image Plane"
    assert not item.data(1, R_ICON).isNull()        # the dedicated glyph
    assert "3840" in item.toolTip(2) and "40%" in item.toolTip(2)


def test_image_plane_row_selects_two_ways(vp):
    vp.image_plane = dict(PLANE)
    panel = OutlinePanel(vp)
    panel.refresh(force=True)
    panel.tree.setCurrentItem(panel._index[("plane", "p1")])
    assert vp.picked[-1] == ("plane", vp.image_plane)
    vp._select_at(("plane", vp.image_plane))        # viewport -> row sync back
    assert panel.tree.currentItem().data(0, R_DESC) == ("plane", "p1")


def test_hidden_plane_row_is_muted_and_signature_tracks_identity(vp):
    panel = OutlinePanel(vp)                        # no plane: empty Camera group
    panel.refresh(force=True)
    assert ("group", "camera") in panel._index and ("plane", "p1") not in panel._index
    vp.image_plane = dict(PLANE)
    assert scene_signature(vp) != panel._signature  # the poll sees the add
    panel.refresh()
    assert not panel._index[("plane", "p1")].font(2).italic()
    vp.image_plane["visible"] = False
    panel.refresh()                                 # muted styling when hidden
    assert panel._index[("plane", "p1")].font(2).italic()
