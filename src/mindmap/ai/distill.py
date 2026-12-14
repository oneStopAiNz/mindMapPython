"""Transcript -> structured mind-map plan, driven by a local chat model.

Two passes keep every prompt small enough for 1.5B-8B instruct models:

  MAP     each ~5-minute transcript window -> candidate topics (with coarse
          timestamps), local relations and one 'scene prop' idea each.
  REDUCE  the merged candidates -> one final plan: subject, sections ->
          subsections -> points, typed cross-section relations, a text-to-3D
          prompt per section.

The schema layer (JSON salvage, validation/clamping, placeholder filtering,
prompts) lives in ``mindmap.ai.plan_schema`` and is re-exported here so callers
and tests keep importing from ``distill``. This module is the ORCHESTRATION only.

Robustness for weak local models: the map pass tolerates varied shapes, and if
the reduce pass fails OR collapses to a degenerate plan, ``build_plan`` falls
back to assembling the map straight from the surviving map-pass topics — a long
video always yields a scene, never silent nothing.

Qt-free; the chat client is injected (duck-typed .chat_json) for tests.
"""

from __future__ import annotations

import json

from mindmap.ai.ollama import Cancelled
from mindmap.ai.plan_schema import (          # re-export for callers/tests
    DistillError, RELATION_KEYS, MAP_SYS, MAP_USER, REDUCE_SYS, REDUCE_USER,
    _MAP_SYS, _MAP_USER, _REDUCE_SYS, _REDUCE_USER, MAX_SECTIONS, MAX_SUBS,
    MAX_POINTS, MAX_RELATIONS, salvage_json, validate_plan, normalize_relation_kind,
    clamp_words, render_window, map_topics, _map_topics, _clean, _real_title,
    _is_placeholder, _topic_title, _topic_note,
)

_MAP_TOPICS = map_topics


def map_windows(windows, client, model, log=None, progress=None):
    """Candidate docs (validated dicts) per transcript window; failures are
    logged and skipped — one bad window must not sink the run. `progress(done,
    total)` lets the caller advance a progress bar across the (slow) map pass."""
    out = []
    total = len(windows)
    for i, win in enumerate(windows, start=1):
        if log:
            log(f"distill pass 1: window {i}/{total}")
        try:
            doc = salvage_json(client.chat_json(
                model, MAP_SYS, MAP_USER + render_window(win),
                max_tokens=900, temperature=0.3))
            topics = _MAP_TOPICS(doc)
            if isinstance(doc, dict) and not topics:
                # some models answer the map prompt with the final-plan schema
                topics = _MAP_TOPICS({"topics": [
                    {"title": s.get("title") or s.get("name"),
                     "note": s.get("summary") or s.get("note")}
                    for s in (doc.get("sections") or []) if isinstance(s, dict)]})
            props = (doc.get("props") or doc.get("props_suggested") or []) if isinstance(doc, dict) else []
            rels = (doc.get("relations") or []) if isinstance(doc, dict) else []
            out.append({"topics": topics, "relations": rels, "props": props})
            if log and not topics:
                log(f"window {i}: model returned no parseable topics (will rely on fallback)")
        except Cancelled:
            raise                             # cancellation is never a "bad window"
        except Exception as e:                # noqa: BLE001 — keep going
            if log:
                log(f"window {i} skipped: {e}")
        if progress:
            progress(i / max(total, 1), f"Analysing window {i}/{total}")
    return out


