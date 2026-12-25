"""GAME MODE — the read-only viewer boot (2026-12-25).

Two ways in (see ``mindmap/deploy.py``):

  * CLI:   ``mindmapapp scene.json --game``   (also ``MindMapApp.exe --game``)
  * Deploy: flip ``DEPLOY_GAME_MODE = True`` in the source tree BEFORE
    building the executable — compiled in, no env var needed.

What changes versus the editor build (everything else stays identical):

  * the header quick-action banner is hidden;
  * the menu bar keeps only File ▸ Load Scene… and File ▸ Exit — the other
    menus AND File actions vanish together with their Ctrl/Alt shortcuts;
  * scene editing is locked: the edit keymap handlers become "locked" status
    stubs, the transform gizmo can neither show nor drag, link-arrow release,
    drag & drop imports and the dockable-panel shortcuts are inert;
  * selection, camera navigation, walk mode, F12 fullscreen, the diagnostic
    overlays and the scene trigger/game layer (§6.20) keep working — this is
    the mode a shipped scene is *played* in.

``apply()`` is one-way by design: a game-mode window stays a viewer for its
lifetime. Undo history is not cleared — a scene loaded mid-session simply
has nothing to undo from (nothing edits).
"""

from __future__ import annotations

from PySide6.QtGui import QKeySequence

# Bare-key actions the Keymap keeps answering to, but whose handlers are
# swapped for a lock notice (window._wire_keymap registers them all).
# Everything NOT listed stays live: frame/focus, tours, poses, fullscreen,
# walk, video jump, trigger preview + the diagnostics/LOD overlays.
LOCKED_ACTIONS = frozenset({
    "gizmo_translate", "gizmo_rotate", "gizmo_scale", "toggle_pure_select",
    "gizmo_grow", "gizmo_shrink", "duplicate_selected", "delete_selected",
    "toggle_select_mode", "light_or_link", "toggle_visibility",
    "open_color_popup", "open_text_popup", "open_tone_popup",
    "open_meta_panel", "apply_animated_shader", "open_or_create_subscene",
    "attach_images", "save_snapshot", "load_snapshot",
})

# File-menu survivors, matched on their visible text (mnemonics stripped).
KEEP_FILE = ("load scene", "exit")


def _keep_file_action(act) -> bool:
    t = act.text().replace("&", "").lower()
    return any(k in t for k in KEEP_FILE)

BANNER_MSG = ("GAME MODE — viewer build: edits are locked, selection and "
              "navigation stay live")


def resolve(cli_flag: bool, deploy_default: bool | None = None) -> bool:
    """CLI ``--game`` wins; else the deploy-time global decides (``None`` =
    read ``mindmap.deploy``; inject a value in tests)."""
    if cli_flag:
        return True
    if deploy_default is None:
        from mindmap import deploy
        deploy_default = deploy.DEPLOY_GAME_MODE
    return bool(deploy_default)


def _locked_stub(window, name: str):
    """Keymap handler replacement: touches nothing, explains itself once."""
    def stub():
        window.set_status(f"game mode: edits are locked ({name} disabled)")
    return stub


def _prune_file_menu(window) -> None:
    """File keeps only Load Scene… + Exit; removed actions lose their
    shortcuts explicitly so no orphaned Ctrl-chord can still fire."""
    bar = window.menuBar()
    for bar_act in list(bar.actions()):
        menu = bar_act.menu()
        if menu is None:
            continue
        if "File" in bar_act.text():
            for act in list(menu.actions()):
                if _keep_file_action(act):
                    act.setEnabled(True)
                    continue
                act.setShortcut(QKeySequence())
                menu.removeAction(act)


def _strip_menu(menu) -> None:
    """Clear the shortcuts of a whole menu tree (submenus included) before
    its top-level entry disappears from the bar."""
    for act in list(menu.actions()):
        sub = act.menu()
        if sub is not None:
            _strip_menu(sub)
        act.setShortcut(QKeySequence())


def _prune_menus(window) -> None:
    """Everything but File is gone from the bar; File is pruned to Load+Exit."""
    bar = window.menuBar()
    for bar_act in list(bar.actions()):
        if "File" in bar_act.text():
            continue
        menu = bar_act.menu()
        if menu is not None:
            _strip_menu(menu)
        bar.removeAction(bar_act)
    _prune_file_menu(window)


def apply(window) -> None:
    """Turn an already-built MainWindow into a game-mode viewer. Called at
    the very end of MainWindow.__init__ (menus, keymap and game layer live)."""
    window.game_mode = True
    vp = window.viewport
    vp.edit_locked = True

    # banner away; fullscreen exit only re-shows widgets that were visible
    # when it started, so the strip never comes back (app/fullscreen.py)
    window.header.hide()

    _prune_menus(window)

    # docks: no route in — header buttons gone, View menu gone, and the
    # toggleViewAction shortcuts (Ctrl+G / Ctrl+M) live on the DOCK, so they
    # are cleared here rather than with the menus
    for attr in ("outliner", "attr_editor"):
        dock = getattr(window, attr, None)
        if dock is not None:
            dock.toggleViewAction().setShortcut(QKeySequence())
            dock.hide()

    # bare keys: locked actions answer with a status notice, nothing else.
    # (state["gizmo_enabled"] stays True on purpose — switching it off would
    # silence the gated bindings instead of reaching the "edits are locked"
    # stubs below)
    for name in LOCKED_ACTIONS:
        if name in window.keymap.handlers:
            window.keymap.handlers[name] = _locked_stub(window, name)

    # gizmo: pure selection from the start; the drag path is additionally
    # gated on vp.edit_locked in app/viewport.py (visibility recomputes
    # happen on every selection, so hiding alone is not the lock)
    vp.pure_select = True
    vp.gizmo.visible = False

    window.set_status(BANNER_MSG)
