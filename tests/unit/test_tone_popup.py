"""Tone popup tests ('b' -> brightness/gamma/contrast/saturation for assets).

Covers the dialog's contract: assets only, live preview writes onto the STORED
entity, Apply persists to node + manifest + scene.json, Cancel reverts, the
panel loads stored values silently, and all four sliders neutral at 1.0 so old
scenes (no keys) render exactly as before.
"""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest

pytest.importorskip("PySide6")

from mindmap.entities import AssetEntity, tone_vec


def _fake_asset(kind="glb", uid="a1", **tone):
    ent = AssetEntity(
        {"uid": uid, "kind": kind, "file": "fake." + ("ply" if kind == "splat"
                                                      else "glb"),
         "name": "Fake", "state": "pending", "visible": True, "cullable": True,
         "transform": {"position": [0.0] * 3, "rotation": [0.0] * 3,
                       "scale": [100.0] * 3},
         "message": "", "has_light": False, "light_off": False,
         "text_size": 1.0, "text_offset": [0.0] * 3, "text_rotation": [0.0] * 3,
         "color": [1.0, 1.0, 1.0], "overrides": {}, "subscene": ""})
    ent.update(tone)
    return ent


def _select_asset(win, node):
    from mindmap.render.gizmo import TransformAdapter
    win.viewport.asset_nodes.append(node)
    win.viewport._set_selection("asset", node, None, None,
                                adapter=TransformAdapter(node))
    return win.viewport


# --------------------------------------------------------------------- panel
def test_tone_panel_loads_neutral_and_reports(qapp):
    from mindmap.app.tone_popup import TonePanel
    changed = []
    panel = TonePanel(lambda s: None, lambda: None, changed.append)
    assert panel.snapshot() == {"brightness": 1.0, "gamma": 1.0,
                                "contrast": 1.0, "saturation": 1.0}
    panel.set_tone((1.8, 0.6, 1.25, 0.0))
    assert panel.snapshot() == pytest.approx(
        {"brightness": 1.8, "gamma": 0.6, "contrast": 1.25, "saturation": 0.0})
    assert changed == []                                   # loading is silent
    panel.sliders["gamma"].setValue(0.9 * 100)
    assert changed and "gamma" in changed[-1]
    assert panel.vals["gamma"].text() == "0.90"


def test_missing_tone_keys_read_neutral():
    """Old scenes / web entries: no keys at all -> tone_vec is all 1.0."""
    assert tone_vec({}) == (1.0, 1.0, 1.0, 1.0)
    assert tone_vec({"brightness": 2.0}) == (2.0, 1.0, 1.0, 1.0)


# ---------------------------------------------------------------------- glue
def test_tone_apply_previews_cancels_and_persists(qapp):
    from mindmap.app.window import MainWindow
    win = MainWindow()
    node = _fake_asset(brightness=1.0)
    vp = _select_asset(win, node)

    win.act_tone()
    assert win.tone_panel.isVisibleTo(vp)
    assert win.tone_panel.snapshot() == {"brightness": 1.0, "gamma": 1.0,
                                         "contrast": 1.0, "saturation": 1.0}
    win.on_tone_change({"brightness": 2.5, "gamma": 1.4,
                        "contrast": 1.1, "saturation": 0.7})    # live scrub
    assert node["brightness"] == pytest.approx(2.5)
    assert node["gamma"] == pytest.approx(1.4)
    win.on_tone_cancel()
    assert tone_vec(node) == pytest.approx((1.0, 1.0, 1.0, 1.0))  # full revert

    win.act_tone()
    win.tone_panel.sliders["saturation"].setValue(160)
    win.on_tone_apply(win.tone_panel.snapshot())
    assert node["saturation"] == pytest.approx(1.6)
    entry = next(x for x in vp.asset_manifest if x.get("uid") == "a1")
    assert entry["saturation"] == pytest.approx(1.6)          # manifest in sync
    saved = win.viewport.save_state()                         # ... scene.json
    e = next(x for x in saved["assets"] if x.get("uid") == "a1")
    assert (e["brightness"], e["gamma"], e["contrast"],
            e["saturation"]) == pytest.approx((1.0, 1.0, 1.0, 1.6))
    win.act_tone()                                            # reload on reopen
    assert win.tone_panel.sliders["saturation"].value() == 160


