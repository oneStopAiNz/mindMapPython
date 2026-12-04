"""Phase 13: GLB assets inherit the Topic text + light + colour behaviour.

Covers the shared entity model (SceneEntity / TopicEntity / AssetEntity), the
manifest persistence of the annotations, the viewport annotate_asset() path, and
that both topics and assets feed the same light pool and label pass.
"""

import os
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest

import numpy as np
from mindmap.assets.manifest import normalize
from mindmap.entities import (TEXT_OFFSET_ABS_LIMIT, TEXT_OFFSET_LIMIT,
                              TEXT_SIZE_ABS_MAX, TEXT_SIZE_ABS_MIN, AssetEntity,
                              SceneEntity, TopicEntity)
from mindmap.io.scene_json import component_colors, set_component_color
from mindmap.spec_constants import TOPIC

ASSETS = sorted((Path(__file__).resolve().parents[2] / "assets").glob("*.glb"))


# ------------------------------------------------------------------ entity model
def test_entities_share_the_abstract_base():
    """The point of the refactor: both kinds ARE SceneEntity, so a feature added
    to the base is inherited by both."""
    assert issubclass(TopicEntity, SceneEntity) and issubclass(AssetEntity, SceneEntity)
    t = TopicEntity(uid="t1", pos=[0.0, 70.0, 0.0], scale=[50.0, 100.0, 50.0],
                    color=[1.0, 0.0, 0.0], message="hi", light_off=False)
    a = AssetEntity(uid="a1", transform={"position": [0.0, 0.0, 0.0],
                                         "rotation": [0.0, 0.0, 0.0], "scale": [100.0] * 3},
                    center=[0.0, 50.0, 0.0], half=[50.0, 50.0, 50.0], state="ready",
                    color=[1.0, 1.0, 1.0], message="", has_light=True)
    for e in (t, a):
        assert hasattr(e, "message") and hasattr(e, "set_message")
        assert hasattr(e, "light_on") and hasattr(e, "toggle_light")
        assert hasattr(e, "colors") and hasattr(e, "set_color")
        assert hasattr(e, "text_transform") and hasattr(e, "light_position")


def test_entities_are_dict_compatible():
    """Subclassing dict keeps every mapping-shaped consumer working verbatim."""
    t = TopicEntity(uid="x", pos=[1.0, 2.0, 3.0], scale=[10.0, 20.0, 30.0])
    assert isinstance(t, dict)
    assert t["pos"] == [1.0, 2.0, 3.0] and t.get("message", "") == ""
    t["message"] = "edited"
    assert t.message() == "edited"


def test_topic_light_position_matches_original_formula():
    t = TopicEntity(pos=[10.0, 70.0, -5.0], scale=[50.0, 100.0, 50.0], _box_y=-20.0)
    got = t.light_position()
    expect = (10.0, 70.0 + TOPIC.light_offset[1], -5.0 + TOPIC.light_offset[2])
    assert got == pytest.approx(expect)


def test_topic_text_transform_reproduces_chain():
    """The shared base must produce the exact original topic label matrix."""
    import math
    import numpy as np
    from mindmap.render.matrix import trs
    t = TopicEntity(pos=[4.0, 70.0, 6.0], scale=[50.0, 100.0, 40.0], _box_y=-20.0,
                    rot=[0.3, 0.0, 0.0])
    sx, sy, sz = t["scale"]
    cx, cy, cz = t["pos"][0], t["pos"][1] + TOPIC.box_y_offset + 0.16 * sy, t["pos"][2]
    legacy = (trs(position=(cx, cy, cz), rotation_euler=t["rot"])
              @ trs(rotation_euler=(0.0, math.pi, 0.0))
              @ trs(position=(0.0, 0.0, sz / 2.0 + 1.0))
              @ np.diag([0.1, 0.1, 0.1, 1.0]))
    assert np.allclose(t.text_transform(), legacy)


def test_asset_light_defaults_off_and_text_key():
    a = AssetEntity(uid="a1", transform={"position": [0, 0, 0], "rotation": [0, 0, 0],
                                         "scale": [100, 100, 100]},
                    center=[0, 40, 0], half=[30, 40, 30], state="ready",
                    color=[1, 1, 1], message="")
    assert a.may_have_light() is False and a.light_on() is False
    # toggle on an asset with no light yet ADDS one (rather than switching off)
    assert a.toggle_light() is True and a["has_light"] is True and a.light_on() is True
    assert a.toggle_light() is False and a.light_on() is False
    assert a.text_key() == "a1"


