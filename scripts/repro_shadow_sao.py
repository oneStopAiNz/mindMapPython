"""Repro: change topic colors -> SAVE -> LOAD, then test whether SAO still responds.

Captures an SAO on/off pair before and after the load and reports the mean pixel
difference of each pair — a dead toggle shows ~0.0.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from PySide6.QtCore import QTimer
from PySide6.QtGui import QColor, QSurfaceFormat
from PySide6.QtWidgets import QApplication

fmt = QSurfaceFormat()
fmt.setVersion(3, 3)
fmt.setProfile(QSurfaceFormat.CoreProfile)
QSurfaceFormat.setDefaultFormat(fmt)

app = QApplication([])
from mindmap.app.window import MainWindow  # noqa: E402

root = Path(__file__).resolve().parents[1]
out = root / "tmp"
out.mkdir(exist_ok=True)
win = MainWindow()
win.show()
vp = win.viewport
stage = {}


def shot(name):
    vp.grab_next(str(out / name), lambda p, ok: print(f"shot {name}: {ok}"))


def step_boot_on():
    print(f"boot: sao={vp.sao_enabled} menu={win.menu_actions['shadow'].isChecked()}")
    shot("shadow_boot_on.png")


def step_boot_off():
    vp.set_sao(False)
    shot("shadow_boot_off.png")


def step_color():
    vp.set_sao(True)
    win.act_color()
    win.on_color_apply({"light": QColor("#0000ff"), "text": QColor("#ffff00"),
                        "box": QColor("#ff0000")})
    saved = vp.save_state()
    tb = next(x for x in saved["topics"] if x["uid"] == vp.selected_uid)["topicBox"]
    print(f"applied colors -> {tb}")
    stage["saved"] = json.dumps(saved)
    shot("shadow_after_color.png")


def step_load():
    vp.load_state(json.loads(stage["saved"]))
    print(f"after load: sao={vp.sao_enabled} "
          f"menu={win.menu_actions['shadow'].isChecked()} "
          f"rt={getattr(vp, '_rt_size', None)} topics={len(vp.topics)}")
    shot("shadow_loaded_on.png")


def step_text_then_save_load():
    """Same hazard on the text path: set_message used to release buffers inline."""
    vp.set_message(vp.selected_uid, "Edited after load")
    stage["saved2"] = json.dumps(vp.save_state())
    vp.load_state(json.loads(stage["saved2"]))
    shot("shadow_text_on.png")


def step_loaded_off():
    vp.set_sao(False)
    print(f"toggle off -> sao={vp.sao_enabled}")
    shot("shadow_loaded_off.png")


def step_loaded_on_again():
    vp.set_sao(True)
    print(f"toggle back on -> sao={vp.sao_enabled}")
    shot("shadow_loaded_on2.png")


def step_text_off():
    vp.set_sao(False)
    shot("shadow_text_off.png")


def report():
    from PIL import Image
    import numpy as np

    def diff(p, q):
        A = np.asarray(Image.open(p).convert("RGB"), "f4")
        B = np.asarray(Image.open(q).convert("RGB"), "f4")
        return float(np.abs(A - B).mean())

    print(f"BOOT   on-vs-off       = {diff(out / 'shadow_boot_on.png', out / 'shadow_boot_off.png'):.3f}")
    print(f"LOADED on-vs-off       = {diff(out / 'shadow_loaded_on.png', out / 'shadow_loaded_off.png'):.3f}")
    print(f"LOADED off-vs-on-again = {diff(out / 'shadow_loaded_off.png', out / 'shadow_loaded_on2.png'):.3f}")
    print(f"LOADED on-vs-color     = {diff(out / 'shadow_loaded_on.png', out / 'shadow_after_color.png'):.3f}")
    print(f"TEXT   on-vs-off       = {diff(out / 'shadow_text_on.png', out / 'shadow_text_off.png'):.3f}")
    app.quit()


QTimer.singleShot(1600, step_boot_on)
QTimer.singleShot(2300, step_boot_off)
QTimer.singleShot(3000, step_color)
QTimer.singleShot(3800, step_load)
QTimer.singleShot(4400, step_text_then_save_load)
QTimer.singleShot(5000, step_text_off)
QTimer.singleShot(5600, step_loaded_off)
QTimer.singleShot(6400, step_loaded_on_again)
QTimer.singleShot(7200, report)
QTimer.singleShot(25000, lambda: (print("TIMEOUT"), app.exit(9)))
app.exec()
