"""Sub-scenes — the 'o' shortcut (app addition, 2026-12-06).

On a selected TOPIC or GLB ASSET:

  * No sub-scene linked yet  -> ask for a name, create the scene inside a
    folder named after the CURRENT scene (``<scene-dir>/<scene-stem>/<name>.json``),
    store the link as the entity's ``subscene`` attribute, save the current
    scene with that link, then open the new scene (basic setup: the procedural
    grid ground always paints, the file carries a single skyline cube).
  * A sub-scene is already linked -> no popup: load it straight into the
    viewport. A missing file on disk is (re)seeded with the basic setup first.

Pure helpers are Qt-free so they stay unit-testable without a widget; the
mixin only orchestrates dialogs, file writes and open_scene().
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from mindmap.io.scene_json import encode_scene
from mindmap.spec_constants import CAMERA, WORLD

# Windows rejects these in file names; word chars, spaces, '.' and '-' stay.
_BAD_CHARS = re.compile(r"[^\w .\-]+")
_WS = re.compile(r"\s+")


def sanitize_scene_name(name) -> str:
    """Filesystem-safe scene stem. Path separators and illegal characters
    collapse to '_'; leading/trailing dots and spaces (Windows hazards) go.
    Returns '' when nothing usable remains."""
    s = str(name or "").strip().strip(". ")
    s = _BAD_CHARS.sub("_", s)
    s = _WS.sub("_", s).strip("._ ")
    return "" if not s or set(s) <= {"_"} else s


def subscene_target(scene_path, stem: str):
    """(folder, file, rel_path) for a new sub-scene of ``scene_path``. The
    folder is named after the current scene's stem; rel_path is posix-relative
    to the current scene's directory so the whole folder can move together."""
    base = Path(scene_path)
    folder = base.parent / base.stem
    target = folder / f"{stem}.json"
    try:
        rel = target.relative_to(base.parent).as_posix()
    except ValueError:                # scene_path itself outside base.parent
        rel = target.as_posix()
    return folder, target, rel


def resolve_subscene_link(entity, scene_path) -> Path | None:
    """Absolute Path of the entity's linked sub-scene file, or None when the
    entity carries no link. Stored paths resolve against the current scene's
    directory (they are saved relative); absolute values pass through."""
    raw = str(entity.get("subscene") or "").strip()
    if not raw:
        return None
    p = Path(raw)
    if not p.is_absolute():
        base = Path(scene_path).parent if scene_path else Path.cwd()
        p = base / p
    return p


def basic_subscene_state() -> dict:
    """The seed document for a new sub-scene: no topics, home camera, and one
    skyline cube in a single filler cluster. The grid ground is procedural and
    paints in every scene (app/viewport_paint.py), so it needs no file data.
    One cube keeps the save non-empty — iter_load_state regenerates the full
    3x500 skyline for scenes whose fillers are absent/empty (D21/D22)."""
    h = 40.0
    fx, fz = WORLD.filler_footprint
    cube = {"pos": [0.0, h / 2.0, 0.0], "rot": [0.0, 0.0, 0.0],
            "scale": [float(fx), h, float(fz)], "_box_y": 0.0}
    state = {
        "camera": {"position": list(CAMERA.start_position), "rotation": [0.0, 0.0, 0.0]},
        "target": list(CAMERA.start_target),
        "topics": [], "links": [],
        "fillers": [{"gridPoint": 0.0, "colors": (0.73, 0.73, 0.73),
                     "cubes": [cube]}],
    }
    return encode_scene(state)


def write_basic_subscene(target: Path) -> bool:
    """Seed the new scene file. Returns True when a fresh file was written,
    False when it already existed (existing content is never clobbered)."""
    if target.exists():
        return False
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(basic_subscene_state(), indent=4),
                      encoding="utf-8")
    return True


class SubSceneMixin:
    """MainWindow helper: the 'o' action + its create/open paths. Needs
    self.viewport, self.scene_path, self.set_status, self.open_scene()."""

    def act_subscene(self):
        """Keymap action 'open_or_create_subscene' (bare key 'o'). Works on a
        selected topic or GLB asset only; filler cubes and empty selection
        return a status message instead of acting."""
        vp = self.viewport
        sel = vp._sel
        kind = sel.get("kind")
        if kind == "topic":
            entity = vp._topic(vp.selected_uid)
        elif kind == "asset":
            entity = sel.get("obj")
        else:
            entity = None
        if entity is None:
            self.set_status("o: select a topic or asset first "
                            "(sub-scenes link from either)")
            return
        link = resolve_subscene_link(entity, self.scene_path)
        if link is not None:
            fresh = write_basic_subscene(link)          # no-op when it exists
            label = Path(link).stem
            self.set_status(f"opening sub-scene '{label}'"
                            + (" (recreated)" if fresh else ""))
            self.open_scene(str(link))
            return
        self._create_subscene(entity, kind)

    def _create_subscene(self, entity, kind: str):
        """Name popup -> write the seed scene into the per-scene folder ->
        link the entity -> save the current scene -> open the new one."""
        from PySide6.QtWidgets import QInputDialog

        label = (entity.get("message") or entity.get("name") or "selection")
        name, ok = QInputDialog.getText(
            self, "New sub-scene",
            f"Name for the sub-scene of '{label}':")
        if not ok or not str(name).strip():
            self.set_status("sub-scene cancelled")
            return
        stem = sanitize_scene_name(name)
        if not stem:
            self.set_status("sub-scene name has no usable characters")
            return
        if not getattr(self, "scene_path", None):
            # the folder is named after the current scene: it must exist on disk
            self._prompt_save_current_scene()
            if not getattr(self, "scene_path", None):
                self.set_status("sub-scene needs the current scene saved first")
                return
        folder, target, rel = subscene_target(self.scene_path, stem)
        entity["subscene"] = rel
        if kind == "asset":
            self.viewport.asset_manifest = self.viewport.nodes_to_manifest()
        Path(self.scene_path).parent.mkdir(parents=True, exist_ok=True)
        Path(self.scene_path).write_text(
            json.dumps(self.viewport.save_state(), indent=4), encoding="utf-8")
        fresh = write_basic_subscene(target)
        self.set_status(
            f"sub-scene '{stem}' -> {folder.name}/{target.name} "
            + ("created" if fresh else "already existed")
            + "; scene saved — opening")
        self.open_scene(str(target))

    def _prompt_save_current_scene(self):
        """File-dialog fallback for a never-saved (boot) scene, mirroring the
        SAVE button. Sets self.scene_path on success."""
        from PySide6.QtWidgets import QFileDialog

        path, _ = QFileDialog.getSaveFileName(self, "Save scene", "scene.json",
                                              "JSON (*.json)")
        if path:
            Path(path).write_text(json.dumps(self.viewport.save_state(),
                                             indent=4), encoding="utf-8")
            self.scene_path = str(path)
            nav = getattr(self, "_nav", None)
            if nav is not None:       # first save anchors ⌂ home at the ROOT
                nav.set_home(str(path))  # scene, not the sub-scene about to open
