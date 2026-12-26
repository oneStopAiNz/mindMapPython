"""UI surface manifest — every pop-up, dialog, dock and chrome widget, one list.

Purpose (2026-12-26): the app themes itself with ONE application-wide
stylesheet (``app/theme.py`` -> ``app/theme_qss.py``). This module is the
contract that list stays complete:

  * ``SURFACES`` enumerates every user-perceivable Qt surface by class and
    names the stylesheet section(s) from ``theme_qss`` that paint it.
  * ``tests/unit/test_theme_manifest.py`` fails if a module-level
    QDialog/QDockWidget subclass appears in ``mindmap.app`` without an entry
    here — a new dialog can no longer silently miss the theme.
  * ``theme_qss.build()`` emits every section listed in ``SECTIONS`` in order,
    so "themed by: global" genuinely means the running stylesheet.

Screen overflow (2026-12-26, big-font report): every dialog-shaped entry here
is additionally run through ``app/fit.py`` at Show time — tall content wraps
into a transparent internal scrollbar (clamped to the display) instead of
growing past the screen; ``_fitClamp`` windows (gallery) only size-clamp.

kind values:
  dialog      modal QDialog (exec)
  modeless    non-modal dialog kept alive by MainWindow
  panel       sliding overlay card over the viewport (child of Viewport)
  dock        QDockWidget: docked or floated, same sheet either way
  window      standalone top-level window
  overlay     custom-painted widget (reads theme.current() at paint time)
  chrome      persistent shell parts (menu bar, header, status bar, menus)
"""

from __future__ import annotations

