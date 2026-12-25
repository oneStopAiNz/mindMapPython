"""MainWindow — the MindMapApp shell.

Layout: native Qt menu bar (app/menubar.py) over a header quick-action strip,
the GL viewport, and sliding ColorPanel + TextPanel overlays. The web page's
blue right-side FAB rail (home / link-helpers / select-mode / screen-pan) was
transferred into the menu bar when the webApp-parity constraint was lifted
(PLAN.md §12 D25); the rail is gone. The strip's left end carries the scene
Back/Forward pills (app/scenenav.py) — they replaced the "MindMap Example"
title label (the native window title still shows it).

Bare single-letter shortcuts route through the Keymap (app/keymap.py);
Ctrl-chords fall through to Qt so the menu shortcuts work.
"""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QColor, QKeyEvent
from PySide6.QtWidgets import (
    QFileDialog, QHBoxLayout, QMainWindow, QPushButton,
    QVBoxLayout, QWidget,
)

from mindmap.app.clipping import ClippingDialog
from mindmap.app.relayout_tuning import RelayoutTuningDialog
from mindmap.app.color_popup import ColorPopupMixin
from mindmap.app.dialogs import (AddTopicDialog, AssetImportDialog, ColorPanel,
                                 TextPanel)
from mindmap.app.export_html import ExportHtmlMixin
from mindmap.app.fullscreen import FullscreenMixin
from mindmap.app.game import TriggersMixin
from mindmap.app import gamemode
from mindmap.app.images_ui import ImageUIMixin
from mindmap.app.image_plane_ui import ImagePlaneUIMixin
from mindmap.app.scenefile import SceneFileMixin
from mindmap.app.keymap import Keymap
from mindmap.app.loading import ProgressOverlay, SceneOpenMixin
from mindmap.app.menubar import install_menus, show_controls_dialog
from mindmap.app import docks
from mindmap.app.scenenav import NAV_QSS, SceneNavMixin
from mindmap.app.slides import PanelSlider
from mindmap.app.snapshot import SnapshotMixin
from mindmap.app.entity_panel import EntityPanelMixin
from mindmap.app.subscene import SubSceneMixin
from mindmap.app.text_popup import TextPopupMixin
from mindmap.app.tone_popup import TonePanel, TonePopupMixin
from mindmap.app.trigger_ui import TriggerUIMixin
from mindmap.app.window_edit import WindowEditMixin
from mindmap.app.videoimport import VideoImportMixin, is_video_path
from mindmap.app.viewport import Viewport
from mindmap.app.viewport_relayout import RelayoutUIMixin
from mindmap.app.window_transform import TransformActionsMixin
from mindmap import images
from mindmap.render import relayout

# Bare F-key code map for the keymap: F6 game switch (§6.22), F7-F12 old ones.
_F_KEYS = {Qt.Key_F6: "F6", Qt.Key_F7: "F7", Qt.Key_F8: "F8",
           Qt.Key_F9: "F9", Qt.Key_F12: "F12"}

HEADER_QSS = """
QMainWindow, #root { background: #121212; }
QMenuBar { background: #1e1e1e; color: #f0f0f0; }
QMenuBar::item { background: transparent; padding: 6px 12px; }
QMenuBar::item:selected { background: #2f7bff; }
QMenu { background: #1e1e1e; color: #f0f0f0; border: 1px solid #444; }
QMenu::item:selected { background: #2f7bff; }
#header { background: #1e1e1e; }
#header QPushButton { background: transparent; color: #f0f0f0; border: none;
                      padding: 10px 14px; font-weight: 600; letter-spacing: 1px; }
#header QPushButton:hover { color: #7fc4ff; }
QStatusBar { background: #1e1e1e; color: #9ab; }
"""


