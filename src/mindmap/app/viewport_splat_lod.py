"""View ▸ Splat detail / Max Splat LOD: the F2/F4 gate knob, the adaptive LOD
controller and the bundle level cap.

Split out of app/viewport_splats.py (module-size rule). SplatLodMixin is
composed into the Viewport BEFORE SplatMixin; it owns the live sub-pixel
cull threshold that both sorters read (``viewport_splats.splat_cull_params``
/ ``visible_mask(min_px=…)``) plus the survivor-budget controller that
steers it in the adaptive modes.

Controller design notes (learned the hard way — burst-lag regression):

* Draw counts are GPU-side (the indirect draw command), so a gate change
  never has to fall back to the full payload. The controller reads survivor
  counts back only in adaptive modes, once every SPLAT_KEPT_EVERY paints.
* Wide ±25 % deadband around the budget, ×1.35 steps and a 15-frame
  cooldown: chasing with ±8 %/12 % every frame oscillated continuously
  under real camera motion and never let the ring warm up.
* The fps labels are budgets sized for current-generation hardware, not
  guarantees on older GPUs — on an RTX 2060 the 120-target mode settles
  around 55 fps sustained hard-drag at ~1.1M drawn splats.
"""

from __future__ import annotations

import numpy as np

from mindmap.app.splat_lod_control import LodController, ceiling
from mindmap.app.viewport_splats import SPLAT_MIN_PX, _ema

# Fixed gates for SPLAT_DETAIL_LEVELS and survivor budgets for the adaptive
# modes (scene-wide sums across splat nodes, ~fps-sized for RTX-class GPUs).
SPLAT_DETAIL_LEVELS = {"full": SPLAT_MIN_PX, "balanced": 1.0, "fast": 2.0}
SPLAT_DETAIL_ADAPTIVE = {"adaptive60": 2_400_000, "adaptive120": 1_100_000}
SPLAT_DETAIL_ITEMS = (
    ("full", "&Full detail"), ("balanced", "&Balanced (1 px)"),
    ("fast", "F&ast (2 px)"), ("adaptive60", "Adaptive 60 fps &target"),
    ("adaptive120", "Adaptive 120 fps &target"))

SPLAT_LOD_CEILING = 4.0           # adaptive gate never opens past 4 px
SPLAT_LOD_STEP = 1.35             # multiplicative step when out of band
SPLAT_LOD_BAND = 1.25             # ±25 % deadband around the budget
SPLAT_LOD_COOLDOWN = 2            # survivor samples between gate steps (1 per 8 paints)
#: Frame-time target while the camera moves, LOD bundle scenes (ms). Every mode
#: adapts there (app/splat_lod_control.py); at rest all go to full detail.
SPLAT_MOVING_MS = {"adaptive120": 8.34}
SPLAT_MOVING_MS_DEFAULT = 16.7

# View ▸ Max Splat LOD: the FINEST bundle level the loader may use. Bundle
# levels run L0 (full resolution) down to the coarsest; "none" leaves the ramp
# open over all of them. A chosen cap Lk means nothing finer than Lk is ever
# decoded or drawn, so adaptive chunk loading transitions between the lowest
# LOD (the coarsest fallback Stage A always loads) and the selected highest
# detail Lk — "6" on the 7-level heavy bundle = coarsest only, no high-res.
SPLAT_LOD_CAP_NONE = "none"
SPLAT_LOD_CAP_ITEMS = ((SPLAT_LOD_CAP_NONE, "&No cap (all levels)"),
                       ("1", "&L1 — no L0 chunks"), ("2", "L&2"), ("3", "&L3"),
                       ("4", "L&4"), ("5", "&L5"),
                       ("6", "L6 — &coarsest only"))


