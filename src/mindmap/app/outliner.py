"""Scene Outliner — a slim, dockable element tree of the open scene.

Opens as its own small window spawned beside the main window (QDockWidget in
float mode): undocked it carries minimize/maximize buttons and resizes like a
normal window; dragging its title bar back over the main window docks it into
the layout, and it stays resizable there through the splitter. Nothing about
the 3D view changes until you click a row.

Tree model
    TOPICS      nested by link direction (parent -> children), so a topic with
                linked children breaks down exactly like a mind-map outline.
    3D ASSETS   one row per imported model (GLB or Gaussian splat);
                "· loading / · failed / · hidden"
                suffix states ride along, the row itself stays named.
    SKYLINE     the filler clusters; cluster rows expand lazily into cubes
                (a 1500-cube skyline costs nothing until someone opens it).

Row naming (the user-facing rule): the text assigned to the entity wins
("Characters", "Cemetery Plot"); entities with no text default to their type
plus a scene-wide ordinal — "Topic 3", "Asset 2", "Cube 117".

Selection is two-way: clicking a row routes through the same viewport
pick-apply path a mouse click uses (so the gizmo/wireframe story is
identical); any viewport selection highlights the row. A slow signature poll
keeps the tree honest after edits, loads and undo/redo without the viewport
having to notify anyone.
"""

from __future__ import annotations

from PySide6.QtCore import QEvent, QKeyCombination, Qt, QTimer
from PySide6.QtGui import QColor, QFont, QIcon, QPainter, QPixmap, QKeySequence
from PySide6.QtWidgets import (
    QApplication, QDockWidget, QHBoxLayout, QTreeWidget, QTreeWidgetItem,
    QVBoxLayout, QWidget, QLabel,
)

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


def _count(n: int, word: str) -> str:
    return f"{n} {word if n == 1 else word + 's'}"


def display_name(text, kind: str, ordinal: int) -> str:
    """Assigned text wins; otherwise the node type plus a scene ordinal."""
    label = one_line(text)
    if label:
        return label
    return f"{_KIND_LABEL.get(kind, kind.title())} {int(ordinal)}"


def scene_signature(vp) -> tuple:
    """Cheap identity of everything the tree displays — the poll compares
    this and rebuilds only when something actually changed."""
    topics = tuple((t.get("uid"), one_line(t.get("message")))
                   for t in getattr(vp, "topics", ()))
    links = tuple(sorted((str(l.get("a")), str(l.get("b")))
                         for l in getattr(vp, "links", ())))
    assets = tuple((n.get("uid"), n.get("name"), one_line(n.get("message")),
                    n.get("state"), bool(n.get("visible", True)))
                   for n in getattr(vp, "asset_nodes", ()))
    fillers = tuple(len(c.get("cubes") or ()) for c in getattr(vp, "fillers", ()))
    return (topics, links, assets, fillers)


def _trigger_menu_chord(mw, e) -> bool:
    """Match a pressed Ctrl-combo against the main window's menu QActions and
    trigger the winner. While the outliner FLOATS it is a second window, and
    Qt only delivers WindowShortcut menu actions inside their own window's
    focus scope - so app chords (Ctrl+Z, Ctrl+D, Ctrl+G, ...) are matched
    here against the menu bar, its single source of truth. Docked, the
    shortcut system already consumed the key before this code sees it; a
    NoMatch falls through to the tree untouched."""
    combo = QKeyCombination(e.modifiers(), Qt.Key(int(e.key())))
    for top in mw.menuBar().actions():
        menu = top.menu()
        if menu is None:
            continue
        stack = [menu]
        while stack:
            m = stack.pop()
            for act in m.actions():
                sub = act.menu()
                if sub is not None:
                    stack.append(sub)
                    continue
                sc = act.shortcut()
                if sc.isEmpty() or not act.isEnabled():
                    continue
                if sc.matches(combo) == QKeySequence.SequenceMatch.ExactMatch:
                    act.trigger()
                    return True
    return False


