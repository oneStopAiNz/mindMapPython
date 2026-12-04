"""GLB asset subsystem of the viewport (Phase 12 / decisions D20-D23).

Manifest handling, incremental payload pumping, derived ground seating,
legacy-lift healing, VRAM-budgeted GPU caching and the culled asset draw pass.
Composed into Viewport (mindmap.app.viewport) — attributes are documented
there; keeping the subsystem here respects the 500-line module limit.
"""

from __future__ import annotations

from pathlib import Path

import moderngl
import numpy as np

from mindmap.assets.culler import aabb_visible, bounds_from_parts, frustum_planes
from mindmap.assets.glb import AssetError, load_payload
from mindmap.assets.manifest import normalize as normalize_assets
from mindmap.render.matrix import mb, trs


class AssetMixin:
    """Viewport asset pipeline; needs self.asset_* attrs + self.p_tex/_asset_gpu."""

    # ------------------------------------------------------------------ GLB assets
    def set_assets(self, entries):
        """Replace the asset manifest (normalized); queues payload loads."""
        import copy
        self.asset_manifest = normalize_assets(entries)
        self.asset_nodes = []
        self._asset_queue = []
        self.asset_stats["healed"] = []
        seen_files = set()
        for e in self.asset_manifest:
            node = dict(e)
            node["transform"] = copy.deepcopy(e["transform"])  # pump lifts seat y;
            node["state"] = "pending"                          # keep manifest pristine
            node["sha"] = None
            node["center"] = None
            node["half"] = None
            self.asset_nodes.append(node)
            if e["file"] not in seen_files:
                seen_files.add(e["file"])
                self._asset_queue.append(e["file"])
        self.asset_stats["pending"] = len(self._asset_queue)
        self.update()
        return len(self.asset_nodes)

    def asset_report(self):
        ready = sum(1 for x in self.asset_nodes if x["state"] == "ready")
        err = len(self.asset_stats["quarantined"])
        return {"nodes": len(self.asset_nodes), "ready": ready,
                "pending": self.asset_stats["pending"], "quarantined": err}

    def add_asset_paths(self, files, origin=None, spacing=160.0, scale=100.0):
        """User-facing import (ADD GLB button / drag-drop). Returns node count.

        Placed in a row starting at the insertion marker (x,z), seated on the
        ground by the loader pump; manifest-friendly absolute paths."""
        ox, oz = origin if origin is not None else (self.axis_marker[0], self.axis_marker[1])
        base = list(self.asset_manifest)
        new = []
        for i, f in enumerate(files):
            new.append({
                "file": str(f).replace("\\", "/"),
                "name": Path(f).stem,
                "transform": {"position": [float(ox) + i * spacing, 0.0, float(oz)],
                              "rotation": [0.0, 0.0, 0.0], "scale": [scale] * 3},
                "visible": True, "cullable": True,
            })
        return self.set_assets(base + new)

    def _asset_pump(self, budget=2):
        """Drain up to `budget` file loads per frame (keeps UI interactive)."""
        n = 0
        while self._asset_queue and n < budget:
            path = self._asset_queue.pop(0)
            n += 1
            if path in self._asset_files:                    # already parsed
                sha = self._asset_files[path]
                for node in self.asset_nodes:
                    if node["file"] == path and node["state"] == "pending":
                        self._asset_mark_ready(node, sha)
                continue
            try:
                payload = load_payload(path)
            except AssetError as e:
                self.asset_stats["quarantined"].append(str(e))
                for node in self.asset_nodes:
                    if node["file"] == path and node["state"] == "pending":
                        node["state"] = "error"
                continue
            sha = payload["sha"]
            self._asset_files[path] = sha
            if sha not in self._asset_payloads:
                payload["seat_min_y"] = min(float(p["bbox_min"][1]) for p in payload["parts"])
                for part in payload["parts"]:
                    gpu_bytes = (part["position"].nbytes + part["normal"].nbytes +
                                 part["uv"].nbytes + part["indices"].nbytes +
                                 (part["texture"]["w"] * part["texture"]["h"] * 4
                                  if part["texture"] else 0))
                    part["gpu_bytes"] = gpu_bytes
                self._asset_payloads[sha] = payload
                self.asset_stats["loaded"] += 1
            for node in self.asset_nodes:
                if node["file"] == path and node["state"] == "pending":
                    self._asset_mark_ready(node, sha)
        self.asset_stats["pending"] = len(self._asset_queue)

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
        payload = self._asset_payloads[sha]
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
        payload = self._asset_payloads.get(node.get("sha"))
        if payload is None:
            return 0.0
        return -float(payload.get("seat_min_y", 0.0)) * node["transform"]["scale"][1]

    def _asset_effective_pos(self, node):
        tr = node["transform"]
        y = tr["position"][1]
        if node["state"] == "ready":         # pre-load nodes draw unlifted
            y += self._asset_seat(node)
        return [tr["position"][0], y, tr["position"][2]]

    def _asset_recompute(self, node):
        """Refresh world AABB (for culling + picking + wireframe) from the
        node's effective transform."""
        payload = self._asset_payloads.get(node.get("sha"))
        if payload is None:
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
                        "transform": {"position": [float(v) for v in tr["position"]],
                                      "rotation": [float(v) for v in tr["rotation"]],
                                      "scale": [float(v) for v in tr["scale"]]},
                        "visible": bool(x["visible"]), "cullable": bool(x["cullable"])})
        return out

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
        self._asset_pump()
        nodes = [x for x in self.asset_nodes if x["state"] == "ready" and x["visible"]]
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
        for node, v in zip(nodes, vis):
            if not v:
                culled += 1
                continue
            payload = self._asset_payloads[node["sha"]]
            M = trs(position=self._asset_effective_pos(node),
                    rotation_euler=node["transform"]["rotation"],
                    scale=node["transform"]["scale"])
            self.p_tex["u_model"].write(mb(M))
            for pi, part in enumerate(payload["parts"]):
                rec = self._asset_gpu.touch(f"{node['sha']}:{pi}", part, self._frame_no)
                if rec is None:
                    continue
                self.p_tex["u_color"].value = tuple(float(c) for c in part["color"][:3])
                if rec["tex"] is not None:
                    self.p_tex["uUseTex"].value = 1
                    rec["tex"].use(0)
                else:
                    self.p_tex["uUseTex"].value = 0
                rec["vao"].render()
                drawn += 1
        self.asset_stats["drawn_parts"] = drawn
        self.asset_stats["culled_nodes"] = culled
