#!/usr/bin/env python3
"""Turn an agent's chain-of-thought spec into a nested MindMapApp scene set.

Stdlib-only. Writes everything under  <repo>/sessions/<session-slug>/ :

    sessions/<slug>/<slug>.json          main scene (the session root)
    sessions/<slug>/<slug>/<Node>.json   nested scenes for scene:true nodes

The folder/file layout and the subscene link paths mirror exactly what the
app's own `o` key produces (app/subscene.py:subscene_target), so Back / Home /
Forward scene navigation works out of the box. Scene bytes are produced by the
app's own codec (src/mindmap/io/scene_json.py:encode_scene) so every file is
web-shape-faithful.

Usage:
    python build_thoughtmap.py --spec sessions/<slug>/spec.json [--open]
    python build_thoughtmap.py --spec - < spec.json        (stdin)

Re-running with the same spec regenerates the whole folder (idempotent);
hand-edits saved over generated scenes from within the app WILL be lost.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import shutil
import subprocess
import sys
from pathlib import Path

# ----------------------------------------------------------------- constants
# Node kinds -> topic colour (hex). Chosen to read well against the app's
# dark neon world (black fog, blue lights, yellow links).
KIND_COLORS = {
    "goal":     "#00e5ff",   # the session objective (root)
    "lane":     "#7e57c2",   # top-level execution lane / phase / subagent
    "thought":  "#4f83ff",   # a step of internal reasoning (default)
    "decision": "#ffb300",   # a choice made, with alternatives behind it
    "action":   "#43a047",   # something the agent did (edit, run, fetch)
    "finding":  "#ab47bc",   # information learned from the environment
    "risk":     "#e53935",   # danger, regression, unresolved doubt
    "question": "#d4e157",   # open question left for the user / next session
    "outcome":  "#eeeeee",   # result / deliverable / verification evidence
}
DEFAULT_KIND = "thought"

ROOT_Y = 150.0            # root topic height above the grid
FLOOR_Y = 60.0            # lowest ring height
Y_DROP = 18.0             # per-depth descent (the fan tilts down as it widens)
MAX_RING = 1150.0         # world radius clamp so far-clip stays sane

# Text contrast: the codec defaults textHexColorOverride to the box colour,
# which renders 3D text unreadable on its own cube. The world lights (dim
# ambient + blue directional) and fog render coloured boxes MUCH darker than
# their nominal hex, so near-white text is right for every box except the
# genuinely pale ones (outcome white) — those get ORANGE, which stays readable
# whether the cube lit or fell into fog (near-black did not).
TEXT_ON_DARK = "#eef3ff"
TEXT_ON_LIGHT = "#ff9100"


def text_hexc(box_hex: str) -> str:
    r, g, b = (int(box_hex[i:i + 2], 16) / 255.0 for i in (1, 3, 5))
    return TEXT_ON_LIGHT if 0.299 * r + 0.587 * g + 0.114 * b > 0.85 else TEXT_ON_DARK

# Text geometry (render/textgeom.py + relayout.py metrics): the rig draws each
# message line centred at ~6.2 world units per char, stacking lines at
# ~11.6 units. The box is sized to fully back that block.
CHAR_W = 6.2
LINE_H = 11.6
CAP_H = 9.0                 # drawn height of one line's glyphs
WRAP_LABEL = 24             # hard-wrap budget for the label lines
WRAP_DETAIL = 30            # ... for the detail lines
MAX_LINES = 7               # wall-of-text guard
PAD_X = 14.0                # backdrop margin around the text block
PAD_Y = 16.0
SCALE_PAD = 0.02            # extra 2% breathing room on every box dimension
V_PAD = 0.05                # FURTHER vertical-only padding for the backdrop

# The viewport paints a fixed 24-entry point-light uniform array and grants
# slots first-come-first-served in scene order (app/viewport_paint.py
# _paint_topic_lights; htmlexport mirrors the cap). Topics beyond the 24th lit
# entity silently run on ambient only — so the generator budgets them.
LIGHT_BUDGET = 24

TOPIC_H = {"goal": 100.0, "lane": 85.0}   # box height by kind (rest: 65)
BOX_D = 50.0


def die(msg: str) -> None:
    print(f"[thoughtmap] ERROR: {msg}", file=sys.stderr)
    sys.exit(1)


def warn(msg: str) -> None:
    print(f"[thoughtmap] warn: {msg}")


# ---------------------------------------------------------------- repo plumbing
def find_repo_root(start: Path) -> Path:
    p = start.resolve()
    for cand in [p, *p.parents]:
        if (cand / "src" / "mindmap" / "io" / "scene_json.py").is_file():
            return cand
    die("could not locate the mindmap repo root (src/mindmap/io/scene_json.py "
        "not found above the script) — run this skill from inside the repo")


def load_codec(root: Path):
    sys.path.insert(0, str(root / "src"))
    try:
        from mindmap.io import scene_json as codec
    except Exception as exc:                     # pragma: no cover
        die(f"cannot import the scene codec from {root / 'src'}: {exc}")
    return codec


def find_app_exe(root: Path, skill_dir: Path) -> list[str] | None:
    """Command prefix that opens a scene file, preferring the one-file exe."""
    env = (sys.environ.get("MINDMAP_EXE") or "").strip()
    if env and Path(env).is_file():
        return [env]
    for cand in (skill_dir / "bin" / "MindMapApp.exe", root / "MindMapApp.exe"):
        if cand.is_file():
            return [str(cand)]
    dist = sorted(root.glob("dist/MindMapApp-*-win64/MindMapApp.exe"),
                  key=lambda p: p.stat().st_mtime, reverse=True)
    if dist:
        return [str(dist[0])]
    py = root / ".venv" / "Scripts" / "python.exe"
    if py.is_file():
        return [str(py), "-m", "mindmap.app.main"]
    return None


# ------------------------------------------------------------------ text utils
def slugify(text: str, maxlen: int = 42) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", (text or "").lower()).strip("-")
    return (s[:maxlen].rstrip("-")) or "node"


def first_line(text: str, limit: int = 46) -> str:
    line = (text or "").strip().splitlines()[0] if text else ""
    return line if len(line) <= limit else line[: limit - 1].rstrip() + "…"


def wrap(text: str, width: int) -> list[str]:
    """Word-wrap into lines <= width chars; over-long words are cut."""
    out: list[str] = []
    for para in re.split(r"\s*\n\s*", str(text or "").strip()):
        words, cur = para.split(), ""
        for w in words:
            while len(w) > width:            # unbreakable run (a long path...)
                if cur:
                    out.append(cur)
                    cur = ""
                out.append(w[:width])
                w = w[width:]
            cand = f"{cur} {w}".strip()
            if len(cand) <= width:
                cur = cand
            else:
                if cur:
                    out.append(cur)
                cur = w
        out.append(cur)
    return [ln for ln in out if ln]


def topic_message(node: dict) -> str:
    """Label + detail wrapped into short stacked lines (readable backdropped
    text beats one long line running past the cube)."""
    label = " ".join(str(node.get("label") or "").split())
    lines = wrap(label[:150], WRAP_LABEL)
    detail = " ".join(str(node.get("detail") or "").split())
    if detail:
        lines += wrap(detail[:220], WRAP_DETAIL)
    if len(lines) > MAX_LINES:
        lines = lines[:MAX_LINES - 1] + [lines[MAX_LINES - 1][:WRAP_DETAIL - 1] + "…"]
    return "\n".join(lines)


def box_scale(message: str, kind: str, depth: int) -> list:
    """Box big enough to fully back the wrapped text block (centred)."""
    lines = message.split("\n")
    longest = max((len(ln) for ln in lines), default=8)
    w = min(430.0, max(55.0, longest * CHAR_W + PAD_X * 2)) * (1.0 + SCALE_PAD)
    h_text = (len(lines) - 1) * LINE_H + CAP_H + PAD_Y * 2
    h = max(h_text, TOPIC_H.get(kind, 65.0 if depth > 1 else 75.0))
    return [w, min(h * (1.0 + SCALE_PAD + V_PAD), 260.0), BOX_D * (1.0 + SCALE_PAD)]


# -------------------------------------------------------------------- spec read
def load_spec(path: str) -> dict:
    raw = sys.stdin.read() if path == "-" else Path(path).read_text("utf-8")
    try:
        spec = json.loads(raw)
    except json.JSONDecodeError as exc:
        die(f"spec is not valid JSON: {exc}")
    if not isinstance(spec, dict) or not isinstance(spec.get("root"), dict):
        die('spec must be an object with a "root" node object')
    if not str(spec["root"].get("label") or "").strip():
        die("spec.root needs a non-empty label (the session topic)")
    spec.setdefault("session", first_line(str(spec["root"]["label"]), 60))
    spec.setdefault("lights", "all")
    if spec["lights"] not in ("all", "branches", "none"):
        die('spec.lights must be "all" | "branches" | "none"')
    return spec


def validate(node: dict, path: str, ids: dict, seen_ids: set) -> None:
    kind = node.get("kind", DEFAULT_KIND)
    if kind not in KIND_COLORS:
        warn(f"{path}: unknown kind {kind!r} -> treated as {DEFAULT_KIND!r}")
    if not str(node.get("label") or "").strip():
        die(f"{path}: every node needs a label")
    nid = node.get("id")
    if nid:
        if nid in ids:
            die(f"{path}: duplicate node id {nid!r}")
        ids[nid] = path
    else:
        seen_ids.add(path)
    for l in node.get("links") or []:
        if not isinstance(l, str):
            die(f"{path}: links must be a list of node-id strings")
    for i, ch in enumerate(node.get("children") or []):
        if not isinstance(ch, dict):
            die(f"{path}.children[{i}]: must be an object")
        validate(ch, f"{path}/{i}", ids, seen_ids)


# ----------------------------------------------------------------------- layout
def leaves(node: dict) -> int:
    """Sector weight: a scene portal counts as a single leaf here."""
    kids = [] if node.get("scene") else (node.get("children") or [])
    return sum(leaves(k) for k in kids) or 1


def layout_scene(root_node: dict) -> dict:
    """id(node)->[x,y,z] via proportional sectors, widening rings per depth."""
    placed: dict[int, list] = {}
    n_topics = [0]

    def walk(node: dict, depth: int, a0: float, a1: float) -> None:
        n_topics[0] += 1
        if depth == 0:
            placed[id(node)] = [0.0, ROOT_Y, 0.0]
        else:
            ring = min(MAX_RING, depth * (310.0 + 18.0 * math.sqrt(n_topics[0])))
            ang = (a0 + a1) / 2.0
            y = max(FLOOR_Y, ROOT_Y - Y_DROP * (depth - 1))
            placed[id(node)] = [ring * math.cos(ang), y, ring * math.sin(ang)]
        kids = [] if node.get("scene") else (node.get("children") or [])
        total = sum(leaves(k) for k in kids) or 1
        cur = a0
        for k in kids:
            span = (a1 - a0) * leaves(k) / total
            walk(k, depth + 1, cur, cur + span)
            cur += span

    walk(root_node, 0, 0.0, 2.0 * math.pi)
    return placed


# ------------------------------------------------------------------ scene emit
class Builder:
    def __init__(self, sessions_dir: Path, lights_mode: str, codec):
        self.sessions = sessions_dir
        self.lights_mode = lights_mode
        self.encode = codec.encode_scene
        self.to_rgb = codec.as_rgb01
        self.box_y = codec.BOX_Y_OFFSET
        self.queue: list[tuple[dict, Path]] = []   # (root node, scene file)
        self.files: list[Path] = []

    def build(self, spec: dict) -> Path:
        slug = slugify(str(spec["session"]), 60)
        main = self.sessions / slug / f"{slug}.json"
        nested = main.parent / main.stem      # sessions/<slug>/<slug>/ tree only
        if nested.is_dir():
            # regeneration owns the nested tree: drop the old scene files so
            # renamed/removed subtrees never linger as orphans (spec.json and
            # viewer.html live one level up in sessions/<slug>/ and survive)
            shutil.rmtree(nested)
        root = spec["root"]
        if root.get("scene"):
            warn("spec.root scene:true ignored — the main scene IS the scene")
        self.queue.append((root, main))
        while self.queue:
            node, scene_path = self.queue.pop(0)
            # This node is now a scene ROOT; its portal flag already served in
            # the parent scene. Leaving it set would make the node re-enqueue
            # itself as a child scene of itself (infinite) and hide its
            # children from the layout. The parent write finished before this
            # pop (FIFO), so mutating it here is safe.
            node["scene"] = False
            self.write_scene(node, scene_path, spec)
        return main

    # -- one scene file -----------------------------------------------
    def write_scene(self, root_node: dict, scene_path: Path, spec: dict) -> None:
        placed = layout_scene(root_node)
        topics, links, local_ids = [], [], {}
        n = len(placed)
        if n > 40:
            warn(f"{scene_path.name}: {n} topics in one scene — consider "
                 "scene:true on dense subtrees to split the view")

        used: set[str] = set()
        depths: list[int] = []
        wants: list[bool] = []

        def make_uid(node: dict) -> str:
            stem = slugify(str(node.get("label")), 18) or "t"
            i = 1
            while f"{stem}-{i}" in used:
                i += 1
            used.add(f"{stem}-{i}")
            return f"{stem}-{i}"

        def walk(node: dict, depth: int, parent_uid: str | None) -> None:
            kind = node.get("kind") or ("goal" if depth == 0 else DEFAULT_KIND)
            if kind not in KIND_COLORS:
                kind = DEFAULT_KIND        # never leave the box colour unset
            uid = make_uid(node)
            if node.get("id"):
                local_ids[node["id"]] = uid
            hexc = KIND_COLORS.get(kind, KIND_COLORS[DEFAULT_KIND])
            rgb = list(self.to_rgb(hexc))
            light_off = not (self.lights_mode == "all"
                             or (self.lights_mode == "branches" and depth <= 1))
            msg = topic_message(node)
            p = placed[id(node)]
            t = {"uid": uid, "pos": placed[id(node)],
                 "spawn": placed[id(node)], "rot": [0.0, 0.0, 0.0],
                 "scale": box_scale(msg, kind, depth), "color": rgb,
                 "message": msg, "light_off": light_off,
                 # The codec's default label anchor sits in the box's upper
                 # third, where a multi-line block pokes past the cube; pin it
                 # to the box-face centre so the sized box reads as a backdrop.
                 "text_position": [p[0], p[1] + self.box_y, p[2]],
                 # text stays readable against the box; light/glow keeps the
                 # kind colour so the cube still reads as its role at a glance
                 "overrides": {"textHexColorOverride": text_hexc(hexc)}}
            if node.get("scene"):
                t["subscene"] = self.enqueue_child(node, scene_path)
            topics.append(t)
            depths.append(depth)
            wants.append(not light_off)
            if parent_uid is not None:
                links.append({"parent": parent_uid, "child": uid,
                              "helper": None})
            kids = [] if node.get("scene") else (node.get("children") or [])
            for k in kids:
                walk(k, depth + 1, uid)
            return uid

        walk(root_node, 0, None)
        # cross-links declared with ids (same-scene only)
        for node in self._iter_local(root_node):
            for ref in node.get("links") or []:
                src = local_ids.get(node.get("id") or "")
                dst = local_ids.get(ref)
                if src is None or dst is None:
                    warn(f"{scene_path.name}: link "
                         f"{node.get('id') or '?'} -> {ref}: both endpoints "
                         "must be ids of nodes expanded IN THIS scene")
                    continue
                links.append({"parent": src, "child": dst, "helper": None})

        # The viewport pool holds 24 lights, granted to the FIRST lit topics
        # in file order. Budget by importance (shallowest first, then spec
        # order), force the losers dark, and reorder the file breadth-first so
        # the winners are also first in line for the app's filter.
        lit = [i for i, w in enumerate(wants) if w]
        if len(lit) > LIGHT_BUDGET:
            winners = sorted(lit, key=lambda i: (depths[i], i))
            keep = set(winners[:LIGHT_BUDGET])
            for i in lit:
                if i not in keep:
                    topics[i]["light_off"] = True
            order = sorted(range(len(topics)),
                           key=lambda i: (depths[i], i))
            topics[:] = [topics[i] for i in order]
            warn(f"{scene_path.name}: {len(lit)} topics want lights but the "
                 f"viewport pool holds {LIGHT_BUDGET} — lit the outermost "
                 f"rings, {len(lit) - LIGHT_BUDGET} run on ambient only "
                 "(use scene:true to split dense lanes into their own scenes)")
        elif lit:
            order = sorted(range(len(topics)),
                           key=lambda i: (depths[i], i))
            topics[:] = [topics[i] for i in order]

        rmax = max((math.hypot(p[0], p[2]) for p in placed.values()),
                   default=0.0)
        state = {
            "camera": {"position": [0.0, max(220.0, rmax * 0.55),
                                    -max(400.0, min(1150.0, rmax + 350.0))],
                       "rotation": [0.0, 0.0, 0.0]},
            "target": [0.0, 70.0, 0.0],
            "topics": topics, "links": links, "fillers": [],
        }
        doc = self.encode(state)
        scene_path.parent.mkdir(parents=True, exist_ok=True)
        scene_path.write_text(json.dumps(doc, indent=4), encoding="utf-8")
        self.files.append(scene_path)

    def _iter_local(self, node: dict):
        yield node
        if not node.get("scene"):
            for k in node.get("children") or []:
                yield from self._iter_local(k)

    # -- child scene (mirrors app/subscene.py:subscene_target) ---------
    def enqueue_child(self, node: dict, scene_path: Path) -> str:
        stem = slugify(str(node.get("label")), 42) or "scene"
        folder = scene_path.parent / scene_path.stem
        i = 1
        while (folder / f"{stem}.json").exists() or any(
                p.parent == folder and p.stem == stem for p in self.files):
            stem = slugify(str(node.get("label")), 38) + f"-{i}"
            i += 1
        self.queue.append((node, folder / f"{stem}.json"))
        return (folder / f"{stem}.json").relative_to(
            scene_path.parent).as_posix()


# ------------------------------------------------------------------------ main
def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--spec", required=True,
                    help='thought-spec JSON file, or "-" for stdin')
    ap.add_argument("--out-root", default=None,
                    help="sessions root (default: <repo>/sessions)")
    ap.add_argument("--title", default=None,
                    help="override spec.session for the folder name")
    ap.add_argument("--open", dest="open_app", action="store_true",
                    help="launch the MindMap app on the main scene when done")
    args = ap.parse_args(argv)

    script = Path(__file__).resolve()
    root = find_repo_root(script.parent)
    codec = load_codec(root)
    sessions = Path(args.out_root) if args.out_root else root / "sessions"
    sessions.mkdir(parents=True, exist_ok=True)

    spec = load_spec(args.spec)
    ids: dict = {}
    validate(spec["root"], "root", ids, set())
    if args.title:
        spec["session"] = args.title

    builder = Builder(sessions, spec["lights"], codec)
    main_path = builder.build(spec)

    rel = main_path.relative_to(root).as_posix() if (
        main_path.is_relative_to(root)) else str(main_path)
    print(f"[thoughtmap] session : {spec['session']}")
    print(f"[thoughtmap] main    : {rel}")
    for f in builder.files[1:]:
        r = f.relative_to(root).as_posix() if f.is_relative_to(root) else str(f)
        print(f"[thoughtmap]   nested: {r}")
    print(f"[thoughtmap] {len(builder.files)} scene file(s) written")

    if args.open_app:
        cmd = find_app_exe(root, script.parents[1])
        if not cmd:
            die("--open: no MindMapApp.exe (bin/, repo root, dist/) and no "
                ".venv — run scripts/sync_exe.ps1 or build with "
                "scripts/build_exe.ps1")
        subprocess.Popen([*cmd, str(main_path)], cwd=str(root))
        print(f"[thoughtmap] opened with: {' '.join(cmd)}")
    else:
        print(f"[thoughtmap] open with  : MindMapApp.exe \"{rel}\"   "
              "(see SKILL.md §Open)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
