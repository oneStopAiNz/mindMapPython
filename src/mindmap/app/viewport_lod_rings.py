"""LOD ring overlay, toggled with * (keymap action toggle_lod_rings).

Shows the rings the level choice uses (assets/sog_lod_rings). One wire sphere
around the eye per ring boundary: sphere k has radius k * ring width, so the
space between spheres k-1 and k is ring k-1 and is drawn at LOD level k-1
(the distance term; the density term can keep a block coarser than its ring,
and the last half of each ring cross-fades toward the next level). Each
visible bundle block is boxed in the colour of the primary level it is wanted
at. Colours run from level 0 (finest) to the coarsest level in use — a View ▸
Max Splat LOD cap blanks the rings for the levels finer than the cap, so the
overlay starts at the cap's outermost boundary. Off by default.
"""

from __future__ import annotations

import numpy as np

import moderngl

from mindmap.app.viewport_diag import _FRAG, _VERT, box_vertices
from mindmap.app.viewport_splat_refine import block_boxes
from mindmap.render.matrix import mb

LEVEL_COLORS = np.array([
    (0.20, 0.85, 1.00),     # L0 finest: cyan
    (0.10, 1.00, 0.30),     # L1: green
    (0.90, 1.00, 0.10),     # L2: yellow
    (1.00, 0.60, 0.05),     # L3: orange
    (1.00, 0.25, 0.25),     # L4: red
    (1.00, 0.20, 0.90),     # L5: magenta
    (0.55, 0.30, 1.00),     # L6 coarsest: violet
], "f4")
SPHERE_SEGMENTS = 96


def sphere_vertices(center, radius, segments: int = SPHERE_SEGMENTS) -> np.ndarray:
    """(n, 3) f4 line-list vertices of three great circles of a sphere."""
    t = np.linspace(0.0, 2.0 * np.pi, segments + 1)
    c, s, z = np.cos(t), np.sin(t), np.zeros_like(t)
    center = np.asarray(center, "f8")
    out = []
    for circle in (np.stack([c, s, z], 1), np.stack([c, z, s], 1), np.stack([z, c, s], 1)):
        p = center + radius * circle
        out.append(np.stack([p[:-1], p[1:]], 1).reshape(-1, 3))
    return np.concatenate(out).astype("f4")


class LodRingsMixin:
    """State: ``lod_rings_on`` (bool). Needs the bundle state of SplatBundleMixin
    and SplatRefineMixin (``_splat_bundles``, ``asset_nodes``, ``_bundle_model``)."""

    lod_rings_on = False

    def toggle_lod_rings(self) -> bool:
        self.lod_rings_on = not self.lod_rings_on
        self.update()
        return self.lod_rings_on

    def _paint_lod_rings(self, mvp, eye):
        if not self.lod_rings_on or not getattr(self, "_splat_bundles", None):
            return
        eye = np.asarray(eye, "f8")
        line_v, line_c = [], []
        for parent in self.asset_nodes:
            if parent.get("kind") != "splat" or not parent.get("visible", True):
                continue
            st = self._splat_bundles.get(parent.get("file"))
            if st is None or not st.complete():
                continue
            ring_d = getattr(st, "ring_d", None)
            levels = getattr(st, "prev", None)
            if levels is None:
                continue
            for k, radius in enumerate(ring_d or [], 1):
                if radius <= 0.0:
                    continue
                v = sphere_vertices(eye, radius)
                line_v.append(v)
                line_c.append(np.tile(LEVEL_COLORS[min(k, len(LEVEL_COLORS) - 1)], (len(v), 1)))
            model = np.asarray(self._bundle_model(parent, st), "f8")
            centers, halves = block_boxes(st, model)
            wanted = np.asarray(levels) >= 0
            if wanted.any():
                lv = np.asarray(levels)[wanted]
                v = box_vertices(centers[wanted], halves[wanted])
                line_v.append(v)
                line_c.append(np.repeat(LEVEL_COLORS[np.minimum(lv, len(LEVEL_COLORS) - 1)],
                                        24, axis=0))
        if not line_v:
            return
        verts = np.concatenate(line_v).astype("f4")
        cols = np.concatenate(line_c).astype("f4")
        prog = getattr(self, "_lod_ring_prog", None)
        if prog is None:
            prog = self._lod_ring_prog = self.ctx.program(vertex_shader=_VERT,
                                                          fragment_shader=_FRAG)
        vbo = self.ctx.buffer(np.hstack([verts, cols]).tobytes())
        vao = self.ctx.vertex_array(prog, [(vbo, "3f 3f", "in_pos", "in_col")])
        prog["u_mvp"].write(mb(np.ascontiguousarray(mvp, "f4")))
        self.ctx.disable(moderngl.BLEND)
        vao.render(moderngl.LINES, vertices=len(verts))
        vao.release()
        vbo.release()
