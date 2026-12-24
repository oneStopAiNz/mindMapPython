"""Which level of each LOD block may be drawn, given what is RESIDENT.

The refine pass decides what is WANTED; this module keeps what is DRAWN safe
(pure logic plus one driver, no GL and no Qt). Three rules, each closing a
fault of the 2026-12-23 flight capture:

* a drawn record that left the atlas is replaced by the best resident level, so
  a visible block never draws nothing (every block's coarsest record is pinned);
* going COARSER never waits: the records that free memory used to queue behind
  the pressure latch they were meant to clear, and the latch stayed shut for the
  last 28 s of the capture with 24-28 M splats drawn against 15 M wanted;
* off-screen blocks hand back their fine records, longest unseen first, but only
  once the atlas is filling up: with room to spare they stay warm.
"""

from __future__ import annotations

import numpy as np

#: drawn splats may exceed the fitted budget by this factor before blocks shed
DRAWN_SLACK = 1.10
#: atlas pressure above which off-screen fine records are handed back
RELEASE_PRESSURE = 0.70
#: paints a block must have been off screen before it gives up its fine record
RELEASE_FRAMES = 30
#: most prominent blocks that keep a loaded level while the camera moves
HOLD_BLOCKS = 16


def best_resident(level: int, ready) -> int | None:
    """The resident level to draw for a block that should draw ``level``: itself,
    else the nearest COARSER one, else the nearest finer one, else None."""
    n = len(ready)
    for lv in range(max(0, level), n):
        if ready[lv]:
            return lv
    for lv in range(min(level, n) - 1, -1, -1):
        if ready[lv]:
            return lv
    return None


def _size(counts, b, lv) -> int:
    return max(0, int(counts[b, lv])) if lv >= 0 else 0


def shed(counts, drawn, want, prio, ready_of, over: int, most: int,
         reach: int | None = None) -> dict:
    """At most ``most`` {block: level} switches that remove at least ``over`` splats (or as many
    as possible): blocks drawn finer than wanted fall to the nearest resident
    level at or beyond the wanted one, lowest screen priority first. ``reach``
    limits how far beyond: a block whose replacement is still loading waits for it
    instead of flashing the coarsest record (None: any level, memory is short)."""
    out = {}
    cand = np.flatnonzero((want >= 0) & (drawn < want))
    if prio is not None:
        cand = cand[np.argsort(np.asarray(prio)[cand], kind="stable")]
    for b in cand:
        if over <= 0 or len(out) >= most:
            break
        b = int(b)
        ready = ready_of(b)
        lv = next((k for k in range(int(want[b]), len(ready)) if ready[k]), None)
        if lv is None or (reach is not None and lv > want[b] + reach):
            continue
        gain = _size(counts, b, int(drawn[b])) - _size(counts, b, lv)
        if gain > 0:
            out[b] = lv
            over -= gain
    return out


def hold_foreground(drawn, want, weight, prio, free, most: int = HOLD_BLOCKS):
    """``(want, weight)`` for a moving camera: the ``most`` prominent visible
    blocks coarsen only as far as their screen size asks (``free``, the level
    without any frame-time cut), and not at all for a single level. The next stop
    would ask for it back, and that round trip is a visible pulse."""
    want, weight, drawn = np.array(want), np.array(weight), np.asarray(drawn)
    vis = np.flatnonzero(want >= 0)
    top = vis[np.argsort(-np.asarray(prio)[vis], kind="stable")[:most]]
    top = top[want[top] > drawn[top]]
    lv = np.maximum(drawn[top], np.minimum(want[top], np.asarray(free)[top]))
    lv = np.where(lv == drawn[top] + 1, drawn[top], lv)
    held = lv < want[top]
    want[top[held]], weight[top[held]] = lv[held], 0.0
    return want, weight


def release_offscreen(counts, drawn, coarse: int, seen, frame: int,
                      need: int) -> list:
    """Blocks to drop to the coarsest level so about ``need`` slots come back:
    unseen for RELEASE_FRAMES paints, longest unseen first."""
    out = []
    idle = np.flatnonzero((frame - seen >= RELEASE_FRAMES) & (drawn != coarse)
                          & (counts[:, coarse] >= 0))
    for b in idle[np.argsort(seen[idle], kind="stable")]:
        if need <= 0:
            break
        b = int(b)
        need -= _size(counts, b, int(drawn[b])) - _size(counts, b, coarse)
        out.append(b)
    return out


def settle_drawn(vp, st, want, frame: int, max_switch: int) -> None:
    """Apply the three rules to ``st.drawn`` (atlas draw mode, once per paint,
    after the ready switches). At most ``max_switch`` blocks cross-fade at once
    unless memory is short, so a lower limit arrives as a sweep, not a jump."""
    atlas = getattr(vp, "_atlas", None)
    if atlas is None:
        return
    counts, levels_n = st.counts, st.counts.shape[1]

    def ready_of(b):
        return [(b, lv) in st.chunks and atlas.ready(st.chunks[(b, lv)]["sha"])
                for lv in range(levels_n)]

    vis = (np.ones(st.blocks.n, bool) if st.visible is None
           else np.asarray(st.visible, bool))
    if st.seen is None:
        st.seen = np.full(st.blocks.n, int(frame), np.int64)
    st.seen[vis] = int(frame)

    # Slots come back only ATLAS_STALL_FRAMES paints after a record is dropped,
    # so judge by what is still REFERENCED: current pressure would over-shed.
    held = sum(_size(counts, b, st.level) + (_size(counts, b, int(st.drawn[b]))
               if st.drawn[b] != st.level else 0) for b in range(st.blocks.n))
    # upgrades about to arrive need room too; a downgrade REPLACES its record
    coming = sum(_size(counts, b, lv) for b, lv in st.prefetch.items()
                 if lv < st.drawn[b])
    room = int(RELEASE_PRESSURE * atlas.capacity) - getattr(atlas, "reserved", 0)
    for b in release_offscreen(counts, st.drawn, st.level, st.seen, frame,
                               held + coming - room):
        held -= _size(counts, b, int(st.drawn[b]))
        st.drawn[b] = st.level

    want = np.asarray(want, np.int64)
    live = sum(_size(counts, b, int(st.drawn[b])) for b in np.flatnonzero(vis))
    live += sum(_size(counts, b, lv) for b, (lv, _w) in st.blend.items())
    over = live - int(DRAWN_SLACK * st.budget) if st.budget else 0
    tight = getattr(vp, "_atlas_tight", False)
    if tight:                                   # memory, not frame time, is short
        over = max(over, held - room)
    dropped = shed(counts, st.drawn, np.where(vis, want, -1), st.prio, ready_of,
                   over, len(counts) if tight else max(0, max_switch - len(st.fade)),
                   None if tight else 1)
    for b, lv in dropped.items():
        st.drawn[b] = lv
        if lv == want[b]:
            st.prefetch.pop(b, None)

    lost = 0
    for b in range(st.blocks.n):
        rec = st.chunks.get((b, int(st.drawn[b])))
        if rec is not None and atlas.ready(rec["sha"]):
            continue
        lv = best_resident(int(st.drawn[b]), ready_of(b))
        if lv is not None:
            st.drawn[b] = lv
            lost += 1
    vp.asset_stats["lod_shed"] = len(dropped)
    vp.asset_stats["lod_fallback"] = lost
