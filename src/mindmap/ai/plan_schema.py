"""Mind-map PLAN schema: JSON salvage + validation + prompt templates.

Split out of ``distill.py`` (which is the map/reduce ORCHESTRATION) to keep each
module under the 500-line cap and separate the two responsibilities:

  * this module — pure data shaping: salvaging broken model JSON, validating &
    clamping a plan, filtering echoed schema placeholders, and the prompt text
  * distill.py — the two chat passes (map_windows / build_plan / distill)

Everything here is Qt-free and network-free (unit-testable in isolation).
"""

from __future__ import annotations

import json
import re

# relation kinds the map understands -> canonical key
_RELATION_ALIASES = {
    "causes": "causes", "cause": "causes", "cause_of": "causes",
    "produces": "causes", "triggers": "causes",
    "because": "because", "because_of": "because", "caused_by": "because",
    "reason": "because", "why": "because",
    "leads_to": "leads_to", "leads": "leads_to", "result": "leads_to",
    "consequence": "leads_to", "effect": "leads_to", "results_in": "leads_to",
    "contrasts_with": "contrasts_with", "contrast": "contrasts_with",
    "versus": "contrasts_with", "compared_to": "contrasts_with", "vs": "contrasts_with",
    "exemplifies": "exemplifies", "example": "exemplifies", "example_of": "exemplifies",
    "instance_of": "exemplifies", "shows": "exemplifies",
    "has_attribute": "has_attribute", "attribute": "has_attribute",
    "property": "has_attribute", "feature": "has_attribute",
    "describes": "has_attribute", "characteristic": "has_attribute",
}
RELATION_KEYS = ("causes", "because", "leads_to", "contrasts_with",
                 "exemplifies", "has_attribute", "relates_to")

# size clamps — a distill map must stay readable in one viewport fly-around
MAX_SECTIONS, MAX_SUBS, MAX_POINTS = 8, 6, 5
MAX_RELATIONS, MAX_POINTS_TOTAL = 30, 120

_TRAILING_COMMA = re.compile(r",\s*([}\]])")


class DistillError(RuntimeError):
    pass


# ------------------------------------------------------------------ json salvage
def salvage_json(text: str):
    """Best-effort extraction of the first usable JSON value from a chat
    completion. Raises DistillError when nothing parses."""
    raw = str(text or "").strip()
    if not raw:
        raise DistillError("empty model output")
    if raw.startswith("```"):
        raw = re.sub(r"^```[a-zA-Z]*\s*", "", raw)
        raw = re.sub(r"\s*```\s*$", "", raw)
    for candidate in _candidates(raw):
        for attempt in (candidate, _TRAILING_COMMA.sub(r"\1", candidate)):
            try:
                return json.loads(attempt)
            except ValueError:
                continue
    raise DistillError(f"no JSON found in model output: {raw[:120]!r}")


def _candidates(raw: str):
    yield raw
    for opener, closer in (("{", "}"), ("[", "]")):
        start = raw.find(opener)
        while start != -1:
            depth, in_str, esc = 0, False, False
            for i in range(start, len(raw)):
                ch = raw[i]
                if in_str:
                    if esc:
                        esc = False
                    elif ch == "\\":
                        esc = True
                    elif ch == '"':
                        in_str = False
                    continue
                if ch == '"':
                    in_str = True
                elif ch == opener:
                    depth += 1
                elif ch == closer:
                    depth -= 1
                    if depth == 0:
                        yield raw[start:i + 1]
                        break
            start = raw.find(opener, start + 1)


def normalize_relation_kind(value) -> str:
    key = re.sub(r"[^a-z_]+", "_", str(value or "").strip().lower()).strip("_")
    return _RELATION_ALIASES.get(key, key if key in RELATION_KEYS else "relates_to")


def clamp_words(text, max_words: int = 6, max_chars: int = 64) -> str:
    words = [w for w in re.split(r"\s+", str(text or "").strip()) if w]
    if len(words) > max_words:
        words = words[:max_words]
    out = " ".join(words)
    return (out[:max_chars - 1] + "…").strip() if len(out) > max_chars else out


# ---------------------------------------------------------------- plan validation
def _clean(value, max_chars: int) -> str:
    return re.sub(r"\s+", " ", str(value or "").strip())[:max_chars]


