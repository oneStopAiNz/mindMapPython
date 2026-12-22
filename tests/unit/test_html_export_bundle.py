"""HTML export of SOG LOD bundles: one level baked as a static splat.

The bundles used to be quarantined ("not exported to HTML yet"); they now
bake like the app's always-drawn Stage A: the requested level (default the
coarsest) merged into one PLY-contract payload, placed from the deterministic
level-0 sample, SH dropped for size. Runs against tests/fixtures/sog_lod_tiny
(2 levels, counts [1000, 456], one chunk — see scripts/make_sog_lod_fixture.py).
"""

from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from mindmap.app.main import main as cli_main
from mindmap.htmlexport import export_scene_html, stats_report
from mindmap.htmlexport.bundle import bake_bundle_payload
from mindmap.io.scene_json import encode_scene

FIX = Path(__file__).resolve().parents[1] / "fixtures" / "sog_lod_tiny"
LOD = FIX / "lod-meta.json"


@pytest.fixture(autouse=True)
def _isolated_image_dir(tmp_path, monkeypatch):
    """Never let the repo's real assets/images library leak into tests."""
    monkeypatch.setenv("MINDMAP_IMAGES_DIR", str(tmp_path / "noimg"))
    monkeypatch.delenv("MINDMAP_SAO", raising=False)


def _bundle_scene(tmp: Path, entries) -> Path:
    doc = encode_scene({
        "camera": {"position": [0, 200, -400], "rotation": [0, 0, 0]},
        "target": [0, 0, 0], "topics": [], "links": [], "fillers": [],
        "assets": entries,
    })
    path = tmp / "root.json"
    path.write_text(json.dumps(doc, indent=4), encoding="utf-8")
    return path


def _entry(name: str = "Bundle", **tr) -> dict:
    pos = tr.get("pos", [0.0, 0.0, 0.0])
    return {"file": str(LOD).replace("\\", "/"), "kind": "splat", "name": name,
            "transform": {"position": list(pos), "rotation": [0, 0, 0],
                          "scale": tr.get("scale", [1, 1, 1])}}


def _export(tmp, entries, **kw):
    logs: list[str] = []
    root = _bundle_scene(tmp, entries)
    out = tmp / "root.html"
    report = export_scene_html(out, root, log=logs.append, **kw)
    meta, _raw = _read_meta(out)
    return report, meta, logs


def _read_meta(out: Path):
    import base64
    import gzip
    text = out.read_text(encoding="utf-8")
    m = text.split('<script id="mm-meta" type="text/plain">', 1)[1]
    meta = json.loads(gzip.decompress(base64.b64decode(m.split("</script>", 1)[0])))
    b = text.split('<script id="mm-bin" type="text/plain">', 1)[1]
    raw = gzip.decompress(base64.b64decode(b.split("</script>", 1)[0]))
    return meta, raw


