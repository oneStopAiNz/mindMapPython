"""QSS builders for the app-wide theme (pure string generation from Palette).

One stylesheet, assembled by ``build()`` in section order; every section is
also exposed as its own function so the surface manifest (app/ui_surfaces.py)
can name exactly which rules theme it — and so tests can assert on one section
without parsing the whole sheet.

Electron-style rules of the house:
  * rounded 6px controls, generous padding, hairline borders;
  * flat chrome (menubar/header/status) with soft accent washes on hover,
    solid accent on selection;
  * overlay scrollbars: thin rounded thumbs, zero-width buttons;
  * dialogs/menus float on the ``elevated`` colour with a real border;
  * font sizes are written at a 13px design base and rescaled by Palette.px,
    so ``ui.font_px`` grows the whole UI proportionally.

Qt QSS gotchas baked into these sheets (do not "clean up"):
  * NO ``QTreeView::branch`` rule anywhere — styling the branch sub-control
    makes Qt paint every expand-arrow cell as a solid box (outliner report,
    §2); the native arrows sit on the dark base fine.
  * comments must be ``/* */`` (C-style); ``#`` lines silently corrupt.
  * a property Qt cannot style (e.g. combo arrow glyph) is left to the base
    style on purpose so the arrow keeps rendering.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:                                   # annotations only (no cycle)
    from mindmap.app.theme import Palette


# ------------------------------------------------------------ base controls
def base_qss(pal: Palette) -> str:
    """Generic-widget layer: everything in the manifest that carries no
    object name (all dialogs, menus, message boxes, combos, spins…) is fully
    themed by this section alone."""
    p = pal.px
    return f"""
/* ============ window chrome ============ */
QMainWindow, QDialog, QMessageBox, QInputDialog, QDockWidget {{
    background: {pal.bg}; color: {pal.text};
}}
QWidget#root {{ background: {pal.bg}; }}
QToolTip {{
    background: {pal.tooltip_bg}; color: {pal.text};
    border: 1px solid {pal.accent}; border-radius: {p(4)}px;
    padding: {p(5)}px {p(8)}px;
}}

/* ============ menu bar ============ */
QMenuBar {{
    background: {pal.surface}; color: {pal.text};
    border-bottom: 1px solid {pal.border}; padding: 0 {p(4)}px;
    font-size: {p(13)}px;
}}
QMenuBar::item {{ background: transparent; padding: {p(6)}px {p(11)}px;
    border-radius: {p(5)}px; margin: {p(2)}px 1px; }}
QMenuBar::item:selected {{ background: {pal.hover}; color: {pal.accent_ink}; }}
QMenuBar::item:pressed {{ background: {pal.accent}; color: {pal.on_accent}; }}
QMenuBar::item:disabled {{ color: {pal.disabled}; }}

/* ============ menus ============ */
QMenu {{
    background: {pal.elevated}; color: {pal.text};
    border: 1px solid {pal.border_strong}; border-radius: {p(8)}px;
    padding: {p(5)}px;
}}
QMenu::item {{ padding: {p(5)}px {p(26)}px {p(5)}px {p(22)}px;
    border-radius: {p(5)}px; }}
QMenu::item:selected {{ background: {pal.accent}; color: {pal.on_accent}; }}
QMenu::item:disabled {{ color: {pal.disabled}; }}
QMenu::separator {{ height: 1px; background: {pal.border};
    margin: {p(5)}px {p(8)}px; }}
QMenu::icon {{ padding-left: {p(4)}px; }}

QStatusBar {{
    background: {pal.surface}; color: {pal.text_muted};
    border-top: 1px solid {pal.border};
    font-size: {p(12)}px;
}}
QStatusBar::item {{ border: none; }}

/* Labels must be explicit: QSS color on a QDialog/QMainWindow parent does
   NOT cascade to unstyled child QLabels — they keep the base style's dark
   ink and vanish on the dark theme (the "all my labels are dark" report).
   Scoped id/class rules below (and in the panel sections) still out-rank it. */
