"""Scene Outliner — presentation data + pure helpers (no widget classes).

Split out of ``app/outliner.py`` (which owns the QWidgets) so each module stays
under the 500-line cap and separates *what a row looks like* (naming rules,
colours, badges, the scene signature that drives rebuilds) from *how the tree is
built and wired*. ``app/outliner.py`` re-imports every name here, so callers and
tests keep importing from ``mindmap.app.outliner`` unchanged.
"""

from __future__ import annotations

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import (
    QColor, QFont, QIcon, QPainter, QPen, QPixmap, QPolygonF,
)

# The dock paints itself dark-on-dark to match the shell; the tree rows carry
# per-kind glyphs in the Icon column. NB: deliberately NO `::branch` rule —
# once the stylesheet engine sees one, it paints every expand-arrow cell as a
# solid white box; unstyled, the native arrows sit on the dark base fine.
OUTLINER_QSS = """
QDockWidget#outlinerDock { color: #9db3c8; font-weight: 600; }
QDockWidget#outlinerDock::title {
    background: #1b1e23; padding: 5px 10px;
    border-bottom: 1px solid #26292f;
}
QDockWidget#outlinerDock::close-button:hover,
QDockWidget#outlinerDock::float-button:hover { background: #2f7bff; border-radius: 3px; }
#outlinerPanel, #outlinerPanel QWidget { background: #14161a; }
QTreeWidget#outlineTree {
    background: #14161a; color: #d7dce2; border: none; outline: none;
    font-size: 13px; padding: 4px 6px;
}
QTreeWidget#outlineTree::item:hover { background: #1d2530; border-radius: 4px; }
QTreeWidget#outlineTree::item:selected { background: #24405f; color: #eaf2ff;
                                         border-radius: 4px; }
QTreeWidget#outlineTree QHeaderView { background: #14161a; border: none; }
QTreeWidget#outlineTree QHeaderView::section {
    background: #1b1e23; color: #7f8b99; font-size: 11px; font-weight: 600;
    padding: 3px 6px; border: none; border-bottom: 1px solid #26292f;
}
QTreeWidget#outlineTree::item:alternate { background: #171a1f; }
QScrollBar:vertical { background: #14161a; width: 8px; }
QScrollBar::handle:vertical { background: #2a3038; border-radius: 4px; min-height: 24px; }
QScrollBar::add-line, QScrollBar::sub-line { height: 0; }
#outlineFoot { color: #6f7b88; font-size: 11px; padding: 3px 10px 5px 10px; }
"""

TYPE_COLORS = {"topic": "#5d9cec", "asset": "#58c97b", "filler": "#8b939c",
               "cluster": "#6b7480", "group": None}

# Column-0 glyphs differentiate the item families: sub-scene portals ride a
# teal ring, Gaussian splats a purple diamond, GLBs an outlined cube, the
# skyline clusters their own silhouette — and the imagePlane a framed-picture
# glyph in amber (it hides the world behind it, so it reads like a screen).
SPLAT_COLOR = "#b57cee"
PORTAL_COLOR = "#2fd4c4"
PLANE_COLOR = "#e8b45a"
ZONE_COLOR = "#4fd6e8"          # trigger zones: the preview's armed cyan

# Rows that carry children (group headers, nested topics, populated skyline
# clusters) get a distinct background band so branches read as containers.
PARENT_BG = "#1d2733"

# §6.21: an entity hidden with `h` keeps its family glyph but drawn faded and
# SLASHED through — the Icon column alone tells visible from hidden.
OFF_ALPHA = 0.4
OFF_SLASH = "#c2cad4"


def shade_parent(item: "QTreeWidgetItem", cols: int = 5) -> None:
    for c in range(cols):
        item.setBackground(c, QColor(PARENT_BG))


def style_tree_columns(tree) -> None:
    """Outliner columns: [tree | Icon | Label | Type | Time]. Column 0 is the
    QTreeView branch/indent column (arrows only, no decorations). Every other
    section is user-resizable and the last one absorbs leftover width. The
    Icon column is pixel-fixed so the glyph line stays perfectly aligned at
    any nesting depth."""
    from PySide6.QtWidgets import QHeaderView
    tree.setColumnCount(5)
    tree.setHeaderLabels(["", "Icon", "Label", "Type", "Time"])
    hdr = tree.header()
    hdr.setSectionResizeMode(QHeaderView.Interactive)
    hdr.setStretchLastSection(True)
    hdr.setMinimumSectionSize(24)
    for col, w in enumerate((30, 26, 220, 84, 72)):
        tree.setColumnWidth(col, w)

# §6.14: the seek badge is drawn in orange so a seekable topic pops.
SEEK_BADGE_COLOR = "#ff8c1a"