# (id, label, kind, module, class, themed by theme_qss section(s))
SURFACES = (
    # ---- shell chrome ---------------------------------------------------------
    ("menubar", "Native menu bar", "chrome",
     "mindmap.app.menubar", "QMenuBar/QMenu (Qt-owned)", "base"),
    ("header", "Header quick-action strip", "chrome",
     "mindmap.app.header", "#header #headerScroll + QPushButtons", "header"),
    ("nav_pills", "Scene Back / Home / Forward pills", "chrome",
     "mindmap.app.scenenav", "#navBack #navFwd #navHome", "nav"),
    ("statusbar", "Status bar", "chrome",
     "mindmap.app.window", "QStatusBar (Qt-owned)", "base"),
    ("context_menus", "Every menu (Help sheet, View toggles)", "chrome",
     "mindmap.app.menubar", "QMenu (Qt-owned)", "base"),

    # ---- dockable widgets (app/docks.py table) ---------------------------------
    ("outliner_dock", "Scene Outliner dock", "dock",
     "mindmap.app.outliner", "OutlinerDock", "outliner (+base)"),
    ("outliner_panel", "Scene Outliner body (tree + footer)", "dock",
     "mindmap.app.outliner", "OutlinePanel", "outliner"),
    ("attr_dock", "Attribute Editor dock", "dock",
     "mindmap.app.attr_editor", "AttributeDock", "attr_editor (+base)"),
    ("attr_panel", "Attribute Editor body (scroll form)", "dock",
     "mindmap.app.attr_editor", "AttributePanel", "attr_editor"),

    # ---- sliding overlay panels over the viewport -----------------------------
    ("color_panel", "Colour popup (c)", "panel",
     "mindmap.app.dialogs", "ColorPanel #colorPanel", "panels (+base)"),
    ("text_panel", "Text label popup (t)", "panel",
     "mindmap.app.dialogs", "TextPanel #textPanel", "panels (+base)"),
    ("tone_panel", "Tone popup (b)", "panel",
     "mindmap.app.tone_popup", "TonePanel #tonePanel", "panels (+base)"),

    # ---- modal dialogs ---------------------------------------------------------
    ("add_topic", "Add Topic dialog", "dialog",
     "mindmap.app.dialogs", "AddTopicDialog", "base (+swatch inline)"),
    ("asset_import", "Per-file asset import prompt", "dialog",
     "mindmap.app.dialogs", "AssetImportDialog", "base"),
    ("attach_images", "Attach images — tag picker", "dialog",
     "mindmap.app.dialogs", "AttachImagesDialog", "base"),
    ("entity_meta", "Notes · Tags · Documents (k)", "dialog",
     "mindmap.app.entity_panel", "EntityMetaDialog", "base"),
    ("trigger_dialog", "Scene Triggers editor", "dialog",
     "mindmap.app.trigger_ui", "TriggerDialog", "base"),
    ("video_import", "Import Video → Mind Map", "dialog",
     "mindmap.app.videoimport", "VideoImportDialog", "base"),
    ("image_plane", "Image Plane manager", "modeless",
     "mindmap.app.image_plane_ui", "ImagePlaneDialog", "base"),
    ("snapshot_fade", "Snapshots ▸ Edit… (fade times)", "dialog",
     "mindmap.app.snapshot_edit", "SnapshotFadeDialog", "base"),
    ("clipping", "Camera Clipping Planes", "modeless",
     "mindmap.app.clipping", "ClippingDialog", "base"),
    ("fog_dialog", "Fog Settings (Camera ▸ Fog Settings…)", "modeless",
     "mindmap.app.fog_dialog", "FogDialog", "base"),
    ("relayout_tuning", "Re-Arrange Map Tuning", "modeless",
     "mindmap.app.relayout_tuning", "RelayoutTuningDialog", "base"),
    ("controls_help", "Help ▸ Mouse && Shortcuts sheet", "dialog",
     "mindmap.app.menubar", "QDialog+QTextBrowser (controlsDialog)", "base (scrolls)"),
    ("theme_editor", "Help ▸ Theme Editor (live ui.* preview + save)", "dialog",
     "mindmap.app.theme_editor", "ThemeEditorDialog", "base (+live restyle)"),

    # ---- standalone windows -----------------------------------------------------
    ("gallery", "Image Gallery window", "window",
     "mindmap.app.gallery", "GalleryWindow #galleryRoot", "gallery (+base)"),
    ("gallery_msgbox", "Gallery delete confirmation", "dialog",
     "mindmap.app.gallery", "QMessageBox.question", "base"),
    ("subscene_input", "Sub-scene name prompt (o)", "dialog",
     "mindmap.app.subscene", "QInputDialog.getText", "base"),
    ("file_dialogs", "Open/Save file dialogs (native OS)", "dialog",
     "mindmap.app.window", "QFileDialog (native)", "OS chrome — exempt"),
    ("color_picker", "Colour picker (swatch clicks)", "dialog",
     "mindmap.app.dialogs", "QColorDialog.getColor", "base (partial)"),

    # ---- custom-painted overlays (read theme.current() when painting) -----------
    ("progress_overlay", "Scene-load progress wheel card", "overlay",
     "mindmap.app.loading", "ProgressOverlay", "palette at paint time"),
    ("lod_osd", "LOD budget OSD (`\\ key, in-scene text)", "overlay",
     "mindmap.app.viewport_lod_osd", "Viewport paint", "GL overlay — exempt"),
    ("video_overlay", "Snapshot replay input layer (F8)", "overlay",
     "mindmap.app.video_overlay", "transparent input rect", "no chrome — exempt"),
    ("game_banner", "GAME MODE header suppression", "chrome",
     "mindmap.app.gamemode", "hides #header (F12-safe)", "inherits header"),
)

#: theme_qss section builders, in stylesheet order (== override priority).
SECTIONS = ("base_qss", "header_qss", "nav_qss", "panels_qss",
            "outliner_qss", "attr_editor_qss", "gallery_qss")

EXEMPT_NOTE = (
    "Native OS pickers (QFileDialog) and GL-scene overlays (LOD OSD, snapshot "
    "replay) deliberately keep their own rendering — they are not Qt-chrome "
    "surfaces; QColorDialog takes the sheet only partially (Qt limitation)."
)


def ids() -> set[str]:
    return {s[0] for s in SURFACES}


def entries() -> list[dict]:
    """Manifest as dicts (docs/tests friendly)."""
    keys = ("id", "label", "kind", "module", "class", "themed_by")
    return [dict(zip(keys, row)) for row in SURFACES]