QLabel {{ color: {pal.text}; background: transparent; }}

/* ============ buttons ============ */
QPushButton {{
    background: {pal.bg_alt}; color: {pal.text};
    border: 1px solid {pal.border_strong}; border-radius: {p(6)}px;
    padding: {p(6)}px {p(14)}px; font-size: {p(13)}px;
}}
QPushButton:hover {{ background: {pal.hover}; border-color: {pal.accent};
    color: {pal.accent_ink}; }}
QPushButton:pressed {{ background: {pal.accent_pressed};
    border-color: {pal.accent_pressed}; color: {pal.on_accent}; }}
QPushButton:checked {{ background: {pal.accent};
    border-color: {pal.accent}; color: {pal.on_accent}; }}
QPushButton:disabled {{ color: {pal.disabled}; background: {pal.card};
    border-color: {pal.border}; }}
QPushButton:focus {{ border: 1px solid {pal.accent}; outline: none; }}
/* primary row inside overlay panels (Apply) */
QPushButton#apply, QPushButton#apply_text {{
    background: {pal.accent}; color: {pal.on_accent};
    border: 1px solid {pal.accent}; font-weight: 600;
}}
QPushButton#apply:hover, QPushButton#apply_text:hover {{
    background: {pal.accent_hover}; border-color: {pal.accent_hover}; }}
QPushButton#apply:pressed, QPushButton#apply_text:pressed {{
    background: {pal.accent_pressed}; }}
QPushButton#cancel {{ background: transparent; color: {pal.text_muted};
    border: 1px solid {pal.border_strong}; }}
QPushButton#cancel:hover {{ color: {pal.text}; border-color: {pal.accent}; }}

/* ============ text inputs ============ */
QLineEdit, QPlainTextEdit, QTextEdit, QAbstractSpinBox {{
    background: {pal.input_bg}; color: {pal.text};
    border: 1px solid {pal.border_strong}; border-radius: {p(6)}px;
    padding: {p(4)}px {p(8)}px;
    selection-background-color: {pal.accent};
    selection-color: {pal.on_accent};
}}
QLineEdit:focus, QPlainTextEdit:focus, QTextEdit:focus,
QAbstractSpinBox:focus {{ border: 1px solid {pal.accent}; }}
QLineEdit:disabled, QPlainTextEdit:disabled, QAbstractSpinBox:disabled {{
    color: {pal.disabled}; background: {pal.card}; }}
QAbstractSpinBox::up-button, QAbstractSpinBox::down-button {{
    width: {p(16)}px; background: {pal.surface}; border: none;
    border-radius: {p(3)}px; }}
QAbstractSpinBox::up-button:hover,
QAbstractSpinBox::down-button:hover {{ background: {pal.accent}; }}
QAbstractSpinBox::up-arrow {{
    width: 0; height: 0; border-left: {p(4)}px solid transparent;
    border-right: {p(4)}px solid transparent;
    border-bottom: {p(5)}px solid {pal.text_muted}; }}
QAbstractSpinBox::down-arrow {{
    width: 0; height: 0; border-left: {p(4)}px solid transparent;
    border-right: {p(4)}px solid transparent;
    border-top: {p(5)}px solid {pal.text_muted}; }}

QComboBox {{
    background: {pal.input_bg}; color: {pal.text};
    border: 1px solid {pal.border_strong}; border-radius: {p(6)}px;
    padding: {p(4)}px {p(8)}px; min-height: {p(16)}px;
}}
QComboBox:hover {{ border-color: {pal.accent}; }}
QComboBox::drop-down {{ border: none; width: {p(22)}px; }}
QComboBox QAbstractItemView {{
    background: {pal.elevated}; color: {pal.text};
    border: 1px solid {pal.border_strong}; border-radius: {p(6)}px;
    selection-background-color: {pal.accent};
    selection-color: {pal.on_accent}; outline: none; padding: {p(4)}px;
}}

