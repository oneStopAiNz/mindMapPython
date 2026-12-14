"""Transcript timestamps for distilled topics (Qt-free, deterministic).

The chat models do not reliably carry timestamps, so we recover them by
MATCHING each plan node's title back to the real whisper segments (which DO
have accurate start times). A node's `t` (seconds) is the start of the segment
whose words best overlap the title — model-independent and honest.

Used by tree2scene to stamp topics, and by the viewport double-click to seek the
source video to that point (§6.14).
"""

from __future__ import annotations

import re

_STOP = {
    "the", "a", "an", "and", "or", "of", "to", "in", "on", "for", "with", "is",
    "are", "we", "you", "it", "this", "that", "as", "at", "by", "from", "so",
    "will", "can", "have", "has", "be", "there", "here", "what", "how", "why",
}
_WORD = re.compile(r"[a-z0-9]+")


def tokenize(text) -> set:
    return {w for w in _WORD.findall(str(text).lower()) if len(w) > 2
            and w not in _STOP}


def format_tc(seconds) -> str:
    s = int(max(0.0, float(seconds)))
    h, rem = divmod(s, 3600)
    m, sec = divmod(rem, 60)
    return f"{h}:{m:02d}:{sec:02d}" if h else f"{m}:{sec:02d}"


def parse_tc(value, *, max_seconds=None):
    """'mm:ss' | 'hh:mm:ss' | '90' | 90.0 -> float seconds, or None."""
    if value is None:
        return None
    if isinstance(value, (int, float)):
        v = float(value)
    else:
        parts = str(value).strip().split(":")
        if not parts or not all(p.strip().isdigit() or _is_num(p) for p in parts):
            return None
        v = 0.0
        for p in parts:
            try:
                v = v * 60 + float(p)
            except ValueError:
                return None
    if max_seconds is not None and v > max_seconds:
        return None
    return v


def _is_num(s) -> bool:
    try:
        float(s)
        return True
    except ValueError:
        return False


def match_time(title, segments):
    """Best segment start (seconds) whose words overlap `title`, else None.
    Score = |title ∩ segment| / |title| plus a small substring bonus; requires at
    least one shared content token so unrelated titles never match."""
    tt = tokenize(title)
    if not tt or not segments:
        return None
    low = str(title).lower().strip()
    best_t, best_score = None, 0.0
    for t, text in segments:
        st = tokenize(text)
        if not st:
            continue
        shared = len(tt & st)
        if not shared and not (low and low in str(text).lower()):
            continue
        score = shared / len(tt) + (0.15 if low and low in str(text).lower() else 0.0)
        if score > best_score or (score == best_score and best_t is not None
                                  and t < best_t):
            best_t, best_score = t, score
    return best_t


def _stamp(node, segments):
    if node.get("t") is None:                     # trust a sane model value
        m = match_time(node.get("title", ""), segments)
        if m is not None:
            node["t"] = m


def attach_timestamps(plan, segments) -> int:
    """Fill `t` (seconds) on every section/subsection/point (mutates the plan)
    by matching node titles to the transcript. Returns how many nodes are stamped."""
    count = 0
    for sec in plan.get("sections") or []:
        _stamp(sec, segments)
        for sub in sec.get("subsections") or []:
            _stamp(sub, segments)
            for pt in sub.get("points") or []:
                _stamp(pt, segments)
    for node in _all_nodes(plan):
        if node.get("t") is not None:
            count += 1
    return count


def _all_nodes(plan):
    for sec in plan.get("sections") or []:
        yield sec
        for sub in sec.get("subsections") or []:
            yield sub
            for pt in sub.get("points") or []:
                yield pt