def _plan_from_candidates(candidates) -> dict:
    """Guaranteed fallback: turn the raw map topics/relations/props into a
    valid plan without the reduce model. Groups topics into sections so the
    map is never empty when at least one window yielded anything."""
    topics, rels, props = [], [], []
    for c in candidates:
        topics.extend(c.get("topics") or [])
        rels.extend(c.get("relations") or [])
        props.extend(c.get("props") or [])
    seen, uniq = set(), []
    for t in topics:
        title = _real_title(t.get("title"), 48)          # drop echoed schema text
        if not title:
            continue
        key = title.casefold()
        if key not in seen:
            seen.add(key)
            uniq.append({**t, "title": title})
    if not uniq:
        return {}
    # first topic names each section; the rest become its subsections so no
    # topic is both a header and a child (≈3 per group keeps it readable)
    per = 3
    sections = []
    for i in range(0, len(uniq), per):
        chunk = uniq[i:i + per]
        head, rest = chunk[0], chunk[1:]
        subs = [{"title": t["title"],
                 "points": ([{"title": t["note"]}]
                            if t.get("note") and t["note"] != t["title"] else [])}
                for t in rest]
        prop = props[i // per] if (i // per) < len(props) else {}
        if not (isinstance(prop, dict) and _real_title(prop.get("prompt"), 600)):
            prop = {"prompt": f"a 3D object symbolising '{head['title']}'"}
        # name the stub after the section (not the possibly-colliding map prop)
        # so every section gets its own <slug>.glb + prompt sidecar
        prop = {"name": head["title"], "prompt": prop.get("prompt", "")}
        sections.append({"title": head["title"], "summary": head.get("note", ""),
                         "subsections": subs, "prop": prop})
    words = " ".join(t["title"] for t in uniq[:6]).split()
    subject = " ".join(dict.fromkeys(w for w in words if len(w) > 3))
    return {"subject": subject or uniq[0]["title"], "sections": sections,
            "relations": rels}


def _plan_is_weak(plan, topic_count: int) -> bool:
    """A reduce plan is 'weak' if it lost most of the material the map found —
    a 1-2 section map from dozens of topics means the reduce model flaked."""
    secs = plan.get("sections") or []
    if len(secs) < 2:
        return True
    kept = sum(len(s.get("subsections") or []) for s in secs) + len(secs)
    return kept < max(3, topic_count * 0.34)


def build_plan(candidates, client, model, log=None, attempts: int = 2) -> dict:
    """Reduce merged map candidates into the final validated plan. Falls back
    to a candidates-only plan rather than failing when the reduce model cannot
    produce valid JSON — 'a usable map' beats 'nothing happened'."""
    merged = {"topics": [], "relations": [], "props": []}
    for c in candidates:
        merged["topics"].extend(c.get("topics") or [])
        merged["relations"].extend(c.get("relations") or [])
        merged["props"].extend(c.get("props") or [])
    if not merged["topics"]:
        raise DistillError("no topics survived the map pass")
    payload = json.dumps(merged, ensure_ascii=False)[:12000]
    warn = log or (lambda m: None)
    last_err: Exception | None = None
    reduced = None
    for n in range(attempts):
        extra = "" if n == 0 else "\n(PREVIOUS REPLY WAS INVALID — JSON only.)"
        try:
            raw = salvage_json(client.chat_json(
                model, REDUCE_SYS, REDUCE_USER + payload + extra,
                max_tokens=2200, temperature=0.1))
            cand_plan = validate_plan(raw, warn=warn)
            # a 1-2 section reduce over dozens of topics means the model flaked
            if _plan_is_weak(cand_plan, len(merged["topics"])) and n + 1 < attempts:
                last_err = DistillError("reduce plan lost most candidate topics")
                if log:
                    log(f"reduce attempt {n + 1} weak; retrying")
                continue
            reduced = cand_plan
            break
        except Cancelled:
            raise
        except Exception as e:                      # noqa: BLE001
            last_err = e
            if log:
                log(f"reduce attempt {n + 1} failed: {e}")
    if reduced is not None and not _plan_is_weak(reduced, len(merged["topics"])):
        return reduced
    # model reduce failed or was weak — build a guaranteed plan from map topics
    if log:
        log(f"reduce unusable ({last_err}); building the map directly from "
            f"{len(merged['topics'])} candidate topics")
    fallback = _plan_from_candidates(candidates)
    if fallback:
        return validate_plan(fallback, warn=warn)
    if reduced is not None:                 # nothing better — keep the reduce
        return reduced
    raise DistillError(f"could not distill a plan: {last_err}")


def distill(segments, client, model, log=None, progress=None,
            window_chars: int = 4200) -> dict:
    """Full map+reduce over the transcript. `segments` = [(t_seconds, text)].
    `progress(frac, label)` (frac 0..1) is optional — the map pass is the slow
    part for long videos, so it drives the progress wheel."""
    if not segments:
        raise DistillError("empty transcript — nothing to distill")
    windows, cur, size = [], [], 0
    for t, text in segments:
        item = (t, text)
        cur.append(item)
        size += len(text) + 12
        if size >= window_chars:
            windows.append(cur)
            cur, size = [], 0
    if cur:
        windows.append(cur)

    def _mp(frac, label):
        if progress:
            progress(0.02 + 0.78 * frac, label)

    candidates = map_windows(windows, client, model, log=log, progress=_mp)
    if not candidates:
        raise DistillError("the chat model produced no usable analysis — try a "
                           "larger chat model in the import dialog")
    if log:
        log("distill pass 2: reducing to one map plan")
    _mp(1.0, "Reducing to one map")
    return build_plan(candidates, client, model, log=log)
