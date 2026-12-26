"""Entity meta panel — notes / tags / documents for any selected entity ('k').

A modal editor over the knowledge fields shared by topics, GLB assets and
splat records (shapes owned by io/entity_meta). The panel is pure data (no live
3D preview like the colour/text popups), so it applies once on Accept through
``Viewport.set_entity_meta`` — one undo step for the whole gesture.

MainWindow composes ``EntityPanelMixin`` (act_meta); the dialog is separable and
offscreen-testable headless.
"""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDialog, QDialogButtonBox, QFileDialog, QHBoxLayout, QLabel, QLineEdit,
    QListWidget, QListWidgetItem, QVBoxLayout,
)

from mindmap.io import entity_meta

MAXH = 120


class EntityMetaDialog(QDialog):
    """Edit one entity's notes (list of lines), tags, and document references."""

    def __init__(self, parent, kind: str, name: str, entity):
        super().__init__(parent)
        self.setObjectName("entityMetaDialog")   # themed by the app-wide sheet
        self.setWindowTitle(f"Notes · Tags · Documents — {kind}: {name[:40]}")
        root = QVBoxLayout(self)
        head = QLabel(f"<b>{kind}</b> — {name[:80]}")
        head.setWordWrap(True)
        root.addWidget(head)

        # ---- notes: one explanation line per row ------------------------------
        root.addWidget(QLabel("Notes (one summary line each):"))
        self.notes = QListWidget()
        self.notes.setMaximumHeight(MAXH)
        for line in entity_meta.read_notes(entity):
            self.notes.addItem(QListWidgetItem(line))
        nb = QHBoxLayout()
        self.note_add = QLineEdit()
        self.note_add.setPlaceholderText("add a note line, Enter to append")
        self.note_add.returnPressed.connect(self._add_note)
        nb.addWidget(self.note_add, 1)
        nb.addWidget(self._btn("Remove selected", self._del_row, self.notes))
        root.addLayout(nb)
        root.addWidget(self.notes)

        # ---- tags -------------------------------------------------------------
        root.addWidget(QLabel("Tags (comma or space separated):"))
        self.tag_input = QLineEdit(" ".join(
            t if " " not in t else f'"{t}"' for t in entity_meta.read_tags(entity)))
        self.tag_input.setPlaceholderText("e.g. jepa world-models collapse")
        root.addWidget(self.tag_input)

        # ---- documents --------------------------------------------------------
        root.addWidget(QLabel("Documents (files or URLs — no inline text):"))
        self.docs = QListWidget()
        self.docs.setMaximumHeight(MAXH)
        self._doc_refs = []
        for d in entity_meta.read_documents(entity):
            self._doc_refs.append(d)
            self.docs.addItem(self._doc_label(d))
        db = QHBoxLayout()
        db.addWidget(self._btn("Add file…", self._add_file))
        db.addWidget(self._btn("Add URL…", self._add_url))
        db.addWidget(self._btn("Remove", self._del_row, self.docs,
                               self._doc_refs))
        root.addLayout(db)
        root.addWidget(self.docs)

        bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        bb.button(QDialogButtonBox.Ok).setText("Apply")
        bb.accepted.connect(self.accept)
        bb.rejected.connect(self.reject)
        root.addWidget(bb)

    def _btn(self, text, slot, *args):
        from PySide6.QtWidgets import QPushButton
        b = QPushButton(text)
        b.clicked.connect(lambda: slot(*args))
        return b

    @staticmethod
    def _doc_label(d):
        return f"{d.get('name','')}  —  {d.get('url') or d.get('file','')}"

    def _add_note(self):
        line = entity_meta._line(self.note_add.text(), entity_meta.NOTE_MAX_CHARS)
        if line:
            self.notes.addItem(QListWidgetItem(line))
        self.note_add.clear()

    def _del_row(self, lst, refs=None):
        row = lst.currentRow()
        if row < 0:
            return
        lst.takeItem(row)
        if refs is not None and 0 <= row < len(refs):
            refs.pop(row)

    def _add_file(self):
        f, _ = QFileDialog.getOpenFileName(self, "Attach document", "",
                                           "All files (*)")
        if f:
            self._push_doc(entity_meta.norm_doc({"file": f}))

    def _add_url(self):
        class _Prompt(QDialog):
            def __init__(p, par):
                super().__init__(par)
                p.setWindowTitle("Document URL")
                lay = QVBoxLayout(p)
                p.edit = QLineEdit()
                p.edit.setPlaceholderText("https://…")
                lay.addWidget(p.edit)
                lay.addWidget(QDialogButtonBox(
                    QDialogButtonBox.Ok | QDialogButtonBox.Cancel,
                    accepted=p.accept, rejected=p.reject))

        dlg = _Prompt(self)
        if dlg.exec() == QDialog.Accepted and dlg.edit.text().strip():
            self._push_doc(entity_meta.norm_doc({"url": dlg.edit.text().strip()}))

    def _push_doc(self, doc):
        if doc:
            self._doc_refs.append(doc)
            self.docs.addItem(self._doc_label(doc))

    # ------------------------------------------------------------------ results
    def values(self) -> dict:
        notes = [self.notes.item(i).text() for i in range(self.notes.count())]
        docs = []
        for d in self._doc_refs:
            doc = entity_meta.norm_doc(d)
            if doc:
                docs.append(doc)
        return {"notes": notes, "tags": _split_tags(self.tag_input.text()),
                "documents": docs}


def _split_tags(text: str) -> list:
    """Left-to-right parse: quoted spans stay one tag (spaces allowed), bare
    tokens split on commas/whitespace; input order preserved."""
    import re
    out = []
    for m in re.finditer(r'"([^"]+)"|([^,\s]+)', text):
        tok = (m.group(1) or m.group(2) or "").strip().lstrip("#")
        if tok:
            out.append(tok)
    # case-insensitive dedupe, first spelling wins
    seen, uniq = set(), []
    for t in out:
        if t.casefold() not in seen:
            seen.add(t.casefold())
            uniq.append(t)
    return uniq[:entity_meta.TAGS_MAX]


class EntityPanelMixin:
    """MainWindow helper; needs self.viewport (MetaMixin) + self.set_status()."""

    def act_meta(self):
        vp = self.viewport
        kind, ent = vp.selected_entity()
        if ent is None:
            self.set_status("k: select a topic, asset or splat first")
            return
        name = ent.get("message") or ent.get("name") or ent.get("uid") or "entity"
        dlg = EntityMetaDialog(self, kind, str(name), ent)
        if dlg.exec() != QDialog.Accepted:
            self.set_status("entity meta cancelled")
            return
        vals = dlg.values()
        if vp.set_entity_meta(ent.get("uid"), vals["notes"], vals["tags"],
                              vals["documents"]):
            badge = vp.meta_badge(ent)
            self.set_status(f"meta saved on {kind} '{str(name)[:24]}'"
                            + (f" — {badge}" if badge else " (cleared)"))
