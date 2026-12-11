"""Keyboard shortcut behaviour tests.

The webApp-parity constraint was lifted on 2026-12-04 (PLAN.md §12 D25): this
table used to assert "same 17 rows as the deployed web app + nothing else".
That is no longer the contract — bindings may evolve (e.g. the gizmo-size
+/- keys are app additions). What stays pinned here is the dispatch BEHAVIOUR:
guards, popup suppression, and the actions the app promises to answer.
"""

import pytest

from mindmap.app.keymap import SPEC_BINDINGS, GLOBAL_KEYS, Keymap

# actions the app must always answer (the web inheritance + D25 additions)
EXPECTED_ACTIONS = {
    "gizmo_translate", "gizmo_rotate", "gizmo_scale", "gizmo_toggle_space",
    "gizmo_grow", "gizmo_shrink",
    "duplicate_selected", "delete_selected", "toggle_select_mode",
    "focus_selection", "light_or_link", "open_color_popup", "open_text_popup",
    "apply_animated_shader", "open_or_create_subscene", "attach_images",
    "tour_child_back", "tour_child_forward",
    "pose_prev", "pose_next", "commit_text",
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


@pytest.mark.parametrize("key", sorted(GLOBAL_KEYS - {"Enter"}))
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
