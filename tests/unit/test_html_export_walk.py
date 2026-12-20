"""HTML export of WALK mode + the splat-pivot gesture (Ctrl+click / Ctrl+dbl).

The viewer ships a 1:1 JS port of app/walk.py (mm-walk.js) and of
app/viewport_splat_pick.py's per-Gaussian ray scan (mm-splat.js). Like the
rest of the viewer these are data/JS contracts pinned headlessly; behaviour
in WebGL was verified live (browser) at ship time.
"""

from __future__ import annotations

import base64
import gzip
import json
import struct
from pathlib import Path

import pytest

from mindmap.htmlexport import export_document_html, boot_document
from mindmap.htmlexport import export_scene_html
from mindmap.io.scene_json import encode_scene

STATIC = Path(__file__).resolve().parents[2] / "src/mindmap/htmlexport/static"


def _js(name: str) -> str:
    return (STATIC / name).read_text(encoding="utf-8")


def test_walk_module_ports_app_constants():
    """mm-walk.js must carry app/walk.py's exact tuning numbers."""
    js = _js("mm-walk.js")
    for token in ("WALK_PIVOT = 4.0", "LOOK_SENS = 0.0042",
                  "SPEED_DEFAULT = 150.0", "SPEED_MIN = 10.0",
                  "SPEED_MAX = 1200.0", "SPRINT_FACTOR = 3.0",
                  "WORLD_LIMIT = 20000.0", "MOVE_TAU = 0.15",
                  "LOOK_TAU = 0.08", "GLIDE_MIN = 0.5",
                  "WALK_TO_MIN_ARRIVE = 3.0", "WALK_TO_COAST = 1.25",
                  "WALK_TO_STANDOFF = 12.0", "WALK_TO_RISE = 8.0",
                  "MM.walk", "walkTo", "face(", "speedStep",
                  "moved externally"):
        assert token in js, f"walk port lost {token!r}"
    keys = _js("mm-walk.js")
    for mv in ("'fwd'", "'back'", "'left'", "'right'", "'up'", "'down'",
               "'run'"):
        assert mv in keys


def test_splat_pick_module_ports_app_constants():
    """mm-splat.js mirrors viewport_splat_pick.py's scan + face-normal math."""
    js = _js("mm-splat.js")
    for token in ("PICK_SIGMA = 2.0", "PICK_PX_TOL = 4.0",
                  "SPLAT_PICK_ALPHA = 0.25", "PICK_TOPK = 6",
                  "PICK_BAND_FRAC = 0.06", "PICK_BAND_PX = 8.0",
                  "SPLAT_NEAR = 0.05", "pickSplat", "rayHits",
                  "faceNormal", "shapeBits", "bboxMin",
                  "0.5 * srt[2]", "0.6 * srt[2]"):
        assert token in js, f"splat pick port lost {token!r}"


def test_viewer_glue_wires_walk_and_gesture():
    js = _js("mm-viewer.js")
    for token in ("new MM.walk.WalkController", "pivotSplatAt",
                  "splatPivotGesture", "approachNormal", "lookLock",
                  "requestPointerLock", "movementX", "walk.step(",
                  "WALK_TO_RISE", "onKeyUp"):
        assert token in js, f"viewer glue lost {token!r}"
    # '/' toggles; Esc exits walk BEFORE the scene-history branch
    assert js.index("this.walk.toggle()") < js.index("'Backspace'")
    assert "MM.pick = { ray, pick, selCenter, selTopCenter, slabSpan" \
        in _js("mm-pick.js")


def test_export_ships_walk_modules_and_help_lines(tmp_path, monkeypatch):
    """The single file is self-sustaining: walk code + the help card lines
    ride in every export."""
    monkeypatch.setenv("MINDMAP_IMAGES_DIR", str(tmp_path / "noimg"))
    out = tmp_path / "boot.html"
    export_document_html(out, boot_document())
    text = out.read_text(encoding="utf-8")
    assert "MM.walk = {" in text and "walk mode ON" in text
    assert "walk mode — WASD" in text        # help card (pack.py head)
    assert "Ctrl+double-click" in text


def _write_flat_ply(path: Path):
    """4 splats of DISC shape (thin z axis) on the z=0 plane: the flat-facet
    gate in faceNormal must find a usable normal for these."""
    props = (["x", "y", "z"] + [f"f_dc_{i}" for i in range(3)]
             + [f"f_rest_{i}" for i in range(45)] + ["opacity"]
             + ["scale_0", "scale_1", "scale_2"]
             + ["rot_0", "rot_1", "rot_2", "rot_3"])
    hdr = ("ply\nformat binary_little_endian 1.0\nelement vertex 4\n"
           + "".join(f"property float {p}\n" for p in props)
           + "end_header\n")
    import math
    q = [math.sqrt(0.5), 0.0, 0.0, math.sqrt(0.5)]     # 90° about x
    with open(path, "wb") as fh:
        fh.write(hdr.encode("ascii"))
        for i in range(4):
            row = ([i * 4.0, 0.0, 0.0, 0.2, 0.2, 0.2]
                   + [0.01] * 45
                   + [6.0,                                   # opacity -> a~1
                      math.log(2.0), math.log(2.0), math.log(0.02),
                      q[0], q[1], q[2], q[3]])
            fh.write(struct.pack("<" + "f" * len(row), *row))
    return path


def test_splat_payload_meta_carries_hard_bbox(tmp_path, monkeypatch):
    """_ensure_splat ships bboxMin/bboxMax so the viewer's pivot pick culls
    the HARD box (robust node box would drop clickable halo splats)."""
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("MINDMAP_IMAGES_DIR", str(tmp_path / "noimg"))
    ply = _write_flat_ply(tmp_path / "flat.ply")
    doc = encode_scene({
        "camera": {"position": [0, 20, -100], "rotation": [0, 0, 0]},
        "target": [0, 0, 0], "topics": [], "links": [], "fillers": [],
        "assets": [{"file": str(ply).replace("\\", "/"), "kind": "splat",
                    "name": "Flat",
                    "transform": {"position": [0, 0, 0], "rotation": [0, 0, 0],
                                  "scale": [1, 1, 1]}}],
    })
    root = tmp_path / "root.json"
    root.write_text(json.dumps(doc), encoding="utf-8")
    out = tmp_path / "root.html"
    export_scene_html(out, root)
    text = out.read_text(encoding="utf-8")
    m = text.split('<script id="mm-meta" type="text/plain">', 1)[1]
    meta = json.loads(gzip.decompress(base64.b64decode(
        m.split("</script>", 1)[0])))
    payload = next(iter(meta["payloads"].values()))
    assert payload["kind"] == "splat"
    assert len(payload["bboxMin"]) == 3 and len(payload["bboxMax"]) == 3
    lo, hi = payload["bboxMin"], payload["bboxMax"]
    # the 4-point fixture is flat on two axes: box must at least be valid
    assert all(h >= l for l, h in zip(lo, hi))
    assert any(h > l for l, h in zip(lo, hi))
    from mindmap.assets.splat import load_payload as load_splat
    pl = load_splat(ply)
    assert lo == pytest.approx([float(v) for v in pl["bbox_min"]], abs=1e-3)
    assert hi == pytest.approx([float(v) for v in pl["bbox_max"]], abs=1e-3)
