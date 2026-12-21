"""Transcript -> structured mind-map plan, driven by a local chat model.

Five focused passes keep every prompt small enough for 1.5B-8B instruct
models, and give the map real outline structure instead of a flat re-listing:

  MAP       each ~5-minute transcript window -> candidate topics (assertion-
            style titles + a one-line note each), local relations, props.
  DIGEST    all candidates deduped into a numbered, timestamped list — the
            WHOLE lecture reaches the architect, not just 12 000 chars of it.
  OUTLINE   the numbered topics -> 4-7 chronological modules (index
            assignments only — the skeleton of the "compressed video").
  DETAIL    the section tree inside that skeleton: module -> concepts ->
            claims/examples with notes (relations deliberately de-emphasised).
  LINK +    two tiny follow-up calls: typed cross-links until the sections
  NOTES     form one connected argument, and a plain one-liner for every
            node that lacks one — the accessibility pass.

The schema layer (JSON salvage, validation/clamping, placeholder filtering,
prompts) lives in ``mindmap.ai.plan_schema`` and is re-exported here so callers
and tests keep importing from ``distill``. This module is the ORCHESTRATION only.

Robustness for weak local models: the map pass tolerates varied shapes; every
extra pass degrades to "keep what we had" on failure; and if the *detail* pass
fails OR collapses to a degenerate plan, ``build_plan`` falls back to the
module outline (deterministic) or the surviving map-pass topics — a long video
always yields a scene, never silent nothing.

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
    OUTLINE_SYS, OUTLINE_USER, LINK_SYS, LINK_USER, NOTES_SYS, NOTES_USER,
    format_candidates, validate_outline, validate_links, validate_notes,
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
                max_tokens=1400, temperature=0.3))
            topics = _MAP_TOPICS(doc)
            if isinstance(doc, dict) and not topics:
                # some models answer the map prompt with the final-plan schema
                topics = _MAP_TOPICS({"topics": [
                    {"title": s.get("title") or s.get("name"),
                     "note": s.get("summary") or s.get("note")}
                    for s in (doc.get("sections") or []) if isinstance(s, dict)]})
            props = (doc.get("props") or doc.get("props_suggested") or []) if isinstance(doc, dict) else []
            rels = (doc.get("relations") or []) if isinstance(doc, dict) else []
            out.append({"topics": topics, "relations": rels, "props": props,
                        # window start (seconds): the digest groups by it so
                        # the outline pass sees the lecture's chronology
                        "_t": float(win[0][0]) if win else 0.0})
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
    map is never empty when at least one window yielded anything.

    2026-12-22: topics are collected ROUND-ROBIN across the window candidates
    (one from each window, then another…), so when validate_plan clamps to
    MAX_SECTIONS the surviving head still samples the WHOLE lecture — a
    flat fallback must never starve the tail just because it came first."""
    topics, rels, props = [], [], []
    for c in candidates:
        rels.extend(c.get("relations") or [])
        props.extend(c.get("props") or [])
    docs = [c.get("topics") or [] for c in candidates]
    longest = max((len(d) for d in docs), default=0)
    seen, uniq = set(), []
    for pick in range(longest):
        for d in docs:
            if pick >= len(d):
                continue
            t = d[pick]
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


def build_outline(digest, items, client, model, log=None) -> list:
    """B: one focused chat call — numbered topics in, chronological module
    skeleton out. Returns [] (never raises) when the model cannot do it."""
    say = log or (lambda m: None)
    try:
        raw = salvage_json(client.chat_json(
            model, OUTLINE_SYS, OUTLINE_USER + digest,
            max_tokens=2000, temperature=0.2))
        outline = validate_outline(raw, len(items))
        if outline:
            say("modules: " + " | ".join(m["title"] for m in outline))
        else:
            say("outline pass produced no usable modules; reduce runs outline-less")
        return outline
    except Cancelled:
        raise
    except Exception as e:                                # noqa: BLE001
        say(f"outline pass skipped: {e}")
        return []


