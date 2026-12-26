"""Offscreen render of themed chrome for visual verification (dark/light)."""
import os, sys
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt

app = QApplication(sys.argv[:1])
from mindmap.app import theme
from mindmap.app.theme import UiSpec
from mindmap.app.window import MainWindow
from mindmap.app.dialogs import AddTopicDialog

out = os.path.join("tmp", "theme_shots")
os.makedirs(out, exist_ok=True)

for mode, accent, fpx in (("dark", "#2f7bff", 13), ("light", "#e8590c", 17)):
    theme.apply(app, UiSpec(mode=mode, accent=accent, font_family="Segoe UI",
                            font_px=fpx))
    win = MainWindow(boot_scene=False)
    win.resize(1100, 620)
    win.show()
    # open the docks (docked here so they render in the grab) and a dialog
    win.outliner.show()
    win.attr_editor.show()
    app.processEvents()
    win.grab().save(os.path.join(out, f"shell_{mode}.png"))
    # floating sliding panel look: slide the colour panel in over the viewport
    win.color_panel.move(33, 66)
    win.color_panel.show()
    app.processEvents()
    win.grab().save(os.path.join(out, f"panel_{mode}.png"))
    dlg = AddTopicDialog(win)
    dlg.show()
    app.processEvents()
    dlg.grab().save(os.path.join(out, f"dialog_{mode}.png"))
    win.deleteLater()
    dlg.deleteLater()
print("wrote", out)
