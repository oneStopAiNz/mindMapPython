"""Scene back/forward navigation (app/scenenav.py).

Rules under test:
  * a completed scene switch pushes the scene LEFT onto the back stack and
    clears the forward stack (browser semantics);
  * never-saved scenes (prev=None) and same-file reloads record nothing,
  * take_back/take_forward move entries between the stacks,
  * a failed nav load restores the stacks exactly (undo_back/undo_forward),
  * ⌂ home anchors on the FIRST committed scene and never re-anchors; going
    home is a fresh goto (records the leave, clears forward); a home file
    missing on disk is reported, not loaded,
  * the header pills exist, start disabled, and their enabled state + tooltip
    follow the history.
"""

import os
import sys
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest

from mindmap.app.scenenav import SceneNavHistory, SceneNavMixin

pytest.importorskip("PySide6")


# ---------------------------------------------------------------- pure stacks
def test_record_leave_browser_semantics(tmp_path):
    h = SceneNavHistory()
    a, b, c = (str(tmp_path / f"{n}.json") for n in "abc")
    h.record_leave(a, b)                     # goto B from A
    h.record_leave(b, c)                     # goto C from B
    assert h.back == [a, b] and h.forward == []
    assert h.peek_back() == b and h.peek_forward() is None
    target = h.take_back(c)                  # Back -> B
    assert target == b and h.back == [a] and h.forward == [c]
    h.record_leave(b, a)                     # a fresh goto clears forward
    assert h.forward == [] and h.back == [a, b]


def test_record_leave_skips_noop_moves():
    h = SceneNavHistory()
    h.record_leave(None, "boot.json")        # never-saved boot scene: no entry
    assert h.back == []
    h.record_leave("a/A.json", " a/A.json ")  # same file (abspath-normalized)
    assert h.back == []
    h.record_leave("a/A.json", "a//A.JSON")   # case: same file only when the
    if sys.platform == "win32":               # OS path is case-insensitive
        assert h.back == []                   # (normcase — Windows dedupes)
    else:
        assert h.back == ["a/A.json"]         # POSIX: A.JSON is another file


def test_record_leave_bounds_the_stack():
    h = SceneNavHistory()
    for i in range(h.LIMIT + 10):
        h.record_leave(f"s{i}.json", f"s{i + 1}.json")
    assert len(h.back) == h.LIMIT
    assert h.peek_back() == f"s{h.LIMIT + 9}.json"


def test_take_and_undo_are_exact_inverses(tmp_path):
    h = SceneNavHistory()
    a, b = str(tmp_path / "a.json"), str(tmp_path / "b.json")
    h.record_leave(a, b)                     # we are on b now
    assert h.take_back(b) == a
    assert h.back == [] and h.forward == [b]
    h.undo_back(a, b)                        # the load of a failed
    assert h.back == [a] and h.forward == []
    assert h.take_forward(b) is None         # nothing was consumed net
    assert h.take_back(b) == a               # Back still available


def test_take_forward_symmetry(tmp_path):
    h = SceneNavHistory()
    a, b = str(tmp_path / "a.json"), str(tmp_path / "b.json")
    h.record_leave(a, b)
    h.take_back(b)                           # now visually back on a
    assert h.take_forward(a) == b
    assert h.back == [a] and h.forward == []
    h.undo_forward(b, a)
    assert h.forward == [b] and h.back == []


# ----------------------------------------------------------------- the mixin
class _FakeWin(SceneNavMixin):
    """Mimics the MainWindow surface scenenav touches; open_scene commits
    like SceneOpenMixin does (optionally failing, like the flow's _fail)."""

    def __init__(self, scene_path=None, fail=False):
        self.scene_path = str(scene_path) if scene_path else None
        self.status, self.opened = [], []
        self.fail = fail

    def set_status(self, msg):
        self.status.append(msg)

    def open_scene(self, path, record_nav=True, on_error=None, **kw):
        self.opened.append(str(path))
        if self.fail:
            if on_error:
                on_error()                   # done() never runs: path unchanged
            return
        prev = self.scene_path
        self.scene_path = str(path)
        self._scene_committed(prev, str(path), record_nav)


def _win(tmp_path=None, scene="a.json", **kw):
    from PySide6.QtWidgets import QHBoxLayout
    w = _FakeWin((tmp_path / scene) if tmp_path else None, **kw)
    w.install_nav_buttons(QHBoxLayout())
    if w.scene_path:                    # simulate the boot open committing:
        w._scene_committed(None, w.scene_path, True)   # anchors home
    return w


def test_pills_exist_and_start_disabled(qapp, tmp_path):
    w = _win(tmp_path)                         # boot-anchored on alpha.json
    assert w._nav_back.objectName() == "navBack"
    assert w._nav_home.objectName() == "navHome"
    assert w._nav_fwd.objectName() == "navFwd"
    assert not w._nav_back.isEnabled() and not w._nav_fwd.isEnabled()
    assert not w._nav_home.isEnabled()          # already on home: dimmed
    assert "Already on the home" in w._nav_home.toolTip()
    w.act_nav_back()                         # empty history: message, no load
    assert w.opened == [] and "no earlier linked scene" in w.status[-1]
    w.act_nav_forward()
    assert "nothing beyond" in w.status[-1]
    w.act_nav_home()                          # no-op with a status line
    assert w.opened == [] and "already on the home" in w.status[-1]


