"""Tag widgets for the gallery window (app/gallery.py).

Two small, cohesive QListWidget variants so GalleryWindow stays under the
module-size limit and each widget's contract is testable on its own:

  TagFilterPanel  sidebar: one checkable row per library tag with a count —
                  the checked set is the AND filter.
  TagChipList     current image: horizontal chips, click one to remove it.
"""

from __future__ import annotations

from PySide6.QtCore import QSize, Qt
from PySide6.QtWidgets import QAbstractItemView, QListWidget, QListWidgetItem

from mindmap import images


class TagFilterPanel(QListWidget):
    """Checkable tag list: rebuild(records) refreshes rows+counts, keeping
    which tags are checked; checked() returns the lower-cased set."""

    def __init__(self, on_change, parent=None):
        super().__init__(parent)
        self._on_change = on_change
        self.setObjectName("tagPanel")
        self.setSelectionMode(QAbstractItemView.NoSelection)
        self.setMaximumWidth(230)
        self.itemChanged.connect(lambda _i=None: self._on_change())

    def rebuild(self, records) -> None:
        checked = self.checked()
        self.blockSignals(True)
        self.clear()
        for tag, n in sorted(images.tag_counts(records).items()):
            it = QListWidgetItem(f"{tag}  ({n})")
            it.setData(Qt.UserRole, tag)
            it.setFlags(it.flags() | Qt.ItemIsUserCheckable)
            it.setCheckState(Qt.Checked if tag.lower() in checked
                             else Qt.Unchecked)
            self.addItem(it)
        self.blockSignals(False)

    def checked(self) -> set:
        return {str(self.item(i).data(Qt.UserRole)).lower()
                for i in range(self.count())
                if self.item(i).checkState() == Qt.Checked}


class TagChipList(QListWidget):
    """Flow of 'tag ×' chips for one image; itemClicked(tag) asks the gallery
    to remove it (the gallery owns the sidecar write)."""

    def __init__(self, on_remove, parent=None):
        super().__init__(parent)
        self._on_remove = on_remove
        self.setViewMode(QListWidget.IconMode)
        self.setFlow(QListWidget.LeftToRight)
        self.setWrapping(True)
        self.setResizeMode(QListWidget.Adjust)
        self.setSelectionMode(QAbstractItemView.NoSelection)
        self.setFixedHeight(44)
        self.setIconSize(QSize(1, 1))          # text-only chips
        self.itemClicked.connect(self._clicked)

    def load(self, tags) -> None:
        self.blockSignals(True)
        self.clear()
        for tag in tags or ():
            it = QListWidgetItem(f"{tag} ×")
            it.setData(Qt.UserRole, tag)
            it.setToolTip("click to remove this tag")
            self.addItem(it)
        self.blockSignals(False)

    def _clicked(self, item) -> None:
        self._on_remove(item.data(Qt.UserRole))
