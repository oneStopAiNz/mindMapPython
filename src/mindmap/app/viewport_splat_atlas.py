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
          Single-file splat payloads keep the per-record path. Atlas draws
          come after the per-record pass, so a bundle is not interleaved with
          other splat assets in the same scene (documented limitation).
"""

from __future__ import annotations

import os
from types import SimpleNamespace

import numpy as np

from mindmap.app.viewport_splats import (SPLAT_SORT_ANGLE_DEG, SPLAT_SORT_POS_FRAC,
                                         _ema, _slim_key, splat_cull_params, tone_vec)
from mindmap.config import splat_gpu_cache_bytes, splat_lod_budget
from mindmap.render.gputimer import GpuTimer, stage
from mindmap.render.splatsort import view_resort_needed

ATLAS_ENV = "MINDMAP_SPLAT_ATLAS"
ATLAS_UPLOAD_BYTES = 16 << 20       # per paint, shared by all atlas writes
ATLAS_MAX_BUDGET_RATIO = 2          # capacity cap: 2 x lod_budget splats
ATLAS_STALL_FRAMES = 12             # paints an UNREFERENCED partial atlas
                                    # record survives before age_out frees it
                                    # (short: stranded partials eat the very
                                    # capacity the drawn set needs; a band
                                    # flicker inside 12 paints keeps its slot)
# Intake throttle (P1 fix after the BASE-8M bench exposed the storm): with the
# atlas as the bundle records' only copy, an over-full atlas evicts, re-packs
# and RE-SLOTS blend partners every paint — the slot changes flip the live
# tuple, so the global sort re-runs over the whole address space every frame
# (measured static 789 ms). Above HIGH the mirror refuses NEW secondary
# records (blend partners, fade-olds, prefetched upgrades) until pressure
# drops below LOW; the drawn + warm set is always served. Blocks then simply
# keep their primary record while tight — slightly firmer boundaries, never a
# hole or an eviction spiral.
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
# Cross-fade/blend partner placements per paint (the fb/fo/bpf roles). 85
# blend partners alone occupied ~3 M slots that the refinement queue needed;
# boundaries outside the cap simply harden until pressure frees room.
ATLAS_BLEND_CAP = 48
# Upload-intake window: at most this many SECONDARY records (prefetches, blend
# partners, fade-olds) may sit partially uploaded at once. The 130-prefetch
# queue of the 8 M BASE cannot physically fit the atlas (130 x 524 k splats
# vs 16 M slots), and placing them all only builds an eviction treadmill.
ATLAS_INFLIGHT = 12
ATLAS_ATTR_MAX_ROWS = 12_000_000   # dense attr cap: 12 M survivors x 32 B = 384 MB
SECONDARY_ROLES = ("pf", "bpf", "fb", "fo")


def atlas_mode(default: str = "") -> str:
    """Raw env override (legacy scripts/tests); '' when unset."""
    return os.environ.get(ATLAS_ENV, default).strip().lower()


# resolve_mode / fade_table live in splat_atlas_mode.py (module-size rule);
# re-exported here for the existing import sites and tests.
from mindmap.app.splat_atlas_mode import fade_table, resolve_mode  # noqa: E402,F401


class SplatAtlasMixin:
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
        cap = min(by_cache, ATLAS_MAX_BUDGET_RATIO * splat_lod_budget())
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
        # In-flight window counts ONLY the secondary records this paint admits.
        # Counting atlas-wide partials instead let abandoned blend-partials
        # (re-stamped by band flicker, aged out only 12 paints later) occupy
        # every slot, and refinement froze after a handful of upgrades — the
        # exact stall reported 2026-12-18. Active partials still upload
        # front-to-back in `order`, so nothing needs the global count.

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

        primaries, secondaries = [], []
        for node in nodes:
            if not node.get("_bundle"):
                continue
            payload = self._splat_payloads.get(node["sha"])
            if payload is None:
                continue
            if node.get("_role") in SECONDARY_ROLES:
                secondaries.append((float(node.get("_lod_prio") or 0.0),
                                    node.get("_role", "draw"), payload))
            else:
                primaries.append(payload)
        secondaries.sort(key=lambda t: -t[0])   # centre of view first
        warm = []
        if mode == "draw":
            vis_keys = {p["sha"] for p in primaries}
            for bst in self._splat_bundles.values():
                if not bst.complete():
                    continue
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
            feed(payload["sha"], payload, True)
        # Upload budget: FINISH started partials first — whatever their
        # priority — then hand out fresh starts up to the in-flight window.
        # Priority-ordered heads alone starved while the camera moved (every
        # paint re-ranked, nothing completed), and gate-before-place let
        # age_out free partials that refinement still wanted: the two
        # together froze refinement at 130 pending at 77 % pressure
        # (2026-12-18 report). Small records that fit the remaining budget
        # still complete THIS paint (no spin-start hole burst).
        started = [k for k in order
                   if 0 < atlas._rec[k][0] < atlas._rec[k][1]]
        fresh = [k for k in order if k not in started and not atlas.ready(k)]
        for key in started + fresh[:ATLAS_INFLIGHT]:
            if budget <= 0:
                break
            budget -= atlas.upload(key, payload_of[key], budget)
        streaming = any(not atlas.ready(k) for k in order)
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
        for st in self._splat_bundles.values():
            if not st.complete():
                continue
            for b in range(st.blocks.n):
                payload = st.chunks.get((b, int(st.drawn[b])))
                if payload is not None and not atlas.ready(payload["sha"]):
                    return False
        return True

    # ------------------------------------------------------------------ draw
    def _atlas_takes(self, node) -> bool:
        """True when the atlas draws this bundle node this frame (draw mode, the
        record is complete in the atlas, and it is not a prefetch). Fading and
        blending nodes ARE taken: their weight rides the fade table."""
        if not node.get("_bundle") or node.get("_prefetch"):
            return False
        atlas = getattr(self, "_atlas", None)
        if atlas is None or self._gpu_sorter is None or self._atlas_mode() != "draw":
            return False
        return atlas.range_ready(node["sha"])

    def _atlas_draw_bundles(self, nodes, vis, mvp, view, eye, vw, vh,
                            focal, max_radius, min_px) -> int:
        """Global draw of the bundle nodes the atlas holds; returns nodes drawn."""
        groups = {}
        for i, node in enumerate(nodes):
            if vis[i] and self._atlas_takes(node):
                groups.setdefault(node["_mk"], []).append(node)     # one model per group
        drawn = 0
        for key, members in groups.items():
            drawn += self._atlas_draw_group(key, members, mvp, view, eye, vw, vh,
                                            focal, max_radius, min_px)
        if os.environ.get("MINDMAP_SPLAT_HOLES") == "1":
            # hole hunter: every visible bundle node whose record is NOT
            # atlas-resident this paint — with the atlas-side state too
            out = []
            atlas = getattr(self, "_atlas", None)
            for i, node in enumerate(nodes):
                if not (vis[i] and node.get("_bundle")
                        and not node.get("_prefetch")
                        and node.get("_role", "draw") == "draw"):
                    continue
                sha = node["sha"]
                if atlas is None or not atlas.ready(sha):
                    rng = atlas.atlas.range_of(sha) if atlas else None
                    rec = atlas._rec.get(sha) if atlas else None
                    out.append((sha[-14:], rng, rec and list(rec),
                                bool(node.get("_fading"))))
            self.asset_stats["atlas_holes"] = out[:8]
            self.asset_stats["atlas_hole_n"] = len(out)
        return drawn

    def _atlas_draw_group(self, key, members, mvp, view, eye, vw, vh, focal,
                          max_radius, min_px) -> int:
        import time as _time
        from mindmap.render.splatatlas_gpu import AtlasDraw
        atlas = self._atlas
        first = members[0]
        M = first["_model"] if "_model" in first else self._splat_model(first)
        ranges = sorted({atlas.atlas.range_of(n["sha"]) for n in members})
        live = tuple(ranges)
        span_end = max(s + n for s, n in ranges)
        # P2a: dispatch prep + INIT over the 1024-aligned live-range window
        # (clamped to capacity — the radix is m-bounded; see atlas_prep_*)
        base = ranges[0][0] & ~1023
        count = min(((span_end + 1023) & ~1023), atlas.capacity) - base
        if getattr(self, "_atlas_draw_obj", None) is None:
            self._atlas_draw_obj = AtlasDraw(self.ctx, self.p_splat,
                                             atlas.capacity,
                                             getattr(self, "p_splat_attr", None))
        if getattr(self, "_splat_gpu_timer", None) is None:
            self._splat_gpu_timer = GpuTimer(self.ctx)   # opt-in: TIMER=1
        draw = self._atlas_draw_obj
        # per-slot cross-fade weights (level-switch fades + spatial blends);
        # a weight change never invalidates the sort — only the live set does
        table = fade_table(members, atlas)
        has_sh = bool(self._splat_payloads[first["sha"]].get("has_sh"))
        eye_np = np.asarray(eye, "f8")
        dist = float(np.linalg.norm(np.asarray(first["center"], "f8") - eye_np))
        cache = getattr(self, "_atlas_sorted", None)
        # P1.5: the sort doubles as the per-splat attribute bake, and baked
        # screen positions are view-dependent — while the bake is active ANY
        # camera move re-sorts (exact key, same rule as the per-record slim
        # path that fixed the F3 flicker once already). Without a bake (no
        # attr texture), the fat program recomputes per frame and the coarse
        # 1 deg / 1 % hysteresis gate stands.
        attr = atlas.ensure_attr()
        ckey = (_slim_key(view, mvp, M, eye_np, vw, vh, min_px)
                if attr is not None else None)
        # Sort validity depends on the LIVE RANGE SET (slot indices the draw
        # reads), the camera bake key and the model — NOT on the global atlas
        # layout version. The dense order buffer holds attribute RANKS, and a
        # placement/eviction of a record OUTSIDE the live set changes `layout`
        # without touching a single drawn slot. Invalidating on `layout` alone
        # re-ran the full ~50 ms prep+bake+radix on a STATIC camera every time
        # the mirror aged a stray record out and re-placed it (measured 193
        # sorts / 900 still frames). `live` (the sorted range tuple) already
        # changes whenever a drawn record moves slot, so it is the correct and
        # sufficient membership gate (the P1 "stale order after slot moves" bug
        # was a membership-by-sha cache; ranges catch the move).
        stale = (cache is None or cache["mk"] != key or cache["live"] != live
                 or (attr is not None
                     and (cache.get("key") is None
                          or not np.array_equal(cache["key"], ckey)))
                 or (attr is None and (not np.array_equal(cache["M"], M)
                                       or view_resort_needed(
                                           view, cache["view"], dist,
                                           SPLAT_SORT_ANGLE_DEG,
                                           SPLAT_SORT_POS_FRAC))))
        if cache is None or cache["mk"] != key or cache["live"] != live:
            self.asset_stats["atlas_live_bytes"] = draw.set_live(ranges)
        st = self.asset_stats
        # attribute-row capacity tracking. 2026-12-19: MOVED before the sort —
        # growing after the draw decision let THIS paint render a stale order
        # buffer over the fresh (uninitialized) texture: giant garbage quads,
        # GPU fill stall -> TDR. Growth re-bakes same-paint (stale=True).
        tick = int(getattr(self, "_atlas_grow_tick", 0)) + 1
        self._atlas_grow_tick = tick
        # Adaptive detail modes feed the budget governor from atlas_m, so sample
        # it on the governor's 8-paint cadence; fixed modes keep the cheap 30.
        from mindmap.app.viewport_splat_lod import SPLAT_DETAIL_ADAPTIVE
        cadence = 8 if self.splat_detail_mode in SPLAT_DETAIL_ADAPTIVE else 30
        if attr is not None and tick % (300 if atlas.attr_err else cadence) == 0:
            try:
                m = int(np.frombuffer(draw.buf_cmd.read(size=4, offset=4),
                                      "u4")[0])
                st["atlas_m"] = m
                if m >= atlas.attr_rows - (atlas.attr_rows >> 3):
                    new = min(max(atlas.attr_rows * 2, m + 65536),
                              ATLAS_ATTR_MAX_ROWS)
                    if new > atlas.attr_rows and atlas.ensure_attr(new):
                        attr, stale = atlas.tex_attr, True  # re-bake, rebound
                        self._atlas_sorted = None
            except Exception:           # noqa: BLE001 — probe only
                pass
        t0 = _time.perf_counter()
        stoch = self._stoch_on()
        if stale:
            rec = SimpleNamespace(tex_shape=atlas.tex[1], w_shape=atlas.w[1],
                                  sh_stride=atlas.stride, sh_degree=atlas.sh_degree,
                                  w_attr=atlas.w_attr, tex_sh=atlas.tex[2],
                                  w_sh=atlas.w[2], has_sh=has_sh)
            cull = splat_cull_params(rec, mvp, M, view, (focal, focal), (vw, vh),
                                     max_radius, min_px=min_px, cam_pos=eye,
                                     attr=attr)
            sd = getattr(self._gpu_sorter, "sort_dense", None)
            with stage(self._splat_gpu_timer, "splat_sort_gpu_ms"):
                if stoch and sd is not None and attr is not None:
                    self._stoch_sort(count, atlas, M, view, draw, cull, attr, base)
                elif sd is not None and attr is not None:
                    sd(count, atlas.tex[0], atlas.w[0], M, view,
                       draw.buf_order, cull, indirect=draw.buf_cmd,
                       live=draw.buf_live, attr_tex=attr,
                       w_attr=atlas.w_attr, rows=atlas.attr_rows, base=base)
                else:
                    # no dense chain (allocation failed): legacy slot-order
                    # sort, fat draw — drop the attr bundle so no stale bake
                    # is read
                    cull.pop("attr", None)
                    cull.pop("w_attr", None)
                    self._gpu_sorter.sort_into(span_end, atlas.tex[0],
                                               atlas.w[0], M, view,
                                               draw.buf_order, cull,
                                               indirect=draw.buf_cmd,
                                               live=draw.buf_live)
            self._atlas_sorted = {"mk": key, "live": live, "layout": atlas.layout,
                                  "M": np.array(M, "f8"), "key": ckey,
                                  "dense": sd is not None and attr is not None,
                                  "view": np.array(view, "f8")}
            st["atlas_sorts"] = st.get("atlas_sorts", 0) + 1
            st["atlas_sort_n"] = span_end
            st["atlas_prep_base"] = base
            st["atlas_prep_n"] = count
            st["atlas_baked"] = int(attr is not None)
            st["atlas_rows"] = atlas.attr_rows
        if getattr(atlas, "attr_err", ""): st["atlas_attr_err"] = atlas.attr_err
        st["atlas_sort_ms"] = round(_ema(st.get("atlas_sort_ms"),
                                         (_time.perf_counter() - t0) * 1000.0), 2)
        if os.environ.get("MINDMAP_SPLAT_PROFILE") == "1" and stale:
            self.ctx.finish()   # attribution probe: sort GPU cost alone
            st["prof_sort_gpu_ms"] = round(_ema(
                st.get("prof_sort_gpu_ms"),
                (_time.perf_counter() - t0) * 1000.0), 2)
        t1 = _time.perf_counter()
        from mindmap.render.splatprof import atlas_probe
        atlas_probe(atlas, draw, st, M, view, focal, max_radius)
        if os.environ.get("MINDMAP_SPLAT_NOATLASDRAW") != "1":
            _r = os.environ.get("MINDMAP_SPLAT_RAD")
            if _r:
                max_radius = float(_r)      # diagnostic quad-size clamp
            iccap = os.environ.get("MINDMAP_SPLAT_ICCAP")
            if iccap:  # diagnostic: clamp the indirect instanceCount
                try:
                    ic = int(np.frombuffer(draw.buf_cmd.read(size=4, offset=4),
                                           "u4")[0])
                    if ic > int(iccap):
                        draw.buf_cmd.write(
                            np.array([4, int(iccap), 0, 0], "u4").tobytes())
                except Exception:               # noqa: BLE001 — probe only
                    pass
            with stage(self._splat_gpu_timer, "splat_draw_gpu_ms"):
                if stoch:
                    self._stoch_render(draw, atlas, view, mvp, M, vw, vh, focal, eye, has_sh, tone_vec(first), table, refresh=stale)
                else:
                    draw.draw(atlas, view, mvp, M, (vw, vh), (focal, focal), eye,
                              has_sh, tone=tone_vec(first), max_radius=max_radius,
                              fade_ranges=table, slim=bool((self._atlas_sorted or {}).get("dense")))
        st["atlas_draw_ms"] = round(_ema(st.get("atlas_draw_ms"),
                                         (_time.perf_counter() - t1) * 1000.0), 2)
        # honest GPU stage times (P2d; opt-in MINDMAP_SPLAT_TIMER=1)
        for k, ms in self._splat_gpu_timer.poll():
            st[k] = round(_ema(st.get(k), ms), 2)
        st["atlas_live"] = len(members)
        st["atlas_ranges"] = len(ranges)
        st["atlas_ranges_sum"] = getattr(draw, "ranges_sum", 0)
        st["atlas_mask_pop"] = getattr(draw, "mask_pop", 0)
        st["atlas_fade_ranges"] = len(table)
        return len(members)
