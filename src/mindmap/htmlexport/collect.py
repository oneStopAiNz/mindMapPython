"""Scene-tree collection for the HTML export (Qt-free).

``SceneLibrary`` owns the embedded scene set: the root scene (from file or
live viewport state) plus every ``subscene`` link (the 'o' graph,
app/subscene.py semantics), discovered lazily as scenes are built. Each
scene is keyed by a posix path relative to the root's directory — the same
key the viewer uses to switch scenes, so the JS never needs path logic.
Files missing on disk are seeded in memory with ``basic_subscene_state()``
(what pressing 'o' on a broken link does in the app, marked "recreated").

``runtime_from_document`` mirrors the headless half of
``Viewport.iter_load_state`` (decode + _box_y/glitch defaults + skyline
regen D21/D22 + manifest normalisation) without touching GL;
``runtime_from_viewport`` reads the same shape out of a live Viewport for the
GUI export (camera, SAO, helper and panning state included — the CLI/env
tweaks are already baked into that state when the GUI booted them).
"""

from __future__ import annotations

import json
from pathlib import Path

from mindmap.app.bootscene import boot_fillers
from mindmap.app.subscene import basic_subscene_state
from mindmap.assets.manifest import normalize as normalize_assets
from mindmap.io.scene_json import decode_scene
from mindmap.spec_constants import TOPIC

MAX_SCENES = 64           # runaway-link guard; real maps are far smaller


def norm_key(root_dir: Path, target: Path) -> str:
    """Stable posix key for an embedded scene (relative to the root folder;
    anything outside gets its own file name under ``outside/``)."""
    for base in (root_dir, Path(root_dir).resolve() if root_dir else None):
        try:
            return Path(target).relative_to(base).as_posix()
        except (ValueError, TypeError):
            continue
    try:
        return Path(target).resolve().relative_to(Path(root_dir).resolve()).as_posix()
    except (ValueError, OSError, TypeError):
        return "outside/" + Path(target).name


def resolve_link(raw: str, owner_dir: Path | None) -> Path | None:
    """Entity ``subscene`` string -> absolute file path (resolve_subscene_link
    semantics: relative links resolve against the owning scene's folder,
    absolute values pass through)."""
    raw = str(raw or "").strip()
    if not raw:
        return None
    p = Path(raw)
    if not p.is_absolute():
        p = (owner_dir or Path.cwd()) / raw
    return p


class SceneLibrary:
    """key -> record {"key","path","doc","recreated"}; BFS over the links."""

    def __init__(self, log=None) -> None:
        self.log = log or (lambda m: None)
        self.root_dir: Path | None = None
        self.records: dict[str, dict] = {}
        self._queue: list[str] = []           # keys whose links are unwalked

    # -- registration ---------------------------------------------------------
    def add_root_file(self, path) -> str:
        p = Path(path).resolve()
        self.root_dir = p.parent
        key = norm_key(self.root_dir, p)
        self._register(key, p, self._read(p))
        return key

    def add_root_runtime(self, runtime: dict, path_hint=None) -> str:
        """GUI export: the root scene is the LIVE viewport (possibly unsaved
        edits, glitch flags, moved topics), so it arrives as an already
        decoded runtime dict instead of a file document."""
        if self.root_dir is None:
            self.root_dir = (Path(path_hint).parent if path_hint else Path.cwd())
        key = norm_key(self.root_dir, Path(path_hint) if path_hint
                       else self.root_dir / "scene.json")
        hint = Path(path_hint) if path_hint else None
        try:
            hint = hint if (hint and hint.exists()) else None
        except OSError:
            hint = None
        self._register(key, hint, None, runtime)
        return key

    def _register(self, key: str, path: Path | None, doc: dict | None,
                  runtime: dict | None = None) -> dict:
        recreated = doc is None and runtime is None
        if recreated:
            doc = basic_subscene_state()
            self.log(f"html-export: {key} re-seeded (missing on disk)")
        rec = {"key": key, "path": path, "doc": doc, "recreated": recreated,
               "runtime": runtime}
        self.records[key] = rec
        self._queue.append(key)
        return rec

    def _read(self, path: Path) -> dict | None:
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return None

    # -- walking ---------------------------------------------------------------
    def pending(self) -> bool:
        return bool(self._queue) and len(self.records) < MAX_SCENES

    def next_key(self) -> str:
        return self._queue.pop(0)

    def owner_dir(self, key: str) -> Path | None:
        rec = self.records[key]
        return Path(rec["path"]).parent if rec.get("path") else self.root_dir

    def key_for_link(self, owner_key: str, raw: str) -> str | None:
        """Resolve an entity's subscene link to an embedded key, registering
        (and queueing) the target when it is new. None = no/unresolvable link."""
        target = resolve_link(raw, self.owner_dir(owner_key))
        if target is None:
            return None
        key = norm_key(self.root_dir or Path.cwd(), target)
        if key in self.records:
            return key
        if len(self.records) >= MAX_SCENES:
            self.log(f"html-export: link walk stopped at {MAX_SCENES} scenes")
            return None
        exists = False
        try:
            exists = target.is_file()
        except OSError:
            pass
        self._register(key, target if exists else None,
                       self._read(target) if exists else None)
        return key


# ------------------------------------------------------------- runtime state
def runtime_from_document(doc: dict) -> dict:
    """decode_scene + the viewport-load defaults (iter_load_state minus GL)."""
    st = decode_scene(doc)
    for t in st["topics"]:
        t["_box_y"] = TOPIC.box_y_offset
        t.setdefault("glitch", False)
    st["links"] = [{"a": l["parent"], "b": l["child"], "helper": l.get("helper")}
                   for l in st["links"]]
    for c in st["fillers"]:
        for q in c["cubes"]:
            q.setdefault("_box_y", 0.0)
    if not st["fillers"] or sum(len(c.get("cubes") or []) for c in st["fillers"]) == 0:
        st["fillers"] = boot_fillers()            # D21/D22 skyline regeneration
    st["assets"] = normalize_assets(st.get("assets") or [])
    return {"camera": {"position": [float(v) for v in st["camera"]["position"]],
                       "target": [float(v) for v in st["target"]]},
            "topics": st["topics"], "links": st["links"],
            "fillers": st["fillers"], "assets": st["assets"],
            "flags": {"sao": True, "linkHelpers": True, "screenPan": False},
            "marker": [0.0, 0.0]}


def runtime_from_viewport(vp) -> dict:
    """The live viewport's current state in the same runtime shape."""
    return {
        "camera": {"position": [float(v) for v in vp.camera.position()],
                   "target": [float(v) for v in vp.camera.target]},
        "topics": list(vp.topics),
        "links": [dict(l) for l in vp.links],
        "fillers": vp.fillers,
        "assets": vp.nodes_to_manifest() if getattr(vp, "asset_nodes", None)
                  else list(getattr(vp, "asset_manifest", []) or []),
        "flags": {"sao": bool(vp.sao_enabled),
                  "linkHelpers": bool(vp.show_link_helpers),
                  "screenPan": bool(vp.camera.screen_space_panning)},
        # [x, z, y]: the viewer destructures the third component with a 0.5
        # default, so old exports and a ground marker both stay on the floor;
        # a walk-mode splat pivot floats the exported helper mid-air
        "marker": [float(v) for v in getattr(vp, "axis_marker", (0.0, 0.0))]
                  + [float(getattr(vp, "axis_marker_y", 0.5))],
    }
