"""QSS sections for the two dockable panels and the gallery window.

Split out of ``theme_qss.py`` (2026-12-26, 500-line gate) — the surface half
of the app-wide sheet: everything keyed by object name rather than widget
class. ``theme_qss`` re-exports these builders, so ``theme_qss.outliner_qss``
etc. stay the single import surface, and ``build()`` emits them in order.

Qt QSS gotchas preserved here (do not "clean up"): see theme_qss module
docstring — no `::branch` rule anywhere (white expand-arrow cells), `/* */`
comments only, and the `QWidget#attrBody` rule is load-bearing (native-white
scroll-content report, §2).
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:                                   # annotations only (no cycle)
    from mindmap.app.theme import Palette


# ------------------------------------------------------------- outliner
def outliner_qss(pal: "Palette") -> str:
    """Scene Outliner dock (object names #outlinerDock/#outlinerPanel/
    #outlineTree/#outlineFoot). Deliberately NO ``::branch`` rule — unstyled,
    the native arrows sit on the panel base fine."""
    p = pal.px
    return f"""
/* ============ scene outliner dock ============ */
QDockWidget#outlinerDock {{ color: {pal.text_muted}; font-weight: 600; }}
QDockWidget#outlinerDock::title {{
    background: {pal.title_row}; padding: {p(5)}px {p(10)}px;
    border-bottom: 1px solid {pal.border}; }}
QDockWidget#outlinerDock::close-button:hover,
QDockWidget#outlinerDock::float-button:hover {{
    background: {pal.accent}; border-radius: {p(3)}px; }}
#outlinerPanel, #outlinerPanel QWidget {{ background: {pal.panel_base}; }}
QTreeView#outlineTree {{
    background: {pal.panel_base}; color: {pal.text};
    border: none; outline: none; font-size: {p(13)}px;
    padding: {p(4)}px {p(6)}px;
    selection-background-color: {pal.selection};
    selection-color: {pal.selection_text};
}}
QTreeView#outlineTree::item {{ border-radius: {p(4)}px; }}
QTreeView#outlineTree::item:hover {{ background: {pal.hover}; }}
QTreeView#outlineTree::item:selected {{ background: {pal.selection};
    color: {pal.selection_text}; }}
QTreeView#outlineTree QHeaderView {{ background: {pal.panel_base};
    border: none; }}
QTreeView#outlineTree QHeaderView::section {{
    background: {pal.title_row}; color: {pal.text_muted};
    font-size: {p(11)}px; font-weight: 600; padding: {p(3)}px {p(6)}px;
    border: none; border-bottom: 1px solid {pal.border}; }}
QTreeView#outlineTree::item:alternate {{ background: {pal.card}; }}
QLabel#outlineFoot {{ color: {pal.text_dim}; font-size: {p(11)}px;
    padding: {p(3)}px {p(10)}px {p(5)}px {p(10)}px; }}
"""


# --------------------------------------------------------- attribute editor
def attr_editor_qss(pal: "Palette") -> str:
    """Attribute Editor dock (#attrEditorDock/#attrPanel/#attrScroll/
    #attrBody/#attrGroup). The scroll CONTENT widget must be styled
    explicitly (QWidget#attrBody) or Qt paints it native (the white-panel
    report, §2) — keep that rule even if it looks redundant."""
    p = pal.px
    return f"""
/* ============ attribute editor dock ============ */
QDockWidget#attrEditorDock {{ color: {pal.text_muted}; font-weight: 600; }}
QDockWidget#attrEditorDock::title {{
    background: {pal.title_row}; padding: {p(5)}px {p(10)}px;
    border-bottom: 1px solid {pal.border}; }}
QDockWidget#attrEditorDock::close-button:hover,
QDockWidget#attrEditorDock::float-button:hover {{
    background: {pal.accent}; border-radius: {p(3)}px; }}
#attrPanel {{ background: {pal.panel_base}; }}
QScrollArea#attrScroll {{ background: {pal.panel_base}; border: none; }}
QScrollArea#attrScroll > QWidget {{ background: {pal.panel_base}; }}
QWidget#attrBody {{ background: {pal.panel_base}; }}
QLabel#attrName {{ color: {pal.text}; font-size: {p(14)}px;
    font-weight: 600; padding: {p(8)}px {p(10)}px 0 {p(10)}px; }}