def test_home_without_any_scene_file_is_explained(qapp):
    """Boot scene never saved/loaded: no home anchor yet, disabled pill."""
    from PySide6.QtWidgets import QHBoxLayout
    w = _FakeWin(None)
    w.install_nav_buttons(QHBoxLayout())
    assert w._nav.home is None and not w._nav_home.isEnabled()
    assert "first scene file this session opens or saves" in \
        w._nav_home.toolTip()
    w.act_nav_home()
    assert w.opened == [] and "no scene file yet" in w.status[-1]


def test_set_home_first_anchor_wins():
    h = SceneNavHistory()
    h.set_home("a.json")
    h.set_home("b.json")                     # later commits never re-anchor
    assert h.home == "a.json"
    h.set_home("")                           # empty/None are ignored
    h2 = SceneNavHistory()
    h2.set_home(None)
    assert h2.home is None


def test_home_button_returns_to_the_first_scene(qapp, tmp_path):
    """goto semantics: leaving records, forward clears, ⌂ dims once home."""
    a, b = tmp_path / "alpha.json", tmp_path / "beta.json"
    for f in (a, b):
        f.write_text("{}", encoding="utf-8")
    w = _win(tmp_path, "alpha.json")         # home anchored at alpha
    w.open_scene(str(b))                     # into the sub-scene
    assert w._nav_home.isEnabled() and "alpha.json" in w._nav_home.toolTip()

    w.act_nav_home()                         # ⌂ -> back to the root scene
    assert w.opened == [str(b), str(a)] and w.scene_path == str(a)
    assert not w._nav_home.isEnabled()       # at home: dimmed again
    assert w._nav.back == [str(a), str(b)]   # leaving b WAS recorded (a→b→home)
    assert w._nav.forward == []              # ...and it is a fresh goto
    assert w._nav_fwd.toolTip() == "Forward — nothing beyond the current scene"
    w.act_nav_back()                         # so Back steps out of home
    assert w.scene_path == str(b)


def test_home_missing_on_disk_is_reported(qapp, tmp_path):
    gone = tmp_path / "gone.json"            # never written
    w = _win(tmp_path, "alpha.json")
    w._nav.home = str(gone)                  # home deleted behind our back
    w.act_nav_home()
    assert w.opened == [] and "missing on disk" in w.status[-1]


def test_back_forward_flow_with_buttons(qapp, tmp_path):
    a, b = tmp_path / "alpha.json", tmp_path / "beta.json"
    for f in (a, b):
        f.write_text("{}", encoding="utf-8")
    w = _win(tmp_path, "alpha.json")
    w.open_scene(str(b))                     # sub-scene-style goto (records)
    assert w._nav_back.isEnabled()
    assert not w._nav_fwd.isEnabled()        # a fresh goto clears forward

    w.act_nav_back()                         # pill -> back to alpha
    assert w.opened == [str(b), str(a)] and w.scene_path == str(a)
    assert not w._nav_back.isEnabled() and w._nav_fwd.isEnabled()
    assert "beta.json" in w._nav_fwd.toolTip()

    w.act_nav_forward()                      # and forward again
    assert w.scene_path == str(b)
    assert w._nav_back.isEnabled() and not w._nav_fwd.isEnabled()


def test_failed_nav_load_keeps_history(qapp, tmp_path):
    a = tmp_path / "alpha.json"
    a.write_text("{}", encoding="utf-8")
    w = _win(tmp_path, "alpha.json")
    w.scene_path = str(tmp_path / "gone.json")   # we sit on a vanished file
    w._nav.back.append(str(a))
    w._sync_nav_buttons()
    w.fail = True
    w.act_nav_back()
    # stacks exactly as before the click: the entry was NOT eaten
    assert w._nav.back == [str(a)] and w._nav.forward == []
    assert w.scene_path == str(tmp_path / "gone.json")
    assert "could not open" in w.status[-1] and w._nav_back.isEnabled()


def test_nav_switch_drops_open_popup_edit(qapp, tmp_path):
    """A scene rewrite invalidates any popup undo scope (same contract as
    act_load): _close_edit(False) + _close_popups() must run before opening."""
    from PySide6.QtWidgets import QHBoxLayout

    calls = []

    class _PopupWin(_FakeWin):
        _popup_open = True

        def _close_edit(self, commit):
            calls.append(("close_edit", commit))

        def _close_popups(self):
            calls.append(("close_popups",))

    a, b = str(tmp_path / "a.json"), str(tmp_path / "b.json")
    w = _PopupWin(a)
    w.install_nav_buttons(QHBoxLayout())
    w._nav.back.append(b)
    w.act_nav_back()
    assert calls[:2] == [("close_edit", False), ("close_popups",)]
    assert w.opened == [b]
