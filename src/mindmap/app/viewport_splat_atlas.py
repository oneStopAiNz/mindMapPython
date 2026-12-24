"""Splat atlas (plan phase 4 steps 2-3; P1/P1.5 of redesignSplatRender.md).

Mode resolution — env ``MINDMAP_SPLAT_ATLAS`` overrides config ``splat.atlas``;
``"auto"`` (the shipped default) means ``draw`` when ``splat.lod_bundles`` is
on, else ``off``. Legacy env value ``1`` means ``check``.

``off``   the classic per-record path only.

``check`` every bundle record the paint pass sees is also written into the
          shared atlas (render/splatatlas_gpu.py), in a shared per-paint byte
          budget, while the per-record path still draws everything; the mode
          also reads each finished record back once and counts mismatches
          (perf stats ``atlas_checked``/``atlas_bad``).

``draw``  THE bundle draw path: bundle records live ONLY in the atlas — no
          per-record copies are allocated (``viewport_splat_upload`` skips
          bundle chunks, ``viewport_splat_refine`` gates level switches and
          the ``--screenshot`` readiness on ``atlas.ready``), the coarse drawn
          set is warmed through the atlas itself, and one global GPU sort per
          model group (live mask = the slots drawn this frame) plus one
          instanced draw covers every resident block, so the depth order is
          exact across blocks. Blocks mid level-switch (cross-fade) or mid
          spatial blend ride the SAME draw: their per-slot weights travel in
          the ``u_fade_ranges`` uniform table (render/splatshaders.py).
          A scene with two or more splat assets also puts its single-file
          captures in the atlas (viewport_splat_solo.py): every asset then goes
          through the same global sort, so they occlude each other per splat.
          The draw itself lives in viewport_splat_atlas_draw.py.
"""

from __future__ import annotations

import os
from time import perf_counter as _perf

from mindmap.app.viewport_splat_atlas_draw import SplatAtlasDrawMixin
from mindmap.app.viewport_splat_solo import SplatSoloMixin
from mindmap.app.viewport_splats import _ema
from mindmap.config import splat_gpu_cache_bytes, splat_lod_budget

ATLAS_ENV = "MINDMAP_SPLAT_ATLAS"
ATLAS_UPLOAD_BYTES = 16 << 20       # per paint, shared by all atlas writes
ATLAS_UPLOAD_SLICE = 2 << 20        # one write; the time cap is checked between them
ATLAS_UPLOAD_MS = 3.0               # wall-clock cap per paint
ATLAS_MAX_BUDGET_RATIO = 2          # capacity cap: 2 x lod_budget splats
ATLAS_MAX_SLOTS = 24_000_000        # beyond it the 12 M survivor cap binds anyway
ATLAS_STALL_FRAMES = 12             # paints an UNREFERENCED partial atlas
                                    # record survives before age_out frees it
                                    # (short: stranded partials eat the very
                                    # capacity the drawn set needs; a band
                                    # flicker inside 12 paints keeps its slot)
# Above HIGH the mirror refuses NEW secondary records (blend partners, fade-olds,
# prefetched UPGRADES) until pressure drops below LOW. Downgrades always pass:
# they are what lowers the pressure (app/splat_residency.py).
# Intake throttle (P1 fix after the BASE-8M bench exposed the storm, P1.5
# retune after the LIVE-1.5 freeze: the drawn set + warm off-screen + blend
# partners legitimately occupy ~80 % of capacity, so a latch that closes at
# 80 % and needs 72 % to open can NEVER release — intake stayed refused and
# refinement froze. HIGH/LOW now bracket the true steady state; and OFF-SCREEN
# warm records lose their unconditional intake under tight (their blocks are
# not being looked at; on re-entry they re-place and may show a brief soft
# chunk — a far lesser evil than a frozen scene):
ATLAS_PRESSURE_HIGH = 0.92
ATLAS_PRESSURE_LOW = 0.80
# Cross-fade/blend partner placements per paint (the fb/fo/bpf roles):
# boundaries outside the cap simply harden until pressure frees room.
ATLAS_BLEND_CAP = 48
# Upload-intake window: at most this many SECONDARY records (prefetches, blend
# partners, fade-olds) may sit partially uploaded at once. The 130-prefetch
# queue of the 8 M BASE cannot physically fit the atlas (130 x 524 k splats
# vs 16 M slots), and placing them all only builds an eviction treadmill.
ATLAS_INFLIGHT = 12
SECONDARY_ROLES = ("pf", "bpf", "fb", "fo")


def atlas_mode(default: str = "") -> str:
    """Raw env override (legacy scripts/tests); '' when unset."""
    return os.environ.get(ATLAS_ENV, default).strip().lower()


