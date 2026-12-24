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
  Decodes the CURRENT mix no longer wants are cancelled each refit
  (``_cancel_superseded``) — an obsolete queued decode holding one of the six
  in-flight slots is how the heavy-scene walk-through starved wanted records
  (stuck:151) while the workers finished chunks nobody asked for.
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
from mindmap.app.splat_residency import (DRAWN_SLACK, RELEASE_PRESSURE,
                                         hold_foreground, settle_drawn)
from mindmap.assets.sog_lod_rings import (boundary_radii, fit_ramp_budget,
                                          level_need, motion_floor, ramp_select,
                                          ramp_total)
from mindmap.assets.splat_order import separating_order
from mindmap.render.splatsort import view_resort_needed
from mindmap.spec_constants import CAMERA

REFINE_INFLIGHT = 16     # concurrent Stage B decodes per bundle (2 x the pool)
REFINE_INFLIGHT_MOVING = 3   # ... while the camera moves: decode threads share the
                         # interpreter with the paint thread, and a full pool
                         # tripled the frame time of an already light view
REFINE_SUBMIT = 8        # new Stage B decodes queued per paint
MAX_FADES = 16           # level switches cross-fading at once: more would ripple
                         # over the view, and with ATLAS_BLEND_CAP partners they
                         # fill the shader's 64-row fade table exactly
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
# moving re-fits happen at most every this many seconds (the settle re-fit
# bypasses the throttle); a 0.6 s trial tracked worse on the flight replay.
SPLAT_FIT_MIN_S = 0.25
# Stability (user report 2026-12-24: flicker while moving + foreground stuck
# coarse): the DRAWN mix re-fits only at the move/settle gates above (a stable
# loaded set); _prefetch_foreground loads the top-priority foreground during
# motion so it is ready to switch in once the view settles.


