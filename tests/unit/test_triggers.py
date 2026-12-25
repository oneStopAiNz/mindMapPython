"""Scene trigger engine (mindmap/game/triggers.py §6.20) — Qt-free rules.

Covers the schema sanitiser, event matching (natural overlay ends, once /
cooldown), zone visit semantics (dwell, facing cone wrap, re-arm on exit),
the click events + 'when' gate conditions (§6.20b) and the scene.json
additive round-trip. The window-side action glue is exercised through a real
offscreen MainWindow at the bottom.
"""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest                                     # noqa: E402

from mindmap.game.triggers import (TriggerEngine, facing_angle_deg,          # noqa: E402
                                   norm_triggers)
from mindmap.io.scene_json import decode_scene, encode_scene                  # noqa: E402

BBOX = {"min": [-10.0, -10.0, -10.0], "max": [10.0, 10.0, 10.0]}


def _rule(video=None, dwell_ms=None, facing=None, bbox=None, exit=None,
          event="overlay.closed", once=False, cooldown_ms=0):
    on = {"event": event}
    for k, v in (("video", video), ("dwell_ms", dwell_ms), ("facing", facing),
                 ("bbox", bbox), ("exit", exit)):
        if v is not None:
            on[k] = v
    return {"uid": "r", "once": once, "cooldown_ms": cooldown_ms, "on": on,
            "do": [{"action": "sfx", "file": "a.wav"}]}


# ------------------------------------------------------------ norm_triggers
def test_norm_total_on_garbage():
    assert norm_triggers(None) == []
    assert norm_triggers("x") == []
    assert norm_triggers([{}, {"on": None}, 7]) == []
    assert norm_triggers([{"on": {"event": "bogus"}, "do": [{"action": "sfx",
                                                             "file": "x"}]}]) == []
    assert norm_triggers([{"on": {"event": "scene.loaded"}, "do": []}]) == []
    # unknown action entries drop; nothing valid left -> rule drops
    out = norm_triggers([{"on": {"event": "scene.loaded"},
                          "do": [{"action": "teleport"}]}])
    assert out == []


def test_norm_defaults_and_shape():
    out = norm_triggers([{"on": {"event": "zone", "bbox": BBOX,
                                 "dwell_ms": "400"},
                          "do": [{"action": "ambient", "file": "f.ogg",
                                  "volume": 5.0}]}])
    assert len(out) == 1
    r = out[0]
    assert r["uid"] == "trig0" and r["enabled"] is True
    assert r["on"]["dwell_ms"] == 400.0 and r["on"]["exit"] is False
    assert r["do"][0]["volume"] == 1.0                  # clamped
    assert r["cooldown_ms"] == 0.0 and r["once"] is False


def test_norm_bbox_and_path_shapes():
    assert norm_triggers([{"on": {"event": "zone",
                                  "bbox": {"min": [1, 1, 1], "max": [0, 5, 5]}},
                           "do": [{"action": "sfx", "file": "x"}]}]) == []
    r = norm_triggers([{"on": {"event": "zone", "bbox": BBOX},
                        "do": [{"action": "load_snapshot",
                                "path": "shots\\s.png"}]}])[0]
    assert r["do"][0]["path"] == "shots/s.png"          # posix-normalised
    # ambient with an empty file is legal (= stop); sfx without a file is not
    assert norm_triggers([{"on": {"event": "scene.loaded"},
                           "do": [{"action": "ambient", "file": ""}]}])
    assert norm_triggers([{"on": {"event": "scene.loaded"},
                           "do": [{"action": "sfx", "file": ""}]}]) == []


# ---------------------------------------------------------------- event rules
def _engine_with(log=None, **rule_kw):
    calls = []

    def act(a, rule, payload):
        calls.append((a["action"], payload))
    eng = TriggerEngine(actions={"sfx": act, "other": act}, log=log)
    eng.set_rules(norm_triggers([_rule(**rule_kw)]))
    return eng, calls


