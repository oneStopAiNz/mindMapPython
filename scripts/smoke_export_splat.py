"""Smoke: export a scene with the real dragon splat capture -> viewer html."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from mindmap.htmlexport import export_scene_html, stats_report
from mindmap.io.scene_json import encode_scene

repo = Path(__file__).resolve().parents[1]
out_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else repo / "tmp/splatview"
out_dir.mkdir(parents=True, exist_ok=True)

dragon = (repo / "assets" / "splats" / "dragon.ply").resolve()
entries = [
    {"file": str(dragon).replace("\\", "/"), "kind": "splat", "name": "Dragon",
     "transform": {"position": [0, 0, 0], "rotation": [0, 0, 0],
                   "scale": [1400, 1400, 1400]},
     "message": "Splat!", "has_light": True},
    {"file": str(dragon).replace("\\", "/"), "kind": "splat", "name": "Mini",
     "transform": {"position": [700, 0, 200], "rotation": [0, 0, 0],
                   "scale": [500, 500, 500]}},
]
doc = encode_scene({
    "camera": {"position": [0, 250, -500], "rotation": [0, 0, 0]},
    "target": [0, 60, 0],
    "topics": [{"uid": "host", "pos": [0, 400, 0], "rot": [0, 0, 0],
                "scale": [60, 60, 60], "color": [0.2, 0.8, 1.0],
                "message": "Splats export", "light_off": False}],
    "links": [], "fillers": [],
    "assets": entries,
})
scene = out_dir / "scene.json"
scene.write_text(json.dumps(doc, indent=1), encoding="utf-8")
out = out_dir / "viewer.html"
report = export_scene_html(out, scene, log=lambda m: print(m))
print(stats_report(report))
print("binBytes", report["binBytes"], "gz", report.get("binGzBytes"))
