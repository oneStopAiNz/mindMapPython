"""Bundle record upload streaming (split out of viewport_splat_bundle.py by
the module-size rule). SplatUploadMixin is composed into the Viewport next to
SplatBundleMixin and owns the two paint-pass streaming passes:

* ``_bundle_warm_drawn`` — stream every block's DRAWN record before its block
  is ever on screen. Stage A places all coarse records, but the paint path
  used to touch only VISIBLE blocks' records, so the first tilt into fresh
  sky found never-uploaded chunks: the block was visible, its record was not
  ready, the draw pass skipped it — chunks "disappearing and reappearing"
  while tilting in walk mode (measured pop-frames: 3 visible blocks stuck
  uploading, splat_drawn < lod_visible_blocks). The coarse set is small
  (~90 MB on the heavy bundle), so it is pinned warm instead, throttled by
  its own allocation cap plus the shared upload byte/time budget.

* ``_splat_priority_uploads`` — drain that budget by LOD priority so the
  chunk dead ahead finishes before the screen-edge ones.
"""

from __future__ import annotations

import time

#: drawn records the warm pass may (re)allocate per paint — the whole coarse
#: Stage A set of the heavy bundle is ~90 MB, so this is ~30 paints of lead
#: time before a first tilt can find every chunk already uploaded
WARM_PER_PAINT = 8


class SplatUploadMixin:
    """Needs: _splat_bundles, _splat_payloads, _splat_gpu, asset_stats,
    update() (the composed Viewport)."""

    def _bundle_warm_drawn(self, frame, upload_left, upload_end):
        """Upload every block's drawn record even before the block is on
        screen (see module doc). Returns (upload_left, upload_end, streaming)
        — ``streaming`` True while some warmed record still needs a paint.

        Atlas draw mode (P1): bundle chunks exist only in the atlas, and the
        mirror pass warms them there — this per-record pass would only re-add
        the copy we are trying not to have, so it does nothing for bundles."""
        from mindmap.app.viewport_splats import SPLAT_UPLOAD_MS
        if self._atlas_mode() == "draw":
            return upload_left, upload_end, False
        allocs = WARM_PER_PAINT
        streaming = False
        for st in self._splat_bundles.values():
            if st.summary is None:
                continue
            for b in range(st.blocks.n):
                payload = st.chunks.get((b, int(st.drawn[b])))
                if payload is None:
                    continue
                sha = payload["sha"]
                e = self._splat_gpu.entries.get(sha)
                if (e is not None and e["resident"] and e["rec"] is not None
                        and e["rec"].ready):
                    continue
                if allocs <= 0 or upload_left <= 0:
                    return upload_left, upload_end, True
                allocs -= 1
                rec = self._splat_gpu.touch(sha, payload, frame)
                if rec is None:
                    continue
                if not rec.ready:
                    streaming = True
                    if upload_end is None:
                        upload_end = time.perf_counter() + SPLAT_UPLOAD_MS / 1000.0
                    if upload_left > 0 and time.perf_counter() < upload_end:
                        rec.upload(upload_left, upload_end)
                        upload_left -= rec.last_written
        return upload_left, upload_end, streaming

    def _splat_priority_uploads(self, nodes, order_i, frame, upload_left,
                                upload_end):
        """Feed the shared per-frame upload budget to bundle records that are
        still streaming, ranked by LOD priority (``_lod_prio``: what fills the
        CENTRE of the view first) instead of the painter's far-to-near order.
        Without this, a freshly decoded chunk dead ahead waits behind every
        farther or screen-edge block the draw loop happens to reach first."""
        from mindmap.app.viewport_splats import SPLAT_UPLOAD_MS
        atlas_only = self._atlas_mode() == "draw"
        idx = [i for i in order_i
               if nodes[i].get("_bundle") and nodes[i].get("_lod_prio")
               and not atlas_only]
        for i in sorted(idx, key=lambda k: -nodes[k]["_lod_prio"]):
            node = nodes[i]
            payload = self._splat_payloads.get(node["sha"])
            if payload is None:
                continue
            rec = self._splat_gpu.touch(node["sha"], payload, frame)
            if rec is None or rec.ready:
                continue
            if upload_end is None:
                upload_end = time.perf_counter() + SPLAT_UPLOAD_MS / 1000.0
            if upload_left > 0 and time.perf_counter() < upload_end:
                rec.upload(upload_left, upload_end)
                upload_left -= rec.last_written
            self.asset_stats["splat_upload"] = round(rec.progress(), 3)
            self.update()
        return upload_left, upload_end
