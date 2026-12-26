"""Color-popup tests: per-component colours (spec §3.5) + the slide-queue fix.

Bug report (2026-12-05): applying colours painted every topic component with
one colour, and the popup stayed on screen after Apply.
"""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest

from mindmap.app.slides import PanelSlider
from mindmap.io.scene_json import (component_colors, decode_scene, encode_scene,
                                   rgb01_to_hex, set_component_color)


@pytest.fixture(autouse=True)
def _design_theme(qapp):
    """Geometry assertions run against the 13px design base — pin the theme
    so this module never depends on the developer's live ui.font_px."""
    from mindmap.app import theme
    from mindmap.app.theme import UiSpec
    theme.apply(None, UiSpec())
    yield
    theme.apply(None, UiSpec())


def _topic(base=(0.0, 1.0, 0.0), ovr=None):
    t = {"uid": "t1", "pos": [0.0, 70.0, 0.0], "spawn": [0.0, 70.0, 0.0],
         "rot": [0.0, 0.0, 0.0], "scale": [50.0, 100.0, 50.0],
         "color": list(base), "message": "hi", "light_off": False,
         "light_intensity": 10.0, "text_position": [0.0, 0.0, 0.0]}
    if ovr is not None:
        t["overrides"] = ovr
    return t


# ------------------------------------------------------- component colour model
def test_unset_overrides_follow_the_base_colour():
    t = _topic()
    assert component_colors(t) == {"light": (0.0, 1.0, 0.0),
                                   "text": (0.0, 1.0, 0.0),
                                   "box": (0.0, 1.0, 0.0)}


def test_each_component_colours_independently():
    t = _topic()
    set_component_color(t, "light", (0.0, 0.0, 1.0))
    set_component_color(t, "text", (1.0, 1.0, 0.0))
    c = component_colors(t)
    assert c["light"] == pytest.approx((0.0, 0.0, 1.0))
    assert c["text"] == pytest.approx((1.0, 1.0, 0.0))
    assert c["box"] == pytest.approx((0.0, 1.0, 0.0))     # untouched row keeps base
    assert t["overrides"]["lightHexColorOverride"] == "#0000ff"
    assert t["overrides"]["textHexColorOverride"] == "#ffff00"


def test_box_row_keeps_the_base_colour_in_sync():
    t = _topic()
    set_component_color(t, "box", (1.0, 0.0, 0.0))
    assert list(t["color"]) == pytest.approx([1.0, 0.0, 0.0])
    assert t["overrides"]["boxHexColorOverride"] == "#ff0000"


def test_unknown_component_rejected():
    with pytest.raises(ValueError):
        set_component_color(_topic(), "shadow", (1.0, 0.0, 0.0))


def test_rgb_forms_all_land_on_the_same_component():
    t = _topic()
    set_component_color(t, "text", (1.0, 0.0, 0.0))
    set_component_color(t, "text", "#ff0000")
    assert component_colors(t)["text"] == pytest.approx((1.0, 0.0, 0.0), abs=1 / 255)


class _Uniform:
    def __init__(self):
        self.value = None


class _Prog:
    def __init__(self):
        self.u = {}

    def __getitem__(self, k):
        return self.u.setdefault(k, _Uniform())


class _PaintStub:
    """Just enough Viewport for the light pass: topics + the two programs."""

    def __init__(self, topics):
        self.topics = topics
        self.p_lambert, self.p_text = _Prog(), _Prog()


def test_point_light_uniform_uses_the_light_row():
    """The render side of the mapping: the Light row tints the topic's point
    light, not the box/text colour."""
    from mindmap.app.viewport_paint import PaintMixin
    from mindmap.spec_constants import TOPIC

    t = _topic()
    set_component_color(t, "light", (0.0, 0.0, 1.0))
    set_component_color(t, "box", (1.0, 0.0, 0.0))
    stub = _PaintStub([t])
    PaintMixin._paint_topic_lights(stub)
    assert stub._pl_col[0] == pytest.approx(
        tuple(c * TOPIC.light_intensity for c in (0.0, 0.0, 1.0)))


def test_roundtrip_preserves_three_distinct_colours():
    t = _topic()
    set_component_color(t, "light", (0.0, 0.0, 1.0))
    set_component_color(t, "text", (1.0, 1.0, 0.0))
    set_component_color(t, "box", (1.0, 0.0, 0.0))
    state = {"topics": [t], "links": [], "fillers": [],
             "camera": {"position": [0.0, 200.0, -400.0], "rotation": [0.0, 0.0, 0.0]},
             "target": [0.0, 0.0, 0.0]}
    back = decode_scene(encode_scene(state))["topics"][0]
    c = component_colors(back)
    assert c["light"] == pytest.approx((0.0, 0.0, 1.0))
    assert c["text"] == pytest.approx((1.0, 1.0, 0.0))
    assert c["box"] == pytest.approx((1.0, 0.0, 0.0), abs=1 / 255)


# --------------------------------------------------------------------- slider
class _FakePanel:
    def __init__(self, x=0, y=0):
        self._x, self._y = x, y
        self.shown = self.hidden = 0

    def x(self):
        return self._x

    def move(self, x, y):
        self._x, self._y = x, y

    def show(self):
        self.shown += 1

    def hide(self):
        self.hidden += 1


