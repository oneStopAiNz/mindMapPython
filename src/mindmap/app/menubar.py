"""Qt menu bar — the shell's primary command surface since decision D25.

The web app's blue floating-button rail (camera home / link helpers /
select mode / screen-space panning) was transferred here when the
webApp-parity constraint was lifted; standard menus now carry those
functions plus the header quick actions and the new gizmo-size shortcuts.

Conventions:
  * Bare single-letter keys (w/e/r/q/s/f/...) stay owned by app/keymap.py, so
    menu items use Ctrl chords for their real shortcuts and show the legacy
    key only as a "\\t"-text hint.
  * The checkable toggles are returned to window.py as a dict so every state
    flip (menu or keyboard shortcut) keeps the QAction in sync.
"""

from __future__ import annotations

from PySide6.QtCore import Qt  # noqa: F401 — chords/menus documented through Qt semantics
from PySide6.QtGui import QAction, QActionGroup, QKeySequence

MOUSE_ROWS = (
    ("Left-drag", "pan across the ground plane"),
    ("Middle-drag", "pan up / down (world Y)"),
    ("Right-drag", "orbit"),
    ("Wheel", "dolly in / out"),
    ("Double-click node", "fly to it"),
    ("Double-click ground", "move insertion marker"),
    ("Shift+click", "multi-select (2 topics -> 'l' links them)"),
    ("Walk mode: right-drag", "look around — cursor re-centred while the button is held (no pointer lock)"),
    ("Ctrl+click splat", "any camera mode: float the insertion helper onto that single splat (not the asset "
                         "root) — while walking it queues the orbit pivot for the walk exit; in orbit mode the "
                         "rig re-anchors on it immediately (the view stays put, drags circle the splat)"),
    ("Walk mode: Ctrl+double-click splat", "same pivot gesture AND the walker turns to face the splat, "
                                           "then auto-walks to it (movement keys / look cancel)"),
    ("Walk mode: left-click / gizmo", "selection, gizmo drag and every edit key keep working while walking"),
    ("Walk mode: wheel", "tune walk speed (10–1200 u/s)"),
    ("Walk mode: +/− (or =/_)", "step walk speed up / down — while walking these "
                                "shadow the gizmo bigger/smaller keys"),
    ("Drag .glb/.ply/.splat or lod-meta.json onto window", "import asset(s)"),
    ("Drag a video (.mp4/.mkv/…) onto window", "transcribe + distill into a new map"),
    ("Drag images onto window", "attach to the selected topic/asset "
                                "(with tags) — or the Unsorted gallery"),
)


def _action_labels() -> dict:
    from mindmap.app.keymap import SPEC_BINDINGS  # late import: keeps this testable
    labels = {
        "gizmo_translate": "transform gizmo: translate mode",
        "gizmo_rotate": "transform gizmo: rotate mode",
        "gizmo_scale": "transform gizmo: scale mode",
        "toggle_pure_select": "pure selection: hide/show the transform gizmo "
                              "(local/world toggle moved to Ctrl+Shift+Q)",
        "gizmo_grow": "scale transform gizmo UP",
        "gizmo_shrink": "scale transform gizmo DOWN",
        "duplicate_selected": "duplicate selected topic/cube/asset",
        "delete_selected": "delete selected topic / asset / filler cube / link",
        "toggle_select_mode": "select/edit mode",
        "focus_selection": "(deprecated 2026-12-23) fly to selection centre "
                           "(record pose) — fixed settle offset, size-blind; "
                           "see frame_selection",
        "frame_selection": "frame the selection: exact fit-to-viewport centring "
                           "(camera clamps bypassed; record pose)",
        "light_or_link": "1 topic: toggle light / 2 topics: link",
        "open_color_popup": "color popup",
        "open_text_popup": "text popup",
        "open_meta_panel": "edit notes · tags · documents on the selected "
                           "topic/asset/splat",
        "apply_animated_shader": "glitch shader on selected topic",
        "open_or_create_subscene": "sub-scene: open linked scene or create one "
                                   "for the selected topic/asset",
        "attach_images": "attach image(s) + tags to the selected topic/asset",
        "jump_video": "open the source video at the selected topic's timestamp",
        "tour_child_back": "child tour back",
        "tour_child_forward": "child tour forward",
        "pose_prev": "previous recorded pose",
        "pose_next": "next recorded pose",
        "commit_text": "commit text (inside popup, Ctrl)",
        "toggle_fullscreen": "viewport-only fullscreen (chrome hidden)",
        "exit_fullscreen": "leave fullscreen (F12 mode only)",
        "save_snapshot": "viewport snapshot PNG with the camera embedded",
        "load_snapshot": "load snapshot + play its video (keeps fullscreen "
                         "after playback)",
        "toggle_trigger_preview": "wireframe trigger-zone preview boxes "
                                  "(colour = live rule state)",
        "toggle_game_mode": "switch EDITOR <-> GAME MODE (F6): the scene "
                            "trigger layer only plays in game mode; zone/box "
                            "clicks and every rule arm there (§6.20/§6.22)",
        "toggle_walk": "WALK mode on/off: WASD move · right-drag look · Shift sprint · "
                       "Q/E rise/sink · Ctrl+click a splat = marker there + orbit pivot "
                       "(any mode), Ctrl+double faces it and walks there · wheel or +/- speed · "
                       "editing stays live · "
                       "Esc or / exits (camera stays put)",
    }
    return labels


