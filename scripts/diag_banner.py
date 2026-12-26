"""Reproduce the light-banner report: pixel-sample the header strip and the
Scene Triggers dialog interior in both modes."""
import os, sys
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
from PySide6.QtWidgets import QApplication
app = QApplication(sys.argv[:1])
from mindmap.app import theme
from mindmap.app.theme import UiSpec

out = os.path.join("tmp", "theme_shots")
os.makedirs(out, exist_ok=True)

def probe(label, pm, pts):
    img = pm.toImage()
    pts = [(x, y) for x, y in pts if 0 <= x < img.width() and 0 <= y < img.height()]
    vals = [img.pixelColor(x, y).name() for x, y in pts]
    print(label, vals)

for mode in ("dark", "light"):
    theme.apply(app, UiSpec(mode=mode, font_px=14))
    from mindmap.app.window import MainWindow
    win = MainWindow(boot_scene=False)
    win.resize(1280, 760)
    win.show()
    app.processEvents()
    g = win.grab()
    g.save(os.path.join(out, f"banner_{mode}.png"))
    probe(f"{mode} header strip", g, [(640, 55), (200, 55), (1000, 55)])
    probe(f"{mode} window bg",    g, [(640, 400)])
    # Trigger dialog
    from mindmap.app.trigger_ui import TriggerDialog
    dlg = TriggerDialog(win)
    dlg.show()
    app.processEvents()
    d = dlg.grab()
    d.save(os.path.join(out, f"triggers_{mode}.png"))
    probe(f"{mode} triggers body", d, [(20, 20), (d.width()//2, d.height()//2),
                                       (d.width()-30, d.height()//2)])
    # histogram: any leftover native viewport fill (#efefef-ish)?
    img = d.toImage()
    from collections import Counter
    c = Counter(img.pixelColor(x, y).name()
                for y in range(0, img.height(), 7)
                for x in range(0, img.width(), 7))
    light = [k for k in c if k in ("#efefef", "#f0f0f0", "#f4f4f4")]
    print(f"{mode} triggers top colors:", c.most_common(4),
          "native-fill px:", sum(c[k] for k in light))
    print(f"{mode} triggers wrapped:", bool(dlg.property('_fitScrolled')),
          "size", dlg.width(), "x", dlg.height())
    dlg.deleteLater(); win.deleteLater()