# Small instruct models copy the schema EXAMPLE strings back as literal content.
# Drop anything that is clearly an echoed placeholder, not real transcript text.
_ECHO = re.compile(
    r"(max\s+\d+\s+words?|one sentence|text-to-3d\s+prompt|scene object name"
    r"|object name|a section.*|another title|a (?:section|subsection|point) title"
    r"|topic title|<[^>]*>|\{[^}]*\})", re.IGNORECASE)


def _is_placeholder(text) -> bool:
    raw = _clean(text, 200)
    if "<" in raw and ">" in raw:                   # un-filled <angle-bracket> value
        return True
    s = raw.strip().strip("<>\"' ")
    return (not s or len(s) > 80 or bool(_ECHO.fullmatch(s))
            or bool(_ECHO.search(s) and len(s.split()) <= 6))


def _real_title(value, max_chars: int = 64) -> str:
    t = _clean(value, max_chars)
    return "" if _is_placeholder(t) else t


def validate_plan(raw, *, warn=None) -> dict:
    """Clamp an arbitrary salvaged doc into the canonical plan dict.
    Endpoint references in relations are resolved to stable ids; unresolvable
    ones are dropped (counted via `warn`)."""
    log = warn or (lambda m: None)
    if not isinstance(raw, dict):
        raise DistillError(f"plan is a {type(raw).__name__}, not an object")
    subject = clamp_words(raw.get("subject") or raw.get("title") or "",
                          max_words=5, max_chars=48)
    sections_in = raw.get("sections") or raw.get("topics") or []
    sections, index = [], {}

    def add_index(label, sid):
        key = _clean(label, 80).casefold()
        if key and key not in index:
            index[key] = sid

    for si, sec in enumerate(sections_in[:MAX_SECTIONS]):
        if isinstance(sec, str):
            sec = {"title": sec}
        if not isinstance(sec, dict):
            continue
        stitle = _real_title(sec.get("title") or sec.get("name"), 64)
        if not stitle:
            continue
        sid = f"S{si + 1}"
        add_index(stitle, sid)
        subs = []
        for i, sub in enumerate((sec.get("subsections") or sec.get("children")
                                 or [])[:MAX_SUBS]):
            if isinstance(sub, str):
                sub = {"title": sub}
            if not isinstance(sub, dict):
                continue
            subtid = _real_title(sub.get("title") or sub.get("name"), 56)
            if not subtid:
                continue
            ssid = f"{sid}.{i + 1}"
            add_index(subtid, ssid)
            pts = []
            for j, pt in enumerate((sub.get("points") or sub.get("details")
                                    or [])[:MAX_POINTS]):
                if len(sum((s["points"] for s in subs), [])) + len(pts) >= MAX_POINTS_TOTAL:
                    break
                if isinstance(pt, str):
                    pt = {"title": pt}
                if not isinstance(pt, dict):
                    continue
                ptitle = _real_title(pt.get("title") or pt.get("name"), 48)
                if not ptitle:
                    continue
                pid = f"{ssid}.{j + 1}"
                add_index(ptitle, pid)
                pts.append({"id": pid, "title": ptitle,
                            "note": _clean(pt.get("note") or pt.get("summary"), 180)})
            subs.append({"id": ssid, "title": subtid, "points": pts,
                         "note": _clean(sub.get("note") or sub.get("summary"),
                                        180)})
        prop = sec.get("prop") or sec.get("asset") or {}
        if not isinstance(prop, dict):
            prop = {}
        pname = _clean(prop.get("name") or sec.get("title"), 48) or stitle
        pprompt = _clean(prop.get("prompt") or prop.get("text_to_3d_prompt"), 600)
        if not pprompt:
            pprompt = (f"Low-poly stylised 3D scene object representing '{stitle}' "
                       "(topic of a video mind-map): instantly readable silhouette, "
                       "matte painted surfaces, no text, centred on origin, ~2 m tall")
        sections.append({"id": sid, "title": stitle,
                         "summary": _clean(sec.get("summary"), 220),
                         "subsections": subs,
                         "prop": {"name": pname, "prompt": pprompt}})
    if not sections:
        raise DistillError("plan has no usable sections")
    relations = []
    seen_pairs = set()
    for rel in (raw.get("relations") or [])[:MAX_RELATIONS * 2]:
        if not isinstance(rel, dict):
            continue
        a = _resolve(rel.get("from") or rel.get("source") or rel.get("a"), index)
        b = _resolve(rel.get("to") or rel.get("target") or rel.get("b"), index)
        if a is None or b is None or a == b:
            log(f"dropped relation {rel.get('from')!r}->{rel.get('to')!r} "
                "(endpoint not found)")
            continue
        kind = normalize_relation_kind(rel.get("kind") or rel.get("type"))
        if (a, b, kind) in seen_pairs:
            continue
        seen_pairs.add((a, b, kind))
        relations.append({"from": a, "to": b, "kind": kind,
                          "note": _clean(rel.get("note"), 140)})
        if len(relations) >= MAX_RELATIONS:
            break
    if not subject:
        subject = clamp_words(sections[0]["title"], max_words=5, max_chars=48)
    return {"subject": subject, "sections": sections, "relations": relations}


