"""Schema-shape tests for the web-app-produced scene.json corpus.

The corpus (tests/compat/corpus/*.json) is captured from the real SAVE button in
the deployed web app. io/scene_json.py must load every file without loss, and
re-saving must preserve the exact contract fields asserted here.
"""

import json
from pathlib import Path

import pytest

CORPUS = Path(__file__).resolve().parent / "corpus"


def corpus_files():
    files = sorted(CORPUS.glob("*.json"))
    if not files:
        pytest.skip("corpus not captured yet (PLAN.md §14 step 4)")
    return files


def _load(p: Path):
    return json.loads(p.read_text(encoding="utf-8"))


def test_corpus_present():
    assert corpus_files(), "no corpus files"


def test_top_level_contract_fields():
    for p in corpus_files():
        d = _load(p)
        assert set(d) >= {"camera", "target", "topics", "fillers"}, p.name
        assert "position" in d["camera"] and "rotation" in d["camera"]
        assert "position" in d["target"]


def test_topic_contract_fields():
    for p in corpus_files():
        for t in _load(p)["topics"]:
            assert set(t) >= {"posList", "colorList", "scaleList", "message",
                              "addLight", "uid", "links",
                              "topicBox", "textMesh", "light"}, (p.name, t.get("uid"))
            tb = t["topicBox"]
            assert set(tb) >= {"position", "rotation"}
            assert rotation_is_euler_underscored(tb["rotation"])
            assert set(t["light"]) >= {"intensity", "enabled"}
            for l in t["links"]:
                assert set(l) >= {"parent", "child", "helperPosition"}


def test_filler_contract_fields():
    for p in corpus_files():
        for f in _load(p)["fillers"]:
            assert set(f) >= {"gridPoint", "colors", "cubes"}
            assert len(f["cubes"]) >= 1
            c = f["cubes"][0]
            assert set(c) >= {"position", "scale", "rotation"}
            assert all(len(c[k]) == 3 for k in ("position", "scale", "rotation"))


def rotation_is_euler_underscored(r):
    # web saves THREE.Euler objects: keys like _x/_y/_z/_order
    return set(r) >= {"_x", "_y", "_z"}
