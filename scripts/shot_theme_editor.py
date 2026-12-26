"""Offscreen render of the Theme Editor dialog in both modes."""
import os, sys
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
from PySide6.QtWidgets import QApplication
app = QApplication(sys.argv[:1])
from mindmap.app import theme
from mindmap.app.theme import UiSpec
from mindmap.app.theme_editor import ThemeEditorDialog

out = os.path.join("tmp", "theme_shots")
os.makedirs(out, exist_ok=True)
for mode, accent in (("dark", "#2f7bff"), ("light", "#e8590c")):
    theme.apply(app, UiSpec(mode=mode, accent=accent))
    dlg = ThemeEditorDialog()
    dlg.show()
    app.processEvents()
    dlg.grab().save(os.path.join(out, f"editor_{mode}.png"))
    # and the mid-edit state: switch to the other mode from inside the dialog
    (dlg.dark_btn if mode == "light" else dlg.light_btn).setChecked(True)
    dlg.size.setValue(20)
    app.processEvents()
    dlg.grab().save(os.path.join(out, f"editor_{mode}_flipped.png"))
    dlg.close()
print("wrote", out)