def _resolve(ref, index):
    if ref is None:
        return None
    s = str(ref).strip()
    if re.fullmatch(r"S\d+(\.\d+)*", s.upper()):
        return s.upper()
    key = _clean(s, 80).casefold()
    if key in index:
        return index[key]
    hits = [v for k, v in index.items() if key and (key in k or k in key)]
    return hits[0] if hits else None


# --------------------------------------------------------------------- prompts
# The templates themselves live in prompts.py (module-size split) and are
# re-exported here so every existing import path keeps working.
from mindmap.ai.prompts import (                            # noqa: E402,F401
    MAP_SYS, MAP_USER, OUTLINE_SYS, OUTLINE_USER, REDUCE_SYS, REDUCE_USER,
    LINK_SYS, LINK_USER, NOTES_SYS, NOTES_USER,
)


# ------------------------------------------------------- candidate digest + passes
def format_candidates(candidates, budget: int = 9000):
    """E: a deduped, numbered, timestamped digest of every map-pass topic.

    The old reduce payload was a raw JSON blob truncated at 12 000 chars —
    long lectures lost their second half before the architect saw it. Titles
    are deduped (casefold, first sighting keeps its timestamp) and rendered as
    `N. [mm:ss] Title — note`; over budget the notes go first, then every
    other topic (a window's first topic always survives, so late content
    cannot be starved out). Returns (text, items) where items is the numbered
    flat list the outline pass maps module members back to.
    """
    items, seen = [], set()
    for doc in candidates or []:
        t0 = float(doc.get("_t") or 0.0)
        for tp in doc.get("topics") or []:
            title = _real_title(tp.get("title") if isinstance(tp, dict) else tp, 64)
            if not title:
                continue
            key = title.casefold()
            if key in seen:
                continue
            seen.add(key)
            note = _clean(tp.get("note") if isinstance(tp, dict) else "", 110)
            items.append({"t": t0, "title": title,
                          "note": "" if _is_placeholder(note) else note})
    text = _render_digest(items, True)
    if len(text) > budget:
        text = _render_digest(items, False)
    if len(text) > budget:
        items = [it for i, it in enumerate(items)
                 if i % 2 == 0 or (i and items[i - 1]["t"] != it["t"])]
        text = _render_digest(items, False)
    return text, items


def _render_digest(items, with_notes: bool) -> str:
    out, prev_t = [], None
    for i, it in enumerate(items, 1):
        if prev_t is not None and it["t"] - prev_t > 1.0:
            out.append("")               # visual break per source window
        m, s = divmod(int(it["t"]), 60)
        line = f"{i}. [{m:02d}:{s:02d}] {it['title']}"
        if with_notes and it["note"]:
            line += f" — {it['note']}"
        out.append(line)
        prev_t = it["t"]
    return "\n".join(out)


def validate_outline(doc, n_items: int) -> list:
    """Numbered module skeleton → [{title, gist, topics:[1-based idx]}].
    [] when nothing usable (the detail pass then runs outline-less, exactly
    like the old flow). Index assignment is far more robust for small models
    than echoed titles, and immune to placeholder echoing."""
    mods = doc.get("modules") if isinstance(doc, dict) else None
    if not isinstance(mods, list):
        return []
    out, taken = [], set()
    for mod in mods[:MAX_SECTIONS]:
        if not isinstance(mod, dict):
            continue
        title = _real_title(mod.get("title") or mod.get("name"), 56)
        if not title:
            continue
        idxs = []
        for ref in (mod.get("topics") or mod.get("ids") or [])[:60]:
            try:
                k = int(str(ref).strip().lstrip("#"))
            except (TypeError, ValueError):
                continue
            if 1 <= k <= n_items and k not in taken:
                taken.add(k)
                idxs.append(k)
        if idxs:
            out.append({"title": title,
                        "gist": _clean(mod.get("gist") or mod.get("summary"), 220),
                        "topics": idxs})
    return out if len(out) >= 2 else []


