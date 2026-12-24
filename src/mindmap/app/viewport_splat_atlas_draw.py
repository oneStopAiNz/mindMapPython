"""The global atlas draw (split out of viewport_splat_atlas.py by the
module-size rule): every splat asset of the scene in ONE depth order.

Drawn nodes are grouped by asset transform and tone. The sort's prep pass runs
once per group with that group's matrices and bakes screen position, colour and
tone per splat; the depth sort and the instanced draw then cover all groups
together. Splats blend without writing depth, so nothing less than one common
order is right: drawing asset after asset let whatever came last paint over a
capture standing in front of it (a camera inside a bundle scene was invisible).
"""

from __future__ import annotations

import os
import time as _time
from types import SimpleNamespace

import numpy as np

from mindmap.app.splat_atlas_mode import atlas_key, fade_table
from mindmap.app.viewport_splats import (SPLAT_SORT_ANGLE_DEG, SPLAT_SORT_POS_FRAC,
                                         _ema, _slim_key, splat_cull_params, tone_vec)
from mindmap.render.gputimer import GpuTimer, stage
from mindmap.render.splatsort import view_resort_needed

ATLAS_ATTR_MAX_ROWS = 12_000_000   # dense attr cap: 12 M survivors x 32 B = 384 MB
NO_TONE = (1.0, 1.0, 1.0, 1.0)


def disjoint_passes(groups) -> list:
    """Split model groups into passes whose slot ranges do not overlap: one pass
    unless the same records are drawn under two transforms (a bundle placed
    twice), because the sort keeps a single depth tag per slot."""
    passes = []
    for g in groups:
        for taken, members in passes:
            if taken.isdisjoint(g.ranges):
                taken.update(g.ranges)
                members.append(g)
                break
        else:
            passes.append((set(g.ranges), [g]))
    return [members for _taken, members in passes]