def test_event_matching_and_video_filter():
    eng, calls = _engine_with(video="intro.mp4")
    assert eng.feed_event("overlay.closed", {"reason": "aborted"}) == []
    assert eng.feed_event("overlay.started", {"video": "x.mp4"}) == []
    assert calls == []                                   # no matches yet
    fired = eng.feed_event("overlay.closed", {"video": "C:/clips/INTRO.MP4"})
    assert fired == ["r"] and calls[0][1]["video"].endswith("INTRO.MP4")
    eng, calls = _engine_with(video="intro.mp4")
    assert eng.feed_event("overlay.closed", {"video": "other.mp4"}) == []
    assert eng.feed_event("overlay.closed", {}) == []    # payload-less miss


def test_once_and_cooldown():
    eng, calls = _engine_with()
    assert eng.feed_event("overlay.closed", {}, now_ms=0.0) == ["r"]
    assert eng.feed_event("overlay.closed", {}, now_ms=10.0) == ["r"]  # no cooldown
    eng, calls = _engine_with(cooldown_ms=1000)
    assert eng.feed_event("overlay.closed", {}, now_ms=0.0) == ["r"]
    assert eng.feed_event("overlay.closed", {}, now_ms=500.0) == []
    assert eng.feed_event("overlay.closed", {}, now_ms=1100.0) == ["r"]
    eng, calls = _engine_with(once=True)
    assert eng.feed_event("overlay.closed", {}, now_ms=0.0) == ["r"]
    assert eng.feed_event("overlay.closed", {}, now_ms=9e6) == []


def test_disabled_rule_and_action_errors():
    eng = TriggerEngine(actions={})
    rules = norm_triggers([_rule()])
    rules[0]["enabled"] = False
    eng.set_rules(rules)
    assert eng.feed_event("overlay.closed", {}) == []   # filtered out


def test_action_exception_is_logged_not_raised():
    logs = []

    def boom(a, rule, payload):
        raise RuntimeError("device on fire")
    eng = TriggerEngine(actions={"sfx": boom}, log=logs.append)
    eng.set_rules(norm_triggers([_rule()]))
    assert eng.feed_event("overlay.closed", {}) == ["r"]   # fired, error caught
    assert any("device on fire" in m for m in logs)


# --------------------------------------------------------------------- zones
def test_zone_dwell_and_rearm():
    eng, calls = _engine_with(event="zone", bbox=BBOX, dwell_ms=500)
    in_, look = [0.0, 0.0, 0.0], [0.0, 0.0, -1.0]
    assert eng.poll_camera(0.0, in_, look) == []        # dwell starts
    assert eng.poll_camera(400.0, in_, look) == []
    assert eng.poll_camera(600.0, in_, look) == ["r"]   # 600 >= dwell
    assert eng.poll_camera(700.0, in_, look) == []      # once per visit
    assert eng.poll_camera(800.0, [500.0, 0.0, 0.0], look) == []   # leave: re-arm
    assert eng.poll_camera(900.0, in_, look) == []      # fresh dwell
    assert eng.poll_camera(1600.0, in_, look) == ["r"]  # re-entered


def test_zone_facing_cone_and_wrap():
    # looking -Z == azimuth 0; a 25-deg tolerance must reject a 90-deg look
    assert facing_angle_deg((0, 0, -1), 0.0) == pytest.approx(0.0)
    assert facing_angle_deg((-1, 0, 0), 0.0) == pytest.approx(90.0)
    assert facing_angle_deg((0, 0, -1), 350.0) == pytest.approx(10.0)
    assert facing_angle_deg((0, 1, 0), 0.0) == pytest.approx(90.0)   # pitch too
    eng, _ = _engine_with(event="zone", bbox=BBOX,
                          facing={"azimuth_deg": 350, "tolerance_deg": 25},
                          dwell_ms=0)
    assert eng.poll_camera(0.0, [0, 0, 0], [0, 0, -1]) == ["r"]   # wrap-safe
    eng, _ = _engine_with(event="zone", bbox=BBOX,
                          facing={"azimuth_deg": 0, "tolerance_deg": 25},
                          dwell_ms=0)
    assert eng.poll_camera(0.0, [0, 0, 0], [1, 0, 0]) == []       # +X look: 90 deg