# resolve_mode / fade_table live in splat_atlas_mode.py (module-size rule);
# re-exported here for the existing import sites and tests.
from mindmap.app.splat_atlas_mode import fade_table, resolve_mode  # noqa: E402,F401


class SplatAtlasMixin(SplatSoloMixin, SplatAtlasDrawMixin):
    """State: ``_atlas`` (SplatAtlasGpu or None), ``_atlas_checked`` (set of keys),
    ``_atlas_draw_obj`` (AtlasDraw, draw mode), ``_atlas_sorted`` (last global sort)."""

    splat_atlas = "auto"            # set from config splat.atlas at startup

    def _atlas_mode(self) -> str:
        mode = getattr(self, "_atlas_active", None)
        if mode is None:
            mode = resolve_mode(os.environ.get(ATLAS_ENV),
                                getattr(self, "splat_atlas", "auto"),
                                bool(getattr(self, "splat_lod_bundles", False)))
            self._atlas_active = mode
        return mode

    def _atlas_new(self):
        from mindmap.render.splatatlas_gpu import SplatAtlasGpu, bytes_per_splat
        sh = self.splat_sh_degree
        by_cache = splat_gpu_cache_bytes() // bytes_per_splat(sh)
        cap = min(by_cache, ATLAS_MAX_SLOTS, ATLAS_MAX_BUDGET_RATIO * splat_lod_budget())
        return SplatAtlasGpu(self.ctx, cap, sh)

    # ------------------------------------------------------------- residency
    def _atlas_mirror(self, nodes, frame: int) -> bool:
        """Place + upload the bundle records this paint references, in priority
        order: visible primaries, then the warm drawn set (every block's drawn
        record, on-screen or not — in draw mode this IS the warm pass the
        per-record ``_bundle_warm_drawn`` used to be), then SECONDARIES (blend
        partners, fade-olds, prefetched upgrades). While the atlas is tight
        (``pressure`` above HIGH, released below LOW with hysteresis) new
        secondaries are refused intake: they would evict drawn slots and set
        off the pack/re-sort spiral the 8 M BASE measured (static 789 ms).
        Returns True while some live record is still streaming (caller repaints)."""
        mode = self._atlas_mode()
        if mode == "off":
            return False
        if getattr(self, "_atlas", None) is None:
            self._atlas = self._atlas_new()
        if getattr(self, "_atlas_checked", None) is None:
            self._atlas_checked = set()
        if getattr(self, "_atlas_tight", None) is None:
            self._atlas_tight = False
        import time as _time
        t0 = _time.perf_counter()
        streaming = self._atlas_mirror_inner(nodes, frame, mode)
        self.asset_stats["atlas_mirror_ms"] = round(_ema(
            self.asset_stats.get("atlas_mirror_ms"),
            (_time.perf_counter() - t0) * 1000.0), 2)
        return streaming

    def _atlas_mirror_inner(self, nodes, frame: int, mode: str) -> bool:
        atlas = self._atlas
        st_stats = self.asset_stats
        budget = ATLAS_UPLOAD_BYTES
        full = skipped = 0
        streaming = False

        p = atlas.pressure()
        if p > ATLAS_PRESSURE_HIGH:
            self._atlas_tight = True
        elif p < ATLAS_PRESSURE_LOW:
            self._atlas_tight = False
        tight = self._atlas_tight and mode == "draw"
        order, payload_of = [], {}
        # In-flight window counts ONLY the secondary records this paint admits:
        # atlas-wide partials once let abandoned ones hold every slot (freeze).

        def feed(key, payload, gated: bool) -> bool:
            nonlocal full, skipped
            if key in payload_of:
                return atlas.ready(key)
            already = key in atlas.atlas      # placed: the stamp must survive
            if gated and tight and not already:
                skipped += 1
                return False
            if atlas.place(key, payload["n"], frame) is None:
                full += 1
                return False
            payload_of[key] = payload
            order.append(key)
            return atlas.ready(key)

        self._solo_feed(nodes, frame, feed, mode)    # whole captures first
        primaries, secondaries, coarser = [], [], set()
        for node in nodes:
            if not node.get("_bundle"):
                continue
            payload = self._splat_payloads.get(node["sha"])
            if payload is None:
                continue
            if node.get("_role") in SECONDARY_ROLES:
                secondaries.append((float(node.get("_lod_prio") or 0.0),
                                    node.get("_role", "draw"), payload))
                if node.get("_down"):
                    coarser.add(payload["sha"])
            else:
                primaries.append(payload)
        secondaries.sort(key=lambda t: -t[0])   # centre of view first
        warm = []
        if mode == "draw":
            vis_keys = {p["sha"] for p in primaries}
            for bst in self._splat_bundles.values():
                if not bst.complete():
                    continue
                for ck in getattr(bst, "coarse", ()):    # the fallback set: first,
                    payload = bst.chunks.get(ck)         # ungated, never evicted
                    if payload is not None:
                        feed(payload["sha"], payload, False)
                        atlas.pin(payload["sha"])
                for b in range(bst.blocks.n):
                    payload = bst.chunks.get((b, int(bst.drawn[b])))
                    if payload is not None and payload["sha"] not in vis_keys:
                        warm.append(payload)
        for payload in primaries:
            key = payload["sha"]
            if feed(key, payload, False) and mode == "check" \
                    and key not in self._atlas_checked:
                self._atlas_checked.add(key)
                if not atlas.check(key, payload):
                    st_stats["atlas_bad"] = st_stats.get("atlas_bad", 0) + 1
        for payload in warm:
            # off-screen drawn records: intake-gated under tight (see the
            # throttle comment — they are what the blend/fade cap frees up)
            feed(payload["sha"], payload, True)
        # Sticky blend cap: partners already resident keep their slots (stamped
        # first, in priority order); only the REMAINING cap admits new partners.
        # A pure per-paint top-48 by priority let the admitted set reshuffle as
        # priorities drifted, so a partner dropped one paint aged out and was
        # re-placed the next — its slot range left/re-entered the live set and
        # re-triggered the global sort on a still camera. Residency-first keeps
        # the drawn blend set stable; boundaries harden only when truly full.
        blends = [t for t in secondaries if t[1] in ("fb", "fo", "bpf")]
        prefetch = [t for t in secondaries if t[1] not in ("fb", "fo", "bpf")]
        resident = [t for t in blends if t[2]["sha"] in atlas.atlas]
        incoming = [t for t in blends if t[2]["sha"] not in atlas.atlas]
        nfade = 0
        for _prio, _role, payload in resident:
            feed(payload["sha"], payload, True)
            nfade += 1
        for _prio, _role, payload in incoming:
            if nfade >= ATLAS_BLEND_CAP:
                skipped += 1
                continue
            feed(payload["sha"], payload, True)
            nfade += 1
        for _prio, _role, payload in prefetch:
            feed(payload["sha"], payload, payload["sha"] not in coarser)
        # Upload budget: FINISH started partials first, whatever their priority,
        # then fresh starts up to the in-flight window. Priority order alone
        # starved while the camera moved: every paint re-ranked, none completed.
        started = [k for k in order
                   if 0 < atlas._rec[k][0] < atlas._rec[k][1]]
        fresh = [k for k in order if k not in started and not atlas.ready(k)]
        end = _perf() + ATLAS_UPLOAD_MS / 1000.0
        for key in started + fresh[:ATLAS_INFLIGHT]:
            while budget > 0 and not atlas.ready(key):
                got = atlas.upload(key, payload_of[key],
                                   min(budget, ATLAS_UPLOAD_SLICE))
                budget = 0 if _perf() >= end else budget - got
                if got <= 0:
                    break
            if budget <= 0:
                break
        streaming = any(not atlas.ready(k) for k in order)
        self._solo_progress()
        st_stats["atlas_used"] = atlas.atlas.used()
        st_stats["atlas_capacity"] = atlas.capacity
        st_stats["atlas_vram_clamped"] = getattr(atlas, "vram_clamped", 0)
        st_stats["atlas_full"] = full
        st_stats["atlas_resident"] = len(payload_of)
        st_stats["atlas_inflight"] = len(started) + min(len(fresh),
                                                        ATLAS_INFLIGHT)
        st_stats["atlas_pressure"] = round(100.0 * p, 1)
        st_stats["atlas_tight"] = int(tight)
        st_stats["atlas_skipped"] = skipped
        st_stats["atlas_checked"] = len(self._atlas_checked)
        return streaming

    def chunk_ready(self, sha) -> bool:
        """Residency gate for one bundle chunk record: the atlas in draw mode,
        the per-record GPU cache otherwise (viewport_splat_refine)."""
        if self._atlas_mode() == "draw":
            atlas = getattr(self, "_atlas", None)
            return atlas is not None and atlas.ready(sha)
        e = self._splat_gpu.entries.get(sha)
        return e is not None and e["rec"] is not None \
            and bool(getattr(e["rec"], "ready", False))

    def atlas_settled(self) -> bool:
        """Draw-mode half of ``splat_uploads_done``: every drawn chunk record
        that exists is complete in the atlas (the warm pass converges)."""
        if self._atlas_mode() != "draw":
            return True
        atlas = getattr(self, "_atlas", None)
        if atlas is None:
            return True
        if not self._solo_settled():
            return False
        for st in self._splat_bundles.values():
            if not st.complete():
                continue
            for b in range(st.blocks.n):
                payload = st.chunks.get((b, int(st.drawn[b])))
                if payload is not None and not atlas.ready(payload["sha"]):
                    return False
        return True
