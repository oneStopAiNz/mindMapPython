"""Scene Outliner — presentation data + pure helpers (no widget classes).

Split out of ``app/outliner.py`` (which owns the QWidgets) so each module stays
under the 500-line cap and separates *what a row looks like* (naming rules,
colours, badges, the scene signature that drives rebuilds) from *how the tree is
built and wired*. ``app/outliner.py`` re-imports every name here, so callers and
tests keep importing from ``mindmap.app.outliner`` unchanged.
"""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QIcon, QPainter, QPixmap

# The dock paints itself dark-on-dark to match the shell; the tree rows carry
# per-kind colour as their 8px bullet.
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
QTreeWidget#outlineTree::branch { background: transparent; }
QScrollBar:vertical { background: #14161a; width: 8px; }
QScrollBar::handle:vertical { background: #2a3038; border-radius: 4px; min-height: 24px; }
QScrollBar::add-line, QScrollBar::sub-line { height: 0; }
#outlineFoot { color: #6f7b88; font-size: 11px; padding: 3px 10px 5px 10px; }
"""

TYPE_COLORS = {"topic": "#5d9cec", "asset": "#58c97b", "filler": "#8b939c",
               "cluster": "#6b7480", "group": None}

# §6.14: the seek badge is drawn in orange so a seekable topic pops.
SEEK_BADGE_COLOR = "#ff8c1a"

# Tree item payloads: R_DESC carries the selection descriptor tuple,
# R_POP marks an expanded-out (filled) skyline cluster.
R_DESC = Qt.UserRole
R_POP = Qt.UserRole + 1

_KIND_LABEL = {"topic": "Topic", "asset": "Asset", "filler": "Cube",
               "cluster": "Skyline"}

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
        icon = QIcon(pix)
        _DOT_CACHE[hexcolor] = icon
    return icon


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
    topics = tuple((t.get("uid"), one_line(t.get("message")), t.get("time"))
                   for t in getattr(vp, "topics", ()))
    links = tuple(sorted((str(l.get("a")), str(l.get("b")))
                         for l in getattr(vp, "links", ())))
    assets = tuple((n.get("uid"), n.get("name"), one_line(n.get("message")),
                    n.get("state"), bool(n.get("visible", True)))
                   for n in getattr(vp, "asset_nodes", ()))
    fillers = tuple(len(c.get("cubes") or ()) for c in getattr(vp, "fillers", ()))
    return (topics, links, assets, fillers)