# Tree item payloads: R_DESC carries the selection descriptor tuple,
# R_POP marks an expanded-out (filled) skyline cluster, R_ICON the family
# glyph painted by outline_view._GlyphDelegate (kept OUT of DecorationRole:
# windowsvista drops style-drawn icons under a QSS'd tree).
R_DESC = Qt.UserRole
R_POP = Qt.UserRole + 1
R_ICON = Qt.UserRole + 2

_KIND_LABEL = {"topic": "Topic", "asset": "Asset", "filler": "Cube",
               "cluster": "Skyline", "plane": "Image Plane", "zone": "Zone"}

_DOT_CACHE: dict[str, QIcon] = {}


def _dot_icon(hexcolor: str) -> QIcon:
    icon = _DOT_CACHE.get(hexcolor)
    if icon is None:
        pix = QPixmap(12, 12)
        pix.fill(Qt.transparent)
        p = QPainter(pix)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(hexcolor))
        p.drawEllipse(2, 2, 8, 8)
        p.end()
        icon = QIcon(pix.copy())
        _DOT_CACHE[hexcolor] = icon
    return icon


def _bold(font) -> QFont:
    f = QFont(font)
    f.setBold(True)
    return f


_ICON_CACHE: dict[str, QIcon] = {}


def _icon(name: str, color: str, hidden: bool = False) -> QIcon:
    """One 16px row glyph (dot | portal | cube | splat | skyline | square |
    plane), cached per (shape, colour, hidden) — the Icon column's whole
    alphabet. hidden=True keeps the family shape faded under a diagonal slash
    so an entity hidden with `h` still shows WHICH kind it is (§6.21)."""
    key = f"{name}:{color}{':off' if hidden else ''}"
    icon = _ICON_CACHE.get(key)
    if icon is not None:
        return icon
    pix = QPixmap(16, 16)
    pix.fill(Qt.transparent)
    p = QPainter(pix)
    p.setRenderHint(QPainter.Antialiasing)
    c = QColor(color)
    if hidden:
        c.setAlphaF(OFF_ALPHA)
    if name == "dot":                        # plain topic
        p.setPen(Qt.NoPen)
        p.setBrush(c)
        p.drawEllipse(4, 4, 8, 8)
    elif name == "portal":                   # topic/asset owning a subscene
        p.setPen(Qt.NoPen)
        p.setBrush(c)
        p.drawEllipse(6, 6, 4, 4)
        p.setPen(QPen(QColor(PORTAL_COLOR), 1.6))
        p.setBrush(Qt.NoBrush)
        p.drawEllipse(2, 2, 12, 12)
    elif name == "cube":                     # GLB model (wire box)
        p.setPen(QPen(c, 1.4))
        p.setBrush(Qt.NoBrush)
        p.drawRect(3, 5, 7, 7)
        for x1, y1, x2, y2 in ((3, 5, 6, 2), (10, 5, 13, 2), (10, 12, 13, 9),
                               (6, 2, 13, 2), (13, 2, 13, 9)):
            p.drawLine(int(x1), int(y1), int(x2), int(y2))
    elif name == "splat":                    # Gaussian splat capture
        p.setPen(Qt.NoPen)
        p.setBrush(c)
        p.drawPolygon(QPolygonF([QPointF(8, 1.5), QPointF(14.5, 8),
                                 QPointF(8, 14.5), QPointF(1.5, 8)]))
        p.setBrush(QColor("#14161a"))
        p.drawEllipse(7, 7, 3, 3)
    elif name == "skyline":                  # filler cluster
        p.setPen(Qt.NoPen)
        p.setBrush(c)
        p.drawRect(2, 8, 3, 6)
        p.drawRect(6, 4, 3, 10)
        p.drawRect(10, 6, 3, 8)
    elif name == "plane":                    # imagePlane (camera backdrop)
        p.setPen(QPen(c, 1.4))               # framed picture: border + sun + peaks
        p.setBrush(QColor("#14161a"))
        p.drawRect(2, 3, 12, 10)
        p.setPen(Qt.NoPen)
        p.setBrush(c)
        p.drawEllipse(4, 5, 3, 3)
        p.drawPolygon(QPolygonF([QPointF(3, 12), QPointF(7, 7.5),
                                 QPointF(10, 12)]))
        p.drawPolygon(QPolygonF([QPointF(8.5, 12), QPointF(11, 9),
                                 QPointF(13.5, 12)]))
    elif name == "zone":                     # trigger zone (§6.20): dashed box
        pen = QPen(c, 1.6)
        pen.setStyle(Qt.DashLine)
        p.setPen(pen)
        p.setBrush(Qt.NoBrush)
        p.drawRect(3, 3, 10, 10)
        p.setPen(QPen(c, 1.6))
        p.drawPoint(8, 8)
    else:                                    # "square" — one skyline cube
        p.setPen(Qt.NoPen)
        p.setBrush(c)
        p.drawRect(5, 5, 6, 6)
    if hidden:                               # slashed = not visible (§6.21)
        p.setPen(QPen(QColor(OFF_SLASH), 1.6))
        p.setBrush(Qt.NoBrush)
        p.drawLine(3, 13, 13, 3)
    p.end()
    # .copy() is load-bearing: QIcon(pix) whose pixmap is EXACTLY the style
    # icon size (16px) renders the raw uninitialized buffer as a white box;
    # copying forces a clean ARGB snapshot through the icon engine.
    icon = QIcon(pix.copy())
    _ICON_CACHE[key] = icon
    return icon


