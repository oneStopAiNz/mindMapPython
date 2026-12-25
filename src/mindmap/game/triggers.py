"""Scene trigger engine — conditions and actions that make a map playable.

Part of the game-mode direction (2026-12-23): rules stored IN the scene file
(additive top-level ``triggers`` key — old scenes decode unchanged, the web
app ignores it) watch events and camera movement and run actions: restyle
nodes after a video overlay played, load the next snapshot on entering a
bounding box, swap ambient sound… This module is deliberately Qt-free and
import-free of the rest of mindmap (the dependency direction is game <- io <-
app), so the whole machine unit-tests as a pure function of (rules, events,
camera).

Schema (after ``norm_triggers`` — everything optional except the marked ones):

    {
      "uid": "t1", "name": "roar after the intro clip", "enabled": true,
      "on": {
        "event": "overlay.closed",        # REQUIRED: overlay.closed |
                                          # overlay.started | scene.loaded |
                                          # zone | click.object | click.zone
        "video": "intro.mp4",             # overlay subject filter: basename
                                          # match, substring, "*" or absent = any
        "target": "drgn",                 # click subject filter (click.* only):
                                          # uid/name match, "*" or absent = any
        # zone rules (event == "zone"); click.zone may carry its own box:
        "bbox": {"min": [x, y, z], "max": [x, y, z]},   # world AABB, camera pos
        "facing": {"azimuth_deg": 90, "tolerance_deg": 25,
                   "elevation_deg": 0},   # forward-vector cone (wrap-safe)
        "dwell_ms": 400,                  # how long the test must hold
        "exit": false                     # true -> fires leaving the zone
      },
      "when": [                           # optional gates (game/conditions.py):
        {"cond": "rule_fired", "rule": "t-intro", "want": true},
        {"cond": "attr", "target": "gate", "attr": "visible", "op": "==",
         "value": true},
      ],
      "do": [                             # REQUIRED (>= 1 valid action):
        {"action": "set_attr", "target": "<uid|message>", "attr": "color",
         "value": "#ff3030"},
        {"action": "load_snapshot", "path": "shots/beast.png"},
        {"action": "ambient", "file": "assets/audio/forest.ogg",
         "volume": 0.6, "fade_ms": 1500},
        {"action": "sfx", "file": "assets/audio/roar.ogg", "volume": 1.0},
      ],
      "once": false,          # fire at most once per scene session
      "cooldown_ms": 3000,    # minimum gap between fires (loop guard)
      "locked": false,        # optional: Ctrl+K selection lock (§6.23) —
                              # kept by norm_triggers only while locked
    }

Firing semantics for zone rules: the condition (inside AABB + facing cone)
must hold continuously for ``dwell_ms`` -> that is a "visit". Enter rules fire
at the moment the visit completes and stay disarmed until the camera LEAVES the
bbox; exit rules fire on the leaving edge of a completed visit. Events from
``feed_event`` (overlay/scene/click) are instantaneous. ``overlay.closed``
payloads carry ``reason`` — the APP glue only forwards natural ends (user
decision 2026-12-23), so the engine itself does not filter on it.

``when`` gates (2026-12-25, §6.20b): evaluated at the fire moment via the
injected ``observe(target, attr)``; a blocked fire consumes NOTHING and an
enter-zone rule stays armed, retrying each frame while the visit holds (its
box previews as phase "wait"). ``click.zone`` rules match the clicked box by
own uid (invisible button with its own bbox) or through ``on.target``;
``click.object`` payloads carry the picked topic/asset uid + label.

The engine never raises: a malformed scene entry must not crash the render
loop; unknown actions and failures are logged through ``self.log``.
"""

from __future__ import annotations

import math

from mindmap.game.conditions import conds_ok, norm_conds

EVENTS = ("overlay.closed", "overlay.started", "scene.loaded", "zone",
          "click.object", "click.zone")
