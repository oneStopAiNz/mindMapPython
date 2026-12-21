"""Threaded GLB decode pump (split from app/viewport_assets.py, 2026-12-22).

Decoding a 10-13 MB glTF costs ~0.1 s, and the FIRST decode of a session also
pays `import trimesh` (~1.6 s). When that ran inline in paintGL, opening a
GLB-heavy scene (monkeyPaw.json) froze the UI ~2 s while the progress wheel
starved. load_payload() is pure numpy/trimesh/PIL — no GL, no widget state —
so it runs on a QThreadPool worker; the GUI thread only *starts* jobs and
*ingests* finished ones, frame-budgeted, inside _asset_pump().

Mixed into Viewport (mindmap.app.viewport) next to AssetMixin — needs the
self._asset_* state, _asset_source, _asset_mark_ready, _asset_pending_sync.
"""

from __future__ import annotations

import time as _t

from PySide6.QtCore import QRunnable

from mindmap.assets.glb import AssetError


class _GlbJob(QRunnable):
    """One background load_payload(). QRunnable.run executes in the pool
    thread; the GUI thread polls .done and then reads .payload/.error.
    Lifetime: the pump keeps a Python reference until the worker finished
    (setAutoDelete(False)), including re-issued "orphan" paths."""

    def __init__(self, path):
        super().__init__()
        self.setAutoDelete(False)
        self.path = path
        self.src = path
        self.done = False          # set last; GIL-atomic flag read by the pump
        self.payload = None
        self.error = None

    def run(self):                 # runs in the pool thread
        try:
            self.payload = _load_payload_sync(self.path)
        except AssetError as e:
            self.error = e
        except Exception as e:     # the worker must never die noisily
            self.error = AssetError(self.path, "parse", str(e)[:200])
        self.done = True


def _load_payload_sync(path):
    """Indirection so tests can monkeypatch the decode step."""
    from mindmap.assets.glb import load_payload
    return load_payload(path)


class AssetJobMixin:
    """Frame-budgeted start/ingest cycle for the GLB decode jobs."""

    def _asset_pump(self, budget=2):
        """Advance the GLB decode pump. Called from paintGL with the default
        budget: starts up to `budget` background decode jobs and ingests the
        finished ones — a frame never decodes inline.

        An explicit budget > 2 keeps the LEGACY synchronous contract used by
        export/CI callers (_paint_assets passes none): every queued file gets
        a job, the pool is drained with waitForDone, and all results are
        ingested before returning."""
        wait = budget > 2
        self._asset_orphans = [j for j in self._asset_orphans if not j.done]
        started = 0
        limit = 1 << 30 if wait else int(budget)
        while self._asset_queue and started < limit:
            path = self._asset_queue.pop(0)
            if path in self._asset_files:                    # already parsed
                sha = self._asset_files[path]
                for node in self.asset_nodes:
                    if node["file"] == path and node["state"] == "pending":
                        self._asset_mark_ready(node, sha)
                continue
            src = self._asset_source(path)
            job = self._asset_jobs.get(path)
            if job is not None and job.src != src:
                # scene_dir re-resolved the same manifest path: orphan the old
                # job (kept referenced until its thread finishes)
                self._asset_orphans.append(job)
                del self._asset_jobs[path]
                job = None
            if job is None:
                job = _GlbJob(src)
                job.src = src
                self._asset_jobs[path] = job
                self._asset_pool.start(job)
            started += 1
        if wait and self._asset_jobs:
            self._asset_pool.waitForDone()
        self._asset_ingest()
        self._asset_pending_sync()

    def _asset_ingest(self):
        """Fold finished worker results into the caches (GUI thread only:
        nodes flip to ready, _asset_mark_ready heals legacy lifts)."""
        for path in list(self._asset_jobs):
            job = self._asset_jobs[path]
            if not job.done:
                continue
            del self._asset_jobs[path]
            if job.error is not None:
                self.asset_stats["quarantined"].append(str(job.error))
                for node in self.asset_nodes:
                    if node["file"] == path and node["state"] == "pending":
                        node["state"] = "error"
                self.update()
                continue
            payload = job.payload
            sha = payload["sha"]
            self._asset_files[path] = sha
            if sha not in self._asset_payloads:
                payload["seat_min_y"] = min(
                    float(p["bbox_min"][1]) for p in payload["parts"])
                for part in payload["parts"]:
                    part["gpu_bytes"] = (
                        part["position"].nbytes + part["normal"].nbytes +
                        part["uv"].nbytes + part["indices"].nbytes +
                        (part["texture"]["w"] * part["texture"]["h"] * 4
                         if part["texture"] else 0))
                self._asset_payloads[sha] = payload
                self.asset_stats["loaded"] += 1
            for node in self.asset_nodes:
                if node["file"] == path and node["state"] == "pending":
                    self._asset_mark_ready(node, sha)
            self.update()

    def _asset_upload_deadline(self):
        """Per-frame wall-clock budget for first-draw GPU uploads (see
        AssetMixin._paint_assets); inf on grab frames so a capture never
        shows a half-uploaded model."""
        if getattr(self, "_text_build_all", False):
            return float("inf")
        return _t.perf_counter() + GLB_UPLOAD_BUDGET_MS / 1000.0


GLB_UPLOAD_BUDGET_MS = 50.0     # max first-draw GPU upload time per paintGL
                                # (the rest streams in over the next frames)
