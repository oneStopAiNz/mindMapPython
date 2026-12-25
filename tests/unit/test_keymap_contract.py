"""Keyboard shortcut behaviour tests.

The webApp-parity constraint was lifted on 2026-12-04 (PLAN.md §12 D25): this
table used to assert "same 17 rows as the deployed web app + nothing else".
That is no longer the contract — bindings may evolve (e.g. the gizmo-size
+/- keys are app additions). What stays pinned here is the dispatch BEHAVIOUR:
guards, popup suppression, and the actions the app promises to answer.
"""

import pytest

from mindmap.app.keymap import NEVER_SUPPRESSED, SPEC_BINDINGS, GLOBAL_KEYS, Keymap

# actions the app must always answer (the web inheritance + D25 additions)
EXPECTED_ACTIONS = {
    "gizmo_translate", "gizmo_rotate", "gizmo_scale", "toggle_pure_select",
    "gizmo_grow", "gizmo_shrink",
    "duplicate_selected", "delete_selected", "toggle_select_mode",
    "frame_selection", "light_or_link", "open_color_popup", "open_text_popup",
    "open_tone_popup",
    "open_meta_panel",
    "apply_animated_shader", "open_or_create_subscene", "attach_images",
    "jump_video", "toggle_visibility",
    "tour_child_back", "tour_child_forward",
    "pose_prev", "pose_next", "commit_text",
    "toggle_fullscreen", "exit_fullscreen", "toggle_diagnostics",
    "toggle_lod_rings", "toggle_walk", "save_snapshot", "load_snapshot",
    "toggle_trigger_preview", "toggle_game_mode", "toggle_lod_osd",
    "toggle_lod_playback",
    "lod_playback_step",
}


def test_subscene_key_bound():
    """App addition: bare 'o' opens/creates a sub-scene for the selection."""
    rows = [b for b in SPEC_BINDINGS if b.action == "open_or_create_subscene"]
    assert [b.key for b in rows] == ["o"]
    assert rows[0].when == ()               # guards live in the handler
    assert "o" in GLOBAL_KEYS               # suppressed while a popup is open


def test_attach_images_key_bound():
    """App addition: bare 'i' attaches images (+tags) to the selection."""
    rows = [b for b in SPEC_BINDINGS if b.action == "attach_images"]
    assert [b.key for b in rows] == ["i"]
    assert rows[0].when == ()               # guards live in the handler
    assert "i" in GLOBAL_KEYS               # suppressed while a popup is open


def test_jump_video_key_bound():
    """App addition (2026-12-14): bare 'v' seeks the source video to the
    selected video-distill topic's timestamp (§6.14)."""
    rows = [b for b in SPEC_BINDINGS if b.action == "jump_video"]
    assert [b.key for b in rows] == ["v"]
    assert "v" in GLOBAL_KEYS               # suppressed while a popup is open


def test_hide_key_bound():
    """App addition (2026-12-23): bare 'h' toggles visibility of the selected
    topic/GLB/splat entities (§6.21). No dispatch guard — the outliner row of a
    hidden entity is the re-show route, and it must answer with no gizmo."""
    rows = [b for b in SPEC_BINDINGS if b.action == "toggle_visibility"]
    assert [b.key for b in rows] == ["h"]
    assert rows[0].when == ()
    assert "h" in GLOBAL_KEYS
    km = Keymap()
    hits = []
    km.handlers["toggle_visibility"] = lambda: hits.append("h")
    assert km.dispatch("h") == "toggle_visibility"
    assert hits == ["h"]


def test_meta_panel_key_bound():
    """App addition (2026-12-21): bare 'k' edits notes · tags · documents on the
    selected entity (§6.16)."""
    rows = [b for b in SPEC_BINDINGS if b.action == "open_meta_panel"]
    assert [b.key for b in rows] == ["k"]
    assert rows[0].when == ("gizmo_enabled",)   # like the 't'/'c' popups
    assert "k" in GLOBAL_KEYS
    km = Keymap()
    hits = []
    km.handlers["open_meta_panel"] = lambda: hits.append("k")
    assert km.dispatch("k") == "open_meta_panel"
    assert hits == ["k"]