ACTIONS = ("set_attr", "load_snapshot", "ambient", "sfx")
ZONE_DEFAULT_DWELL_MS = 0.0
ZONE_DEFAULT_TOLERANCE = 30.0
MAX_COOLDOWN_MS = 60_000.0


def _num(v, default=None):
    try:
        f = float(v)
    except (TypeError, ValueError):
        return default
    return f if math.isfinite(f) else default


def _vec3(v):
    if isinstance(v, (list, tuple)) and len(v) == 3:
        out = [_num(x) for x in v]
        if all(x is not None for x in out):
            return out
    return None


def _norm_bbox(raw):
    """{'min':[x,y,z],'max':[...]} with min < max per axis, else None."""
    if not isinstance(raw, dict):
        return None
    lo, hi = _vec3(raw.get("min")), _vec3(raw.get("max"))
    if lo is None or hi is None or any(l >= h for l, h in zip(lo, hi)):
        return None
    return {"min": lo, "max": hi}


def _norm_facing(raw):
    """Optional look-direction cone. azimuth_deg: which way the camera looks
    (0 = -Z, CCW+; matches atan2(-fx, -fz) of the forward vector);
    tolerance_deg: half-angle of the accepted cone; elevation_deg optional
    (omitted = horizontal only, elevation ignored)."""
    if not isinstance(raw, dict):
        return None
    az = _num(raw.get("azimuth_deg"))
    if az is None:
        return None
    out = {"azimuth_deg": az,
           "tolerance_deg": max(0.0, _num(raw.get("tolerance_deg"),
                                           ZONE_DEFAULT_TOLERANCE)),
           "elevation_deg": _num(raw.get("elevation_deg"))}
    return out


def _norm_on(raw):
    """The 'on' condition; None drops the rule."""
    if not isinstance(raw, dict):
        return None
    event = str(raw.get("event") or "")
    if event not in EVENTS:
        return None
    on = {"event": event, "video": None, "target": None, "bbox": None,
          "facing": None, "dwell_ms": ZONE_DEFAULT_DWELL_MS, "exit": False}
    video = raw.get("video")
    if isinstance(video, str) and video.strip():
        on["video"] = video.strip().casefold()
    if event.startswith("click"):
        tgt = raw.get("target")
        if isinstance(tgt, str) and tgt.strip():
            on["target"] = tgt.strip().casefold()
        if event == "click.zone":
            on["bbox"] = _norm_bbox(raw.get("bbox"))   # optional own button
            if on["bbox"] is None and on["target"] is None:
                return None        # neither listens to a box nor IS one: dead
        return on
    if event == "zone":
        on["bbox"] = _norm_bbox(raw.get("bbox"))
        if on["bbox"] is None:
            return None                    # a zone rule without a box is dead
        on["facing"] = _norm_facing(raw.get("facing"))
        on["dwell_ms"] = max(0.0, _num(raw.get("dwell_ms"), 0.0) or 0.0)
        on["exit"] = bool(raw.get("exit"))
    return on


def _norm_action(raw):
    if not isinstance(raw, dict):
        return None
    name = str(raw.get("action") or "")
    if name not in ACTIONS:
        return None
    a = {"action": name}
    if name == "set_attr":
        target = raw.get("target")
        attr = str(raw.get("attr") or "")
        if not isinstance(target, (str, int)) or not attr:
            return None
        a["target"], a["attr"], a["value"] = str(target), attr, raw.get("value")
    elif name == "load_snapshot":
        path = str(raw.get("path") or "").strip()
        if not path:
            return None
        a["path"] = path.replace("\\", "/")
    else:                                     # ambient / sfx
        file = str(raw.get("file") or "").strip()   # ambient: "" = stop
        a["file"] = file.replace("\\", "/")
        if name == "sfx" and not file:
            return None
        vol = _num(raw.get("volume"), 1.0)
        a["volume"] = min(1.0, max(0.0, vol)) if vol is not None else 1.0
        if name == "ambient":
            a["fade_ms"] = max(0.0, _num(raw.get("fade_ms"), 1200.0) or 0.0)
    return a


