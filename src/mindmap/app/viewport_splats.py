"""Gaussian splat subsystem of the viewport (splat plan M3).

Composed into Viewport (mindmap.app.viewport) exactly like AssetMixin owns
GLBs: splat manifest entries (kind=="splat") ride the SAME asset_nodes list,
so selection, outliner, titles, lights, image attachments, undo and save all
work for free. This module owns only the decode pump, the GPU cache, the
per-node AABB recompute and the draw pass.

Frame discipline (D24): decoders are pure CPU (safe anywhere); every
SplatGpu / order upload happens inside paint. Malformed files are quarantined
through asset_stats exactly like GLBs.

Paint slot: AFTER all opaque passes (fillers, GLBs, topics, links, text),
before the gizmo — splats are depth-tested against the opaque scene and
blend over it, and the second RT attachment records coverage so the SAO
composite can skip splat pixels (revised D-b, see plan log).
"""

from __future__ import annotations

import numpy as np

from mindmap.assets.culler import aabb_visible, frustum_planes
from mindmap.assets.glb import AssetError
from mindmap.assets.splat import SplatDecoder
from mindmap.render.matrix import trs
from mindmap.render.splatsort import resort_needed, sort_depths, sort_order
from mindmap.render.splatgpu import SplatGpu
from mindmap.spec_constants import CAMERA

SPLAT_PUMP_BYTES = 6 << 20        # per-frame decode budget (~6 MB)
_EMA_ALPHA = 0.15                 # perf rolling average weight


def _ema(prev, sample: float) -> float:
    """Exponential moving average; seeds from the first sample."""
    if prev is None:
        return float(sample)
    return float(prev) * (1.0 - _EMA_ALPHA) + float(sample) * _EMA_ALPHA