class _OutlineTree(QTreeWidget):
    """Tree that keeps the viewport's shortcuts alive while it holds focus.

    QAbstractItemView eats single-letter keys for item type-ahead and arrows
    for navigation - exactly the keys the app keymap owns (`w/e/r/s/f/...`).
    Docked, the tree sits inside the main window's focus chain, so a key the
    tree accepts never reaches MainWindow.keyPressEvent. Hand every press to
    the main window FIRST: accepted (a global shortcut fired) means the tree
    stays out of it; ignored means the key is genuinely the tree's own
    navigation (Up/Down/Left/Right/Enter/Esc). Ctrl-chords go through the
    menu-bar matcher (see _trigger_menu_chord) instead.
    """

    def __init__(self, panel: "OutlinePanel"):
        super().__init__(panel)
        self._panel = panel

    def keyPressEvent(self, e):
        mw = self._panel.viewport.window()
        if not hasattr(mw, "keymap"):
            return super().keyPressEvent(e)
        if e.modifiers() & Qt.ControlModifier:
            if _trigger_menu_chord(mw, e):
                e.accept()
                return
        else:
            mw.keyPressEvent(e)
            if e.isAccepted():
                return
        super().keyPressEvent(e)


class OutlinePanel(QWidget):
    """The outliner body: group headers, entity rows, two-way selection."""

    def __init__(self, viewport, parent=None):
        super().__init__(parent)
        self.setObjectName("outlinerPanel")
        self.viewport = viewport
        self._updating = False
        self._signature: tuple | None = None
        self._expanded_clusters: set[int] = set()
        self._index: dict[tuple, QTreeWidgetItem] = {}

        self.tree = _OutlineTree(self)
        self.tree.setObjectName("outlineTree")
        self.tree.setHeaderHidden(True)
        self.tree.setColumnCount(1)
        self.tree.setIndentation(14)
        self.tree.setSelectionBehavior(QTreeWidget.SelectRows)
        self.tree.setUniformRowHeights(True)
        self.tree.setAnimated(True)
        self.tree.currentItemChanged.connect(self._on_current_changed)
        self.tree.itemActivated.connect(self._on_item_activated)
        self.tree.itemExpanded.connect(self._on_expanded)
        self.tree.itemCollapsed.connect(self._on_collapsed)

        row = QHBoxLayout()
        row.setContentsMargins(0, 0, 0, 0)
        self.count_label = QLabel("", self)
        self.count_label.setObjectName("outlineFoot")
        hint = QLabel("click = select · dbl-click = fly", self)
        hint.setObjectName("outlineFoot")
        row.addWidget(self.count_label)
        row.addStretch(1)
        row.addWidget(hint)

        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)
        lay.addWidget(self.tree, 1)
        lay.addLayout(row)

        sig = getattr(viewport, "selection_changed", None)
        if sig is not None:
            sig.connect(self._sync_from_viewport)
        # slow scene-poll: only runs while the panel is on screen
        self._timer = QTimer(self)
        self._timer.setInterval(300)
        self._timer.timeout.connect(self.refresh)

    # ------------------------------------------------------------------ lifecycle
    def showEvent(self, e):
        super().showEvent(e)
        self._timer.start()
        self.refresh(force=True)

    def hideEvent(self, e):
        self._timer.stop()
        super().hideEvent(e)

    def refresh(self, force: bool = False):
        sig = scene_signature(self.viewport)
        if force or sig != self._signature:
            self._signature = sig
            self._rebuild()

    # ------------------------------------------------------------------- build
    def _group_row(self, parent, title: str, count: int, kind: str) -> QTreeWidgetItem:
        it = QTreeWidgetItem(parent, [f"{title.upper()}  ·  {count}"])
        f = QFont(it.font(0))
        f.setBold(True)
        f.setLetterSpacing(QFont.AbsoluteSpacing, 0.6)
        it.setFont(0, f)
        it.setForeground(0, QColor("#7f8b99"))
        it.setFlags(it.flags() & ~Qt.ItemIsSelectable)
        it.setData(0, R_DESC, ("group", kind))
        it.setExpanded(True)
        self._index[("group", kind)] = it
        return it

    def _row(self, parent, text: str, desc: tuple, kind: str, *,
             tip: str = "", muted: bool = False) -> QTreeWidgetItem:
        it = QTreeWidgetItem(parent, [text])
        icon = TYPE_COLORS.get(kind)
        if icon:
            it.setIcon(0, _dot_icon(icon))
        it.setData(0, R_DESC, desc)
        if tip:
            it.setToolTip(0, tip)
        if muted:
            f = QFont(it.font(0))
            f.setItalic(True)
            it.setFont(0, f)
            it.setForeground(0, QColor("#6b7480"))
        self._index[desc] = it
        return it

    def _rebuild(self):
        vp = self.viewport
        topics = list(getattr(vp, "topics", []))
        links = list(getattr(vp, "links", []))
        assets = list(getattr(vp, "asset_nodes", []))
        fillers = list(getattr(vp, "fillers", []))

        tree = self.tree
        self._updating = True
        tree.blockSignals(True)
        tree.clear()
        self._index.clear()

        # ---- Topics, nested by link direction (parent -> child) -------------
        g = self._group_row(tree, "Topics", len(topics), "topic")
        kids: dict = {}
        has_child: set = set()
        for l in links:
            if l.get("a") is not None and l.get("b") is not None:
                kids.setdefault(l["a"], []).append(l["b"])
                has_child.add(l["b"])
        by_uid = {t.get("uid"): (i, t) for i, t in enumerate(topics)}
        seen: set = set()

        def add_topic(item_tuple, parent_item):
            i, t = item_tuple
            uid = t.get("uid")
            if uid in seen:
                return None                      # link cycle guard
            seen.add(uid)
            pos = t.get("pos", ())
            tip = (f"uid  {uid}\nmessage  {one_line(t.get('message')) or '(none)'}"
                   f"\npos  {' '.join(f'{float(v):.0f}' for v in pos) if pos else '-'}")
            row = self._row(parent_item,
                            display_name(t.get("message"), "topic", i + 1),
                            ("topic", uid), "topic", tip=tip)
            for cu in kids.get(uid, ()):
                ct = by_uid.get(cu)
                if ct is not None:
                    add_topic(ct, row)
            row.setExpanded(True)
            return row

        for idx, t in enumerate(topics):
            if t.get("uid") not in has_child:
                add_topic((idx, t), g)
        for idx, t in enumerate(topics):          # cycle remnants, kept flat
            if t.get("uid") not in seen:
                add_topic((idx, t), g)

        # ---- 3D assets (GLB + splats) -----------------------------------------
        g = self._group_row(tree, "3D Assets", len(assets), "asset")
        for i, n in enumerate(assets):
            state = n.get("state")
            suffix = ("" if state == "ready"
                      else " · loading" if state == "pending" else " · failed")
            if not n.get("visible", True):
                suffix += " · hidden"
            tip = (f"{n.get('file', '')}\nstate  {state}"
                   f"\nmessage  {one_line(n.get('message')) or '(none)'}")
            self._row(g, display_name(n.get("message"), "asset", i + 1) + suffix,
                      ("asset", n.get("uid")), "asset",
                      tip=tip, muted=state != "ready" or not n.get("visible", True))

        # ---- Skyline fillers (lazy cube rows) --------------------------------
        g = self._group_row(tree, "Skyline", len(fillers), "cluster")
        for ci, cl in enumerate(fillers):
            n = len(cl.get("cubes") or ())
            row = self._row(g, f"Skyline {ci + 1}  ({n} cubes)",
                            ("cluster", ci), "cluster",
                            tip=f"filler cluster {ci}\n{n} cubes")
            row.setChildIndicatorPolicy(QTreeWidgetItem.ShowIndicator)
            row.setData(0, R_POP, False)
            if ci in self._expanded_clusters:
                self._populate_cluster(row, ci)
                row.setExpanded(True)

        cubes = sum(len(c.get("cubes") or ()) for c in fillers)
        self.count_label.setText(f"{_count(len(topics), 'topic')} · "
                                 f"{_count(len(assets), 'asset')} · "
                                 f"{_count(cubes, 'cube')}")
        tree.blockSignals(False)
        self._updating = False
        self._sync_from_viewport()

    def _populate_cluster(self, item: QTreeWidgetItem, ci: int):
        if item.data(0, R_POP):
            return
        try:
            cubes = self.viewport.fillers[ci]["cubes"]
        except (IndexError, KeyError, TypeError):
            return
        for j, q in enumerate(cubes or ()):
            pos = q.get("pos", ())
            tip = (" ".join(f"{float(v):.0f}" for v in pos) if pos else "")
            self._row(item, display_name(q.get("message"), "filler", j + 1),
                      ("filler", ci, j), "filler", tip=tip, muted=True)
        item.setData(0, R_POP, True)

    # ----------------------------------------------------------- user gestures
    def _resolve(self, desc: tuple):
        """Descriptor -> a viewport pick result, or None when stale."""
        vp = self.viewport
        kind = desc[0]
        if kind == "topic":
            return desc if vp._topic(desc[1]) is not None else None
        if kind == "asset":
            node = next((n for n in getattr(vp, "asset_nodes", ())
                         if n.get("uid") == desc[1]), None)
            return ("asset", node) if node is not None else None
        if kind == "filler":
            try:
                vp.fillers[desc[1]]["cubes"][desc[2]]
            except (IndexError, KeyError, TypeError):
                return None
            return ("filler", (desc[1], desc[2]))
        return None

    def _apply_desc(self, desc: tuple) -> bool:
        sel = self._resolve(desc)
        if sel is None:
            return False
        msg = self.viewport._select_at(sel)
        if msg:
            self.viewport.on_status(msg)
        return True

    def _on_current_changed(self, cur, _prev):
        if self._updating or cur is None:
            return
        desc = cur.data(0, R_DESC)
        kind = desc[0] if desc else None
        if kind == "group":
            return
        if kind == "cluster":
            cur.setExpanded(True)
            return
        self._apply_desc(desc)

    def _on_item_activated(self, cur, _col):
        """Double-click / Enter: select, then fly the camera like a viewport
        double-click would."""
        if cur is None:
            return
        desc = cur.data(0, R_DESC)
        kind = desc[0] if desc else None
        if kind in (None, "group", "cluster"):
            cur.setExpanded(not cur.isExpanded())
            return
        if not self._apply_desc(desc):
            return
        fn = getattr(self.viewport, "focus_selection", None)
        if fn is not None and fn() is not None:
            self.viewport.on_status(f"outliner fly-to {cur.text(0)}")

    def _on_expanded(self, item):
        desc = item.data(0, R_DESC) if item else None
        if desc and desc[0] == "cluster":
            self._expanded_clusters.add(desc[1])
            self._populate_cluster(item, desc[1])

    def _on_collapsed(self, item):
        desc = item.data(0, R_DESC) if item else None
        if desc and desc[0] == "cluster":
            self._expanded_clusters.discard(desc[1])

    # ----------------------------------------------------- viewport -> tree sync
    def _sync_from_viewport(self):
        if self._updating:
            return
        s = getattr(self.viewport, "_sel", None) or {}
        kind = s.get("kind")
        key = None
        if kind == "topic" and s.get("uid") is not None:
            key = ("topic", s["uid"])
        elif kind == "asset":
            obj = s.get("obj")
            key = ("asset", obj.get("uid")) if obj is not None else None
        elif kind == "filler" and s.get("filler"):
            ci, idx = s["filler"]
            key = ("filler", ci, idx) if ("filler", ci, idx) in self._index \
                else ("cluster", ci)
        self._updating = True
        self.tree.blockSignals(True)
        item = self._index.get(key) if key is not None else None
        self.tree.setCurrentItem(item)
        if item is not None:
            self.tree.scrollToItem(item)
        self.tree.blockSignals(False)
        self._updating = False


