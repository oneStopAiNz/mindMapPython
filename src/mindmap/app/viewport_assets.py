"""GLB asset subsystem of the viewport (Phase 12 / decisions D20-D23).

Manifest handling, threaded payload pumping (decode runs on a QThreadPool,
ingest + GPU upload are frame-budgeted), derived ground seating,
legacy-lift healing, VRAM-budgeted GPU caching and the culled asset draw pass.
Composed into Viewport (mindmap.app.viewport) — attributes are documented
there; keeping the subsystem here respects the 500-line module limit.
"""

from __future__ import annotations

import uuid
from pathlib import Path

import moderngl
import numpy as np

from mindmap.assets.culler import aabb_visible, bounds_from_parts, frustum_planes
from mindmap.assets.manifest import normalize as normalize_assets
from mindmap.app.history import record_edit
from mindmap.entities import AssetEntity, tone_vec
from mindmap.io import entity_meta
from mindmap.render.matrix import mb, trs

ASSET_IMPORT_SCALE = 100.0      # entry transform for user imports (GLB & splat);
                                # splats re-fit it once the payload decodes


class AssetMixin:
    """Viewport asset pipeline; needs self.asset_* attrs + self.p_tex/_asset_gpu,
    plus the decode pump from AssetJobMixin (app/viewport_asset_job.py)."""

    # ------------------------------------------------------------------ GLB assets
    def _new_asset_node(self, entry) -> AssetEntity:
        """Build a live asset node from a normalized manifest entry. Text /
        light / colour annotations ride along (normalize() supplied defaults)."""
        import copy
        node = AssetEntity(entry)
        node["transform"] = copy.deepcopy(entry["transform"])  # pump lifts seat y;
        node["state"] = "pending"                              # keep manifest pristine
        node["kind"] = entry.get("kind", "glb")                # "glb" | "splat"
        node["sha"] = None
        node["center"] = None
        node["half"] = None
        # splat import auto-fit bookkeeping (viewport_splats._splat_autofit):
        # survives save/load so a fitted or hand-authored scale is never
        # silently refitted
        node["auto_fitted"] = bool(entry.get("auto_fitted", False))
        node["uid"] = str(entry.get("uid") or "") or str(uuid.uuid4())
        # uid: persisted with the manifest so image attachments (mindmap/
        # images.py) keep resolving to the same asset across save/load
        return node

    def set_assets(self, entries):
        """Replace the asset manifest (normalized); queues payload loads.
        GLB files go to the trimesh pump, splat files to the streaming
        SplatDecoder pump (app/viewport_splats.py)."""
        self.asset_manifest = normalize_assets(entries)
        self.asset_nodes = []
        self._asset_queue = []
        self._splat_queue = []
        for d in self._splat_decoders.values():
            d.close()
        self._splat_decoders = {}
        self._splat_sort_invalidate(discard=True)
        self.asset_stats["healed"] = []
        seen_files = {None: set(), "splat": set()}
        for e in self.asset_manifest:
            node = self._new_asset_node(e)
            self.asset_nodes.append(node)
            bucket = node["kind"] if node["kind"] == "splat" else None
            if e["file"] not in seen_files[bucket]:
                seen_files[bucket].add(e["file"])
                if bucket == "splat":
                    self._splat_enqueue(e["file"])
                else:
                    self._asset_queue.append(e["file"])
        self._asset_pending_sync()
        self.update()
        return len(self.asset_nodes)

    def asset_report(self):
        ready = sum(1 for x in self.asset_nodes if x["state"] == "ready")
        err = len(self.asset_stats["quarantined"])
        in_flight = sum(len(st.futures) + (st.place_fut is not None)
                        for st in self._splat_bundles.values()
                        if not st.complete())          # refinement is not "loading"
        return {"nodes": len(self.asset_nodes), "ready": ready,
                "pending": self.asset_stats["pending"] + in_flight, "quarantined": err}

    def asset_load_rows(self):
        """One row per distinct asset file, for the scene-open overlay
        (app/loading.py). status: "loading" (splat decoder in flight) |
        "queued" | "done" | "failed"; frac is that file's decode share 0..1.
        Still-pending work leads the list, manifest order kept within a status."""
        groups = {}
        for node in self.asset_nodes:
            key = (node.get("kind", "glb"), node["file"])
            g = groups.setdefault(key, {"name": node.get("name") or Path(node["file"]).stem,
                                        "states": set()})
            g["states"].add(node["state"])
        rows = []
        for (kind, file), g in groups.items():
            if "pending" in g["states"]:
                dec = self._splat_decoders.get(file) if kind == "splat" else None
                bundle = self._splat_bundles.get(file) if kind == "splat" else None
                if bundle is not None and bundle.error is None:
                    status, frac = "loading", bundle.progress()   # chunks ready / total
                elif dec is not None:
                    status, frac = "loading", dec.file_fraction
                elif self._asset_jobs.get(file) is not None:
                    # GLB decode in flight on the pool thread: no byte
                    # granularity, so a steady half tells "working" honestly
                    status, frac = "loading", 0.5
                else:
                    status, frac = "queued", 0.0
            elif "error" in g["states"]:
                status, frac = "failed", 1.0
            else:
                status, frac = "done", 1.0
            rows.append({"name": g["name"], "file": file, "kind": kind,
                         "status": status, "frac": frac})
        rank = {"loading": 0, "queued": 1, "failed": 2, "done": 3}
        rows.sort(key=lambda r: rank[r["status"]])
        return rows

    def _asset_pending_sync(self):
        """Progress reporting (loading.py wheel, status line) counts both
        loader queues, in-flight GLB decode jobs and splat decoders."""
        self.asset_stats["pending"] = (len(self._asset_queue)
                                       + len(self._asset_jobs)
                                       + len(self._splat_queue)
                                       + len(self._splat_decoders))

    @record_edit
    def add_asset_paths(self, files, origin=None, spacing=160.0,
                        scale=ASSET_IMPORT_SCALE):
        """User-facing import (ADD GLB button / drag-drop). Returns node count.

        Placed in a row starting at the insertion marker (x,z), seated on the
        ground by the loader pump; manifest-friendly absolute paths. Freshly
        imported SPLATS are additionally auto-scaled once their payload decodes
        (viewport_splats._splat_autofit) — capture units vary ~1000x, so the
        GLB 100.0 default is meaningless until size is known.

        Appends to the live scene instead of rebuilding from the manifest: a
        previously added asset the user moved with the gizmo keeps its current
        transform, and already-ready nodes are neither re-queued nor re-seated.
        (The old full-rebuild path read a stale manifest and silently reverted
        those edits, and re-seating the existing nodes made them jump.)"""
        ox, oz = origin if origin is not None else (self.axis_marker[0], self.axis_marker[1])
        if self.asset_nodes:
            # fold any gizmo edits into the manifest (its only in-memory readers
            # are here and the CLI --assets path, which run before any drag)
            self.asset_manifest = self.nodes_to_manifest()
        queued = set(self._asset_queue)
        for i, f in enumerate(files):
            entry = normalize_assets([{
                "uid": str(uuid.uuid4()),        # fresh placement = unique identity
                "file": str(f).replace("\\", "/"),
                "name": Path(f).stem,
                "transform": {"position": [float(ox) + i * spacing, 0.0, float(oz)],
                              "rotation": [0.0, 0.0, 0.0], "scale": [scale] * 3},
                "visible": True, "cullable": True,
            }])[0]
            node = self._new_asset_node(entry)
            self.asset_nodes.append(node)
            self.asset_manifest.append(entry)
            if node["kind"] == "splat":
                node["_splat_fit"] = True        # fit scale once on first ready
            files_cache = (self._splat_files if node["kind"] == "splat"
                           else self._asset_files)
            if entry["file"] in files_cache:
                # payload already parsed this session (a re-add, or a file the
                # boot scene / --assets preloaded): reuse the cached sha and mark
                # THIS node ready now. Skipping this strands it in "pending" —
                # never queued, never pumped, so the asset never draws (the bug
                # where a freshly added GLB is invisible).
                self._asset_mark_ready(node, files_cache[entry["file"]])
            elif node["kind"] == "splat":
                self._splat_enqueue(entry["file"])
            elif entry["file"] not in queued and entry["file"] not in self._asset_jobs:
                self._asset_queue.append(entry["file"])
                queued.add(entry["file"])
        self._asset_pending_sync()
        self.update()
        return len(self.asset_nodes)

    def _asset_source(self, path):
        """On-disk location for a manifest ``file`` string. Absolute paths and
        cwd-relative ones load as-is; scene.json manifests from the web store
        RELATIVE files (``assets/x.glb`` next to the scene), so fall back to
        the opened scene's folder (viewport.scene_dir) — same contract as the
        HTML exporter (htmlexport/bake._resolve_asset_file) and §6.14 video
        seeking. Returns the first candidate that exists, else the raw path so
        load_payload still raises a meaningful ``not-found``."""
        p = Path(path)
        if p.is_absolute() or p.exists():
            return path
        scene_dir = getattr(self, "scene_dir", "") or ""
        if scene_dir:
            cand = Path(scene_dir) / path
            if cand.exists():
                return str(cand)
        return path

    def _asset_mark_ready(self, node, sha):
        """D22: seating is DERIVED (never stored/stamped) from the payload's
        bbox min-y and the node's CURRENT scale, so live view == reload, and
        scale-dragging keeps the asset grounded automatically.

        D23: legacy healing — files saved by the D20-era build baked the lift
        into transform.position.y in exact multiples of (seat at default scale
        100). If the stored y matches that signature (k x base, k in 1..4),
        strip it: the asset lands grounded, and the next SAVE persists the
        clean authored position, healing the file permanently."""
        node["sha"] = sha
        node["state"] = "ready"
        node.pop("seat_lift", None)          # legacy field, ignore if present
        payload = (self._splat_payloads if node.get("kind") == "splat"
                   else self._asset_payloads).get(sha)
        if node.get("kind") == "splat":
            # splats were never saved by the D20-era builder: no legacy lift
            # to heal — auto-fit the import scale, refresh the oriented AABB,
            # and go.
            self._splat_autofit(node, payload)
            self._asset_recompute(node)
            self.update()
            return
        base_lift = -float(payload.get("seat_min_y", 0.0)) * 100.0
        y = node["transform"]["position"][1]
        if abs(base_lift) > 1e-6:
            for k in (4, 3, 2, 1):
                sig = base_lift * k
                if abs(y - sig) <= max(1e-3, abs(sig) * 1e-6):
                    node["transform"]["position"][1] = y - sig
                    node["legacy_lift_healed"] = k
                    self.asset_stats.setdefault("healed", []).append(
                        (node.get("name"), k))
                    break
        self._asset_recompute(node)

    def _asset_seat(self, node):
        payload = self._payload_of(node)
        if payload is None:
            return 0.0
        return -float(payload.get("seat_min_y", 0.0)) * node["transform"]["scale"][1]

    def _payload_of(self, node):
        """The parsed payload behind a node — from the splat or GLB cache."""
        if node.get("kind") == "splat":
            return self._splat_payloads.get(node.get("sha"))
        return self._asset_payloads.get(node.get("sha"))

    def _asset_effective_pos(self, node):
        tr = node["transform"]
        y = tr["position"][1]
        if node["state"] == "ready":         # pre-load nodes draw unlifted
            y += self._asset_seat(node)
        return [tr["position"][0], y, tr["position"][2]]

    def _asset_recompute(self, node):
        """Refresh world AABB (for culling + picking + wireframe) from the
        node's effective transform."""
        payload = self._payload_of(node)
        if payload is None:
            return
        if payload.get("kind") == "splat":
            self._splat_recompute(node, payload)
            return
        T = trs(position=self._asset_effective_pos(node),
                rotation_euler=node["transform"]["rotation"],
                scale=node["transform"]["scale"])
        c, h = bounds_from_parts(payload["parts"], T)
        node["center"] = c
        node["half"] = h

    def nodes_to_manifest(self):
        out = []
        for x in self.asset_nodes:
            tr = x["transform"]
            out.append({"file": x["file"], "name": x["name"],
                    # stable identity for image attachments (additive; web ignores)
                    "uid": str(x.get("uid") or ""),
                        # "glb" | "splat" — additive schema (splat plan D-a)
                        "kind": x.get("kind", "glb"),
                        # import auto-fit already applied / scale authored
                        "auto_fitted": bool(x.get("auto_fitted", False)),
                        "transform": {"position": [float(v) for v in tr["position"]],
                                      "rotation": [float(v) for v in tr["rotation"]],
                                      "scale": [float(v) for v in tr["scale"]]},
                        "visible": bool(x["visible"]), "cullable": bool(x["cullable"]),
                        # Ctrl+K selection lock (§6.23) — rides the manifest like
                        # visible, so locked survives save/load round-trips
                        "locked": bool(x.get("locked", False)),
                        # Phase 13: text + light + colour ride along (web ignores
                        # the whole assets list, so this stays additive-only)
                        "message": x.get("message", ""),
                        "has_light": bool(x.get("has_light", False)),
                        "light_off": bool(x.get("light_off", False)),
                        "brightness": float(x.get("brightness", 1.0)),
                        "gamma": float(x.get("gamma", 1.0)),
                        "contrast": float(x.get("contrast", 1.0)),
                        "saturation": float(x.get("saturation", 1.0)),
                        "text_size": float(x.get("text_size", 1.0)),
                        "text_offset": [float(v) for v in (x.get("text_offset") or (0.0, 0.0, 0.0))],
                        "text_rotation": [float(v) for v in (x.get("text_rotation") or (0.0, 0.0, 0.0))],
                        "color": [float(v) for v in x.get("color", (1.0, 1.0, 1.0))],
                        "overrides": dict(x.get("overrides") or {}),
                        # 'o' sub-scene link (additive, web ignores assets)
                        "subscene": str(x.get("subscene") or ""),
                        # knowledge fields (io/entity_meta; additive, web ignores)
                        "notes": entity_meta.read_notes(x),
                        "tags": entity_meta.read_tags(x),
                        "documents": entity_meta.read_documents(x)})
        return out

    # ------------------------------------------------- Phase 13 text / light / tint
    @record_edit
    def annotate_asset(self, node, *, message=None, has_light=None, light=None,
                       color=None, brightness=None, text_size=None, text_offset=None,
                       text_rotation=None):
        """Apply the import-dialog / popup edits to one asset entity. Only the
        supplied keys change, so callers pass what the dialog collected. Light /
        text colour edits are expressed through ``color`` (base) + the caller's
        own overrides via set_color. ``text_size`` / ``text_offset`` / ``text_rotation``
        are the T-popup label transform (baked absolute), shared with topics through
        ``SceneEntity``."""
        ent = AssetEntity.of(node)
        if message is not None:
            ent.set_message(message)
        if has_light is not None:
            ent["has_light"] = bool(has_light)
            ent["light_off"] = False if has_light else ent.get("light_off", False)
        if light is not None:
            ent.set_light(light)
        if color is not None:
            ent.set_color("box", color)
        if brightness is not None:
            ent.set_brightness(brightness)
        if text_size is not None:
            ent.set_text_size(text_size)
        if text_offset is not None:
            ent.set_text_offset(text_offset)
        if text_rotation is not None:
            ent.set_text_rotation(text_rotation)
        self.asset_manifest = self.nodes_to_manifest()
        self.update()
        return ent

    def _asset_effective_tint(self, node) -> tuple:
        return AssetEntity.of(node).part_tint()

    def _asset_alloc(self, key, part):
        ctx = self.ctx
        vbo = ctx.buffer(part["position"].tobytes())
        nbo = ctx.buffer(part["normal"].tobytes())
        ubo = ctx.buffer(part["uv"].tobytes())
        ibo = ctx.buffer(part["indices"].tobytes())
        vao = ctx.vertex_array(self.p_tex, [
            (vbo, "3f", "in_position"), (nbo, "3f", "in_normal"),
            (ubo, "2f", "in_uv")], index_buffer=ibo)
        tex = None
        if part["texture"] is not None:
            t = part["texture"]
            tex = ctx.texture((t["w"], t["h"]), 4, t["rgba"].tobytes())
            tex.build_mipmaps()
            tex.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR)
        return {"vao": vao, "tex": tex, "count": len(part["indices"])}, part["gpu_bytes"]

    def _asset_free(self, rec):
        rec["vao"].release()
        if rec["tex"] is not None:
            rec["tex"].release()

    def _paint_assets(self, mvp, eye):
        import time as _t
        self._asset_pump()
        nodes = [x for x in self.asset_nodes if x["state"] == "ready"
                 and x["visible"] and x.get("kind", "glb") != "splat"]
        self._frame_no += 1
        if not nodes:
            self.asset_stats["drawn_parts"] = 0
            self.asset_stats["culled_nodes"] = 0
            return
        centers = np.array([n["center"] for n in nodes])
        halves = np.array([n["half"] for n in nodes])
        cullable = np.array([n["cullable"] for n in nodes])
        planes = frustum_planes(mvp)
        vis = aabb_visible(centers, halves, planes) | ~cullable
        self.p_tex["u_mvp"].write(mb(mvp))
        self.p_tex["u_camera_pos"].value = tuple(float(v) for v in eye)
        for prog in (self.p_tex,):
            prog["uPlCount"].value = self._pl_count
            prog["uPlPos"].value = self._pl_pos
            prog["uPlCol"].value = self._pl_col
        drawn = culled = 0
        # GPU churn: first-draw uploads (VB/IB/textures+mipmaps) also stay
        # inside the frame budget — a scene of fresh 12 MB GLBs would else pay
        # every upload in the one frame they first appear. Grab frames upload
        # everything at once (a capture must not show half a model).
        deadline = self._asset_upload_deadline()
        skipped_any = False
        for node, v in zip(nodes, vis):
            if not v:
                culled += 1
                continue
            payload = self._asset_payloads[node["sha"]]
            M = trs(position=self._asset_effective_pos(node),
                    rotation_euler=node["transform"]["rotation"],
                    scale=node["transform"]["scale"])
            self.p_tex["u_model"].write(mb(M))
            tint = self._asset_effective_tint(node)     # Box colour x brightness
            self.p_tex["u_tone"].value = tone_vec(node)  # yzw = gamma/contrast/sat
            for pi, part in enumerate(payload["parts"]):
                rec = self._asset_gpu.touch(f"{node['sha']}:{pi}", part,
                                           self._frame_no,
                                           allow=lambda: _t.perf_counter() < deadline)
                if rec is None:
                    skipped_any = True
                    continue
                pc = part["color"]
                self.p_tex["u_color"].value = tuple(
                    float(pc[i]) * tint[i] for i in range(3))
                if rec["tex"] is not None:
                    self.p_tex["uUseTex"].value = 1
                    rec["tex"].use(0)
                else:
                    self.p_tex["uUseTex"].value = 0
                rec["vao"].render()
                drawn += 1
        self.asset_stats["drawn_parts"] = drawn
        self.asset_stats["culled_nodes"] = culled
        if skipped_any:
            self.update()        # keep painting so the budgeted uploads finish