def row_visual(kind: str, node=None) -> tuple:
    """(icon, Type text, Time text) for an entity row. Assets split GLB/Splat
    on their manifest kind; a topic/asset carrying a "subscene" portal gets
    the ringed glyph and a Sub-scene type; stamped topics report their
    '▶ mm:ss' in the Time column (§6.14). An imagePlane (§6.19) always shows
    the framed-picture glyph and the 'Image Plane' type. Any entity hidden
    with `h` (§6.21) rides the same glyph faded under a slash."""
    n = node or {}
    off = not n.get("visible", True)
    if kind == "topic":
        if n.get("subscene"):
            return (_icon("portal", TYPE_COLORS["topic"], off), "Sub-scene",
                    topic_badge(n))
        return _icon("dot", TYPE_COLORS["topic"], off), "Topic", topic_badge(n)
    if kind == "asset":
        if n.get("kind") == "splat":
            return _icon("splat", SPLAT_COLOR, off), "Splat", ""
        return _icon("cube", TYPE_COLORS["asset"], off), "GLB", ""
    if kind == "plane":
        return _icon("plane", PLANE_COLOR, off), "Image Plane", ""
    if kind == "zone":
        return _icon("zone", ZONE_COLOR), "Zone", ""
    if kind == "cluster":
        return _icon("skyline", TYPE_COLORS["cluster"]), "Skyline", ""
    return _icon("square", TYPE_COLORS["filler"]), "Cube", ""


def one_line(value) -> str:
    """Collapsed, stripped display text (asset labels carry author newlines)."""
    return " ".join(str(value or "").split())


def count_label(n: int, word: str) -> str:
    return f"{n} {word if n == 1 else word + 's'}"


def display_name(text, kind: str, ordinal: int) -> str:
    """Assigned text wins; otherwise the node type plus a scene ordinal."""
    label = one_line(text)
    if label:
        return label
    return f"{_KIND_LABEL.get(kind, kind.title())} {int(ordinal)}"


def topic_badge(node) -> str:
    """§6.14: a seekable video-distill topic gets a '▶ mm:ss' badge (drawn in
    the orange badge column) so you can tell at a glance which rows jump to the
    source video. Returns '' when the node carries no timestamp."""
    tsec = node.get("time") if isinstance(node, dict) else None
    if tsec is None:
        return ""
    from mindmap.ai.timecode import format_tc
    return f"▶ {format_tc(tsec)}"


def scene_signature(vp) -> tuple:
    """Cheap identity of everything the tree displays — the poll compares
    this and rebuilds only when something actually changed (including a topic
    gaining/losing its seek timestamp)."""
    topics = tuple((t.get("uid"), one_line(t.get("message")), t.get("time"),
                    bool(t.get("subscene")), bool(t.get("visible", True)),
                    bool(t.get("locked", False)))
                   for t in getattr(vp, "topics", ()))
    links = tuple(sorted((str(l.get("a")), str(l.get("b")))
                         for l in getattr(vp, "links", ())))
    assets = tuple((n.get("uid"), n.get("name"), one_line(n.get("message")),
                    n.get("state"), bool(n.get("visible", True)),
                    bool(n.get("locked", False)),
                    n.get("kind"), bool(n.get("subscene")))
                   for n in getattr(vp, "asset_nodes", ()))
    fillers = tuple(len(c.get("cubes") or ()) for c in getattr(vp, "fillers", ()))
    plane = getattr(vp, "image_plane", None)          # §6.19: identity +
    planes = () if plane is None else ((              # visibility only — an
        plane.get("uid"), one_line(plane.get("name")),   # opacity tweak moves
        bool(plane.get("visible", True)),),)          # no row text or icon
    zones = tuple((r.get("uid"), one_line(r.get("name")),   # §6.20: boxed
                   bool(r.get("enabled", True)),             # zone rules (§6.20)
                   bool(r.get("locked", False)))             # + §6.23 lock
                  for r in (getattr(vp, "triggers", None) or ())
                  if isinstance(r, dict)
                  and (r.get("on") or {}).get("event") in ("zone", "click.zone")
                  and (r.get("on") or {}).get("bbox"))
    return (topics, links, assets, fillers, planes, zones)