def test_q_is_pure_select_not_space():
    """App change (2026-12-19): bare 'q' = Maya-style pure selection (hide the
    transform gizmo). The web row gizmo_toggle_space (local/world) is gone from
    the keymap; it lives on the menu bar as View ▸ Transform Ctrl+Shift+Q."""
    rows = [b for b in SPEC_BINDINGS if b.key == "q"]
    assert [b.action for b in rows] == ["toggle_pure_select"]
    assert not any(b.action == "gizmo_toggle_space" for b in SPEC_BINDINGS)
    assert "q" in GLOBAL_KEYS               # suppressed while a popup is open
    km = Keymap()
    hits = []
    km.handlers["toggle_pure_select"] = lambda: hits.append("pure")
    assert km.dispatch("q") == "toggle_pure_select"
    assert hits == ["pure"]


def test_fullscreen_keys_bound():
    """App addition (2026-12-14): F12 = viewport-only fullscreen, Esc exits."""
    rows = {b.action: b for b in SPEC_BINDINGS
            if b.action in ("toggle_fullscreen", "exit_fullscreen")}
    assert rows["toggle_fullscreen"].key == "F12"
    assert rows["exit_fullscreen"].key == "Escape"
    # they bypass popup suppression so fullscreen is always escapable
    assert NEVER_SUPPRESSED == {"F12", "Escape"}
    km = Keymap()
    hits = []
    km.handlers["toggle_fullscreen"] = lambda: hits.append("toggle")
    km.handlers["exit_fullscreen"] = lambda: hits.append("exit")
    km.state["show_text_popup"] = True
    assert km.dispatch("Escape") == "exit_fullscreen"
    assert km.dispatch("F12") == "toggle_fullscreen"
    assert hits == ["exit", "toggle"]


def test_snapshot_key_bound():
    """App addition (2026-12-22): F9 saves the snapshot.png with the render
    camera embedded (§6.18). Suppressed while a popup is open, like the other
    bare keys — it is NOT in NEVER_SUPPRESSED."""
    rows = [b for b in SPEC_BINDINGS if b.action == "save_snapshot"]
    assert [b.key for b in rows] == ["F9"]
    assert rows[0].when == ()
    assert "F9" in GLOBAL_KEYS
    km = Keymap()
    hits = []
    km.handlers["save_snapshot"] = lambda: hits.append("snap")
    assert km.dispatch("F9") == "save_snapshot"
    assert hits == ["snap"]
    km.state["show_text_popup"] = True
    assert km.dispatch("F9") is None            # popup guard
    assert hits == ["snap"]


def test_load_snapshot_key_bound():
    """App addition (2026-12-23): F8 = Load Snapshot + Play Video… (§6.18).
    Dialog-every-time flow, popup-suppressed like F9, NOT in NEVER_SUPPRESSED."""
    rows = [b for b in SPEC_BINDINGS if b.action == "load_snapshot"]
    assert [b.key for b in rows] == ["F8"]
    assert rows[0].when == ()
    assert "F8" in GLOBAL_KEYS
    assert "F8" not in NEVER_SUPPRESSED
    km = Keymap()
    hits = []
    km.handlers["load_snapshot"] = lambda: hits.append("load")
    assert km.dispatch("F8") == "load_snapshot"
    assert hits == ["load"]
    km.state["show_text_popup"] = True
    assert km.dispatch("F8") is None            # popup guard
    assert hits == ["load"]


def test_zone_preview_key_bound():
    """App addition (2026-12-23): F7 toggles the trigger zone preview (§6.20)."""
    rows = [b for b in SPEC_BINDINGS if b.action == "toggle_trigger_preview"]
    assert [b.key for b in rows] == ["F7"]
    assert "F7" in GLOBAL_KEYS and "F7" not in NEVER_SUPPRESSED
    km = Keymap()
    hits = []
    km.handlers["toggle_trigger_preview"] = lambda: hits.append(1)
    assert km.dispatch("F7") == "toggle_trigger_preview"
    assert hits == [1]


def test_f_frames_selection_legacy_fly_unbound():
    """App change (2026-12-23): bare 'f' now FRAMES the selection (exact
    fit-to-viewport, camera clamps bypassed — app/viewport_frame.py). The
    web-parity focus_selection fly is deprecated: kept in code for legacy
    callers but no longer reachable from the keymap."""
    rows = [b for b in SPEC_BINDINGS if b.key == "f"]
    assert [b.action for b in rows] == ["frame_selection"]
    assert not any(b.action == "focus_selection" for b in SPEC_BINDINGS)
    assert "f" in GLOBAL_KEYS
    km = Keymap()
    hits = []
    km.handlers["frame_selection"] = lambda: hits.append("frame")
    km.handlers["focus_selection"] = lambda: hits.append("focus")
    assert km.dispatch("f") == "frame_selection"
    assert hits == ["frame"]