class SplatLodMixin:
    """Detail-mode state; needs self._splat_sort (app/viewport.py),
    self._splat_bundles and self.update()."""

    splat_min_px = SPLAT_MIN_PX     # live sub-pixel gate used by both sorters
    splat_detail_mode = "full"
    splat_lod_max_level = None      # View ▸ Max Splat LOD (finest level cap)
    _splat_lod = None               # EMA of survivor totals (adaptive modes)
    _splat_lod_wait = 0             # cooldown samples between gate steps
    _splat_kept_tick = 0            # paints since the last survivor sample
    _splat_budget_scale = 1.0       # drawn-splat limit / splat_lod_budget (OSD, stats)
    _lod_control = None             # LodController, made on the first bundle paint
    _lod_view = None                # view matrix of the last bundle paint

    def _splat_lod_limit(self, view, now: float) -> int:
        """Splats the bundles may draw this paint (app/splat_lod_control.py)."""
        ctl = self._lod_control
        if ctl is None:
            ctl = self._lod_control = LodController(SPLAT_MOVING_MS.get(
                self.splat_detail_mode, SPLAT_MOVING_MS_DEFAULT))
        key = np.asarray(view, "f4").tobytes()
        moving = self._lod_view is not None and key != self._lod_view
        self._lod_view = key
        atlas = getattr(self, "_atlas", None)
        cfg = int(self.splat_lod_budget)
        ceil = ceiling(atlas.capacity, cfg, getattr(atlas, "reserved", 0)) if atlas is not None else cfg
        drawn = 0
        for st in self._splat_bundles.values():
            if st.visible is not None:
                b = np.flatnonzero(st.visible)
                drawn += int(np.maximum(st.counts[b, st.drawn[b]], 0).sum())
        limit = ctl.tick(now, moving, drawn, ceil)
        moving = ctl.in_motion(now)
        self._splat_budget_scale = limit / cfg
        s = self.asset_stats
        s["splat_budget_scale"], s["lod_moving"] = round(limit / cfg, 3), int(moving)
        s["lod_limit"], s["splat_frame_ms"] = limit, round(ctl.frame_ms() or 0.0, 1)
        return limit

    def set_splat_lod_cap(self, value) -> int | None:
        """View ▸ Max Splat LOD: the FINEST bundle level the loader may use —
        a chosen cap Lk means nothing finer than Lk is selected, requested or
        blended, and adaptive chunk loading transitions between the always-
        loaded coarsest fallback (the lowest LOD) and Lk. None / "none" opens
        the ramp to full detail (cap 0 is the same thing). Bundles already
        open re-select on the next paint; queued decodes and finished-but-
        unplaced records finer than the cap are cancelled, and blocks keep
        drawing their current record until a capped one is ready (no holes) —
        stranded fine records then drain through the LRU CPU eviction. Caps
        beyond a bundle's level count pin it to its own coarsest level.
        Returns the cap actually set."""
        cap = None
        if value is not None and str(value) != SPLAT_LOD_CAP_NONE:
            try:
                cap = max(0, int(value))
            except (TypeError, ValueError):
                cap = None
        self.splat_lod_max_level = cap
        for st in self._splat_bundles.values():
            if cap is None:
                break
            for key in [k for k in st.futures if k[1] < cap]:
                st.futures.pop(key).cancel()
            for key in [k for k in st.raw if k[1] < cap]:
                st.raw.pop(key)
        self.update()
        return cap

    def set_splat_detail(self, mode: str) -> str:
        """View ▸ Splat detail: runtime sub-pixel cull threshold. Fixed modes
        pin min_px from SPLAT_DETAIL_LEVELS; adaptive modes start at the
        shipped gate and _splat_lod_step steers it toward the frame budget.
        Invalidates the per-node sort snapshots so the next paint re-sorts
        with the new gate (the order head — and the F3 attr texture — both
        depend on it). Unknown modes fall back to "full". Returns the mode
        actually set."""
        if mode not in SPLAT_DETAIL_LEVELS and mode not in SPLAT_DETAIL_ADAPTIVE:
            mode = "full"
        self.splat_detail_mode = mode
        self._splat_lod = None
        self._splat_lod_wait = 0
        self._splat_budget_scale = 1.0
        self._lod_control = None
        self.splat_min_px = SPLAT_DETAIL_LEVELS.get(mode, SPLAT_MIN_PX)
        self._splat_sort_invalidate()
        self.update()
        return mode

    def _splat_sort_invalidate(self, discard: bool = False):
        """Forget the per-node sort snapshots (view, order) so the next paint
        re-sorts. The draw command keeps its last instance count, so a gate
        change never draws the full payload for a frame. ``discard=True``
        drops the snapshots outright — the scene-reload path, where the node
        objects themselves are gone."""
        for k in list(self._splat_sort):
            if discard:
                del self._splat_sort[k]
            else:
                self._splat_sort[k] = (None, None)

    def _splat_lod_step(self, kept_now: int) -> bool:
        """F4: nudge splat_min_px toward the adaptive mode's survivor budget.
        Returns True when the gate moved (caller invalidates the sort
        caches); a no-op unless the mode is adaptive."""
        budget = SPLAT_DETAIL_ADAPTIVE.get(self.splat_detail_mode)
        if budget is None:
            return False
        self._splat_lod = _ema(self._splat_lod, float(kept_now))
        self._splat_lod_wait = max(0, int(self._splat_lod_wait) - 1)
        if self._splat_lod_wait:
            return False
        ratio = self._splat_lod / budget
        px = self.splat_min_px
        if ratio > SPLAT_LOD_BAND:
            px = min(px * SPLAT_LOD_STEP, SPLAT_LOD_CEILING)
        elif ratio < 1.0 / SPLAT_LOD_BAND:
            px = max(px / SPLAT_LOD_STEP, SPLAT_MIN_PX)
        else:
            return False
        if abs(px - self.splat_min_px) < 1e-3:
            return False
        self.splat_min_px = px
        self._splat_lod_wait = SPLAT_LOD_COOLDOWN
        return True

    def _splat_adaptive_tick(self, sorted_recs, st) -> None:
        """Per-paint adaptive-detail driver for scenes WITHOUT a LOD bundle: samples
        GPU survivor totals every SPLAT_KEPT_EVERY paints and steers the min_px
        gate. Bundle scenes adapt their levels instead (``_splat_lod_limit``).
        Fixed modes never read back. ``st`` is asset_stats."""
        from mindmap.app.viewport_splats import SPLAT_KEPT_EVERY
        if self.splat_detail_mode not in SPLAT_DETAIL_ADAPTIVE or self._splat_bundles:
            return
        self._splat_kept_tick += 1
        if self._splat_kept_tick % SPLAT_KEPT_EVERY:
            return
        st["splat_kept"] = kept = sum(self._splat_kept_read(r) for r, _m in sorted_recs)
        if sorted_recs and self._splat_lod_step(kept):
            self._splat_sort_invalidate()
