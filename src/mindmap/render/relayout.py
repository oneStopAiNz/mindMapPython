"""Re-Arrange Map — timestamp-ordered, non-overlapping layout (2026-12-14).

Pure, Qt-free and deterministic seed + relax algorithm behind Edit ▸
*Re-Arrange Map* (``app/viewport_relayout.py``). Video-distill maps fan out on
fixed rings (ai/tree2scene.py) whose spacing ignores box AND label extents, so
dense maps render as an overlapping blob. This module re-places every topic:

  * siblings (and the child-tour order through ``links``) are sorted by the
    topic's effective video time — own ``time`` when present, else the earliest
    time in its subtree, else None (stamped nodes sort first, stable) — so
    walking around a parent follows the order the topics were introduced.
    ``use_time=False`` skips the sorting entirely: the scene keeps its own
    sibling/tour order and only the de-overlap below runs;
  * a radial wedge seed allocates each subtree an angular slice proportional
    to its leaf count and a ring radius that fits the children's bounding
    boxes along the arc;
  * an iterative AABB push-apart (earlier topics have priority to stay put)
    plus a converging uniform scale-out guarantee **no two bounding boxes ever
    overlap** — the footprint covers the box AND the estimated 3D label width;
  * section placeholder assets (GLB stubs) ride along: hue-matched to their
    section (tree2scene colours prop and section with the same hue), placed
    radially outside the topic extent; anything unmatchable stays put.

Only the XZ plane is packed (the map reads on the ground plane); Y, scale,
spawn and every other field are untouched, so undo and the scene codec are
unaffected. Nothing here mutates the input dicts — the caller applies.
"""

from __future__ import annotations

import colorsys
import math

# --- tuning ------------------------------------------------------------------
DEFAULT_GAP = 46.0     # extra world units kept between footprints
LABEL_CAP = 900.0      # widest footprint a wall-of-text note may claim
CHAR_EM = 0.62         # helvetiker_bold-ish average advance per char (em)
TEXT_UNIT = 10.0       # font SIZE 100 x TOPIC.text_scale 0.1
MIN_RING = 150.0       # never nest children closer than this
SEED_RING_CAP = 2200.0  # seed generosity ceiling — compaction owns the fit
RELAX_PASSES = 90
COMPACT_ROUNDS = 14    # shrink/re-relax rounds (see _compact)
COMPACT_FACTOR = 0.93
COMPACT_PASSES = 16
SCALE_OUT_STEP = 1.18
SCALE_OUT_MAX = 40


def default_label_width(message, text_size=1.0) -> float:
    """Heuristic world width of a topic's 3D label (Qt-free fallback): the
    renderer scales the mesh by ``TOPIC.text_scale * text_size`` (SIZE 100),
    so the run is ``len * CHAR_EM * TEXT_UNIT * text_size`` world units."""
    longest = max((len(ln) for ln in str(message or "").split("\n")), default=0)
    return min(longest * CHAR_EM * TEXT_UNIT * float(text_size or 1.0), LABEL_CAP)


def face_label_width(face):
    """Exact metrics callback from a loaded ``TypeFace`` (Viewport.face);
    None when the font data has not been initialised yet."""
    if face is None:
        return None

    def measure(message, text_size=1.0):
        try:
            w_em = face.metrics(str(message or ""))[0]
        except Exception:
            return default_label_width(message, text_size)
        return min(w_em * TEXT_UNIT * float(text_size or 1.0) + 4.0, LABEL_CAP)
    return measure


def _xyz(p) -> tuple:
    try:
        return (float(p[0]), float(p[1]), float(p[2]))
    except (TypeError, IndexError, ValueError):
        return (0.0, 0.0, 0.0)


def _num(v, default=None):
    try:
        return None if v is None else float(v)
    except (TypeError, ValueError):
        return default


def footprint(topic, width_fn, pad=0.0) -> tuple:
    """(half_x, half_z) ground footprint: box extent vs label extent, grown by
    ``pad``, swept through the box's Y spin so rotated topics stay honest."""
    sc = topic.get("scale") or (50.0, 100.0, 50.0)
    sx = abs(_num(sc[0], 50.0) or 50.0)
    sz = abs(_num(sc[2], 50.0) or 50.0)
    rx = max(sx, width_fn(topic.get("message") or "",
                          topic.get("text_size", 1.0))) * 0.5
    rz = sz * 0.5 + 8.0                      # label extrusion + slack
    rot = _num((topic.get("rot") or (0.0, 0.0, 0.0))[1], 0.0) or 0.0
    if rot:
        c, s = abs(math.cos(rot)), abs(math.sin(rot))
        rx, rz = c * rx + s * rz, s * rx + c * rz
    return rx + pad, rz + pad


