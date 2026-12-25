"""GAME MODE — the read-only viewer layer (2026-12-25, runtime toggle 2026-12-26).

Two ways in (see ``mindmap/deploy.py``):

  * CLI:   ``mindmapapp scene.json --game``   (also ``MindMapApp.exe --game``)
  * Deploy: flip ``DEPLOY_GAME_MODE = True`` in the source tree BEFORE
    building the executable — compiled-in, no env var needed.
  * Runtime (2026-12-26): File ▸ Game Mode or the F6 key — ONLY in a normal
    editor boot. A scene's triggers (the whole §6.20 game layer) stay cold
    while editing; flipping into GAME MODE arms them (and feeds
    ``scene.loaded``, so intro ambience fires — the flip doubles as
    press-start), flipping back disarms + silences.

What changes versus the editor (everything else stays identical):

  * the header quick-action banner is hidden;
  * the menu bar keeps only File ▸ Load Scene…, File ▸ Exit — and, on a
    non-``--game`` boot, the checkable File ▸ Game Mode switch (F6);
  * scene editing is locked: the edit keymap handlers become "locked" status
    stubs, the transform gizmo can neither show nor drag, link-arrow release,
    drag & drop imports and the dockable-panel shortcuts are inert;
  * selection, camera navigation, walk mode, F12 fullscreen, the diagnostic
    overlays and the scene trigger/game layer (§6.20) keep working — this is
    the mode a shipped scene is *played* in; GAME MODE additionally makes
    trigger-zone boxes clickable invisible buttons (§6.20b) and click events
    reach the engine.

``apply()`` at boot stays one-way: a ``--game`` (or deploy) build has no
toggle — it is a viewer for its lifetime, and undo history is not cleared (a
scene loaded mid-session simply has nothing to undo from). A runtime
``enter()`` snapshots the shell (menu tree + shortcuts, keymap handlers,
banner/dock visibility, viewport lock flags) so ``leave()`` restores exactly
what the editor looked like before.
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
KEEP_FILE = ("load scene", "exit", "game mode")

DOCK_ATTRS = ("outliner", "attr_editor")


def _keep_file_action(act) -> bool:
    t = act.text().replace("&", "").lower()
    return any(k in t for k in KEEP_FILE)

BANNER_MSG = ("GAME MODE — edits are locked, navigation and the scene's "
              "triggers are live (F6 / File ▸ Game Mode switches back)")
EDITOR_MSG = "editor mode restored — scene triggers disarmed"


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


def _capture_shell(window) -> dict:
    """Everything enter() is about to overwrite, so leave() can restore it:
    the menu tree (bar order + per-menu action order + all shortcuts), the
    real keymap handlers, banner/dock visibility and the viewport's lock
    flags. QActions survive removeAction (they are parented to the window /
    menus), so re-adding the SAME objects puts state back exactly."""
    bar = window.menuBar()
    tops = []
    for ta in list(bar.actions()):
        menu = ta.menu()
        kids = None
        if menu is not None:
            kids = [(a, a.shortcut().toString()) for a in menu.actions()]
        tops.append((ta, ta.shortcut().toString(), kids))
    docks = []
    for attr in DOCK_ATTRS:
        dock = getattr(window, attr, None)
        if dock is not None:
            # isHidden (not isVisible): a never-shown test window still has
            # no EXPLICIT hide, which is exactly the state leave() must undo
            docks.append((dock, not dock.isHidden(),
                          dock.toggleViewAction().shortcut().toString()))
    vp = window.viewport
    return {
        "menu": tops,
        "handlers": {n: window.keymap.handlers[n] for n in LOCKED_ACTIONS
                     if n in window.keymap.handlers},
        "header": not window.header.isHidden(),
        "docks": docks,
        "edit_locked": vp.edit_locked,
        "pure_select": vp.pure_select,
        "gizmo": vp.gizmo.visible,
    }


def _restore_menu(window, tops) -> None:
    """Rebuild the exact menu tree captured before pruning: same QAction
    objects, same order, same shortcuts (separators are re-added in place)."""
    bar = window.menuBar()
    for ta in list(bar.actions()):
        bar.removeAction(ta)
    for saved, sc, kids in tops:
        menu = saved.menu()
        if menu is not None and kids is not None:
            for a in list(menu.actions()):
                menu.removeAction(a)
            for a, ksc in kids:
                menu.addAction(a)
                a.setShortcut(QKeySequence(ksc) if ksc else QKeySequence())
        bar.addAction(saved)
        saved.setShortcut(QKeySequence(sc) if sc else QKeySequence())


def enter(window) -> None:
    """Lock the shell down into the play mode. Reversible unless the boot
    was ``--game`` (those windows never leave viewer state)."""
    if window.game_mode:
        return
    window._game_snap = _capture_shell(window)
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
    for dock, _vis, _sc in window._game_snap["docks"]:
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

    _after_flip(window, BANNER_MSG)


def leave(window) -> None:
    """Restore the editor shell snapshotted by enter() — menus, shortcuts,
    keymap handlers, banner, docks, gizmo — and disarm the trigger layer."""
    snap = getattr(window, "_game_snap", None)
    if snap is None or not window.game_mode:
        return
    window._game_snap = None
    window.game_mode = False
    _restore_menu(window, snap["menu"])
    window.keymap.handlers.update(snap["handlers"])
    for dock, was_vis, sc in snap["docks"]:
        dock.toggleViewAction().setShortcut(QKeySequence(sc) if sc
                                           else QKeySequence())
        if was_vis:
            dock.show()
    if snap["header"]:
        window.header.show()
    vp = window.viewport
    vp.edit_locked = snap["edit_locked"]
    vp.pure_select = snap["pure_select"]
    vp.gizmo.visible = snap["gizmo"]
    _after_flip(window, EDITOR_MSG)


def _after_flip(window, msg: str) -> None:
    """Shared tail of both flips: sync the checkable File ▸ Game Mode row,
    let the game glue (app/game.py) arm/disarm the trigger engine, and say."""
    act = window.menu_actions.get("game_mode")
    if act is not None:
        act.blockSignals(True)
        act.setChecked(bool(window.game_mode))
        act.blockSignals(False)
    cb = getattr(window, "_game_mode_changed", None)
    if cb is not None:
        cb()
    window._sync_history_actions()
    window.set_status(msg)


def toggle(window) -> None:
    """File ▸ Game Mode / F6. A ``--game`` (or deploy) boot is permanently a
    viewer — the switch is refused there with an explanation."""
    if getattr(window, "game_boot", False):
        window.set_status("this --game build boots as a viewer and stays one — "
                          "launch without --game to switch modes")
        return
    leave(window) if window.game_mode else enter(window)


def apply(window) -> None:
    """Boot-time entry (CLI --game / deploy.DEPLOY_GAME_MODE): called at the
    very end of MainWindow.__init__ — one-way, no toggle registered."""
    enter(window)


def _prune_menus(window) -> None:
    """Everything but File is gone from the bar; File is pruned to Load +
    Exit + (when allowed) the Game Mode switch."""
    bar = window.menuBar()
    for bar_act in list(bar.actions()):
        if "File" in bar_act.text():
            continue
        menu = bar_act.menu()
        if menu is not None:
            _strip_menu(menu)
        bar.removeAction(bar_act)
    _prune_file_menu(window)


def _prune_file_menu(window) -> None:
    """File keeps only its survivors; the rest lose their shortcuts
    explicitly so no orphaned Ctrl-chord can still fire."""
    bar = window.menuBar()
    for bar_act in list(bar.actions()):
        menu = bar_act.menu()
        if menu is None:
            continue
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
