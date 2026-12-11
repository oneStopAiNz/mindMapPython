"""Image-attachment glue for MainWindow (app addition, 2026-12-10).

Owns the two user entry points so window.py stays thin:

  * `i` / Edit ▸ Attach Images… / drag pictures onto the window —
    attach image files to the SELECTED topic or GLB asset: pick files, tag
    them (AttachImagesDialog), then mindmap/images.py copies each into
    assets/images/ under a fresh uid and writes the matching <uid>.json
    sidecar with tags + owner link. No scene selection -> the images land on
    the Unsorted library shelf instead of being refused (gallery shows both).
  * IMAGES header button / View ▸ Image Gallery… — opens the standalone
    GalleryWindow (app/gallery.py) lazily; if the current selection already
    has images the window opens pre-filtered to that owner.

Attachments live OUTSIDE scene.json (sidecar files), so they are deliberately
not part of undo; asset uids became save-stable so owner links survive
load cycles (assets/manifest.py carries "uid").
"""

from __future__ import annotations

from PySide6.QtWidgets import QFileDialog

from mindmap import images
from mindmap.app.dialogs import AttachImagesDialog
from mindmap.app.gallery import IMAGE_NAME_FILTER


class ImageUIMixin:
    """MainWindow helper; needs self.viewport, self.set_status (window.py)."""

    # ------------------------------------------------------------------ owner
    def _image_owner(self) -> dict | None:
        """{kind, uid, label} for the current topic/asset selection, else None."""
        vp = self.viewport
        sel = getattr(vp, "_sel", None) or {}
        kind = sel.get("kind")
        if kind == "topic":
            t = vp._topic(vp.selected_uid)
            if t is None:
                return None
            return {"kind": "topic", "uid": t.get("uid"),
                    "label": " ".join(str(t.get("message") or "Topic").split())}
        if kind == "asset" and sel.get("obj") is not None:
            node = sel["obj"]
            label = (node.get("message") or node.get("name") or "Asset")
            return {"kind": "asset", "uid": node.get("uid"),
                    "label": " ".join(str(label).split())}
        return None

    def _resolve_gallery_owner(self, uid):
        """Gallery caption helper: live (kind, label) for a stored owner uid."""
        vp = self.viewport
        t = vp._topic(uid)
        if t is not None:
            return ("topic", t.get("message") or "Topic")
        node = next((n for n in getattr(vp, "asset_nodes", ())
                     if n.get("uid") == uid), None)
        if node is not None:
            return ("asset", node.get("message") or node.get("name") or "Asset")
        return None

    # ----------------------------------------------------------------- attach
    def act_attach_images(self) -> None:
        """Keymap 'i' / Edit menu: pick image files, tag them, attach to the
        current selection (or the Unsorted shelf when nothing scene-ish is
        selected — refusing a drop that was aimed at nothing would be worse)."""
        owner = self._image_owner()
        start = str(images.images_dir())
        files, _ = QFileDialog.getOpenFileNames(
            self, "Attach images" + (f" to {owner['label']!r}" if owner else ""),
            start, IMAGE_NAME_FILTER)
        files = [f for f in files if images.is_image_path(f)]
        if not files:
            return
        self.attach_image_files(files, owner=owner)

    def attach_image_files(self, files, owner="auto") -> int:
        """Shared flow for the action, main-window drops and gallery drops.
        owner='auto' -> current selection (None = Unsorted). Returns the count
        that landed."""
        if owner == "auto":
            owner = self._image_owner()
        files = [f for f in (str(x) for x in files) if images.is_image_path(f)]
        if not files:
            return 0
        known = sorted({t.lower() for r in images.scan_library()
                        for t in r.get("tags") or ()})
        dlg = AttachImagesDialog(self, files, known)
        if dlg.exec() != AttachImagesDialog.Accepted:
            self.set_status("image attach cancelled")
            return 0
        recs = images.import_images(files, owner=owner,
                                    per_file=dlg.file_tags())
        label = (owner or {}).get("label") or "Unsorted"
        self.set_status(f"{len(recs)} image(s) attached to '{label}' -> "
                        f"{images.images_dir()} (<uid> + <uid>.json tags)")
        self._refresh_gallery(recs)
        return len(recs)

    # ----------------------------------------------------------------- gallery
    def gallery(self):
        """The standalone viewer window, created on first demand."""
        gal = getattr(self, "_gallery", None)
        if gal is None:
            from mindmap.app.gallery import GalleryWindow
            gal = self._gallery = GalleryWindow(self)
            gal.resolve_owner = self._resolve_gallery_owner
            gal.on_attach = lambda files, owner="auto": \
                self.attach_image_files(files, owner=owner)
            gal.on_rebind = self._gallery_rebind
        return gal

    def act_gallery(self) -> None:
        """IMAGES button / View menu: show the gallery, pre-filtered to the
        selection when it owns images."""
        gal = self.gallery()
        gal.reload()
        owner = self._image_owner()
        if owner and any(r["owner"].get("uid") == owner["uid"]
                         for r in gal.records()):
            gal.set_owner_filter(owner["uid"], owner["label"])
        gal.show()
        gal.raise_()
        gal.activateWindow()

    def _refresh_gallery(self, recs=()) -> None:
        gal = getattr(self, "_gallery", None)
        if gal is not None and gal.isVisible():
            gal.reload(jump_to=(recs[0]["uid"] if recs else None))

    def _gallery_rebind(self, rec) -> None:
        """Gallery RE-ATTACH: point the record's owner link at the entity
        currently selected in the viewport (fixes duplicates + Unsorted)."""
        owner = self._image_owner()
        if owner is None:
            self.set_status("re-attach: select a topic or asset first")
            return
        images.rebind_owner(rec, owner)
        self.set_status(f"image {rec['uid'][:8]} re-attached to "
                        f"'{owner['label']}' ({owner['kind']})")
        gal = getattr(self, "_gallery", None)
        if gal is not None:
            gal.reload(jump_to=rec["uid"])