QLabel#attrKind {{ color: {pal.text_dim}; font-size: {p(11)}px;
    padding: {p(8)}px {p(10)}px 0 {p(4)}px; }}
QGroupBox#attrGroup {{ color: {pal.text_muted}; font-weight: 600;
    font-size: {p(11)}px; border: 1px solid {pal.border};
    border-radius: {p(6)}px; margin-top: {p(10)}px;
    padding: {p(8)}px {p(8)}px {p(6)}px {p(8)}px;
    background: {pal.card}; }}
QGroupBox#attrGroup::title {{ subcontrol-origin: margin; left: {p(8)}px;
    padding: 0 {p(4)}px; background: {pal.panel_base}; }}
QGroupBox#attrGroup QLabel {{ color: {pal.text_muted};
    font-size: {p(12)}px; }}
#attrPanel QAbstractSpinBox {{ background: {pal.input_bg};
    color: {pal.text}; border: 1px solid {pal.border};
    border-radius: {p(4)}px; padding: {p(2)}px {p(4)}px;
    selection-background-color: {pal.selection};
    selection-color: {pal.selection_text}; }}
#attrPanel QAbstractSpinBox:focus {{ border: 1px solid {pal.accent}; }}
#attrPanel QAbstractSpinBox:disabled {{ color: {pal.disabled};
    background: {pal.panel_base}; }}
#attrPanel QAbstractSpinBox::up-button,
#attrPanel QAbstractSpinBox::down-button {{
    width: {p(16)}px; background: {pal.surface}; border: none; }}
#attrPanel QAbstractSpinBox::up-button:hover,
#attrPanel QAbstractSpinBox::down-button:hover {{
    background: {pal.accent}; }}
QLabel#attrFoot {{ color: {pal.text_dim}; font-size: {p(11)}px;
    padding: {p(3)}px {p(10)}px {p(5)}px {p(10)}px; }}
"""


# ---------------------------------------------------------------- gallery
def gallery_qss(pal: "Palette") -> str:
    """Image Gallery top-level window — scoped under #galleryRoot so its
    loose QLabel/QPushButton roles never leak into the shell."""
    p = pal.px
    return f"""
/* ============ image gallery window ============ */
QWidget#galleryRoot {{ background: {pal.bg}; }}
#galleryRoot QLabel {{ color: {pal.text_muted}; font-size: {p(13)}px; }}
#galleryRoot QPushButton {{ background: {pal.bg_alt}; color: {pal.text};
    border: 1px solid {pal.border_strong}; padding: {p(5)}px {p(10)}px;
    border-radius: {p(6)}px; }}
#galleryRoot QPushButton:hover {{ background: {pal.accent};
    border-color: {pal.accent}; color: {pal.on_accent}; }}
#galleryRoot QPushButton:disabled {{ color: {pal.disabled};
    background: {pal.card}; border-color: {pal.border}; }}
#galleryRoot QPushButton:checked {{ background: {pal.accent};
    border-color: {pal.accent_hover}; color: {pal.on_accent}; }}
#galleryRoot QLineEdit {{ background: {pal.input_bg}; color: {pal.text};
    border: 1px solid {pal.border_strong}; padding: {p(4)}px {p(8)}px;
    border-radius: {p(6)}px; }}
#galleryRoot QListWidget {{ background: {pal.input_bg};
    color: {pal.text_muted}; border: 1px solid {pal.border}; }}
#galleryRoot QListWidget::item {{ border-radius: {p(4)}px; }}
#galleryRoot QListWidget#tagPanel::item {{ padding: {p(3)}px {p(6)}px; }}
#galleryRoot QListWidget::item:selected {{ background: {pal.selection};
    color: {pal.selection_text}; }}
#galleryRoot QComboBox {{ background: {pal.input_bg}; color: {pal.text};
    border: 1px solid {pal.border_strong}; padding: {p(3)}px {p(6)}px;
    border-radius: {p(6)}px; }}
#galleryRoot QLabel#caption {{ color: {pal.accent_ink};
    padding: {p(2)}px {p(8)}px; }}
#galleryRoot QLabel#hint {{ color: {pal.text_dim}; }}
"""
