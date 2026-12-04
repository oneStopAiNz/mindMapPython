"""check_sao_mask — is the ambient-occlusion (shadow) pass still alive?

Renders real frames and reads the post-chain buffers back: the SAO mask must
have variance (std > ~5). A mask that is uniformly 255 means the fullscreen
quad stopped rasterizing — the symptom of GL-object churn outside a current
context (D24): shadows look OFF and SHADOW TOGGLE appears dead.

Flow exercised: boot -> apply per-component topic colors -> SAVE -> LOAD ->
SAO off/on pair. Needs a GL-capable session (opens a window).

    .venv\\Scripts\\python.exe scripts/check_sao_mask.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np
from PySide6.QtCore import QTimer
from PySide6.QtGui import QColor, QSurfaceFormat
from PySide6.QtWidgets import QApplication

fmt = QSurfaceFormat()
fmt.setVersion(3, 3)
fmt.setProfile(QSurfaceFormat.CoreProfile)
QSurfaceFormat.setDefaultFormat(fmt)

app = QApplication([])
from mindmap.app.viewport_postfx import PostFxMixin  # noqa: E402
from mindmap.app.window import MainWindow  # noqa: E402

win = MainWindow()
win.show()
vp = win.viewport
tag = {"now": "boot", "due": False}
results = []
_orig = PostFxMixin._paint_post


def hooked(self, ctx, w, h, proj, qt_fb, t0):
    _orig(self, ctx, w, h, proj, qt_fb, t0)
    if not tag["due"]:
        return
    tag["due"] = False
    m = np.frombuffer(self._sao_tex.read(), np.uint8).reshape(h, w, 4)
    ok = m.std() > 5.0 if self.sao_enabled else True
    results.append((tag["now"], float(m.mean()), float(m.std()), ok))
    print(f"{tag['now']:<18} sao={int(self.sao_enabled)} size={(w, h)} "
          f"mask mean={m.mean():7.2f} std={m.std():6.2f} "
          f"{'OK' if ok else 'DEAD — shadow pass is not rasterizing'}")


PostFxMixin._paint_post = hooked


def measure(label, then):
    tag["now"] = label
    tag["due"] = True
    vp.update()
    QTimer.singleShot(400, then)


def s_boot(_=None):
    measure("boot", s_color)


def s_color(_=None):
    vp.set_sao(True)
    win.act_color()
    win.on_color_apply({"light": QColor("#0000ff"), "text": QColor("#ffff00"),
                        "box": QColor("#ff0000")})
    measure("after color apply", s_save_load)


def s_save_load(_=None):
    scene = json.dumps(vp.save_state())
    vp.load_state(json.loads(scene))
    measure("after save+load", s_off)


def s_off(_=None):
    vp.set_sao(False)
    measure("sao off", s_on)


def s_on(_=None):
    vp.set_sao(True)
    measure("sao on again", s_done)


def s_done(_=None):
    dead = [r[0] for r in results if not r[3]]
    print("PASS — SAO healthy" if not dead else f"FAIL — dead at: {dead}")
    app.exit(0 if not dead else 1)


QTimer.singleShot(1800, s_boot)
QTimer.singleShot(25000, lambda: (print("TIMEOUT"), app.exit(9)))
app.exec()
