"""Blender-style selection outline — silhouette MASK pass (stroke in post).

Split out of viewport_paint.py (500-line rule). Replaces the old BoxHelper
yellow AABB wireframe so EVERY selected item is highlighted (this is what
makes Shift-click visible in the viewport) and matches how Blender draws
selections in the viewport:

  1. the selected geometry is rendered SOLID into a 2-channel mask
     (_sel_mask_rt; R = active pick, G = additional shift-picks), un-blended
     and depth-agnostic — internal parts union into one silhouette, nothing
     of the mesh structure leaks through;
  2. the post chain (viewport_postfx._paint_post) samples that mask and
     strokes its dilated outer edge — a uniform screen-space border of
     SEL_STROKE_PX pixels around the object's boundary, active bright
     yellow, additional picks orange.

The first attempt at "like Blender" was an inverted hull (inflate along
normals, front-face cull). It was visually buggy on multi-part GLB assets —
every inner shell and flat card got its own yellow rim — and its world-space
thickness varied wildly with distance and part size. The mask route is both
what Blender actually does and resolution-consistent.

Topics/filler boxes and GLB assets share the pass (unit-cube VAO / per-part
VAOs cached in self._mask_gpu). Link arrows keep their small wire box in
PaintMixin._paint_link_overlay.

GL discipline (D24): mask VAOs are created/released ONLY from the paint path
(context current), keyed "sha:part" (payload geometry is immutable per sha),
uploaded once per selection and pruned when no longer selected. The pass
never changes the global blend FUNCTION — present's copy_framebuffer already
leaves GL_BLEND enabled for the next frame, and an additive func there would
make the whole scene ghostly (Functions.md §13).
"""

from __future__ import annotations

import moderngl
import numpy as np

from mindmap.render.matrix import mb, trs
from mindmap.spec_constants import TOPIC

# stroke colours (added into the scene by FRAG_SEL_OUTLINE)
SEL_ACTIVE = (1.00, 0.92, 0.26)     # active pick — bright yellow
SEL_EXTRA = (0.90, 0.50, 0.06)      # additional shift-picks — orange
SEL_STROKE_PX = 3.0                 # border width in device pixels


