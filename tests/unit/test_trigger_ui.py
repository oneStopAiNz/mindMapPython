"""Scene Triggers dialog + zone preview + zone gizmo editing (§6.20 UI) —
offscreen widget tests on a real MainWindow.

No GL context here, so paint is not exercised (the fat-line builder is covered
as pure data); the rule plumbing is: capture-from-camera, form apply, JSON
validation, delete/duplicate, engine re-arm, live preview state, and the
Phase-4 additions — ZoneAdapter gizmo mapping (in-place bbox edits the engine
sees), outliner rows + select bridge, Delete-key removal, selection restore.
"""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest                                     # noqa: E402

from mindmap.app.trigger_ui import TriggerDialog, look_angles   # noqa: E402
from mindmap.game.triggers import norm_triggers   # noqa: E402


def _zone_rule(uid="z1"):
    return norm_triggers([{
        "uid": uid, "on": {"event": "zone", "bbox": {
            "min": [-10.0, -10.0, -10.0], "max": [10.0, 10.0, 10.0]}},
        "do": [{"action": "sfx", "file": "x.wav"}]}])[0]


@pytest.fixture
def win(qapp):
    from mindmap.app.window import MainWindow
    w = MainWindow(boot_scene=False)
    w.viewport.load_boot_scene()
    w.viewport.scene_dir = os.getcwd()
    return w


# ------------------------------------------------------------------- helpers
def test_look_angles_inverse_of_engine_convention():
    # forward -Z -> az 0; -X -> 90 (azimuth 0 = -Z, CCW-positive); wrap-safe
    az, el = look_angles((0.0, 0.0, -1.0))
    assert az == pytest.approx(0.0) and el == pytest.approx(0.0)
    az, _ = look_angles((-1.0, 0.0, 0.0))
    assert az == pytest.approx(90.0)
    az, _ = look_angles((0.0, 0.0, 1.0))
    assert az == pytest.approx(180.0)
    _, el = look_angles((0.0, 0.5, -0.5))
    assert el == pytest.approx(45.0)


# --------------------------------------------------------------------- dialog
def test_add_zone_rule_captures_camera_pose(win):
    c = list(win.viewport.camera.position())
    dlg = TriggerDialog(win)
    dlg._add_zone()
    rules = win.viewport.triggers
    assert len(rules) == 1
    bb = rules[0]["on"]["bbox"]
    cx = (bb["min"][0] + bb["max"][0]) / 2.0
    assert cx == pytest.approx(c[0], abs=0.11)
    assert len(win.engine.rules) == 0             # editor: engine stays cold
    boxes = win.viewport._zone_boxes()
    assert boxes[0].shape == (1, 3)               # exactly one preview box
    assert tuple(round(v, 1) for v in boxes[0][0]) == tuple(
        round(v, 1) for v in c)


def test_form_apply_updates_bbox_and_rejects_bad_json(win):
    dlg = TriggerDialog(win)
    dlg._add_zone()
    dlg.sx.setValue(40.0)
    dlg._apply()
    bb = win.viewport.triggers[0]["on"]["bbox"]
    assert bb["max"][0] - bb["min"][0] == pytest.approx(40.0)
    dlg.actions.setPlainText("[not json")
    dlg._apply()
    assert "actions JSON" in dlg.status.text()
    assert win.viewport.triggers[0]["on"]["bbox"] == bb      # unchanged
    dlg.actions.setPlainText('[{"action": "teleport"}]')
    dlg._apply()
    assert "unknown action" in dlg.status.text()
    assert win.viewport.triggers[0]["on"]["bbox"] == bb


def test_event_rule_video_filter_survives_apply(win):
    dlg = TriggerDialog(win)
    dlg._add_event()
    dlg.actions.setPlainText('[{"action": "sfx", "file": "a.wav"}]')
    dlg.video.setText("clip.mp4")
    dlg._apply()
    assert win.viewport.triggers[0]["on"]["video"] == "clip.mp4"


def test_duplicate_and_delete(win):
    dlg = TriggerDialog(win)
    dlg._add_zone()
    dlg._dup()
    assert [r["uid"] for r in win.viewport.triggers] == ["zone1", "zone1-copy"]
    win.viewport.triggers[1]["enabled"] = False
    dlg.reload()
    dlg.list.setCurrentRow(1)
    assert dlg.enabled.isChecked() is False
    dlg._del()
    assert [r["uid"] for r in win.viewport.triggers] == ["zone1"]
    assert win.engine.rules == []                 # cold until GAME MODE (§6.20b)