def test_every_expected_action_is_bound():
    assert {b.action for b in SPEC_BINDINGS} == EXPECTED_ACTIONS


def test_gizmo_size_shortcuts_exist():
    """D25 app addition: +/- scale the transform gizmo."""
    grow = {b.key for b in SPEC_BINDINGS if b.action == "gizmo_grow"}
    shrink = {b.key for b in SPEC_BINDINGS if b.action == "gizmo_shrink"}
    assert {"=", "+"} <= grow and {"-", "_"} <= shrink
    for b in SPEC_BINDINGS:
        if b.action in ("gizmo_grow", "gizmo_shrink"):
            assert b.when == ("gizmo_enabled",)


def test_no_key_maps_to_two_different_actions():
    seen = {}
    for b in SPEC_BINDINGS:
        assert seen.setdefault(b.key, b.action) == b.action, f"key clash: {b.key}"


@pytest.mark.parametrize("key", sorted(GLOBAL_KEYS - {"Enter"} - NEVER_SUPPRESSED))
def test_global_keys_suppressed_while_popup_open(key):
    km = Keymap()
    called = []
    km.handlers.update({b.action: (lambda: called.append(1)) for b in SPEC_BINDINGS})
    km.state["show_text_popup"] = True
    assert km.dispatch(key) is None
    assert not called


def test_enter_without_ctrl_ignored():
    km = Keymap()
    called = []
    km.handlers["commit_text"] = lambda: called.append(1)
    km.state["show_text_popup"] = True
    assert km.dispatch("Enter", ctrl=False) is None
    assert not called
    assert km.dispatch("Enter", ctrl=True) == "commit_text"
    assert called


def test_gizmo_guard():
    km = Keymap()
    called = []
    km.handlers["open_color_popup"] = lambda: called.append(1)
    km.state["gizmo_enabled"] = False
    assert km.dispatch("c") is None
    km.state["gizmo_enabled"] = True
    assert km.dispatch("c") == "open_color_popup"


@pytest.mark.parametrize("key,expect", [("=", "grow"), ("+", "grow"),
                                        ("-", "shrink"), ("_", "shrink")])
def test_gizmo_size_keys_dispatch(key, expect):
    km = Keymap()
    hits = []
    km.handlers["gizmo_grow"] = lambda: hits.append("grow")
    km.handlers["gizmo_shrink"] = lambda: hits.append("shrink")
    out = km.dispatch(key)
    assert out == f"gizmo_{expect}"
    assert hits == [expect]


def test_walk_key_bound():
    """App addition (2026-12-17): '/' toggles first-person walk mode."""
    rows = [b for b in SPEC_BINDINGS if b.action == "toggle_walk"]
    assert [b.key for b in rows] == ["/"]
    assert "/" in GLOBAL_KEYS               # suppressed while a popup is open
    km = Keymap()
    hits = []
    km.handlers["toggle_walk"] = lambda: hits.append("walk")
    assert km.dispatch("/") == "toggle_walk"
    assert hits == ["walk"]


def test_walk_leaves_keymap_live():
    """Walk mode does NOT freeze the keymap: edit actions keep answering while
    walking (the walker's event filter, not dispatch, shadows the movement
    letters — covered in tests/unit/test_walk_mode.py)."""
    km = Keymap()
    hits = []
    km.handlers.update({b.action: (lambda a=b.action: hits.append(a))
                        for b in SPEC_BINDINGS})
    km.state["walk_active"] = True
    assert km.dispatch("r") == "gizmo_scale"
    assert km.dispatch("f") == "frame_selection"
    assert km.dispatch("Delete") == "delete_selected"
    assert km.dispatch("`") == "toggle_diagnostics"
    assert km.dispatch("/") == "toggle_walk"       # the exit route
    assert hits == ["gizmo_scale", "frame_selection", "delete_selected",
                    "toggle_diagnostics", "toggle_walk"]

