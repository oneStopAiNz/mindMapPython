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

import math
import os
import time

import numpy as np

from mindmap.assets.culler import aabb_visible, frustum_planes
from mindmap.assets.glb import AssetError
from mindmap.app.viewport_splat_bundle import is_bundle_path
from mindmap.assets.splat import SplatDecoder
from mindmap.app.viewport_assets import ASSET_IMPORT_SCALE
from mindmap.render.matrix import trs
from mindmap.render.splatsort import (kept_count, sort_depths, sort_order,
                                      view_resort_needed, visible_mask)
from mindmap.render.splatgpu import SplatGpu
from mindmap.entities import tone_vec
from mindmap.spec_constants import CAMERA

SPLAT_PUMP_BYTES = 6 << 20        # per-frame decode budget (~6 MB)
SPLAT_PUMP_GRAIN = 1 << 20        # step() chunk within that budget (~3 ms each)
SPLAT_PUMP_MS = 8.0               # .. and the wall-clock cap on that decode
SPLAT_UPLOAD_BYTES = 16 << 20     # per-frame texture pack+upload ceiling
SPLAT_UPLOAD_MS = 8.0             # .. and the wall-clock cap on that slice
_EMA_ALPHA = 0.15                 # perf rolling average weight

# M6 per-frame visibility cull (see render/splatsort_gpu). A splat smaller
# than this on screen cannot cover a pixel the neighbouring splats do not
# already cover, so it is dropped from the draw order entirely. Kept well
# under 1 px: distant surfaces are made of sub-pixel splats and must not
# thin out.
SPLAT_MIN_PX = 0.35
SPLAT_ALPHA_CUT = 0.008           # must match SplatGpu.draw's default
SPLAT_NEAR = 0.05                 # view-space depth gate, same as VERT_SPLAT
# Frustum allowance, in splat radii. VERT_SPLAT's quad corner is
# in_corner.x*e1*u1 + in_corner.y*e2*u2 with u1 ⟂ u2, so a splat whose CENTRE
# is up to sqrt(e1^2+e2^2) <= 1.42 radii outside the frustum still paints
# inside it. 2.0 covers that plus the +0.3 low-pass slack, and the pixel
# cull-vs-no-cull comparison in the lab goes flat at it.
SPLAT_MARGIN = 2.0
# Sort hysteresis (step 1): the draw order is reused until the eye has turned
# more than SORT_ANGLE_DEG or moved more than SORT_POS_FRAC of its node
# distance. The cull is padded by SORT_PAD_DEG of screen slack so the reused
# visibility set still covers the stale view.
SPLAT_SORT_ANGLE_DEG = 1.0
SPLAT_SORT_POS_FRAC = 0.01
SPLAT_SORT_PAD_DEG = 2.0
SPLAT_KEPT_EVERY = 8              # adaptive modes: survivor readback cadence

# Import auto-fit: capture units are arbitrary (0.4-unit dragon vs 736-unit
# piazza), so the shared 100.0 entry scale is meaningless for splats. A
# fresh import instead scales the payload's robust (p1-p99) extent to this
# many scene units — comparable to the camera working range (400) and a few
# topic spacings, so every capture reads at the same size.
SPLAT_FIT_EXTENT = 280.0
SPLAT_FIT_LIMIT = (0.02, 5000.0)  # sane node-scale band for fit results

# View ▸ Splat detail (F2): mode map, budgets and the adaptive controller live
# in app/viewport_splat_lod.py (module-size rule); SplatLodMixin is composed
# into the Viewport. SPLAT_MIN_PX above stays the shipped "full" gate.


