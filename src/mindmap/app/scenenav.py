"""Scene back/forward navigation — the header's linked-scene pills.

Replaces the old "MindMap Example" title label (retired 2026-12-06) with three
browser-style buttons that walk between linked scene files:

  * Every completed scene switch (sub-scene 'o' — see app/subscene.py — LOAD,
    or a CLI scene file) pushes the scene you LEFT onto the back stack and
    invalidates the forward stack, exactly like a browser's location history.
  * "‹ Back" pops that stack (pushing the current file onto forward);
    "Forward ›" does the reverse. A failed Back/Forward load restores the
    stacks untouched, so history never silently eats an entry.
  * The "⌂" pill between them returns to the session's HOME scene — the first
    file the viewport anchored on (CLI open, first LOAD/sub-scene, or the
    first SAVE of a boot scene, so the anchor is the root scene of the 'o'
    folder tree, never a sub-scene). First anchor wins; going home is a
    fresh goto that records the scene you left.

SceneNavHistory is Qt-free and unit-testable. SceneNavMixin wires it into
MainWindow: the three header buttons + QSS, the act_nav_* actions (menu twins
Alt+Left / Alt+Home / Alt+Right live in app/menubar.py), and the enabled/
tooltip sync.
"""

from __future__ import annotations

import os
from pathlib import Path

from PySide6.QtWidgets import QPushButton

# Appended after HEADER_QSS (window.py). The doubled #id selectors must
# out-rank the generic `#header QPushButton` flat-text rule there, which
# would otherwise strip the pills' border and background.
NAV_QSS = """
#header QPushButton#navBack, #header QPushButton#navFwd,
#header QPushButton#navHome {
    background: rgba(47, 123, 255, 31); color: #bcd6ff;
    border: 1px solid #33507a; border-radius: 14px;
    padding: 4px 14px; margin: 0 4px 0 18px;
    font-size: 12px; font-weight: 600; letter-spacing: 0.6px;
}
#header QPushButton#navFwd, #header QPushButton#navHome { margin-left: 4px; }
#header QPushButton#navHome { padding: 3px 13px; font-size: 15px; }
#header QPushButton#navBack:hover, #header QPushButton#navFwd:hover,
#header QPushButton#navHome:hover {
    background: #2f7bff; color: #ffffff; border-color: #7fc4ff;
}
#header QPushButton#navBack:pressed, #header QPushButton#navFwd:pressed,
#header QPushButton#navHome:pressed {
    background: #1e5ccf;
}
#header QPushButton#navBack:disabled, #header QPushButton#navFwd:disabled,
#header QPushButton#navHome:disabled {
    background: transparent; color: #4c566b; border-color: #2a3140;
}
"""

_BACK_CAPTION = "\u2039  Back"       # ‹
_FWD_CAPTION = "Forward  \u203a"     # ›
_HOME_CAPTION = "\u2302"             # ⌂ — the icon pill sits between them


def _same_path(a, b) -> bool:
    """Same-file test: absolute + case-normalized, no filesystem access
    (surrounding whitespace is stripped — it never survives a real save)."""
    try:
        return os.path.normcase(os.path.abspath(str(a).strip())) == \
            os.path.normcase(os.path.abspath(str(b).strip()))
    except (OSError, ValueError):
        return str(a) == str(b)


class SceneNavHistory:
    """Back/forward stacks of scene-file paths (str). LIMIT bounds a long
    sub-scene tour; forward is cleared on every fresh goto."""

    LIMIT = 24

    def __init__(self):
        self.back: list[str] = []
        self.forward: list[str] = []
        self.home: str | None = None

    # ------------------------------------------------------------------ home
    def set_home(self, path):
        """The FIRST scene file the session anchors on becomes home (CLI open,
        first LOAD/sub-scene, or first SAVE). Later calls never re-anchor:
        wandering into sub-scenes must not move home into one of them."""
        if path and self.home is None:
            self.home = str(path)

    # ------------------------------------------------------------- recording
    def record_leave(self, prev, nxt):
        """A user-initiated scene switch (sub-scene, LOAD, …) completed:
        the scene left behind joins the back stack. ``prev=None`` (never-saved
        boot scene) or a reload of the SAME file records no entry — but a
        goto always invalidates the forward stack."""
        self.forward.clear()
        if prev and not _same_path(prev, nxt):
            self.back.append(str(prev))
            del self.back[:-self.LIMIT]

    # ------------------------------------------------------------- stepping
    def take_back(self, current):
        """Consume a Back move: returns the target path, or None when there
        is no history. ``current`` (the file being left, may be None) is
        pushed onto the forward stack."""
        if not self.back:
            return None
        target = self.back.pop()
        if current:
            self.forward.append(str(current))
        return target

    def take_forward(self, current):
        """Consume a Forward move (symmetric to take_back)."""
        if not self.forward:
            return None
        target = self.forward.pop()
        if current:
            self.back.append(str(current))
        return target

    def undo_back(self, target, current):
        """Roll a take_back back after its load failed."""
        if current and self.forward and _same_path(self.forward[-1], current):
            self.forward.pop()
        self.back.append(target)

    def undo_forward(self, target, current):
        """Roll a take_forward back after its load failed."""
        if current and self.back and _same_path(self.back[-1], current):
            self.back.pop()
        self.forward.append(target)

    # -------------------------------------------------------------- queries
    def peek_back(self):
        return self.back[-1] if self.back else None

    def peek_forward(self):
        return self.forward[-1] if self.forward else None


