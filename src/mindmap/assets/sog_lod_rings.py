"""Ramp LOD oracle for SOG LOD bundles (pure numpy).

Level choice is calibrated by SPLAT SCREEN SIZE, not a raw distance/ring ratio:
a block's continuous detail need is the level whose average splat projects to
about ``SPLAT_TARGET_PX`` screen pixels —

    need_b = (L-1) + 2 * log2( S * d_b / (r_b * scale * f_px) )      [clamped]

where ``d_b`` is the eye's distance to the block's nearest box face, ``r_b`` the
median splat radius of the block at its coarsest level (bundle frame), ``scale``
the node's world scale and ``f_px`` the viewport focal length in pixels. Levels
halve the splat count, so a coarser level's splats are ~sqrt(2) wider: need is
the distance at which the splats shrink to the target pixel size.

The global budget (``splat.lod_budget``) is spent by ONE continuous offset
``q >= 0`` — ``u = need + q * gate(need)`` — found by bisection as the SMALLEST
offset whose total fits: q scales every block's detail together, so the cost
falls as a smooth power law in q instead of the ring model's exponential cliff
(one width step flung 100+ blocks from level 2 straight to the coarsest). This is
what keeps far blocks at intermediate levels when the budget allows instead of
starving: the near cluster's L0 records no longer eat the whole budget. The
``q_gate`` is what keeps the FOREGROUND honest: a block whose finest record
already projects above one pixel per splat (need ~ 0) is pinned at its finest
level — an unforgiving budget coarsens the far field first, never the leaves
20 units from the lens (an ungated q lifted the eye-surrounding canopy blocks to
L1 and the smears stayed smeared). The pin is RELATIVE, not absolute:
``fit_ramp_budget`` searches a ``pin_slack`` — when even the fully gated ramp
misses the budget, the pinned blocks give slack levels each
(``u = need + q·g + slack·(1−g)``, ``ramp_select``), so the budget stays an
enforceable ceiling (the supersplat-viewer's semantics: without it a camera
INSIDE heavy blocks floored the mix at their L0 records — 7.6 M splats on the
heavy bundle — and no governor could reach any frame target). Slack releases
back one rung per refit only with a ``SLACK_RELEASE`` margin, so the governor
never flip-flops it.

Ring boundaries are NOT hard steps: inside the last ``BLEND_BAND`` fraction of a
block's ramp position it cross-fades into the next coarser record.
``ramp_select`` returns ``(lo, hi, s)`` — the primary level, its blend partner
and the partner's weight (the primary draws at ``1 - s``). The weights are
continuous in distance AND in q, so camera moves sweep boundaries as gradients
instead of popping chunks a full level at a time.

``prev_q`` hysteresis keeps last paint's offset while the fitted one stays
within ``Q_HYSTERESIS`` of it and it still fits, so a still camera never flips.

Every oracle call accepts ``min_level`` (View ▸ Max Splat LOD): the cap is the
FINEST level the loader may use — selection, blend and ring boundaries floor at
the block's first PRESENT level >= the cap, so adaptive chunk loading
transitions between the coarsest fallback (the lowest LOD) and L(min_level)
(the highest selected one); a block at the cap is also pinned there by the
near-pin gate, so budget pressure moves it no finer and no coarser.
"""

from __future__ import annotations

import numpy as np

#: q change below which the previous offset is kept (level-freeing band)
Q_HYSTERESIS = 0.15
#: fraction of a level step over which the coarser record fades in (0 = hard steps)
BLEND_BAND = 0.5
#: average splat screen radius (px) a block is kept at when the budget allows
SPLAT_TARGET_PX = 1.0
#: total/budget ratio under which a raised pin slack is allowed to tighten back
#: (hysteresis: the governor steps x1.35, a 0.6 band stops slack flip-flop)
SLACK_RELEASE = 0.6
#: levels the field beyond the near pin may lose to frame time while moving
MOTION_LEVELS = 1.0