class OutlineMixin:
    """Selection silhouette mask; needs self.p_mask/_cube_vao_mask/_sel_mask_*."""

    # ------------------------------------------------------------------ state
    def _resolve_pick(self, sel):
        """(kind, key) pick tuple -> (kind, live obj) or None when the entry
        went stale (topic deleted, cluster removed, node dropped)."""
        if not isinstance(sel, (tuple, list)) or len(sel) != 2:
            return None
        kind, key = sel
        if kind == "topic":
            t = self._topic(key)
            return ("topic", t) if t is not None else None
        if kind == "filler":
            ci, idx = key
            if 0 <= ci < len(self.fillers):
                cubes = self.fillers[ci]["cubes"]
                if 0 <= idx < len(cubes):
                    return ("filler", cubes[idx])
            return None
        if kind == "asset":
            if any(n is key for n in self.asset_nodes):
                return ("asset", key)
            return None
        if kind == "link":
            if any(l is key for l in getattr(self, "links", ())):
                return ("link", key)
            return None
        return None

    def _selection_renderables(self):
        """[(kind, obj, is_active)] — the active _sel plus every live entry of
        nodes_selected, deduplicated by object identity."""
        out, seen = [], set()
        kind, obj = self._sel.get("kind"), self._sel.get("obj")
        if obj is not None:
            out.append((kind, obj, True))
            seen.add(id(obj))
        for sel in list(getattr(self, "nodes_selected", ()) or ()):
            r = self._resolve_pick(sel)
            if r is None or id(r[1]) in seen:
                continue
            seen.add(id(r[1]))
            out.append((r[0], r[1], False))
        return out

    # ------------------------------------------------------------------ pass
    def _paint_selection_mask(self, ctx, w, h, mvp):
        """Render every selected object solid into _sel_mask_rt. Called at the
        end of _paint_frame (scene already in _rt_fbo); the stroke itself is
        added by the post chain. The mask FBO has no depth attachment, so no
        depth work can touch the scene's depth buffer.

        NO blending here, deliberately: present's copy_framebuffer() leaves
        GL_BLEND enabled at the start of the next frame (moderngl quirk the
        app lives with — harmless while the blend FUNCTION stays at its
        default SRC_ALPHA/ONE_MINUS_SRC_ALPHA and shaders write alpha=1).
        Setting an additive blend func for the mask leaked into every scene
        pass afterwards and made the whole viewport ghostly. Slots are
        per-channel bits, so last-writer-wins is fine for overlaps."""
        self._sel_mask_rt.use()
        ctx.disable(moderngl.DEPTH_TEST)
        ctx.disable(moderngl.BLEND)        # deterministic mask writes
        ctx.clear(0.0, 0.0, 0.0, 0.0)
        self.p_mask["u_mvp"].write(mb(mvp))
        ents = self._selection_renderables() if self.select_mode else []
        used = set()
        for kind, obj, active in ents:
            self.p_mask["u_slot"].value = (1.0, 0.0) if active else (0.0, 1.0)
            if kind == "asset":
                self._mask_asset(ctx, obj, used)
            elif kind in ("topic", "filler"):
                self._mask_box(obj)
            # 'link' arrows: small wire box in _paint_link_overlay instead
        ctx.enable(moderngl.DEPTH_TEST)
        self._mask_prune(used)
        # configure the post-pass stroke parameters (textures bound in post)
        self.p_seloutline["uTexel"].value = (1.0 / max(w, 1), 1.0 / max(h, 1))
        self.p_seloutline["uThick"].value = SEL_STROKE_PX
        self.p_seloutline["uActive"].value = SEL_ACTIVE
        self.p_seloutline["uExtra"].value = SEL_EXTRA

    def _mask_box(self, obj):
        """Topic box / filler cube: the shared unit cube with its model rig —
        same trs the lambert pass uses, so the silhouette matches exactly."""
        oy = obj.get("_box_y", TOPIC.box_y_offset)
        model = trs(position=(obj["pos"][0], obj["pos"][1] + oy, obj["pos"][2]),
                    rotation_euler=obj.get("rot", (0, 0, 0)), scale=obj["scale"])
        self.p_mask["u_model"].write(mb(model))
        self._cube_vao_mask.render(moderngl.TRIANGLES)

    def _mask_asset(self, ctx, node, used):
        if node.get("kind") == "splat":
            # splats have no mesh parts: stroke their oriented-world AABB box
            # (slightly loose, honest for a point cloud, zero extra geometry)
            if node.get("center") is None:
                return
            self.p_mask["u_model"].write(mb(trs(
                position=node["center"], scale=[2.0 * v for v in node["half"]])))
            self._cube_vao_mask.render(moderngl.TRIANGLES)
            return
        payload = self._asset_payloads.get(node.get("sha"))
        if payload is None:
            return
        model = trs(position=self._asset_effective_pos(node),
                    rotation_euler=node["transform"]["rotation"],
                    scale=node["transform"]["scale"])
        self.p_mask["u_model"].write(mb(model))
        for pi, part in enumerate(payload["parts"]):
            key = f"{node['sha']}:{pi}"
            rec = self._mask_gpu.get(key)
            if rec is None:
                rec = self._mask_gpu[key] = self._mask_alloc(ctx, part)
            used.add(key)
            if rec["vao"] is not None:
                rec["vao"].render(moderngl.TRIANGLES)

    def _mask_alloc(self, ctx, part):
        """One position+index upload per part while it stays selected (the
        payload CPU arrays survive VRAM eviction, and this cache is bounded
        to the selected asset's parts). The index buffer is NOT optional:
        position is a vertex table — drawing it un-indexed connects
        consecutive vertices into garbage triangles."""
        pos = part["position"]
        if len(pos) == 0 or len(part["indices"]) == 0:
            return {"vao": None, "vbo": None, "ibo": None}
        vbo = ctx.buffer(np.ascontiguousarray(pos, "f4").tobytes())
        ibo = ctx.buffer(part["indices"].tobytes())
        vao = ctx.vertex_array(self.p_mask, [(vbo, "3f", "in_position")],
                               index_buffer=ibo)
        return {"vao": vao, "vbo": vbo, "ibo": ibo}

    def _mask_prune(self, used):
        """Release mask VAOs for parts no longer drawn (deselect/switch)."""
        if used == set(self._mask_gpu.keys()):
            return
        for key in [k for k in self._mask_gpu if k not in used]:
            rec = self._mask_gpu.pop(key)
            for obj in (rec["vao"], rec["vbo"], rec["ibo"]):
                if obj is not None:
                    try:
                        obj.release()
                    except Exception:
                        pass
