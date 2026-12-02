"""Global keyboard shortcut registry — spec §4.

Transcribes the web app's document 'keydown' handler 1:1. Actions are referenced
by name; handlers are wired in the app layer. 'when' predicates encode the
original guards (popup suppression via show_text, gizmo-enabled requirements).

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


# --- the exact 17-row table from docs/parity-spec.md §4 ------------------------
SPEC_BINDINGS: tuple[Binding, ...] = (
    Binding("w", "gizmo_translate", note="enables gizmo + visible"),
    Binding("e", "gizmo_rotate", note="enables gizmo + visible"),
    Binding("r", "gizmo_scale", note="enables gizmo + visible"),
    Binding("q", "gizmo_toggle_space", note="local<->world; enables gizmo + visible"),
    Binding("d", "duplicate_selected", when=("gizmo_enabled", "selection_not_text_mesh")),
    Binding("Delete", "delete_selected"),
    Binding("s", "toggle_select_mode"),
    Binding("f", "focus_selection", note="fly + records pose"),
    Binding("l", "light_or_link", when=("nodes_selected_arity",),
            note="1 node: toggle light; 2 nodes: create link"),
    Binding("c", "open_color_popup", when=("gizmo_enabled",)),
    Binding("t", "open_text_popup", when=("gizmo_enabled",)),
    Binding("m", "apply_animated_shader", when=("selection_is_topic",)),
    Binding("PageDown", "tour_child_back", when=("selected_topic_has_links",)),
    Binding("PageUp", "tour_child_forward", when=("selected_topic_has_links",),
            note="quirk: index double-advances after PageDown (spec §7.2)"),
    Binding("[", "pose_prev",
            note="web app crashes on empty list; we no-op (decision D4)"),
    Binding("]", "pose_next"),
    Binding("Enter", "commit_text", when=("text_popup_open", "ctrl_held"),
            note="only inside the text popup (textAreaEvent); empty selection "
                 "path deletes current selection then creates topic (spec §7.8)"),
)

GLOBAL_KEYS = {b.key for b in SPEC_BINDINGS if "text_popup_open" not in b.when}


@dataclass
class Keymap:
    """Runtime registry; engine actions register handlers by name."""
    handlers: dict[str, Callable[[], None]] = field(default_factory=dict)
    state: dict[str, bool] = field(default_factory=lambda: {
        "show_text_popup": False,
        "gizmo_enabled": True,      # TransformControls.enabled default in original
        "ctrl_held": False,
    })

    def register(self, action: str, handler: Callable[[], None]) -> None:
        self.handlers[action] = handler

    def dispatch(self, key: str, *, ctrl: bool = False) -> Optional[str]:
        """Return action name executed (for tests/logging). Mirrors handler order."""
        self.state["ctrl_held"] = ctrl
        popup = self.state["show_text_popup"]
        for b in SPEC_BINDINGS:
            if b.key != key:
                continue
            if "text_popup_open" in b.when:
                if not popup or not ctrl:
                    continue
            elif popup:
                continue  # global handler suppressed while popup open (spec §4)
            if "gizmo_enabled" in b.when and not self.state["gizmo_enabled"]:
                continue
            if action := self.handlers.get(b.action):
                action()
                return b.action
            return b.action  # recognized but not yet wired
        return None
