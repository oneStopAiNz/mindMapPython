"""MainWindow — the MindMapApp shell (web header/FAB/popups, spec §3).

Layout: header toolbar (Shadow Toggle / Add Topic / Save / Load) over the GL
viewport with a right FAB rail (home / link-helpers / select-mode / screen-pan)
and sliding ColorPanel + TextPanel overlays, mirroring the web page's structure.

Global single-letter shortcuts route through the contract Keymap (app/keymap.py),
which tests/unit/test_keymap_contract.py pins to spec §4.
"""

from __future__ import annotations

import json
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QKeyEvent
from PySide6.QtWidgets import (
    QFileDialog, QHBoxLayout, QLabel, QMainWindow, QPushButton, QSizePolicy,
    QVBoxLayout, QWidget,
)

from mindmap.app.dialogs import AddTopicDialog, ColorPanel, TextPanel
from mindmap.app.keymap import Keymap
from mindmap.app.viewport import Viewport

HEADER_QSS = """
QMainWindow, #root { background: #121212; }
#header { background: #1e1e1e; }
#header QPushButton { background: transparent; color: #f0f0f0; border: none;
                      padding: 10px 14px; font-weight: 600; letter-spacing: 1px; }
#header QPushButton:hover { color: #7fc4ff; }
#title { color: white; font-size: 21px; font-weight: 600; padding-left: 18px; }
QStatusBar { background: #1e1e1e; color: #9ab; }
.fab { border-radius: 21px; background: #2f7bff; color: white; border: none;
       font-size: 17px; }
.fab:hover { background: #5590ff; }
.fab[grey="1"] { background: #555; }
"""

