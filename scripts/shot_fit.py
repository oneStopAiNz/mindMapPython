"""Visual proof of the screen-fit guard at the 48px font ceiling:
the (very tall) Help controls dialog must fit the screen and scroll, and
a QMessageBox must clamp without being re-hosted."""
import os, sys
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
from PySide6.QtWidgets import QApplication, QDialog, QMessageBox
app = QApplication(sys.argv[:1])
from mindmap.app import theme, menubar
from mindmap.app.theme import UiSpec
theme.apply(app, UiSpec(mode="dark", accent="#2f7bff", font_px=48))
from mindmap.app.window import MainWindow

out = os.path.join("tmp", "theme_shots")
os.makedirs(out, exist_ok=True)
win = MainWindow(boot_scene=False)
win.resize(1280, 720)
win.show()
app.processEvents()
scr = win.screen().availableGeometry()
print("screen avail:", scr.width(), "x", scr.height())

# real Help sheet dialog, exec() short-circuited so we can grab it
grabbed = {}
from PySide6.QtWidgets import QScrollArea, QDialog
def fake_exec(d):
    d.show()
    app.processEvents()
    app.processEvents()
    grabbed["size"] = (d.width(), d.height())
    grabbed["scroll"] = len(d.findChildren(QScrollArea))
    d.grab().save(os.path.join(out, "fit_controls_48.png"))
    d.accept()
QDialog.exec = fake_exec
menubar.show_controls_dialog(win)
print("controls dialog:", grabbed, "fits:",
      grabbed["size"][1] <= scr.height() and grabbed["size"][0] <= scr.width())

# tall message box: clamped, NOT re-hosted
box = QMessageBox(win)
box.setStandardButtons(QMessageBox.Ok)
box.setText("<h3>Long error</h3>" + "<p>detail line</p>" * 120)
box.show()
app.processEvents()
app.processEvents()
print("msgbox:", box.width(), "x", box.height(), "fits:",
      box.height() <= scr.height(), "rehosted:", bool(box.property("_fitScrolled")))
box.grab().save(os.path.join(out, "fit_msgbox_48.png"))
print("ok", out)
