"""Scene Outliner — a slim, dockable element tree of the open scene.

Opens as its own small window spawned beside the main window (QDockWidget in
float mode): undocked it carries minimize/maximize buttons and resizes like a
normal window; dragging its title bar back over the main window docks it into
the layout, and it stays resizable there through the splitter. Nothing about
the 3D view changes until you click a row.

Tree model
    Columns   [tree | Icon | Label | Type | Time]. Column 0 is the native
              branch column (arrows only); the Icon column paints the family
              glyph via _GlyphDelegate: blue dot = topic, teal ring = owns a
              sub-scene portal, wire cube = GLB, purple diamond = splat, bars
              = skyline cluster, small square = one cube; an entity hidden
              with `h` (§6.21) keeps its glyph faded under a diagonal slash.
              Rows that have children ride a shaded band; the Time column
              carries the orange "▶ mm:ss" seek stamp (§6.14). All sections
              are user-resizable.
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

from PySide6.QtCore import QEvent, Qt, QTimer
from PySide6.QtGui import QColor, QFont
from PySide6.QtWidgets import (
    QApplication, QDockWidget, QHBoxLayout, QTreeWidget,
    QTreeWidgetItem, QVBoxLayout, QWidget, QLabel,
)

# Presentation data + pure helpers live in outline_data.py, the tree widget
# classes in outline_view.py (names re-exported here so every existing
# `from mindmap.app.outliner import ...` keeps working).
from mindmap.app.outline_data import (
    OUTLINER_QSS, PARENT_BG, SEEK_BADGE_COLOR, TYPE_COLORS, R_DESC, R_POP,
    R_ICON, _KIND_LABEL, _bold, _dot_icon, count_label as _count,
    display_name, one_line, row_visual, scene_signature, shade_parent,
    style_tree_columns, topic_badge,
)
from mindmap.app.outline_view import _GlyphDelegate, _OutlineTree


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
        style_tree_columns(self.tree)      # [tree | Icon | Label | Type | Time]
        self.tree.setItemDelegateForColumn(1, _GlyphDelegate(self.tree))
        self.tree.setIndentation(14)
        self.tree.setAlternatingRowColors(True)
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
        hint = QLabel("click = select · dbl-click = fly · ▶ seeks video", self)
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
        it = QTreeWidgetItem(parent, ["", "", f"{title.upper()}  ·  {count}", "", ""])
        f = QFont(it.font(2))
        f.setBold(True)
        f.setLetterSpacing(QFont.AbsoluteSpacing, 0.6)
        it.setFont(2, f)
        it.setForeground(2, QColor("#7f8b99"))
        it.setFlags(it.flags() & ~Qt.ItemIsSelectable)
        it.setData(0, R_DESC, ("group", kind))
        shade_parent(it)
        it.setExpanded(True)
        self._index[("group", kind)] = it
        return it

    def _row(self, parent, text: str, desc: tuple, kind: str, node=None, *,
             tip: str = "", muted: bool = False,
             shaded: bool = False) -> QTreeWidgetItem:
        """Columns straight from row_visual(kind, node)."""
        icon, type_text, time_text = row_visual(kind, node)
        it = QTreeWidgetItem(parent, ["", "", text, type_text, time_text])
        it.setData(0, R_DESC, desc)
        it.setData(1, R_ICON, icon)      # painted by _GlyphDelegate, col 1
        if shaded:
            shade_parent(it)                       # row has children
        if tip:
            it.setToolTip(2, tip)
        if time_text:
            # §6.14: the seek stamp rides the Time column, painted orange.
            it.setForeground(4, QColor(SEEK_BADGE_COLOR))
            it.setFont(4, _bold(it.font(4)))
            if tip:
                it.setToolTip(4, tip)
        if muted:
            for col in (2, 3):
                f = QFont(it.font(col))
                f.setItalic(True)
                it.setFont(col, f)
                it.setForeground(col, QColor("#6b7480"))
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
            badge = topic_badge(t)
            portal = t.get("subscene")
            hidden = not t.get("visible", True)
            tip = (f"uid  {uid}\nmessage  {one_line(t.get('message')) or '(none)'}"
                   f"\npos  {' '.join(f'{float(v):.0f}' for v in pos) if pos else '-'}"
                   + (f"\nsub-scene  {portal}" if portal else "")
                   + ("\nhidden — select the row and press h to re-show"
                      if hidden else "")
                   + (f"\nvideo  double-click / v to seek  {badge}" if badge else ""))
            row = self._row(parent_item,
                            display_name(t.get("message"), "topic", i + 1)
                            + (" · hidden" if hidden else ""),
                            ("topic", uid), "topic", node=t, tip=tip,
                            muted=hidden,
                            shaded=bool(kids.get(uid)))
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
            tip = (f"{n.get('file', '')}\nstate  {state}  kind  {n.get('kind', 'glb')}"
                   f"\nmessage  {one_line(n.get('message')) or '(none)'}"
                   + (f"\nsub-scene  {n['subscene']}" if n.get("subscene") else ""))
            self._row(g, display_name(n.get("message"), "asset", i + 1) + suffix,
                      ("asset", n.get("uid")), "asset", node=n,
                      tip=tip, muted=state != "ready" or not n.get("visible", True))

        # ---- Camera (imagePlane rides it, §6.19) --------------------------------
        plane = getattr(vp, "image_plane", None)
        g = self._group_row(tree, "Camera", 1 if plane else 0, "camera")
        if plane is not None:
            op = round(float(plane.get("opacity", 0.5)) * 100)
            tip = (f"{plane.get('file', '')}\nname  {plane.get('name') or '-'}"
                   f"\nopacity  {op}%  pixels  {plane.get('w', 0)}×{plane.get('h', 0)}"
                   + ("\nhidden" if not plane.get("visible", True) else "")
                   + "\ncamera-locked backdrop — not pickable in the viewport")
            self._row(g, display_name(plane.get("name"), "plane", 1),
                      ("plane", plane.get("uid")), "plane", node=plane, tip=tip,
                      muted=not plane.get("visible", True))

        # ---- Scene trigger zones (§6.20): selectable + gizmo-editable ------
        zones = [r for r in (getattr(vp, "triggers", None) or [])
                 if isinstance(r, dict)
                 and (r.get("on") or {}).get("event") == "zone"]
        g = self._group_row(tree, "Triggers", len(zones), "zone")
        for i, z in enumerate(zones):
            bb = (z.get("on") or {}).get("bbox") or {}
            lo, hi = bb.get("min"), bb.get("max")
            rng = ("-" if not (lo and hi) else
                   " ".join(f"{lo[k]:.0f}..{hi[k]:.0f}" for k in range(3)))
            tip = (f"uid  {z.get('uid')}\nname  {one_line(z.get('name')) or '(none)'}"
                   f"\nbbox  {rng}"
                   f"\ndwell  {(z.get('on') or {}).get('dwell_ms', 0):.0f} ms"
                   + ("" if z.get("enabled", True) else "\ndisabled")
                   + "\nselect to edit with the gizmo — moves/resizes the box")
            self._row(g, display_name(z.get("name"), "zone", i + 1),
                      ("zone", z.get("uid")), "zone", node=z, tip=tip,
                      muted=not z.get("enabled", True))

        # ---- Skyline fillers (lazy cube rows) --------------------------------
        g = self._group_row(tree, "Skyline", len(fillers), "cluster")
        for ci, cl in enumerate(fillers):
            n = len(cl.get("cubes") or ())
            row = self._row(g, f"Skyline {ci + 1}  ({n} cubes)",
                            ("cluster", ci), "cluster",
                            tip=f"filler cluster {ci}\n{n} cubes",
                            shaded=n > 0)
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
        if kind == "plane":
            p = getattr(vp, "image_plane", None)
            return ("plane", p) if p is not None \
                and p.get("uid") == desc[1] else None
        if kind == "zone":                     # §6.20 trigger zone
            z = next((r for r in (getattr(vp, "triggers", None) or ())
                      if isinstance(r, dict) and r.get("uid") == desc[1]),
                     None)
            return ("zone", z) if z is not None else None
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
        fn = (getattr(self.viewport, "frame_selection", None)
              or getattr(self.viewport, "focus_selection", None))   # legacy fakes
        if fn is not None and fn() is not None:
            self.viewport.on_status(f"outliner fly-to {cur.text(2)}")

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
        elif kind == "plane" and s.get("uid") is not None:
            key = ("plane", s["uid"])
        elif kind == "zone" and s.get("uid") is not None:
            key = ("zone", s["uid"])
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
