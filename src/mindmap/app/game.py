"""Game wiring on the window side (§6.20): trigger engine + audio bus.

The Qt-free rule machine lives in mindmap/game/triggers.py; this module is the
glue MainWindow composes in:

  * owns the TriggerEngine (rules come from the loaded scene's ``triggers``
    key, scene_json §6.20) and the AudioBus;
  * bridges the viewport's two seams — ``vp.on_overlay_event(name, payload)``
    (overlay.started / overlay.closed, fired by app/video_overlay.py) and
    ``vp.on_camera_poll(now_ms)`` (ActionsMixin._tick) — into the engine;
  * implements the ACTION registry: set_attr (undoable topic/asset edit),
    load_snapshot (the F8 replay flow, dialog-free), ambient / sfx (audio).

Deliberate policy (user decision 2026-12-23): an ABORTED overlay (Esc/click/
error) fires NO game events — only a clip that played to its end does. A game
must never crash on data: every engine callback is defensive, unknown actions
and file misses only land in the status bar.
"""

from __future__ import annotations

from pathlib import Path

from mindmap.app.audio import AudioBus
from mindmap.game.triggers import TriggerEngine
from mindmap.io.scene_json import as_rgb01

# attributes a trigger may rewrite per entity kind (values arrive from JSON)
_TOPIC_COLOR = {"color": "base", "text_color": "text", "light_color": "light"}
_TOPIC_FLOAT = ("light_intensity", "text_size")
_TOPIC_BOOL = ("light_off", "glitch")
_ASSET_FLOAT = ("brightness", "gamma", "contrast", "saturation")
_ASSET_BOOL = ("visible", "has_light", "light_off")


def scene_relative(base_dir, rel: str) -> Path:
    """Resolve a rule path against the scene folder (abs paths kept, back
    slashes normalised) — same convention as assets/documents/planes."""
    p = Path(str(rel).replace("\\", "/"))
    if p.is_absolute() or not base_dir:
        return p
    return Path(base_dir) / p


def find_entity(vp, target: str):
    """('topic'|'asset', dict, uid) or (None, None, None). Targets resolve by
    uid first, then by the exact label text (message) / asset name — a scene
    author should not have to copy opaque uids into rules."""
    want = str(target)
    for t in getattr(vp, "topics", []):
        if str(t.get("uid")) == want:
            return "topic", t, t.get("uid")
    for n in getattr(vp, "asset_nodes", []):
        if str(n.get("uid")) == want:
            return "asset", n, n.get("uid")
    for t in getattr(vp, "topics", []):
        if (t.get("message") or "") == want:
            return "topic", t, t.get("uid")
    for n in getattr(vp, "asset_nodes", []):
        if (n.get("name") or "") == want or (n.get("message") or "") == want:
            return "asset", n, n.get("uid")
    return None, None, None


def _as_vec3(v):
    if isinstance(v, (list, tuple)) and len(v) == 3:
        return [float(x) for x in v]
    raise ValueError(f"needs [x, y, z], got {v!r}")


def apply_attr(vp, target: str, attr: str, value):
    """One undoable attribute write on a topic/asset (the set_attr action).
    Returns (ok, human_msg). Colour attrs keep the codec contract: the base
    ``color`` replaces the colour and CLEARS the component overrides (the box
    text/light follow), ``text_color``/``light_color`` set one override."""
    kind, obj, uid = find_entity(vp, target)
    if obj is None:
        return False, f"no topic/asset matches {target!r}"
    try:
        if attr in _TOPIC_COLOR:
            rgb = as_rgb01(value)
            if attr == "color":
                # base colour wins everywhere: replace it, drop the overrides
                # (component_colors + encode treat a missing override as "base")
                obj["color"] = list(rgb)
                obj["overrides"] = {}
            else:
                from mindmap.io.scene_json import set_component_color
                set_component_color(obj, _TOPIC_COLOR[attr], rgb)
            vp.update()               # colours are per-frame uniforms (no rebuild)
            return True, f"{kind} {uid} {attr} -> #{''.join(f'{int(round(c*255)):02x}' for c in rgb)}"
        if attr == "message":
            obj["message"] = str(value)
            entry = vp._text_cache.pop(uid, None)
            if entry:                 # queued GC, never freed off-context (D24)
                vp._text_gc.append((entry[1], entry[2]))
            vp.update()
            return True, f"{kind} {uid} label -> {str(value)[:40]!r}"
        if attr in _TOPIC_FLOAT or attr in _ASSET_FLOAT:
            obj[attr] = float(value)
            vp.update()
            return True, f"{kind} {uid} {attr} -> {float(value):g}"
        if attr in _TOPIC_BOOL or attr in _ASSET_BOOL:
            obj[attr] = bool(value)
            vp.update()
            return True, f"{kind} {uid} {attr} -> {bool(value)}"
        if attr in ("pos", "rot", "scale"):
            obj[attr] = _as_vec3(value)
            vp._links_dirty = True    # link chords follow the boxes
            vp.update()
            return True, f"{kind} {uid} {attr} -> {obj[attr]}"
    except (TypeError, ValueError) as ex:
        return False, f"bad set_attr {attr}: {ex}"
    return False, f"attribute {attr!r} not editable by triggers " \
                  f"on a {kind}"