# Geometry helpers live in app/splat_lod_geom.py (500-line rule); re-exported
# so the diag overlay, ring overlay, tests and sweep harness keep their
# existing `from mindmap.app.viewport_splat_refine import …` paths.
from mindmap.app.splat_lod_geom import (  # noqa: E402,F401
    _ready, block_boxes, block_cull_boxes, block_distances, block_priority,
    view_forward)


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
        limit = self._splat_lod_limit(view, time.perf_counter())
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
                # Only blocks OUT of view: a large visible block whose centre falls
                # behind the eye plane must NOT coarsen ("foreground stuck low").
                behind = ((centers - eye) @ view_forward(view) < 0.0) & ~vis
                # (a frozen fit keeps the penalty after they turn into view: `late`)
                sel_dist = np.where(behind, dist * pen, dist)
            else:
                sel_dist, behind = dist, np.zeros(len(vis), bool)
            limit_b = max(100_000, limit)
            # The ramp re-fits only at the LOD_FIT gates, not every paint (that
            # was the interactive flicker): the level mix FREEZES in between, and
            # one refit follows when the view settles or passes a gate.
            fit = getattr(st, "fit", None)
            budget = fit["budget"] if fit else limit_b
            key = (cap, limit_b, st.counts.shape[1], model.tobytes())
            dref = float(np.mean(dist[vis])) if np.any(vis) else 1.0
            now = time.perf_counter()
            moved = view_resort_needed(view, fit["view"] if fit else None,
                                       dref, SPLAT_FIT_ANGLE, SPLAT_FIT_DIST) \
                if fit is not None else True
            late = vis & fit["behind"] if fit else ~vis & vis
            stopped = (fit is not None and not moved
                       and fit.get("moved_last", False))
            # The limit enters via `key`; SPLAT_FIT_MIN_S bounds mid-move re-fits.
            due = (fit is None or moved or stopped or fit.get("key") != key or late.any()
                   or (ramp_total(st.counts, np.where(vis, fit["lo"], -1), fit["hi"],
                                  np.where(vis, fit["s"], 0.0)) > DRAWN_SLACK * budget
                       and not st.over_budget))
            throttled = (fit is not None and not stopped
                         and now - fit.get("t", 0.0) < SPLAT_FIT_MIN_S)
            if due and not throttled:
                need = level_need(st.counts, sel_dist, r_ref, scale, focal,
                                  min_level=cap)
                # Frame time may thin the far field, never reload the foreground.
                budget = limit_b
                if self.asset_stats.get("lod_moving"):
                    budget = max(budget, min(self._lod_control.ceil, motion_floor(
                        st.counts, need, vis, min_level=cap)))
                # The searched pin slack makes the budget a real ceiling even with
                # the eye inside heavy blocks, where the near pin alone overruns it.
                # A raised budget searches afresh: slack left over from a tighter
                # one kept the foreground coarse for good after a camera move.
                keep = fit is not None and budget <= fit["budget"]
                slack, q, lo, hi, s, drawn, st.over_budget = fit_ramp_budget(
                    st.counts, need, vis, budget, min_level=cap, min_q=0.0,
                    prev_q=st.ramp_q if keep else None,
                    prev_slack=st.pin_slack if keep else 0.0)
                st.pin_slack = slack
                # keep a level for EVERY block at this offset: one that turns
                # into view before the next re-fit then loads at once
                lo, hi, s = ramp_select(st.counts, need, np.ones(len(vis), bool), q,
                                        min_level=cap, pin_slack=slack)
                st.fit = {"view": np.array(view, "f8"), "key": key, "q": q, "budget": budget,
                          "behind": behind, "free": ramp_select(st.counts, need, np.ones(
                              len(vis), bool), 0.0, min_level=cap)[0],
                          "lo": lo, "hi": hi, "s": s, "drawn": drawn,
                          "slack": slack, "moved_last": bool(moved), "t": now}
                late = ~vis & vis
            else:
                q, lo, hi, s = fit["q"], fit["lo"], fit["hi"], fit["s"]
                drawn = fit["drawn"]
                slack = fit.get("slack", 0.0)
                st.fit["moved_last"] = bool(moved)
            lo, s = np.where(vis, lo, -1), np.where(vis, s, 0.0)
            if self.asset_stats.get("lod_moving") and not getattr(self, "_atlas_tight", False):
                lo, s = hold_foreground(st.drawn, lo, s, st.prio, st.fit["free"])
            lo = np.where(late & (st.drawn < lo), st.drawn, lo)
            st.ramp_q, st.budget = q, budget
            st.ring_d = (boundary_radii(st.counts, r_ref, scale, focal, q,
                                        min_level=cap, pin_slack=slack)
                         if st.r_ref is not None else [])
            st.prev = lo
            self._bundle_prune_gpu(st, frame)     # before the resident check below:
            self._refine_stage_b(st, lo, dist, frame, hi, s)    # never free what it kept
            # Progressive foreground load while the drawn mix is frozen during
            # motion (bounded top-priority; a full-mix target stalled refinement).
            if moved and not stopped:
                self._prefetch_foreground(st, vis, frame)
            wanted = lo >= 0
            self.asset_stats["lod_selected_splats"] = drawn
            self.asset_stats["lod_ramp_q"] = round(float(q), 2)
            self.asset_stats["lod_pin_slack"] = round(float(slack), 1)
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
            pending = (pending or bool(st.futures) or bool(st.prefetch)
                       or bool(st.blend_prefetch)
                       or bool(getattr(st, "fade", {}))
                       or bool(np.any(wanted & (lo != st.drawn))))
        # Paint keep-alive: the pipeline advances ONLY on paints, so any pending
        # work (a ready record awaiting promotion too) schedules the next frame.
        if pending:
            self.update()

    def _bundle_prune_gpu(self, st, frame=None):
        """Release bundle records the paint no longer reaches.

        Atlas draw mode (P1): bundle chunks have no per-record copies, so the
        equivalent prune is the atlas's own stall gate: records not placed for
        ``ATLAS_STALL_FRAMES`` paints lose their slots, complete ones only above
        RELEASE_PRESSURE (a block going back to a level then needs no upload).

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
            dropped = atlas.age_out(
                frame, ATLAS_STALL_FRAMES, RELEASE_PRESSURE) if atlas else 0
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
        if len(pos) < 2 or self._atlas_mode() == "draw":
            return order                 # the atlas sorts splats, not blocks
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
        prio = getattr(st, "prio", None)
        rows = range(st.blocks.n) if prio is None else np.argsort(-prio, kind="stable")
        slots = MAX_FADES - len(st.fade)
        for b in rows:
            b = int(b)
            want = int(levels[b])
            if want < 0:
                continue                       # off screen: keep what is drawn
            key = (b, want)
            st.used[key] = frame
            if key in st.chunks:
                if self.chunk_ready(st.chunks[key]["sha"]):
                    if want != st.drawn[b] and slots > 0:
                        st.drawn[b] = want       # switch when ready (stable fit)
                        slots -= 1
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
        if self._atlas_mode() == "draw":
            settle_drawn(self, st, levels, frame, MAX_FADES)
        for b in range(st.blocks.n):
            st.used[(b, int(st.drawn[b]))] = frame
        self._fade_start(st, before, frame)
        switched = int(np.count_nonzero(st.drawn != before))
        st.switch_total = getattr(st, "switch_total", 0) + switched
        self.asset_stats["lod_switches"] = switched
        self.asset_stats["lod_switch_total"] = st.switch_total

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
        most = (REFINE_INFLIGHT_MOVING if self.asset_stats.get("lod_moving")
                else REFINE_INFLIGHT)
        for b, lv in queue[:REFINE_SUBMIT]:
            if len(st.futures) >= most:
                break
            self._bundle_request(st, b, lv)
        self._cancel_superseded(st, levels, blend_hi, blend_s)
        self._bundle_evict(st)

    def _cancel_superseded(self, st, levels, blend_hi, blend_s):
        """Cancel queued decodes the current mix no longer wants (flight-capture
        diagnosis 2026-12-24: a refit re-rolls ~100+ blocks mid-flight while the
        in-flight window (6) and the 4-worker pool keep finishing records nobody
        asked for — every paint, so wanted records STARVED (stuck:151) and the
        mix caught up minutes late: the visible chunk-drop + pop storm).

        ``cancel`` only stops still-queued work; a running decode finishes and
        lands as a normal (evictable) record. Kept: everything the mix wants
        (primary + blend partner), the drawn/coarse fallback of every block,
        and the coarse Stage A set (it is the always-available safety net)."""
        if not st.futures:
            return
        keep = set(st.coarse)
        for b in range(st.blocks.n):
            lv = int(levels[b]) if b < len(levels) else -1
            if lv >= 0:
                keep.add((b, lv))
            d = int(st.drawn[b])
            if d >= 0:
                keep.add((b, d))
        if blend_hi is not None and blend_s is not None:
            for b in np.flatnonzero(np.asarray(blend_s, "f8") > 0.0):
                hv = int(blend_hi[b])
                if hv >= 0:
                    keep.add((int(b), hv))
        for key in [k for k in st.futures if k not in keep]:
            st.futures.pop(key).cancel()

    def _prefetch_foreground(self, st, vis, frame, k=6):
        """During motion, request the wanted record for the k highest-priority
        visible blocks (background load), ready to switch in at settle. Bounded:
        a full-mix load target overwhelmed the atlas upload budget (2026-12-24).
        Wanted = the current fit's level (``st.prev``), NOT the finest present:
        under budget pressure (pin slack) the fit already decided the fine
        record is not wanted, and prefetching it anyway re-loaded exactly the
        heavy chunks the governor had just shed."""
        prio = getattr(st, "prio", None)
        if prio is None:
            return
        cand = np.flatnonzero(vis)
        if cand.size == 0:
            return
        order = cand[np.argsort(-prio[cand], kind="stable")][:k]
        prev = getattr(st, "prev", None)
        for b in order:
            b = int(b)
            present = np.flatnonzero(st.counts[b] >= 0)
            if present.size == 0:
                continue
            lv = -1 if prev is None else int(prev[b])
            if lv < 0:
                lv = int(present[0])           # no fit yet: finest present
            key = (b, lv)
            if key in st.chunks or key in st.failed or key in st.futures:
                continue
            if len(st.futures) >= REFINE_INFLIGHT_MOVING:
                break
            st.used[key] = frame
            self._bundle_request(st, b, lv)

    def _fade_start(self, st, before, frame):
        """Cross-fade bookkeeping for block level switches: a block whose drawn level
        just changed fades from the old record (if it is still on the GPU) to the new
        one over FADE_SECONDS. Expired fades are dropped; live ones keep their old record
        marked as used so the CPU budget does not evict it mid-fade."""
        now = time.perf_counter()
        for b in np.flatnonzero(st.drawn != before):
            if len(st.fade) >= MAX_FADES:
                break                          # an emergency shed: no table room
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
