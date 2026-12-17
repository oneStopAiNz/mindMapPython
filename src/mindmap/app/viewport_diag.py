"""Live diagnostic overlay, toggled with the ` key (keymap action toggle_diagnostics).

Draws the bounding box of every visible splat-bundle block (the robust box the
refinement pass uses). The DIAG_NEAREST nearest visible blocks (by distance to
the nearest face) are green; the other visible blocks are dark red. Lines are
drawn after the splat pass, depth-tested against opaque geometry only, so the
boxes show through the splats. Off by default.
"""

from __future__ import annotations

import numpy as np

import moderngl

from mindmap.app.viewport_splat_refine import block_boxes, block_distances
from mindmap.render.matrix import mb

DIAG_NEAREST = 12
DIAG_NEAR = (0.10, 0.90, 0.20)
DIAG_FAR = (0.45, 0.02, 0.02)

_VERT = """#version 330
uniform mat4 u_mvp;
in vec3 in_pos;
in vec3 in_col;
out vec3 v_col;
void main() {
    gl_Position = u_mvp * vec4(in_pos, 1.0);
    v_col = in_col;
}
"""

_FRAG = """#version 330
in vec3 v_col;
out vec4 f_col;
void main() {
    f_col = vec4(v_col, 1.0);
}
"""

_CORNERS = np.array([[(i >> k) & 1 for k in range(3)] for i in range(8)], "f8") * 2 - 1
_EDGES = np.array([[0, 1], [2, 3], [4, 5], [6, 7], [0, 2], [1, 3],
                   [4, 6], [5, 7], [0, 4], [1, 5], [2, 6], [3, 7]]).ravel()


def box_vertices(centers, halves) -> np.ndarray:
    """(n*24, 3) f4 line-list vertices of the boxes (12 edges each)."""
    c = np.asarray(centers, "f8").reshape(-1, 1, 3)
    h = np.asarray(halves, "f8").reshape(-1, 1, 3)
    corners = c + _CORNERS[None] * h                     # (n, 8, 3)
    return corners[:, _EDGES].reshape(-1, 3).astype("f4")


class DiagMixin:
    """State: ``diag_on`` (bool). Needs the bundle state of SplatBundleMixin and
    SplatRefineMixin (``_splat_bundles``, ``asset_nodes``, ``_bundle_model``)."""

    diag_on = False

    def toggle_diagnostics(self) -> bool:
        self.diag_on = not self.diag_on
        self.update()
        return self.diag_on

    def _diag_boxes(self, eye):
        """Visible block boxes of every drawn bundle, with the near/far split."""
        eye = np.asarray(eye, "f8")
        parts, dists = [], []
        for parent in self.asset_nodes:
            if parent.get("kind") != "splat" or not parent.get("visible", True):
                continue
            st = self._splat_bundles.get(parent.get("file"))
            if st is None or not st.complete() or st.visible is None:
                continue
            model = np.asarray(self._bundle_model(parent, st), "f8")
            centers, halves = block_boxes(st, model)
            vis = np.asarray(st.visible, bool)
            if not vis.any():
                continue
            parts.append((centers[vis], halves[vis]))
            dists.append(block_distances(st, model, eye)[vis])
        if not parts:
            return None, None, None
        centers = np.concatenate([p[0] for p in parts])
        halves = np.concatenate([p[1] for p in parts])
        dist = np.concatenate(dists)
        near = np.zeros(len(dist), bool)
        near[np.argsort(dist, kind="stable")[:DIAG_NEAREST]] = True
        return centers, halves, near

    def _paint_diag(self, mvp, eye):
        if not self.diag_on or not getattr(self, "_splat_bundles", None):
            return
        centers, halves, near = self._diag_boxes(eye)
        if centers is None:
            self.asset_stats["diag_boxes"] = 0
            return
        verts = box_vertices(centers, halves)
        cols = np.where(np.repeat(near, 24)[:, None], np.array(DIAG_NEAR, "f4"),
                        np.array(DIAG_FAR, "f4")).astype("f4")
        data = np.hstack([verts, cols])
        prog = getattr(self, "_diag_prog", None)
        if prog is None:
            prog = self._diag_prog = self.ctx.program(vertex_shader=_VERT,
                                                      fragment_shader=_FRAG)
        vbo = self.ctx.buffer(data.tobytes())
        vao = self.ctx.vertex_array(prog, [(vbo, "3f 3f", "in_pos", "in_col")])
        prog["u_mvp"].write(mb(np.ascontiguousarray(mvp, "f4")))
        self.ctx.disable(moderngl.BLEND)
        vao.render(moderngl.LINES, vertices=len(verts))
        vao.release()
        vbo.release()
        self.asset_stats["diag_boxes"] = int(len(centers))
        self.asset_stats["diag_near"] = int(np.count_nonzero(near))
