import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from mindmap.assets.glb import load_payload  # noqa: E402

root = Path(__file__).resolve().parents[1]
for p in sorted((root / "assets").glob("*.glb")):
    pay = load_payload(str(p))
    part = pay["parts"][0]
    t = part["texture"]
    print(p.name, "| tex:", None if t is None else f"{t['w']}x{t['h']}",
          "| color:", [round(float(v), 2) for v in part["color"][:3]])
