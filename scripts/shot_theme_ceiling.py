"""Offscreen render at the 48px font ceiling: panels + dialog must scale."""
import os, sys
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
from PySide6.QtWidgets import QApplication
app = QApplication(sys.argv[:1])
from mindmap.app import theme
from mindmap.app.theme import UiSpec
from mindmap.app.window import MainWindow
from mindmap.app.dialogs import AddTopicDialog

out = os.path.join("tmp", "theme_shots")
os.makedirs(out, exist_ok=True)
for px in (48, 26):
    theme.apply(app, UiSpec(mode="dark", accent="#2f7bff", font_px=px))
    win = MainWindow(boot_scene=False)
    win.resize(1600, 900)
    win.show()
    win.outliner.show()
    win.color_panel.move(*win.panel_open("color"))
    app.processEvents()
    win.grab().save(os.path.join(out, f"ceiling_shell_{px}.png"))
    dlg = AddTopicDialog(win)
    dlg.show()
    app.processEvents()
    dlg.grab().save(os.path.join(out, f"ceiling_dialog_{px}.png"))
    win.deleteLater(); dlg.deleteLater()
print("ok", out)
