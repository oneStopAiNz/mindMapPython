import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
from PySide6.QtWidgets import QApplication  # noqa: E402

app = QApplication([])
from mindmap.app.viewport import Viewport  # noqa: E402

root = Path(__file__).resolve().parents[1]
vp = Viewport()
vp.add_asset_paths([str(root / "assets" / "cemetery_00001.glb")])
vp._asset_pump(10)
print("initial  :", vp.asset_nodes[0]["transform"]["position"][1],
      vp._asset_seat(vp.asset_nodes[0]), vp.asset_nodes[0]["center"][1])
for cycle in range(3):
    saved = json.dumps(vp.save_state())
    vp = Viewport()
    vp.load_state(json.loads(saved))
    vp._asset_pump(10)
    n = vp.asset_nodes[0]
    print(f"cycle {cycle + 1}: transform_y={n['transform']['position'][1]:.6f} "
          f"seat={vp._asset_seat(n):.6f} center_y={n['center'][1]:.6f} "
          f"fillers={sum(len(c['cubes']) for c in vp.fillers)}")