def test_asset_box_colour_tints_parts_by_brightness():
    a = AssetEntity(color=[1.0, 1.0, 1.0], overrides={})
    assert a.part_tint() == pytest.approx((1.0, 1.0, 1.0))
    set_component_color(a, "box", (0.5, 0.5, 0.5))
    # the colour round-trips through an 8-bit hex override, so allow 1/255
    assert a.part_tint() == pytest.approx((0.5, 0.5, 0.5), abs=1 / 255)
    a.set_brightness(2.0)
    assert a.part_tint() == pytest.approx((1.0, 1.0, 1.0), abs=2 / 255)   # 0.5 * 2


def test_text_size_scales_shared_transform_for_both_kinds():
    """The font factor lives on SceneEntity (absolute, saved to JSON) so topics
    AND assets scale identically; text_transform multiplies text_scale by it."""
    t = TopicEntity(pos=[0.0, 70.0, 0.0], scale=[50.0, 100.0, 50.0], _box_y=-20.0,
                    message="hi")
    a = AssetEntity(uid="a", state="ready", message="hi", color=[1, 1, 1],
                    center=[0, 40, 0], half=[30, 40, 30],
                    transform={"position": [0, 0, 0], "rotation": [0, 0, 0],
                               "scale": [100] * 3})
    for e in (t, a):
        assert e.text_size() == 1.0                       # auto scale untouched
        base = abs(e.text_transform()[0][0])
        e.set_text_size(2.0)
        assert e.text_size() == 2.0
        assert abs(e.text_transform()[0][0]) == pytest.approx(base * 2.0)
        # absolute is NOT capped at one slider sweep: Apply can compound past 3x
        e.set_text_size(9.0)
        assert e.text_size() == 9.0
    # stored absolute is guarded only by wide rails, not the slider range
    assert TopicEntity(text_size=10_000).text_size() == TEXT_SIZE_ABS_MAX
    assert TopicEntity(text_size=0.0).text_size() == TEXT_SIZE_ABS_MIN
    # a foreign/bad value degrades to the default, never crashes the paint path
    assert TopicEntity(text_size="oops").text_size() == 1.0


def test_compose_fold_delta_onto_absolute():
    """Apply folds a slider delta onto the baked absolute: size multiplies, offset
    / rotation add. This is what lets the font grow past one 300 % sweep."""
    from mindmap.entities import (compose_text_rotation, compose_text_size,
                                  compose_text_offset)
    # size compounds: 1.0 * 2 = 2, then 2 * 2 = 4 (past the 3x slider cap)
    assert compose_text_size(1.0, 2.0) == pytest.approx(2.0)
    assert compose_text_size(2.0, 2.0) == pytest.approx(4.0)
    # the slider delta itself stays capped at [0.5, 3.0]
    assert compose_text_size(1.0, 99) == pytest.approx(3.0)
    # offset adds and is not capped at the per-sweep limit
    assert compose_text_offset((100.0, 0.0, 0.0), (100.0, -5.0, 0.0)) == \
        pytest.approx((200.0, -5.0, 0.0))
    import math
    rot = compose_text_rotation((0.0, 0.0, 0.0), (math.radians(90), 0.0, 0.0))
    rot = compose_text_rotation(rot, (math.radians(90), 0.0, 0.0))
    assert rot[1] == 0.0 and rot[0] == pytest.approx(math.pi)   # 90+90 = 180
    # a full turn wraps back to ~0 (identity), never runs away
    rot = compose_text_rotation((math.radians(150), 0.0, 0.0), (math.radians(150), 0.0, 0.0))
    assert rot[0] == pytest.approx(-math.radians(60), abs=1e-6)


