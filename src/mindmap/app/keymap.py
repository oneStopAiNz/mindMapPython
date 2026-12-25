"""Global keyboard shortcut registry.

Base table transcribed from the web app's document 'keydown' handler; since the
parity constraint was lifted (PLAN.md §12 D25) the app adds its own keys freely
(gizmo size +/- below). Actions are referenced by name; handlers are wired in
the app layer. 'when' predicates encode the guards (popup suppression via
show_text, gizmo-enabled requirements).

The keydown guard in the original: while the text popup is open (showText), the
GLOBAL handler ignores everything (only textAreaEvent on the textarea runs,
handling Ctrl+Enter). Reproduced via `global_suppressed_when_open_popup`.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable, Optional


@dataclass(frozen=True)
class Binding:
    key: str                    # matches KeyboardEvent.key from the web handler
    action: str
    # Guard names: 'gizmo_enabled' -> original `if(!this.control.enabled) return`
    #              'selection_is_topic' -> getTopicFromObject(selected) != null
    when: tuple = ()
    note: str = ""


# --- the web-app table (docs/parity-spec.md §4) plus app-added keys -----------
SPEC_BINDINGS: tuple[Binding, ...] = (
    Binding("w", "gizmo_translate", note="enables gizmo + visible"),
    Binding("e", "gizmo_rotate", note="enables gizmo + visible"),
    Binding("r", "gizmo_scale", note="enables gizmo + visible"),
    Binding("q", "toggle_pure_select",
            note="Maya-style select tool: hide the transform gizmo (pure "
                 "selection, no drag affordance); q again — or w/e/r — brings "
                 "it back. App change 2026-12-19: replaced the web row "
                 "'gizmo_toggle_space' (local⇄world), which moved to "
                 "View->Transform Ctrl+Shift+Q on the menu bar"),
    Binding("=", "gizmo_grow", when=("gizmo_enabled",),
            note="app addition (D25): scale transform gizmo up ('+' alias); "
                 "shadowed by walk mode 2026-12-20 — while walking =/+ step "
                 "the WALK SPEED instead (app/walk.py)"),
    Binding("+", "gizmo_grow", when=("gizmo_enabled",),
            note="shifted '=' — same action as the row above (also walk-speed "
                 "up while walking)"),
    Binding("-", "gizmo_shrink", when=("gizmo_enabled",),
            note="app addition (D25): scale transform gizmo down; shadowed "
                 "by walk mode 2026-12-20 — while walking -/_ step the WALK "
                 "SPEED instead"),
    Binding("_", "gizmo_shrink", when=("gizmo_enabled",),
            note="shifted '-' — same action as the row above (also walk-speed "
                 "down while walking)"),
    Binding("d", "duplicate_selected", when=("gizmo_enabled", "selection_not_text_mesh")),
    Binding("Delete", "delete_selected"),
    Binding("s", "toggle_select_mode"),
    Binding("f", "frame_selection",
            note="app change 2026-12-23: FRAME the selection — camera solves "
                 "the exact fit distance from the entity's world AABB + "
                 "frustum angles and the orbit clamps are bypassed (target "
                 "Y, dolly band, polar). Replaces the deprecated web "
                 "focus_selection fly (fixed +100y/-200z settle offset, "
                 "size-blind); that method stays callable for legacy use"),
    Binding("l", "light_or_link", when=("nodes_selected_arity",),
            note="1 node: toggle light; 2 nodes: create link"),
    Binding("c", "open_color_popup", when=("gizmo_enabled",)),
    Binding("b", "open_tone_popup", when=("gizmo_enabled",),
            note="app addition (2026-12-22): tone popup for the selected GLB/"
                 "splat asset — brightness · gamma · contrast · saturation "
                 "(scene.json + export persisted; topics use c colours)"),
    Binding("t", "open_text_popup", when=("gizmo_enabled",)),
    Binding("k", "open_meta_panel", when=("gizmo_enabled",),
            note="app addition (2026-12-21): edit the selected topic/asset/splat "
                 "notes · tags · documents (io/entity_meta; §6.16)"),
    Binding("m", "apply_animated_shader", when=("selection_is_topic",)),
    Binding("h", "toggle_visibility",
            note="app addition (2026-12-23): hide/show every selected topic/GLB/"
                 "splat (SceneEntity.visible, §6.21) — invisible entities paint "
                 "nothing (box, label, point light), are un-pickable by ray, "
                 "show a slashed glyph + '· hidden' in the outliner, persist as "
                 "an additive scene.json 'visible' key and drop out of the HTML "
                 "export; select the outliner row and press h again to re-show"),
    Binding("o", "open_or_create_subscene",
            note="app addition: sub-scene for the selected topic/asset — "
                 "loads the linked scene, else asks for a name and creates it"),
    Binding("i", "attach_images",
            note="app addition (2026-12-10): attach image file(s) + tags to "
                 "the selected topic/asset (store: assets/images/<uid>.* + "
                 "<uid>.json; no selection -> the Unsorted gallery shelf)"),
    Binding("v", "jump_video",
            note="app addition (2026-12-14): on a video-distill topic, open the "
                 "source video at this topic's timestamp (§6.14); double-click "
                 "does the same automatically"),
    Binding("F12", "toggle_fullscreen",
            note="app addition (2026-12-14): viewport-only fullscreen — hides "
                 "menu bar, header strip, status bar and outliner dock; F12 "
                 "again (or Esc) restores them"),
    Binding("F9", "save_snapshot",
            note="app addition (2026-12-22): snapshot.png at screen "
                 "resolution — auto F12 fullscreen, painted frame saved with "
                 "the render camera embedded (PNG tEXt 'MindMapCamera', "
                 "fade_seconds default included), window state restored "
                 "(app/snapshot.py, §6.18); suppressed while a popup is open"),
    Binding("F8", "load_snapshot",
            note="app addition (2026-12-23): File ▸ Load Snapshot + Play "
                 "Video… — pick snapshot.png, the camera walks to the "
                 "embedded pose and the viewport fades into the sibling "
                 "video's frame 0; when the clip ends the F12 replay "
                 "fullscreen STAYS (F12/Esc exit manually, §6.18); "
                 "suppressed while a popup is open"),
    Binding("F6", "toggle_game_mode",
            note="app addition (2026-12-26): switch between EDITOR and GAME "
                 "MODE at runtime (same as File ▸ Game Mode) — the scene "
                 "trigger layer (§6.20) only plays in game mode, and zone "
                 "boxes become clickable invisible buttons; refused on a "
                 "--game viewer boot (app/gamemode.py, §6.22)"),
    Binding("F7", "toggle_trigger_preview",
            note="app addition (2026-12-23): wireframe zone-preview boxes "
                 "for the scene trigger rules (§6.20) — colour = live rule "
                 "state (cyan armed / amber dwell / green visit / red "
                 "cooldown / grey disabled); the boxes also show whenever "
                 "Edit ▸ Scene Triggers… is open"),
    Binding("Escape", "exit_fullscreen",
            note="app addition: leaves F12 fullscreen; no-ops in windowed "
                 "mode (the focused text popup consumes its own Esc first)"),
    Binding("PageDown", "tour_child_back", when=("selected_topic_has_links",)),
    Binding("PageUp", "tour_child_forward", when=("selected_topic_has_links",),
            note="quirk: index double-advances after PageDown (spec §7.2)"),
    Binding("[", "pose_prev",
            note="web app crashes on empty list; we no-op (decision D4)"),
    Binding("]", "pose_next"),
    Binding("`", "toggle_diagnostics",
            note="app addition: live bundle-block boxes (green = near, dark red = other)"),
    Binding("*", "toggle_lod_rings",
            note="app addition: LOD ring overlay (wire spheres at each ring boundary, "
                 "blocks coloured by wanted level)"),
    Binding("\\", "toggle_lod_osd",
            note="app addition (2026-12-24): LOD budget OSD — text panel with the live "
                 "splat-LOD numbers (effective ramp budget + % consumed, blocks per "
                 "level, inflight/failed/stuck records, atlas holes, hidden/error "
                 "nodes) and disappearance flags (app/viewport_lod_osd.py). While "
                 "shown, it also RECORDS the camera + telemetry track "
                 "(app/lod_recorder.py), auto-saved to lodRecordings/ on toggle-off"),
    Binding(".", "toggle_lod_playback",
            note="app addition (2026-12-24): play the LOD capture — the camera walks "
                 "the recorded orbit path at recording pace, the OSD panel re-renders "
                 "the recorded snapshot at the playhead, the eye path draws in world "
                 "space with red boxes at flag events; '.' pauses/resumes, '\\' "
                 "ends and restores the camera"),
    Binding(",", "lod_playback_step",
            note="app addition (2026-12-24): during LOD playback, pause and jump "
                 "back ~1 s (30 samples; the mouse wheel scrubs, app/viewport.py)"),
    Binding("/", "toggle_walk",
            note="app addition (2026-12-17): first-person walk mode on/off — "
                 "WASD move, right-drag look, Shift sprint, Q/E "
                 "rise/sink, wheel or +/- tunes speed; Esc or / exits (camera stays "
                 "put). Ctrl+click a splat floats the insertion helper onto "
                 "that single Gaussian and the next exit orbits on it — the "
                 "pivot click is live in every mode (outside walk the orbit "
                 "rig re-anchors on it immediately); "
                 "Ctrl+double-click also turns to face it and walks there "
                 "(any key or look-drag takes back control). "
                 "Editing stays live — the walker's event filter shadows "
                 "only the movement letters and +/- (they step walk speed while walking); "
                  "other keys + clicks still work"),
    Binding("Enter", "commit_text", when=("text_popup_open", "ctrl_held"),
            note="only inside the text popup (textAreaEvent); empty selection "
                 "path deletes current selection then creates topic (spec §7.8)"),
)

GLOBAL_KEYS = {b.key for b in SPEC_BINDINGS if "text_popup_open" not in b.when}

# Keys that bypass the popup-suppression guard: fullscreen must stay
# escapable (Esc) and re-toggleable (F12) even while a popup panel is open.
NEVER_SUPPRESSED = {"F12", "Escape"}


@dataclass
class Keymap:
    """Runtime registry; engine actions register handlers by name."""
    handlers: dict[str, Callable[[], None]] = field(default_factory=dict)
    state: dict[str, bool] = field(default_factory=lambda: {
        "show_text_popup": False,
        "gizmo_enabled": True,      # TransformControls.enabled default in original
        "ctrl_held": False,
        "walk_active": False,       # app/walk.py walking (set on enter/exit; the
                                    # walker's event filter, not dispatch, owns keys)
    })

    def register(self, action: str, handler: Callable[[], None]) -> None:
        self.handlers[action] = handler

    def dispatch(self, key: str, *, ctrl: bool = False) -> Optional[str]:
        """Return action name executed (for tests/logging). Mirrors handler order.
        Note: walk mode (app/walk.py) does NOT freeze the keymap — edit keys
        stay live while walking. The walker's own event filter swallows the
        movement letters (W/A/S/D/Q/E…) before they ever reach this method."""
        self.state["ctrl_held"] = ctrl
        popup = self.state["show_text_popup"]
        for b in SPEC_BINDINGS:
            if b.key != key:
                continue
            if "text_popup_open" in b.when:
                if not popup or not ctrl:
                    continue
            elif popup and b.key not in NEVER_SUPPRESSED:
                continue  # global handler suppressed while popup open (spec §4)
            if "gizmo_enabled" in b.when and not self.state["gizmo_enabled"]:
                continue
            if action := self.handlers.get(b.action):
                action()
                return b.action
            return b.action  # recognized but not yet wired
        return None