def test_zone_facing_loss_restarts_dwell():
    eng, _ = _engine_with(event="zone", bbox=BBOX,
                          facing={"azimuth_deg": 0, "tolerance_deg": 25},
                          dwell_ms=500)
    assert eng.poll_camera(0.0, [0, 0, 0], [0, 0, -1]) == []      # clock at 0
    assert eng.poll_camera(300.0, [0, 0, 0], [1, 0, 0]) == []     # turns: clock resets
    assert eng.poll_camera(400.0, [0, 0, 0], [0, 0, -1]) == []    # 100 < 500
    assert eng.poll_camera(850.0, [0, 0, 0], [0, 0, -1]) == ["r"]  # 550 >= 500


def test_zone_exit_rule_fires_leaving_after_visit():
    eng, calls = _engine_with(event="zone", bbox=BBOX, dwell_ms=100, exit=True)
    assert eng.poll_camera(0.0, [0, 0, 0], [0, 0, -1]) == []
    assert eng.poll_camera(200.0, [0, 0, 0], [0, 0, -1]) == []   # visit done (enter off)
    assert eng.poll_camera(300.0, [500, 0, 0], [0, 0, -1]) == ["r"]   # left -> fire
    assert calls[0][1]["edge"] == "exited"


def test_poll_wanted_only_for_zones():
    eng, _ = _engine_with()                      # overlay event rule
    assert eng.poll_wanted() is False
    eng.set_rules(norm_triggers([_rule(event="zone", bbox=BBOX)]))
    assert eng.poll_wanted() is True


def test_zone_vis_phases_for_preview():
    eng, _ = _engine_with(event="zone", bbox=BBOX, dwell_ms=100, cooldown_ms=500)
    assert eng.zone_vis(0.0)["r"] == "armed"
    eng.poll_camera(0.0, [0, 0, 0], [0, 0, -1])
    assert eng.zone_vis(50.0)["r"] == "inside"       # dwell accumulating
    eng.poll_camera(150.0, [0, 0, 0], [0, 0, -1])    # visit completes + fires
    assert eng.zone_vis(200.0)["r"] == "cool"        # in cooldown
    assert eng.zone_vis(700.0)["r"] == "visit"       # cooldown over, still in
    assert eng.state_for("r")["visit"] is True
    assert eng.state_for("nope") is None


# ------------------------------------------------------------------- clicks
def test_norm_click_events_and_subject_filters():
    out = norm_triggers([
        {"uid": "a", "on": {"event": "click.object"},
         "do": [{"action": "sfx", "file": "x"}]},
        {"uid": "b", "on": {"event": "click.zone", "target": "Gate"},
         "do": [{"action": "sfx", "file": "x"}]},
        # a click.zone with NEITHER its own box nor a listener target is dead
        {"uid": "c", "on": {"event": "click.zone"},
         "do": [{"action": "sfx", "file": "x"}]},
    ])
    assert [r["uid"] for r in out] == ["a", "b"]
    assert out[0]["on"]["target"] is None
    assert out[1]["on"]["target"] == "gate"            # casefolded, like video
    assert out[1]["on"]["bbox"] is None                # listener, not a button