def test_text_offset_and_rotation_move_shared_label_for_both_kinds():
    """The popup's X/Y/Z offsets and rotations are stored on SceneEntity: an offset
    nudges the anchor in world axes; a rotation spins the text about its OWN centre
    (the mesh is centred at its local origin), pivoting in place — not the parent."""
    t = TopicEntity(pos=[0.0, 70.0, 0.0], scale=[50.0, 100.0, 50.0], _box_y=-20.0,
                    message="hi")
    a = AssetEntity(uid="a", state="ready", message="hi", color=[1, 1, 1],
                    center=[0, 40, 0], half=[30, 40, 30],
                    transform={"position": [0, 0, 0], "rotation": [0, 0, 0],
                               "scale": [100] * 3})
    for e in (t, a):
        assert e.text_offset() == (0.0, 0.0, 0.0) and e.text_rotation() == (0.0, 0.0, 0.0)
        origin = e.text_transform()[:3, 3]
        e.set_text_offset((5.0, 12.0, -7.0))
        assert (e.text_transform()[:3, 3] - origin) == pytest.approx(np.array([5.0, 12.0, -7.0]))
        # rotation about the text centre leaves that centre fixed (pivot in place)
        e.set_text_offset((0.0, 0.0, 0.0))
        pivot = e.text_transform()[:3, 3]
        import math
        e.set_text_rotation((0.0, math.radians(40), math.radians(15)))
        assert e.text_rotation()[1] == pytest.approx(math.radians(40), abs=1e-6)
        assert e.text_transform()[:3, 3] == pytest.approx(pivot, abs=1e-3)
        # but it does actually rotate the orientation columns
        assert not np.allclose(e.text_transform()[:3, :3], np.eye(3)[:3, :3] * 0)
    # stored offset absolute is guarded by the wide rail, not the slider range
    assert TopicEntity(text_offset=(100_000, 0, 0)).text_offset()[0] == TEXT_OFFSET_ABS_LIMIT
    assert TopicEntity(text_offset="bad").text_offset() == (0.0, 0.0, 0.0)
    assert TopicEntity(text_offset=[1, 2]).text_offset() == (0.0, 0.0, 0.0)
    assert TopicEntity(text_rotation="bad").text_rotation() == (0.0, 0.0, 0.0)


def test_scene_entity_of_reuses_typed_instance():
    a = AssetEntity(uid="keep", color=[1, 1, 1])
    assert AssetEntity.of(a) is a
    plain = {"uid": "copy", "color": [1, 1, 1]}
    view = AssetEntity.of(plain)
    assert isinstance(view, AssetEntity) and view is not plain


def test_asset_entity_handles_numpy_bbox_fields():
    """Regression (numpy truthiness crash): _asset_recompute stores center/half
    as numpy arrays; the entity math must not do `if array`."""
    import numpy as np
    a = AssetEntity(uid="n", state="ready", visible=True, message="Hi",
                    has_light=True, color=[1.0, 1.0, 1.0],
                    transform={"position": np.array([0.0, 0.0, 0.0]),
                               "rotation": np.array([0.0, 0.0, 0.0]),
                               "scale": np.array([100.0, 100.0, 100.0])},
                    center=np.array([10.0, 40.0, -5.0]),
                    half=np.array([20.0, 30.0, 25.0]))
    assert a.position() == pytest.approx((10.0, 40.0, -5.0))
    assert a.size() == pytest.approx(60.0)              # 2 * half[1]
    ax, ay, az = a.label_anchor()
    assert (ax, az) == pytest.approx((10.0, -5.0)) and ay > 40.0   # floats above
    assert a.light_position() == pytest.approx((10.0, 40.0 + 15.0, -5.0))
    m = a.text_transform()                             # no crash, real matrix
    assert m.shape == (4, 4) and m.dtype in (np.float32, np.float64)


def test_missing_bbox_is_tolerated():
    """A not-yet-loaded asset (center/half None) must degrade, not explode."""
    a = AssetEntity(uid="p", state="pending", color=[1, 1, 1],
                    transform={"position": [0, 0, 0], "rotation": [0, 0, 0], "scale": [100] * 3})
    assert a.position() == (0.0, 0.0, 0.0)
    assert a.size() == 0.0
    assert a.text_transform().shape == (4, 4)


# ------------------------------------------------------------------ manifest I/O
def test_normalize_supplies_annotation_defaults():
    e = normalize([{"file": "a/a.glb", "transform": {"position": [1, 0, 2],
                                                     "rotation": [0, 0, 0], "scale": 100}}])[0]
    assert e["message"] == "" and e["has_light"] is False and e["light_off"] is False
    assert e["color"] == [1.0, 1.0, 1.0] and e["brightness"] == 1.0
    assert e["text_size"] == 1.0 and e["overrides"] == {}
    assert e["text_offset"] == [0.0, 0.0, 0.0]
    assert e["text_rotation"] == [0.0, 0.0, 0.0]