class OutlinerDock(QDockWidget):
    """Floatable / dockable host window for the outline panel.

    * spawns as its own frameless-free tool window beside the main window;
    * dragging the title bar back over the main window docks it (splitter
      resize), pulling it out floats it again;
    * while floating the frame carries minimize + maximize buttons, and the
      Qt maximize animation snaps it to the current screen.
    """

    def __init__(self, viewport, parent=None):
        super().__init__("Scene Outliner", parent)
        self.setObjectName("outlinerDock")
        self.setFeatures(QDockWidget.DockWidgetClosable
                         | QDockWidget.DockWidgetMovable
                         | QDockWidget.DockWidgetFloatable)
        self.setAllowedAreas(Qt.LeftDockWidgetArea | Qt.RightDockWidgetArea)
        self.setMinimumSize(260, 240)
        self._panel = OutlinePanel(viewport, self)
        self.setWidget(self._panel)
        self.setStyleSheet(OUTLINER_QSS)

    @property
    def panel(self) -> OutlinePanel:
        return self._panel

    # ----------------------------------------------------------- dock <-> float
    def changeEvent(self, e):
        super().changeEvent(e)
        if e.type() == QEvent.Type.ParentChange:
            QTimer.singleShot(0, self._apply_frame_hints)

    def event(self, e):
        # Qt recreates the platform window on every dock<->float transition
        # (WinIdChange) - ParentChange alone misses the programmatic ones.
        # Show covers the first open. Adjust the frame after it settles.
        if e.type() in (QEvent.Type.Show, QEvent.Type.WinIdChange):
            QTimer.singleShot(0, self._apply_frame_hints)
        return super().event(e)

    def _apply_frame_hints(self, tries: int = 2):
        """Floating: grow minimize/maximize buttons (maximizable dedicated
        window). Docked: strip the hints again - on a child widget they can
        promote it to a window. Qt's own float bookkeeping can rewrite the
        flags a beat AFTER this runs, so the check re-validates a couple of
        queued times; matching bits make each pass a no-op, so it converges."""
        hints = Qt.WindowMaximizeButtonHint | Qt.WindowMinimizeButtonHint
        wanted = hints if self.isFloating() else Qt.WindowType(0)
        if self.windowFlags() & hints != wanted:
            was = self.isVisible()
            flags = self.windowFlags()
            self.setWindowFlags(flags | hints if wanted else flags & ~hints)
            # setWindowFlags recreates the frame and starts hidden
            if was or self.isFloating():
                self.show()
        if tries > 0:
            QTimer.singleShot(0, lambda: self._apply_frame_hints(tries - 1))

    def spawn(self, anchor: QWidget):
        """First open: appear as a separate window hugging the anchor's
        right-hand side (clamped to the screen it lives on)."""
        self.show()
        self.setFloating(True)
        scr = anchor.screen() or QApplication.primaryScreen()
        avail = scr.availableGeometry()
        mg = anchor.frameGeometry()
        w, h = 340, max(320, min(640, avail.height() - 90))
        x = (mg.right() - w - 16 if mg.width() >= w + 160
             else min(mg.right() + 10, avail.right() - w - 8))
        y = max(avail.top() + 8, min(mg.top() + 64, avail.bottom() - h - 8))

        def settle():
            # the (un)dock transition restores Qt's remembered dock geometry
            # AFTER spawn returns: finalize the frame hints, then pin place.
            self._apply_frame_hints()
            self.setGeometry(int(x), int(y), w, h)
            self.raise_()

        QTimer.singleShot(0, settle)
