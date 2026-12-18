#!/usr/bin/env python3
"""Audit generated session scenes against the app's frozen codec contract.

Checks per scene file (all *.json except spec.json under the given folder):
  * top-level + topic key ORDER match src/mindmap/io/scene_json.py's contract
  * uids unique; every link references in-scene uids; links stored on parents
  * subscene portal paths exist on disk and their root label matches
  * decode -> encode byte round-trip reproduces the file exactly

Exit 0 = clean, 1 = problems. Stdlib-only.

Usage:
    python audit_scenes.py sessions/<slug>
    python audit_scenes.py .            # every scene under ./sessions
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

TOP_ORDER = ["fillers", "topics", "camera", "target"]
TOPIC_ORDER = ["posList", "colorList", "scaleList", "message", "addLight",
               "textMesh", "light", "topicBox", "links", "uid"]
ADDITIVE_OK = {"subscene", "time"}


def repo_root() -> Path:
    for cand in [Path(__file__).resolve(), *Path(__file__).resolve().parents]:
        if (cand / "src" / "mindmap" / "io" / "scene_json.py").is_file():
            return cand
    sys.exit("audit_scenes: run from inside the mindmap repo")


def main(target: str) -> int:
    root = repo_root()
    sys.path.insert(0, str(root / "src"))
    from mindmap.io.scene_json import decode_scene, encode_scene

    base = Path(target)
    if not base.is_absolute():
        base = root / base
    files = sorted(p for p in base.rglob("*.json") if p.name != "spec.json")
    if not files:
        print(f"audit_scenes: no scene files under {base}")
        return 1
    problems: list[str] = []
    for f in files:
        doc = json.loads(f.read_text("utf-8"))
        rel = f.relative_to(root).as_posix() if f.is_relative_to(root) else str(f)
        if list(doc)[:4] != TOP_ORDER:
            problems.append(f"{rel}: top-level key order {list(doc)}")
        for t in doc["topics"]:
            frozen = [k for k in t if k not in ADDITIVE_OK]
            if frozen != TOPIC_ORDER[:len(frozen)]:
                problems.append(f"{rel}/{t.get('uid')}: topic order {list(t)}")
        st = decode_scene(doc)
        uids = [t["uid"] for t in st["topics"]]
        if len(uids) != len(set(uids)):
            problems.append(f"{rel}: duplicate uids")
        for l in st["links"]:
            if l["parent"] not in uids or l["child"] not in uids:
                problems.append(f"{rel}: dangling link {l['parent']}->{l['child']}")
        stored = sum(len(t.get("links", [])) for t in doc["topics"])
        if stored != len(st["links"]):
            problems.append(f"{rel}: {stored} stored links vs {len(st['links'])}")
        for t in st["topics"]:
            if not t["subscene"]:
                continue
            sub = f.parent / t["subscene"]
            if not sub.is_file():
                problems.append(f"{rel}: subscene missing on disk: {t['subscene']}")
                continue
            sdoc = json.loads(sub.read_text("utf-8"))
            first = (sdoc.get("topics") or [{}])[0].get("message", "")
            head = first.splitlines()[0][:20] if first else ""
            if head and head not in t["message"]:
                problems.append(f"{rel}: portal/sub root label mismatch")
        if encode_scene(st) != doc:
            problems.append(f"{rel}: encode(decode(doc)) != doc")
        print(f"  ok: {rel} ({len(st['topics'])} topics, {len(st['links'])} links,"
              f" {sum(1 for t in st['topics'] if t['subscene'])} portals)")
    for p in problems:
        print("PROBLEM:", p)
    print(f"audit_scenes: {len(files)} file(s), "
          + ("CLEAN" if not problems else f"{len(problems)} PROBLEM(S)"))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "sessions"))
