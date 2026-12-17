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
