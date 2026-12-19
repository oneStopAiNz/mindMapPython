"""File ▸ scene persistence actions: SAVE / LOAD / **Update Scene** (Ctrl+U).

Moved out of window.py (500-line gate) on 2026-12-20, together with the new
Update action. Update saves the live viewport state straight over the current
scene file, but first archives the previous on-disk copy to a hidden
``.versions`` folder next to it, numbered per scene stem::

    monkeyPaw.json  ->  .versions/monkeyPaw_v001.json   (first update)
    monkeyPaw.json  ->  .versions/monkeyPaw_v002.json   (second update)

The whole run is narrated through the floating ProgressOverlay wheel (app/
loading.py): archive -> write -> "Scene updated" as the ring completes, so the
update reads like the load it mirrors. The stages ride QTimer.singleShot so
the wheel repaints between them (the same chunked-flow pattern as SceneLoadFlow).

The version helpers are pure pathlib and Qt-free — unit-testable without a
window (tests/unit/test_scene_update.py).
"""

from __future__ import annotations

import json
import re
import shutil
from pathlib import Path

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QFileDialog

VERSIONS_DIRNAME = ".versions"

# wheel pacing (ms): short beats so the overlay visibly runs, never blocks
_BEAT_MS = 90


def versions_dir(scene_path) -> Path:
    """Hidden archive folder that sits next to the scene file."""
    return Path(scene_path).parent / VERSIONS_DIRNAME


def next_version_number(scene_path) -> int:
    """Highest existing ``<stem>_vNNN.json`` in the archive + 1 (starts at 1)."""
    stem = Path(scene_path).stem
    pat = re.compile(rf"^{re.escape(stem)}_v(\d{{3,}})\.json$")
    top = 0
    d = versions_dir(scene_path)
    if d.is_dir():
        for f in d.iterdir():
            m = pat.match(f.name)
            if m:
                top = max(top, int(m.group(1)))
    return top + 1


def archive_scene_copy(scene_path) -> Path | None:
    """Copy the current on-disk scene into ``.versions/<stem>_vNNN.json``.
    Returns the archive path, or None when there is no previous file to
    protect (first save of a never-saved scene)."""
    src = Path(scene_path)
    if not src.is_file():
        return None
    n = next_version_number(src)
    dst = versions_dir(src) / f"{src.stem}_v{n:03d}.json"
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)
    return dst


class SceneFileMixin:
    """MainWindow helper; needs self.viewport, self.scene_path, self.loading,
    self.set_status, self.open_scene (+ SubSceneMixin._prompt_save_current_scene
    for the never-saved Update fallback)."""

    def act_save(self):
        path, _ = QFileDialog.getSaveFileName(self, "Save scene", "scene.json", "JSON (*.json)")
        if not path:
            return
        Path(path).write_text(json.dumps(self.viewport.save_state(), indent=4), encoding="utf-8")
        self.scene_path = path        # 'o' sub-scenes are filed under this name
        self._nav.set_home(path)      # first save anchors the ⌂ home scene
        self.set_status(f"saved preview scene -> {path}")

    def act_load(self):
        # dev convenience: boot the dialog in the parity-corpus folder when the
        # repo checkout is there (a frozen exe has none — fall back to home).
        corpus = Path(__file__).resolve().parents[3] / "tests" / "compat" / "corpus"
        start = str(corpus) if corpus.is_dir() else str(Path.home())
        path, _ = QFileDialog.getOpenFileName(self, "Load scene", start, "JSON (*.json)")
        if not path:
            return
        # a load rewrites the whole scene: any open popup edit loses its
        # meaning, so drop its undo scope (and the panels) before restoring.
        self._close_edit(False)
        if self._popup_open:
            self._close_popups()      # slides panels out + clears keymap state
        self.open_scene(path)

    # ------------------------------------------------------- update (Ctrl+U)
    def act_update_scene(self):
        """File ▸ Update Scene (`Ctrl+U`): overwrite the current scene file
        with the live viewport state, archiving the previous copy first.
        A never-saved scene falls back to SAVE (nothing to version yet)."""
        if not getattr(self, "scene_path", None):
            self._prompt_save_current_scene()
            if getattr(self, "scene_path", None):
                self.set_status("scene saved first — nothing to archive yet, "
                                "Ctrl+U now updates it")
            else:
                self.set_status("update needs the scene saved first")
            return
        path = Path(self.scene_path)
        ov = self.loading
        ov.begin("Updating scene", path.name)
        ov.set_stage(0.10, "Archiving previous version", path.name)
        # one beat per stage so the wheel actually animates (loading.py pattern)
        QTimer.singleShot(_BEAT_MS, lambda: self._update_archive(path, ov))

    def _update_archive(self, path: Path, ov):
        try:
            archived = archive_scene_copy(path)
        except Exception as ex:               # never crash the GUI over a copy
            self.set_status(f"scene update failed: could not archive: {ex}")
            ov.finish("Update failed")
            return
        detail = archived.name if archived else "no previous file"
        ov.set_stage(0.55, "Writing scene file", detail)
        QTimer.singleShot(_BEAT_MS, lambda: self._update_write(path, ov, archived))

    def _update_write(self, path: Path, ov, archived):
        try:
            path.write_text(json.dumps(self.viewport.save_state(), indent=4),
                            encoding="utf-8")
        except Exception as ex:
            self.set_status(f"scene update failed: {ex}")
            ov.finish("Update failed")
            return
        tag = (f"v{next_version_number(path) - 1:03d} archived" if archived
               else "saved")
        self.set_status(f"scene updated -> {path}"
                        + (f" (old copy .versions/{archived.name})" if archived else ""))
        ov.set_stage(0.95, "Scene written", path.name)
        QTimer.singleShot(_BEAT_MS, lambda: ov.finish(f"Scene updated — {tag}"))