def window_finest(counts, min_level=None) -> np.ndarray:
    """(n,) int64: the FINEST level each block may use when the loader is capped
    at level index ``min_level`` (View ▸ Max Splat LOD; None = uncapped). Per
    block it is the FIRST PRESENT level at or above the cap — never a level the
    bundle has no slice for. A block with no present level within the window
    (all its levels are finer than the cap) falls back to its own coarsest
    present level: the closest legible approximation beats violating the cap."""
    counts = np.asarray(counts, np.int64)
    levels_n = counts.shape[1]
    present = counts >= 0
    if min_level is None:
        return np.argmax(present, axis=1)
    allowed = present & (np.arange(levels_n) >= max(0, int(min_level)))
    first = np.argmax(allowed, axis=1)          # first True (any-row guard below)
    last = (levels_n - 1) - np.argmax(present[:, ::-1], axis=1)
    return np.where(allowed.any(axis=1), first, last)


def level_need(counts, face_dist, r_ref, scale: float, focal_px: float,
               target_px: float = SPLAT_TARGET_PX, min_level=None) -> np.ndarray:
    """(n,) float: continuous level (0 = finest) whose splats project to about
    ``target_px`` pixels for a viewer at ``face_dist``. Clamped to the levels a
    block actually has and to the loader cap (``min_level`` = finest allowed
    index); the cap level inside a block (face distance 0 means splats at the
    eye)."""
    counts = np.asarray(counts, np.int64)
    levels_n = counts.shape[1]
    present = counts >= 0
    rows = np.arange(len(counts))
    finest = window_finest(counts, min_level)
    coarsest = (levels_n - 1) - np.argmax(present[:, ::-1], axis=1)
    world_r = np.maximum(np.asarray(r_ref, "f8") * abs(float(scale)) * float(focal_px),
                         1e-9)
    d = np.maximum(np.asarray(face_dist, "f8"), 0.0)
    u = (levels_n - 1) + 2.0 * np.log2(np.maximum(d, 1e-12) * float(target_px) / world_r)
    u = np.where(d <= 0.0, -np.inf, u)        # eye inside the box: splats at the eye
    u = np.nan_to_num(u, neginf=-1e9, posinf=1e9)
    return np.clip(u, np.minimum(finest, coarsest), coarsest).astype("f8")


#: width of the ramp band (in need-levels) over which the budget offset q fades
#: in: blocks whose splats are already >= 1 px at their finest level (need ~ 0)
#: are PINNED there — only blocks that can afford to coarsen pay for the budget
NEAR_KEEP = 1.0


def q_gate(need, base=0.0) -> np.ndarray:
    """(n,) weight in [0, 1] for the budget offset q: 0 at a block's best usable
    level (``base`` = its ramp floor: finest present, or the cap), 1 once need
    >= NEAR_KEEP levels above it. Without this gate a tight budget coarsens the
    foreground smears first — exactly the chunks the viewer is looking through."""
    return np.clip(np.maximum(np.asarray(need, "f8")
                              - np.asarray(base, "f8"), 0.0) / NEAR_KEEP, 0.0, 1.0)


def ramp_select(counts, need, visible, q: float, band: float = BLEND_BAND,
                min_level=None, pin_slack: float = 0.0):
    """Per block ``(lo, hi, s)`` at ramp offset ``q``: the primary level, the
    coarser blend partner (== lo at the coarsest level), and the partner's weight
    in [0, 1]. Invisible blocks get ``lo = -1, s = 0`` (draw nothing). ``q`` is
    applied through ``q_gate`` so near blocks keep their finest level. With
    ``min_level`` the fine end of the ramp is the capped level: the selection
    transitions only between L(min_level) (or the block's finest present level
    when that is coarser) and the coarsest, and a capped near block is pinned
    at the cap instead of at L0.

    ``pin_slack`` is how far the NEAR PIN itself may pay into the budget: the
    gated part of a block's ramp position is pushed coarser by
    ``slack * (1 - gate)`` levels, so a fully pinned block (gate 0, the eye
    inside its box) drops exactly ``slack`` levels while a far block (gate 1)
    is untouched by it. Without this term the pin is absolute: a bundle whose
    near blocks' finest records sum above the budget can NEVER be brought
    under it — the adaptive governor bottoms out at its floor and the drawn
    count stays multi-million regardless (measured on a walk-through of the
    53.7 M heavy bundle: 17 eye-inside L0 blocks floor the mix at 7.6 M
    splats = 45 fps max, the fps target was unreachable by construction)."""
    counts = np.asarray(counts, np.int64)
    levels_n = counts.shape[1]
    present = counts >= 0
    coarsest = (levels_n - 1) - np.argmax(present[:, ::-1], axis=1)
    floor = np.minimum(window_finest(counts, min_level), coarsest)
    need = np.asarray(need, "f8")
    g = q_gate(need, floor)
    u = np.clip(np.clip(need + float(q) * g + float(pin_slack) * (1.0 - g),
                        0.0, levels_n - 1.0), 0.0, coarsest)
    u = np.maximum(u, floor)
    lo = np.minimum(np.floor(u).astype(np.int64), coarsest)
    hi = np.minimum(lo + 1, coarsest)
    f = u - lo
    x = np.clip((f - (1.0 - band)) / band, 0.0, 1.0)
    s = np.where(hi > lo, x * x * (3.0 - 2.0 * x), 0.0)
    vis = np.asarray(visible, bool)
    return np.where(vis, lo, -1), hi, np.where(vis, s, 0.0)


