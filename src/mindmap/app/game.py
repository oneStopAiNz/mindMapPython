"""Game wiring on the window side (§6.20): trigger engine + audio bus.

The Qt-free rule machine lives in mindmap/game/triggers.py; this module is the
glue MainWindow composes in:

  * owns the TriggerEngine (rules come from the loaded scene's ``triggers``
    key, scene_json §6.20) and the AudioBus;
  * bridges the viewport's three seams — ``vp.on_overlay_event(name, payload)``
    (overlay.started / overlay.closed, fired by app/video_overlay.py),
    ``vp.on_camera_poll(now_ms)`` (ActionsMixin._tick) and, since 2026-12-25,
    ``vp.on_scene_click(name, payload)`` (click.object / click.zone fired by
    PickMixin.select_with_click, §6.20b) — into the engine;
  * arms the engine ONLY in GAME MODE (runtime F6 switch, §6.22): the mode
    flip feeds ``scene.loaded`` too, so entering the game is press-start;
  * implements the ACTION registry: set_attr (undoable topic/asset edit),
    load_snapshot (the F8 replay flow, dialog-free), ambient / sfx (audio),
    plus the ``when``-gate OBSERVER (_game_observe reads live entity attrs,
    colours as '#rrggbb', MISSING for unknown target/attr).

Deliberate policy (user decision 2026-12-23): an ABORTED overlay (Esc/click/
error) fires NO game events — only a clip that played to its end does. A game
must never crash on data: every engine callback is defensive, unknown actions
and file misses only land in the status bar.
"""

from __future__ import annotations

from pathlib import Path

from mindmap.app.audio import AudioBus
from mindmap.game.conditions import MISSING
from mindmap.game.triggers import TriggerEngine
from mindmap.io.scene_json import as_rgb01, component_colors


def _hex(rgb) -> str:
    return "#" + "".join(f"{int(round(max(0.0, min(1.0, float(c))) * 255)):02x}"
                         for c in rgb)

# attributes a trigger may rewrite per entity kind (values arrive from JSON)
_TOPIC_COLOR = {"color": "base", "text_color": "text", "light_color": "light"}
_TOPIC_FLOAT = ("light_intensity", "text_size")
_TOPIC_BOOL = ("light_off", "glitch")
_ASSET_FLOAT = ("brightness", "gamma", "contrast", "saturation")
_ASSET_BOOL = ("visible", "has_light", "light_off")
# observer-side fallbacks: an entity that never stored the key still HAS the
# value the renderer assumes (mirrors scene_json decode defaults, §6.20b)
_ATTR_DEFAULT = {"visible": True, "has_light": False, "light_off": False,
                 "glitch": False, "brightness": 1.0, "gamma": 1.0,
                 "contrast": 1.0, "saturation": 1.0, "text_size": 1.0,
                 "light_intensity": 1.0}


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
        }, log=self._game_note, observe=self._game_observe)
        vp = self.viewport
        vp.on_overlay_event = self._on_overlay_event
        vp.on_camera_poll = self._on_camera_poll
        vp.on_triggers_changed = self._game_triggers_changed
        vp.on_scene_click = self._on_scene_click
        # triggers are PLAY things: an editor-mode window keeps the engine
        # cold (rules arm on entering GAME MODE, §6.20b / §6.22)
        self.engine.set_rules(list(getattr(vp, "triggers", None) or [])
                              if getattr(self, "game_mode", False) else [])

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
        armed = rules if getattr(self, "game_mode", False) else []
        self.engine.set_rules(armed)
        if armed:
            self.engine.feed_event("scene.loaded",
                                   {"scene": self.scene_path or ""})
        dlg = getattr(self, "_trigger_dlg", None)
        if dlg is not None:
            dlg.reload()          # open Scene Triggers dialog tracks the scene
        if rules and self.game_mode:
            self.set_status(f"scene triggers armed: {len(rules)} rule(s)")
        elif rules:
            self.set_status(f"{len(rules)} trigger rule(s) in this scene — "
                            "arm them with File ▸ Game Mode (F6)")

    def _game_triggers_changed(self, rules):
        """Viewport-side rule-list edit (delete-trigger-zone key): re-arm the
        live engine from the scene list + refresh an open dialog. Editor mode
        keeps the engine cold (§6.20b): only GAME MODE plays the rules."""
        rules = list(rules or [])
        self.engine.set_rules(rules if getattr(self, "game_mode", False)
                              else [])
        dlg = getattr(self, "_trigger_dlg", None)
        if dlg is not None:
            dlg.reload()

    def _game_mode_changed(self):
        """GAME MODE flipped at runtime (app/gamemode.py toggle): arm the
        engine with the scene's rules (and feed scene.loaded — the mode flip
        doubles as press-start), or disarm + silence on the way out."""
        vp = self.viewport
        vp.game_zones = bool(getattr(self, "game_mode", False))
        rules = list(getattr(vp, "triggers", None) or [])
        if self.game_mode:
            self.engine.set_rules(rules)
            if rules:
                self.engine.feed_event("scene.loaded",
                                       {"scene": self.scene_path or ""})
            self.set_status(f"game mode: {len(rules)} trigger rule(s) armed")
        else:
            self.engine.set_rules([])
            self.audio.stop_ambient(fade_ms=0)
            self.set_status("editor mode: scene triggers disarmed")

    def _on_scene_click(self, name: str, payload: dict):
        """Viewport glue (report_scene_click): a game-mode click landed on a
        topic/asset or a zone box face. In editor mode the engine is cold."""
        self.engine.feed_event(name, payload)

    def _game_observe(self, target: str, attr: str):
        """The engine's 'when' attr reader: current value of a topic/asset
        attribute, or conditions.MISSING. Colours answer as '#rrggbb' (the
        codec spelling an author writes); target resolution mirrors
        set_attr's (uid first, then label / asset name)."""
        kind, obj, _uid = find_entity(self.viewport, target)
        if obj is None:
            return MISSING
        if attr in _TOPIC_COLOR:
            comp = {"color": "box", "text_color": "text",
                    "light_color": "light"}[attr]
            if attr == "color":
                return _hex(obj.get("color", (1.0, 1.0, 1.0)))
            return _hex(component_colors(obj)[comp])
        if attr == "message":
            return str(obj.get("message") or "")
        if (attr in _TOPIC_FLOAT or attr in _TOPIC_BOOL or
                attr in _ASSET_FLOAT or attr in _ASSET_BOOL or
                attr in ("pos", "rot", "scale", "name", "half")):
            return obj.get(attr, _ATTR_DEFAULT.get(attr, MISSING))
        return MISSING

    def act_game_mode(self):
        """File ▸ Game Mode / F6 (2026-12-26, §6.22): switch the shell between
        editor and player. A --game boot refuses — it is a permanent viewer.
        The flip arms/disarms this very mixin's trigger engine (§6.20b)."""
        from mindmap.app import gamemode
        gamemode.toggle(self)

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