def test_selection_sets_preview_focus_and_close_clears(win, qapp):
    dlg = TriggerDialog(win)
    dlg._add_zone()
    dlg.reload()
    dlg.list.setCurrentRow(0)
    assert win.viewport._zone_sel == win.viewport.triggers[0]["uid"]
    assert win.viewport.zone_preview_on is False
    win.viewport.toggle_zone_preview()
    assert win.viewport.zone_preview_on is True   # F7 path (keymap handler)
    dlg.show()
    qapp.processEvents()
    dlg.close()
    assert win.viewport._zone_edit is False
    assert win.viewport._zone_sel is None


def test_act_triggers_single_instance_and_scene_reload(win, qapp):
    win.act_triggers()
    dlg = win._trigger_dlg
    assert isinstance(dlg, TriggerDialog)
    win.act_triggers()
    assert win._trigger_dlg is dlg                # no second dialog
    dlg._add_zone()
    win.viewport.triggers = []                    # external wipe (scene load)
    win._game_scene_loaded()
    assert dlg.list.count() == 0                  # dialog followed the scene


# ------------------------------------------------------------- window wiring
def test_f7_key_toggles_preview(win):
    action = win.keymap.dispatch("F7")
    assert action == "toggle_trigger_preview"
    assert win.viewport.zone_preview_on is True
    win.keymap.dispatch("F7")
    assert win.viewport.zone_preview_on is False


def test_camera_poll_pushes_zone_vis(win):
    dlg = TriggerDialog(win)
    dlg._add_zone()
    win.viewport.triggers[0]["on"]["dwell_ms"] = 0
    win.viewport.triggers[0]["on"]["facing"] = None
    win.engine.set_rules(win.viewport.triggers)
    win.viewport.camera.set_state(list(win.viewport.camera.position()),
                                  list(win.viewport.camera.target))
    win._on_camera_poll(1000.0)
    vis = win.viewport._zone_vis
    assert vis and set(vis.values()) <= {"armed", "visit"}


# ------------------------------------------------------- zone gizmo editing
def test_zone_adapter_maps_center_and_size_in_place():
    from mindmap.render.sceneops import ZoneAdapter
    r = _zone_rule()
    lo_ref = r["on"]["bbox"]["min"]             # same LIST objects mutated
    a = ZoneAdapter(r)
    assert a["pos"] == [0.0, 0.0, 0.0] and a["scale"] == [20.0, 20.0, 20.0]
    assert a["rot"] == [0.0, 0.0, 0.0] and a["_box_y"] == 0.0
    a["pos"] = [5, 6, 7]
    assert r["on"]["bbox"]["min"] == [-5.0, -4.0, -3.0]
    assert r["on"]["bbox"]["max"] == [15.0, 16.0, 17.0]
    a["scale"] = [100, 40, 60]                  # resize about the centre
    assert r["on"]["bbox"]["min"] == [-45.0, -14.0, -23.0]
    assert r["on"]["bbox"]["max"] == [55.0, 26.0, 37.0]
    a["scale"] = [0.0, -3.0, 9.0]               # clamped to MIN_EXTENT
    assert r["on"]["bbox"]["min"][0] < r["on"]["bbox"]["max"][0]
    a["rot"] = [1, 2, 3]                        # discarded: still an AABB
    assert a["rot"] == [0.0, 0.0, 0.0]
    assert r["on"]["bbox"]["min"] is lo_ref


def test_zone_select_adapter_and_engine_aliasing(win):
    r = _zone_rule()
    win.viewport.triggers = [r]
    win.engine.set_rules([r])
    msg = win.viewport._select_at(("zone", r))
    assert "selected zone" in msg
    assert win.viewport._zone_sel == "z1"
    assert win.viewport._sel["adapter"] is not None
    win.viewport._sel["adapter"]["pos"] = [100, 0, 0]
    assert win.engine._zone_rules[0] is r       # in-place edit reaches engine
    assert win.viewport.sel_center() == [100.0, 0.0, 0.0]
    assert win.viewport.sel_top_center() == [100.0, 10.0, 0.0]
    assert win.engine.poll_camera(0.0, [100, 0, 0], [100, 0, -1]) == ["z1"]