def norm_triggers(raw) -> list[dict]:
    """Sanitise a raw scene 'triggers' list into engine-ready rules.
    TOTAL (pattern of norm_plane): anything unusable is DROPPED, never raised
    about; non-list input yields []. Keeps stable uids (synthesised when
    absent) so per-rule firing state survives re-normalisation."""
    if not isinstance(raw, (list, tuple)):
        return []
    out: list[dict] = []
    for i, r in enumerate(raw):
        if not isinstance(r, dict):
            continue
        on = _norm_on(r.get("on"))
        if on is None:
            continue
        do = [a for a in (_norm_action(x) for x in (r.get("do") or []))
              if a is not None]
        if not do:
            continue
        cd = _num(r.get("cooldown_ms"), 0.0) or 0.0
        rule = {
            "uid": str(r.get("uid") or f"trig{i}"),
            "name": str(r.get("name") or "").strip(),
            "enabled": bool(r.get("enabled", True)),
            "on": on, "do": do,
            "once": bool(r.get("once")),
            "cooldown_ms": min(MAX_COOLDOWN_MS, max(0.0, cd)),
        }
        when = norm_conds(r.get("when"))
        if when:
            rule["when"] = when        # emitted only when present (stable bytes)
        if r.get("locked"):
            # Ctrl+K selection lock (§6.23): a locked zone is unselectable in
            # the viewport / Triggers-dialog pick paths but editable from its
            # outliner row. Emitted only while locked so rule bytes stay stable.
            rule["locked"] = True
        out.append(rule)
    return out


def facing_angle_deg(forward, azimuth_deg, elevation_deg=None) -> float:
    """Angle between the camera FORWARD vector and the desired look direction.
    azimuth: 0 = -Z, CCW-positive (matches atan2(-fx, -fz)); dot/acos math is
    wrap-safe by construction — no 180-deg branch cut like raw azimuth
    subtraction would need."""
    fx, fy, fz = forward
    n = math.sqrt(fx * fx + fy * fy + fz * fz)
    if n < 1e-9:
        return 180.0
    fx, fy, fz = fx / n, fy / n, fz / n
    az = math.radians(azimuth_deg)
    if elevation_deg is None:
        dx, dy, dz = -math.sin(az), 0.0, -math.cos(az)
    else:
        el = math.radians(max(-89.0, min(89.0, elevation_deg)))
        c = math.cos(el)
        dx, dy, dz = -math.sin(az) * c, math.sin(el), -math.cos(az) * c
    dot = max(-1.0, min(1.0, fx * dx + fy * dy + fz * dz))
    return math.degrees(math.acos(dot))


