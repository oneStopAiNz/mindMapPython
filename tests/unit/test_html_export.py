"""HTML viewer export tests — payload shape, sub-scene walk, GLB + splat
baking, CLI.

All headless: no Qt, no GL context. The viewer JS itself is exercised
manually in the browser (WebGL2), so these tests pin the DATA contract the
viewer consumes plus the exporter's parity behaviours (heal, seat, dedupe,
env hooks, single-file self-sustainability).
"""

from __future__ import annotations

import base64
import gzip
import json
import struct
from pathlib import Path

import numpy as np
import pytest

from mindmap.app.bootscene import boot_links, boot_topics
from mindmap.app.main import _env_tune_runtime
from mindmap.app.main import main as cli_main
from mindmap.htmlexport import (boot_document, export_document_html,
                                export_scene_html, stats_report)
from mindmap.io.scene_json import encode_scene


# ----------------------------------------------------------------- helpers
@pytest.fixture(autouse=True)
def _isolated_image_dir(tmp_path, monkeypatch):
    """Never let the repo's real assets/images library leak into tests."""
    monkeypatch.setenv("MINDMAP_IMAGES_DIR", str(tmp_path / "noimg"))


def read_meta(path: Path, bin_path: Path | None = None) -> tuple:
    """Pull (meta, raw_bin) back out of an exported viewer file (single or
    split mode; split passes the sidecar path)."""
    text = path.read_text(encoding="utf-8")
    m = text.split('<script id="mm-meta" type="text/plain">', 1)[1]
    meta_b64 = m.split("</script>", 1)[0]
    meta = json.loads(gzip.decompress(base64.b64decode(meta_b64)))
    if meta["bin"]["src"] == "file":
        raw = gzip.decompress((bin_path or path.with_suffix(".bin")).read_bytes())
    else:
        b = text.split('<script id="mm-bin" type="text/plain">', 1)[1]
        bin_b64 = b.split("</script>", 1)[0]
        raw = gzip.decompress(base64.b64decode(bin_b64))
    return meta, raw


def mini_root(tmp: Path) -> Path:
    """Root scene: 2 topics (one linked to a sub-scene), 1 link, no assets."""
    topics = [
        {"uid": "root", "pos": [0, 70, 0], "rot": [0, 0, 0], "scale": [50, 100, 50],
         "color": [1.0, 0.0, 0.0], "message": "Parent", "light_off": False,
         "subscene": "sub/child.json"},
        {"uid": "kid", "pos": [200, 70, 0], "rot": [0, 0, 0], "scale": [50, 100, 50],
         "color": [0.0, 1.0, 0.0], "message": "Plain", "light_off": True},
    ]
    doc = encode_scene({
        "camera": {"position": [0, 200, -400], "rotation": [0, 0, 0]},
        "target": [0, 0, 0],
        "topics": topics,
        "links": [{"a": "root", "b": "kid"}],
        "fillers": [],
    })
    path = tmp / "root.json"
    path.write_text(json.dumps(doc, indent=4), encoding="utf-8")
    return path


# ----------------------------------------------------------------- boot map
def test_boot_export_is_self_sustaining(tmp_path, monkeypatch):
    monkeypatch.setenv("MINDMAP_IMAGES_DIR", str(tmp_path / "noimg"))
    out = tmp_path / "boot.html"
    report = export_document_html(out, boot_document())
    assert out.exists()
    text = out.read_text(encoding="utf-8")
    assert "http://" not in text and "https://" not in text   # nothing external
    assert 'id="mm-meta"' in text and 'id="mm-bin"' in text
    assert report["scenes"] == 1
    assert report["topics"] == 4
    assert report["fillerCubes"] == 1500
    assert "scene(s)" in stats_report(report)