def ramp_total(counts, lo, hi, s) -> int:
    """Splats drawn by a blend assignment: invisible (``lo < 0``) blocks draw
    nothing; a blending block draws BOTH records, so both are counted."""
    counts = np.asarray(counts, np.int64)
    idx = np.flatnonzero(np.asarray(lo) >= 0)
    if not idx.size:
        return 0
    lo_i, hi_i, s_i = np.asarray(lo)[idx], np.asarray(hi)[idx], np.asarray(s)[idx]
    total = counts[idx, lo_i].sum()
    blend = (s_i > 0.0) & (hi_i > lo_i)
    if blend.any():
        total = total + counts[idx[blend], hi_i[blend]].sum()
    return int(total)


def fit_ramp_q(counts, need, visible, budget: int, band: float = BLEND_BAND,
               iters: int = 40, prev_q=None, hysteresis: float = Q_HYSTERESIS,
               min_level=None, pin_slack: float = 0.0, min_q=None):
    """Smallest ramp offset q whose blended total fits ``budget``, with the
    near pin relaxed by ``pin_slack`` levels (see ``ramp_select``).

    Returns ``(q, lo, hi, s, total, over_budget)``. When even the coarsest ramp
    exceeds the budget, ``over_budget`` is True and that coarsest ramp returns.
    ``min_level`` floors the fine end (see ``ramp_select``): nothing is ever
    picked finer than the cap, so an ample budget stops at the capped level.
    ``min_q`` bounds the offset from below: 0 stops at the screen-size need (no
    splats finer than about a pixel), however much budget is left."""
    counts = np.asarray(counts, np.int64)
    levels_n = counts.shape[1]
    lo_q, hi_q = -float(levels_n) - 4.0, float(levels_n) + 4.0   # all finest / all coarsest
    if min_q is not None:
        lo_q = max(lo_q, float(min_q))
    sel = ramp_select(counts, need, visible, lo_q, band, min_level=min_level,
                      pin_slack=pin_slack)
    if ramp_total(counts, *sel) <= budget:
        return lo_q, *sel, ramp_total(counts, *sel), False       # budget affords everything
    sel = ramp_select(counts, need, visible, hi_q, band, min_level=min_level,
                      pin_slack=pin_slack)
    if ramp_total(counts, *sel) > budget:
        return hi_q, *sel, ramp_total(counts, *sel), True        # can't afford the coarsest
    for _ in range(iters):
        mid = 0.5 * (lo_q + hi_q)
        if ramp_total(counts, *ramp_select(counts, need, visible, mid, band,
                                           min_level=min_level,
                                           pin_slack=pin_slack)) <= budget:
            hi_q = mid
        else:
            lo_q = mid
    sel = ramp_select(counts, need, visible, hi_q, band, min_level=min_level,
                      pin_slack=pin_slack)
    total = ramp_total(counts, *sel)
    if prev_q is not None and abs(float(prev_q) - hi_q) <= hysteresis:
        sel_p = ramp_select(counts, need, visible, float(prev_q), band,
                            min_level=min_level, pin_slack=pin_slack)
        total_p = ramp_total(counts, *sel_p)
        if total_p <= budget:
            return float(prev_q), *sel_p, total_p, False
    return hi_q, *sel, total, False