def test_click_events_match_own_box_and_targets():
    calls = []
    eng = TriggerEngine(actions={"sfx": lambda a, r, p: calls.append(r["uid"])})
    eng.set_rules(norm_triggers([
        {"uid": "btn", "on": {"event": "click.zone", "bbox": BBOX},
         "do": [{"action": "sfx", "file": "x"}]},
        {"uid": "pair", "on": {"event": "click.zone", "target": "btn"},
         "do": [{"action": "sfx", "file": "x"}]},
        {"uid": "anyobj", "on": {"event": "click.object"},
         "do": [{"action": "sfx", "file": "x"}]},
        {"uid": "drgn", "on": {"event": "click.object", "target": "drgn"},
         "do": [{"action": "sfx", "file": "x"}]},
    ]))
    assert eng.feed_event("click.zone", {"zone": "btn", "name": "Gate"}) \
        == ["btn", "pair"]
    assert eng.feed_event("click.zone", {"zone": "other", "name": "x"}) == []
    assert eng.feed_event("click.object", {"target": "t9", "name": "a hero"}) \
        == ["anyobj"]
    assert eng.feed_event("click.object", {"target": "drgn", "name": ""}) \
        == ["anyobj", "drgn"]


# -------------------------------------------------------------- conditions
def test_norm_conditions_are_total():
    out = norm_triggers([
        {"on": {"event": "scene.loaded"}, "do": [{"action": "sfx",
                                                  "file": "x"}],
         "when": [{"cond": "rule_fired", "rule": "intro"},
                  {"cond": "rule_fired"},                      # no rule: drop
                  {"cond": "bogus"},                           # drop
                  {"cond": "attr", "target": "g", "attr": "visible",
                   "op": "~~", "value": True},                 # bad op: drop
                  "junk"]}])
    assert out[0]["when"] == [{"cond": "rule_fired", "rule": "intro",
                               "want": True}]
    # rules WITHOUT conditions carry no 'when' key at all (byte-stable saves)
    plain = norm_triggers([{"on": {"event": "scene.loaded"},
                            "do": [{"action": "sfx", "file": "x"}]}])[0]
    assert "when" not in plain


def test_condition_rule_fired_gates_the_fire():
    calls = []
    eng = TriggerEngine(actions={"sfx": lambda a, r, p: calls.append(r["uid"])})
    eng.set_rules(norm_triggers([
        {"uid": "intro", "on": {"event": "scene.loaded"},
         "do": [{"action": "sfx", "file": "i"}]},
        {"uid": "gated", "on": {"event": "overlay.closed"},
         "when": [{"cond": "rule_fired", "rule": "intro"}],
         "do": [{"action": "sfx", "file": "g"}]},
        {"uid": "notyet", "on": {"event": "overlay.closed"},
         "when": [{"cond": "rule_fired", "rule": "intro", "want": False}],
         "do": [{"action": "sfx", "file": "n"}]},
    ]))
    assert eng.feed_event("overlay.closed", {}) == ["notyet"]   # intro pending
    assert eng.feed_event("scene.loaded", {}) == ["intro"]
    assert eng.feed_event("overlay.closed", {}) == ["gated"]    # intro fired now


def test_condition_attr_blocks_consume_nothing():
    seen = {"visible": False}
    calls = []
    eng = TriggerEngine(actions={"sfx": lambda a, r, p: calls.append(1)},
                        observe=lambda t, a: seen.get(a))
    eng.set_rules(norm_triggers([
        {"uid": "r", "once": True, "on": {"event": "scene.loaded"},
         "when": [{"cond": "attr", "target": "gate", "attr": "visible",
                   "op": "==", "value": True}],
         "do": [{"action": "sfx", "file": "x"}]}]))
    assert eng.feed_event("scene.loaded", {}) == []         # blocked, once kept
    seen["visible"] = True
    assert eng.feed_event("scene.loaded", {}) == ["r"]      # fires when it holds
    assert eng.feed_event("scene.loaded", {}) == []         # once now consumed
    # no observer at all = gate can never hold (engine stays Qt-free & safe)
    eng2 = TriggerEngine(actions={})
    eng2.set_rules(norm_triggers([
        {"uid": "r", "on": {"event": "scene.loaded"},
         "when": [{"cond": "attr", "target": "g", "attr": "visible",
                   "op": "==", "value": True}],
         "do": [{"action": "sfx", "file": "x"}]}]))
    assert eng2.feed_event("scene.loaded", {}) == []


