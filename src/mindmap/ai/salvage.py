"""JSON salvage for small-model replies (2026-12-22, split from plan_schema).

Local models produce broken JSON constantly: fences, trailing commas, echoed
prose — and, most often, a reply CUT OFF at the num_predict wall mid-value.
``salvage_json`` extracts one usable document from that mess:

  1. fence stripping, then TRUNCATION REPAIR when the reply starts as JSON but
     never closes — dangling fragments are cut back to the last complete
     element and open containers are closed depth-first, so a plan truncated
     after four sections still yields those four. Repair is attempted BEFORE
     the balanced-substring scan: otherwise a truncated outer document
     salvages as some tiny balanced interior object (the real-world failure
     that turned 64k-context long plans into "no usable sections");
  2. balanced-brace candidate scan over the raw text (first usable value);
  3. trailing-comma repair on each candidate.

Pure stdlib, Qt-free. ``DistillError`` lives here so plan_schema and distill
can both re-export it without a cycle.
"""

from __future__ import annotations

import json
import re

_TRAILING_COMMA = re.compile(r",\s*([}\]])")


class DistillError(RuntimeError):
    pass


def _repair_truncation(raw: str) -> str:
    """Best-effort completion of a JSON document cut off mid-stream (the
    num_predict wall — small models write long plans then stop mid-token).
    Drops any trailing incomplete element, then closes open strings/brackets
    depth-first. Returns '' when the doc is complete or nothing plausible
    remains."""
    s = raw
    in_str = esc = False
    stack = []
    for ch in s:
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
        elif ch in "{[":
            stack.append(ch)
        elif ch in "}]":
            if not stack:
                return ""            # structurally impossible: not our kind of cut
            stack.pop()
    if not stack and not in_str:
        return ""                    # balanced already — nothing to repair
    if in_str:
        # unterminated string: cut back before it opened, then drop a dangling
        # "key": fragment left behind
        q = s.rfind('"')
        s = s[:q] if q > 0 else ""
        s = re.sub(r'[,\{[]?\s*"[^"\[\]{},]*"\s*:\s*$', "", s)
    s = s.rstrip()
    while s and s[-1] in ",:":
        s = s[:-1]
    stack = []
    in_str = esc = False
    for ch in s:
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
        elif ch in "{[":
            stack.append(ch)
        elif ch in "}]":
            if stack:
                stack.pop()
    if not stack or in_str:
        return ""
    return s + "".join("}" if c == "{" else "]" for c in reversed(stack))


def salvage_json(text: str):
    """Best-effort extraction of the first usable JSON value from a chat
    completion — including REPAIR of a reply cut off at the token limit.
    Raises DistillError when nothing parses."""
    raw = str(text or "").strip()
    if not raw:
        raise DistillError("empty model output")
    if raw.startswith("```"):
        raw = re.sub(r"^```[a-zA-Z]*\s*", "", raw)
        raw = re.sub(r"\s*```\s*$", "", raw)
    if raw[:1] in "{[":
        repaired = _repair_truncation(raw)          # '' for complete documents
        for attempt in (repaired, _TRAILING_COMMA.sub(r"\1", repaired or "")):
            try:
                if attempt:
                    return json.loads(attempt)
            except ValueError:
                continue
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
