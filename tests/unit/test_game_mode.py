"""GAME MODE (app/gamemode.py, CLI --game / mindmap.deploy.DEPLOY_GAME_MODE).

Covers the declaration paths (flag + compiled-in deploy global), the banner
hide, the File-menu reduction (only Load Scene… + Exit, shortcuts dead) and
the edit lock on the bare keys — with the real MainWindow under the offscreen
platform, same pattern as tests/unit/test_walk_mode.py."""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import QEvent, Qt                # noqa: E402
from PySide6.QtGui import QKeyEvent                  # noqa: E402


def _win(qapp, game):
    from mindmap.app.window import MainWindow
    return MainWindow(boot_scene=False, game_mode=game)


def _key(qkey, text="", mods=Qt.NoModifier):
    return QKeyEvent(QEvent.KeyPress, qkey, mods, text)


# ------------------------------------------------------------- declaration

def test_resolve_flag_and_deploy_global():
    from mindmap.app import gamemode
    assert gamemode.resolve(False, deploy_default=False) is False
    assert gamemode.resolve(True, deploy_default=False) is True
    assert gamemode.resolve(False, deploy_default=True) is True   # exe build
    assert gamemode.resolve(True, deploy_default=True) is True


def test_cli_game_reaches_gui(tmp_path, monkeypatch):
    """main --game validates and reaches gui() as the positional game flag."""
    import mindmap.app.main as m
    seen = {}

    def fake_gui(*args, **kwargs):
        seen["args"] = args
        return 0
    monkeypatch.setattr(m, "gui", fake_gui)
    rc = m.main([str(tmp_path / "s.json"), "--game"])
    assert rc == 0 and seen["args"][7] is True


# ----------------------------------------------------------------- shell

def test_game_window_hides_banner_and_prunes_menus(qapp):
    win = _win(qapp, True)
    assert win.game_mode and win.viewport.edit_locked
    assert win.header.isHidden()
    bar = win.menuBar()
    tops = [a.text() for a in bar.actions() if a.menu() is not None]
    assert tops == ["&File"]
    texts = [a.text().replace("&", "") for a in bar.actions()[0].menu().actions()]
    assert any("Load Scene" in t for t in texts)
    assert any("Exit" in t for t in texts)
    assert not any("Save Scene" in t or "Export" in t for t in texts)
    # removed Ctrl-chords are dead: no Save (Ctrl+S) shortcut anywhere
    scs = [a.shortcut().toString() for a in bar.actions()[0].menu().actions()]
    assert "Ctrl+S" not in scs


def test_editor_window_is_untouched(qapp):
    """The default boot stays the full editor (banner + every menu)."""
    win = _win(qapp, False)
    assert not win.game_mode and not win.viewport.edit_locked
    assert not win.header.isHidden()
    tops = [a.text() for a in win.menuBar().actions() if a.menu() is not None]
    assert "&File" in tops and "&Edit" in tops and "&View" in tops


def test_game_mode_locks_edit_keys_keeps_navigation(qapp):
    win = _win(qapp, True)
    vp = win.viewport
    win.keyPressEvent(_key(Qt.Key_D, "d"))
    assert "edits are locked" in win.statusBar().currentMessage()
    win.keyPressEvent(_key(Qt.Key_Delete, "Delete"))
    assert "edits are locked" in win.statusBar().currentMessage()
    # gizmo is out of the picture: pure select, drag branch unreachable
    assert vp.pure_select and not vp.gizmo.visible
    # navigation keys stay live: '/' enters walk, f frames, F12 toggles chrome
    win.keyPressEvent(_key(Qt.Key_Slash, "/"))
    assert vp.walk.active
    win.keyPressEvent(_key(Qt.Key_Slash, "/"))
    assert not vp.walk.active
    win.keyPressEvent(_key(Qt.Key_F, "f"))
    assert "locked" not in win.statusBar().currentMessage()