/* ============ item views ============ */
QTreeView, QListView, QColumnView, QTableView {{
    background: {pal.input_bg}; color: {pal.text};
    border: 1px solid {pal.border}; border-radius: {p(6)}px;
    alternate-background-color: {pal.card};
    selection-background-color: {pal.selection};
    selection-color: {pal.selection_text};
    outline: none;
}}
QTreeView::item, QListView::item {{
    padding: {p(3)}px {p(6)}px; border-radius: {p(4)}px; }}
QTreeView::item:hover, QListView::item:hover {{ background: {pal.hover}; }}
QHeaderView {{ background: transparent; border: none; }}
QHeaderView::section {{
    background: {pal.title_row}; color: {pal.text_muted};
    font-size: {p(11)}px; font-weight: 600; padding: {p(3)}px {p(6)}px;
    border: none; border-bottom: 1px solid {pal.border};
}}

/* ============ sliders / check / radio ============ */
QSlider::groove:horizontal {{
    height: {p(6)}px; background: {pal.input_bg};
    border: 1px solid {pal.border}; border-radius: {p(3)}px; }}
QSlider::sub-page:horizontal {{
    background: {pal.accent}; border-radius: {p(3)}px; }}
QSlider::handle:horizontal {{
    width: {p(16)}px; height: {p(16)}px; margin: {p(-6)}px 0;
    border-radius: {p(8)}px; background: {pal.text_muted}; }}
QSlider::handle:horizontal:hover, QSlider::handle:horizontal:pressed {{
    background: {pal.accent}; }}
QSlider::groove:vertical {{
    width: {p(6)}px; background: {pal.input_bg};
    border: 1px solid {pal.border}; border-radius: {p(3)}px; }}
QSlider::handle:vertical {{
    width: {p(16)}px; height: {p(16)}px; margin: 0 {p(-6)}px;
    border-radius: {p(8)}px; background: {pal.text_muted}; }}
QSlider::handle:vertical:hover {{ background: {pal.accent}; }}
QCheckBox, QRadioButton {{ background: transparent; color: {pal.text};
    spacing: {p(7)}px; padding: 1px 0; }}
QCheckBox::indicator, QRadioButton::indicator {{
    width: {p(15)}px; height: {p(15)}px;
    background: {pal.input_bg}; border: 1px solid {pal.border_strong}; }}
QCheckBox::indicator {{ border-radius: {p(4)}px; }}
QRadioButton::indicator {{ border-radius: {p(8)}px; }}
QCheckBox::indicator:hover, QRadioButton::indicator:hover {{
    border-color: {pal.accent}; }}
QCheckBox::indicator:checked, QRadioButton::indicator:checked {{
    background: {pal.accent}; border-color: {pal.accent}; }}
QCheckBox::indicator:disabled, QRadioButton::indicator:disabled {{
    background: {pal.card}; border-color: {pal.border}; }}

/* ============ group boxes / tabs / splitter ============ */
QGroupBox {{
    border: 1px solid {pal.border}; border-radius: {p(8)}px;
    margin-top: {p(10)}px; padding: {p(8)}px;
    background: {pal.card}; color: {pal.text_muted};
    font-weight: 600; font-size: {p(11)}px;
}}
QGroupBox::title {{ subcontrol-origin: margin; left: {p(10)}px;
    padding: 0 {p(4)}px; }}
QTabWidget::pane {{ border: 1px solid {pal.border}; border-radius: {p(6)}px;
    background: {pal.bg}; }}
QTabBar::tab {{ background: transparent; color: {pal.text_muted};
    padding: {p(6)}px {p(14)}px; border-radius: {p(5)}px; }}
