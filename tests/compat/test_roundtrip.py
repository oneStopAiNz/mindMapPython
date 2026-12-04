"""Phase 11 — web shape fidelity + lossless round trips against the corpus."""

import json
from pathlib import Path

import pytest

from mindmap.io.scene_json import (decode_scene, dump_scene, encode_scene,
                                   hex_to_rgb01, rgb01_to_hex)

CORPUS = Path(__file__).resolve().parent / "corpus"


def corpus_files():
    files = sorted(CORPUS.glob("*.json"))
    assert files, "corpus missing"
    return files


def deep_close(a, b, tol=1e-6, path="$"):
    """Recursive equality with float tolerance; raises with path context."""
    if isinstance(a, dict):
        assert isinstance(b, dict), path
        assert set(a) == set(b), f"{path}: key sets differ {set(a) ^ set(b)}"
        for k in a:
            deep_close(a[k], b[k], tol, f"{path}.{k}")
    elif isinstance(a, (list, tuple)):
        assert isinstance(b, (list, tuple)) and len(a) == len(b), path
        for i, (x, y) in enumerate(zip(a, b)):
            deep_close(x, y, tol, f"{path}[{i}]")
    elif isinstance(a, float) or isinstance(b, float):
        assert abs(float(a) - float(b)) <= tol, f"{path}: {a} vs {b}"
    else:
        assert a == b, f"{path}: {a!r} vs {b!r}"


@pytest.mark.parametrize("p", corpus_files(), ids=lambda p: p.name)
def test_decode_encode_roundtrip(p: Path):
    d = json.loads(p.read_text(encoding="utf-8"))
    a = decode_scene(d)
    b = decode_scene(encode_scene(a))
    deep_close(a, b)


@pytest.mark.parametrize("p", corpus_files(), ids=lambda p: p.name)
def test_dump_json_is_web_loadable_shape(p: Path):
    d = json.loads(p.read_text(encoding="utf-8"))
    text = dump_scene(decode_scene(d))
    reread = json.loads(text)
    # web loadScene reads exactly these paths:
    assert {"fillers", "topics", "camera", "target"} <= set(reread)
    assert list(reread)[:4] == ["fillers", "topics", "camera", "target"]
    t = reread["topics"][0]
    assert list(t) == ["posList", "colorList", "scaleList", "message", "addLight",
                       "textMesh", "light", "topicBox", "links", "uid"]
    rot = t["topicBox"]["rotation"]
    assert set(rot) == {"isEuler", "_x", "_y", "_z", "_order"}
    assert set(t["topicBox"]["position"]) == {"x", "y", "z"}
    for l in t["links"]:
        assert set(l) == {"parent", "child", "helperPosition"}


@pytest.mark.parametrize("p", corpus_files(), ids=lambda p: p.name)
def test_links_stored_on_start_topic_only(p: Path):
    d = json.loads(p.read_text(encoding="utf-8"))
    enc = encode_scene(decode_scene(d))
    uids = {t["uid"] for t in enc["topics"]}
    for t in enc["topics"]:
        for l in t["links"]:
            assert l["parent"] == t["uid"]
            assert l["child"] in uids


@pytest.mark.parametrize("p", corpus_files(), ids=lambda p: p.name)
def test_inverted_light_semantics_preserved(p: Path):
    d = json.loads(p.read_text(encoding="utf-8"))
    enc = encode_scene(decode_scene(d))
    for orig, new in zip(d["topics"], enc["topics"]):
        # raw mirror: whatever bool the web stored, we store the same
        assert new["light"]["enabled"] == orig["light"]["enabled"]


def test_hex_roundtrip():
    assert rgb01_to_hex((1, 0, 0)) == "#ff0000"
    assert rgb01_to_hex((0.5, 0.9, 1.0)) == "#80e6ff"    # Math.round(229.5)=230
    assert hex_to_rgb01("#ff0000")[0] == 1.0
    assert hex_to_rgb01(None) is None
    deep_close(hex_to_rgb01(rgb01_to_hex((0.2, 0.4, 0.6))),
               [0.2, 0.4, 0.6], tol=1 / 255 + 1e-9)


def test_topic_text_transform_is_additive_and_lossless():
    """The T-popup baked absolute (size/offset/rotation) rides inside textMesh:
    web top-level topic keys stay exact, our decode/encode round-trips it, and the
    web loader ignores the extra fields."""
    d = json.loads(corpus_files()[0].read_text(encoding="utf-8"))
    st = decode_scene(d)
    st["topics"][0]["text_size"] = 2.5
    st["topics"][0]["text_offset"] = [10.0, -20.0, 5.0]
    st["topics"][0]["text_rotation"] = [0.0, 0.7, 0.0]
    enc = encode_scene(st)
    t0 = enc["topics"][0]
    # top-level topic key order is the frozen web contract:
    assert list(t0) == ["posList", "colorList", "scaleList", "message", "addLight",
                        "textMesh", "light", "topicBox", "links", "uid"]
    assert t0["textMesh"]["size"] == 2.5               # additive inner fields only
    assert t0["textMesh"]["offset"] == {"x": 10.0, "y": -20.0, "z": 5.0}
    assert t0["textMesh"]["rotation"] == {"x": 0.0, "y": 0.7, "z": 0.0}
    back = decode_scene(enc)["topics"][0]
    assert back["text_size"] == pytest.approx(2.5)
    assert back["text_offset"] == pytest.approx([10.0, -20.0, 5.0])
    assert back["text_rotation"] == pytest.approx([0.0, 0.7, 0.0])


def test_assets_key_additive_only():
    d = json.loads(corpus_files()[0].read_text(encoding="utf-8"))
    st = decode_scene(d)
    assert "assets" not in encode_scene(st)           # empty -> absent for web
    st["assets"] = [{"file": "a.glb"}]
    enc = encode_scene(st)
    assert list(enc)[-1] == "assets"                  # appended last, additive
