"""File ▸ Update Scene (`Ctrl+U`, app/scenefile.py).

Covers:
  * pure version helpers: .versions folder next to the scene, v001 -> v002
    numbering, per-stem isolation, odd names ignored, missing file -> None,
  * act_update_scene end-to-end on a stub window: the previous on-disk copy
    is archived, the scene file is overwritten with the viewport state, and
    the floating ProgressOverlay narrates through to "Scene updated",
  * the never-saved fallback: Update prompts SAVE first, no version minted.
"""

import json
import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest

pytest.importorskip("PySide6")

from mindmap.app.scenefile import (
    VERSIONS_DIRNAME,
    SceneFileMixin,
    archive_scene_copy,
    next_version_number,
    versions_dir,
)


# ------------------------------------------------------------- pure helpers
def test_archive_creates_v001_then_v002(tmp_path):
    scene = tmp_path / "monkeyPaw.json"
    scene.write_text('{"v": 1}', encoding="utf-8")

    first = archive_scene_copy(scene)
    assert first == tmp_path / VERSIONS_DIRNAME / "monkeyPaw_v001.json"
    assert first.read_text(encoding="utf-8") == '{"v": 1}'
    assert next_version_number(scene) == 2

    scene.write_text('{"v": 2}', encoding="utf-8")
    second = archive_scene_copy(scene)
    assert second.name == "monkeyPaw_v002.json"
    assert second.read_text(encoding="utf-8") == '{"v": 2}'

    # the live file survives untouched
    assert scene.read_text(encoding="utf-8") == '{"v": 2}'


def test_archive_never_saved_scene_returns_none(tmp_path):
    assert archive_scene_copy(tmp_path / "ghost.json") is None
    assert not (tmp_path / VERSIONS_DIRNAME).exists()


def test_numbering_isolated_per_stem_and_robust(tmp_path):
    a, b = tmp_path / "a.json", tmp_path / "b.json"
    a.write_text("{}", encoding="utf-8")
    b.write_text("{}", encoding="utf-8")
    vdir = versions_dir(a)
    vdir.mkdir()
    (vdir / "a_v007.json").write_text("{}", encoding="utf-8")
    (vdir / "a_v9.json").write_text("{}", encoding="utf-8")      # not 3-digit: ignored
    (vdir / "a_v008_backup.json").write_text("{}", encoding="utf-8")  # ignored
    (vdir / "b_v030.json").write_text("{}", encoding="utf-8")    # other stem
    assert next_version_number(a) == 8          # v9 too short, _backup ignored
    assert next_version_number(b) == 31         # a's numbers never leak over
    dst = archive_scene_copy(a)
    assert dst.name == "a_v008.json"
    assert versions_dir(b) == vdir                 # same folder convention


# ------------------------------------------------------- the update action
class _StubViewport:
    def __init__(self, state):
        self._state = state

    def save_state(self):
        return self._state


class _StubWin(SceneFileMixin):
    """Enough MainWindow for SceneFileMixin.act_update_scene."""

    def __init__(self, state, scene_path=None):
        from PySide6.QtWidgets import QWidget
        from mindmap.app.loading import ProgressOverlay

        self.viewport = _StubViewport(state)
        self.scene_path = str(scene_path) if scene_path else None
        self.host = QWidget()
        self.host.resize(600, 400)
        self.loading = ProgressOverlay(self.host)
        self.status = []
        self.prompted = 0

    def set_status(self, msg):
        self.status.append(msg)

    def _prompt_save_current_scene(self):
        self.prompted += 1                # stand-in for the SAVE dialog


def _wait_update(win, pred, limit=400):
    from PySide6.QtTest import QTest
    for _ in range(limit):
        QTest.qWait(10)
        if pred(win):
            return True
    return False


def test_update_archives_then_overwrites_and_shows_wheel(qapp, tmp_path):
    scene = tmp_path / "monkeyPaw.json"
    scene.write_text(json.dumps({"marker": "OLD"}), encoding="utf-8")
    win = _StubWin({"marker": "NEW"}, scene)

    win.act_update_scene()
    assert not win.loading.isHidden()             # wheel pops up immediately
    done = _wait_update(win, lambda w: w.loading._closing)
    assert done and win.loading._goal == 1.0
    assert "updated" in win.loading._title.lower()

    # live file replaced, previous copy archived as v001
    assert json.loads(scene.read_text(encoding="utf-8")) == {"marker": "NEW"}
    archived = tmp_path / VERSIONS_DIRNAME / "monkeyPaw_v001.json"
    assert json.loads(archived.read_text(encoding="utf-8")) == {"marker": "OLD"}
    assert any("scene updated" in s for s in win.status)
    assert any(".versions/monkeyPaw_v001.json" in s for s in win.status)

    # second update stacks v002 (the archived v001 stays put)
    scene.write_text(json.dumps({"marker": "NEW2"}), encoding="utf-8")
    win2 = _StubWin({"marker": "NEW3"}, scene)
    win2.act_update_scene()
    assert _wait_update(win2, lambda w: w.loading._closing)
    assert (tmp_path / VERSIONS_DIRNAME / "monkeyPaw_v002.json").is_file()


def test_update_never_saved_scene_prompts_save_first(qapp):
    win = _StubWin({"marker": "NEW"})
    win.act_update_scene()
    assert win.prompted == 1
    assert any("saved first" in s for s in win.status)
    assert win.loading.isHidden()                 # no wheel for the fallback


def test_menu_wires_ctrl_u(qapp):
    """File ▸ Update Scene exists with the Ctrl+U shortcut on a real window."""
    from PySide6.QtGui import QKeySequence
    from mindmap.app.window import MainWindow

    w = MainWindow(boot_scene=False)
    file_menu = next(m for m in w.menuBar().actions()
                     if m.menu() is not None and m.text() == "&File").menu()
    act = next(a for a in file_menu.actions() if "Update Scene" in a.text())
    assert act.shortcut() == QKeySequence("Ctrl+U")
    assert act.isSeparator() is False