# --- tree + timestamps ---------------------------------------------------------

def build_tree(topics, links):
    """(by_uid, children, roots) with FIRST-PARENT link acceptance, so
    cyclic / cross links (relation connectors' second edge, user chords) can
    never strand a node or loop the traversal."""
    by = {t["uid"]: t for t in topics or [] if isinstance(t, dict) and t.get("uid")}
    children = {u: [] for u in by}
    parent = {}
    for l in links or []:
        a, b = l.get("a"), l.get("b")
        if a in by and b in by and a != b and b not in parent:
            parent[b] = a
            children[a].append(b)
    roots = [u for u in by if u not in parent]
    if not roots and by:                     # every node linked into a cycle
        roots = [next(iter(by))]
    return by, children, roots


def _walk(children, roots, by):
    """Iterative post-order over the (cycle-broken) forest: every reachable
    uid is yielded once, children strictly before their parent; disconnected
    leftovers follow in topic order."""
    visited, stack = set(), []
    for r in reversed(roots):
        if r not in visited:
            stack.append((r, False))
    while stack:
        n, done = stack.pop()
        if done:
            yield n
            continue
        if n in visited:
            continue
        visited.add(n)
        stack.append((n, True))
        for c in children[n]:
            if c not in visited:
                stack.append((c, False))
    for u in by:                             # disconnected leftovers
        if u not in visited:
            visited.add(u)
            yield u


def effective_times(by, children, roots):
    """uid -> seconds: min(own time, subtree times); None when the whole
    subtree is unstamped — the ordering key that reproduces the video flow."""
    eff, own = {}, {}
    for u in by:
        own[u] = _num(by[u].get("time"))
    for u in _walk(children, roots, by):
        vals = [v for v in (eff.get(c) for c in children[u]) if v is not None]
        if own[u] is not None:
            vals.append(own[u])
        eff[u] = min(vals) if vals else None
    for u in by:
        eff.setdefault(u, None)
    return eff


def order_children(children, eff):
    """Siblings by video time: stamped first (ascending), unstamped last
    (creation order). Stable, so time-less scenes keep their existing order."""
    return {u: sorted(kids, key=lambda c: (eff.get(c) is None,
                                           eff.get(c) if eff.get(c) is not None
                                           else 0.0, kids.index(c)))
            for u, kids in children.items()}


# --- seed placement -------------------------------------------------------------

def seed_layout(by, children, roots, fp, gap):
    """Radial wedges around the main root; a child ring's radius must fit the
    children's bounding boxes along their arc. Returns (uid -> (x, z),
    uid -> visit rank, visit order). The order is a timestamp-pre-order DFS,
    so a lower rank means "introduced earlier — keep it where it is"."""
    leaves = {}
    for u in _walk(children, roots, by):
        leaves[u] = max(sum(leaves.get(c, 1) for c in children[u]), 1)

    pos, order = {}, []
    rx0, _, rz0 = _xyz(by[roots[0]].get("pos"))
    stack = [(roots[0], rx0, rz0, 0.0, 2.0 * math.pi)]
    while stack:
        u, px, pz, a0, a1 = stack.pop()
        pos[u] = (px, pz)
        order.append(u)
        kids = [c for c in children[u] if c not in pos]
        if not kids:
            continue
        tot = sum(max(leaves.get(c, 1), 1) for c in kids)
        wedges, acc = [], 0.0
        for c in kids:
            w = max(leaves.get(c, 1), 1)
            wedges.append((a0 + (a1 - a0) * acc / tot,
                           a0 + (a1 - a0) * (acc + w) / tot))
            acc += w
        mids = [(w0 + w1) / 2.0 - math.pi / 2.0 for w0, w1 in wedges]
        r = MIN_RING
        for i in range(len(kids) - 1):        # arc must fit adjacent boxes
            arc = max(mids[i + 1] - mids[i], 0.08)
            r = max(r, (fp[kids[i]][0] + fp[kids[i + 1]][0] + gap) / arc)
        for c in kids:                        # radial clearance from the parent
            r = max(r, fp[u][0] + fp[c][0] + gap * 0.5)
        r = min(r, SEED_RING_CAP)             # relax/compact handle the rest
        # push reversed: the LIFO pop then visits earliest-first, keeping
        # `order` (and every rank derived from it) in narration sequence.
        for c, (w0, w1), th in reversed(list(zip(kids, wedges, mids))):
            stack.append((c, px + r * math.cos(th), pz + r * math.sin(th),
                          w0 - math.pi / 2.0, w1 - math.pi / 2.0))
    for u in by:                              # cycle leftovers circle outside
        if u in pos:
            continue
        reach = max((math.hypot(x - rx0, z - rz0) for x, z in pos.values()),
                    default=400.0) + 200.0
        th = len(pos) * 2.0 * math.pi / max(len(by), 1)
        pos[u] = (rx0 + (reach + 400.0) * math.cos(th),
                  rz0 + (reach + 400.0) * math.sin(th))
        order.append(u)
    rank = {u: i for i, u in enumerate(order)}
    return pos, rank, order


