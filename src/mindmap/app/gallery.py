"""GalleryWindow — the standalone image viewer (app/gallery.py).

Opened by the IMAGES header button / View ▸ Image Gallery (`Ctrl+Shift+G`) /
right after an attach. It reads the assets/images sidecar library
(mindmap/images.py) and presents it like an image browser:

  * tag SEARCH box (comma/space tokens, AND-match, substring, case-insensitive)
  * a tag sidebar (click = filter, several = AND) with per-tag counts
  * a thumbnail strip to flip through the filtered set (←/→, click)
  * a zoom/pan canvas (wheel zooms at the cursor, drag pans, 0 = fit, 1 = 1:1)
  * SLIDESHOW: play/pause (`P`, interval selector) + FULLSCREEN (`F`,
    double-click, or the button — Esc leaves, chrome rows hidden)
  * live TAG EDITING: chips of the current image (click one to remove it),
    add field (Enter); every change writes straight back to <uid>.json
  * owner filter chip (set when opened from a selection that has images),
    IMPORT pictures straight into the library, DELETE with confirmation.

`resolve_owner` (uid -> (kind,label) | None) is injected by MainWindow so the
caption shows the LIVE entity name; when the owner is gone ("missing") or the
image was imported unsorted, the RE-ATTACH button links it to whatever is
selected in the viewport via `on_rebind`. Qt-light logic (filtering, counts)
lives in mindmap/images.py where it is unit-tested.
"""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QSize, Qt, QTimer
from PySide6.QtGui import QIcon, QPixmap
from PySide6.QtWidgets import (
    QAbstractItemView, QComboBox, QFileDialog, QHBoxLayout, QLabel,
    QLineEdit, QListWidget, QListWidgetItem, QMessageBox, QPushButton,
    QSplitter, QVBoxLayout, QWidget,
)

from mindmap import images
from mindmap.app.gallery_tags import TagChipList, TagFilterPanel
from mindmap.app.image_canvas import ImageCanvas

GALLERY_QSS = """
QWidget#galleryRoot { background: #101216; }
QLabel { color: #cfd6dd; }
QPushButton { background: #232a33; color: #e6ebf1; border: 1px solid #3a4452;
              padding: 5px 10px; border-radius: 3px; }
QPushButton:hover { background: #2f7bff; border-color: #2f7bff; }
QPushButton:disabled { color: #5a6470; background: #1a1e24; }
QPushButton:checked { background: #1f5fd0; border-color: #3f8bff; }
QLineEdit { background: #171b21; color: #e6ebf1; border: 1px solid #3a4452;
            padding: 4px 8px; border-radius: 3px; }
QListWidget { background: #14171c; color: #cfd6dd; border: 1px solid #2a3038; }
QListWidget#tagPanel::item { padding: 3px 6px; }
QListWidget::item:selected { background: #24405f; }
QComboBox { background: #171b21; color: #e6ebf1; border: 1px solid #3a4452;
            padding: 3px 6px; }
QLabel#caption { color: #9ab4cc; padding: 2px 8px; }
QLabel#hint { color: #6f7b88; }
"""

THUMB = 118            # thumbnail cell edge (px)
IMAGE_NAME_FILTER = "Images (*.png *.jpg *.jpeg *.gif *.bmp *.webp *.tif *.tiff)"


