"""Repro user flow: add GLB -> scale -> move -> SAVE -> LOAD, screenshot both."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from PySide6.QtCore import QTimer
from PySide6.QtGui import QSurfaceFormat
from PySide6.QtWidgets import QApplication

fmt = QSurfaceFormat()
fmt.setVersion(3, 3)
fmt.setProfile(QSurfaceFormat.CoreProfile)
QSurfaceFormat.setDefaultFormat(fmt)

app = QApplication([])
from mindmap.app.window import MainWindow  # noqa: E402

root = Path(__file__).resolve().parents[1]
win = MainWindow()
win.show()
vp = win.viewport
stage = {"saved": None}


def step1():
    vp.add_asset_paths([str(root / "assets" / "cemetery_00001.glb")])


def step2():
    vp._asset_pump(budget=50)
    node = vp.asset_nodes[0]
    vp._select_at(("asset", node))
    # simulate gizmo scale (what 'r' drag writes) then a move
    a = vp._sel["adapter"]
    a["scale"] = [250.0, 250.0, 250.0]
    vp._asset_recompute(node)
    a["pos"] = [a["pos"][0] + 120.0, a["pos"][1], a["pos"][2]]
    vp._asset_recompute(node)
    vp.update()
    print(f"BEFORE SAVE: transform_y={node['transform']['position'][1]:.2f} "
          f"seat={vp._asset_seat(node):.2f} bottom={node['center'][1] - node['half'][1]:.2f}")


def step3():
    win.viewport.grab_next(str(root / "tmp" / "flow_before.png"), lambda p, ok: print("shot before:", ok))


def step4():
    stage["saved"] = json.dumps(vp.save_state())


def step5():
    vp.load_state(json.loads(stage["saved"]))
    vp._asset_pump(budget=50)
    node = vp.asset_nodes[0]
    print(f"AFTER LOAD:  transform_y={node['transform']['position'][1]:.2f} "
          f"seat={vp._asset_seat(node):.2f} bottom={node['center'][1] - node['half'][1]:.2f} "
          f"fillers={sum(len(c['cubes']) for c in vp.fillers)}")


def step6():
    win.viewport.grab_next(str(root / "tmp" / "flow_after.png"), lambda p, ok: (print("shot after:", ok), app.quit()))


QTimer.singleShot(600, step1)
QTimer.singleShot(1400, step2)
QTimer.singleShot(2000, step3)
QTimer.singleShot(2600, step4)
QTimer.singleShot(3000, step5)
QTimer.singleShot(3600, step6)
QTimer.singleShot(20000, lambda: (print("TIMEOUT"), app.exit(9)))
app.exec()