def test_condition_colours_compare_across_spellings():
    eng = TriggerEngine(actions={"sfx": lambda a, r, p: None},
                        observe=lambda t, a: [1.0, 0.0, 0.0])
    rules = norm_triggers([
        {"uid": "hex", "on": {"event": "scene.loaded"},
         "when": [{"cond": "attr", "target": "t", "attr": "color",
                   "op": "==", "value": "#ff0000"}],
         "do": [{"action": "sfx", "file": "x"}]}])
    eng.set_rules(rules)
    assert eng.feed_event("scene.loaded", {}) == ["hex"]


def test_zone_condition_block_keeps_armed_and_previews_wait():
    flag = {"on": False}
    calls = []
    eng = TriggerEngine(actions={"sfx": lambda a, r, p: calls.append(r["uid"])},
                        observe=lambda t, a: flag["on"])
    eng.set_rules(norm_triggers([
        {"uid": "z", "on": {"event": "zone", "bbox": BBOX, "dwell_ms": 100},
         "when": [{"cond": "attr", "target": "gate", "attr": "visible",
                   "op": "==", "value": True}],
         "do": [{"action": "sfx", "file": "x"}]}]))
    assert eng.poll_camera(0.0, [0, 0, 0], [0, 0, -1]) == []
    assert eng.poll_camera(150.0, [0, 0, 0], [0, 0, -1]) == []   # visit blocked
    assert eng.zone_vis(150.0)["z"] == "wait"                    # violet box
    flag["on"] = True
    assert eng.poll_camera(200.0, [0, 0, 0], [0, 0, -1]) == ["z"]  # retried
    assert eng.zone_vis(210.0)["z"] == "visit"
    assert eng.poll_camera(250.0, [0, 0, 0], [0, 0, -1]) == []   # one per visit


# ------------------------------------------------------------- scene.json glue
def test_scene_json_triggers_roundtrip_and_legacy_inert():
    base = {"camera": {"position": [0, 0, -400], "rotation": [0, 0, 0]},
            "target": [0, 0, 0], "topics": [], "links": [], "fillers": []}
    out = encode_scene(dict(base))
    assert "triggers" not in out                          # legacy byte shape
    st = decode_scene(out)
    assert st["triggers"] == []                           # old scenes decode []
    doc = encode_scene(dict(base, triggers=norm_triggers(
        [_rule(event="zone", bbox=BBOX, dwell_ms=250)])))
    assert doc["triggers"][0]["on"]["dwell_ms"] == 250.0
    back = decode_scene(doc)
    assert back["triggers"][0]["uid"] == "r"
    assert back["triggers"][0]["on"]["bbox"] == BBOX
    # garbage in the file is sanitised, never raised
    assert decode_scene({"topics": [], "triggers": [1, {"on": {}}]})["triggers"] == []


# ---------------------------------------------------------- window-side glue
@pytest.fixture
def win(qapp):
    from mindmap.app.window import MainWindow
    w = MainWindow(boot_scene=False)
    w.viewport.load_boot_scene()
    return w


def test_window_scene_loaded_runs_set_attr_with_undo(win):
    t = win.viewport.topics[0]
    before = list(t["color"])
    rules = norm_triggers([{
        "uid": "x", "on": {"event": "scene.loaded"},
        "do": [{"action": "set_attr", "target": t["uid"], "attr": "color",
                "value": "#ff0000"}]}])
    win.engine.set_rules(rules)
    win.engine.feed_event("scene.loaded", {"scene": ""})
    assert t["color"] == pytest.approx([1.0, 0.0, 0.0])
    assert t.get("overrides") == {}
    assert win.viewport.can_undo()
    win.viewport.undo()
    assert list(win.viewport.topics[0]["color"]) == pytest.approx(before)