class SceneNavMixin:
    """MainWindow part: builds the header pills and drives the history.
    Needs self.scene_path, self.set_status, self.open_scene()
    (SceneOpenMixin, loading.py) — and tolerates their absence in fakes."""

    def install_nav_buttons(self, layout):
        """Left-align the pills where the title label used to sit: Back,
        ⌂ Home (between Back and Forward), Forward. Called from
        MainWindow.__init__ before open_scene can ever run."""
        self._nav = SceneNavHistory()
        self._nav_back = QPushButton(_BACK_CAPTION)
        self._nav_back.setObjectName("navBack")
        self._nav_back.clicked.connect(self.act_nav_back)
        self._nav_home = QPushButton(_HOME_CAPTION)
        self._nav_home.setObjectName("navHome")
        self._nav_home.clicked.connect(self.act_nav_home)
        self._nav_fwd = QPushButton(_FWD_CAPTION)
        self._nav_fwd.setObjectName("navFwd")
        self._nav_fwd.clicked.connect(self.act_nav_forward)
        layout.addWidget(self._nav_back)
        layout.addWidget(self._nav_home)
        layout.addWidget(self._nav_fwd)
        self._sync_nav_buttons()

    # --------------------------------------------------------------- actions
    def act_nav_back(self):
        cur = getattr(self, "scene_path", None)
        target = self._nav.take_back(cur)
        if target is None:
            self._sync_nav_buttons()
            self.set_status("back — no earlier linked scene to return to")
            return
        self._nav_go(target, cur, forward=False)

    def act_nav_forward(self):
        cur = getattr(self, "scene_path", None)
        target = self._nav.take_forward(cur)
        if target is None:
            self._sync_nav_buttons()
            self.set_status("forward — nothing beyond the current scene")
            return
        self._nav_go(target, cur, forward=True)

    def act_nav_home(self):
        """Return to the session's first anchored scene file. A plain goto:
        the scene you leave is recorded, so Back steps out of home again."""
        home = self._nav.home
        cur = getattr(self, "scene_path", None)
        if home is None:
            self.set_status("home — no scene file yet (SAVE or LOAD to anchor it)")
            return
        if cur and _same_path(cur, home):
            self.set_status(f"already on the home scene ({Path(home).name})")
            return
        if not Path(home).exists():
            self.set_status(f"home scene {Path(home).name} is missing on disk")
            return
        self._nav_close_popups()
        self.open_scene(home)              # record_nav=True: it's a fresh goto
        self._sync_nav_buttons()

    def _nav_close_popups(self):
        """A scene switch rewrites the whole world: drop any open popup edit
        (same contract as act_load) so stale undo scopes can't leak."""
        if hasattr(self, "_close_edit"):
            self._close_edit(False)
            if getattr(self, "_popup_open", False):
                self._close_popups()

    def _nav_go(self, target, cur, forward: bool):
        """Load a history entry. record_nav=False: a nav move consumes the
        stacks itself, it must not re-record a leave. A failed load restores
        exactly what take_* consumed."""
        def restore():
            if forward:
                self._nav.undo_forward(target, cur)
            else:
                self._nav.undo_back(target, cur)
            self._sync_nav_buttons()
            self.set_status(f"scene nav: could not open {Path(target).name}")

        self._nav_close_popups()
        self.open_scene(str(target), record_nav=False, on_error=restore)
        self._sync_nav_buttons()

    # ------------------------------------------------------------------ sync
    def _scene_committed(self, prev, new_path, record):
        """SceneOpenMixin hook, fired once the viewport really shows the new
        file: the first commit anchors home; a goto (not a nav move) records
        the leave. Then refresh the pills."""
        self._nav.set_home(new_path)
        if record:
            self._nav.record_leave(prev, new_path)
        self._sync_nav_buttons()

    def _sync_nav_buttons(self):
        nav = getattr(self, "_nav", None)
        if nav is None or not hasattr(self, "_nav_back"):
            return
        b = nav.peek_back()
        self._nav_back.setEnabled(b is not None)
        self._nav_back.setToolTip(
            f"Back to {Path(b).name}" if b is not None
            else "Back — no scene history yet (enter a sub-scene with 'o' "
                 "or LOAD another file)")
        f = nav.peek_forward()
        self._nav_fwd.setEnabled(f is not None)
        self._nav_fwd.setToolTip(
            f"Forward to {Path(f).name}" if f is not None
            else "Forward — nothing beyond the current scene")
        home, cur = nav.home, getattr(self, "scene_path", None)
        at_home = home is not None and cur is not None and _same_path(cur, home)
        self._nav_home.setEnabled(home is not None and not at_home)
        if home is None:
            tip = "Home — the first scene file this session opens or saves"
        elif at_home:
            tip = f"Already on the home scene ({Path(home).name})"
        else:
            tip = f"Home to {Path(home).name} — first scene of this session"
        self._nav_home.setToolTip(tip)
