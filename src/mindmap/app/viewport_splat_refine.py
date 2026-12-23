"""Stage B of the SOG LOD bundle (plan phase 3, tasks 2-3).

Every paint, for each placed bundle: the blocks' world boxes are projected, the
LOD oracle (``assets/sog_lod_rings``) picks a level pair per block from the
splat-screen-size ramp, and the blocks that want a change get it:

* a block switches to its wanted level only once that GPU record is READY, so a
  paint never shows a half-uploaded block: until then the level already drawn stays;
* a wanted level that is placed but not yet resident is uploaded through the
  paint pass's shared per-frame upload budget (a prefetch node, not drawn);
* a wanted level not yet decoded is requested on the thread pool, the blocks that
  fill the CENTRE of the view first (``block_priority``; face distance only breaks
  ties), at most REFINE_SUBMIT new decodes per paint and REFINE_INFLIGHT at once.
* a block inside the blend band of its level boundary also wants the NEXT COARSER
  record (cheap, half the splats): it is requested, uploaded and drawn cross-faded
  by distance (``st.blend``), turning every boundary into a gradient instead of a
  popping level jump. Records that failed to decode are never re-requested: they
  would hold the nearest-first submit window open and starve every block behind.

Visibility is the frustum test on each block's PADDED cull box (`block_cull_boxes`:
hard centre bbox + 3 sigma splat reach) — not the robust box the LOD choice uses:
coarse chunks paint far past their p1-p99 centre box, so culling on it popped
whole chunks at the screen edge while their splats were still in frame. (An extra
test on the box CENTRE's depth dropped blocks that were close to the camera with
most of their box on screen: a visible hole in the foreground of the heavy
bundle.)

The CPU payloads are bounded by ``splat_lod_cpu_bytes``: least-recently-wanted
records that are neither drawn, blended nor prefetched are dropped (they decode
again on demand).

``splat_lod_max_level`` (View ▸ Max Splat LOD) caps the finest level the ramp
may use: the selection, blend partner and ring boundaries floor at the capped
level (or the block's finest present one), so chunks transition between the
coarsest fallback and the selected highest LOD only.
"""

from __future__ import annotations

import math
import time

import numpy as np

from mindmap.assets.culler import aabb_visible, frustum_planes
from mindmap.app.viewport_splat_atlas import ATLAS_STALL_FRAMES
from mindmap.app.viewport_splat_bundle import FADE_SECONDS
from mindmap.assets.sog_lod_rings import boundary_radii, fit_ramp_q, level_need
from mindmap.assets.sog_lod_select import box_distance, project_area
from mindmap.assets.splat_order import separating_order
from mindmap.render.splatsort import view_resort_needed
from mindmap.spec_constants import CAMERA

REFINE_INFLIGHT = 6      # concurrent Stage B decodes per bundle
REFINE_SUBMIT = 4        # new Stage B decodes queued per paint
PRUNE_STALL_FRAMES = 60  # paints a partial upload must sit untouched before the
                         # GPU prune releases it (re-entry then resumes, not
                         # restarts from zero — the frustum-flicker hole fix)
# LOD re-fit gates while moving (P5-minimal in viewport_splat_refine):
# re-select levels after turning this far...
SPLAT_FIT_ANGLE = 30.0
# ...or after the mean eye distance changed by this fraction, or when the
# camera settles (one final re-fit). Small drags keep the level mix frozen:
# per-paint refits were the interactive flicker.
SPLAT_FIT_DIST = 0.25
# moving re-fits happen at most every this many seconds (walking trips the
# distance gate every frame; the settle re-fit bypasses the throttle)
SPLAT_FIT_MIN_S = 0.25
# Stability (user report 2026-12-24: flicker while moving + foreground stuck
# coarse): the DRAWN mix re-fits only at the move/settle gates above (a stable
# loaded set); _prefetch_foreground loads the top-priority foreground during
# motion so it is ready to switch in once the view settles.


def block_boxes(st, model):
    """World centres and half-sizes of every block, from its robust box (the
    coarse record's p1-p99 bounds, pivot-shifted), the same box its draw node
    uses. The tree bounds are far looser (leaf boxes hold many more splats than
    their share of any block) and would over-select and over-cull."""
    A, t = model[:3, :3], model[:3, 3]
    c = (st.box_mn + st.box_mx) * 0.5
    h = (st.box_mx - st.box_mn) * 0.5
    return c @ A.T + t, h @ np.abs(A).T


