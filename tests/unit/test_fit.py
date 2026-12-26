"""Screen-fit guard tests (app/fit.py) — big fonts must overflow INSIDE the
screen: tall dialogs get an internal scrollbar, panels/overlays clamp, and
menus/docks/main windows stay untouched."""

from __future__ import annotations

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest
from PySide6.QtCore import QRect
from PySide6.QtWidgets import QLabel, QPushButton, QScrollArea, QVBoxLayout


@pytest.fixture(scope="module")
def qapp():
    from PySide6.QtWidgets import QApplication
    return QApplication.instance() or QApplication([])


@pytest.fixture(autouse=True)
def _default_theme(qapp):
    from mindmap.app import theme
    from mindmap.app.theme import UiSpec
    theme.apply(None, UiSpec())
    yield
    theme.apply(None, UiSpec())


def _tall_dialog(rows=14, h=200):
    from PySide6.QtWidgets import QDialog
    dlg = QDialog()
    lay = QVBoxLayout(dlg)
    for i in range(rows):
        lab = QLabel(f"row {i}")
        lab.setFixedHeight(h)
        lay.addWidget(lab)
    ok = QPushButton("OK")
    ok.setObjectName("okProbe")
    lay.addWidget(ok)
    dlg.adjustSize()
    return dlg


def test_tall_dialog_wraps_into_a_scrollarea(qapp):
    from mindmap.app import fit
    dlg = _tall_dialog()
    avail = QRect(0, 0, 800, 400)
    assert dlg.sizeHint().height() > avail.height()
    assert fit.fit_to_screen(dlg, avail) is True
    assert dlg.height() <= avail.height()
    assert len(dlg.findChildren(QScrollArea)) == 1
    # the whole original content survives the wrap and stays reachable
    assert dlg.findChild(QPushButton, "okProbe") is not None
    assert dlg.findChildren(QLabel)


def test_wrap_is_idempotent(qapp):
    from mindmap.app import fit
    dlg = _tall_dialog()
    avail = QRect(0, 0, 800, 400)
    fit.fit_to_screen(dlg, avail)
    fit.fit_to_screen(dlg, avail)             # second show must not double-wrap
    assert len(dlg.findChildren(QScrollArea)) == 1


def test_small_dialog_is_left_alone(qapp):
    from mindmap.app import fit
    dlg = _tall_dialog(rows=2, h=40)
    avail = QRect(0, 0, 1600, 1200)
    assert fit.fit_to_screen(dlg, avail) is False
    assert not dlg.findChildren(QScrollArea)


def test_show_event_filter_fits_real_dialogs(qapp):
    """theme.apply installs the filter; showing a taller-than-screen dialog
    must land inside the available rect without any call-site cooperation."""
    from mindmap.app import fit, theme
    dlg = _tall_dialog(rows=20, h=300)        # ~6000px tall
    avail = fit.available_rect(dlg)
    assert dlg.sizeHint().height() > avail.height()
    dlg.show()
    qapp.processEvents()
    assert dlg.height() <= avail.height() + 2
    assert len(dlg.findChildren(QScrollArea)) == 1
    dlg.close()


def test_menus_are_not_wrapped(qapp):
    from PySide6.QtWidgets import QMenu
    menu = QMenu()
    for i in range(40):
        menu.addAction(f"action {i}")
    menu.show()
    qapp.processEvents()
    assert not menu.findChildren(QScrollArea)
    menu.close()


def test_progress_overlay_scales_and_clamps(qapp):
    from PySide6.QtWidgets import QWidget
    from mindmap.app import theme
    from mindmap.app.loading import ProgressOverlay
    from mindmap.app.theme import UiSpec
    host = QWidget()
    host.resize(800, 600)
    ov = ProgressOverlay(host)
    theme.apply(None, UiSpec(font_px=26))
    ov.begin("x")
    assert ov.width() == 496 and ov.height() <= 600 - 24
    ov.set_rows([{"name": f"file{i}.glb", "status": "loading", "frac": 0.4,
                  "kind": "glb"} for i in range(8)])
    assert ov.height() <= 600 - 24            # row list can't push it offscreen
    theme.apply(None, UiSpec(font_px=48))
    ov.begin("y")
    assert ov.width() <= 800 - 24 and ov.height() <= 600 - 24
    theme.apply(None, UiSpec())
    ov.begin("z")
    assert (ov.width(), ov.height()) == (248, 252)   # design base intact


def test_clamp_only_windows_resize_without_wrap(qapp):
    """_fitClamp (gallery-style windows that manage their own chrome): size
    clamp only, never a layout re-host."""
    from PySide6.QtWidgets import QWidget
    from mindmap.app import fit
    w = QWidget()
    w.setProperty("_fitClamp", True)
    w.resize(2000, 2000)
    QLabel("content", w)
    avail = QRect(0, 0, 640, 480)
    assert fit.fit_to_screen(w, avail, wrap=False) is True
    assert w.width() <= 640 and w.height() <= 480
    assert not w.findChildren(QScrollArea)