def _plan_from_outline(outline, items, candidates) -> dict:
    """Deterministic assembly when the detail pass fails but the outline
    survived: modules become sections, member topics become subsections
    (notes kept), overflow members become points of the last subsection."""
    if not outline:
        return {}
    props = []
    for doc in candidates or []:
        props.extend(p for p in (doc.get("props") or []) if isinstance(p, dict))
    sections = []
    for i, mod in enumerate(outline):
        subs = []
        for k in mod["topics"][:MAX_SUBS]:
            it = items[k - 1]
            subs.append({"title": it["title"], "note": it["note"], "points": []})
        for k in mod["topics"][MAX_SUBS:]:
            it = items[k - 1]
            if subs and len(subs[-1]["points"]) < MAX_POINTS:
                subs[-1]["points"].append({"title": it["title"], "note": it["note"]})
        prop = props[i] if i < len(props) else {}
        sections.append({"title": mod["title"], "summary": mod["gist"],
                         "subsections": subs,
                         "prop": {"name": mod["title"],
                                  "prompt": prop.get("prompt", "")}})
    if len(sections) < 2:
        return {}
    words = " ".join(s["title"] for s in sections[:3]).split()
    subject = " ".join(dict.fromkeys(w for w in words if len(w) > 3)) \
        or sections[0]["title"]
    rels = []
    for doc in candidates or []:
        rels.extend(r for r in (doc.get("relations") or []) if isinstance(r, dict))
    return {"subject": subject, "sections": sections, "relations": rels}


def _node_lines(plan):
    """(ids, outline listing) for the link/notes prompts: sections with their
    gist plus subsection ids — shallow enough for tiny models to reference."""
    ids, lines = set(), []
    for s in plan.get("sections") or []:
        ids.add(s["id"])
        gist = f" — {s['summary']}" if s.get("summary") else ""
        lines.append(f"{s['id']}: {s['title']}{gist}")
        for sub in s.get("subsections") or []:
            ids.add(sub["id"])
            lines.append(f"{sub['id']}: {sub['title']}")
    return ids, lines[:40]


def refine_relations(plan, client, model, log=None):
    """C: a focused cross-link pass with a coverage contract. Small models
    asked for tree AND links in one reply deliver neither; asked only for links
    on a tiny node list they deliver a web. Existing (reduce/fallback) links
    stay first; the plan keeps whatever it had on any failure."""
    say = log or (lambda m: None)
    ids, lines = _node_lines(plan)
    linked = set()
    for r in plan.get("relations") or []:
        linked.add(str(r.get("from")).split(".")[0])
        linked.add(str(r.get("to")).split(".")[0])
    lonely = [s["id"] for s in plan.get("sections") or []
              if s["id"] not in linked]
    if len(plan.get("sections") or []) < 2:
        return
    hint = ("Sections still isolated: " + ", ".join(lonely) + ".\n") if lonely else ""
    try:
        raw = salvage_json(client.chat_json(
            model, LINK_SYS, LINK_USER + hint + "\n".join(lines),
            max_tokens=1200, temperature=0.2))
        new = validate_links(raw, ids)
    except Cancelled:
        raise
    except Exception as e:                                # noqa: BLE001
        say(f"cross-link pass skipped: {e}")
        return
    seen = {(r.get("from"), r.get("to"), r.get("kind"))
            for r in plan.get("relations") or []}
    added = [r for r in new
             if (r["from"], r["to"], r["kind"]) not in seen]
    if not added:
        say("cross-link pass added nothing new")
        return
    plan["relations"] = (list(plan.get("relations") or []) + added)[:MAX_RELATIONS]
    say(f"cross-links: +{len(added)}")