def _run(slider, ticks=50):
    for _ in range(ticks):
        if not slider.step_once():
            break
    return slider


def test_every_queued_panel_gets_its_own_target():
    """The regression: one shared target slot made the last _slide() call win,
    so Apply closed the text popup and left the color popup on screen."""
    s = PanelSlider(step=24)
    color, text = _FakePanel(x=33), _FakePanel(x=336)
    s.go(color, -240, 66)
    s.go(text, -360, 93)          # used to clobber the color panel's target
    _run(s)
    assert (color.x(), color._y) == (-240, 66)
    assert (text.x(), text._y) == (-360, 93)
    assert not s.busy


def test_parked_panel_hides_and_reopening_shows():
    s = PanelSlider(step=100)
    p = _FakePanel(x=33)
    s.go(p, -240, 66)
    _run(s)
    assert p.hidden == 1 and p.x() == -240
    s.go(p, 33, 66)
    assert p.shown == 1           # shown up-front so the slide is visible
    _run(s)
    assert p.x() == 33 and p.hidden == 1


def test_slide_never_overshoots():
    """Linear steps clamp at the exact target x — no jitter past the edge."""
    s = PanelSlider(step=24)
    p = _FakePanel(x=0)
    s.go(p, 33, 66)
    steps = 0
    while s.busy and steps < 20:
        s.step_once()
        steps += 1
    assert p.x() == 33


def test_panel_geometry_rescales_with_theme_font(qapp):
    """ui.font_px rescales the sliding panels AND clamps them inside the
    viewport (2026-12-26 overflow fix): the 13px design stays on the
    historical literals, bigger fonts grow the cards but never past the
    screen — the old hard-coded 210×330 geometry used to run off-display."""
    from mindmap.app import theme
    from mindmap.app.theme import UiSpec
    from mindmap.app.window import MainWindow
    theme.apply(None, UiSpec())               # force the 13px design base
    win = MainWindow()
    try:
        assert (win.color_panel.width(), win.color_panel.height(),
                win.color_panel.x()) == (210, 330, -240)
        assert win.panel_open("color") == (33, 66)
        vp = win.viewport
        theme.apply(None, UiSpec(font_px=26))
        win.apply_panel_metrics()
        assert win.color_panel.width() == 420          # still fits the width
        assert win.panel_parked("color")[0] <= -428    # fully off the left edge
        assert win.color_panel.height() <= vp.height() - 16
        assert win.text_panel.height() <= vp.height() - 16   # clamped, not off-screen
        ox, _oy = win.panel_open("text")
        assert ox + win.text_panel.width() <= vp.width()
        theme.apply(None, UiSpec(font_px=48))          # the new ceiling works
        win.apply_panel_metrics()
        assert win.color_panel.width() == min(round(210 * 48 / 13), vp.width() - 16)
        assert win.color_panel.height() <= vp.height() - 16
        assert win.tone_panel.height() <= vp.height() - 16
    finally:
        theme.apply(None, UiSpec())
        win.apply_panel_metrics()
        win.deleteLater()


# ------------------------------------------------------------- the Qt panel/api
pytest.importorskip("PySide6")


def test_color_panel_rows_are_independent(qapp):
    from PySide6.QtGui import QColor
    from PySide6.QtWidgets import QPushButton

    from mindmap.app.dialogs import ColorPanel
    applied, changed = [], []
    panel = ColorPanel(applied.append, lambda: None,
                       lambda kind, c: changed.append((kind, c.name())))
    panel.set_colors({"light": QColor("#0000ff"), "text": QColor("#00ff00"),
                      "box": QColor("#ff0000")})
    assert panel.swatches["text"].styleSheet().endswith("#00ff00;")

    picked = QColor("#123456")
    monkey = pytest.MonkeyPatch()
    monkey.setattr("mindmap.app.dialogs.QColorDialog.getColor",
                   lambda current, parent=None: picked)
    try:
        panel.swatches["box"].click()                 # only the box row changes
        panel.findChild(QPushButton, "apply").click()
    finally:
        monkey.undo()
    assert changed == [("box", "#123456")]
    assert len(applied) == 1
    assert applied[0]["box"].name() == "#123456"      # Apply carries every row
    assert applied[0]["light"].name() == "#0000ff"
    assert applied[0]["text"].name() == "#00ff00"


