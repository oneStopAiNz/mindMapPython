"""Splat atlas (plan phase 4, steps 2-3). Off unless MINDMAP_SPLAT_ATLAS is set.

Mode ``1`` (or ``check``): every bundle record the paint pass sees is also written
into the shared atlas (render/splatatlas_gpu.py), in a shared per-paint byte budget.
The per-record path still draws everything, so the picture does not change.
``check`` also reads each finished record back from the GPU once and counts
mismatches in perf stats.

Mode ``draw`` (step 3): bundle nodes whose record is complete in the atlas are drawn
from the atlas instead: one global GPU sort over their slots (live mask = the slots
drawn this frame) and one instanced draw per bundle file, so the depth order is exact
across blocks. Nodes not yet in the atlas keep the per-record path (no gap during a
level switch). Atlas draws come after the per-record pass in the frame.
"""

from __future__ import annotations

import os
from types import SimpleNamespace

import numpy as np

from mindmap.app.viewport_splats import (SPLAT_SORT_ANGLE_DEG, SPLAT_SORT_POS_FRAC,
                                         splat_cull_params)
from mindmap.config import splat_gpu_cache_bytes, splat_lod_budget
from mindmap.render.splatsort import view_resort_needed

ATLAS_ENV = "MINDMAP_SPLAT_ATLAS"
ATLAS_UPLOAD_BYTES = 16 << 20       # per paint, shared by all atlas writes
ATLAS_MAX_BUDGET_RATIO = 2          # capacity cap: 2 x lod_budget splats


def atlas_mode() -> str:
    return os.environ.get(ATLAS_ENV, "").strip().lower()


class SplatAtlasMixin:
    """State: ``_atlas`` (SplatAtlasGpu or None), ``_atlas_checked`` (set of keys),
    ``_atlas_draw_obj`` (AtlasDraw, draw mode), ``_atlas_sorted`` (last global sort)."""

    def _atlas_new(self):
        from mindmap.render.splatatlas_gpu import SplatAtlasGpu, bytes_per_splat
        sh = self.splat_sh_degree
        by_cache = splat_gpu_cache_bytes() // bytes_per_splat(sh)
        cap = min(by_cache, ATLAS_MAX_BUDGET_RATIO * splat_lod_budget())
        return SplatAtlasGpu(self.ctx, cap, sh)

    def _atlas_mirror(self, nodes, frame: int):
        mode = atlas_mode()
        if not mode:
            return
        if getattr(self, "_atlas", None) is None:
            self._atlas = self._atlas_new()
            self._atlas_checked = set()
        atlas = self._atlas
        st = self.asset_stats
        budget = ATLAS_UPLOAD_BYTES
        full = 0
        for node in nodes:
            if not node.get("_bundle"):
                continue
            key = node["sha"]
            payload = self._splat_payloads.get(key)
            if payload is None:
                continue
            if atlas.place(key, payload["n"], frame) is None:
                full += 1
                continue
            if not atlas.ready(key):
                if budget > 0:
                    budget -= atlas.upload(key, payload, budget)
                continue
            if mode == "check" and key not in self._atlas_checked:
                self._atlas_checked.add(key)
                if not atlas.check(key, payload):
                    st["atlas_bad"] = st.get("atlas_bad", 0) + 1
        st["atlas_used"] = atlas.atlas.used()
        st["atlas_capacity"] = atlas.capacity
        st["atlas_full"] = full
        st["atlas_checked"] = len(self._atlas_checked)

    def _atlas_takes(self, node) -> bool:
        """True when the atlas draws this bundle node this frame (draw mode, the
        record is complete in the atlas, and it is not a prefetch)."""
        if not node.get("_bundle") or node.get("_prefetch") or node.get("_fading"):
            return False
        atlas = getattr(self, "_atlas", None)
        if atlas is None or self._gpu_sorter is None or atlas_mode() != "draw":
            return False
        return atlas.atlas.range_of(node["sha"]) is not None and atlas.ready(node["sha"])

    def _atlas_draw_bundles(self, nodes, vis, mvp, view, eye, vw, vh, focal,
                            max_radius, min_px) -> int:
        """Global draw of the bundle nodes the atlas holds; returns nodes drawn."""
        groups = {}
        for i, node in enumerate(nodes):
            if vis[i] and self._atlas_takes(node):
                groups.setdefault(node["_mk"], []).append(node)     # one model per group
        drawn = 0
        for key, members in groups.items():
            drawn += self._atlas_draw_group(key, members, mvp, view, eye, vw, vh,
                                            focal, max_radius, min_px)
        return drawn

    def _atlas_draw_group(self, key, members, mvp, view, eye, vw, vh, focal,
                          max_radius, min_px) -> int:
        from mindmap.render.splatatlas_gpu import AtlasDraw, live_words
        atlas = self._atlas
        first = members[0]
        M = first["_model"] if "_model" in first else self._splat_model(first)
        ranges = sorted({atlas.atlas.range_of(n["sha"]) for n in members})
        live = tuple(ranges)
        count = max(s + n for s, n in ranges)
        if getattr(self, "_atlas_draw_obj", None) is None:
            self._atlas_draw_obj = AtlasDraw(self.ctx, self.p_splat, atlas.capacity)
        draw = self._atlas_draw_obj
        has_sh = bool(self._splat_payloads[first["sha"]].get("has_sh"))
        eye_np = np.asarray(eye, "f8")
        dist = float(np.linalg.norm(np.asarray(first["center"], "f8") - eye_np))
        cache = getattr(self, "_atlas_sorted", None)
        stale = (cache is None or cache["mk"] != key or cache["live"] != live
                 or not np.array_equal(cache["M"], M)
                 or view_resort_needed(view, cache["view"], dist,
                                       SPLAT_SORT_ANGLE_DEG, SPLAT_SORT_POS_FRAC))
        if cache is None or cache["mk"] != key or cache["live"] != live:
            draw.buf_live.write(live_words(ranges, atlas.capacity).tobytes())
        if stale:
            rec = SimpleNamespace(tex_shape=atlas.tex[1], w_shape=atlas.w[1],
                                  sh_stride=atlas.stride, sh_degree=atlas.sh_degree)
            cull = splat_cull_params(rec, mvp, M, view, (focal, focal), (vw, vh),
                                     max_radius, min_px=min_px, cam_pos=eye)
            self._gpu_sorter.sort_into(count, atlas.tex[0], atlas.w[0], M, view,
                                       draw.buf_order, cull, indirect=draw.buf_cmd,
                                       live=draw.buf_live)
            self._atlas_sorted = {"mk": key, "live": live, "M": np.array(M, "f8"),
                                  "view": np.array(view, "f8")}
            st = self.asset_stats
            st["atlas_sorts"] = st.get("atlas_sorts", 0) + 1
            st["atlas_sort_n"] = count
        draw.draw(atlas, view, mvp, M, (vw, vh), (focal, focal), eye, has_sh,
                  max_radius=max_radius)
        self.asset_stats["atlas_live"] = len(members)
        return len(members)