def fill_notes(plan, client, model, log=None):
    """D: one chat call giving every bare node a plain one-liner (sections
    without a summary, subsections/points without a note). Never blocks: on
    failure the map simply keeps its terser boxes."""
    say = log or (lambda m: None)
    missing = {}
    for s in plan.get("sections") or []:
        if not s.get("summary"):
            missing[s["id"]] = s["title"]
        for sub in s.get("subsections") or []:
            if not sub.get("note"):
                missing[sub["id"]] = sub["title"]
            for pt in sub.get("points") or []:
                if not pt.get("note"):
                    missing[pt["id"]] = pt["title"]
    if not missing:
        return
    missing = dict(list(missing.items())[:40])            # payload stays small
    body = "\n".join(f"{nid}: {title}" for nid, title in missing.items())
    try:
        raw = salvage_json(client.chat_json(
            model, NOTES_SYS, NOTES_USER + body,
            max_tokens=1600, temperature=0.2))
        notes = validate_notes(raw, set(missing))
    except Cancelled:
        raise
    except Exception as e:                                # noqa: BLE001
        say(f"notes pass skipped: {e}")
        return
    done = 0
    for s in plan.get("sections") or []:
        if not s.get("summary") and s["id"] in notes:
            s["summary"] = notes[s["id"]]
            done += 1
        for sub in s.get("subsections") or []:
            if not sub.get("note") and sub["id"] in notes:
                sub["note"] = notes[sub["id"]]
                done += 1
            for pt in sub.get("points") or []:
                if not pt.get("note") and pt["id"] in notes:
                    pt["note"] = notes[pt["id"]]
                    done += 1
    say(f"notes filled: {done}/{len(missing)}")


def build_plan(candidates, client, model, log=None, attempts: int = 2) -> dict:
    """Outline -> detail -> cross-link -> notes (2026-12-21 rework).

    The single reduce call used to invent hierarchy AND links AND prose from a
    truncated flat blob — small models answered with a shallow, unlinked map.
    Each pass now asks one small thing:
      1. digest   deduped, numbered, timestamped topics (the WHOLE lecture,
                  not the first 12 000 chars),
      2. outline  chronological modules as topic-number assignments,
      3. detail   the section tree inside that skeleton,
      4. links    a focused cross-link pass,
      5. notes    a gloss for every bare node.
    Any pass may fail — the outline is optional, the old flat fallback still
    guarantees a map, and links/notes keep whatever the plan already had."""
    say = log or (lambda m: None)
    digest, items = format_candidates(candidates)
    if not items:
        raise DistillError("no topics survived the map pass")

    outline = build_outline(digest, items, client, model, log=say)
    skeleton = json.dumps({"modules": outline}, ensure_ascii=False) if outline \
        else "None — group the topics into 4-7 chronological modules yourself."

    plan, last_err = None, None
    for n in range(attempts):
        extra = "" if n == 0 else "\n(PREVIOUS REPLY WAS INVALID — JSON only.)"
        try:
            raw = salvage_json(client.chat_json(
                model, REDUCE_SYS,
                REDUCE_USER + skeleton + "\nNumbered topics:\n" + digest + extra,
                max_tokens=5000, temperature=0.1))
            cand_plan = validate_plan(raw, warn=say)
            # a 1-2 section reduce over dozens of topics means the model flaked
            if _plan_is_weak(cand_plan, len(items)) and n + 1 < attempts:
                last_err = DistillError("reduce plan lost most candidate topics")
                say(f"reduce attempt {n + 1} weak; retrying")
                continue
            plan = cand_plan
            break
        except Cancelled:
            raise
        except Exception as e:                            # noqa: BLE001 — keep going
            last_err = e
            say(f"reduce attempt {n + 1} failed: {e}")

    if plan is None or _plan_is_weak(plan, len(items)):
        # model detail failed or was weak — assemble deterministically
        fallback = (_plan_from_outline(outline, items, candidates) if outline
                    else _plan_from_candidates(candidates))
        if fallback:
            say("building the map from the " +
                ("module outline" if outline else f"{len(items)} candidate topics"))
            plan = validate_plan(fallback, warn=say)
        elif plan is None:
            raise DistillError(f"could not distill a plan: {last_err}")

    refine_relations(plan, client, model, log=say)
    fill_notes(plan, client, model, log=say)
    return plan


def distill(segments, client, model, log=None, progress=None,
            window_chars: int = 4200) -> dict:
    """Full distill over the transcript (map windows -> build_plan's outline /
    detail / links / notes). `segments` = [(t_seconds, text)].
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
        log("distill pass 2: outline -> detail -> cross-links -> notes")
    _mp(1.0, "Structuring the outline")
    return build_plan(candidates, client, model, log=log)