def splat_cull_params(rec, mvp, model, view, focal_px, viewport_px, max_radius,
                      min_px=SPLAT_MIN_PX, cam_pos=(0.0, 0.0, 0.0), attr=None):
    """The camera bundle GpuSplatSorter.sort_into needs (M6). `mvp @ model` is
    the full local->clip matrix; viewport/focal/max_radius match the quad maths
    in VERT_SPLAT so the cull and the raster can never disagree. The shape
    texture carries each splat's own sigma, which is what the radius uses.

    `min_px` is the live sub-pixel gate (View ▸ Splat detail). Passing an
    `attr` texture adds the F3 pre-pass bundle: the model matrix, its CPU-side
    inverse-transpose (the per-vertex `inverse(mat3(u_model))` the slim path
    must not repeat), the SH texture and the world eye position. A singular
    node scale silently degrades to the attr-less (fat) path for that sort."""
    M = np.asarray(model, "f8")
    pad_px = float(focal_px[0]) * math.tan(math.radians(SPLAT_SORT_PAD_DEG))
    out = {"mvp": np.asarray(mvp, "f8") @ M,
           "shape_tex": rec.tex_shape, "w_shape": rec.w_shape,
           "viewport": viewport_px, "focal": focal_px,
           "near": SPLAT_NEAR, "alpha_cut": SPLAT_ALPHA_CUT,
           "max_radius": max_radius, "min_px": min_px,
           "margin": SPLAT_MARGIN, "pad_px": pad_px,
           "sh_stride": rec.sh_stride, "sh_degree": rec.sh_degree}
    if attr is not None:
        A = M[:3, :3]
        try:
            it = np.transpose(np.linalg.inv(A)).astype("f4")
        except np.linalg.LinAlgError:
            return out                    # degenerate scale: no attrs this sort
        out.update(attr=attr, w_attr=rec.w_attr,
                   model=np.asarray(model, "f4"), model_it=it,
                   sh_tex=rec.tex_sh, w_sh=rec.w_sh, has_sh=rec.has_sh,
                   cam_pos=tuple(float(v) for v in cam_pos))
    return out


def splat_fit_scale(payload) -> float:
    """Node scale that fits one splat capture into the scene grid."""
    ext = float(payload.get("robust_extent") or 0.0)
    if not math.isfinite(ext) or ext <= 1e-9:        # degenerate capture
        return ASSET_IMPORT_SCALE
    return float(np.clip(SPLAT_FIT_EXTENT / ext, *SPLAT_FIT_LIMIT))


def _slim_key(view, mvp, model, eye, vw, vh, min_px):
    """Every input the attribute pre-pass bakes in (see render/splatattr.py)."""
    return np.concatenate([np.ravel(view), np.ravel(mvp), np.ravel(model),
                           np.ravel(eye), [vw, vh, min_px]]).astype("f8")


def _ema(prev, sample: float) -> float:
    """Exponential moving average; seeds from the first sample."""
    if prev is None:
        return float(sample)
    return float(prev) * (1.0 - _EMA_ALPHA) + float(sample) * _EMA_ALPHA