def test_zone_select_rejects_non_zone_rule(win):
    ev = norm_triggers([{"on": {"event": "scene.loaded"},
                         "do": [{"action": "sfx", "file": "a.wav"}]}])[0]
    kind_before = win.viewport._sel["kind"]
    assert "not an editable zone" in win.viewport._select_at(("zone", ev))
    assert win.viewport._sel["kind"] == kind_before   # prior sel untouched
    assert win.viewport._zone_sel is None


def test_delete_key_removes_zone_and_rearms_engine(win):
    calls = []
    orig = win.viewport.on_triggers_changed       # window glue (engine re-arm)
    win.viewport.on_triggers_changed = \
        lambda rules: (calls.append(len(rules)), orig(rules))
    r = _zone_rule()
    win.viewport.triggers = [r]
    win.engine.set_rules([r])
    win.viewport._select_at(("zone", r))
    res = win.viewport.delete_selected()
    assert res == ("zone", "z1")
    assert win.viewport.triggers == [] and win.engine.rules == []
    assert calls == [0]                          # glue notified
    assert win.viewport._sel["kind"] is None
    assert win.viewport._zone_sel is None


def test_outliner_lists_and_selects_zones(win):
    from mindmap.app.outliner import OutlinePanel, scene_signature
    r = _zone_rule()
    r["name"] = "Glade"
    win.viewport.triggers = [r]
    panel = OutlinePanel(win.viewport)
    panel._rebuild()
    item = panel._index.get(("zone", "z1"))
    assert item is not None and item.text(3) == "Zone"
    assert item.text(2) == "Glade"
    panel.tree.setCurrentItem(item)              # row click -> viewport sel
    assert win.viewport._sel["kind"] == "zone"
    s0 = scene_signature(win.viewport)
    r["name"] = "Other"
    assert scene_signature(win.viewport) != s0   # rename rebuilds the row
    panel._rebuild()
    assert panel._index[("zone", "z1")].text(2) == "Other"


def test_zone_selection_survives_undo_restore(win):
    r = _zone_rule()
    win.viewport.triggers = [r]
    win.viewport._select_at(("zone", r))
    snap = win.viewport._snapshot()              # gesture scope took it
    snap["sel"] = win.viewport._selection_desc()
    win.viewport._select_at(None)
    assert win.viewport._sel["kind"] is None
    win.viewport._restore_selection(snap["sel"])
    assert win.viewport._sel["kind"] == "zone"
    assert win.viewport._zone_sel == "z1"


def test_zone_thick_data_builder():
    import numpy as np
    from mindmap.app.viewport_diag import _zone_thick_data
    attrs = _zone_thick_data(np.array([[0.0, 0.0, 0.0]]),
                             np.array([[10.0, 10.0, 10.0]]),
                             np.array([[1.0, 0.0, 0.0]], "f4"))
    assert attrs.shape == (72, 11)               # 12 edges x 6 verts
    assert np.isfinite(attrs).all()
    assert set(attrs[:, 6].tolist()) <= {0.0, 1.0}      # in_t endpoint sel
    assert set(attrs[:, 7].tolist()) == {-0.5, 0.5}     # in_s ribbon side
    # every vertex carries the box colour (columns 8..10)
    assert np.allclose(attrs[:, 8:11], np.tile([1.0, 0.0, 0.0], (72, 1)))