QTabBar::tab:selected {{ background: {pal.accent}; color: {pal.on_accent}; }}
QTabBar::tab:hover:!selected {{ background: {pal.hover}; }}
QSplitter::handle {{ background: {pal.border}; }}
QSplitter::handle:hover {{ background: {pal.accent}; }}
QMainWindow::separator {{ background: {pal.bg}; width: 3px; height: 3px; }}
QMainWindow::separator:hover {{ background: {pal.accent_soft}; }}
QProgressBar {{
    background: {pal.input_bg}; border: 1px solid {pal.border};
    border-radius: {p(4)}px; text-align: center; color: {pal.text};
    height: {p(14)}px; font-size: {p(11)}px;
}}
QProgressBar::chunk {{ background: {pal.accent}; border-radius: {p(3)}px; }}
QScrollArea {{ background: transparent; border: none; }}
/* the screen-fit wrapper (app/fit.py): explicit dialog-coloured background
   (``transparent`` would leave the viewport on the native #efefef fill —
   the light-banner bug all over again), so wrapped content sits on the same
   canvas the dialog had before; only the scrollbar shows */
QScrollArea#dialogScroll, QScrollArea#dialogScroll > QWidget,
QWidget#dialogScrollBody {{
    background: {pal.bg}; border: none;
}}

/* ============ dock frames ============ */
QDockWidget {{
    background: {pal.bg}; color: {pal.text_muted}; font-weight: 600;
}}
QDockWidget::title {{
    background: {pal.title_row}; padding: {p(6)}px {p(10)}px;
    border-bottom: 1px solid {pal.border};
}}

/* ============ overlay scrollbars (every scroll widget) ============ */
QScrollBar:vertical {{
    background: transparent; width: {p(11)}px; margin: {p(2)}px; }}
QScrollBar::handle:vertical {{
    background: {pal.thumb}; border-radius: {p(4)}px;
    min-height: {p(28)}px; }}
QScrollBar::handle:vertical:hover {{ background: {pal.thumb_hover}; }}
QScrollBar:horizontal {{
    background: transparent; height: {p(11)}px; margin: {p(2)}px; }}
QScrollBar::handle:horizontal {{
    background: {pal.thumb}; border-radius: {p(4)}px;
    min-width: {p(28)}px; }}
QScrollBar::handle:horizontal:hover {{ background: {pal.thumb_hover}; }}
QScrollBar::add-line, QScrollBar::sub-line {{ width: 0; height: 0; }}
QScrollBar::add-page, QScrollBar::sub-page {{ background: transparent; }}

/* ============ shared label roles ============ */
QLabel#formHint {{ color: {pal.text_dim}; font-size: {p(12)}px; }}
"""


# ------------------------------------------------------------- header strip
def header_qss(pal: Palette) -> str:
    """The quick-action strip: flat toolbar buttons with soft accent washes
    (VS-Code/Electron titlebar-button feel instead of the old flat text)."""
    p = pal.px
    return f"""
/* ============ header strip (MainWindow#header) ============ */
#header {{ background: {pal.surface}; }}
/* the overflow scroller (app/header.py): QSS ``transparent`` counts as "no
   background" and lets the viewport fall back to the native #efefef fill
   (the light-banner report) — pin the strip colour EXPLICITLY instead, as
   the attr editor's proven pattern does */
#headerScroll, #headerScroll > QWidget, #headerBar {{
    background: {pal.surface}; border: none;
}}
#header QPushButton {{
    background: transparent; color: {pal.text}; border: 1px solid transparent;
    border-radius: {p(6)}px; padding: {p(7)}px {p(13)}px; margin: {p(2)}px 2px;
    font-weight: 600; font-size: {p(12)}px; letter-spacing: 0.6px;
}}
#header QPushButton:hover {{
    background: {pal.accent_soft}; border-color: {pal.accent};
    color: {pal.accent_ink}; }}
#header QPushButton:pressed {{
    background: {pal.accent}; color: {pal.on_accent};
    border-color: {pal.accent}; }}
"""


def nav_qss(pal: Palette) -> str:
    """Scene Back / Home / Forward pills (app/scenenav.py), accent-tinted."""
    p = pal.px
    soft = pal.accent_soft
    return f"""