def fit_ramp_budget(counts, need, visible, budget: int, band: float = BLEND_BAND,
                    iters: int = 40, prev_q=None, hysteresis: float = Q_HYSTERESIS,
                    min_level=None, prev_slack: float = 0.0, min_q=None):
    """Budget fit with a SEARCHED pin slack: the smallest ``pin_slack`` (>=
    ``prev_slack`` while over budget, and back down one level when the fit
    leaves a wide SLACK_RELEASE margin) for which some q meets ``budget``.

    Returns ``(slack, q, lo, hi, s, total, over_budget)``. ``prev_q`` carries
    into every trial fit, so the offset's own hysteresis still applies at the
    current slack. Stepping one level per call keeps a still camera frozen:
    a coarsen cascades through the always-resident coarse records (no decodes,
    no holes), the release margin stops the coarsen/tighten flip-flop the
    governor's x1.35 steps would otherwise chase. This is the supersplat-
    viewer's semantics: the budget is a CEILING, enforced even on the
    foreground, not a wish the near pin can veto."""
    counts = np.asarray(counts, np.int64)
    levels_n = counts.shape[1]
    slack = max(0.0, float(prev_slack or 0.0))
    while True:
        q, lo, hi, s, total, over = fit_ramp_q(
            counts, need, visible, budget, band, iters, prev_q, hysteresis,
            min_level, pin_slack=slack, min_q=min_q)
        if not over:
            if slack > 0.0:
                t = fit_ramp_q(counts, need, visible, budget, band, iters,
                               prev_q, hysteresis, min_level,
                               pin_slack=slack - 1.0, min_q=min_q)
                if not t[5] and t[4] <= SLACK_RELEASE * budget:
                    slack -= 1.0
                    continue
            return slack, q, lo, hi, s, total, over
        if slack >= levels_n - 1.0:
            return slack, q, lo, hi, s, total, over   # coarsest cannot pay
        slack += 1.0


def motion_floor(counts, need, visible, min_level=None) -> int:
    """Splats a MOVING camera may always draw, however slow the frames: the near
    pin intact and everything else at most MOTION_LEVELS coarser. Without it a
    slow frame cut the foreground to the coarsest records, which streamed back at
    the next stop: a visible reload at every stop and go."""
    return ramp_total(counts, *ramp_select(counts, need, visible, MOTION_LEVELS,
                                           min_level=min_level))


def boundary_radii(counts, r_ref, scale: float, focal_px: float, q: float,
                   target_px: float = SPLAT_TARGET_PX, min_level=None,
                   pin_slack: float = 0.0) -> list:
    """World radii of the ramp's level boundaries AROUND THE EYE for a reference
    block holding the median coarsest-level splat radius: radius k is the distance
    where a block of that size crosses into level k. The ring overlay draws one
    sphere per radius; real blocks deviate with their own ``r_ref``. With
    ``min_level`` (the loader cap = finest level in use) the entries for the
    levels above the cap are 0.0 — inside r(cap+1) everything stays at the cap —
    and the list keeps one entry per boundary so overlay colours stay aligned.
    ``pin_slack`` collapses the innermost boundaries the same way: inside the
    pin band every block sits at floor+slack or coarser, so those rings have no
    crossing distance (0.0) when the slack is in force."""
    levels_n = np.asarray(counts, np.int64).shape[1]
    m = 0 if min_level is None else max(0, int(min_level))
    wr = max(float(np.median(np.asarray(r_ref, "f8"))) * abs(float(scale))
             * float(focal_px), 1e-9)
    # the reference block's own floor is 0; a block at need n lands at
    # u(n) = n + q*gate(n) + slack*(1-gate(n)). With no slack in force the
    # radii keep the original (fully-gated) closed form so the overlay never
    # shifts for existing behaviour; with slack, the pin band's inner rings
    # collapse (no crossing distance) and the first surviving ring moves out.
    slack = max(0.0, float(pin_slack))
    out = []
    for k in range(1, levels_n):
        if k <= m:
            out.append(0.0)
            continue
        if slack > 0.0 and q >= 0.0 and k <= m + slack:
            out.append(0.0)
            continue
        out.append(wr * 2.0 ** ((k - (levels_n - 1) - float(q)) / 2.0) / float(target_px))
    return out