def block_cull_boxes(st, model):
    """World centres/half-sizes of the PADDED cull boxes (record hard bbox +
    3 sigma splat reach, built in ``viewport_splat_bundle._bundle_shift``).
    Frustum visibility must use these, not the robust boxes: on the coarse
    levels most splats paint outside their p1-p99 centre box, so a box-cull
    there popped whole chunks at the screen edge while their content was still
    on screen (probe on the heavy bundle: 78-100 % of an L6 block's splats
    reach past its robust box). LOD choice stays on the robust box so the
    detail selection does not drift."""
    A, t = model[:3, :3], model[:3, 3]
    mn = st.cull_mn if st.cull_mn is not None else st.box_mn
    mx = st.cull_mx if st.cull_mx is not None else st.box_mx
    c = (mn + mx) * 0.5
    h = (mx - mn) * 0.5
    return c @ A.T + t, h @ np.abs(A).T


def block_distances(st, model, eye):
    """World distance from the eye to each block's true (rotated) box, measured
    in the block's own frame. The world AABB from ``block_boxes`` encloses a
    rotated block and reads up to ~25 % closer than the block at tilted poses,
    which moved blocks to finer levels early. The parent scale is uniform, so
    the local distance times the scale is the exact world distance."""
    A, t = model[:3, :3], model[:3, 3]
    s = float(np.linalg.norm(A[:, 0]))
    R = A / s
    eye_local = (np.asarray(eye, "f8") - t) @ R / s
    c = (st.box_mn + st.box_mx) * 0.5
    h = (st.box_mx - st.box_mn) * 0.5
    return s * box_distance(c, h, eye_local)


def block_priority(centers, halves, eye, fwd, fov_deg: float, vh: float):
    """(n,) decode/upload rank for wanted records: what fills the CENTRE of the
    frame first, what only grazes the screen edge or sits behind the eye last.
    Face distance alone misleads here: the blocks whose box surrounds the eye all
    score 0 whether they are in view or not, so at scene open the six in-flight
    decodes filled up with off-screen shells while the chunk ahead stayed coarse.
    Priority = projected screen area x a Gaussian falloff off the view axis
    (behind the eye the angle exceeds the fov and the factor collapses to ~0)."""
    area, _depth, _d = project_area(centers, halves, eye, fwd, fov_deg, vh)
    area = np.minimum(area, vh * vh * 2.0)    # no block covers more than the screen
    rel = np.asarray(centers, "f8") - np.asarray(eye, "f8")
    fwd = np.asarray(fwd, "f8")
    t = rel @ fwd
    lat = np.linalg.norm(rel - t[:, None] * fwd, axis=1)
    ang = np.where(t > 0.0, np.arctan2(lat, np.maximum(t, 1e-9)), np.pi / 2)
    ang = ang / math.radians(fov_deg)          # 0 = dead centre, >= ~0.5 = off view
    center = np.exp(-(3.0 * ang) ** 2)         # behind the eye: half-turn away
    return np.maximum(area, 1.0) * center


def view_forward(view):
    """Unit view direction: ``look_at`` stores the BACK axis in row 2."""
    fwd = -np.asarray(view, "f8")[2, :3]
    n = float(np.linalg.norm(fwd))
    return fwd / n if n > 1e-9 else fwd


def _ready(gpu, sha) -> bool:
    """Per-record residency (the classic path); atlas draw mode answers this
    through ``SplatAtlasMixin.chunk_ready`` instead."""
    e = gpu.entries.get(sha)
    return e is not None and e["rec"] is not None and bool(getattr(e["rec"], "ready", False))