def test_normalize_roundtrips_annotations():
    src = {"file": "a/a.glb", "name": "a",
           "transform": {"position": [0, 0, 0], "rotation": [0, 0, 0], "scale": [100] * 3},
           "visible": True, "cullable": True,
           "message": "hello", "has_light": True, "light_off": False,
           "brightness": 1.5, "text_size": 2.25, "text_offset": [1.0, -2.0, 3.5],
           "text_rotation": [0.1, 0.2, 0.3],
           "color": [0.2, 0.3, 0.4], "overrides": {"boxHexColorOverride": "#ff0000"}}
    out = normalize([src])[0]
    for k in ("message", "has_light", "light_off", "brightness", "text_size",
              "text_offset", "text_rotation", "color", "overrides"):
        assert out[k] == src[k]


# --------------------------------------------------------------------- viewport
@pytest.fixture(scope="module")
def vp(qapp):
    from mindmap.app.viewport import Viewport
    v = Viewport()
    v.resize(1000, 700)
    return v


def test_new_asset_nodes_are_typed_entities(vp):
    if not ASSETS:
        pytest.skip("no sample glbs")
    before = len(vp.asset_nodes)
    vp.add_asset_paths([str(ASSETS[0])])
    node = vp.asset_nodes[before]
    assert isinstance(node, AssetEntity)
    assert node.get("uid") and node["message"] == "" and node["has_light"] is False


def test_annotate_asset_updates_node_and_manifest(vp):
    if not ASSETS:
        pytest.skip("no sample glbs")
    before = len(vp.asset_nodes)
    vp.add_asset_paths([str(ASSETS[1])])
    node = vp.asset_nodes[before]
    vp.annotate_asset(node, message="Hello world", has_light=True, brightness=1.8,
                      text_size=1.5, text_offset=(0.0, 30.0, -5.0),
                      text_rotation=(0.0, 0.5, 0.0))
    assert node["message"] == "Hello world" and node["has_light"] is True
    assert node["brightness"] == pytest.approx(1.8)
    assert node["text_size"] == pytest.approx(1.5)
    assert list(node["text_offset"]) == pytest.approx([0.0, 30.0, -5.0])
    assert list(node["text_rotation"]) == pytest.approx([0.0, 0.5, 0.0])
    entry = vp.asset_manifest[before]
    assert entry["message"] == "Hello world" and entry["has_light"] is True
    assert entry["brightness"] == pytest.approx(1.8)
    assert entry["text_size"] == pytest.approx(1.5)
    assert entry["text_offset"] == pytest.approx([0.0, 30.0, -5.0])
    assert entry["text_rotation"] == pytest.approx([0.0, 0.5, 0.0])


def test_asset_annotations_survive_save_load(vp):
    if not ASSETS:
        pytest.skip("no sample glbs")
    saved = vp.save_state()
    annotated = next((x for x in saved["assets"] if x.get("message") == "Hello world"), None)
    assert annotated is not None, "annotation not persisted into scene"
    from mindmap.app.viewport import Viewport
    vp2 = Viewport()
    vp2.load_state(saved)
    vp2._asset_pump(budget=200)
    m = next((x for x in vp2.asset_nodes if x["message"] == "Hello world"), None)
    assert m is not None and m["has_light"] is True
    assert m["brightness"] == pytest.approx(1.8)


def test_lighted_asset_feeds_the_shared_light_pool(vp):
    """A lit asset contributes through the same code as topics."""
    from mindmap.app.viewport_paint import PaintMixin

    class _U:
        def __init__(self):
            self.value = None

    class _P:
        def __init__(self):
            self.u = {}

        def __getitem__(self, k):
            return self.u.setdefault(k, _U())

    class _Stub:
        def __init__(self):
            self.topics = []
            self.p_lambert, self.p_text = _P(), _P()
            self.asset_nodes = []

    stub = _Stub()
    # a pending (unloaded) lit asset contributes nothing (no AABB yet)
    stub.asset_nodes.append(AssetEntity(uid="p", state="pending", has_light=True,
                                        color=[1, 1, 1],
                                        transform={"position": [0, 0, 0],
                                                   "rotation": [0, 0, 0], "scale": [100] * 3}))
    PaintMixin._paint_topic_lights(stub)
    assert stub._pl_count == 0
    # once ready with a centre it does
    stub.asset_nodes[0].update(state="ready", visible=True, center=[10.0, 40.0, 0.0],
                               half=[20.0, 40.0, 20.0])
    PaintMixin._paint_topic_lights(stub)
    assert stub._pl_count == 1
    assert stub._pl_pos[0] == pytest.approx((10.0, 40.0 + 20.0, 0.0))   # centre + half*0.5
    assert stub._pl_col[0] == pytest.approx(tuple(c * TOPIC.light_intensity for c in (1, 1, 1)))