def test_window_target_by_message_and_bad_target(win):
    t = win.viewport.topics[0]
    rules = norm_triggers([{
        "on": {"event": "scene.loaded"},
        "do": [{"action": "set_attr", "target": t["message"], "attr": "glitch",
                "value": True},
               {"action": "set_attr", "target": "nope-42", "attr": "color",
                "value": "#0f0"}]}])
    win.engine.set_rules(rules)
    win.engine.feed_event("scene.loaded", {})       # bogus target: logged, no raise
    assert t.get("glitch") is True


def test_window_aborted_overlay_never_feeds_engine(win):
    fired = []
    orig = win.engine.feed_event
    win.engine.feed_event = lambda n, p=None, now_ms=None: fired.append(n) or \
        orig(n, p, now_ms)
    win._on_overlay_event("overlay.closed", {"reason": "aborted", "video": "v.mp4"})
    assert fired == []                                   # locked decision
    win._on_overlay_event("overlay.closed", {"reason": "finished", "video": "v.mp4"})
    assert fired == ["overlay.closed"]


def test_window_scene_click_runs_rule_and_observer(win):
    """click.object glue: the viewport reports (kind+uid+name), the armed
    engine matches the target filter, set_attr fires — and the 'when' gate
    reads LIVE scene state through _game_observe (colours as '#rrggbb')."""
    import numpy as np
    t = win.viewport.topics[0]
    rules = norm_triggers([
        {"uid": "c", "once": True, "on": {"event": "click.object",
                                          "target": t["uid"]},
         "when": [{"cond": "attr", "target": t["uid"], "attr": "visible",
                   "op": "==", "value": True}],
         "do": [{"action": "set_attr", "target": t["uid"], "attr": "glitch",
                 "value": True}]}])
    win.engine.set_rules(rules)
    win._on_scene_click("click.object", {"kind": "topic", "target": t["uid"],
                                         "name": t["message"]})
    assert t.get("glitch") is True
    assert win._game_observe(t["uid"], "color").startswith("#")
    from mindmap.game.conditions import MISSING
    assert win._game_observe("nope-9", "color") is MISSING
    assert win._game_observe(t["uid"], "nonsense_attr") is MISSING


def test_window_pick_zone_box_and_report(win):
    """The 'invisible button' pick path: a GAME-MODE candidate only while
    game_zones is on, only boxes the camera stands OUTSIDE of; the click
    report feeds the engine with the box uid."""
    import numpy as np
    vp = win.viewport
    rule = norm_triggers([{"uid": "btn", "on": {"event": "click.zone",
                                                "bbox": BBOX},
                           "do": [{"action": "sfx", "file": "x"}]}])[0]
    vp.triggers = [rule]
    o, d = np.array([0.0, 0.0, -100.0]), np.array([0.0, 0.0, 1.0])
    assert vp._pick_zone_box(o, d, 1e18) is None       # editor: no candidates
    vp.game_zones = True
    try:
        got = vp._pick_zone_box(o, d, 1e18)
        assert got is not None and got[1] is rule
        orig = vp.camera.position
        vp.camera.position = lambda: (0.0, 0.0, 0.0)   # eye INSIDE: no button
        try:
            assert vp._pick_zone_box(o, d, 1e18) is None
        finally:
            vp.camera.position = orig
        fired = []
        vp.on_scene_click = lambda n, p: fired.append((n, p))
        vp.report_scene_click(("zone", rule))
        assert fired == [("click.zone", {"zone": "btn", "name": ""})]
        t = vp.topics[0]
        vp.report_scene_click(("topic", t["uid"]))
        assert fired[1] == ("click.object",
                            {"kind": "topic", "target": t["uid"],
                             "name": t["message"]})
    finally:
        vp.game_zones = False
