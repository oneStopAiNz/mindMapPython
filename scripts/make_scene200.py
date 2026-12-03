"""Generate a 200-asset-node scene from the 4 sample GLBs (dedup showcase)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from mindmap.io.scene_json import decode_scene, encode_scene  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
files = sorted(str(p) for p in (ROOT / "assets").glob("*.glb"))
boot = decode_scene(json.loads((ROOT / "tests/compat/corpus/scene_boot.json")
                               .read_text(encoding="utf-8")))

PER_ROW, SPACING, Z0 = 20, 160.0, 250.0
assets = []
for i in range(200):
    r, c = divmod(i, PER_ROW)
    assets.append({
        "file": files[i % len(files)].replace("\\", "/"),
        "name": f"{Path(files[i % len(files)]).stem}_{i}",
        "transform": {"position": [(c - 9.5) * SPACING, 0.0, Z0 + r * SPACING],
                      "rotation": [0.0, 0.0, 0.0], "scale": 100.0},
        "visible": True, "cullable": True,
    })
boot["assets"] = assets
out = ROOT / "tmp" / "scene200.json"
out.write_text(json.dumps(encode_scene(boot), indent=4), encoding="utf-8")
print("wrote", out, "assets:", len(assets), "unique files:", len(set(a['file'] for a in assets)))