FAB_GLYPHS = {"home": "⌂", "cube": "◈", "cursor": "➤", "person": "⇊"}


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("MindMap Example")
        self.resize(1280, 760)
        self.setStyleSheet(HEADER_QSS)
        self.setAcceptDrops(True)

        root = QWidget()
        root.setObjectName("root")
        self.setCentralWidget(root)
        vbox = QVBoxLayout(root)
        vbox.setContentsMargins(0, 0, 0, 0)
        vbox.setSpacing(0)

        # ---- header ----------------------------------------------------------
        header = QWidget()
        header.setObjectName("header")
        hb = QHBoxLayout(header)
        hb.setContentsMargins(0, 4, 8, 4)
        title = QLabel("MindMap Example")
        title.setObjectName("title")
        hb.addWidget(title)
        hb.addStretch(1)
        for label, slot in (
            ("SHADOW TOGGLE", self.act_shadow_toggle),
            ("ADD TOPIC", self.act_add_topic),
            ("ADD GLB", self.act_add_glb),
            ("SAVE", self.act_save),
            ("LOAD", self.act_load),
        ):
            b = QPushButton(label)
            b.clicked.connect(slot)
            hb.addWidget(b)
        vbox.addWidget(header)

        # ---- viewport + FAB rail ---------------------------------------------
        mid = QWidget()
        mid_lay = QHBoxLayout(mid)
        mid_lay.setContentsMargins(0, 0, 0, 0)
        mid_lay.setSpacing(0)
        self.viewport = Viewport(on_status=self.set_status)
        mid_lay.addWidget(self.viewport, 1)

        rail = QVBoxLayout()
        rail.setContentsMargins(6, 90, 12, 6)
        rail.setSpacing(14)
        self.fabs = {}
        for key, tip, slot in (
            ("home", "Camera home", self.viewport.cam_to_home),
            ("cube", "Show/hide link helpers", self.act_link_helpers),
            ("cursor", "Toggle select mode", self.act_select_mode),
            ("person", "Toggle screen-space panning", self.act_screen_pan),
        ):
            f = QPushButton(FAB_GLYPHS[key])
            f.setProperty("grey", "0")
            f.setToolTip(tip)
            f.setFixedSize(42, 42)
            f.setCursor(Qt.PointingHandCursor)
            f.clicked.connect(slot)
            rail.addWidget(f)
            self.fabs[key] = f
        rail.addStretch(1)
        rail_w = QWidget()
        rail_w.setLayout(rail)
        rail_w.setStyleSheet(".QPushButton{border-radius:21px;background:#2f7bff;color:white;"
                             "border:none;font-size:17px;font-weight:700;}"
                             ".QPushButton:hover{background:#5590ff;}"
                             ".QPushButton[grey='1']{background:#555555;}")
        rail_w.setFixedWidth(66)
        mid_lay.addWidget(rail_w)
        vbox.addWidget(mid, 1)

        # ---- overlay panels (sliding, like web popups) ------------------------
        self.color_panel = ColorPanel(self.on_color_apply, self.on_color_cancel, parent=self.viewport)
        self.color_panel.resize(210, 330)
        self.color_panel.move(-240, 66)
        self.text_panel = TextPanel(self.on_text_commit, parent=self.viewport)
        self.text_panel.resize(320, 220)
        self.text_panel.move(-360, 93)
        self._popup_open = False

        self.statusBar().showMessage("Ready — click a topic, then W/E/R to move it")

        # widget 'color' button opens the same popup as the 'c' key
        self.viewport.on_widget_action = lambda kind: (
            self.act_color() if kind == "color" else None)

        # ---- keymap ------------------------------------------------------------
        self.keymap = Keymap()
        self._wire_keymap()

    # --------------------------------------------------------------------- util
    def set_status(self, msg: str):
        self.statusBar().showMessage(msg, 4000)

    def _grey(self, fab: str, on: bool):
        f = self.fabs[fab]
        f.setProperty("grey", "1" if on else "0")
        f.style().polish(f)

    def _slide(self, widget: QWidget, to_x: int, y: int):
        self._anim_target = (widget, to_x, y)
        self._slide_timer = getattr(self, "_slide_timer", None)
        if self._slide_timer is None:
            from PySide6.QtCore import QTimer
            self._slide_timer = QTimer(self)
            self._slide_timer.timeout.connect(self._slide_step)
        self._slide_timer.start(16)

    def _slide_step(self):
        w, to_x, y = self._anim_target
        x = w.x()
        if x == to_x:
            self._slide_timer.stop()
            return
        step = 24 if to_x > x else -24
        nx = min(x + step, to_x) if step > 0 else max(x + step, to_x)
        w.move(nx, y)

    # ---------------------------------------------------------------- keymap wire
    def _wire_keymap(self):
        km = self.keymap
        km.handlers.update({
            "gizmo_translate": lambda: self._gizmo("translate"),
            "gizmo_rotate": lambda: self._gizmo("rotate"),
            "gizmo_scale": lambda: self._gizmo("scale"),
            "gizmo_toggle_space": self.act_gizmo_space,
            "duplicate_selected": self.act_duplicate,
            "delete_selected": self.act_delete,
            "toggle_select_mode": self.act_select_mode,
            "focus_selection": self.act_focus,
            "light_or_link": self.act_light_or_link,
            "open_color_popup": self.act_color,
            "open_text_popup": self.act_text,
            "apply_animated_shader": self.act_glitch,
            "tour_child_back": lambda: self.act_tour("down"),
            "tour_child_forward": lambda: self.act_tour("up"),
            "pose_prev": self.viewport.pose_prev,
            "pose_next": self.viewport.pose_next,
        })

    def act_glitch(self):
        t = self.viewport.apply_glitch()
        self.set_status(f"animated shader applied to {t['uid']}" if t else "nothing selected")

    def act_tour(self, direction):
        uid = self.viewport.tour(direction)
        self.set_status(f"tour {direction} -> {uid}" if uid else "selected topic has no links")

    def _gizmo(self, mode: str):
        self.viewport.gizmo_set_mode(mode)
        self.keymap.state["gizmo_enabled"] = True
        self._grey("cursor", not self.viewport.select_mode)
        self.set_status(f"gizmo mode: {mode} ({self.viewport.gizmo.space} space)")

    def act_gizmo_space(self):
        space = self.viewport.gizmo_toggle_space()
        self.keymap.state["gizmo_enabled"] = True
        self.set_status(f"transform space: {space}")

    def act_duplicate(self):
        res = self.viewport.duplicate_selected()
        if res and res[0] == "asset":
            self.set_status(f"asset duplicated -> '{res[1]}'")
        elif res:
            self.set_status(f"duplicated filler cube -> c{res[0]}#{res[1]}")
        else:
            self.set_status("d duplicates filler cubes/assets only (web parity)")

    def _future(self, what: str, key: str):
        self.set_status(f"'{key}' {what} — wired in later phase; shell active now")

    def keyPressEvent(self, e: QKeyEvent):
        key = e.text()
        if e.key() == Qt.Key_Delete:
            key = "Delete"
        elif e.key() in (Qt.Key_PageUp,):
            key = "PageUp"
        elif e.key() in (Qt.Key_PageDown,):
            key = "PageDown"
        elif key == "" and e.key() in (Qt.Key_BracketLeft, Qt.Key_BracketRight):
            key = "[" if e.key() == Qt.Key_BracketLeft else "]"
        if not key:
            return super().keyPressEvent(e)
        self.keymap.state["show_text_popup"] = self._popup_open
        action = self.keymap.dispatch(key.lower() if len(key) == 1 else key,
                                      ctrl=bool(e.modifiers() & Qt.ControlModifier))
        if action:
            e.accept()
            return
        if key == "Enter" and (e.modifiers() & Qt.ControlModifier):
            # commit_text reaches only via popup focus path (TextPanel handles it);
            # global Ctrl+Enter without popup is unbound in the web app too.
            return
        super().keyPressEvent(e)

    # ---------------------------------------------------------------- actions
    def act_shadow_toggle(self):
        on = self.viewport.set_sao(not self.viewport.sao_enabled)
        self.set_status(f"SAO ambient occlusion {'ON' if on else 'OFF'} (composer pass 1)")

    def act_add_topic(self):
        dlg = AddTopicDialog(self)
        if dlg.exec() == AddTopicDialog.Accepted:
            vals = dlg.values()
            color = QColor(vals[1]["value"])
            rgb = (color.redF(), color.greenF(), color.blueF())
            t = self.viewport.add_topic(vals[0]["value"], rgb, vals[2]["value"])
            self.set_status(f"topic added: {t['uid']} (intensity slider unused — spec §3.3 quirk)")

    def act_save(self):
        path, _ = QFileDialog.getSaveFileName(self, "Save scene", "scene.json", "JSON (*.json)")
        if not path:
            return
        Path(path).write_text(json.dumps(self.viewport.save_state(), indent=4), encoding="utf-8")
        self.set_status(f"saved preview scene -> {path}")

    def act_load(self):
        path, _ = QFileDialog.getOpenFileName(self, "Load scene", str(Path(__file__).resolve().parents[3] / "tests" / "compat" / "corpus"), "JSON (*.json)")
        if not path:
            return
        try:
            d = json.loads(Path(path).read_text(encoding="utf-8"))
        except Exception as ex:
            self.set_status(f"load failed: {ex}")
            return
        n = self.viewport.load_state(d)
        healed = len(self.viewport.asset_stats.get("healed", []))
        msg = f"loaded {n} topics from {Path(path).name}"
        if healed:
            msg += f" — auto-healed {healed} legacy asset lift(s)"
        self.set_status(msg)

    def act_link_helpers(self):
        on = self.viewport.toggle_link_helpers()
        self.set_status(f"link arrow helpers {'shown' if on else 'hidden'}")

    def act_select_mode(self):
        on = self.viewport.toggle_select_mode()
        self._grey("cursor", not on)
        self.keymap.state["gizmo_enabled"] = on
        self.set_status(f"select/edit mode {'ON' if on else 'OFF'}")

    def act_screen_pan(self):
        on = self.viewport.toggle_screen_panning()
        self._grey("person", on)
        self.set_status(f"screen-space panning {'ON' if on else 'OFF'}")

    def act_delete(self):
        res = self.viewport.delete_selected()
        if res and res[0] == "asset":
            self.set_status(f"removed asset '{res[1]}'")
        elif res:
            self.set_status(f"deleted filler cube c{res[0]}#{res[1]}")
        else:
            self.set_status("Delete affects filler cubes/assets only (web parity: topics persist)")

    def act_focus(self):
        target = self.viewport.focus_selection()
        if target is not None:
            self.set_status(f"focus {target} (pose recorded)")

    def act_light_or_link(self):
        self.set_status(self.viewport.light_or_link())

    def act_add_glb(self):
        last = getattr(self, "_last_asset_dir", None) or str(Path.home())
        files, _ = QFileDialog.getOpenFileNames(
            self, "Import GLB assets", last, "GLB models (*.glb)")
        if not files:
            return
        self._last_asset_dir = str(Path(files[0]).parent)
        n = self.viewport.add_asset_paths(files)
        self._post_asset_status(f"{n} asset nodes queued")

    def _post_asset_status(self, prefix: str):
        r = self.viewport.asset_report()
        msg = f"{prefix} — ready {r['ready']}/{r['nodes']}, pending {r['pending']}"
        if r["quarantined"]:
            msg += f", QUARANTINED {r['quarantined']} (see status log)"
            print("[quarantine]", self.viewport.asset_stats["quarantined"][-3:])
        self.set_status(msg)
        self.viewport.update()

    # ------------------------------------------------------------- drag & drop
    def dragEnterEvent(self, e):
        urls = e.mimeData().urls() if e.mimeData().hasUrls() else []
        if any(u.toLocalFile().lower().endswith(".glb") for u in urls):
            e.acceptProposedAction()

    def dropEvent(self, e):
        files = [u.toLocalFile() for u in e.mimeData().urls()
                 if u.toLocalFile().lower().endswith(".glb")]
        if not files:
            return
        e.acceptProposedAction()
        n = self.viewport.add_asset_paths(files)
        self._post_asset_status(f"{n} asset nodes queued via drop")

    # ---------------------------------------------------------------- popups
    def act_color(self):
        t = self.viewport._topic(self.viewport.selected_uid)
        if not t:
            return
        self.color_panel.set_colors(QColor(*[int(max(0, min(1, c)) * 255) for c in t["color"]]))
        self._popup_open = True
        self.keymap.state["show_text_popup"] = True
        self._slide(self.color_panel, 33, 66)

    def on_color_apply(self, color: QColor):
        t = self.viewport._topic(self.viewport.selected_uid)
        if t:
            t["color"] = (color.redF(), color.greenF(), color.blueF())
            self.viewport._rebuild_dynamic()
        self._close_popups()
        self.set_status("colors applied (overrides recorded in save)")

    def on_color_cancel(self):
        self._close_popups()

    def act_text(self):
        self._popup_open = True
        self.keymap.state["show_text_popup"] = True
        self.text_panel.begin()
        self._slide(self.text_panel, 336, 93)

    def on_text_commit(self, value):
        if value is None:  # Esc dev-affordance: close without changes
            self._close_popups()
            return
        sel = self.viewport._sel
        if sel["kind"] == "topic" and sel["obj"] is not None:
            self.viewport.set_message(sel["uid"], value)   # editText path (rebuilds 3D text)
            self.set_status(f"text edited on {sel['uid']}: {value[:24]}")
        elif sel["obj"] is not None:
            # addTopicByKeyboard (spec §7.8): deleteSelected() first — which in
            # the web removes ONLY a selected filler cube — then spawn a topic
            # with a random color at that cube's position + 20y.
            prev = dict(sel["obj"])
            self.viewport.delete_selected()               # no-op unless filler
            import random
            rgb = (random.random(), random.random(), random.random())
            nt = self.viewport.add_topic(value, rgb, True)
            oy = prev.get("_box_y", 0.0)
            nt["pos"] = [prev["pos"][0], prev["pos"][1] + oy + 20.0, prev["pos"][2]]
            self.viewport._rebuild_dynamic()
            self.viewport.update()
            self.set_status(f"created topic {nt['uid']} at removed cube (§7.8)")
        else:
            import random
            rgb = (random.random(), random.random(), random.random())
            nt = self.viewport.add_topic(value, rgb, True)
            self.set_status(f"created topic {nt['uid']} (nothing was selected)")
        self._close_popups()

    def _close_popups(self):
        self._popup_open = False
        self.keymap.state["show_text_popup"] = False
        self._slide(self.color_panel, -240, 66)
        self._slide(self.text_panel, -360, 93)
        self.viewport.update()