def test_tone_opens_for_splat_assets_too(qapp):
    from mindmap.app.window import MainWindow
    win = MainWindow()
    node = _fake_asset(kind="splat", uid="s1", gamma=1.3)
    _select_asset(win, node)
    win.act_tone()
    assert win.tone_panel.sliders["gamma"].value() == 130
    win.on_tone_apply({"brightness": 0.5, "gamma": 1.3,
                       "contrast": 1.0, "saturation": 1.0})
    assert node["brightness"] == pytest.approx(0.5)


def test_tone_refuses_topics_and_nothing_selected(qapp):
    from mindmap.app.window import MainWindow
    win = MainWindow()
    t = win.viewport.topics[0]
    win.viewport.selected_uid = t["uid"]
    win.viewport._set_selection("topic", t, t["uid"], None)
    win.act_tone()
    assert "tone needs a GLB/splat asset" in win.statusBar().currentMessage()
    for k in ("brightness", "gamma", "contrast", "saturation"):
        assert k not in t                                   # topics untouched


def test_each_tone_drag_is_its_own_undo_step_and_dismiss_never_leaks(qapp):
    """The undo-stack contract: press opens one scope, release commits it as
    one step (NO Apply needed), the scope closes again — so undo is live while
    the popup is open, dismissing the popup strands nothing, and each gesture
    undoes separately."""
    from mindmap.app.window import MainWindow
    win = MainWindow()
    node = _fake_asset()
    vp = _select_asset(win, node)
    full = {"gamma": 1.0, "contrast": 1.0, "saturation": 1.0}

    win.act_tone()
    win.on_tone_press()
    win.on_tone_change({"brightness": 2.0, **full})
    win.on_tone_release({"brightness": 2.0, **full})
    assert vp.can_undo() and not win._edit_open

    win.on_tone_press()
    win.on_tone_change({"brightness": 2.0, "gamma": 1.0, "contrast": 1.0,
                        "saturation": 0.5})
    win.on_tone_release({"brightness": 2.0, "gamma": 1.0, "contrast": 1.0,
                         "saturation": 0.5})

    win._close_popups()              # dismissed WITHOUT apply/cancel
    assert not win._edit_open and vp._hist_depth == 0
    assert vp.undo()                 # gesture 2 back
    n = vp.asset_nodes[0]
    assert n["saturation"] == pytest.approx(1.0)
    assert n["brightness"] == pytest.approx(2.0)   # gesture 1 still there
    assert vp.undo()                 # gesture 1 back
    assert tone_vec(vp.asset_nodes[0]) == pytest.approx((1.0,) * 4)
    assert vp.redo() and vp.asset_nodes[0]["brightness"] == pytest.approx(2.0)


def test_keyboard_only_tone_edits_apply_as_one_step(qapp):
    """Arrow-key nudges never fire press/release; Apply must still commit them
    (scope opened lazily by on_tone_change) — one step, no empty pushes."""
    from mindmap.app.window import MainWindow
    win = MainWindow()
    node = _fake_asset()
    vp = _select_asset(win, node)
    win.act_tone()
    win.on_tone_change({"brightness": 1.3, "gamma": 1.0, "contrast": 1.0,
                        "saturation": 1.0})
    win.on_tone_apply(win.tone_panel.snapshot())
    assert vp.can_undo() and not win._edit_open
    win.act_tone()
    win.on_tone_apply(win.tone_panel.snapshot())     # nothing touched again
    n = len(vp.undo_stack)
    win.on_tone_apply(win.tone_panel.snapshot())     # no-ops push nothing
    assert len(vp.undo_stack) == n
    assert vp.undo()
    assert tone_vec(vp.asset_nodes[0]) == pytest.approx((1.0,) * 4)