class SplatAtlasDrawMixin:
    """Needs the state of SplatAtlasMixin (viewport_splat_atlas.py)."""

    def _atlas_takes(self, node) -> bool:
        """True when the atlas draws this node this frame (draw mode, the record
        is complete in the atlas, and it is not a prefetch). Fading and blending
        nodes ARE taken: their weight rides the fade table."""
        if node.get("_prefetch") or not (node.get("_bundle") or self._is_solo(node)):
            return False
        atlas = getattr(self, "_atlas", None)
        if atlas is None or self._gpu_sorter is None or self._atlas_mode() != "draw":
            return False
        return atlas.range_ready(atlas_key(node))

    def _atlas_draw_bundles(self, nodes, vis, mvp, view, eye, vw, vh,
                            focal, max_radius, min_px) -> int:
        """Global draw of the nodes the atlas holds; returns nodes drawn."""
        by_key = {}
        for i, node in enumerate(nodes):
            if not (vis[i] and self._atlas_takes(node)):
                continue
            solo = not node.get("_bundle")
            M = self._splat_model(node) if solo else node["_model"]
            mk = np.asarray(M, "f8").tobytes() if solo else node["_mk"]
            has_sh = bool(self._splat_payloads[node["sha"]].get("has_sh"))
            key = (mk, tuple(tone_vec(node)), has_sh)
            g = by_key.get(key)
            if g is None:
                g = by_key[key] = SimpleNamespace(
                    key=key, M=M, tone=key[1], has_sh=has_sh, solo=solo, nodes=[])
            g.nodes.append(node)
        for g in by_key.values():
            g.ranges = sorted({self._atlas.atlas.range_of(atlas_key(n))
                               for n in g.nodes})
        # whole captures claim attribute rows first: should a frame overflow
        # them, a few of many scenery splats go missing instead of the object
        groups = sorted(by_key.values(), key=lambda g: not g.solo)
        drawn = 0
        for members in disjoint_passes(groups):
            drawn += self._atlas_draw_pass(members, mvp, view, eye, vw, vh,
                                           focal, max_radius, min_px)
        if os.environ.get("MINDMAP_SPLAT_HOLES") == "1":
            # hole hunter: every visible bundle node whose record is NOT
            # atlas-resident this paint — with the atlas-side state too
            out = []
            atlas = getattr(self, "_atlas", None)
            for i, node in enumerate(nodes):
                if not (vis[i] and (node.get("_bundle") or self._is_solo(node))
                        and not node.get("_prefetch")
                        and node.get("_role", "draw") == "draw"):
                    continue
                sha = atlas_key(node)
                if atlas is None or not atlas.ready(sha):
                    rng = atlas.atlas.range_of(sha) if atlas else None
                    rec = atlas._rec.get(sha) if atlas else None
                    out.append((str(sha)[-14:], rng, rec and list(rec),
                                bool(node.get("_fading"))))
            self.asset_stats["atlas_holes"] = out[:8]
            self.asset_stats["atlas_hole_n"] = len(out)
        return drawn

    def _atlas_draw_pass(self, groups, mvp, view, eye, vw, vh, focal,
                         max_radius, min_px) -> int:
        """Sort (when stale) and draw model groups with disjoint slots."""
        from mindmap.render.splatatlas_gpu import AtlasDraw
        atlas = self._atlas
        members = [n for g in groups for n in g.nodes]
        ranges = [r for g in groups for r in g.ranges]
        # P2a: dispatch prep + INIT over the 1024-aligned live-range window
        # (clamped to capacity — the radix is m-bounded; see atlas_prep_*)
        span_end = max(s + n for s, n in ranges)
        base = min(ranges)[0] & ~1023
        count = min(((span_end + 1023) & ~1023), atlas.capacity) - base
        if getattr(self, "_atlas_draw_obj", None) is None:
            self._atlas_draw_obj = AtlasDraw(self.ctx, self.p_splat,
                                             atlas.capacity,
                                             getattr(self, "p_splat_attr", None))
        if getattr(self, "_splat_gpu_timer", None) is None:
            self._splat_gpu_timer = GpuTimer(self.ctx)   # opt-in: TIMER=1
        draw = self._atlas_draw_obj
        # per-slot cross-fade weights (level-switch fades + spatial blends);
        # baked into alpha by the dense prep, so a weight change re-bakes
        table = fade_table(members, atlas)
        cache = getattr(self, "_atlas_sorted", None)
        # P1.5: the sort doubles as the per-splat attribute bake, and baked
        # screen positions are view-dependent: any camera, transform or tone
        # change re-sorts. Validity depends on the LIVE RANGES per group
        # (``live``), NOT on the global layout version: a record placed or
        # evicted outside them touches no drawn slot, and invalidating on it
        # re-ran the ~50 ms sort on a still camera (193 sorts / 900 frames).
        attr = atlas.ensure_attr()
        live = tuple((g.key, tuple(g.ranges)) for g in groups)
        ckey = _slim_key(view, mvp, groups[0].M, np.asarray(eye, "f8"),
                         vw, vh, min_px)
        same = cache is not None and cache["live"] == live
        if not same:
            self.asset_stats["atlas_live_bytes"] = draw.set_live(
                [g.ranges for g in groups])
        stale = not same or cache["fades"] != table \
            or not np.array_equal(cache["key"], ckey)
        st = self.asset_stats
        # attribute-row capacity tracking. 2026-12-19: MOVED before the sort —
        # growing after the draw decision let THIS paint render a stale order
        # buffer over the fresh (uninitialized) texture: giant garbage quads,
        # GPU fill stall -> TDR. Growth re-bakes same-paint (stale=True).
        tick = int(getattr(self, "_atlas_grow_tick", 0)) + 1
        self._atlas_grow_tick = tick
        if attr is not None and tick % (300 if atlas.attr_err else 30) == 0:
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
        if attr is None or getattr(self._gpu_sorter, "sort_dense", None) is None:
            self._atlas_draw_fat(groups, draw, mvp, view, eye, vw, vh, focal,
                                 max_radius, min_px, table, span_end)
            return len(members)
        t0 = _time.perf_counter()
        stoch = self._stoch_on()
        if stale:
            jobs = []
            for g in groups:
                cull = self._atlas_cull(g, attr, mvp, view, eye, vw, vh, focal,
                                        max_radius, min_px)
                if "attr" not in cull:
                    continue                    # singular scale: nothing to see
                lo = g.ranges[0][0]
                hi = max(s + n for s, n in g.ranges)
                jobs.append({"n": hi - lo, "base": lo, "model": g.M,
                             "cull": {**cull, "fades": table, "tone": g.tone},
                             "live": draw.masks[groups.index(g)].buf})
            if not jobs:
                self._atlas_sorted = None
                return 0
            head, extra = jobs[0], jobs[1:]      # the first window covers them all
            with stage(self._splat_gpu_timer, "splat_sort_gpu_ms"):
                if stoch:
                    self._stoch_sort(count, atlas, head["model"], view, draw,
                                     head["cull"], attr, base,
                                     live=head["live"], extra=extra)
                else:
                    self._gpu_sorter.sort_dense(
                        count, atlas.tex[0], atlas.w[0], head["model"], view,
                        draw.buf_order, head["cull"], indirect=draw.buf_cmd,
                        live=head["live"], attr_tex=attr, w_attr=atlas.w_attr,
                        rows=atlas.attr_rows, base=base,
                        most=sum(n for _s, n in ranges), extra=extra)
            self._atlas_sorted = {"live": live, "key": ckey, "fades": table}
            st["atlas_sorts"] = st.get("atlas_sorts", 0) + 1
            st["atlas_sort_n"] = span_end
            st["atlas_prep_base"] = base
            st["atlas_prep_n"] = count
            st["atlas_baked"] = 1
            st["atlas_rows"] = atlas.attr_rows
        if getattr(atlas, "attr_err", ""):
            st["atlas_attr_err"] = atlas.attr_err
        st["atlas_sort_ms"] = round(_ema(st.get("atlas_sort_ms"),
                                         (_time.perf_counter() - t0) * 1000.0), 2)
        if os.environ.get("MINDMAP_SPLAT_PROFILE") == "1" and stale:
            self.ctx.finish()   # attribution probe: sort GPU cost alone
            st["prof_sort_gpu_ms"] = round(_ema(
                st.get("prof_sort_gpu_ms"),
                (_time.perf_counter() - t0) * 1000.0), 2)
        t1 = _time.perf_counter()
        from mindmap.render.splatprof import atlas_probe
        atlas_probe(atlas, draw, st, groups[-1].M, view, focal, max_radius)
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
            g = groups[0]                 # model, tone and SH are baked per splat
            with stage(self._splat_gpu_timer, "splat_draw_gpu_ms"):
                if stoch:
                    self._stoch_render(draw, atlas, view, mvp, g.M, vw, vh, focal,
                                       eye, g.has_sh, NO_TONE, table, refresh=stale)
                else:
                    draw.draw(atlas, view, mvp, g.M, (vw, vh), (focal, focal), eye,
                              g.has_sh, tone=NO_TONE, max_radius=max_radius,
                              fade_ranges=table, slim=True)
        st["atlas_draw_ms"] = round(_ema(st.get("atlas_draw_ms"),
                                         (_time.perf_counter() - t1) * 1000.0), 2)
        # honest GPU stage times (P2d; opt-in MINDMAP_SPLAT_TIMER=1)
        for k, ms in self._splat_gpu_timer.poll():
            st[k] = round(_ema(st.get(k), ms), 2)
        st["atlas_live"] = len(members)
        st["atlas_groups"] = len(groups)
        st["atlas_ranges"] = len(ranges)
        st["atlas_ranges_sum"] = getattr(draw, "ranges_sum", 0)
        st["atlas_mask_pop"] = getattr(draw, "mask_pop", 0)
        st["atlas_fade_ranges"] = len(table)
        return len(members)

    def _atlas_cull(self, g, attr, mvp, view, eye, vw, vh, focal, max_radius,
                    min_px) -> dict:
        """Cull (and, with ``attr``, bake) parameters of one model group."""
        atlas = self._atlas
        rec = SimpleNamespace(tex_shape=atlas.tex[1], w_shape=atlas.w[1],
                              sh_stride=atlas.stride, sh_degree=atlas.sh_degree,
                              w_attr=atlas.w_attr, tex_sh=atlas.tex[2],
                              w_sh=atlas.w[2], has_sh=g.has_sh)
        return splat_cull_params(rec, mvp, g.M, view, (focal, focal), (vw, vh),
                                 max_radius, min_px=min_px, cam_pos=eye, attr=attr)

    def _atlas_draw_fat(self, groups, draw, mvp, view, eye, vw, vh, focal,
                        max_radius, min_px, table, span_end) -> None:
        """No attribute texture (allocation failed): the fat program reads one
        model matrix per draw, so groups are sorted and drawn one by one and only
        splats of the SAME asset are ordered. Whole captures go last: an object
        showing through scenery is better than an object nobody can see."""
        atlas = self._atlas
        for k in sorted(range(len(groups)), key=lambda k: groups[k].solo):
            g = groups[k]
            eye_np = np.asarray(eye, "f8")
            dist = float(np.linalg.norm(
                np.asarray(g.nodes[0]["center"], "f8") - eye_np))
            live = (g.key, tuple(g.ranges))
            c = getattr(self, "_atlas_sorted_fat", None)
            if c is None or c[0] != live or view_resort_needed(
                    view, c[1], dist, SPLAT_SORT_ANGLE_DEG, SPLAT_SORT_POS_FRAC):
                cull = self._atlas_cull(g, None, mvp, view, eye, vw, vh, focal,
                                        max_radius, min_px)
                self._gpu_sorter.sort_into(
                    span_end, atlas.tex[0], atlas.w[0], g.M, view, draw.buf_order,
                    cull, indirect=draw.buf_cmd, live=draw.masks[k].buf)
                self._atlas_sorted_fat = (live, np.array(view, "f8"))
            if os.environ.get("MINDMAP_SPLAT_NOATLASDRAW") != "1":
                draw.draw(atlas, view, mvp, g.M, (vw, vh), (focal, focal), eye,
                          g.has_sh, tone=g.tone, max_radius=max_radius,
                          fade_ranges=table, slim=False)
        self._atlas_sorted = {"live": tuple((g.key, tuple(g.ranges)) for g in groups),
                              "key": None, "fades": table}
        self.asset_stats["atlas_baked"] = 0
