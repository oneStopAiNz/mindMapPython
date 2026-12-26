"""scene.json `camera_view` — persisted clip planes, focal length and fog.

The Camera menu record (2026-12-26): io/scene_json.py must default-fill old
files (TOTAL sanitiser — never raises), keep untouched saves byte-identical
(key emitted ONLY when something differs from the defaults), and round-trip
non-default values losslessly through the corpus shape.
"""

import json
from pathlib import Path

import pytest

from mindmap.io.scene_json import (camera_view_defaults, decode_scene,
                                   encode_scene, norm_camera_view,
                                   norm_fog)
from mindmap.render.fog import FOG_DEFAULTS
from mindmap.spec_constants import CAMERA, WORLD

CORPUS = Path(__file__).resolve().parent / "corpus"


def _base_state():
    d = json.loads(sorted(CORPUS.glob("*.json"))[0].read_text(encoding="utf-8"))
    return decode_scene(d)


# ------------------------------------------------------------------- defaults
def test_old_scene_without_key_decodes_to_defaults():
    st = decode_scene({"camera": {"position": {"x": 0, "y": 1, "z": 2}},
                       "topics": [], "fillers": []})
    assert st["camera_view"] == camera_view_defaults()
    assert st["camera_view"]["near"] == CAMERA.near
    assert st["camera_view"]["far"] == CAMERA.far
    assert st["camera_view"]["fov"] == CAMERA.fov
    assert st["camera_view"]["fog"]["color"] == list(WORLD.fog_color)
    assert st["camera_view"]["fog"]["enabled"] is True


def test_defaults_reproduce_the_pre_feature_fog():
    d = camera_view_defaults()["fog"]
    assert (d["density"], d["falloff"], d["opacity"]) == (
        FOG_DEFAULTS["density"], 2.0, 1.0)
    assert d["min_distance"] == 0.0 and d["max_distance"] == 0.0


# ----------------------------------------------------------------- sanitising
@pytest.mark.parametrize("junk", [None, {}, "nope", 5, [], {"near": "x",
                                "far": None, "fov": {}, "fog": "junk"}])
def test_garbage_never_breaks_old_scenes(junk):
    cv = norm_camera_view(junk)
    assert cv == camera_view_defaults()


def test_out_of_band_values_are_clamped():
    cv = norm_camera_view({"near": -5, "far": 1e9, "fov": 500,
                           "fog": {"enabled": "yes", "color": (0, 0, 0, 9),
                                   "density": -1, "falloff": 99,
                                   "opacity": 2, "min_distance": "abc",
                                   "max_distance": -10}})
    assert cv["near"] == 0.01 and cv["far"] == 20000.0
    assert cv["fov"] == 150.0
    fog = cv["fog"]
    assert fog["enabled"] is True
    assert fog["color"] == [0.0, 0.0, 0.0]
    assert fog["density"] == 0.0 and fog["falloff"] == 8.0
    assert fog["opacity"] == 1.0
    assert fog["min_distance"] == 0.0 and fog["max_distance"] == 0.0


def test_near_far_guard_mirrors_the_camera_rule():
    cv = norm_camera_view({"near": 150.0, "far": 1000.0})
    assert cv["near"] == 100.0 and cv["far"] == 1000.0    # near band clamp
    cv = norm_camera_view({"near": 20000.0, "far": 100.0})
    assert cv["far"] == 100.0 and cv["near"] == 50.0      # near = far / 2


def test_fog_color_accepts_hex_strings():
    assert norm_fog({"color": "#ff8000"})["color"] == pytest.approx(
        [1.0, 128 / 255, 0.0])


# -------------------------------------------------------------------- emitting
def test_default_record_is_not_emitted():
    st = _base_state()
    enc = encode_scene(st)
    assert "camera_view" not in enc            # byte-stability rule


def test_changed_record_roundtrips():
    st = _base_state()
    st["camera_view"] = {"near": 2.0, "far": 5000.0, "fog": {
        "enabled": False, "color": [0.1, 0.2, 0.3], "density": 0.005,
        "falloff": 1.5, "opacity": 0.8, "min_distance": 40.0,
        "max_distance": 1200.0}}
    st["camera_view"]["fov"] = 45.0
    enc = encode_scene(st)
    assert "camera_view" in enc
    back = decode_scene(enc)["camera_view"]
    src = st["camera_view"]
    assert back["near"] == pytest.approx(src["near"], abs=1e-9)
    assert back["far"] == pytest.approx(src["far"], abs=1e-9)
    assert back["fov"] == pytest.approx(src["fov"], abs=1e-9)
    assert back["fog"]["enabled"] is False
    assert back["fog"]["color"] == pytest.approx([0.1, 0.2, 0.3], abs=1e-9)
    for key in ("density", "falloff", "opacity", "min_distance", "max_distance"):
        assert back["fog"][key] == pytest.approx(src["fog"][key], abs=1e-9)


def test_top_level_key_order_stays_web_contract():
    st = _base_state()
    st["camera_view"] = {"near": 3.0}
    enc = encode_scene(st)
    assert list(enc)[:4] == ["fillers", "topics", "camera", "target"]
    assert list(enc)[-1] == "camera_view"


def test_dump_and_reload_keeps_record():
    from mindmap.io.scene_json import dump_scene
    st = _base_state()
    st["camera_view"] = {"far": 8000.0, "fog": {"color": [1, 1, 1]}}
    reread = json.loads(dump_scene(st))
    assert reread["camera_view"]["far"] == 8000.0
    assert decode_scene(reread)["camera_view"]["fog"]["color"] == [1.0, 1.0, 1.0]


# ------------------------------------------------------------ viewport glue
def test_viewport_save_load_roundtrip(qapp):
    """save_state embeds the live camera_view; a load restores planes, focal
    length and the whole fog shape — no GL context needed (D24 dirty flags)."""
    from mindmap.app.viewport import Viewport
    vp = Viewport(boot_scene=True)
    vp.camera.set_clipping(2.0, 6000.0)
    vp.camera.set_fov(50.0)
    vp.apply_fog_settings({"color": [0.5, 0.0, 0.0], "density": 0.01,
                           "enabled": False, "falloff": 1.25})
    saved = vp.save_state()
    assert saved["camera_view"]["near"] == 2.0
    vp2 = Viewport(boot_scene=True)
    vp2.load_state(saved)
    assert (vp2.camera.near, vp2.camera.far) == (2.0, 6000.0)
    assert vp2.camera.fov == pytest.approx(50.0)
    assert vp2.fog_settings() == vp.fog_settings()


def test_loading_an_old_scene_resets_to_defaults(qapp):
    """The document always wins: planes/focal/fog left over from the previous
    scene must not leak into a pre-feature scene that carries no record."""
    from mindmap.app.viewport import Viewport
    vp = Viewport(boot_scene=True)
    vp.camera.set_clipping(9.0, 15000.0)
    vp.camera.set_fov(100.0)
    vp.apply_fog_settings({"density": 0.02, "opacity": 0.3})
    old_file = json.loads(
        sorted(CORPUS.glob("*.json"))[0].read_text(encoding="utf-8"))
    assert "camera_view" not in old_file
    vp.load_state(old_file)
    d = camera_view_defaults()
    assert (vp.camera.near, vp.camera.far, vp.camera.fov) == (
        d["near"], d["far"], d["fov"])
    assert vp.fog_settings() == d["fog"]