class SplatMixin:
    """Viewport splat pipeline; needs self.asset_nodes/_asset_* attrs,
    self._splat_* state (app/viewport.py), self.p_splat and the
    SplatLodMixin detail knobs (app/viewport_splat_lod.py, composed first).
    """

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

    def _splat_pump(self, budget: int = SPLAT_PUMP_BYTES, ms=None):
        """Advance streaming decoders (and start queued files) within a byte
        budget. Payload completion flips matching pending nodes to ready.

        `ms` caps the wall-clock cost of one call — the paint path passes it so
        a gigabyte PLY streams at frame rate; the CI/tool callers that want a
        full drain in one go leave it None."""
        started = 0
        deadline = float("inf") if ms is None else time.perf_counter() + ms / 1000.0
        while self._splat_queue and started < 3:      # stagger file opens
            path = self._splat_queue.pop(0)
            if is_bundle_path(path):                  # SOG LOD bundle (phase 2)
                try:
                    self._bundle_open(path)
                except AssetError as e:
                    self.asset_stats["quarantined"].append(str(e))
                    self._splat_fail(path)
                continue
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
            d = self._splat_decoders[path]
            done = False
            # Sub-chunked: the byte budget alone let one step() chew 6 MB (~20 ms
            # measured on a gigabyte PLY) and blow the frame. Steps run in
            # SPLAT_PUMP_GRAIN pieces until either the bytes or the time is gone,
            # so streaming a big capture costs a few ms per paint.
            while budget > 0 and time.perf_counter() < deadline:
                step = max(SPLAT_PUMP_GRAIN, min(SPLAT_PUMP_BYTES, budget))
                try:
                    done = d.step(step)
                except AssetError as e:
                    del self._splat_decoders[path]
                    d.close()
                    self.asset_stats["quarantined"].append(str(e))
                    self._splat_fail(path)
                    done = False
                    budget = 0
                    break
                budget -= step
                if done:
                    break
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

    # ------------------------------------------------------------------ fit
    def _splat_autofit(self, node, payload):
        """One-time import normalisation of the node scale (the median-centred
        pivot comes from the payload itself). Fitted when:

        * the node was just imported (``_splat_fit`` marker from
          add_asset_paths), or
        * a scene saved BEFORE auto-fit existed is reloaded: the transform is
          still the untouched 100.0 entry default and the node never went
          through add_asset_paths this session (D23-style one-time healing;
          the fitted value + auto_fitted flag persist on the next save).

        Any other scale is hand-authored (gizmo or manifest) and respected."""
        if payload is None or node.get("auto_fitted"):
            return
        fresh = node.pop("_splat_fit", False)
        s = node["transform"]["scale"]
        untouched_default = all(abs(v - ASSET_IMPORT_SCALE) <= 1e-9 for v in s)
        if not fresh and not untouched_default:
            return
        node["transform"]["scale"] = [splat_fit_scale(payload)] * 3
        node["auto_fitted"] = True

    # ------------------------------------------------------------------ model
    def _splat_model(self, node) -> np.ndarray:
        return trs(position=self._asset_effective_pos(node),
                   rotation_euler=node["transform"]["rotation"],
                   scale=node["transform"]["scale"])

    def _splat_recompute(self, node, payload):
        """World-space AABB of the ORIENTED ROBUST bbox (p1-p99 — culling,
        picking, outlines, node draw order). Payload centers are
        median-normalized (the pivot IS the median of the splat centres), so
        the box mid is a small non-zero offset from the node translation —
        folded in below. The hard bbox would make focus ('f'), the selection
        box and the per-node sort centroid span thousands of units of empty
        air around captures whose dense mass is far smaller (store piazzo:
        ~13-unit subject inside a 736-unit floater halo)."""
        M = self._splat_model(node)
        A = np.asarray(M)[:3, :3]
        mn = np.asarray(payload["robust_min"], "f8")
        mx = np.asarray(payload["robust_max"], "f8")
        c = A @ ((mn + mx) * 0.5) + np.asarray(M)[:3, 3]
        h = np.abs(A) @ ((mx - mn) * 0.5)
        node["center"] = [float(v) for v in c]
        node["half"] = [float(v) for v in h]

    # -------------------------------------------------------------------- gpu
    def splat_uploads_done(self) -> bool:
        """True once every resident splat GPU record has all its rows uploaded
        (and, in atlas draw mode, every warm chunk record too — P1)."""
        return all(e["rec"] is None or e["rec"].ready
                   for e in self._splat_gpu.entries.values() if e["resident"]) \
            and self.atlas_settled()

    def _splat_alloc(self, key, payload):
        # Slice-sized upload: a 5M capture is ~850 MB of textures and packing +
        # writing that in one paint freezes the UI for ~1.4 s (measured).
        rec = SplatGpu(self.ctx, self.p_splat, payload, upload_bytes=0,
                       prog_attr=getattr(self, "p_splat_attr", None),
                       sh_degree=self.splat_sh_degree)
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
                # dense subclass: same legacy sort_into API for per-record
                # payloads, plus sort_dense for the atlas (splatsort_dense.py)
                from mindmap.render.splatsort_dense import GpuDenseSorter
                self._gpu_sorter = GpuDenseSorter(self.ctx)
        except Exception:                     # noqa: BLE001 — sorter optional
            self._gpu_sorter = None

    # ------------------------------------------------------------------- draw
    def _paint_splats(self, mvp, view, eye):
        """Pass AFTER all opaque geometry (revised D-b): depth-tested blend
        over what is behind, nearer opaque clips, coverage channel fades the
        SAO composite. Gizmo/mask/post run after this pass."""
        import time as _t
        _prof = os.environ.get("MINDMAP_SPLAT_PROFILE") == "1"
        from mindmap.render.splatprof import span
        self._splat_pump(ms=SPLAT_PUMP_MS)
        with span(self, _prof, "prof_poll_ms"):
            self._bundle_poll()
        with span(self, _prof, "atlas_refine_ms"):
            self._bundle_refine(mvp, view, eye, self.ctx.viewport[3])
        nodes = [x for x in self.asset_nodes
                 if x.get("kind") == "splat" and x["state"] == "ready"
                 and x["visible"] and x.get("center") is not None
                 and not is_bundle_path(x.get("file", ""))]    # bundles draw as chunks
        nodes += self._bundle_draw_nodes()
        self.asset_stats["splat_drawn"] = 0
        frame = getattr(self, "_frame_no", 0)
        upload_left = SPLAT_UPLOAD_BYTES         # one budget shared by every streaming record
        upload_end = None                        # its time cap, set by the first streaming record
        # stream every block's drawn (coarse) record even before the block is
        # ever on screen — the walk-tilt pop fix; keeps painting while it runs
        upload_left, upload_end, warming = self._bundle_warm_drawn(
            frame, upload_left, upload_end)
        if warming:
            self.update()
        if not nodes:
            return
        centers = np.array([n["center"] for n in nodes])
        halves = np.array([n["half"] for n in nodes])
        cullable = np.array([bool(n["cullable"]) for n in nodes])
        planes = frustum_planes(mvp)
        vis = aabb_visible(centers, halves, planes) | ~cullable
        view = np.asarray(view, "f8")
        depth = -(centers @ view[2, :3] + view[2, 3])       # far first
        order_i = self._bundle_order(nodes, centers, halves, np.argsort(-depth), eye)
        vx, vy, vw, vh = self.ctx.viewport
        focal = 0.5 * vh / np.tan(np.radians(CAMERA.fov) / 2.0)
        drawn = 0
        if self._atlas_mirror(nodes, frame):
            self.update()               # atlas streaming keeps repainting
        _sort_ms = _draw_ms = 0.0
        # adaptive quad cap: a splat's screen blob stays bounded relative to
        # the viewport, killing the "needle fringe" oversized quads produce at
        # extreme node scales while leaving normal (few-px) quads untouched
        max_radius = float(np.clip(0.125 * vh, 48.0, 512.0))
        min_px = float(getattr(self, "splat_min_px", SPLAT_MIN_PX))
        sorted_recs = []        # records (re)sorted this frame
        eye_np = np.asarray(eye, "f8")
        slim = self._gpu_sorter is not None   # GPU sort writes the attr texture
        if slim and os.environ.get("MINDMAP_SPLAT_FAT") == "1":
            slim = False        # diagnostic: draw per-record with the fat program
        upload_left, upload_end = self._splat_priority_uploads(
            nodes, order_i, frame, upload_left, upload_end)
        for i in order_i:
            node = nodes[i]
            if not vis[i] and not node.get("_prefetch"):   # prefetch uploads ignore the cull
                continue
            payload = self._splat_payloads.get(node["sha"])
            if payload is None:
                continue
            if node.get("_bundle") and self._atlas_mode() == "draw":
                continue        # P1: the atlas is this chunk's only GPU copy
            rec = self._splat_gpu.touch(node["sha"], payload, frame)
            if rec is None:
                continue
            if not rec.ready:
                # still streaming to VRAM: advance the shared slice this frame
                # and ask for another paint; drawing a half-uploaded capture
                # would show junk.
                if upload_end is None:
                    upload_end = time.perf_counter() + SPLAT_UPLOAD_MS / 1000.0
                if upload_left > 0 and time.perf_counter() < upload_end:
                    rec.upload(upload_left, upload_end)
                    upload_left -= rec.last_written
                self.asset_stats["splat_upload"] = round(rec.progress(), 3)
                self.update()
                continue
            if node.get("_prefetch"):           # uploaded ahead of its level switch
                continue
            if self._atlas_takes(node):         # drawn by the global atlas pass below
                continue
            M = node["_model"] if "_model" in node else self._splat_model(node)
            cache = self._splat_sort.get(id(node))
            # Re-sort when the eye moved past the hysteresis gate for THIS node
            # (view_resort_needed), or when another node sharing this payload
            # last wrote the shared order buffer.
            dist = float(np.linalg.norm(np.asarray(node["center"], "f8") - eye_np))
            if slim:
                # the attribute texture is baked from every input below, so any
                # change re-sorts exactly; the hysteresis gate would reuse a
                # stale texture (camera-, model- and size-dependent)
                key = _slim_key(view, mvp, M, eye_np, vw, vh, min_px)
                stale = cache is None or cache[0] is None \
                    or not np.array_equal(cache[0], key)
            else:
                stale = cache is None or view_resort_needed(
                    view, cache[0], dist, SPLAT_SORT_ANGLE_DEG, SPLAT_SORT_POS_FRAC)
            stale = stale or getattr(rec, "_last_owner", None) != id(node)
            if stale:
                t0 = _t.perf_counter()
                ordr = None
                if self._gpu_sorter is not None:          # device-only (M4/M6)
                    params = splat_cull_params(
                        rec, mvp, M, view, (focal, focal), (vw, vh),
                        max_radius, min_px=min_px, cam_pos=eye,
                        attr=rec.ensure_attr())
                    self._gpu_sorter.sort_into(
                        payload["n"], rec.tex_core, rec.w_core, M, view,
                        rec.buf_order, params, indirect=rec.buf_cmd)
                    rec._attr_valid = "attr" in params
                    sorted_recs.append((rec, M))
                else:                                     # CPU bucket sorter
                    keep = visible_mask(
                        payload["center"], payload["alpha"], payload["scale"],
                        M, view, mvp, (focal, focal), (vw, vh),
                        alpha_cut=SPLAT_ALPHA_CUT, near=SPLAT_NEAR,
                        max_radius=max_radius, min_px=min_px,
                        margin=SPLAT_MARGIN,
                        pad_px=float(focal) * math.tan(math.radians(SPLAT_SORT_PAD_DEG)))
                    ordr = sort_order(sort_depths(payload["center"], M, view),
                                      keep)
                    rec.update_order(ordr)
                    rec._last_order = ordr
                    rec.set_draw_count(kept_count(ordr))
                    sorted_recs.append((rec, M))
                self._splat_sort[id(node)] = (
                    key if slim else np.array(view, "f8"), ordr)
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
                     max_radius=max_radius, attr=slim,
                     fade=node.get("_fade", 1.0), tone=tone_vec(node))
            _draw_ms += (_t.perf_counter() - t1) * 1000.0
            drawn += 1
        if _prof:
            from mindmap.render.splatprof import record_paint
            record_paint(self, sorted_recs, view, focal, max_radius)
        with span(self, _prof, "prof_atlasdraw_ms"):
            drawn += self._atlas_draw_bundles(nodes, vis, mvp, view, eye,
                                              vw, vh, focal, max_radius, min_px)
        # rolling averages surfaced through --perf (viewport_postfx collects
        # asset_stats into the perf row; keys match bench_splat_sort.py)
        st = self.asset_stats
        st["splat_sort_ms"] = round(_ema(st.get("splat_sort_ms"), _sort_ms), 2)
        st["splat_draw_ms"] = round(_ema(st.get("splat_draw_ms"), _draw_ms), 2)
        st["splat_drawn"] = drawn
        st["splat_min_px"] = round(min_px, 2)
        # F4: adaptive detail steers the gate toward the mode's budget. Survivor
        # counts live GPU-side now; only the adaptive modes read them back, and
        # only every SPLAT_KEPT_EVERY sorted paints, so fixed modes never stall.
        from mindmap.app.viewport_splat_lod import SPLAT_DETAIL_ADAPTIVE
        if sorted_recs and self.splat_detail_mode in SPLAT_DETAIL_ADAPTIVE:
            self._splat_kept_tick += 1
            if self._splat_kept_tick % SPLAT_KEPT_EVERY == 0:
                kept_total = sum(self._splat_kept_read(r) for r, _m in sorted_recs)
                st["splat_kept"] = kept_total
                if self._splat_lod_step(kept_total):
                    self._splat_sort_invalidate()
        # prune sort caches of nodes that no longer exist
        live = {id(n) for n in self.asset_nodes} | {id(n) for n in nodes}
        for k in [k for k in self._splat_sort if k not in live]:
            del self._splat_sort[k]

    @staticmethod
    def _splat_kept_read(rec) -> int:
        """Survivor count the last GPU sort wrote into the record's draw
        command (instanceCount, offset 4)."""
        return int(np.frombuffer(rec.buf_cmd.read(size=4, offset=4), "u4")[0])