class MainWindow(QMainWindow, SceneNavMixin, SceneOpenMixin, SceneFileMixin,
                 TextPopupMixin, EntityPanelMixin, TonePopupMixin,
                 ColorPopupMixin, SubSceneMixin, ImageUIMixin, ImagePlaneUIMixin,
                 ExportHtmlMixin,
                 VideoImportMixin, RelayoutUIMixin, FullscreenMixin,
                 SnapshotMixin, TransformActionsMixin, WindowEditMixin,
                 TriggersMixin, TriggerUIMixin):
    def __init__(self, boot_scene=True, game_mode=False):
        """boot_scene=False: start empty (CLI scene-file mode, main.py) — the
        default map is never built, and open_scene() streams into the
        floating progress wheel instead.

        game_mode=True: the read-only viewer boot (app/gamemode.py, CLI
        --game or mindmap.deploy.DEPLOY_GAME_MODE) — header banner hidden,
        menu bar reduced to File ▸ Load/Exit, every scene edit locked. That
        boot is PERMANENT: the F6 runtime switch exists only on normal boots."""
        super().__init__()
        self.game_mode = False          # real flag set by gamemode.apply()
        self.game_boot = bool(game_mode)   # --game boots are permanent (§6.22)
        self.setWindowTitle("MindMap Example")
        self.resize(1280, 760)
        self.setStyleSheet(HEADER_QSS + NAV_QSS)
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
        self.header = header           # kept for fullscreen hide/restore (F12)
        hb = QHBoxLayout(header)
        hb.setContentsMargins(0, 4, 8, 4)
        self.install_nav_buttons(hb)   # "‹ Back / Forward ›" scene pills
        hb.addStretch(1)
        for label, slot in (
            ("SHADOW TOGGLE", self.act_shadow_toggle),
            ("ADD TOPIC", self.act_add_topic),
            ("ADD 3D", self.act_add_glb),
            ("IMPORT VIDEO", self.act_import_video),
            ("IMAGES", self.act_gallery),
            ("SAVE", self.act_save),
            ("LOAD", self.act_load),
            ("OUTLINER", self.act_outliner),
            ("ATTRIBUTES", self.act_attributes),
        ):
            b = QPushButton(label)
            b.clicked.connect(slot)
            if label == "IMAGES":
                b.setToolTip("Image gallery — tag search, slideshow, "
                             "fullscreen; press i on a topic/asset to "
                             "attach pictures")
            if label == "IMPORT VIDEO":
                b.setToolTip("Transcribe a video with a local Ollama model and "
                             "crystallise its topics into a new mind map "
                             "(with 3D-asset stubs + prompts)")
            hb.addWidget(b)
        vbox.addWidget(header)

        # ---- viewport (menu bar carries what the web FAB rail used to) --------
        self.viewport = Viewport(on_status=self.set_status, boot_scene=boot_scene)
        vbox.addWidget(self.viewport, 1)

        # ---- overlay panels (sliding, like web popups) ------------------------
        self.color_panel = ColorPanel(self.on_color_apply, self.on_color_cancel,
                                      self.on_color_change, parent=self.viewport)
        self.color_panel.resize(210, 330)
        self.color_panel.move(-240, 66)
        self.color_panel.hide()
        self.text_panel = TextPanel(self.on_text_commit, self.on_text_change,
                                     self.on_text_apply, parent=self.viewport)
        self.text_panel.resize(320, 620)
        self.text_panel.move(-360, 93)
        self.text_panel.hide()
        self.tone_panel = TonePanel(self.on_tone_apply, self.on_tone_cancel,
                                    self.on_tone_change, self.on_tone_press,
                                    self.on_tone_release, parent=self.viewport)
        self.tone_panel.resize(210, 330)
        self.tone_panel.move(-240, 66)
        self.tone_panel.hide()
        self._popup_open = False
        self._edit_open = False              # viewport undo scope held by a popup
        self._clip_dlg = None                # Edit ▸ Clipping Planes… dialog (modeless)
        self._spring_dlg = None              # Edit ▸ Re-Arrange Map Tuning… (modeless)
        self._color_backup = None            # (base colour, overrides) for Cancel
        self._tone_backup = None             # (brightness, gamma, contrast, sat)
        self._text_backup = None             # absolute label transform for Esc-revert
        self._slider = PanelSlider()
        self._slide_timer = QTimer(self)
        self._slide_timer.timeout.connect(self._slide_step)
        self._fullscreen = False           # F12 borderless mode active (app/fullscreen.py)
        self._fs_hidden = ()               # widgets hidden while in fullscreen
        self._fs_backend_name = "qt"       # win32 | qt | native (chosen at enter)
        self._fs_win32 = None              # (hwnd, style, placement, was_max)
        self._qt_saved = None              # (flags, geometry, was_maximized)
        self._fs_was_max = False           # native-path maximized restore

        # ---- floating scene-progress wheel (above the sliding panels) ---------
        self.loading = ProgressOverlay(self.viewport)
        self._load_flow = None
        # Path of the scene currently on disk (set by SAVE / LOAD / CLI open;
        # None for an unsaved boot scene). Drives the 'o' sub-scene folder
        # naming + relative link resolution (app/subscene.py).
        self.scene_path = None
        self._video_thread = None          # running video→map QThread (videoimport.py)
        self._video_worker = None

        # ---- dockable panels: Scene Outliner + Attribute Editor (View menu /
        # header buttons; start hidden, first open floats them — app/docks.py) -
        docks.create(self)

        self.statusBar().showMessage("Ready — click a topic, then W/E/R to move it")

        # ---- menu bar (D25: hosts the former blue-rail functions) -------------
        self.menu_actions = install_menus(self)
        self.viewport.on_history = self._sync_history_actions
        self._sync_history_actions()

        # ---- keymap ------------------------------------------------------------
        self.keymap = Keymap()
        self._wire_keymap()

        # ---- game layer: scene triggers + ambient/sfx (app/game.py §6.20) -----
        self._init_game()

        # ---- GAME MODE (CLI --game / deploy.DEPLOY_GAME_MODE): last, so the
        # menu bar, keymap and docks exist and can be pruned/locked in place --
        if game_mode:
            gamemode.apply(self)

    # --------------------------------------------------------------------- util
    def set_status(self, msg: str):
        self.statusBar().showMessage(msg, 4000)

    def _sync_menu(self, name: str, on: bool):
        """Keep a checkable View-menu action aligned with viewport state —
        used whichever way the state flipped (menu or key)."""
        act = self.menu_actions.get(name)
        if act is not None:
            act.blockSignals(True)
            act.setChecked(bool(on))
            act.blockSignals(False)

    def _slide(self, widget: QWidget, to_x: int, y: int):
        """Queue a slide (each panel keeps its own slot — see app/slides.py)."""
        self._slider.go(widget, to_x, y)
        self._slide_timer.start(16)

    def _slide_step(self):
        if not self._slider.step_once():
            self._slide_timer.stop()

    # The popup undo-scoping helpers (_open_edit / _close_edit / _rebase_edit)
    # moved to app/window_edit.py (WindowEditMixin) on 2026-12-23.

    def act_undo(self):
        if self.viewport.undo():
            self.set_status("undo — last edit reverted")
        elif self._edit_open:
            self.set_status("undo blocked while a popup edit is open")
        else:
            self.set_status("nothing to undo")

    def act_redo(self):
        if self.viewport.redo():
            self.set_status("redo — edit reapplied")
        elif self._edit_open:
            self.set_status("redo blocked while a popup edit is open")
        else:
            self.set_status("nothing to redo")

    def _sync_history_actions(self):
        for name, ok in (("undo", self.viewport.can_undo()),
                         ("redo", self.viewport.can_redo())):
            act = self.menu_actions.get(name)
            if act is not None:
                act.setEnabled(bool(ok))

    # ---------------------------------------------------------------- keymap wire
    def _wire_keymap(self):
        km = self.keymap
        km.handlers.update({
            "gizmo_translate": lambda: self._gizmo("translate"),
            "gizmo_rotate": lambda: self._gizmo("rotate"),
            "gizmo_scale": lambda: self._gizmo("scale"),
            "toggle_pure_select": self.act_pure_select,
            "gizmo_grow": lambda: self.act_gizmo_size(True),
            "gizmo_shrink": lambda: self.act_gizmo_size(False),
            "duplicate_selected": self.act_duplicate,
            "delete_selected": self.act_delete,
            "toggle_select_mode": self.act_select_mode,
            "focus_selection": self.act_focus, "frame_selection": self.act_frame,
            "light_or_link": self.act_light_or_link,
            "toggle_visibility": lambda: self.set_status(
                self.viewport.toggle_visibility()),
            "open_color_popup": self.act_color,
            "open_text_popup": self.act_text,
            "open_tone_popup": self.act_tone,
            "open_meta_panel": self.act_meta,
            "apply_animated_shader": self.act_glitch,
            "open_or_create_subscene": self.act_subscene,
            "attach_images": self.act_attach_images,
            "jump_video": self.act_jump_video,
            "tour_child_back": lambda: self.act_tour("down"),
            "tour_child_forward": lambda: self.act_tour("up"),
            "pose_prev": self.viewport.pose_prev,
            "pose_next": self.viewport.pose_next,
            "toggle_fullscreen": self.act_toggle_fullscreen, "exit_fullscreen": self.act_exit_fullscreen,
            "save_snapshot": self.act_snapshot,
            "load_snapshot": lambda: self.act_load_snapshot(),
            "toggle_trigger_preview": self.viewport.toggle_zone_preview,
            "toggle_diagnostics": self.viewport.toggle_diagnostics, "toggle_lod_rings": self.viewport.toggle_lod_rings, "toggle_walk": self.viewport.walk.toggle, "toggle_lod_osd": self.viewport.toggle_lod_osd, "toggle_lod_playback": self.viewport.toggle_lod_playback, "lod_playback_step": self.viewport.lod_playback_step, "toggle_game_mode": self.act_game_mode,
        })

    def act_jump_video(self):
        """'v': open the source video at the selected topic's timestamp (§6.14)."""
        vp = self.viewport
        t = vp._topic(vp.selected_uid)
        if t is None:
            self.set_status("v: select a video-distill topic first")
            return
        tsec = t.get("time")
        if tsec is None:
            self.set_status("v: this topic has no video timestamp")
            return
        vp.seek_source_video(tsec)

    def act_glitch(self):
        t = self.viewport.apply_glitch()
        self.set_status(f"animated shader applied to {t['uid']}" if t else "nothing selected")

    def act_tour(self, direction):
        uid = self.viewport.tour(direction)
        self.set_status(f"tour {direction} -> {uid}" if uid else "selected topic has no links")

    # The Transform-menu handlers (_gizmo, act_pure_select, act_gizmo_space,
    # act_gizmo_size / act_gizmo_size_reset) moved to TransformActionsMixin
    # (app/window_transform.py) on 2026-12-19 when q became pure selection.

    def act_home(self):
        self.viewport.cam_to_home()
        self.set_status("camera tween -> home")

    def act_outliner(self):
        """Header button / View->Scene Outliner (Ctrl+G): toggles the element
        tree (app/outliner.py). First open floats it beside the window."""
        docks.toggle(self, "outliner", "outliner")

    def act_attributes(self):
        """Header button / View->Attribute Editor (Ctrl+M): transform fields
        for the selected node (app/attr_editor.py); docks like the outliner."""
        docks.toggle(self, "attr_editor", "attribute editor")

    def show_controls_help(self):
        show_controls_dialog(self)

    def act_duplicate(self):
        res = self.viewport.duplicate_selected()
        if res and res[0] == "asset":
            self.set_status(f"asset duplicated -> '{res[1]}'")
        elif res and res[0] == "topic":
            self.set_status(f"topic duplicated -> '{res[1]}'")
        elif res:
            self.set_status(f"duplicated filler cube -> c{res[0]}#{res[1]}")
        else:
            self.set_status("nothing selected to duplicate")

    def keyPressEvent(self, e: QKeyEvent):
        key = e.text()
        if e.key() == Qt.Key_Delete:
            key = "Delete"
        elif e.key() in (Qt.Key_PageUp,):
            key = "PageUp"
        elif e.key() in (Qt.Key_PageDown,):
            key = "PageDown"
        elif e.key() in _F_KEYS:
            key = _F_KEYS[e.key()]       # F6 game · F7 zones · F8/F9 · F12
        elif e.key() == Qt.Key_Escape:
            key = "Escape"       # leave F12 fullscreen
        elif key == "" and e.key() in (Qt.Key_BracketLeft, Qt.Key_BracketRight):
            key = "[" if e.key() == Qt.Key_BracketLeft else "]"
        if not key:
            return super().keyPressEvent(e)
        ctrl = bool(e.modifiers() & Qt.ControlModifier)
        if key == "Escape" and self.viewport.abort_overlay():
            e.accept()           # snapshot playback: fade back to the scene
            return
        if ctrl and key != "Enter":
            # D25: Ctrl-chords belong to the menu bar's QActions now; the
            # legacy keymap keeps handling unmodified keys only.
            return super().keyPressEvent(e)
        self.keymap.state["show_text_popup"] = self._popup_open
        action = self.keymap.dispatch(key.lower() if len(key) == 1 else key,
                                      ctrl=ctrl)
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
        self._sync_menu("shadow", on)
        self.set_status(f"SAO ambient occlusion {'ON' if on else 'OFF'} (composer pass 1)")

    def act_fog(self):
        """View ▸ Black Fog (Ctrl+B): gate the exp2 depth fog everywhere."""
        on = self.viewport.set_fog(not self.viewport.fog_enabled)
        self._sync_menu("fog", on)
        self.set_status(f"black fog {'ON' if on else 'OFF'}")

    def act_add_topic(self):
        dlg = AddTopicDialog(self)
        if dlg.exec() == AddTopicDialog.Accepted:
            vals = dlg.values()
            color = QColor(vals[1]["value"])
            rgb = (color.redF(), color.greenF(), color.blueF())
            t = self.viewport.add_topic(vals[0]["value"], rgb, vals[2]["value"])
            self.set_status(f"topic added: {t['uid']} (intensity slider unused — spec §3.3 quirk)")

    def act_link_helpers(self):
        on = self.viewport.toggle_link_helpers()
        self._sync_menu("link_helpers", on)
        self.set_status(f"link arrow helpers {'shown' if on else 'hidden'}")

    def act_select_mode(self):
        on = self.viewport.toggle_select_mode()
        self._sync_menu("select_mode", on)
        self.keymap.state["gizmo_enabled"] = on
        self.set_status(f"select/edit mode {'ON' if on else 'OFF'}")

    def act_screen_pan(self):
        on = self.viewport.toggle_screen_panning()
        self._sync_menu("screen_pan", on)
        self.set_status(f"screen-space panning {'ON' if on else 'OFF'}")

    def act_free_zoom(self):
        """View ▸ Free Zoom: wheel dolly beyond the spec 100..800 clamp."""
        on = self.viewport.toggle_free_zoom()
        self._sync_menu("free_zoom", on)
        if on:
            self.set_status("free zoom ON — dolly range 5..20000 (spec 100..800 lifted)")
        else:
            d = self.viewport.camera.distance
            self.set_status(f"free zoom OFF — spec 100..800 restored (distance {d:.0f})")

    def act_delete(self):
        res = self.viewport.delete_selected()
        if res and res[0] == "asset":
            self.set_status(f"removed asset '{res[1]}'")
        elif res and res[0] == "plane":
            self.set_status(f"removed image plane '{res[1]}'")
        elif res and res[0] == "zone":
            self.set_status(f"removed trigger zone {res[1]} — SAVE/Ctrl+U"
                            " to persist")
        elif res and res[0] == "topic":
            self.set_status(f"deleted topic {res[1]}")
        elif res and res[0] == "link":
            self.set_status(f"deleted link {res[1]}")
        elif res:
            self.set_status(f"deleted filler cube c{res[0]}#{res[1]}")
        else:
            self.set_status("nothing selected to delete")

    def act_focus(self):
        """DEPRECATED (2026-12-23) — see act_frame; kept for legacy callers."""
        target = self.viewport.focus_selection()
        if target is not None:
            self.set_status(f"focus {target} (pose recorded)")

    def act_clipping(self):
        """Edit ▸ Camera Clipping Planes…: modeless near/far sliders that
        retune the render camera live (app/clipping.py). One instance per
        window — reopening re-syncs it to the planes the sliders last set."""
        if self._clip_dlg is None:
            self._clip_dlg = ClippingDialog(self.viewport, self)
        self._clip_dlg.sync()
        self._clip_dlg.show()
        self._clip_dlg.raise_()
        self._clip_dlg.activateWindow()
        c = self.viewport.camera
        self.set_status(f"clipping: near {c.near:g} · far {c.far:g}")

    def act_relayout_tuning(self):
        """Edit ▸ Re-Arrange Map Tuning…: modeless networkx spring-knob
        sliders (app/relayout_tuning.py); one instance, resynced on reopen."""
        if self._spring_dlg is None:
            self._spring_dlg = RelayoutTuningDialog(self.viewport, self)
        self._spring_dlg.sync()
        self._spring_dlg.show()
        self._spring_dlg.raise_()
        self._spring_dlg.activateWindow()
        t = getattr(self.viewport, "relayout_tuning", relayout.DEFAULT_SPRING)
        self.set_status(f"tuning: seed {int(t['seed'])} · iters {int(t['iters'])}"
                        f" · slack {t['edge_pad']:g}")

    def act_light_or_link(self):
        self.set_status(self.viewport.light_or_link())

    def act_add_glb(self):
        last = getattr(self, "_last_asset_dir", None) or str(Path.home())
        files, _ = QFileDialog.getOpenFileNames(
            self, "Import 3D assets", last,
            "3D assets (*.glb *.ply *.splat *lod-meta.json);;GLB models (*.glb);"
            "Gaussian splats (*.ply *.splat);;SOG LOD bundle (lod-meta.json)")
        if not files:
            return
        self._last_asset_dir = str(Path(files[0]).parent)
        n = self._prompt_asset_import(files)
        self._post_asset_status(f"{n} asset nodes queued")

    def _prompt_asset_import(self, files):
        """Add each dropped/picked GLB, then ask per file whether to attach a
        light + text label + brightness (Phase 13). Cancelling a prompt keeps the
        node at its defaults (no light, no text), so import never blocks."""
        vp = self.viewport
        before = len(vp.asset_nodes)
        vp.begin_edit()          # import + all annotation prompts = one undo step
        try:
            total = vp.add_asset_paths(files)
            for node, f in zip(vp.asset_nodes[before:], files):
                dlg = AssetImportDialog(self, name=Path(f).stem)
                if dlg.exec() == AssetImportDialog.Accepted:
                    v = dlg.values()
                    vp.annotate_asset(node, message=v["message"],
                                      has_light=v["has_light"],
                                      brightness=v["brightness"])
        finally:
            vp.end_edit(commit=True)
        return total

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
        if self.game_mode:
            return                    # viewer build: imports are edits
        urls = e.mimeData().urls() if e.mimeData().hasUrls() else []
        pics, models, rest = images.split_supported(
            (u.toLocalFile() for u in urls))
        if pics or models or any(is_video_path(p) for p in rest):
            e.acceptProposedAction()

    def dropEvent(self, e):
        urls = [u.toLocalFile() for u in e.mimeData().urls()] if e.mimeData().hasUrls() else []
        pics, models, rest = images.split_supported(urls)
        video = next((p for p in rest if is_video_path(p)), None)
        if not (pics or models or video):
            return
        e.acceptProposedAction()
        if video:           # a dropped video starts the distill import
            self.act_import_video(video)
        if models:
            n = self._prompt_asset_import(models)
            self._post_asset_status(f"{n} asset nodes queued via drop")
        if pics:            # image drop = attach to the selection (or Unsorted)
            self.attach_image_files(pics, owner="auto")

    # ---------------------------------------------------------------- popups
    # The Light/Text/Box colour editor lives in ColorPopupMixin (app/color_popup.py)
    # alongside the text editor mixin — window.py keeps only the shared close.

    def _close_popups(self):
        self._popup_open = False
        self.keymap.state["show_text_popup"] = False
        self._slide(self.color_panel, -240, 66)
        self._slide(self.tone_panel, -240, 66)
        self._slide(self.text_panel, -360, 93)
        self.viewport.update()