def controls_html() -> str:
    """Rich-text controls sheet, generated from the live keymap so the Help
    dialog can never drift from the actual bindings."""
    from mindmap.app.keymap import SPEC_BINDINGS
    labels = _action_labels()
    seen, rows = set(), []
    for b in SPEC_BINDINGS:
        if b.action in seen:
            continue
        seen.add(b.action)
        key = "Shift++" if b.key == "+" else ("Shift+-" if b.key == "_" else b.key)
        rows.append(f"<tr><td><b>{key}</b></td><td>{labels.get(b.action, b.action)}</td></tr>")
    mouse = "".join(f"<tr><td><b>{k}</b></td><td>{v}</td></tr>" for k, v in MOUSE_ROWS)
    return (f"<table cellspacing='4'>{mouse}"
            f"<tr><td colspan='2'><hr></td></tr>{''.join(rows)}</table>")


def install_menus(window) -> dict:
    """Build the window menu bar; returns {name: QAction} for the toggles and
    for the undo/redo entries (window.py keeps their enabled state in sync)."""
    vp = window.viewport
    bar = window.menuBar()
    toggles: dict[str, QAction] = {}

    def add(menu, text, slot=None, *, checkable=False, shortcut=None, checked=False):
        act = QAction(text, window)
        if checkable:
            act.setCheckable(True)
            act.setChecked(bool(checked))
        if shortcut is not None:
            act.setShortcut(QKeySequence(shortcut))
        if slot is not None:
            act.triggered.connect(slot)
        menu.addAction(act)
        return act

    # ---- File: scene persistence (same actions as the header strip) ----------
    m = bar.addMenu("&File")
    add(m, "&Save Scene…", window.act_save, shortcut="Ctrl+S")
    # save over the current file, archiving the old copy in .versions/ (app/scenefile.py)
    add(m, "&Update Scene\t Ctrl+U", window.act_update_scene, shortcut="Ctrl+U")
    add(m, "&Load Scene…", window.act_load, shortcut="Ctrl+O")
    m.addSeparator()
    # scene-file back/home/forward over the link history (app/scenenav.py) —
    # the header pills' keyboard twins; Alt-chords never reach the bare-keymap.
    add(m, "Go &Back\t Alt+Left", window.act_nav_back, shortcut="Alt+Left")
    add(m, "Scene &Home\t Alt+Home", window.act_nav_home, shortcut="Alt+Home")
    add(m, "Go &Forward\t Alt+Right", window.act_nav_forward,
        shortcut="Alt+Right")
    m.addSeparator()
    add(m, "Add 3D &Assets…", window.act_add_glb, shortcut="Ctrl+I")
    # local Ollama distill: video/audio → transcribed topic map (app/videoimport.py)
    add(m, "&Import Video → Mind Map…", window.act_import_video,
        shortcut="Ctrl+Shift+V")
    m.addSeparator()
    # F9 snapshot.png w/ embedded render camera; load = same view + video
    # playing in the viewport after the metadata fade (app/snapshot.py §6.18);
    # the replay keeps its F12 fullscreen and F8 is its shortcut (2026-12-23).
    add(m, "Save Viewport Snap&shot…", window.act_snapshot)
    add(m, "Loa&d Snapshot + Play Video…\t F8", window.act_load_snapshot)
    # Maya-style imagePlane parented to the render camera (app/image_plane.py §6.19)
    add(m, "Load Image &Plane…", window.act_load_image_plane)
    m.addSeparator()
    # self-sustaining read-only viewer: scenes + sub-scenes + GLB data inline
    add(m, "Export &HTML Viewer…", window.act_export_html,
        shortcut="Ctrl+Shift+H")
    m.addSeparator()
    # Runtime player switch (2026-12-26, §6.22): absent on a --game/deploy
    # viewer boot, where the shell is a permanent viewer; survives the
    # game-mode menu pruning (KEEP_FILE) so F6/menu can switch back out.
    if not getattr(window, "game_boot", False):
        toggles["game_mode"] = add(m, "&Game Mode\t F6", window.act_game_mode,
                                   checkable=True)
    add(m, "E&xit", window.close, shortcut="Ctrl+Q")

    # ---- Edit ------------------------------------------------------------------
    m = bar.addMenu("&Edit")
    # undo/redo ride Ctrl chords through Qt (window.keyPressEvent forwards
    # Ctrl-combos to super()), so they live here, not in app/keymap.py.
    toggles["undo"] = add(m, "&Undo", window.act_undo, shortcut="Ctrl+Z")
    toggles["redo"] = add(m, "&Redo", window.act_redo, shortcut="Ctrl+Shift+Z")
    m.addSeparator()
    add(m, "&Add Topic…", window.act_add_topic, shortcut="Ctrl+T")
    add(m, "&Duplicate\t d", window.act_duplicate, shortcut="Ctrl+D")
    add(m, "&Delete\t Del", window.act_delete)
    # Ctrl+K rides the QAction shortcut (bare keys stay with app/keymap.py):
    # locked topics/GLB/splats/zones skip viewport ray-picking but stay
    # selectable + re-unlockable from the outliner row (Functions.md §6.23).
    # Lambda (not a window method): window.py sits at its 500-line debt cap,
    # and the visibility keymap handler already uses this exact glue shape.
    add(m, "&Lock Selected\t Ctrl+K", lambda: window.set_status(
        window.viewport.toggle_locked()), shortcut="Ctrl+K")
    add(m, "&Frame Selection\t f", window.act_frame, shortcut="Ctrl+F")
    # deprecated 2026-12-23: the old size-blind settle fly stays reachable from
    # the menu as a legacy route (no bare key — 'f' frames now, viewport_frame.py)
    add(m, "Focus Selection (legacy)", window.act_focus)
    # spread the map + de-overlap bounding boxes: video-time sibling/tour order,
    # or scene order kept (pure de-overlap) — §6.15
    add(m, "Re-Arrange &Map\t by video time",
        lambda: window.act_rearrange(True), shortcut="Ctrl+R")
    add(m, "Re-Arrange Map\t scene order",
        lambda: window.act_rearrange(False), shortcut="Ctrl+Shift+R")
    # spring-layout knob popup for the two items above (app/relayout_tuning.py)
    add(m, "Re-Arrange Map &Tuning…", window.act_relayout_tuning)
    # imagePlane manager: opacity / visibility / remove (app/image_plane_ui.py §6.19)
    add(m, "&Image Plane…", window.act_image_plane)
    # scene trigger rules manager + live zone preview (app/trigger_ui.py §6.20)
    add(m, "Scene &Triggers…", window.act_triggers)
    m.addSeparator()
    add(m, "Edit &Text\t t", window.act_text)
    add(m, "Topic &Color\t c", window.act_color)
    add(m, "Asset &Tone…\t b", window.act_tone)   # GLB/splat sliders (app/tone_popup.py)
    add(m, "&Notes · Tags · Documents…\t k", window.act_meta)
    m.addSeparator()
    add(m, "&Attach Images…\t i", window.act_attach_images,
        shortcut="Ctrl+Shift+I")
    add(m, "Sub-&Scene (open/create)\t o", window.act_subscene,
        shortcut="Ctrl+Shift+O")
    add(m, "&Jump to Video Point\t v", window.act_jump_video,
        shortcut="Ctrl+Shift+B")

    # ---- Camera: render-camera state, persisted with the scene -----------------
    # (2026-12-26: the clipping dialog moved here from Edit and Black Fog from
    # View; near/far/focal + the whole fog shape save into scene.json's additive
    # camera_view record — app/window_camera.py owns the handlers.)
    m = bar.addMenu("&Camera")
    # live frustum near/far/focal sliders for the render camera (app/clipping.py)
    add(m, "Camera &Clipping Planes…", window.act_clipping)
    m.addSeparator()
    toggles["fog"] = add(m, "Black &Fog", window.act_fog, checkable=True,
                         shortcut="Ctrl+B", checked=vp.fog_enabled)
    # fog shaping: colour / density / falloff / opacity / distance window
    add(m, "Fog &Settings…", window.act_fog_settings)

    # ---- Snapshots: post-capture fade editing (app/snapshot_edit.py) ----------
    m = bar.addMenu("&Snapshots")
    # Popup to change the video-overlay fade-in / fade-out embedded in a
    # snapshot PNG (and optionally remembered for future F9 captures).
    add(m, "&Edit…", window.act_snapshot_edit)

    # ---- Transform: gizmo modes + the new size shortcuts (D25) ---------------

    m = bar.addMenu("&Transform")
    add(m, "&Translate Gizmo\t w", lambda: window._gizmo("translate"))
    add(m, "&Rotate Gizmo\t e", lambda: window._gizmo("rotate"))
    add(m, "&Scale Gizmo Mode\t r", lambda: window._gizmo("scale"))
    # Bare q became "pure selection" (2026-12-19); the web app's local/world
    # toggle rides on as a Ctrl chord (bare keys stay with app/keymap.py).
    toggles["pure_select"] = add(m, "Pure &Select (hide gizmo)\t q",
                                 window.act_pure_select, checkable=True,
                                 checked=vp.pure_select)
    add(m, "Toggle Local/World Space\t Ctrl+Shift+Q", window.act_gizmo_space,
        shortcut="Ctrl+Shift+Q")
    m.addSeparator()
    add(m, "Gizmo &Bigger\t +", lambda: window.act_gizmo_size(True),
        shortcut="Ctrl++")
    add(m, "Gizmo &Smaller\t -", lambda: window.act_gizmo_size(False),
        shortcut="Ctrl+-")
    add(m, "Gizmo Size &Reset", window.act_gizmo_size_reset, shortcut="Ctrl+0")

    # ---- View: the transferred blue FAB-rail functions -------------------------
    m = bar.addMenu("&View")
    add(m, "Camera &Home", window.act_home, shortcut="Ctrl+H")
    toggles["fullscreen"] = add(m, "&Fullscreen Viewport\tF12",
                                window.act_toggle_fullscreen, checkable=True,
                                shortcut="F12", checked=window.isFullScreen())
    m.addSeparator()
    toggles["link_helpers"] = add(m, "Show Link &Helpers", window.act_link_helpers,
                                  checkable=True, shortcut="Ctrl+L",
                                  checked=vp.show_link_helpers)
    toggles["select_mode"] = add(m, "&Select / Edit Mode\t s", window.act_select_mode,
                                 checkable=True, shortcut="Ctrl+E",
                                 checked=vp.select_mode)
    toggles["screen_pan"] = add(m, "&Screen-Space Panning", window.act_screen_pan,
                                checkable=True, shortcut="Ctrl+Shift+S",
                                checked=vp.camera.screen_space_panning)
    # lifts the spec dolly clamp 100..800 -> 5..20000 (render/camera.py);
    # no Ctrl chord: kept menu-only so it never races the bare/ctrl keymap.
    toggles["free_zoom"] = add(m, "&Free Zoom", window.act_free_zoom,
                               checkable=True,
                               checked=vp.camera.free_zoom)
    toggles["shadow"] = add(m, "Shadow Toggle (&SAO)", window.act_shadow_toggle,
                            checkable=True, shortcut="Ctrl+A",
                            checked=vp.sao_enabled)
    # Black Fog moved to the Camera menu (2026-12-26) together with the fog
    # shaping controls; toggles["fog"] is registered there.
    # Splat raster cost dial (F2/F4): fixed sub-pixel gates + adaptive modes
    # that steer the gate toward a drawn-splat budget. An exclusive
    # QActionGroup keeps the ticks honest on click, so no window-side sync.
    from mindmap.app.viewport_splat_lod import (SPLAT_DETAIL_ITEMS,
                                                SPLAT_LOD_CAP_ITEMS,
                                                SPLAT_LOD_CAP_NONE)
    m.addSeparator()
    det = m.addMenu("Splat &Detail")
    group = QActionGroup(window)
    detail = {}
    for mode, label in SPLAT_DETAIL_ITEMS:
        act = add(det, label,
                  lambda _=False, mm=mode: (
                      vp.set_splat_detail(mm),
                      window.set_status(f"splat detail: {mm} "
                                        f"(gate {vp.splat_min_px:.2f} px)")),
                  checkable=True, checked=vp.splat_detail_mode == mode)
        group.addAction(act)
        detail[mode] = act
    toggles["splat_detail"] = detail
    # Finest-level cap: selecting Lk means nothing finer than Lk is loaded, so
    # adaptive chunk loading transitions between the coarsest fallback (the
    # lowest LOD) and the selected highest detail Lk. L6 = coarsest only.
    cur_cap = (SPLAT_LOD_CAP_NONE if vp.splat_lod_max_level is None
               else str(vp.splat_lod_max_level))
    lod_m = m.addMenu("Max Splat &LOD")
    cap_group = QActionGroup(window)
    lod_cap = {}
    for value, label in SPLAT_LOD_CAP_ITEMS:
        act = add(lod_m, label,
                  lambda _=False, vv=value: (
                      vp.set_splat_lod_cap(vv),
                      window.set_status(
                          "splat max LOD: "
                          + ("no cap (all levels)" if vp.splat_lod_max_level is None
                             else f"finest loaded L{vp.splat_lod_max_level}"))),
                  checkable=True, checked=cur_cap == value)
        cap_group.addAction(act)
        lod_cap[value] = act
    toggles["splat_lod_cap"] = lod_cap
    add(m, "Image &Gallery…", window.act_gallery, shortcut="Ctrl+Shift+G")
    # Dockable panels (app/docks.py): each dock's own toggle-view action keeps
    # its checkmark in sync whichever way visibility changed (menu, header
    # button, window X).
    sep = False
    for attr, text, sc in (("outliner", "Scene &Outliner", "Ctrl+G"),
                           ("attr_editor", "&Attribute Editor", "Ctrl+M")):
        dock = getattr(window, attr, None)
        if dock is None:
            continue
        if not sep:
            m.addSeparator()
            sep = True
        act = dock.toggleViewAction()
        act.setText(text)
        act.setShortcut(QKeySequence(sc))
        m.addAction(act)

    # ---- Help -------------------------------------------------------------------
    m = bar.addMenu("&Help")
    add(m, "Mouse && Shortcuts…", window.show_controls_help)
    from mindmap.app.theme_editor import ThemeEditorDialog
    add(m, "Theme Editor…",
        lambda: ThemeEditorDialog(window).exec())
    add(m, "Reload Theme (config)", window.act_reload_theme)
    return toggles


