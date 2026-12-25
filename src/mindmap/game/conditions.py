"""Trigger gate conditions — the rule-level ``when`` list (§6.20b, 2026-12-25).

A rule's ``on`` block says WHEN it wants to fire; ``when`` says WHETHER it may.
Every condition is evaluated at the fire moment and ALL must hold; a blocked
fire is suppressed WITHOUT consuming anything (``once`` stays unused, no
cooldown timestamp, and zone rules stay armed so they retry while the visit
holds). Like the rest of the trigger schema the sanitiser is TOTAL: a garbage
condition is dropped, never raised about, and the engine must never crash on
data — a raising observer counts as "condition not met".

Schema (after ``norm_conds``):

    {"cond": "rule_fired", "rule": "intro", "want": true}
    {"cond": "attr", "target": "drgn", "attr": "visible",
     "op": "==", "value": true}

* ``rule_fired`` reads the engine's per-rule firing state (uid or "" name —
  the CALLER supplies the lookup, so deleted uids simply read "not fired").
* ``attr`` asks the app-injected ``observe(target, attr) -> value | MISSING``
  (uid-first / label / asset-name resolution lives app-side, same rule as the
  set_attr action). Comparisons: ``== !=`` compare colours as ``#rrggbb`` in
  any spelling (hex string or rgb01 list) and everything else with ``==``;
  ``< <= > >=`` need numbers (or same-type strings), else they are false.
``MISSING`` is the observer's "no such entity/attribute" sentinel — any
condition over it fails.
"""

from __future__ import annotations

CONDS = ("rule_fired", "attr")
OPS = ("==", "!=", "<", "<=", ">", ">=")


class _Missing:
    """Singleton sentinel: the observed attribute does not exist."""

    def __repr__(self):
        return "<missing>"


MISSING = _Missing()


def _colour(v):
    """'#rrggbb' | '#rgb' | rgb01 list -> normalised 'rrggbb', else None.
    A deliberate local twin of the scene_json colour codec: game must not
    import io, and re-typing twelve lines is cheaper than a dependency edge."""
    if isinstance(v, str):
        s = v.strip().casefold()
        if s.startswith("#"):
            s = s[1:]
            if len(s) == 3:
                s = "".join(c * 2 for c in s)
            if len(s) == 6 and all(c in "0123456789abcdef" for c in s):
                return s
        return None
    if isinstance(v, (list, tuple)) and len(v) == 3:
        try:
            comps = [float(x) for x in v]
        except (TypeError, ValueError):
            return None
        if all(0.0 <= c <= 1.0 for c in comps):
            return "".join(f"{int(round(c * 255)):02x}" for c in comps)
    return None


def _compare(have, op, want) -> bool:
    """One comparison; unknown shapes are false, never raised."""
    if op in ("==", "!="):
        a, b = _colour(have), _colour(want)
        eq = (a == b) if (a is not None and b is not None) else have == want
        return eq if op == "==" else not eq
    if isinstance(have, bool) or isinstance(want, bool):
        return False                      # True < 2 is nonsense for a game
    try:
        lf, rf = float(have), float(want)
    except (TypeError, ValueError):
        if not (isinstance(have, str) and isinstance(want, str)):
            return False
        lf, rf = 0.0, 0.0
        cmp = (have > want) - (have < want)
        return {"<": cmp < 0, "<=": cmp <= 0, ">": cmp > 0, ">=": cmp >= 0}[op]
    return {"<": lf < rf, "<=": lf <= rf, ">": lf > rf, ">=": lf >= rf}[op]


def norm_conds(raw) -> list[dict]:
    """Sanitise a raw rule ``when`` list. Anything malformed is DROPPED; a
    non-list yields []. Stable dicts so norm round-trips byte-identically."""
    if not isinstance(raw, (list, tuple)):
        return []
    out: list[dict] = []
    for c in raw:
        if not isinstance(c, dict):
            continue
        kind = c.get("cond")
        if kind == "rule_fired":
            rule = str(c.get("rule") or "").strip()
            if rule:
                out.append({"cond": "rule_fired", "rule": rule,
                            "want": bool(c.get("want", True))})
        elif kind == "attr":
            target = c.get("target")
            attr = str(c.get("attr") or "").strip()
            op = c.get("op", "==")
            if (isinstance(target, (str, int)) and str(target).strip()
                    and attr and op in OPS):
                out.append({"cond": "attr", "target": str(target).strip(),
                            "attr": attr, "op": op, "value": c.get("value")})
    return out


def cond_holds(cond: dict, fired_of, observe) -> bool:
    """One normalised condition vs live state. ``fired_of(uid) -> bool``,
    ``observe(target, attr) -> value | MISSING``; every failure mode (missing
    observer, raising observer, MISSING value) is simply False."""
    if cond["cond"] == "rule_fired":
        try:
            return bool(fired_of(cond["rule"])) is bool(cond["want"])
        except Exception:
            return False
    if observe is None:
        return False
    try:
        have = observe(cond["target"], cond["attr"])
    except Exception:
        return False
    if have is MISSING or have is None and cond["value"] is not None:
        return False
    if have is None:
        return cond["op"] in ("==", "!=") and cond["value"] is None
    return _compare(have, cond["op"], cond["value"])


def conds_ok(conds, fired_of, observe) -> bool:
    """ALL conditions hold (empty list = always)."""
    return all(cond_holds(c, fired_of, observe) for c in conds or ())
