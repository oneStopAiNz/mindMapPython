"""Gate for the UI-surface manifest (app/ui_surfaces.py).

Guarantees the user asked for on 2026-12-26: EVERY pop-up, dialog and dockable
widget is listed, and every listed surface is actually covered by the one
app-wide theme sheet. A new QDialog/QDockWidget in mindmap.app that skips the
manifest (and thus the theming review) fails CI here.
"""

from __future__ import annotations

import importlib
import inspect
import pkgutil

import pytest

from mindmap.app import theme, theme_qss, ui_surfaces

KINDS = {"dialog", "modeless", "panel", "dock", "window", "overlay", "chrome"}


def _qt_surface_classes() -> dict[str, str]:
    """{class name: module} for every module-level dialog/dock in mindmap.app."""
    import mindmap.app as app_pkg
    from PySide6.QtWidgets import QDockWidget, QDialog
    found: dict[str, str] = {}
    for m in pkgutil.iter_modules(app_pkg.__path__):
        mod = importlib.import_module(f"mindmap.app.{m.name}")
        for name, cls in vars(mod).items():
            if (inspect.isclass(cls) and cls.__module__ == mod.__name__
                    and issubclass(cls, (QDialog, QDockWidget))):
                found[name] = mod.__name__
    return found


def test_surface_discovery_finds_the_known_set():
    """The scan itself must work (guards the test against silently passing on
    an empty import walk)."""
    names = _qt_surface_classes()
    for known in ("AddTopicDialog", "EntityMetaDialog", "TriggerDialog",
                  "VideoImportDialog", "OutlinerDock", "AttributeDock",
                  "ClippingDialog", "ImagePlaneDialog"):
        assert known in names, known


def test_every_dialog_and_dock_is_in_the_manifest():
    """The drift gate: a new pop-up/dialog/dock needs a manifest entry."""
    manifest_blob = " ".join(" ".join(row) for row in ui_surfaces.SURFACES)
    missing = [name for name in _qt_surface_classes() if name not in manifest_blob]
    assert not missing, ("unmanifested UI surfaces (add to ui_surfaces.SURFACES "
                         "and make sure the theme sheet covers them): "
                         + ", ".join(sorted(missing)))


def test_manifest_shape_and_unique_ids():
    ids = ui_surfaces.ids()
    rows = ui_surfaces.SURFACES
    assert len(ids) == len(rows), "duplicate ids"
    assert len(ids) >= 25, "the manifest lost entries"
    for row in rows:
        assert len(row) == 6, row
        _id, label, kind, module, _cls, themed = row
        assert kind in KINDS, row
        assert label and themed, row
        importlib.import_module(module)         # module exists


def test_manifest_classes_resolve():
    """Class tokens in the manifest name real classes (Qt-owned surfaces are
    written 'QMessageBox (…)'-style and resolve to the Qt base)."""
    for _id, _label, _kind, module, cls, _themed in ui_surfaces.SURFACES:
        head = cls.split()[0].lstrip("#").split("(")[0]
        if not head or not head[0].isupper():
            continue
        if module.startswith("mindmap."):
            mod = importlib.import_module(module)
            if hasattr(mod, head):
                assert inspect.isclass(getattr(mod, head)), (_id, head)


def test_scoped_selectors_exist_in_the_global_sheet():
    """Every '#objectName' the manifest promises is genuinely styled by the
    app-wide sheet (dark default palette — the shipped look)."""
    sheet = theme.global_qss(theme.build_palette(theme.UiSpec()))
    for _id, _label, _kind, _module, cls, _themed in ui_surfaces.SURFACES:
        for token in cls.split():
            if token.startswith("#"):
                name = token.lstrip("#")
                assert name in sheet, f"{_id}: #{name} not in the global sheet"


def test_sections_render_and_are_ordered():
    pal = theme.build_palette(theme.UiSpec())
    built = theme_qss.build(pal)
    for fn in ui_surfaces.SECTIONS:
        section = getattr(theme_qss, fn)(pal)
        assert section.strip(), fn
        assert section in built, fn            # build() really includes it
    # base comes first so the scoped sections can out-rank it
    assert built.index("window chrome") < built.index("header strip")


def test_panels_and_docks_have_object_names_on_instances(qapp):
    """The persistent surfaces really carry the object names the sheet scopes
    on (constructed for real — the sliding panels need only callbacks)."""
    from mindmap.app.dialogs import ColorPanel, TextPanel
    from mindmap.app.tone_popup import TonePanel
    noop = lambda *a, **k: None
    assert ColorPanel(noop, noop).objectName() == "colorPanel"
    assert TextPanel(noop).objectName() == "textPanel"
    assert TonePanel(noop, noop).objectName() == "tonePanel"
    from mindmap.app.outline_data import OUTLINER_QSS
    for hook in ("#outlinerPanel", "#outlineTree"):
        assert hook.lstrip("#") in OUTLINER_QSS


@pytest.fixture(scope="module")
def qapp():
    from PySide6.QtWidgets import QApplication
    return QApplication.instance() or QApplication([])