_ID_RE = re.compile(r"^S\d+(\.\d+)*$")


def validate_links(doc, valid_ids) -> list:
    """Relations that reference ONLY known plan ids (the map pass and the
    reduce model routinely invent endpoints); kind-normalised."""
    rels = doc.get("relations") if isinstance(doc, dict) else None
    if not isinstance(rels, list):
        return []
    out, seen = [], set()
    for rel in rels:
        if not isinstance(rel, dict):
            continue
        a = _clean(rel.get("from") or rel.get("source") or rel.get("a"), 10).upper()
        b = _clean(rel.get("to") or rel.get("target") or rel.get("b"), 10).upper()
        if not (_ID_RE.fullmatch(a) and _ID_RE.fullmatch(b)):
            continue
        if a not in valid_ids or b not in valid_ids or a == b:
            continue
        kind = normalize_relation_kind(rel.get("kind") or rel.get("type"))
        if (a, b, kind) in seen:
            continue
        seen.add((a, b, kind))
        out.append({"from": a, "to": b, "kind": kind,
                    "note": _clean(rel.get("note"), 140)})
    return out


def validate_notes(doc, valid_ids) -> dict:
    """{node id: one-line note} for ids that actually exist in the plan."""
    notes = doc.get("notes") if isinstance(doc, dict) else None
    out = {}
    for n in notes or []:
        if not isinstance(n, dict):
            continue
        nid = _clean(n.get("id"), 10).upper()
        txt = _clean(n.get("note") or n.get("text"), 180)
        if nid in valid_ids and txt and not _is_placeholder(txt):
            out[nid] = txt
    return out


# backward-compatible private aliases (tests + distill reference the _ names)
_MAP_SYS, _MAP_USER = MAP_SYS, MAP_USER
_REDUCE_SYS, _REDUCE_USER = REDUCE_SYS, REDUCE_USER


def render_window(segments) -> str:
    """[(t_seconds, text)] -> '[mm:ss] text' lines for the map prompt."""
    lines = []
    for t, text in segments:
        m, s = divmod(int(t), 60)
        lines.append(f"[{m:02d}:{s:02d}] {str(text).strip()}")
    return "\n".join(lines)


def _topic_title(obj) -> str:
    """Best-effort title from a candidate topic in any shape a small model emits."""
    if isinstance(obj, str):
        return _clean(obj, 48)
    if isinstance(obj, dict):
        for k in ("title", "name", "topic", "text", "heading", "summary"):
            v = _clean(obj.get(k), 48)
            if v:
                return v
    return ""


def _topic_note(obj) -> str:
    if isinstance(obj, dict):
        for k in ("note", "summary", "description", "detail", "text", "content"):
            v = _clean(obj.get(k), 120)
            if v and v != _clean(obj.get("title"), 48):
                return v
    return ""


def map_topics(doc) -> list:
    """Pull a topic list out of a map response, tolerating key + item variance
    (1.5B models wrap things unpredictably)."""
    if isinstance(doc, list):
        items = doc
    elif isinstance(doc, dict):
        items = None
        for k in ("topics", "main_topics", "key_topics", "items", "points",
                  "concepts", "results"):
            if isinstance(doc.get(k), list):
                items = doc[k]
                break
        if items is None:                       # maybe it IS a section plan
            items = doc.get("sections") if isinstance(doc.get("sections"), list) else []
    else:
        items = []
    out = []
    for t in items or []:
        title = _real_title(_topic_title(t), 48)
        if title:
            note = _topic_note(t)
            out.append({"title": title,
                        "note": "" if _is_placeholder(note) else note,
                        "time": _clean(t.get("time"), 8) if isinstance(t, dict) else ""})
    return out


_map_topics = map_topics