def sync_splat_lod_cap(window, cap) -> None:
    """Tick the View ▸ Max Splat LOD radio to match a cap set outside the menu
    (the ``--lod`` boot flag): None/0 = *No cap* (cap 0 restricts nothing),
    1..6 = that level. QActionGroup never sees this click, so block signals."""
    from mindmap.app.viewport_splat_lod import SPLAT_LOD_CAP_NONE
    acts = (getattr(window, "menu_actions", None) or {}).get("splat_lod_cap") or {}
    key = SPLAT_LOD_CAP_NONE if not cap else str(int(cap))
    for value, act in acts.items():
        act.blockSignals(True)
        act.setChecked(value == key)
        act.blockSignals(False)


def show_controls_dialog(parent) -> None:
    """Help sheet — a scrollable QTextBrowser dialog, not a QMessageBox:
    the keymap list is tall, and at big ui.font_px it must overflow INSIDE
    the window (app/fit.py never re-hosts Qt self-layout boxes)."""
    from PySide6.QtWidgets import QDialog, QTextBrowser, QVBoxLayout
    from PySide6.QtGui import QGuiApplication
    box = QDialog(parent)
    box.setObjectName("controlsDialog")
    box.setWindowTitle("MindMap — mouse & keyboard")
    lay = QVBoxLayout(box)
    view = QTextBrowser(box)
    view.setOpenExternalLinks(False)
    view.setText("<h3>Mouse</h3><p>Left-drag pans, <b>middle-drag pans up/down</b>, "
                 "right-drag orbits, wheel zooms, double-click flies.</p>"
                 "<h3>Undo / Redo</h3><p><b>Ctrl+Z</b> / <b>Ctrl+Shift+Z</b> — every "
                 "scene edit (moves, rotations, scales, deletes, text, colours, "
                 "links, imports) is one step.</p>"
                 "<h3>Keyboard</h3>" + controls_html())
    lay.addWidget(view)
    screen = (parent.screen() if parent is not None else None) \
        or QGuiApplication.primaryScreen()
    avail = screen.availableGeometry()
    box.resize(min(760, avail.width() - 80), min(640, avail.height() - 80))
    box.exec()
