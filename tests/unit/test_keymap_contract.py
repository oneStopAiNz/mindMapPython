"""Executable form of docs/parity-spec.md §4 — the keyboard contract.

If someone changes keymap.SPEC_BINDINGS away from the web app's behavior, this
test fails with the exact diff. Adding features must NOT silently rebind keys.
"""

import pytest

from mindmap.app.keymap import SPEC_BINDINGS, GLOBAL_KEYS, Keymap

# (key, action, guards) transcribed literally from the spec table
EXPECTED = {
    ("w", "gizmo_translate", ()),
    ("e", "gizmo_rotate", ()),
    ("r", "gizmo_scale", ()),
    ("q", "gizmo_toggle_space", ()),
    ("d", "duplicate_selected", ("gizmo_enabled", "selection_not_text_mesh")),
    ("Delete", "delete_selected", ()),
    ("s", "toggle_select_mode", ()),
    ("f", "focus_selection", ()),
    ("l", "light_or_link", ("nodes_selected_arity",)),
    ("c", "open_color_popup", ("gizmo_enabled",)),
    ("t", "open_text_popup", ("gizmo_enabled",)),
    ("m", "apply_animated_shader", ("selection_is_topic",)),
    ("PageDown", "tour_child_back", ("selected_topic_has_links",)),
    ("PageUp", "tour_child_forward", ("selected_topic_has_links",)),
    ("[", "pose_prev", ()),
    ("]", "pose_next", ()),
    ("Enter", "commit_text", ("text_popup_open", "ctrl_held")),
}

# Keys the web app deliberately does NOT bind (regression guard vs accidental additions)
NOT_BOUND = {"a", "b", "g", "h", "i", "j", "k", "n", "o", "p", "u", "v", "x", "y", "z",
             "Escape", "ArrowUp", "ArrowDown", "ArrowLeft", "ArrowRight", "Tab",
             "Control", "Shift", "Alt"}


def test_bindings_match_spec():
    actual = {(b.key, b.action, tuple(b.when)) for b in SPEC_BINDINGS}
    assert actual == EXPECTED, (
        f"keyboard contract drift:\n extra: {actual - EXPECTED}\n missing: {EXPECTED - actual}"
    )


def test_no_unrequested_rebindings():
    bound = {b.key for b in SPEC_BINDINGS}
    assert not (bound & NOT_BOUND), f"keys bound that the web app does not bind: {bound & NOT_BOUND}"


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