class SplatRefineMixin:
    """Viewport mixin: per-paint LOD selection and Stage B refinement.
    Needs: asset_nodes, _splat_bundles, _splat_payloads, _splat_gpu,
    _bundle_model, _bundle_request, splat_lod_budget, splat_lod_cpu_bytes,
    splat_lod_max_level."""

    def _bundle_refine(self, mvp, view, eye, vh):
        frame = getattr(self, "_frame_no", 0)
        planes = frustum_planes(mvp)
        eye = np.asarray(eye, "f8")
        pending = False
        for parent in self.asset_nodes:
            if parent.get("kind") != "splat" or not parent.get("visible", True):
                continue
            st = self._splat_bundles.get(parent.get("file"))
            if st is None or not st.complete():
                continue
            model = np.asarray(self._bundle_model(parent, st), "f8")
            centers, halves = block_boxes(st, model)
            vis = aabb_visible(*block_cull_boxes(st, model), planes)
            dist = block_distances(st, model, eye)         # ranking: nearest face of the true box
            st.visible = vis
            scale = float(np.linalg.norm(model[:3, :3][:, 0]))
            focal = (float(vh) * 0.5) / math.tan(math.radians(CAMERA.fov) * 0.5)
            st.prio = block_priority(centers, halves, eye, view_forward(view),
                                     CAMERA.fov, vh)
            r_ref = st.r_ref if st.r_ref is not None else np.ones(st.blocks.n)
            cap = self.splat_lod_max_level      # View ▸ Max Splat LOD (None = open)
            # Behind-camera LOD penalty (supersplat-viewer lodBehindPenalty):
            # blocks whose centre is behind the view plane count farther for
            # SELECTION only, so detail the viewer is not looking at coarsens
            # and the drawn-splat count falls. Culling stays on the padded boxes
            # (the edge-pop fix must not move); ranking keeps the true distance.
            pen = getattr(self, "splat_lod_behind_penalty", None)
            if pen is None:
                from mindmap.config import splat_lod_behind_penalty
                pen = self.splat_lod_behind_penalty = splat_lod_behind_penalty()
            if pen > 1.0:
                # Only penalize blocks OUT of view: a visible foreground block
                # whose centre falls behind the eye plane (large peripheral
                # chunks) must NOT coarsen ("foreground stuck low", 2026-12-24).
                # Behind-and-hidden blocks load coarse, refine when looked at.
                behind = ((centers - eye) @ view_forward(view) < 0.0) & ~vis
                sel_dist = np.where(behind, dist * pen, dist)
            else:
                sel_dist = dist
            # Adaptive budget governor (View ▸ Splat detail adaptive modes):
            # _splat_budget_scale steers the effective ramp budget toward the
            # mode's survivor target so a bundle scene holds its frame rate.
            budget = max(100_000, int(self.splat_lod_budget
                                      * getattr(self, "_splat_budget_scale", 1.0)))
            # P5-minimal (2026-12-18, user flicker report): the ramp re-fits
            # only at LOD_FIT gates, not every paint. While the camera moves,
            # the level mix FREEZES — blocks entering view keep drawing their
            # warmed record, no band partner churn, no mid-drag switches (the
            # interactive flicker was the per-paint refit oscillating). The
            # moment the view settles (or turns past the angle/distance gates)
            # one refit cascades, and the fade/blend machinery smooths it.
            # Mirrors upstream supersplat-viewer's lodUpdateAngle design.
            fit = getattr(st, "fit", None)
            key = (cap, budget, st.counts.shape[1], model.tobytes())
            dref = float(np.mean(dist[vis])) if np.any(vis) else 1.0
            now = time.perf_counter()
            moved = view_resort_needed(view, fit["view"] if fit else None,
                                       dref, SPLAT_FIT_ANGLE, SPLAT_FIT_DIST) \
                if fit is not None else True
            stopped = (fit is not None and not moved
                       and fit.get("moved_last", False))
            # P5-minimal freeze: the DRAWN mix re-fits at the move/settle gates
            # (small drags keep the loaded set stable -> no mid-drag flicker).
            # The governor budget enters via `key`; the 0.25 s throttle bounds
            # mid-move refits (the earlier unthrottled mid-move bypass flickered).
            due = (fit is None or moved or stopped or fit.get("key") != key)
            throttled = (fit is not None and not stopped
                         and now - fit.get("t", 0.0) < SPLAT_FIT_MIN_S)
            if due and not throttled:
                need = level_need(st.counts, sel_dist, r_ref, scale, focal,
                                  min_level=cap)
                q, lo, hi, s, drawn, st.over_budget = fit_ramp_q(
                    st.counts, need, vis, budget,
                    prev_q=getattr(st, "ramp_q", None), min_level=cap)
                st.fit = {"view": np.array(view, "f8"), "key": key, "q": q,
                          "lo": lo, "hi": hi, "s": s, "drawn": drawn,
                          "moved_last": bool(moved), "t": now}
            else:
                q, lo, hi, s = fit["q"], fit["lo"], fit["hi"], fit["s"]
                drawn = fit["drawn"]
                st.fit["moved_last"] = bool(moved)
            st.ramp_q, st.budget = q, budget
            st.ring_d = (boundary_radii(st.counts, r_ref, scale, focal, q,
                                        min_level=cap)
                         if st.r_ref is not None else [])
            st.prev = lo
            self._refine_stage_b(st, lo, dist, frame, hi, s)
            # Progressive foreground load while the drawn mix is frozen during
            # motion (bounded top-priority; a full-mix target stalled refinement).
            if moved and not stopped:
                self._prefetch_foreground(st, vis, frame)
            wanted = lo >= 0
            self.asset_stats["lod_selected_splats"] = drawn
            self.asset_stats["lod_ramp_q"] = round(float(q), 2)
            self.asset_stats["lod_ring_width"] = round(
                float(st.ring_d[-1]) if st.ring_d else 0.0, 1)
            self.asset_stats["lod_visible_blocks"] = int(np.count_nonzero(wanted))
            self.asset_stats["lod_refining"] = int(np.count_nonzero(
                wanted & (lo != st.drawn)))
            self.asset_stats["lod_placed"] = len(st.chunks)
            self.asset_stats["lod_inflight"] = len(st.futures)
            self.asset_stats["lod_failed"] = len(st.failed)
            self.asset_stats["lod_prefetch"] = len(st.prefetch)
            self.asset_stats["lod_blending"] = len(st.blend) + len(st.blend_prefetch)
            levels_n = st.blocks.counts.shape[1]
            self.asset_stats["lod_hist"] = np.bincount(
                lo[wanted], minlength=levels_n).tolist()
            self.asset_stats["lod_drawn_hist"] = np.bincount(
                st.drawn[vis], minlength=levels_n).tolist()
            self._bundle_prune_gpu(st, frame)
            pending = (pending or bool(st.futures) or bool(st.prefetch)
                       or bool(st.blend_prefetch)
                       or bool(getattr(st, "fade", {}))
                       or bool(np.any(wanted & (lo != st.drawn))))
        # Paint keep-alive (user report 2026-12-18 "a handful upgrade, then
        # nothing loads and nothing unloads"; A/B proven): the refinement
        # pipeline advances ONLY on paints — decodes are polled, records
        # placed, switches promoted, fades stepped — so ANY pending work must
        # schedule the next frame. The mirror's streaming flag alone misses
        # the state where a ready record simply waits for the next refine
        # pass, and bundles_busy() alone misses the last-mile case where all
        # decodes are done, the record is uploaded and only the promotion is
        # outstanding (measured: frozen 30 s at refining=1, inflight=0,
        # prefetch=1, atlas ready=True). One pending check rules them all.
        if pending:
            self.update()

    def _bundle_prune_gpu(self, st, frame=None):
        """Release bundle records the paint no longer reaches.

        Atlas draw mode (P1): bundle chunks have no per-record copies, so the
        equivalent prune is the atlas's own stall gate — records (partial OR
        complete) not placed for ``ATLAS_STALL_FRAMES`` paints lose their
        slots; this is the atlas's only LRU teeth, so dead fine-level records
        abandoned by a switch actually return their capacity.

        Otherwise: ``_bundle_draw_nodes`` only iterates VISIBLE blocks (drawn +
        blend + prefetch), so a block that scrolled off-screen or changed level
        while its coarse/fine record was still streaming leaves that record
        resident-but-never-again-``upload()``-ed: it sits at a partial progress
        forever. ``splat_uploads_done()`` (and so the ``--screenshot`` readiness
        gate) is cache-wide, so those stranded records keep it False for the
        whole scene. Freeing them is safe — the CPU payload is untouched and a
        re-visible block re-touches and resumes from zero.

        Only NOT-ready records outside the live set are dropped, and only once
        the entry has gone STALE (no ``touch`` for PRUNE_STALL_FRAMES paints).
        A block whose box flickers at the frustum edge used to get its
        in-progress upload released every out-frame, so re-entry restarted it
        from 0 % — the block drew nothing while not-ready (a hole in the middle
        of the view) and "popped" back on completion. Fresh partial uploads now
        ride out the flicker and RESUME; long-dead stranded records still age
        out, so the gate still clears. Returns the number released (surfaced as
        a perf stat)."""
        if frame is None:
            frame = getattr(self, "_frame_no", 0)
        if self._atlas_mode() == "draw":
            atlas = getattr(self, "_atlas", None)
            dropped = atlas.age_out(frame, ATLAS_STALL_FRAMES) if atlas else 0
            if dropped:
                self.asset_stats["lod_gpu_pruned"] = \
                    self.asset_stats.get("lod_gpu_pruned", 0) + dropped
            return dropped
        live = set()
        seen = range(st.blocks.n) if st.visible is None else np.flatnonzero(st.visible)
        for b in seen:
            for key in [(b, int(st.drawn[b])), (b, int(st.prefetch.get(b, -1))),
                        (b, int(st.blend[b][0])) if b in st.blend else None,
                        (b, int(st.blend_prefetch.get(b, -1))),
                        (b, int(st.fade[b][0])) if b in getattr(st, "fade", {}) else None]:
                if key is None:
                    continue
                payload = st.chunks.get(key)
                if payload is not None:
                    live.add(payload["sha"])
        dropped = 0
        for (block, level), payload in st.chunks.items():
            sha = payload["sha"]
            if sha in live:
                continue
            e = self._splat_gpu.entries.get(sha)
            if (e is not None and e["resident"] and e["rec"] is not None
                    and not e["rec"].ready
                    and frame - int(e.get("last_seen", -10 ** 9)) >= PRUNE_STALL_FRAMES):
                if self._splat_gpu.drop(sha):
                    dropped += 1
        if dropped:
            self.asset_stats["lod_gpu_pruned"] = \
                self.asset_stats.get("lod_gpu_pruned", 0) + dropped
        return dropped

    def refine_status(self):
        """(blocks still refining, blocks in view) for the status line, or None
        while no bundle has drawn yet."""
        s = self.asset_stats
        if "lod_visible_blocks" not in s:
            return None
        return s.get("lod_refining", 0), s.get("lod_visible_blocks", 0)

    def _bundle_order(self, nodes, centers, halves, order, eye):
        """Phase 4: re-sequence the bundle draw nodes among the others by their
        separating planes (assets/splat_order), keeping every other node in place."""
        pos = [k for k, i in enumerate(order) if nodes[i].get("_bundle")]
        if len(pos) < 2:
            return order
        idx = order[pos]
        lo = centers[idx] - halves[idx]
        hi = centers[idx] + halves[idx]
        key = (lo.tobytes(), hi.tobytes(), np.asarray(eye, "f8").tobytes())
        cache = getattr(self, "_order_cache", None)
        if cache is None or cache[0] != key:            # the order only changes with the camera or the boxes
            ordb, amb = separating_order(lo, hi, eye)
            cache = self._order_cache = (key, ordb, amb)
        _key, ordb, amb = cache
        out = order.copy()
        out[pos] = idx[ordb]
        self.asset_stats["lod_order_ambiguous"] = amb
        return out

    def _refine_stage_b(self, st, levels, dist, frame, blend_hi=None,
                        blend_s=None):
        todo = []
        st.prefetch = {}
        st.blend = {}
        st.blend_prefetch = {}
        blend_todo = []
        before = st.drawn.copy()
        for b in range(st.blocks.n):
            want = int(levels[b])
            if want < 0:
                continue                       # off screen: keep what is drawn
            key = (b, want)
            st.used[key] = frame
            if key in st.chunks:
                if self.chunk_ready(st.chunks[key]["sha"]):
                    st.drawn[b] = want           # switch when ready (stable fit)
                else:
                    st.prefetch[b] = want
            elif key not in st.failed:         # a permanently failed record must
                todo.append(b)                 # not hold the submit window open
            if blend_s is None or blend_hi is None or float(blend_s[b]) <= 0.0:
                continue
            bkey = (b, int(blend_hi[b]))       # the coarser cross-fade partner
            st.used[bkey] = frame
            if bkey in st.chunks:
                if self.chunk_ready(st.chunks[bkey]["sha"]):
                    st.blend[b] = (int(blend_hi[b]), float(blend_s[b]))
                else:
                    st.blend_prefetch[b] = int(blend_hi[b])
            elif bkey not in st.failed:
                blend_todo.append(b)
        for b in range(st.blocks.n):
            st.used[(b, int(st.drawn[b]))] = frame
        self._fade_start(st, before, frame)
        switched = int(np.count_nonzero(st.drawn != before))
        st.switch_total = getattr(st, "switch_total", 0) + switched
        self.asset_stats["lod_switches"] = switched
        self.asset_stats["lod_switch_total"] = st.switch_total
        prio = getattr(st, "prio", None)

        def rank(b):
            # the chunk the eye is on first; face distance only breaks ties
            p = 0.0 if prio is None else -float(prio[b])
            return (p, float(dist[b]))
        todo.sort(key=rank)
        blend_todo.sort(key=rank)
        queue = [(b, int(levels[b])) for b in todo]
        if getattr(self, "_atlas_tight", False):
            # atlas intake is throttled (viewport_splat_atlas): requesting blend
            # partners the mirror will refuse anyway would starve the blocks
            # ahead that still need their primary refinement decode
            blend_todo = []
        queue += [(b, int(blend_hi[b])) for b in blend_todo]
        for b, lv in queue[:REFINE_SUBMIT]:
            if len(st.futures) >= REFINE_INFLIGHT:
                break
            self._bundle_request(st, b, lv)
        self._bundle_evict(st)

    def _prefetch_foreground(self, st, vis, frame, k=6):
        """During motion, request the fine record for the k highest-priority
        visible blocks (background load), ready to switch in at settle. Bounded:
        a full-mix load target overwhelmed the atlas upload budget (2026-12-24)."""
        prio = getattr(st, "prio", None)
        if prio is None:
            return
        cand = np.flatnonzero(vis)
        if cand.size == 0:
            return
        order = cand[np.argsort(-prio[cand], kind="stable")][:k]
        for b in order:
            b = int(b)
            present = np.flatnonzero(st.counts[b] >= 0)
            if present.size == 0:
                continue
            lv = int(present[0])               # finest present = foreground detail
            key = (b, lv)
            if key in st.chunks or key in st.failed or key in st.futures:
                continue
            if len(st.futures) >= REFINE_INFLIGHT:
                break
            st.used[key] = frame
            self._bundle_request(st, b, lv)

    def _fade_start(self, st, before, frame):
        """Cross-fade bookkeeping for block level switches: a block whose drawn level
        just changed fades from the old record (if it is still on the GPU) to the new
        one over FADE_SECONDS. Expired fades are dropped; live ones keep their old record
        marked as used so the CPU budget does not evict it mid-fade."""
        if not hasattr(st, "fade"):
            st.fade = {}
        now = time.perf_counter()
        for b in np.flatnonzero(st.drawn != before):
            b, old = int(b), int(before[b])
            if old >= 0 and (b, old) in st.chunks and \
                    self.chunk_ready(st.chunks[(b, old)]["sha"]):
                st.fade[b] = (old, now)
        for b, (lv, t0) in list(st.fade.items()):
            if now - t0 >= FADE_SECONDS:
                del st.fade[b]
            else:
                st.used[(b, lv)] = frame
        self.asset_stats["lod_fading"] = len(st.fade)

    def _bundle_evict(self, st):
        total = sum(st.cpu_bytes.values())
        if total <= self.splat_lod_cpu_bytes:
            return
        keep = {(b, int(st.drawn[b])) for b in range(st.blocks.n)}
        keep |= set(st.prefetch.items())
        keep |= {(b, lv) for b, (lv, _w) in st.blend.items()}
        keep |= set(st.blend_prefetch.items())
        keep |= {(b, lv) for b, (lv, _t0) in getattr(st, "fade", {}).items()}
        victims = sorted((k for k in st.chunks if k not in keep),
                         key=lambda k: st.used.get(k, -1))
        for key in victims:
            if total <= self.splat_lod_cpu_bytes:
                break
            payload = st.chunks.pop(key)
            self._splat_payloads.pop(payload["sha"], None)
            total -= st.cpu_bytes.pop(key)
            st.used.pop(key, None)