def test_zone_thick_shader_compiles_and_paints():
    """Real-GL proof (standalone context, skipped where unavailable): the
    fat-line vertex program compiles and rasterises ~10px edges — offscreen
    widget tests cannot validate GLSL, and glLineWidth>1 would silently no-op
    on NVIDIA, which is exactly why the ribbon shader exists."""
    import numpy as np
    import moderngl
    from mindmap.app.viewport_diag import _FRAG, _ZONE_VERT, _zone_thick_data
    from mindmap.render.matrix import mb
    try:
        ctx = moderngl.create_standalone_context()
    except Exception:
        pytest.skip("no standalone GL context available")
    prog = ctx.program(vertex_shader=_ZONE_VERT, fragment_shader=_FRAG)
    attrs = _zone_thick_data(np.array([[0.0, 0.0, 0.0]]),
                             np.array([[0.2, 0.2, 0.2]]),
                             np.array([[0.2, 1.0, 0.3]], "f4"))
    fbo = ctx.framebuffer(color_attachments=[ctx.texture((64, 64), 4)])
    fbo.use()
    ctx.disable(moderngl.DEPTH_TEST)
    ctx.clear(0.0, 0.0, 0.0, 1.0)
    vbo = ctx.buffer(np.ascontiguousarray(attrs, "f4").tobytes())
    vao = ctx.vertex_array(prog, [(vbo, "3f 3f 1f 1f 3f",
                                  "in_p0", "in_p1", "in_t", "in_s", "in_col")])
    prog["u_mvp"].write(mb(np.eye(4, dtype="f4")))
    prog["u_thick"].value = (0.15, 0.15)         # fat ribbons in NDC units
    vao.render(moderngl.TRIANGLES, vertices=len(attrs))
    px = np.frombuffer(fbo.read(components=4), np.uint8).reshape(64, 64, 4)
    hit = ((px[:, :, 0] > 30) & (px[:, :, 0] < 90)
           & (px[:, :, 1] > 200) & (px[:, :, 2] > 50) & (px[:, :, 2] < 130))
    assert hit.sum() > 200, f"fat lines painted {int(hit.sum())} px"
    # and thicker than plain 1px lines would be across the same box outline
    assert hit.sum() < 64 * 64                   # not flooding the frame
    vao.release()
    vbo.release()
    ctx.release()


# ------------------------------------------------- §6.20b clicks + conditions
def test_add_button_rule_carries_own_box(win):
    dlg = TriggerDialog(win)
    c = list(win.viewport.camera.position())
    dlg._add_button()
    r = win.viewport.triggers[0]
    assert r["uid"] == "btn1" and r["on"]["event"] == "click.zone"
    bb = r["on"]["bbox"]
    assert bb["min"][0] == pytest.approx(c[0] - 60.0, abs=0.11)
    assert dlg.own_box.isChecked() is True       # form reflects the own box
    assert win.engine.rules == []                # cold until GAME MODE


def test_listener_button_switches_to_target(win):
    dlg = TriggerDialog(win)
    dlg._add_button()
    dlg._add_event()                             # overlay.closed preset
    dlg.list.setCurrentRow(1)
    dlg.event.setCurrentIndex(dlg.event.findData("click.zone"))
    dlg.own_box.setChecked(False)
    dlg.target.setText("btn1")
    dlg.actions.setPlainText('[{"action": "sfx", "file": "x.wav"}]')
    dlg._apply()
    r = [x for x in win.viewport.triggers if x["uid"] == "rule2"][0]
    assert r["on"]["target"] == "btn1" and r["on"]["bbox"] is None


def test_condition_rows_roundtrip_and_rejection(win):
    dlg = TriggerDialog(win)
    dlg._add_button()
    dlg._add_event()
    dlg.list.setCurrentRow(1)                    # edit rule2, gated on btn1
    t = win.viewport.topics[0]
    dlg.conds.set_conds([{"cond": "attr", "target": t["uid"],
                          "attr": "visible", "op": "==", "value": True},
                         {"cond": "rule_fired", "rule": "btn1",
                          "want": True}])
    dlg._apply()
    r = [x for x in win.viewport.triggers if x["uid"] == "rule2"][0]
    assert [c["cond"] for c in r["when"]] == ["attr", "rule_fired"]
    # reopening the rule restores BOTH rows (the combo offers btn1 by name)
    dlg.reload()
    dlg.list.setCurrentRow(1)
    assert len(dlg.conds.conds()) == 2
    # an incomplete row is refused, never half-stored
    dlg.conds.set_conds([{"cond": "attr", "target": "", "attr": "visible",
                          "op": "==", "value": True}])
    dlg._apply()
    assert "incomplete" in dlg.status.text()
    r = [x for x in win.viewport.triggers if x["uid"] == "rule2"][0]
    assert len(r["when"]) == 2


def test_rules_only_arm_in_game_mode(win):
    from mindmap.app import gamemode
    dlg = TriggerDialog(win)
    dlg._add_event()
    assert win.engine.rules == []
    gamemode.enter(win)
    try:
        assert len(win.engine.rules) == 1 and win.viewport.game_zones
    finally:
        gamemode.leave(win)
    assert win.engine.rules == [] and not win.viewport.game_zones