def test_game_mode_ignores_file_drops(qapp):
    """Drag & drop imports are edits — a viewer build refuses them."""
    win = _win(qapp, True)

    class _Mime:
        def hasUrls(self):
            return True

        def urls(self):
            class _U:
                def toLocalFile(self):
                    return "model.glb"
            return [_U()]

    class _Ev:
        def __init__(self):
            self.accepted = False

        def mimeData(self):
            return _Mime()

        def acceptProposedAction(self):
            self.accepted = True

    ev = _Ev()
    win.dragEnterEvent(ev)
    assert not ev.accepted


def test_dock_shortcuts_cleared(qapp):
    """The View menu is gone, but toggleViewAction shortcuts live on the
    docks themselves — Ctrl+G / Ctrl+M must be dead in a viewer build."""
    win = _win(qapp, True)
    for attr in ("outliner", "attr_editor"):
        assert getattr(win, attr).toggleViewAction().shortcut().isEmpty()


# ------------------------------------------------- runtime toggle (§6.22, 26)

def test_game_boot_has_no_way_out(qapp):
    """A --game launch is permanent: no toggle action, and toggle() refuses
    with an explanation (the F6 key stays dead-simple through it)."""
    from mindmap.app import gamemode
    win = _win(qapp, True)
    assert win.game_boot and win.menu_actions.get("game_mode") is None
    gamemode.toggle(win)
    assert win.game_mode
    assert "--game build" in win.statusBar().currentMessage()


def test_runtime_toggle_roundtrip(qapp):
    """File ▸ Game Mode / F6 on a NORMAL boot: enter locks the shell, leave
    restores menus, shortcuts, keymap handlers, banner and viewport flags."""
    from mindmap.app import gamemode
    win = _win(qapp, False)
    assert win.menu_actions.get("game_mode") is not None
    bar = win.menuBar()
    save_sc = _file_shortcut(bar, "Save Scene")
    assert save_sc == "Ctrl+S"
    win.keyPressEvent(_key(Qt.Key_F6, ""))       # the bare-key route
    assert win.game_mode and win.viewport.edit_locked
    assert win.header.isHidden()
    tops = [a.text() for a in bar.actions() if a.menu() is not None]
    assert tops == ["&File"]
    # the surviving File rows: Load Scene + Exit + the Game Mode switch itself
    texts = [a.text().replace("&", "") for a in
             bar.actions()[0].menu().actions() if a.text()]
    assert any("Game Mode" in t for t in texts)
    win.keyPressEvent(_key(Qt.Key_D, "d"))
    assert "edits are locked" in win.statusBar().currentMessage()
    gamemode.leave(win)
    assert not win.game_mode and not win.viewport.edit_locked
    assert not win.header.isHidden()
    tops = [a.text() for a in bar.actions() if a.menu() is not None]
    assert "&Edit" in tops and "&View" in tops
    assert _file_shortcut(bar, "Save Scene") == "Ctrl+S"    # shortcut reborn
    win.keyPressEvent(_key(Qt.Key_D, "d"))                   # edits answer
    assert "edits are locked" not in win.statusBar().currentMessage()
    # docks + their Ctrl+G/Ctrl+M chords restored as they were (hidden here)
    for attr in ("outliner", "attr_editor"):
        assert getattr(win, attr).toggleViewAction().shortcut().toString()


def _file_shortcut(bar, needle):
    for a in bar.actions()[0].menu().actions():
        if needle.lower() in a.text().replace("&", "").lower():
            return a.shortcut().toString()
    return None


def test_triggers_only_play_in_game_mode(qapp):
    """§6.20b: rules survive SAVE-side as scene data, but the engine arms on
    the mode flip (and disarms + goes silent on the way back)."""
    from mindmap.app import gamemode
    from mindmap.game.triggers import norm_triggers
    win = _win(qapp, False)
    win.viewport.triggers = norm_triggers([
        {"uid": "g", "on": {"event": "scene.loaded"},
         "do": [{"action": "sfx", "file": "x.wav"}]}])
    win._game_scene_loaded()
    assert win.engine.rules == []                # editor: press-start pending
    gamemode.enter(win)
    try:
        assert len(win.engine.rules) == 1
        assert win.viewport.game_zones is True
    finally:
        gamemode.leave(win)
    assert win.engine.rules == []
    assert win.viewport.game_zones is False