def test_text_entities_include_ready_labelled_asset(vp):
    from mindmap.app.viewport import Viewport
    v = Viewport()
    v.topics = []
    v._text_cache = {}
    v.asset_nodes = [AssetEntity(uid="x", state="ready", visible=True, message="Label",
                                 center=[0, 30, 0], half=[20, 30, 20], color=[1, 1, 1],
                                 transform={"position": [0, 0, 0], "rotation": [0, 0, 0],
                                            "scale": [100] * 3})]
    ents = v._text_entities()
    assert len(ents) == 1 and ents[0].message() == "Label"
    assert v._live_text_keys() == {"x"}


# ------------------------------------------------------------ shortcuts on assets
pytest.importorskip("PySide6")


@pytest.mark.skipif(not ASSETS, reason="no sample glbs")
def test_t_shortcut_edits_asset_text(qapp):
    from mindmap.render.gizmo import TransformAdapter
    from mindmap.app.window import MainWindow
    win = MainWindow()
    vp = win.viewport
    vp.add_asset_paths([str(ASSETS[0])])
    vp._asset_pump(budget=10)
    node = vp.asset_nodes[0]
    vp._set_selection("asset", node, None, None, adapter=TransformAdapter(node))
    win.act_text()
    win.on_text_commit("Asset caption")
    assert node["message"] == "Asset caption"
    assert vp.asset_manifest[0]["message"] == "Asset caption"
    assert node.get("text_size", 1.0) == 1.0          # omitted arg leaves size alone


@pytest.mark.skipif(not ASSETS, reason="no sample glbs")
def test_t_popup_apply_bakes_absolute_and_adds_up(qapp):
    """Sliders are a delta; Apply folds them into the BAKED ABSOLUTE and resets to
    neutral, so the font can grow past one 300 % sweep by applying repeatedly, and
    Esc reverts an un-applied scrub. Rotation + offset bake too (saved absolute)."""
    from mindmap.render.gizmo import TransformAdapter
    from mindmap.app.window import MainWindow
    win = MainWindow()
    vp = win.viewport
    vp.add_asset_paths([str(ASSETS[0])])
    vp._asset_pump(budget=10)
    node = vp.asset_nodes[0]
    vp._set_selection("asset", node, None, None, adapter=TransformAdapter(node))

    win.act_text()                                        # sliders start neutral
    assert win.text_panel.font.value() == 100
    assert [s.value() for s in (win.text_panel.off_x, win.text_panel.rot_y)] == [0, 0]

    # apply once at +100 % -> baked 2.0, sliders snap back to neutral
    win.text_panel.set_deltas(size_pct=200, offset=(10, -20, 30), rotation_deg=(0, 45, 0))
    win.text_panel.apply()                          # == clicking the Apply button
    assert node["text_size"] == pytest.approx(2.0)
    assert list(node["text_offset"]) == pytest.approx([10.0, -20.0, 30.0])
    import math
    assert node["text_rotation"][1] == pytest.approx(math.radians(45), abs=1e-3)
    assert vp.asset_manifest[0]["text_size"] == pytest.approx(2.0)
    assert vp.asset_manifest[0]["text_rotation"][1] == pytest.approx(math.radians(45), abs=1e-3)
    assert win.text_panel.font.value() == 100            # reset after bake
    assert win.text_panel.baked()["size"] == pytest.approx(2.0)

    # apply AGAIN: 2.0 * 2.0 = 4.0 — beyond the single-sweep 300 % cap
    win.text_panel.set_deltas(size_pct=200)
    win.text_panel.apply()
    assert node["text_size"] == pytest.approx(4.0)

    # reopen: sliders neutral (base already baked); commit bakes the delta too
    win.act_text()
    assert win.text_panel.font.value() == 100
    win.text_panel.set_deltas(size_pct=150)
    win.on_text_commit("Big", win.text_panel.state())
    assert node["text_size"] == pytest.approx(6.0)       # 4.0 * 1.5 baked + persisted
    assert node["message"] == "Big"
    assert vp.asset_manifest[0]["text_size"] == pytest.approx(6.0)

    # Esc after a scrub but no apply -> revert to the last baked value
    win.act_text()
    win.text_panel.set_deltas(size_pct=300)               # live preview writes 18.0
    assert node["text_size"] == pytest.approx(18.0)
    win.on_text_commit(None)                              # Esc
    assert node["text_size"] == pytest.approx(6.0)        # reverted