def test_boot_payload_roundtrip_fields(tmp_path, monkeypatch):
    monkeypatch.setenv("MINDMAP_IMAGES_DIR", str(tmp_path / "noimg"))
    out = tmp_path / "boot.html"
    export_document_html(out, boot_document())
    meta, raw_bin = read_meta(out)
    assert meta["format"] == 1
    assert meta["root"] == "boot.json"
    assert meta["bin"] == {"src": "embed", "len": len(raw_bin)}
    assert meta["style"]["camera"]["fov"] == 60.0
    assert meta["flags"] == {"sao": True, "linkHelpers": True, "screenPan": False}
    scene = meta["scenes"]["boot.json"]
    assert len(scene["topics"]) == 4
    assert len(scene["links"]) == 2
    assert len(scene["fillers"]) == 3
    # every topic has the three resolved component colours + a baked text mesh
    for t in scene["topics"]:
        assert set(t["colors"]) == {"light", "text", "box"}
        assert len(t["model"]) == 16
        assert t["textKey"] in meta["texts"]
    lk = scene["links"][0]
    assert set(["anchor", "curve", "cone", "edges", "pinned"]) <= set(lk)
    # bin refs all fit inside the buffer (4-byte aligned, typed views)
    for ref in (lk["curve"], lk["cone"], lk["edges"]):
        assert ref["o"] % 4 == 0 and ref["o"] + ref["n"] <= len(raw_bin)
    # point lights: both lit topics, capped/ordered like _paint_topic_lights
    assert len(scene["lights"]) == sum(
        1 for t in boot_topics() if not t.get("light_off", False))