class GalleryWindow(QWidget):
    """Top-level viewer over the assets/images library."""

    def __init__(self, parent=None, folder=None):
        super().__init__(parent, Qt.Window)
        self.setObjectName("galleryRoot")
        self.setWindowTitle("Image Gallery — MindMap")
        self.resize(1180, 760)
        self.setStyleSheet(GALLERY_QSS)
        self.setAcceptDrops(True)
        self.folder = Path(folder) if folder else images.images_dir()
        # injected by MainWindow (see app/images_ui.py); all optional so the
        # window stays usable/tested standalone
        self.resolve_owner = None
        self.on_attach = None
        self.on_rebind = None
        self._records: list = []
        self._shown: list = []
        self._current: dict | None = None
        self._pos = -1
        self._owner_filter: tuple | None = None      # (uid, label)
        self._loading = False                         # guards signal feedback
        self._playing = False
        self._saved_geom = None

        self._timer = QTimer(self)
        self._timer.timeout.connect(lambda: self.step(1))
        self._build()
        self.reload()

    # ------------------------------------------------------------------ build
    def _row(self, layout):
        """Wrap a QHBoxLayout in a container widget (fullscreen hides/shows
        whole rows; children keep their own visible state inside)."""
        host = QWidget(self)
        layout.setContentsMargins(0, 0, 0, 0)
        host.setLayout(layout)
        return host

    def _btn(self, bar_layout, text, slot, tip="", checkable=False, name=None):
        b = QPushButton(text)
        b.clicked.connect(slot)
        b.setCheckable(checkable)
        if tip:
            b.setToolTip(tip)
        if name:
            b.setObjectName(name)
        bar_layout.addWidget(b)
        return b

    def _build(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(8, 8, 8, 8)
        root.setSpacing(6)
        self.canvas = ImageCanvas()      # added to the splitter below; toolbar
                                         # buttons reference it immediately

        # ---- toolbar -----------------------------------------------------------
        bar = QHBoxLayout()
        self.btn_prev = QPushButton("◀")
        self.btn_prev.setToolTip("previous image (←)")
        self.btn_prev.clicked.connect(lambda: self.step(-1))
        self.btn_next = QPushButton("▶")
        self.btn_next.setToolTip("next image (→ / Space)")
        self.btn_next.clicked.connect(lambda: self.step(1))
        bar.addWidget(self.btn_prev)
        bar.addWidget(self.btn_next)
        self.btn_play = self._btn(bar, "▶ Slideshow", self.toggle_play,
                                  "P — auto-advance through the filtered set",
                                  checkable=True, name="btnPlay")
        self.interval = QComboBox()
        for s in (1, 2, 3, 5, 10):
            self.interval.addItem(f"{s}s", s * 1000)
        self.interval.setCurrentIndex(2)
        self.interval.setToolTip("slideshow interval")
        self.interval.currentIndexChanged.connect(self._interval_changed)
        bar.addWidget(self.interval)
        self.btn_full = self._btn(bar, "⛶ Fullscreen", self.toggle_fullscreen,
                                  "F / double-click — Esc leaves",
                                  checkable=True, name="btnFull")
        self._btn(bar, "−", lambda: self.canvas.zoom(1 / 1.25), "zoom out")
        self._btn(bar, "+", lambda: self.canvas.zoom(1.25), "zoom in (wheel too)")
        self._btn(bar, "Fit", self.canvas.fit, "0 — fit the window")
        self._btn(bar, "1:1", self.canvas.actual_size, "1 — actual pixels")
        self._btn(bar, "Import…", self.act_import,
                  "add pictures to the library (I)")
        self.btn_reattach = self._btn(bar, "Re-attach", self.act_rebind,
                                      "link this image to the topic/asset "
                                      "selected in the viewport",
                                      name="btnReattach")
        self._btn(bar, "Delete", self.act_delete,
                  "remove this image + its tag sidecar (Del)")
        self._btn(bar, "Reload", self.reload, "re-read assets/images")
        bar.addStretch(1)
        self.pos_label = QLabel("—")
        bar.addWidget(self.pos_label)
        self.bar_host = self._row(bar)
        root.addWidget(self.bar_host)

        # ---- filter row: tag search + owner chip -------------------------------
        frow = QHBoxLayout()
        self.search = QLineEdit()
        self.search.setObjectName("search")
        self.search.setPlaceholderText("Search tags — comma/space separated, "
                                       "all must match")
        self.search.textChanged.connect(lambda _t="": self._refilter())
        frow.addWidget(self.search, 1)
        self.owner_chip = QPushButton("")
        self.owner_chip.setToolTip("clear the owner filter")
        self.owner_chip.clicked.connect(self.clear_owner_filter)
        self.owner_chip.hide()
        frow.addWidget(self.owner_chip)
        self.filter_host = self._row(frow)
        root.addWidget(self.filter_host)

        # ---- middle: tag sidebar | canvas --------------------------------------
        self.splitter = QSplitter(Qt.Horizontal)
        self.tag_panel = TagFilterPanel(self._refilter)
        self.splitter.addWidget(self.tag_panel)
        self.splitter.addWidget(self.canvas)
        self.splitter.setStretchFactor(1, 1)
        root.addWidget(self.splitter, 1)

        # ---- caption + tag editor ----------------------------------------------
        self.caption = QLabel("—")
        self.caption.setObjectName("caption")
        root.addWidget(self.caption)
        erow = QHBoxLayout()
        erow.addWidget(QLabel("Tags:"))
        self.cur_tags = TagChipList(self._remove_tag)
        erow.addWidget(self.cur_tags, 1)
        self.tag_add = QLineEdit()
        self.tag_add.setPlaceholderText("add tag (Enter), comma = several")
        self.tag_add.returnPressed.connect(self._add_tag)
        self.tag_add.setMaximumWidth(240)
        erow.addWidget(self.tag_add)
        self.editor_host = self._row(erow)
        root.addWidget(self.editor_host)

        # ---- thumbnail strip ---------------------------------------------------
        self.thumbs = QListWidget()
        self.thumbs.setViewMode(QListWidget.IconMode)
        self.thumbs.setMovement(QListWidget.Static)
        self.thumbs.setIconSize(QSize(THUMB, THUMB))
        self.thumbs.setResizeMode(QListWidget.Adjust)
        self.thumbs.setUniformItemSizes(True)
        self.thumbs.setSelectionMode(QAbstractItemView.SingleSelection)
        self.thumbs.setFixedHeight(THUMB + 30)
        self.thumbs.currentRowChanged.connect(self._thumb_row)
        root.addWidget(self.thumbs)
        self.hint = QLabel("←/→ flip · click chips to remove tags · wheel zoom · "
                           "drag pan · double-click = fullscreen")
        self.hint.setObjectName("hint")
        root.addWidget(self.hint)
        # fullscreen hides exactly these chrome widgets
        self._chrome = (self.bar_host, self.filter_host, self.tag_panel,
                        self.editor_host, self.thumbs, self.hint)
        self._sync_buttons()

    # ----------------------------------------------------------------- library
    def records(self) -> list:
        return list(self._records)

    def current_record(self) -> dict | None:
        return self._current

    def reload(self, jump_to: str | None = None) -> None:
        """Re-scan the folder and rebuild every panel (keeps selection)."""
        self._records = images.scan_library(self.folder)
        keep = jump_to or (self._current or {}).get("uid")
        self.tag_panel.rebuild(self._records)
        self._refilter(keep_uid=keep)

    def _refilter(self, keep_uid: str | None = None) -> None:
        """Recompute the visible set: search text AND checked tags AND owner."""
        if self._loading:
            return
        parts = [self.search.text()] + sorted(self.tag_panel.checked())
        query = ", ".join(p for p in parts if p and p.strip())
        owner = self._owner_filter[0] if self._owner_filter else ""
        self._shown = images.search(self._records, query=query, owner_uid=owner)
        keep = keep_uid or (self._current or {}).get("uid")
        self._rebuild_thumbs()
        if not self._shown:
            self._current, self._pos = None, -1
            self.canvas.clear()
            self.caption.setText("No images match — clear the search/filters, "
                                 "or press i on a topic/asset to attach some.")
        else:
            idx = next((i for i, r in enumerate(self._shown)
                        if r["uid"] == keep), 0)
            self.show_index(idx)
        self._sync_buttons()

    def _rebuild_thumbs(self) -> None:
        self._loading = True
        try:
            self.thumbs.clear()
            for rec in self._shown:
                pic = images.image_path(rec["uid"], self.folder)
                pm = QPixmap(str(pic)) if pic else QPixmap()
                it = QListWidgetItem(QIcon(pm) if not pm.isNull() else QIcon(),
                                     rec.get("title") or rec["uid"][:8])
                it.setData(Qt.UserRole, rec["uid"])
                it.setToolTip(f"{rec.get('title', '')}\n"
                              f"tags: {', '.join(rec.get('tags') or ()) or '—'}")
                self.thumbs.addItem(it)
        finally:
            self._loading = False

    # ------------------------------------------------------------ presentation
    def show_index(self, i: int) -> None:
        if not self._shown:
            return
        self._pos = i % len(self._shown)
        rec = self._shown[self._pos]
        self._current = rec
        pic = images.image_path(rec["uid"], self.folder)
        pm = QPixmap(str(pic)) if pic else QPixmap()
        self.canvas.set_pixmap(pm if not pm.isNull() else None)
        tags = ", ".join(rec.get("tags") or ()) or "—"
        if pic:
            self.caption.setText(
                f"{self._pos + 1}/{len(self._shown)}   {rec.get('title', '')}"
                f"   ·   {self._owner_text(rec)}   ·   tags: {tags}"
                f"   ·   {pm.width()}×{pm.height()}")
        else:
            self.caption.setText(
                f"{self._pos + 1}/{len(self._shown)}   MISSING FILE for uid "
                f"{rec['uid'][:8]} — delete or re-import")
        self.cur_tags.load(rec.get("tags"))
        self._loading = True
        try:
            self.thumbs.setCurrentRow(self._pos)
            self.thumbs.scrollToItem(self.thumbs.item(self._pos),
                                     QAbstractItemView.PositionAtCenter)
        finally:
            self._loading = False
        self._sync_buttons()

    def _owner_text(self, rec) -> str:
        owner = rec.get("owner") or {}
        uid, kind = owner.get("uid"), owner.get("kind") or "library"
        label = owner.get("label") or "Unsorted"
        if kind == "library" and not uid:
            return "Unsorted (library)"
        live = self.resolve_owner(uid) if callable(self.resolve_owner) else None
        if live is not None:
            return f"{live[0].title()}: {live[1] or label}"
        return f"{kind.title()}: {label} (missing)"

    def _thumb_row(self, row: int) -> None:
        if self._loading or row < 0:
            return
        self.show_index(row)

    def step(self, delta: int = 1) -> None:
        """Flip through the filtered set (wraps)."""
        if self._shown:
            self.show_index((max(self._pos, 0)) + delta)

    # -------------------------------------------------------------- slideshow
    def toggle_play(self) -> None:
        self.set_playing(not self._playing)

    def set_playing(self, on: bool) -> None:
        self._playing = bool(on) and len(self._shown) > 1
        if self._playing:
            self._timer.start(int(self.interval.currentData() or 3000))
        else:
            self._timer.stop()
        self.btn_play.setChecked(self._playing)
        self.btn_play.setText("⏸ Pause" if self._playing else "▶ Slideshow")

    def _interval_changed(self, _i: int = 0) -> None:
        if self._playing:
            self._timer.start(int(self.interval.currentData() or 3000))

    def toggle_fullscreen(self) -> None:
        if not self.isFullScreen():
            self._saved_geom = self.geometry()
            for w in self._chrome:
                w.hide()
            self.showFullScreen()
        else:
            self.showNormal()
            if self._saved_geom is not None:
                self.setGeometry(self._saved_geom)
            for w in self._chrome:
                w.show()
        self.btn_full.setChecked(self.isFullScreen())

    # ------------------------------------------------------------------- tags
    def _remove_tag(self, tag) -> None:
        """TagChipList handler: clicking a chip's × removes the tag."""
        if self._current is None or not tag:
            return
        images.remove_tag(self._current, tag, self.folder)
        self.reload()

    def _add_tag(self) -> None:
        if self._current is None:
            return
        text = self.tag_add.text()
        if not text.strip():
            return
        for tag in images.normalize_tags(text):
            images.add_tag(self._current, tag, self.folder)
        self.tag_add.clear()
        self.reload()                       # tags affect counts + filters

    # ------------------------------------------------------------ owner filter
    def set_owner_filter(self, uid, label) -> None:
        """Focus the gallery on one topic/asset's images (IMAGES button)."""
        self._owner_filter = (str(uid), str(label or ""))
        self.owner_chip.setText(f"Owner: {label or str(uid)[:8]} ×  (clear)")
        self.owner_chip.show()
        self._refilter()

    def clear_owner_filter(self) -> None:
        self._owner_filter = None
        self.owner_chip.hide()
        self._refilter()

    # ---------------------------------------------------------------- actions
    def act_import(self) -> None:
        """Attach pictures straight into the library (owner = Unsorted)."""
        start = self.folder if self.folder.exists() else Path.cwd()
        files, _ = QFileDialog.getOpenFileNames(self, "Import images",
                                                str(start), IMAGE_NAME_FILTER)
        files = [f for f in files if images.is_image_path(f)]
        if not files or not callable(self.on_attach):
            return
        self.on_attach(files, None)
        self.reload()

    def act_rebind(self) -> None:
        if self._current is not None and callable(self.on_rebind):
            self.on_rebind(self._current)

    def act_delete(self) -> None:
        rec = self._current
        if rec is None:
            return
        answer = QMessageBox.question(
            self, "Delete image",
            f"Delete '{rec.get('title', rec['uid'])}' and its tag sidecar?\n"
            "(the entity it was attached to keeps working)",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        if answer != QMessageBox.Yes:
            return
        images.delete_image(rec, self.folder)
        self.reload()

    # ------------------------------------------------------------------- misc
    def _sync_buttons(self) -> None:
        has = bool(self._shown)
        for b in (self.btn_prev, self.btn_next, self.btn_play, self.btn_full,
                  self.thumbs):
            b.setEnabled(has)
        self.btn_reattach.setEnabled(self._current is not None)
        self.tag_add.setEnabled(self._current is not None)
        self.cur_tags.setEnabled(self._current is not None)
        self.pos_label.setText(f"{self._pos + 1} / {len(self._shown)}"
                               if has else "0 images")

    # ------------------------------------------------------------ qt plumbing
    def keyPressEvent(self, e):
        k = e.key()
        if k in (Qt.Key_Left, Qt.Key_PageUp):
            self.step(-1)
        elif k in (Qt.Key_Right, Qt.Key_PageDown, Qt.Key_Space):
            self.step(1)
        elif k == Qt.Key_P:
            self.toggle_play()
        elif k in (Qt.Key_F, Qt.Key_F11):
            self.toggle_fullscreen()
        elif k == Qt.Key_Escape and self.isFullScreen():
            self.toggle_fullscreen()
        elif k == Qt.Key_Delete:
            self.act_delete()
        elif k == Qt.Key_I:
            self.act_import()
        else:
            super().keyPressEvent(e)

    def showEvent(self, e):
        super().showEvent(e)
        self.reload()               # picks up attaches made while hidden

    def hideEvent(self, e):
        self.set_playing(False)
        super().hideEvent(e)

    def dragEnterEvent(self, e):
        if e.mimeData().hasUrls() and any(
                images.is_image_path(u.toLocalFile())
                for u in e.mimeData().urls()):
            e.acceptProposedAction()

    def dropEvent(self, e):
        files = [u.toLocalFile() for u in e.mimeData().urls()
                 if images.is_image_path(u.toLocalFile())]
        if not files:
            return
        e.acceptProposedAction()
        if callable(self.on_attach):
            self.on_attach(files, None)
            self.reload()