class TriggersMixin:
    """MainWindow composition piece. Needs self.viewport / set_status /
    scene_path / act_load_snapshot (SnapshotMixin)."""

    def _init_game(self):
        self.audio = AudioBus(parent=self, log=self.set_status)
        self.engine = TriggerEngine(actions={
            "set_attr": self._game_set_attr,
            "load_snapshot": self._game_load_snapshot,
            "ambient": self._game_ambient,
            "sfx": self._game_sfx,
        }, log=self._game_note)
        vp = self.viewport
        vp.on_overlay_event = self._on_overlay_event
        vp.on_camera_poll = self._on_camera_poll
        vp.on_triggers_changed = self._game_triggers_changed
        self.engine.set_rules(list(getattr(vp, "triggers", None) or []))

    # ------------------------------------------------------------- viewport glue
    def _on_overlay_event(self, name: str, payload: dict):
        if name == "overlay.closed" and \
                (payload or {}).get("reason") != "finished":
            return          # Esc/click aborts stay silent (locked decision)
        self.engine.feed_event(name, payload)

    def _on_camera_poll(self, now_ms: float):
        eng = getattr(self, "engine", None)
        if eng is None or not eng.poll_wanted():
            return
        vp = self.viewport
        c = vp.camera
        eng.poll_camera(now_ms, c.position(), c.target)
        vis = eng.zone_vis(now_ms)           # box colours for ZonePreviewMixin
        if vis != getattr(vp, "_zone_vis", None):
            vp._zone_vis = vis
            if vp.zone_preview_on or getattr(vp, "_zone_edit", False):
                vp.update()                  # repaint exactly on phase change

    def _game_scene_loaded(self):
        """Called by SceneOpenMixin.open_scene once the new scene is live."""
        self.audio.stop_ambient(fade_ms=0)
        rules = list(getattr(self.viewport, "triggers", None) or [])
        self.engine.set_rules(rules)
        self.engine.feed_event("scene.loaded", {"scene": self.scene_path or ""})
        dlg = getattr(self, "_trigger_dlg", None)
        if dlg is not None:
            dlg.reload()          # open Scene Triggers dialog tracks the scene
        if rules:
            self.set_status(f"scene triggers armed: {len(rules)} rule(s)")

    def _game_triggers_changed(self, rules):
        """Viewport-side rule-list edit (delete-trigger-zone key): re-arm the
        live engine from the scene list + refresh an open dialog."""
        self.engine.set_rules(list(rules or []))
        dlg = getattr(self, "_trigger_dlg", None)
        if dlg is not None:
            dlg.reload()

    def _game_note(self, msg: str):
        self.set_status(f"trigger: {msg}")

    def _game_base_dir(self) -> str:
        return getattr(self.viewport, "scene_dir", "") \
            or (str(Path(self.scene_path).parent) if self.scene_path else "")

    # ------------------------------------------------------------- action impls
    def _game_set_attr(self, a: dict, rule: dict, payload: dict):
        vp = self.viewport
        vp.begin_edit()                 # one rule action = one undo step
        try:
            ok, msg = apply_attr(vp, a["target"], a["attr"], a["value"])
        finally:
            vp.end_edit(commit=ok)
        self.set_status(f"trigger [{rule.get('name') or rule['uid']}]: {msg}")
        if ok:
            self._sync_outliner()

    def _game_load_snapshot(self, a: dict, rule: dict, payload: dict):
        p = scene_relative(self._game_base_dir(), a["path"])
        if not p.is_file():
            self.set_status(f"trigger: snapshot file missing: {p}")
            return
        self.act_load_snapshot(path=str(p))   # F8 flow, dialog pre-answered

    def _game_ambient(self, a: dict, rule: dict, payload: dict):
        file = a.get("file") or ""
        if not file:
            self.audio.stop_ambient(fade_ms=a.get("fade_ms", 800.0))
            self.set_status(f"trigger: ambient stopped "
                            f"[{rule.get('name') or rule['uid']}]")
            return
        p = scene_relative(self._game_base_dir(), file)
        if not p.is_file():
            self.set_status(f"trigger: ambient file missing: {p}")
            return
        self.audio.set_ambient(str(p), volume=a.get("volume", 0.6),
                               fade_ms=a.get("fade_ms", 1200.0))
        self.set_status(f"trigger: ambient -> {p.name}")

    def _game_sfx(self, a: dict, rule: dict, payload: dict):
        p = scene_relative(self._game_base_dir(), a.get("file") or "")
        self.audio.sfx(str(p), volume=a.get("volume", 1.0))   # logs misses

    def _sync_outliner(self):
        """Rule-driven label/colour/visibility changes: nudge the dock rows."""
        d = getattr(self, "outliner", None)
        if d is not None and not d.isHidden():
            try:
                d.refresh()
            except Exception:
                pass
