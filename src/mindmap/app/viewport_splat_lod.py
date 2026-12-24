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
#: Frame-time targets for the adaptive modes (ms). The paint interval joins the
#: survivor ratio on the COARSEN side of the budget governor: a scene can hold
#: its survivor count yet still miss fps (fat quads, overdraw, a heavy post
#: chain), and fps is the promise the mode names. Only trusted above
#: SPLAT_BUDGET_FLOOR_MS so a vsync cap (16.7 ms at 60 Hz) never reads as lag.
SPLAT_DETAIL_MS = {"adaptive60": 16.7, "adaptive120": 8.34}
SPLAT_BUDGET_FLOOR_MS = 22.0      # frame ms below which the fps signal is not used
#: Budget governor ratchet (flight replay 2026-12-24: a symmetric x1.35 loop
#: with zero cooldown outran the decode pipeline — the mix saw-toothed 0.8 M
#: <-> 5 M splats at ~8 s, stuck spiked to 160, and the frame time got WORSE
#: than the frozen pin it replaced). Coarsen stays fast (warm records, no
#: decodes); every refine step is small, waited, and demands real headroom on
#: BOTH signals, so the loaded set tracks the camera instead of chasing it.
SPLAT_BUDGET_RAISE_STEP = 1.12    # quality creep when the frame is comfortably fast
SPLAT_BUDGET_RAISE_WAIT = 12      # survivor samples (8 paints each) between creep steps
SPLAT_BUDGET_BAND_UP = 1.6        # raise only under target/1.6 survivors AND no frame lag
SPLAT_BUDGET_IDLE_MS = 500.0      # paint gaps past this are idle repaints, not frame cost
#: The fps signal's vsync guard, LEARNED: the paint-interval EMA bottoms out at
#: the display's refresh (60 Hz pin = 16.7 ms), so the LOWEST EMA seen this
#: session estimates the pin, and lag is measured RELATIVE to it — a 13 ms
#: frame on a 120 Hz-capable screen (pin 8.3) coarsens, while the same 13 ms
#: on a pinned-16.7 screen is just vsync and does nothing. A fixed floor could
#: not tell the two machines apart.
SPLAT_BUDGET_LAG_OVER = 1.35      # coarsen above pin x this (min target x 1.5)
SPLAT_BUDGET_LAG_ROOM = 1.10      # raise below pin x this (min target x 1.15)
#: Coarsen steps still fire on every survivor sample (8 paints): switching
#: coarser rides warm records (no decodes), so the drawn count converges to the
#: target while orbiting instead of only at settle. Raises are the waited side
#: (SPLAT_BUDGET_RAISE_WAIT) — see the ratchet note above.
SPLAT_BUDGET_COOLDOWN = 0
#: Budget governor floor: the adaptive mode never shrinks the effective LOD
#: budget below this fraction of the configured splat.lod_budget (the refine
#: pass also clamps to an absolute 100 k splats). Keeps a floor of detail even
#: when the survivor target is far below what the scene wants to draw.
#: (A 0.015 trial on the flight replay measured 13.0 ms vs 13.3 ms at 0.05 —
#: below a bundle's PHYSICAL minimum mix, coarser buys ~no fps (the scene floor
#: dominates) and costs visible detail: the floor stays at 0.05, and a budget
#: under the scene's minimum simply lands there via the slack search.)
SPLAT_BUDGET_FLOOR = 0.05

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
    _splat_budget_ema = None        # EMA of survivors for the budget governor
    _splat_budget_wait = 0          # cooldown samples between budget steps
    _splat_budget_scale = 1.0       # effective LOD-budget multiplier (governor)
    _splat_frame_ms = None          # EMA of paint intervals (adaptive fps signal)
    _splat_ms_pin = None            # best (lowest) frame-ms EMA seen: the vsync/pacing floor
    _splat_paint_prev = None        # perf_counter of the previous adaptive tick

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
        self._splat_budget_ema = None
        self._splat_budget_wait = 0
        self._splat_budget_scale = 1.0
        self._splat_frame_ms = None
        self._splat_ms_pin = None
        self._splat_paint_prev = None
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

    def _splat_ms_over(self, frame_ms: float | None) -> bool:
        """Frame-lag verdict against the LEARNED pacing pin: the paint-interval
        EMA bottoms out at the display's refresh (60 Hz pin = 16.7 ms), so lag
        is measured relative to the best pacing this session has shown, not a
        fixed ms floor that could not tell a 120 Hz machine genuinely lagging
        at 13 ms from a 60 Hz vsync cap."""
        if frame_ms is None:
            return False
        target_ms = SPLAT_DETAIL_MS.get(self.splat_detail_mode, 16.7)
        pin = getattr(self, "_splat_ms_pin", None)
        return frame_ms > max(target_ms * 1.5,
                              (pin if pin is not None else SPLAT_BUDGET_FLOOR_MS)
                              * SPLAT_BUDGET_LAG_OVER)

    def _splat_budget_step(self, survivors: int, frame_ms: float | None = None) -> bool:
        """Adaptive budget governor for LOD bundle scenes: steer the effective
        ramp budget (``_splat_budget_scale``) so the GPU survivor count — and
        the measured frame rate — hold the mode's target. The supersplat-viewer
        keeps its budget at a device-class ceiling; ours must also CLOSE THE
        LOOP, because the pin slack only makes the budget enforceable, it does
        not know which count hits 120 fps on this GPU with this scene.

        Ratchet, not a spring: over-target (survivors or frame ms) coarsens
        x1.35 immediately — switching coarser rides warm records, it is cheap
        and monotone. Getting back to finer detail crawls: x1.12 per raise, one
        raise per SPLAT_BUDGET_RAISE_WAIT samples, gated by the survivor band
        and VETOED (both directions) by real frame lag. A symmetric fast loop
        outran the decode pipeline (mix saw-tooth 0.8 M <-> 5 M, stuck:160) —
        the pipeline is seconds-slow, the controller must be slower.
        Returns True when the scale moved; the refine pass carries the budget
        in its re-fit key, so the level mix re-selects on the next gate."""
        budget = SPLAT_DETAIL_ADAPTIVE.get(self.splat_detail_mode)
        if budget is None or survivors <= 0:
            return False
        self._splat_budget_ema = _ema(self._splat_budget_ema, float(survivors))
        self._splat_budget_wait = max(0, int(self._splat_budget_wait) - 1)
        ms_over = self._splat_ms_over(frame_ms)
        ratio = self._splat_budget_ema / budget
        scale = float(getattr(self, "_splat_budget_scale", 1.0))
        if ratio > SPLAT_LOD_BAND or ms_over:
            new = max(scale / SPLAT_LOD_STEP, SPLAT_BUDGET_FLOOR)   # never waited
        elif (ratio < 1.0 / SPLAT_BUDGET_BAND_UP and not ms_over
              and scale < 1.0 and not self._splat_budget_wait):
            # Frame ms is a VETO, not a precondition, on the raise side: a
            # scene with a heavy fixed floor (opaque geometry, post chain)
            # can never show headroom vs an 8.34 ms promise, and demanding it
            # locked the budget at its floor — the mix stayed at the physical
            # coarsest with detail left unpaid (measured: 838 k all-L6 at
            # 12.6 ms, where 0.79 M mix ran 13.3 ms and looked far better).
            # If the frame is not lagging against its own pacing pin, quality
            # is free to creep back until the survivor band closes.
            new = min(scale * SPLAT_BUDGET_RAISE_STEP, 1.0)
        else:
            return False
        if abs(new - scale) < 1e-3:
            return False
        self._splat_budget_scale = new
        if new > scale:
            self._splat_budget_wait = SPLAT_BUDGET_RAISE_WAIT
        return True

    def _splat_gate_fallback(self, survivors: int, frame_ms: float | None) -> bool:
        """Bundle scenes, last lever: when the budget governor sits at its
        floor and the frame STILL misses the mode (survivors over band or the
        learned-pin lag verdict), coarsen the sub-pixel gate too — the
        supersplat-viewer's performance recipe pairs its budget ladder with
        minPixelSize, not budget alone. Walks back toward the shipped gate
        whenever the budget has headroom again. Returns True when the gate
        moved (caller invalidates the sort caches; the atlas re-bakes itself
        through its camera key, which includes min_px)."""
        budget = SPLAT_DETAIL_ADAPTIVE.get(self.splat_detail_mode)
        if budget is None or survivors <= 0:
            return False
        ema = self._splat_budget_ema
        if ema is None:
            return False
        at_floor = float(getattr(self, "_splat_budget_scale", 1.0)) \
            <= SPLAT_BUDGET_FLOOR + 1e-9
        self._splat_lod_wait = max(0, int(getattr(self, "_splat_lod_wait", 0)) - 1)
        if self._splat_lod_wait:
            return False
        if at_floor and (ema / budget > SPLAT_LOD_BAND or self._splat_ms_over(frame_ms)):
            px = min(self.splat_min_px * SPLAT_LOD_STEP, SPLAT_LOD_CEILING)
            if abs(px - self.splat_min_px) < 1e-3:
                return False
            self.splat_min_px = px
            self._splat_lod_wait = SPLAT_LOD_COOLDOWN
            return True
        if (not at_floor and ema / budget < 1.0 / SPLAT_LOD_BAND
                and self.splat_min_px > SPLAT_MIN_PX + 1e-3):
            px = max(self.splat_min_px / SPLAT_LOD_STEP, SPLAT_MIN_PX)
            if abs(px - self.splat_min_px) < 1e-3:
                return False
            self.splat_min_px = px
            self._splat_lod_wait = SPLAT_LOD_COOLDOWN
            return True
        return False

    def _splat_adaptive_tick(self, sorted_recs, st) -> None:
        """Per-paint adaptive-detail driver (called from _paint_splats). Samples
        GPU survivor totals every SPLAT_KEPT_EVERY paints and steers the LOD
        budget (bundle scenes) or the min_px gate (per-record-only scenes) toward
        the mode's target. Fixed modes never read back. ``st`` is asset_stats.
        Also keeps a paint-interval EMA: between-paint ms is the frame time the
        user actually sees (the present blit syncs the pipeline), and the budget
        governor takes it as a second opinion on the survivor count."""
        import time as _t
        from mindmap.app.viewport_splats import SPLAT_KEPT_EVERY
        st["splat_budget_scale"] = round(
            float(getattr(self, "_splat_budget_scale", 1.0)), 3)
        if self.splat_detail_mode not in SPLAT_DETAIL_ADAPTIVE:
            return
        now = _t.perf_counter()
        prev = getattr(self, "_splat_paint_prev", None)
        self._splat_paint_prev = now
        if prev is not None:
            d = (now - prev) * 1000.0
            if 0.5 < d < SPLAT_BUDGET_IDLE_MS:
                self._splat_frame_ms = _ema(getattr(self, "_splat_frame_ms", None), d)
                pin = getattr(self, "_splat_ms_pin", None)
                if pin is None or self._splat_frame_ms < pin:
                    self._splat_ms_pin = float(self._splat_frame_ms)
        self._splat_kept_tick += 1
        if self._splat_kept_tick % SPLAT_KEPT_EVERY:
            return
        kept_rec = sum(self._splat_kept_read(r) for r, _m in sorted_recs)
        kept_total = kept_rec + int(st.get("atlas_m", 0))
        st["splat_kept"] = kept_total
        fm = getattr(self, "_splat_frame_ms", None)
        if fm is not None:
            st["splat_frame_ms"] = round(float(fm), 1)
            pin = getattr(self, "_splat_ms_pin", None)
            if pin is not None:
                st["splat_ms_pin"] = round(float(pin), 1)
        if self._splat_bundles:
            self._splat_budget_step(kept_total, fm)
            if self._splat_gate_fallback(kept_total, fm):
                self._splat_sort_invalidate()
        elif sorted_recs and self._splat_lod_step(kept_rec):
            self._splat_sort_invalidate()