# ------------------------------------------------------------------- baking
def test_bundle_bakes_coarsest_level(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    report, meta, logs = _export(tmp_path, [_entry()])
    assert "quarantined" not in report
    assert report["assets"] == 1 and report["splats"] == 1
    assert report["lodBundles"] == 1
    assert any("baked LOD bundle" in m for m in logs)
    assert "1 LOD bundle(s)" in stats_report(report)

    scene = meta["scenes"]["root.json"]
    node = scene["assets"][0]
    assert node["kind"] == "splat"
    payload = meta["payloads"][node["sha"]]
    assert payload["kind"] == "splat" and payload["fmt"] == "sog-lod"
    assert payload["n"] == 456 and payload["hasSh"] is False
    assert "sh" not in payload                      # SH streams are skipped
    assert payload["core"]["n"] == 456 * 16 and payload["core"]["t"] == "f32"
    assert payload["shape"]["n"] == 456 * 24 and payload["shape"]["t"] == "f16"
    assert payload["wCore"] == 2048 and payload["wShape"] == 2048

    # placement mirrors the direct bake (deterministic level-0 sample)
    direct = bake_bundle_payload(LOD)
    assert payload["seatMinY"] == pytest.approx(float(direct["seat_min_y"]))
    assert node["center"] == pytest.approx(_node_center(direct, node), abs=1e-3)
    assert all(abs(v) < 1e9 for v in node["center"] + node["half"])
    assert min(node["half"]) > 0.0


def _node_center(payload, node) -> list:
    import numpy as np
    from mindmap.render.matrix import trs
    M = np.asarray(trs(position=node["effPos"], rotation_euler=node["rot"],
                       scale=node["scale"]), "f8")
    mn = np.asarray(payload["robust_min"], "f8")
    mx = np.asarray(payload["robust_max"], "f8")
    return (M[:3, :3] @ ((mn + mx) * 0.5) + M[:3, 3]).tolist()


def test_bundle_level_override_and_clamp(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    report, meta, logs = _export(tmp_path, [_entry()], splat_lod=0)
    node = meta["scenes"]["root.json"]["assets"][0]
    assert meta["payloads"][node["sha"]]["n"] == 1000
    # beyond the bundle's own levels -> clamped to the coarsest, with a log
    report, meta, logs = _export(tmp_path, [_entry()], splat_lod=5)
    node = meta["scenes"]["root.json"]["assets"][0]
    assert meta["payloads"][node["sha"]]["n"] == 456
    assert any("clamped to L1" in m for m in logs)


def test_bundle_two_nodes_share_one_payload(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    report, meta, _ = _export(tmp_path, [_entry("A", pos=[0, 0, 0]),
                                         _entry("B", pos=[500, 0, 0])])
    assert report["assets"] == 2 and report["lodBundles"] == 1
    by = {a["name"]: a for a in meta["scenes"]["root.json"]["assets"]}
    assert by["A"]["sha"] == by["B"]["sha"]         # dedupe like the app


def test_bundle_broken_index_is_quarantined(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    bad = tmp_path / "scene"
    bad.mkdir()
    meta_doc = json.loads(LOD.read_text(encoding="utf-8"))
    meta_doc["filenames"] = ["missing_chunk/meta.json"]
    (bad / "lod-meta.json").write_text(json.dumps(meta_doc), encoding="utf-8")
    entry = {"file": str(bad / "lod-meta.json").replace("\\", "/"),
             "kind": "splat", "name": "Broken",
             "transform": {"position": [0, 0, 0], "rotation": [0, 0, 0],
                           "scale": [1, 1, 1]}}
    root = _bundle_scene(tmp_path, [entry])
    logs: list[str] = []
    report = export_scene_html(tmp_path / "root.html", root, log=logs.append)
    assert len(report["quarantined"]) == 1
    reason = next(iter(report["quarantined"].values()))
    assert reason.split(":")[0] in ("parse", "not-found")
    assert any("quarantined" in m for m in logs)


# -------------------------------------------------------------------- GUI
def test_provider_skips_bundle_summary():
    """A live viewport's bundle SUMMARY (no center array) must not reach the
    baker — it used to crash export with KeyError 'center'."""
    from mindmap.htmlexport import _viewport_payload_provider

    sha = "0" * 40
    vp = SimpleNamespace(_asset_files={}, _asset_payloads={},
                         _splat_files={str(LOD): sha},
                         _splat_payloads={sha: {"kind": "splat", "fmt": "sog-lod",
                                                "sha": sha, "n": 456}})
    assert _viewport_payload_provider(vp)(LOD) is None


# -------------------------------------------------------------------- CLI
def test_cli_export_html_lod(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    root = _bundle_scene(tmp_path, [_entry()])
    out = tmp_path / "cli.html"
    rc = cli_main([str(root), "--export-html", str(out), "--lod", "0"])
    assert rc == 0 and out.exists()
    meta, _ = _read_meta(out)
    node = meta["scenes"]["root.json"]["assets"][0]
    assert meta["payloads"][node["sha"]]["n"] == 1000


def test_cli_lod_boots_gui_with_cap(tmp_path, monkeypatch):
    """Without --export-html, --lod is the scene-load Max Splat LOD cap: it
    passes validation and reaches gui() (which pins the viewport cap)."""
    import mindmap.app.main as m
    seen = {}

    def fake_gui(*args, **kwargs):
        seen["args"] = args
        return 0
    monkeypatch.setattr(m, "gui", fake_gui)
    rc = cli_main([str(tmp_path / "s.json"), "--lod", "3"])
    assert rc == 0 and seen["args"][4] == 3          # positional splat_lod


@pytest.mark.parametrize("bad", ["7", "42"])
def test_cli_lod_rejects_above_six(tmp_path, bad):
    with pytest.raises(SystemExit) as e:
        cli_main([str(tmp_path / "s.json"), "--lod", bad])
    assert e.value.code == 2


def test_cli_lod_with_export_allows_high_level(tmp_path, monkeypatch):
    """Export keeps its own semantics: out of the GUI range is fine, the
    bake clamps to the bundle's own level count (tiny fixture = 2 levels)."""
    monkeypatch.chdir(tmp_path)
    root = _bundle_scene(tmp_path, [_entry()])
    out = tmp_path / "cli.html"
    assert cli_main([str(root), "--export-html", str(out), "--lod", "9"]) == 0
    meta, _ = _read_meta(out)
    node = meta["scenes"]["root.json"]["assets"][0]
    assert meta["payloads"][node["sha"]]["n"] == 456   # L9 clamped to L1


def test_cli_lod_rejects_negative(tmp_path):
    with pytest.raises(SystemExit) as e:
        cli_main([str(tmp_path / "x.json"), "--export-html",
                  str(tmp_path / "o.html"), "--lod", "-1"])
    assert e.value.code == 2