# ------------------------------------------------------------- sub-scene walk
def test_export_walks_subscenes_and_seeds_missing(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("MINDMAP_IMAGES_DIR", str(tmp_path / "noimg"))
    root = mini_root(tmp_path)
    (tmp_path / "sub").mkdir()
    child_doc = encode_scene({
        "camera": {"position": [0, 100, -300], "rotation": [0, 0, 0]},
        "target": [0, 0, 0],
        "topics": [{"uid": "c1", "pos": [0, 70, 0], "rot": [0, 0, 0],
                    "scale": [50, 100, 50], "color": [0, 0, 1],
                    "message": "Child", "light_off": True,
                    "subscene": "gone.json"}],   # missing on disk -> seeded
        "links": [], "fillers": [],
    })
    (tmp_path / "sub" / "child.json").write_text(
        json.dumps(child_doc, indent=4), encoding="utf-8")
    out = tmp_path / "root.html"
    report = export_scene_html(out, root)
    meta, _ = read_meta(out)
    assert set(meta["scenes"]) == {"root.json", "sub/child.json",
                                   "sub/gone.json"}
    assert meta["scenes"]["sub/gone.json"]["recreated"] is True
    assert meta["root"] == "root.json"
    assert "sub/gone.json" in report["warnings"]
    # the link became a navigation key, not a path the JS must resolve
    parent = next(t for t in meta["scenes"]["root.json"]["topics"]
                  if t["uid"] == "root")
    assert parent["subKey"] == "sub/child.json"
    child = meta["scenes"]["sub/child.json"]["topics"][0]
    assert child["subKey"] == "sub/gone.json"
    # empty fillers regenerated (D21/D22 parity with the live loader)
    assert sum(len(c["cubes"]) for c in meta["scenes"]["root.json"]["fillers"]) == 1500
    assert report["topics"] == 3      # 2 root + 1 child + 0 in the seeded scene


def test_missing_root_scene_raises():
    with pytest.raises(OSError):
        export_scene_html(Path("nowhere.html"), Path("nope/missing.json"))


# ------------------------------------------------------------------ GLB data
def _make_glb(path: Path, textured: bool):
    import trimesh
    from PIL import Image
    mesh = trimesh.creation.box(extents=(2, 4, 2))
    mat = None
    if textured:
        img = Image.new("RGBA", (8, 8), (10, 200, 30, 255))
        mat = trimesh.visual.material.PBRMaterial(
            baseColorTexture=img, baseColorFactor=(255, 255, 255, 255))
        mesh.visual = trimesh.visual.TextureVisuals(
            uv=np.array([[0, 0], [1, 0], [1, 1], [0, 1]] * len(mesh.faces), "f4"),
            material=mat)
    else:
        mesh.visual.material = trimesh.visual.material.SimpleMaterial(
            main_color=(200, 30, 10, 255))
    mesh.export(str(path), file_type="glb")
    return path


def test_assets_bake_textures_and_dedupe(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("MINDMAP_IMAGES_DIR", str(tmp_path / "noimg"))
    glb = _make_glb(tmp_path / "box.glb", textured=True)
    glb2 = _make_glb(tmp_path / "copy.glb", textured=False)
    entries = [
        {"file": str(glb).replace("\\", "/"), "name": "A",
         "transform": {"position": [0, 0, 0], "rotation": [0, 0, 0],
                       "scale": [100, 100, 100]}, "message": "Alpha",
         "has_light": True, "brightness": 2.0, "subscene": "sub/child.json"},
        {"file": str(glb).replace("\\", "/"), "name": "B",
         "transform": {"position": [300, 0, 0], "rotation": [0, 0, 0],
                       "scale": [50, 50, 50]}},
        {"file": str(glb2).replace("\\", "/"), "name": "C",
         "transform": {"position": [600, 0, 0], "rotation": [0, 0, 0],
                       "scale": [100, 100, 100]}},
    ]
    doc = encode_scene({
        "camera": {"position": [0, 200, -400], "rotation": [0, 0, 0]},
        "target": [0, 0, 0], "topics": [], "links": [], "fillers": [],
        "assets": entries,
    })
    root = tmp_path / "root.json"
    root.write_text(json.dumps(doc, indent=4), encoding="utf-8")
    (tmp_path / "sub").mkdir()
    (tmp_path / "sub" / "child.json").write_text(json.dumps(encode_scene({
        "camera": {"position": [0, 200, -400], "rotation": [0, 0, 0]},
        "target": [0, 0, 0], "topics": [], "links": [], "fillers": [],
    })), encoding="utf-8")

    out = tmp_path / "root.html"
    report = export_scene_html(out, root)
    meta, raw = read_meta(out)
    assert report["assets"] == 3
    assert len(meta["payloads"]) == 2                 # same file referenced twice
    parts = [p for pl in meta["payloads"].values() for p in pl["parts"]]
    assert sum(1 for p in parts if p["tex"]) == 1     # PNG texture baked once
    tex = next(p["tex"] for p in parts if p["tex"])
    assert raw[ref_off(tex):ref_off(tex) + 8].startswith(b"\x89PNG")
    scene = meta["scenes"]["root.json"]
    a = next(x for x in scene["assets"] if x["name"] == "A")
    # box (2,4,2) scaled 100 -> seat lifts min-y (-200) onto the ground
    assert a["effPos"][1] == pytest.approx(200.0, rel=1e-3)
    assert a["half"][1] == pytest.approx(200.0, rel=1e-3)
    assert a["tint"] == pytest.approx([2.0, 2.0, 2.0]) and a["tone"] == [2.0, 1.0, 1.0, 1.0]
    assert a["subKey"] == "sub/child.json"
    assert a["textKey"] in meta["texts"]
    b = next(x for x in scene["assets"] if x["name"] == "B")
    assert b["sha"] == a["sha"]                          # payload dedupe
    assert b["effPos"][1] == pytest.approx(100.0, rel=1e-3)   # scale 50 seat
    c = next(x for x in scene["assets"] if x["name"] == "C")
    assert c["sha"] != a["sha"]
    # Asset point lights: position derives from the world AABB (center +
    # half*0.5 up) — the regression this pins: an entity snapshot taken
    # BEFORE center/half existed parked every asset light at the origin.
    assert a["hasLight"] and not b.get("hasLight")
    lp, ctr, hy = a["lightPos"], a["center"], a["half"][1]
    assert lp == pytest.approx([ctr[0], ctr[1] + hy * 0.5, ctr[2]])
    lit = [l for l in scene["lights"] if l["pos"][1] > 0]
    assert len(scene["lights"]) == 1                    # A only (+ lit topics: none)
    assert scene["lights"][0]["pos"] == pytest.approx(lp)
    # light colour = entity Light component x TOPIC.light_intensity (10)
    assert scene["lights"][0]["col"] == pytest.approx([10.0, 10.0, 10.0])
    # every part carries a usable RGBA colour vector (the exact tint is
    # trimesh-version dependent; the contract is the shape + range)
    for pl in meta["payloads"].values():
        for p in pl["parts"]:
            assert len(p["color"]) == 4 and p["color"][3] == 1.0
            assert all(0.0 <= v <= 1.0 for v in p["color"])


def ref_off(ref: dict) -> int:
    return ref["o"]


# ------------------------------------------------------------- splat data
def _write_tiny_ply(path: Path):
    """Minimal INRIA-layout 3DGS ply: 4 splats, SH degree 3 (45 f_rest),
    centers spanning a 10x20x30 box so the origin-normalization + seating
    arithmetic is checkable by hand."""
    props = (["x", "y", "z"] + [f"f_dc_{i}" for i in range(3)]
             + [f"f_rest_{i}" for i in range(45)] + ["opacity"]
             + ["scale_0", "scale_1", "scale_2"]
             + ["rot_0", "rot_1", "rot_2", "rot_3"])
    centers = [(0, 0, 0), (10, 0, 0), (0, 20, 0), (0, 0, -30)]
    hdr = ("ply\nformat binary_little_endian 1.0\nelement vertex 4\n"
           + "".join(f"property float {p}\n" for p in props)
           + "end_header\n")
    with open(path, "wb") as fh:
        fh.write(hdr.encode("ascii"))
        for (x, y, z) in centers:
            row = ([x, y, z, 0.0, 0.2, -0.1]
                   + [0.01 * i for i in range(45)]
                   + [0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0])
            fh.write(struct.pack("<" + "f" * len(row), *row))
    return path


def _write_tiny_splat32(path: Path):
    """antimatter15 v2: 32 B records pos|scale|rgba|rot (3 splats)."""
    with open(path, "wb") as fh:
        for i in range(3):
            fh.write(struct.pack("<3f3f4s4s", i * 10.0, 0.0, 0.0,
                                 1.0, 1.0, 1.0,
                                 bytes([200, 100, 50, 255]),
                                 bytes([255, 128, 128, 128])))
    return path


def _write_tiny_splat16(path: Path):
    """Legacy 16 B records (odd count so the 32 B sniff cannot match)."""
    with open(path, "wb") as fh:
        for i in range(3):
            fh.write(struct.pack("<3f4s", i * 5.0, 10.0, 0.0,
                                 bytes([10, 200, 30, 255])))
    return path


def _splat_scene(tmp: Path, entries) -> Path:
    doc = encode_scene({
        "camera": {"position": [0, 200, -400], "rotation": [0, 0, 0]},
        "target": [0, 0, 0], "topics": [], "links": [], "fillers": [],
        "assets": entries,
    })
    path = tmp / "root.json"
    path.write_text(json.dumps(doc, indent=4), encoding="utf-8")
    return path


def test_splat_payload_bakes_exact_gpu_bytes(tmp_path, monkeypatch):
    """The export bin must carry the SAME packed texel streams the app's
    SplatGpu uploads (render/splatpack.py), so the viewer uploads verbatim."""
    from mindmap.assets.splat import load_payload as load_splat
    from mindmap.render.splatpack import pack_core, pack_shape, pack_sh

    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("MINDMAP_IMAGES_DIR", str(tmp_path / "noimg"))
    ply = _write_tiny_ply(tmp_path / "cap.ply")
    n = 4
    entries = [{"file": str(ply).replace("\\", "/"), "kind": "splat",
                "name": "Cap",
                "transform": {"position": [0, 0, 0], "rotation": [0, 0, 0],
                              "scale": [1, 1, 1]}}]
    root = _splat_scene(tmp_path, entries)
    out = tmp_path / "root.html"
    logs = []
    report = export_scene_html(out, root, log=logs.append)
    assert not any("skipped splat" in m for m in logs)
    assert report["splats"] == 1 and report["assets"] == 1
    assert "1 splat(s)" in stats_report(report)

    meta, raw = read_meta(out)
    pl = load_splat(ply)
    payload = meta["payloads"][pl["sha"]]
    assert payload["kind"] == "splat" and payload["n"] == n
    assert payload["hasSh"] is True and payload["fmt"] == "ply"
    assert payload["wCore"] == 2048 and payload["wShape"] == 2048
    for ref in (payload["core"], payload["shape"], payload["sh"]):
        assert ref["o"] % 4 == 0 and ref["o"] + ref["n"] <= len(raw)
    assert payload["core"]["n"] == n * 16 and payload["core"]["t"] == "f32"
    assert payload["shape"]["n"] == n * 24 and payload["shape"]["t"] == "f16"
    assert payload["sh"]["n"] == n * 128 and payload["sh"]["t"] == "f16"
    got_core = np.frombuffer(raw[payload["core"]["o"]:
                                 payload["core"]["o"] + payload["core"]["n"]],
                             "<f4")
    want_core = pack_core(pl).reshape(-1)
    assert np.array_equal(got_core, want_core)
    got_shape = np.frombuffer(raw[payload["shape"]["o"]:
                                  payload["shape"]["o"] + payload["shape"]["n"]],
                              "<f2")
    assert np.array_equal(got_shape.view("int16"),
                          pack_shape(pl).reshape(-1).view("int16"))
    got_sh = np.frombuffer(raw[payload["sh"]["o"]:
                               payload["sh"]["o"] + payload["sh"]["n"]], "<f2")
    assert np.array_equal(got_sh.view("int16"),
                          pack_sh(pl).reshape(-1).view("int16"))


def test_splat_nodes_seat_aabb_dedupe_and_kinds(tmp_path, monkeypatch):
    """Splat nodes heal/seat exactly like the viewport: bbox-centred payload,
    world AABB under trs, two nodes sharing one capture dedupe to one
    payload, hidden nodes drop out, per-format kind/approxShape flags."""
    from mindmap.assets.splat import load_payload as load_splat

    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("MINDMAP_IMAGES_DIR", str(tmp_path / "noimg"))
    ply = _write_tiny_ply(tmp_path / "cap.ply")
    s32 = _write_tiny_splat32(tmp_path / "cap.splat")
    s16 = _write_tiny_splat16(tmp_path / "old.splat")
    entries = [
        {"file": str(ply).replace("\\", "/"), "kind": "splat", "name": "A",
         "transform": {"position": [0, 0, 0], "rotation": [0, 0, 0],
                       "scale": [1, 1, 1]}},
        {"file": str(ply).replace("\\", "/"), "kind": "splat", "name": "A2",
         "transform": {"position": [300, 0, 0], "rotation": [0, 0, 0],
                       "scale": [2, 2, 2]}},
        {"file": str(s32).replace("\\", "/"), "kind": "splat", "name": "S32",
         "transform": {"position": [0, 0, 0], "rotation": [0, 0, 0],
                       "scale": [1, 1, 1]}},
        {"file": str(s16).replace("\\", "/"), "kind": "splat", "name": "S16",
         "transform": {"position": [0, 0, 0], "rotation": [0, 0, 0],
                       "scale": [1, 1, 1]}},
        {"file": str(ply).replace("\\", "/"), "kind": "splat", "name": "Hid",
         "visible": False,
         "transform": {"position": [0, 0, 0], "rotation": [0, 0, 0],
                       "scale": [1, 1, 1]}},
    ]
    root = _splat_scene(tmp_path, entries)
    out = tmp_path / "root.html"
    report = export_scene_html(out, root)
    meta, _ = read_meta(out)
    scene = meta["scenes"]["root.json"]
    assert report["assets"] == 4 and report["splats"] == 4   # Hid dropped
    by = {a["name"]: a for a in scene["assets"]}
    a, a2 = by["A"], by["A2"]
    assert a["sha"] == a2["sha"]                    # capture dedupe
    assert a["kind"] == "splat" and a["cullable"] is True
    pl = load_splat(ply)
    # median-recentered (pivot 0,0,0); robust seat p1=-29.1; node AABB = p1-p99
    assert a["effPos"] == pytest.approx([0, 29.1, 0], abs=1e-2)
    assert a["center"] == pytest.approx([4.85, 14.55, -9.7], abs=1e-2)
    assert a["half"] == pytest.approx([4.85, 14.55, 9.7], abs=1e-2)
    assert float(pl["seat_min_y"]) == pytest.approx(-29.1, abs=0.05)
    assert a2["effPos"] == pytest.approx([300, 58.2, 0], abs=1e-1)
    assert a2["center"] == pytest.approx([309.7, 29.1, -19.4], abs=1e-1)
    assert a2["half"] == pytest.approx([9.7, 29.1, 19.4], abs=1e-1)
    # payload-side facts
    pa = meta["payloads"][a["sha"]]
    assert pa["hasSh"] is True and pa["approxShape"] is False
    p32 = meta["payloads"][by["S32"]["sha"]]
    assert p32["fmt"] == "splat32" and p32["hasSh"] is False
    assert "sh" not in p32 and p32["n"] == 3
    p16 = meta["payloads"][by["S16"]["sha"]]
    assert p16["fmt"] == "splat16" and p16["approxShape"] is True
    assert p16["n"] == 3 and "sh" not in p16


def test_js_viewer_has_splat_pipeline():
    """Static contract: mm-splat.js ships, is concatenated, and the GLSL/JS
    ports carry the app's exact splat numbers."""
    from mindmap.htmlexport.pack import JS_ORDER, STATIC

    assert "mm-splat.js" in JS_ORDER
    assert JS_ORDER.index("mm-splat.js") < JS_ORDER.index("mm-scene.js")
    for name in JS_ORDER:
        assert (STATIC / name).exists(), name
    sp = (STATIC / "mm-splat.js").read_text(encoding="utf-8")
    for token in ("bucketOrder", "RGBA32F", "HALF_FLOAT", "0.008",
                  "65535.0 / hi", "type: g.INT"):   # ANGLE signedness pin
        assert token in sp, f"mm-splat.js lost {token!r}"
    sc = (STATIC / "mm-scene.js").read_text(encoding="utf-8")
    for token in ("_paintSplats", "0.125 * hpx", "COLOR_ATTACHMENT1",
                  "SplatPayload", "ONE_MINUS_SRC_ALPHA"):
        assert token in sc, f"mm-scene.js lost {token!r}"
    sh = (STATIC / "mm-shaders.js").read_text(encoding="utf-8")
    for token in ("u_alpha_cut", "u_max_radius", "0.4886025111690151",
                  "2.6 * sqrt", "texelFetch", "fragCov", "uCov",
                  "mix(texture(uMask, vUv).rgb, vec3(1.0), cov)"):
        assert token in sh, f"shader port lost {token!r}"
    gl = (STATIC / "mm-gl.js").read_text(encoding="utf-8")
    for token in ("R8", "COLOR_ATTACHMENT1", "vertexAttribDivisor",
                  "vertexAttribIPointer", "drawArraysInstanced"):
        assert token in gl, f"mm-gl.js lost {token!r}"


# -------------------------------------------------------- gallery attachments
def test_images_embedded_per_owner(tmp_path, monkeypatch):
    from PIL import Image
    from mindmap import images as imglib

    folder = tmp_path / "imgs"
    folder.mkdir()
    monkeypatch.setenv("MINDMAP_IMAGES_DIR", str(folder))
    a = folder / "src_a.png"
    Image.new("RGBA", (6, 4), (200, 10, 10, 255)).save(a)
    b = folder / "src_b.png"
    Image.new("RGBA", (3, 3), (10, 200, 10, 255)).save(b)
    r1 = imglib.import_image(a, owner={"kind": "topic", "uid": "topic1",
                                       "label": "Topic 1"}, tags="red,x",
                             folder=folder)
    r2 = imglib.import_image(b, owner={"kind": "topic", "uid": "topic2",
                                       "label": "Topic 2"}, folder=folder)
    imglib.import_image(a, owner={"kind": "topic", "uid": "nobody"},
                        folder=folder)                      # unowned entity

    out = tmp_path / "boot.html"
    report = export_document_html(out, boot_document())
    assert report["pictures"] == 2 and report["pictureOwners"] == 2
    meta, raw = read_meta(out)
    assert set(meta["images"]) == {"topic1", "topic2"}
    it = meta["images"]["topic1"][0]
    assert it["uid"] == r1["uid"] and it["tags"] == ["red", "x"]
    assert it["img"]["mime"] == "image/png"
    blob = raw[it["img"]["o"]:it["img"]["o"] + it["img"]["n"]]
    assert blob.startswith(b"\x89PNG")
    assert r2["uid"] == meta["images"]["topic2"][0]["uid"]


def test_images_dedup_identical_bytes(tmp_path, monkeypatch):
    from PIL import Image
    from mindmap import images as imglib

    folder = tmp_path / "imgs"
    folder.mkdir()
    monkeypatch.setenv("MINDMAP_IMAGES_DIR", str(folder))
    src = folder / "s.png"
    Image.new("RGBA", (5, 5), (0, 0, 255, 255)).save(src)
    imglib.import_image(src, owner={"kind": "topic", "uid": "topic1"},
                        folder=folder)
    imglib.import_image(src, owner={"kind": "topic", "uid": "topic2"},
                        folder=folder)          # same bytes, second owner
    out = tmp_path / "boot.html"
    report = export_document_html(out, boot_document())
    assert report["pictures"] == 2 and report["pictureOwners"] == 2
    meta, raw = read_meta(out)
    r1 = meta["images"]["topic1"][0]["img"]
    r2 = meta["images"]["topic2"][0]["img"]
    assert (r1["o"], r1["n"]) == (r2["o"], r2["n"])   # one blob, two refs


# --------------------------------------------------------------- CLI + env
def test_env_tune_runtime_hooks(tmp_path, monkeypatch):
    from mindmap.htmlexport.collect import runtime_from_document
    runtime = runtime_from_document(boot_document())
    monkeypatch.setenv("MINDMAP_SAO", "0")
    monkeypatch.setenv("MINDMAP_GLITCH", "topic1")
    monkeypatch.setenv("MINDMAP_LIGHTOFF", "topic2,topic3")
    _env_tune_runtime(runtime)
    assert runtime["flags"]["sao"] is False
    by = {t["uid"]: t for t in runtime["topics"]}
    assert by["topic1"].get("glitch") is True
    assert by["topic2"]["light_off"] is True
    assert by["subtopic1"]["light_off"] is False
    monkeypatch.setenv("MINDMAP_ASSET_LABEL", "Hero")
    monkeypatch.setenv("MINDMAP_ADDGLB", str(tmp_path / "nope.glb"))
    _env_tune_runtime(runtime)             # missing file still rides along
    assert runtime["assets"][-1]["message"] == "Hero"
    assert runtime["assets"][-1]["transform"]["position"][0] == 0.0


def test_cli_export_html(tmp_path, monkeypatch):
    monkeypatch.delenv("MINDMAP_SAO", raising=False)
    out = tmp_path / "cli.html"
    rc = cli_main([str(Path("tests/compat/corpus/scene_boot.json").resolve()),
                   "--export-html", str(out)])
    assert rc == 0 and out.exists() and out.stat().st_size > 100_000


def test_cli_export_split(tmp_path, monkeypatch):
    monkeypatch.delenv("MINDMAP_SAO", raising=False)
    out = tmp_path / "cli.html"
    rc = cli_main([str(Path("tests/compat/corpus/scene_boot.json").resolve()),
                   "--export-html", str(out), "--split"])
    assert rc == 0
    sidecar = tmp_path / "cli.bin"
    assert out.exists() and sidecar.exists()
    assert out.stat().st_size < sidecar.stat().st_size   # data lives outside
    text = out.read_text(encoding="utf-8")
    assert "MM_BIN_FILE" in text and 'id="mm-bin"' not in text
    meta, raw = read_meta(out, sidecar)
    assert meta["bin"]["src"] == "file" and len(raw) == meta["bin"]["len"]


def test_js_shaders_carry_app_constants():
    """The GLSL ports must keep the app's exact lighting/fog numbers."""
    static = Path(__file__).resolve().parents[2] / "src/mindmap/htmlexport/static"
    sh = (static / "mm-shaders.js").read_text(encoding="utf-8")
    for token in ("0.3333", "0.133", "0.533", "2.2 *", "0.004", "0.08",
                  "0.55 + 0.45", "0.2, 1.0, 0.4", "1.0 - exp(-uFogDensity",
                  "0.3926940", "43758.5453", "(uScale / uFar)"):
        assert token in sh, f"shader port lost {token!r}"
    cam = (static / "mm-camera.js").read_text(encoding="utf-8")
    for token in ("dollyPerDelta", "panScale", "targetYMin", "minDistance"):
        assert token in cam
    # camera clamps read from style (spec constants), not JS-hardcoded values
    assert "447" not in cam


def test_export_modules_under_line_cap():
    pkg = Path(__file__).resolve().parents[2] / "src/mindmap/htmlexport"
    for py in sorted(pkg.glob("*.py")):
        assert len(py.read_text(encoding="utf-8").splitlines()) < 500, py.name