class TriggerEngine:
    """Rules + per-rule firing state. The app supplies the ACTION registry
    (name -> callable(action_dict, rule, event_payload)); everything else —
    matching, dwell tracking, once/cooldown — lives here so it is testable
    without Qt, GL or audio."""

    def __init__(self, actions: dict | None = None, log=None, observe=None):
        self.actions: dict = actions or {}
        self.log = log or (lambda msg: None)
        self.observe = observe          # when-gate attr reader (app supplies)
        self._rules: list[dict] = []
        self._zone_rules: list[dict] = []
        self._st: dict[str, dict] = {}

    # ------------------------------------------------------------------ setup
    def set_rules(self, rules):
        """New scene (or live edit): install the normalised rules and reset
        all firing state (once/visit/dwell/cooldown start clean)."""
        self._rules = [r for r in rules if r.get("enabled")]
        self._zone_rules = [r for r in self._rules if r["on"]["event"] == "zone"]
        self._st = {}

    @property
    def rules(self) -> list[dict]:
        return list(self._rules)

    def has_rules(self) -> bool:
        return bool(self._rules)

    def poll_wanted(self) -> bool:
        """Cheap gate for the per-frame camera poll (only zones need it)."""
        return bool(self._zone_rules)

    # ------------------------------------------------------------------ state
    def _state(self, uid: str) -> dict:
        st = self._st.get(uid)
        if st is None:
            st = {"fired": False, "last_ms": None, "inside": False,
                  "since_ms": None, "visit": False, "armed": True,
                  "blocked": False}
            self._st[uid] = st
        return st

    def _conds_ok(self, rule: dict) -> bool:
        """The rule's 'when' gates vs live state (True when none)."""
        when = rule.get("when")
        if not when:
            return True
        return conds_ok(when, lambda uid: bool(
            self._st.get(uid, {}).get("fired")), self.observe)

    def state_for(self, uid: str) -> dict | None:
        """Read-only copy of a rule's firing state (authoring UI/debug)."""
        st = self._st.get(uid)
        return dict(st) if st is not None else None

    def zone_vis(self, now_ms: float | None = None) -> dict:
        """Per-zone display phase for the preview boxes (§6.20 UI):
        'cool' in cooldown, 'visit' dwell completed, 'inside' accumulating,
        else 'armed'. Enabled rules only (disabled ones never enter the
        engine) — the UI greys those from the scene data itself. Cheap."""
        now = _time_ms(now_ms)
        out = {}
        for r in self._rules:
            if r["on"]["event"] != "zone":
                continue
            st = self._state(r["uid"])
            cd = r["cooldown_ms"] and st["last_ms"] is not None \
                and now - st["last_ms"] < r["cooldown_ms"]
            if cd:
                out[r["uid"]] = "cool"
            elif st["blocked"]:
                out[r["uid"]] = "wait"       # visit done, 'when' gates block it
            elif st["visit"]:
                out[r["uid"]] = "visit"
            elif st["inside"]:
                out[r["uid"]] = "inside"
            else:
                out[r["uid"]] = "armed"
        return out

    def _may_fire(self, rule: dict, now_ms: float) -> bool:
        st = self._state(rule["uid"])
        if rule["once"] and st["fired"]:
            return False
        cd = rule["cooldown_ms"]
        if cd and st["last_ms"] is not None and now_ms - st["last_ms"] < cd:
            return False
        return True

    def fire(self, rule: dict, payload: dict | None, now_ms: float) -> bool:
        """Run one rule's actions (marks once/cooldown). False = suppressed
        by once/cooldown OR an unmet 'when' gate (which consumes nothing).
        Every action is best-effort: errors are logged."""
        if not rule.get("enabled", True) or not self._conds_ok(rule) \
                or not self._may_fire(rule, now_ms):
            return False
        st = self._state(rule["uid"])
        st["fired"] = True
        st["last_ms"] = now_ms
        for a in rule["do"]:
            fn = self.actions.get(a["action"])
            if fn is None:
                self.log(f"trigger '{rule['name'] or rule['uid']}': unknown "
                         f"action {a['action']}")
                continue
            try:
                fn(a, rule, payload or {})
            except Exception as ex:               # a game must not crash on data
                self.log(f"trigger '{rule['name'] or rule['uid']}' action "
                         f"{a['action']} failed: {ex}")
        return True

    # ----------------------------------------------------------------- events
    @staticmethod
    def _video_matches(rule: dict, payload: dict) -> bool:
        want = rule["on"]["video"]
        if want is None or want == "*":
            return True
        have = str((payload or {}).get("video") or "").casefold()
        if not have:
            return False             # filtered rule vs payload without a video
        base = have.rsplit("/", 1)[-1]
        return want == base or want in base or base in want

    def feed_event(self, name: str, payload: dict | None = None,
                   now_ms: float | None = None) -> list[str]:
        """Announce an instantaneous event (overlay/scene/click.*). Returns
        the uids that fired."""
        now = _time_ms(now_ms)
        fired = []
        for rule in self._rules:
            if rule["on"]["event"] != name or not self._video_matches(rule,
                                                                      payload):
                continue
            if name.startswith("click") and not self._click_matches(rule,
                                                                    payload):
                continue
            if self.fire(rule, payload, now):
                fired.append(rule["uid"])
        return fired

    @staticmethod
    def _subject(want: str, cands) -> bool:
        """Filter-vs-payload match: exact uid/name, or either-way substring
        (the same leniency as the video basename filter)."""
        for c in cands:
            c = str(c or "").casefold()
            if c and (want == c or want in c or c in want):
                return True
        return False

    def _click_matches(self, rule: dict, payload: dict | None) -> bool:
        """click.object: any pick, or one matching on.target. click.zone: the
        clicked box — own bbox rules match by uid, plain listeners by target."""
        on = rule["on"]
        p = payload or {}
        if on["event"] == "click.zone":
            if on["bbox"] is not None and p.get("zone") == rule["uid"]:
                return True
            want = on.get("target")
            return bool(want) and self._subject(want, (p.get("zone"),
                                                       p.get("name")))
        want = on.get("target")
        if want is None or want == "*":
            return True
        return self._subject(want, (p.get("target"), p.get("name")))

    # ------------------------------------------------------------------ zones
    def poll_camera(self, now_ms: float | None = None, position=None,
                    target=None) -> list[str]:
        """Per-frame zone evaluation (call from the viewport pump). position =
        camera world position, target = orbit target; the forward vector is
        target - position. Returns uids that fired."""
        if not self._zone_rules or position is None or len(position) != 3:
            return []
        now = _time_ms(now_ms)
        pos = [_num(v, 0.0) for v in position]
        tgt = ([_num(v, 0.0) for v in target][:3] if target is not None
               and len(target) >= 3 else [pos[0], pos[1], pos[2] - 1.0])
        forward = (tgt[0] - pos[0], tgt[1] - pos[1], tgt[2] - pos[2])
        fired = []
        for rule in self._zone_rules:
            if self._step_zone(rule, now, pos, forward):
                fired.append(rule["uid"])
        return fired

    def _step_zone(self, rule: dict, now: float, pos, forward) -> bool:
        """One camera sample against one zone rule. The visit test (inside +
        facing) must hold CONTINUOUSLY for dwell_ms: losing facing before the
        dwell lands restarts the clock; once the visit completed, facing no
        longer matters until the camera leaves the box (re-arm edge). While an
        unmet 'when' gate blocks the enter fire the rule STAYS armed and
        retries every frame until it fires or the visit ends."""
        cond = rule["on"]
        lo, hi = cond["bbox"]["min"], cond["bbox"]["max"]
        inside = all(l <= p <= h for l, p, h in zip(lo, pos, hi))
        st = self._state(rule["uid"])
        was = st["inside"]
        fired = False
        if inside:
            if not was:
                st["since_ms"], st["visit"], st["armed"] = now, False, True
            if not st["visit"]:
                facing_ok = True
                if cond["facing"] is not None:
                    f = cond["facing"]
                    facing_ok = (facing_angle_deg(forward,
                                                  f["azimuth_deg"],
                                                  f.get("elevation_deg"))
                                 <= f.get("tolerance_deg",
                                          ZONE_DEFAULT_TOLERANCE))
                if facing_ok:
                    if now - (st["since_ms"] if st["since_ms"] is not None
                              else now) >= cond["dwell_ms"]:
                        st["visit"] = True
                else:
                    st["since_ms"] = now        # dwell restarts, not facing
            if st["visit"] and st["armed"] and not cond["exit"]:
                if not self._conds_ok(rule):
                    st["blocked"] = True        # retry while the visit holds
                else:
                    st["blocked"] = False
                    fired = self.fire(rule, {"zone": rule["uid"],
                                             "edge": "entered"}, now)
                    st["armed"] = False         # one attempt per visit
        elif was:                               # leaving edge
            if cond["exit"] and st["visit"] and st["armed"]:
                fired = self.fire(rule, {"zone": rule["uid"],
                                         "edge": "exited"}, now)
            st["since_ms"], st["visit"], st["armed"] = None, False, True
            st["blocked"] = False
        st["inside"] = inside
        return fired


def _time_ms(now_ms):
    if now_ms is not None:
        return float(now_ms)
    import time
    return time.perf_counter() * 1000.0