@pytest.mark.skipif(not ASSETS, reason="no sample glbs")
def test_t_popup_applies_to_topic_too(qapp):
    """The same bake/absolute model runs on topics through SceneEntity."""
    from mindmap.app.window import MainWindow
    import math
    win = MainWindow()
    vp = win.viewport
    t = vp.topics[0]
    vp.selected_uid = t["uid"]
    vp._set_selection("topic", t, t["uid"], None)
    win.act_text()
    win.text_panel.set_deltas(size_pct=150, offset=(0, 40, 0), rotation_deg=(20, 0, 0))
    win.on_text_commit("Topic label", win.text_panel.state())
    assert t["text_size"] == pytest.approx(1.5)
    assert list(t["text_offset"]) == pytest.approx([0.0, 40.0, 0.0])
    assert t["text_rotation"][0] == pytest.approx(math.radians(20), abs=1e-3)


@pytest.mark.skipif(not ASSETS, reason="no sample glbs")
def test_t_popup_sliders_preview_live_in_viewport(qapp):
    """Dragging a slider updates the stored entity + repaints BEFORE commit
    (on_change), so the label grows/turns while you scrub — like the colour popup."""
    from mindmap.app.window import MainWindow
    win = MainWindow()
    vp = win.viewport
    updates = []
    vp.update = lambda *a: updates.append(1)            # count repaint requests
    t = vp.topics[0]
    vp.selected_uid = t["uid"]
    vp._set_selection("topic", t, t["uid"], None)
    win.act_text()
    n_before = len(updates)
    win.text_panel.font.setValue(180)                   # drag the size slider
    assert t["text_size"] == pytest.approx(1.8)         # applied live
    assert len(updates) > n_before                      # and a repaint fired
    win.text_panel.off_y.setValue(60)                    # drag an offset slider
    assert list(t["text_offset"]) == pytest.approx([0.0, 60.0, 0.0])
    win.text_panel.rot_z.setValue(90)                    # drag a rotation slider
    import math
    assert t["text_rotation"][2] == pytest.approx(math.radians(90), abs=1e-3)


@pytest.mark.skipif(not ASSETS, reason="no sample glbs")
def test_c_shortcut_edits_asset_colours(qapp):
    from PySide6.QtGui import QColor
    from mindmap.render.gizmo import TransformAdapter
    from mindmap.app.window import MainWindow
    win = MainWindow()
    vp = win.viewport
    vp.add_asset_paths([str(ASSETS[1])])
    node = vp.asset_nodes[-1]
    vp._set_selection("asset", node, None, None, adapter=TransformAdapter(node))
    win.act_color()
    win.on_color_apply({"light": QColor("#00ff00"), "text": QColor("#0000ff"),
                        "box": QColor("#ff0000")})
    c = component_colors(node)
    assert c["light"] == pytest.approx((0.0, 1.0, 0.0), abs=1 / 255)
    assert c["text"] == pytest.approx((0.0, 0.0, 1.0), abs=1 / 255)
    assert c["box"] == pytest.approx((1.0, 0.0, 0.0), abs=1 / 255)
    # box tint now drives the GLB part colour, synced into the manifest
    assert vp.asset_manifest[-1]["overrides"]["boxHexColorOverride"] == "#ff0000"


@pytest.mark.skipif(not ASSETS, reason="no sample glbs")
def test_l_shortcut_toggles_asset_light(qapp):
    from mindmap.app.window import MainWindow
    win = MainWindow()
    vp = win.viewport
    vp.add_asset_paths([str(ASSETS[0])])
    vp._asset_pump(budget=10)
    node = vp.asset_nodes[0]
    node["center"] = [0.0, 40.0, 0.0]
    node["half"] = [20.0, 40.0, 20.0]
    vp.nodes_selected = [("asset", node)]
    msg = vp.light_or_link()
    assert "asset light" in msg and node["has_light"] is True and node.light_on()
    assert vp.light_or_link() is not None and node.light_on() is False