# --- collision resolution ---------------------------------------------------------

def _overlap_hits(items, gap=0.0):
    n = 0
    for i in range(len(items)):
        xi, zi, rxi, rzi = items[i][:4]
        for j in range(i + 1, len(items)):
            xj, zj, rxj, rzj = items[j][:4]
            if abs(xi - xj) < rxi + rxj + gap and abs(zi - zj) < rzi + rzj + gap:
                n += 1
    return n


def _pack(items, gap, root_xy, passes=RELAX_PASSES, allow_scaleout=True):
    """items: rows of [x, z, rx, rz, weight, key]; weight = how much a node
    may move (0.0 = pinned root, later visit rank = more). Pushes overlapping
    AABBs apart on the shallower axis, proportional to own weight; rows are
    sorted in place, so callers must carry identity INSIDE each row. The
    exponential scale-out afterwards guarantees convergence (pair distances
    grow while footprints do not) — pass allow_scaleout=False when the caller
    wants pure local separation (used inside the compaction rounds)."""
    cx, cz = root_xy
    for _ in range(passes):
        items.sort(key=lambda it: it[0])
        for i in range(len(items)):
            rxi, rzi, wi = items[i][2], items[i][3], items[i][4]
            for j in range(i + 1, len(items)):
                xi, zi = items[i][0], items[i][1]      # live values: i may have moved
                xj, zj, rxj, rzj, wj = items[j][:5]
                if xj - xi >= rxi + rxj + gap:
                    break
                pen_x = rxi + rxj + gap - (xj - xi)
                pen_z = rzi + rzj + gap - abs(zj - zi)
                if pen_z <= 0.0:
                    continue
                sw = wi + wj
                if sw <= 0.0:
                    continue
                fa, fb = wi / sw, wj / sw
                if pen_x <= pen_z:
                    d = pen_x + 2.0
                    sgn = 1.0 if xj >= xi else -1.0
                    items[i][0] = xi - d * fa * sgn
                    items[j][0] = xj + d * fb * sgn
                else:
                    d = pen_z + 2.0
                    sgn = 1.0 if zj >= zi else -1.0
                    items[i][1] = zi - d * fa * sgn
                    items[j][1] = zj + d * fb * sgn
        if _overlap_hits(items, gap) == 0:
            return
    if not allow_scaleout:
        return
    s = 1.0
    for _ in range(SCALE_OUT_MAX):
        if _overlap_hits(items, gap) == 0:
            return
        s *= SCALE_OUT_STEP
        for n, it in enumerate(items):
            if it[4] <= 0.0:
                continue
            dx, dz = it[0] - cx, it[1] - cz
            if abs(dx) < 1e-9 and abs(dz) < 1e-9:
                dx, dz = 1.0 + n, 0.5 * n      # coincident with the pin: break tie
            it[0] = cx + dx * s
            it[1] = cz + dz * s


def _mean_radius(items, cx, cz):
    return sum(math.hypot(it[0] - cx, it[1] - cz) for it in items
               if it[4] > 0.0)


def _compact(items, gap, root_xy, rounds=COMPACT_ROUNDS, factor=COMPACT_FACTOR,
             passes=COMPACT_PASSES):
    """Densification: shrink every movable node toward the root, re-run local
    relaxation, repeat until the mean radius stops improving. Keeps the map
    inside fog/camera range instead of exploding the seed's generous rings;
    separation is never sacrificed (each round ends with a push-apart)."""
    cx, cz = root_xy
    prev = _mean_radius(items, cx, cz)
    for _ in range(rounds):
        for it in items:
            if it[4] > 0.0:
                it[0] = cx + (it[0] - cx) * factor
                it[1] = cz + (it[1] - cz) * factor
        _pack(items, gap, root_xy, passes=passes, allow_scaleout=False)
        r = _mean_radius(items, cx, cz)
        if r > prev * 0.985:               # densification has converged
            return
        prev = r


def _hue(c) -> float:
    try:
        return round(colorsys.rgb_to_hsv(float(c[0]) % 1.0, float(c[1]) % 1.0,
                                         float(c[2]) % 1.0)[0], 3)
    except (TypeError, IndexError, ValueError):
        return -1.0