def test_sheet_pins_scroller_backgrounds(qapp):
    """Guard the transparent-pitfall fix: both scroll wrappers must declare
    palette backgrounds (never ``transparent``) for area, viewport and body."""
    from mindmap.app import theme, theme_qss
    from mindmap.app.theme import UiSpec, build_palette
    pal = build_palette(UiSpec(mode="dark"))
    sheet = theme_qss.build(pal)
    for needle in ("#headerScroll", "#headerBar", "QScrollArea#dialogScroll",
                   "QWidget#dialogScrollBody"):
        assert needle in sheet, needle
    seg = sheet[sheet.index("#headerScroll"):sheet.index("#header QPushButton")]
    assert "transparent" not in seg
    seg = sheet[sheet.index("#dialogScroll"):sheet.index("#dialogScroll") + 300]
    assert f"background: {pal.bg}" in seg


def test_dialog_scroll_body_named(qapp):
    """scroll_wrap must name its content widget — an anonymous QWidget is
    what fell back to the native fill (the triggers-dialog half of the bug)."""
    from PySide6.QtWidgets import QDialog
    from mindmap.app import fit
    dlg = QDialog()
    from PySide6.QtWidgets import QVBoxLayout
    QVBoxLayout(dlg).addWidget(QLabel("x"))
    assert fit.scroll_wrap(dlg) is True
    from PySide6.QtCore import QObject
    body = [w for w in dlg.findChildren(QObject)
            if w.objectName() == "dialogScrollBody"]
    assert body, "dialogScrollBody not found"


def test_message_box_fitted_without_rehosting(qapp):
    """Qt's self-layout boxes can't be re-hosted (their custom layouts drop
    the moved items — the box rendered EMPTY). fit() caps the tall label and
    size/move-clamps instead: buttons reachable, no scroll area injected."""
    from PySide6.QtWidgets import QMessageBox
    from mindmap.app import theme
    from mindmap.app.theme import UiSpec
    theme.apply(None, UiSpec(font_px=40))
    try:
        box = QMessageBox()
        box.setStandardButtons(QMessageBox.Ok)
        box.setText("<h3>Sheet</h3>" + "<p>line</p>" * 120)
        box.show()
        qapp.processEvents()
        qapp.processEvents()                    # the deferred clamp tick
        avail = box.screen().availableGeometry()
        assert box.height() <= avail.height() and box.width() <= avail.width()
        assert not box.findChildren(QScrollArea)          # never re-hosted
        assert not box.property("_fitScrolled")
        assert box.button(QMessageBox.Ok) is not None     # controls alive
        box.close()
    finally:
        theme.apply(None, UiSpec())


def test_window_minimum_survives_huge_font(qapp):
    """The LG-TV report (2026-12-26): at big ui.font_px the header strip and
    the outliner+attribute docks stacked the window's MINIMUM width past the
    screen (`Unable to set geometry 2485x1013 … minimum size: 1988x320`).
    Header overflow-scrolls and dock footers clip, so the shell must stay
    under a normal display width even with both docks open at the 48px cap."""
    from mindmap.app import theme
    from mindmap.app.theme import UiSpec
    from mindmap.app.window import MainWindow
    from PySide6.QtWidgets import QScrollArea
    theme.apply(None, UiSpec(font_px=48))
    win = MainWindow(boot_scene=False)
    try:
        assert win.findChild(QScrollArea, "headerScroll") is not None
        win.outliner.show()
        win.attr_editor.show()
        qapp.processEvents()
        mh = win.minimumSizeHint()
        assert mh.width() <= 1400, f"window minimum {mh.width()}px still screen-wide"
        # header buttons stay reachable inside the strip (toolbar overflow)
        bar = win.findChild(QScrollArea, "headerScroll").widget()
        from PySide6.QtWidgets import QPushButton
        assert len(bar.findChildren(QPushButton)) == 12        # 3 pills + 9 actions
    finally:
        theme.apply(None, UiSpec())
        win.deleteLater()


def test_scroll_wrappers_paint_the_theme(qapp):
    """The light-banner / light-triggers report (2026-12-26): QSS
    ``background: transparent`` counts as NO background, so the header
    scroller and the fit-wrap body fell back to the native #efefef fill. Both
    must paint a palette colour instead — verified on real pixels."""
    from mindmap.app import theme
    from mindmap.app.theme import UiSpec
    from mindmap.app.window import MainWindow
    from PySide6.QtWidgets import QScrollArea
    native_count = 0
    for mode in ("dark", "light"):
        theme.apply(None, UiSpec(mode=mode, font_px=48))
        win = MainWindow(boot_scene=False)
        try:
            win.outliner.show()
            win.attr_editor.show()
            qapp.processEvents()
            samples = _fill_samples(win.header.grab().toImage())
            bad = sum(1 for c in samples if c == "#efefef")
            assert bad == 0, f"{mode} header: {bad} native-fill samples"
            dlg = _tall_dialog()
            dlg.setModal(False)
            dlg.show()
            qapp.processEvents()
            qapp.processEvents()
            samples = _fill_samples(dlg.grab().toImage())
            bad = sum(1 for c in samples if c == "#efefef")
            assert bad == 0, f"{mode} wrapped dialog: {bad} native-fill samples"
            dlg.close()
        finally:
            win.deleteLater()
    theme.apply(None, UiSpec())


def _fill_samples(img):
    return (img.pixelColor(x, y).name()
            for y in range(0, img.height(), 3)
            for x in range(0, img.width(), 3))