/* ============ scene-nav pills (#header scoped, out-ranks header buttons) ============ */
#header QPushButton#navBack, #header QPushButton#navFwd,
#header QPushButton#navHome {{
    background: {soft}; color: {pal.accent_ink};
    border: 1px solid {pal.accent}; border-radius: {p(14)}px;
    padding: {p(4)}px {p(14)}px; margin: 0 {p(4)}px 0 {p(18)}px;
    font-size: {p(12)}px; font-weight: 600; letter-spacing: 0.6px;
}}
#header QPushButton#navFwd, #header QPushButton#navHome {{
    margin-left: {p(4)}px; }}
#header QPushButton#navHome {{ padding: {p(3)}px {p(13)}px;
    font-size: {p(15)}px; }}
#header QPushButton#navBack:hover, #header QPushButton#navFwd:hover,
#header QPushButton#navHome:hover {{
    background: {pal.accent}; color: {pal.on_accent};
    border-color: {pal.accent_hover}; }}
#header QPushButton#navBack:pressed, #header QPushButton#navFwd:pressed,
#header QPushButton#navHome:pressed {{ background: {pal.accent_pressed}; }}
#header QPushButton:disabled {{
    background: transparent; color: {pal.disabled};
    border-color: {pal.border}; }}
"""


# ------------------------------------------------------- sliding panels
def panels_qss(pal: Palette) -> str:
    """ColorPanel / TextPanel / TonePanel: the floating overlay cards that
    slide in over the viewport (object names set in dialogs.py / tone_popup).
    Buttons inside them keep the manifest rule: #apply/#cancel base roles."""
    p = pal.px
    names = "#colorPanel, #textPanel, #tonePanel"
    return f"""
/* ============ sliding overlay panels ============ */
{names} {{
    background: {pal.panel_bg}; color: {pal.text};
    border: 1px solid {pal.panel_border}; border-radius: {p(10)}px;
    padding: {p(4)}px;
}}
{names} QLabel {{ color: {pal.text}; font-size: {p(12)}px; }}
{names} QPlainTextEdit {{ background: {pal.input_bg};
    border: 1px solid {pal.border_strong}; border-radius: {p(6)}px; }}
{names} QPushButton {{ background: {pal.bg_alt}; color: {pal.text};
    border: 1px solid {pal.border_strong}; border-radius: {p(6)}px;
    padding: {p(6)}px {p(14)}px; }}
{names} QPushButton:hover {{ background: {pal.hover};
    border-color: {pal.accent}; color: {pal.accent_ink}; }}
{names} QPushButton#apply, {names} QPushButton#apply_text {{
    background: {pal.accent}; border-color: {pal.accent};
    color: {pal.on_accent}; }}
{names} QPushButton#cancel {{ background: transparent; }}
"""


def swatch_qss(color: str) -> str:
    """Own-widget sheet for a live colour-swatch button: sizing + rim, and
    the fill = the chosen colour (this is the ONE per-widget style that stays
    inline on purpose — it tracks scene data, not the theme)."""
    return (f"min-width:150px;min-height:34px;border:1px solid "
            f"rgba(128,128,128,200);background:{color};")


# The dock/gallery surface sections moved to theme_qss_surfaces.py
# (2026-12-26, 500-line gate); they are re-exported below so every
# existing `theme_qss.<name>_qss` import keeps working.
from mindmap.app.theme_qss_surfaces import (      # noqa: E402 — re-export
    attr_editor_qss, gallery_qss, outliner_qss,
)


# ---------------------------------------------------------------- assembly
def build(pal: Palette) -> str:
    """The single application-wide stylesheet. Section order = override order:
    generic base first, then the object-name-scoped surfaces (header beats
    base QPushButton, nav beats header, …)."""
    return "".join((
        base_qss(pal),
        header_qss(pal),
        nav_qss(pal),
        panels_qss(pal),
        outliner_qss(pal),
        attr_editor_qss(pal),
        gallery_qss(pal),
    ))