def _asset_extent(node):
    """Ground radius a placeholder asset claims, from its loaded AABB when
    the pump finished (D22 seating keeps center/half live) or its scale."""
    half = node.get("half")
    if half is not None:
        try:
            return max(abs(float(half[0])), abs(float(half[2]))) + 30.0
        except (TypeError, IndexError, ValueError):
            pass
    tr = node.get("transform") or {}
    sc = tr.get("scale") or (90.0, 90.0, 90.0)
    return max(abs(_num(v, 0.0) or 0.0) for v in list(sc)[:3]) + 60.0


# --- public api ---------------------------------------------------------------------

def plan(topics, links, width_fn=None, assets=None, gap=DEFAULT_GAP,
         use_time=True):
    """Return {"pos": {uid: (x, y, z)}, "links": [same dicts, tour order],
    "assets": {uid: (x, y, z)}, "order": [...], "roots": [...], "moved": n}.
    Y is kept per topic; asset Y keeps its seated transform.position[1].
    ``use_time=False`` keeps every sibling (and the whole link list) in its
    existing creation order — pure de-overlap, no timestamp re-ordering."""
    width_fn = width_fn or default_label_width
    by, children, roots = build_tree(topics, links)
    if not by:
        return {"pos": {}, "links": list(links or []), "assets": {},
                "order": [], "roots": [], "moved": 0}
    if use_time:
        eff = effective_times(by, children, roots)
        children = order_children(children, eff)
    fp = {u: footprint(by[u], width_fn) for u in by}
    xy, rank, order = seed_layout(by, children, roots, fp, gap)
    cx, cz = xy[roots[0]]

    # rows carry their own key: _pack sorts the list in place.
    items = [[xy[u][0], xy[u][1], fp[u][0], fp[u][1],
              0.0 if u == roots[0] else float(rank[u] + 1), u] for u in by]

    if assets:
        # tree2scene gives a section and its prop the same hue; topic creation
        # order means the FIRST topic of a hue is always the section itself.
        hue2sec = {}
        for u in by:
            hue2sec.setdefault(_hue(by[u].get("color")), u)
        reach = max((math.hypot(x - cx, z - cz) + fp[u][0]
                     for u, (x, z) in xy.items()), default=600.0)
        extra_i = 0
        for a in assets:
            if not isinstance(a, dict) or not a.get("uid"):
                continue
            _, py, _ = _xyz((a.get("transform") or {}).get("position"))
            sec = hue2sec.get(_hue(a.get("color")))
            if sec is None or sec not in xy:
                continue                     # unmatchable: leave it untouched
            ar = _asset_extent(a)
            dx, dz = xy[sec][0] - cx, xy[sec][1] - cz
            d = math.hypot(dx, dz) or 1.0
            out = reach + 320.0 + extra_i * (2.0 * ar + gap)
            ax, az = cx + dx / d * out, cz + dz / d * out
            items.append([ax, az, ar, ar, float(len(by) + 1000 + extra_i),
                          ("asset", a["uid"], py)])
            extra_i += 1

    _pack(items, gap, (cx, cz))
    _compact(items, gap, (cx, cz))
    _pack(items, gap, (cx, cz))              # final no-overlap guarantee

    pos, assets_out, moved = {}, {}, 0
    for it in items:
        u = it[5]
        if isinstance(u, tuple):
            assets_out[u[1]] = (it[0], u[2], it[1])
            continue
        old = _xyz(by[u].get("pos"))
        pos[u] = (it[0], old[1], it[1])
        if (round(old[0], 3), round(old[2], 3)) != (round(it[0], 3),
                                                    round(it[1], 3)):
            moved += 1

    # re-order the link list so the PageDown child-tour walks each parent's
    # children in the new (timestamp) sequence; non-tree edges follow too.
    # Time-agnostic runs leave the tour exactly as the scene stored it.
    if use_time:
        child_idx = {u: {c: i for i, c in enumerate(kids)}
                     for u, kids in children.items()}
        BIG = float(len(by) + 1)

        def link_key(pair):
            i, l = pair
            a, b = l.get("a"), l.get("b")
            ra = rank.get(a) if a in rank else BIG
            ci = child_idx.get(a, {}).get(b, BIG)
            return (float(ra), float(ci), float(i))

        sorted_links = [l for _, l in sorted(enumerate(links or []),
                                             key=link_key)]
    else:
        sorted_links = list(links or [])
    return {"pos": pos, "links": sorted_links, "assets": assets_out,
            "order": order, "roots": roots, "moved": moved}