def test_main_window_apply_closes_popup_and_maps_colours(qapp):
    from PySide6.QtGui import QColor

    from mindmap.app.window import MainWindow
    win = MainWindow()
    win.viewport.topics = [{"uid": "t1", "pos": [0.0, 70.0, 0.0],
                            "rot": [0.0, 0.0, 0.0], "scale": [50.0, 100.0, 50.0],
                            "color": [1.0, 0.0, 0.0], "message": "",
                            "light_off": True, "_box_y": -20.0}]
    win.viewport.selected_uid = "t1"
    t = win.viewport.topics[0]

    win.act_color()
    assert win.color_panel.isVisibleTo(win.viewport)
    win.on_color_apply({"light": QColor("#0000ff"), "text": QColor("#00ff00"),
                        "box": QColor("#ff00ff")})
    c = component_colors(t)
    assert c["light"] == pytest.approx((0.0, 0.0, 1.0))
    assert c["text"] == pytest.approx((0.0, 1.0, 0.0))
    assert list(t["color"]) == pytest.approx([1.0, 0.0, 1.0])   # box -> base

    for _ in range(40):                       # finish the close slide
        win._slide_step()
    assert not win.color_panel.isVisibleTo(win.viewport)   # the reported bug
    assert win.color_panel.x() == -240

    # Cancel path: revert the live previews taken from before the popup opened
    win.act_color()
    win.on_color_change("text", QColor("#000000"))
    assert component_colors(t)["text"] == pytest.approx((0.0, 0.0, 0.0))
    win.on_color_cancel()
    assert component_colors(t)["text"] == pytest.approx((0.0, 1.0, 0.0))


def test_color_apply_defers_gl_work_to_paint(qapp):
    """Regression (D24 guard): Apply used to run _rebuild_dynamic() from the
    button handler, i.e. with the context not current — that corrupted the
    post-chain quad VAO and killed SAO after the next load. Colours are
    per-frame uniforms, so no geometry rebuild may happen here at all."""
    from PySide6.QtGui import QColor

    from mindmap.app.window import MainWindow
    win = MainWindow()
    win.viewport.selected_uid = win.viewport.topics[0]["uid"]
    calls = []
    win.viewport._rebuild_dynamic = lambda *a: calls.append(a)
    win.act_color()
    win.on_color_apply({"light": QColor("#0000ff"), "text": QColor("#ffff00"),
                        "box": QColor("#ff0000")})
    assert calls == []


def test_saved_scene_keeps_the_applied_overrides(qapp):
    from PySide6.QtGui import QColor

    from mindmap.app.window import MainWindow
    win = MainWindow()
    t = win.viewport.topics[0]
    win.viewport.selected_uid = t["uid"]
    base_hex = rgb01_to_hex(t["color"])
    win.act_color()
    win.on_color_apply({"light": QColor("#000000"), "text": QColor("#ffffff"),
                        "box": QColor(base_hex)})
    saved = win.viewport.save_state()          # already web-encoded
    tb = next(x for x in saved["topics"] if x["uid"] == t["uid"])
    assert tb["topicBox"]["lightHexColorOverride"] == "#000000"
    assert tb["topicBox"]["textHexColorOverride"] == "#ffffff"
    assert tb["topicBox"]["boxHexColorOverride"] == base_hex


# --------------------------- asset mode: the Box row is hidden for assets
def test_color_panel_asset_mode_hides_the_box_row(qapp):
    """Assets have no box; their tone lives in the Tone popup ('b',
    test_tone_popup.py) — the colour panel keeps only Light + Text there."""
    from mindmap.app.dialogs import ColorPanel
    panel = ColorPanel(lambda s: None, lambda: None, None)
    panel.set_mode("asset")
    assert not panel.swatches["box"].isVisibleTo(panel)   # assets have no box
    assert panel.swatches["light"].isVisibleTo(panel)
    snap = panel.snapshot()
    assert set(snap) == {"light", "text", "box"}          # colour snapshot only
    panel.set_mode("color")                               # topic popup restores
    assert panel.swatches["box"].isVisibleTo(panel)


def test_c_popup_on_asset_stays_a_colour_popup(qapp):
    """Regression guard for the tone move: the C popup on an asset must still
    write Light/Text overrides, must NOT touch brightness, and Cancel restores
    exactly. (Tone sliders live in test_tone_popup.py.)"""
    from PySide6.QtGui import QColor

    from mindmap.app.window import MainWindow
    from mindmap.render.gizmo import TransformAdapter
    win = MainWindow()
    vp = win.viewport
    node = {"uid": "a1", "kind": "glb", "file": "fake.glb", "name": "Fake",
            "state": "pending", "visible": True, "cullable": True,
            "transform": {"position": [0.0] * 3, "rotation": [0.0] * 3,
                          "scale": [100.0] * 3},
            "message": "", "has_light": False, "light_off": False,
            "brightness": 2.0, "text_size": 1.0, "text_offset": [0.0] * 3,
            "text_rotation": [0.0] * 3, "color": [1.0, 1.0, 1.0],
            "overrides": {}, "subscene": ""}
    from mindmap.entities import AssetEntity
    node = AssetEntity(node)
    vp.asset_nodes.append(node)
    vp._set_selection("asset", node, None, None, adapter=TransformAdapter(node))
    win.act_color()
    assert win.color_panel.asset_mode
    win.on_color_apply({"light": QColor("#00ff00"), "text": QColor("#0000ff"),
                        "box": QColor("#ff0000")})
    assert node["brightness"] == pytest.approx(2.0)       # colour apply ≠ tone
    entry = next(x for x in vp.asset_manifest if x.get("uid") == "a1")
    assert entry["overrides"]["boxHexColorOverride"] == "#ff0000"