class SplatMixin:
    """Viewport splat pipeline; needs self.asset_nodes/_asset_* attrs,
    self._splat_* state (app/viewport.py) and self.p_splat."""

    # ------------------------------------------------------------------ queue
    def _splat_enqueue(self, path: str):
        """Queue for the splat pump. Files already parsed this session stay
        queueable: _splat_pump resolves them from the sha cache in one step
        (reload/re-undo must not strand nodes in "pending")."""
        if path not in self._splat_queue:
            self._splat_queue.append(path)

    def _splat_requeue_or_ready(self, node) -> bool:
        """Mark a pending splat node ready from the path->sha cache, else
        queue the file. Returns True when handled (called from AssetMixin)."""
        f = node["file"]
        if f in self._splat_files:
            self._asset_mark_ready(node, self._splat_files[f])
            return True
        self._splat_enqueue(f)
        return False

    def _splat_pump(self, budget: int = SPLAT_PUMP_BYTES):
        """Advance streaming decoders (and start queued files) within a byte
        budget. Payload completion flips matching pending nodes to ready."""
        started = 0
        while self._splat_queue and started < 3:      # stagger file opens
            path = self._splat_queue.pop(0)
            if path in self._splat_files:
                # parsed this session already (scene reload, re-add): mark the
                # pending nodes ready straight from the sha — never re-decode
                sha = self._splat_files[path]
                for node in self.asset_nodes:
                    if node.get("kind") == "splat" and node["file"] == path \
                            and node["state"] == "pending":
                        self._asset_mark_ready(node, sha)
                continue
            try:
                # scene-relative manifest paths resolve against the opened
                # scene's folder, exactly like GLBs (AssetMixin._asset_source)
                self._splat_decoders[path] = SplatDecoder(self._asset_source(path))
            except AssetError as e:
                self.asset_stats["quarantined"].append(str(e))
                self._splat_fail(path)
                continue
            started += 1
        for path in list(self._splat_decoders):
            if budget <= 0:
                break
            d = self._splat_decoders[path]
            step = max(1 << 18, min(SPLAT_PUMP_BYTES, budget))
            try:
                done = d.step(step)
            except AssetError as e:
                del self._splat_decoders[path]
                d.close()
                self.asset_stats["quarantined"].append(str(e))
                self._splat_fail(path)
                budget -= step
                continue
            budget -= step
            if not done:
                continue
            del self._splat_decoders[path]
            payload = d.payload
            self._splat_files[path] = payload["sha"]
            if payload["sha"] not in self._splat_payloads:
                self._splat_payloads[payload["sha"]] = payload
                self.asset_stats["loaded"] += 1
            for node in self.asset_nodes:
                if node.get("kind") == "splat" and node["file"] == path \
                        and node["state"] == "pending":
                    self._asset_mark_ready(node, payload["sha"])
        self._asset_pending_sync()

    def _splat_fail(self, path):
        for node in self.asset_nodes:
            if node.get("kind") == "splat" and node["file"] == path \
                    and node["state"] == "pending":
                node["state"] = "error"

    # ------------------------------------------------------------------ model
    def _splat_model(self, node) -> np.ndarray:
        return trs(position=self._asset_effective_pos(node),
                   rotation_euler=node["transform"]["rotation"],
                   scale=node["transform"]["scale"])

    def _splat_recompute(self, node, payload):
        """World-space AABB of the oriented bbox (culling, picking, outlines).
        Payload centers are origin-normalized, so the bbox mid IS the node
        translation offset — A @ mid is zero, keep the general form anyway."""
        M = self._splat_model(node)
        A = np.asarray(M)[:3, :3]
        mn = np.asarray(payload["bbox_min"], "f8")
        mx = np.asarray(payload["bbox_max"], "f8")
        c = A @ ((mn + mx) * 0.5) + np.asarray(M)[:3, 3]
        h = np.abs(A) @ ((mx - mn) * 0.5)
        node["center"] = [float(v) for v in c]
        node["half"] = [float(v) for v in h]

    # -------------------------------------------------------------------- gpu
    def _splat_alloc(self, key, payload):
        rec = SplatGpu(self.ctx, self.p_splat, payload)
        return rec, rec.gpu_bytes

    def _splat_free(self, rec):
        rec.release()

    def _splat_init_gl(self):
        """Called from _init_gl_inner: probe compute support once (splat
        plan M4). GL >= 4.3 gets the GPU radix sorter (per-frame re-sort of
        5M splats without touching the main thread); older drivers keep the
        CPU bucket sorter from render/splatsort."""
        self._gpu_sorter = None
        try:
            ver = str(self.ctx.info.get("GL_VERSION", ""))
            major, minor = (ver.split(" ")[0].split(".") + ["0"])[:2]
            if (int(major), int(minor)) >= (4, 3):
                from mindmap.render.splatsort_gpu import GpuSplatSorter
                self._gpu_sorter = GpuSplatSorter(self.ctx)
        except Exception:                     # noqa: BLE001 — sorter optional
            self._gpu_sorter = None

    # ------------------------------------------------------------------- draw
    def _paint_splats(self, mvp, view, eye):
        """Pass AFTER all opaque geometry (revised D-b): depth-tested blend
        over what is behind, nearer opaque clips, coverage channel fades the
        SAO composite. Gizmo/mask/post run after this pass."""
        import time as _t
        self._splat_pump()
        nodes = [x for x in self.asset_nodes
                 if x.get("kind") == "splat" and x["state"] == "ready"
                 and x["visible"] and x.get("center") is not None]
        self.asset_stats["splat_drawn"] = 0
        if not nodes:
            return
        centers = np.array([n["center"] for n in nodes])
        halves = np.array([n["half"] for n in nodes])
        cullable = np.array([bool(n["cullable"]) for n in nodes])
        planes = frustum_planes(mvp)
        vis = aabb_visible(centers, halves, planes) | ~cullable
        view = np.asarray(view, "f8")
        depth = -(centers @ view[2, :3] + view[2, 3])       # far first
        order_i = np.argsort(-depth)
        vx, vy, vw, vh = self.ctx.viewport
        focal = 0.5 * vh / np.tan(np.radians(CAMERA.fov) / 2.0)
        drawn = 0
        frame = getattr(self, "_frame_no", 0)
        _sort_ms = _draw_ms = 0.0
        # adaptive quad cap: a splat's screen blob stays bounded relative to
        # the viewport, killing the "needle fringe" oversized quads produce at
        # extreme node scales while leaving normal (few-px) quads untouched
        max_radius = float(np.clip(0.125 * vh, 48.0, 512.0))
        for i in order_i:
            if not vis[i]:
                continue
            node = nodes[i]
            payload = self._splat_payloads.get(node["sha"])
            if payload is None:
                continue
            rec = self._splat_gpu.touch(node["sha"], payload, frame)
            if rec is None:
                continue
            M = self._splat_model(node)
            cache = self._splat_sort.get(id(node))
            # Re-sort when the camera moved for THIS node, or when another
            # node sharing this payload last wrote the shared order buffer
            # (multiple nodes may reference one capture -> one SplatGpu).
            stale = cache is None or resort_needed(mvp, cache[0]) \
                or getattr(rec, "_last_owner", None) != id(node)
            if stale:
                t0 = _t.perf_counter()
                ordr = None
                if self._gpu_sorter is not None:          # device-only (M4)
                    self._gpu_sorter.sort_into(
                        payload["n"], rec.tex_core, rec.w_core, M, view,
                        rec.buf_order)
                else:                                     # CPU bucket sorter
                    ordr = sort_order(sort_depths(payload["center"], M, view))
                    rec.update_order(ordr)
                    rec._last_order = ordr
                self._splat_sort[id(node)] = (np.array(mvp, "f4"), ordr)
                rec._last_owner = id(node)
                _sort_ms += (_t.perf_counter() - t0) * 1000.0
            else:
                ordr = cache[1]
                if ordr is not None and \
                        getattr(rec, "_last_order", None) is not ordr:
                    rec.update_order(ordr)
                    rec._last_order = ordr
            t1 = _t.perf_counter()
            rec.draw(view, mvp, M, (vw, vh), (focal, focal), eye,
                     max_radius=max_radius)
            _draw_ms += (_t.perf_counter() - t1) * 1000.0
            drawn += 1
        # rolling averages surfaced through --perf (viewport_postfx collects
        # asset_stats into the perf row; keys match bench_splat_sort.py)
        st = self.asset_stats
        st["splat_sort_ms"] = round(_ema(st.get("splat_sort_ms"), _sort_ms), 2)
        st["splat_draw_ms"] = round(_ema(st.get("splat_draw_ms"), _draw_ms), 2)
        st["splat_drawn"] = drawn
        # prune sort caches of nodes that no longer exist
        live = {id(n) for n in self.asset_nodes}
        for k in [k for k in self._splat_sort if k not in live]:
            del self._splat_sort[k]
