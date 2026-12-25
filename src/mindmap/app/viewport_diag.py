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
        # playback eye-path + flag markers (LOD capture, viewport_lod_osd) —
        # world-space pass hooked here because _paint_frame is at its size cap
        path_hook = getattr(self, "_paint_lod_path", None)
        if path_hook is not None:
            path_hook(mvp)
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


# ------------------------------------------------------------ zone preview (§6.20)
ZONE_LINE_PX = 10.0      # screen-space edge thickness (the ask: 10x the 1px LINES)

# Fat-line triangle expansion in the vertex shader: glLineWidth > 1 is ignored
# on Windows/NVIDIA core profiles, so each box edge ships BOTH endpoints plus
# an endpoint selector (in_t) and a side (in_s = -0.5/2); the perpendicular is
# computed in aspect-corrected pixel space and applied as a CONSTANT-PIXEL
# NDC offset. Segments touching the near plane fall back to a thin line
# instead of exploding. (Driver-proof, unlike ctx.line_width.)
_ZONE_VERT = """#version 330
uniform mat4 u_mvp;
uniform vec2 u_thick;      // full line thickness in NDC units (x, y)
in vec3 in_p0;
in vec3 in_p1;
in float in_t;
in float in_s;
in vec3 in_col;
out vec3 v_col;
void main() {
    vec4 c0 = u_mvp * vec4(in_p0, 1.0);
    vec4 c1 = u_mvp * vec4(in_p1, 1.0);
    vec4 c = mix(c0, c1, in_t);
    v_col = in_col;
    if (c0.w <= 1e-6 || c1.w <= 1e-6) { gl_Position = c; return; }
    vec2 n0 = c0.xy / c0.w, n1 = c1.xy / c1.w;
    float asp = u_thick.y / max(u_thick.x, 1e-9);
    vec2 dv = (n1 - n0) * vec2(asp, 1.0);
    float L = max(length(dv), 1e-9);
    vec2 perp = vec2(-dv.y, dv.x) / L;
    gl_Position = vec4(c.xy + perp * in_s * u_thick * c.w, c.z, c.w);
}
"""

_TS = np.tile(np.array([[0.0, -0.5], [0.0, 0.5], [1.0, -0.5],
                        [1.0, -0.5], [0.0, 0.5], [1.0, 0.5]], "f4"),
              (len(_EDGES) // 2, 1))          # 6 verts per edge, 2 triangles


def _zone_thick_data(centers, halves, cols):
    """Per box edge a two-triangle screen-space ribbon (6 verts, 12 edges =
    72 verts/box). Returns (n*72, 11) f4 attribute rows: p0 p1 t s col."""
    corner = np.asarray(centers, "f8")[:, None, :] \
        + _CORNERS[None] * np.asarray(halves, "f8")[:, None, :]   # (n,8,3)
    e = _EDGES.reshape(-1, 2)
    p0 = np.repeat(corner[:, e[:, 0]], 6, axis=1).astype("f4")    # (n,72,3)
    p1 = np.repeat(corner[:, e[:, 1]], 6, axis=1).astype("f4")
    m = p0.shape[0]
    ts = np.broadcast_to(_TS, (m,) + _TS.shape)
    col = np.repeat(np.asarray(cols, "f4")[:, None, :], p0.shape[1], axis=1)
    attrs = np.concatenate([p0, p1, ts[..., :1], ts[..., 1:], col], axis=2)
    return attrs.reshape(-1, 11)
ZONE_PHASE_COLORS = {
    "armed":  (0.20, 0.85, 1.00),    # cyan   — waiting for the camera
    "inside": (0.95, 0.65, 0.10),    # amber  — dwell accumulating
    "visit":  (0.10, 0.90, 0.25),    # green  — visit completed (armed edge)
    "cool":   (0.95, 0.20, 0.25),    # red    — fired, in cooldown
    "wait":   (0.62, 0.42, 1.00),    # violet — visit done, 'when' gates block it
    "off":    (0.45, 0.45, 0.50),    # grey   — rule disabled in the scene
    "edit":   (1.00, 0.20, 0.90),    # magenta — selected in the trigger dialog
}


class ZonePreviewMixin:
    """Wireframe trigger-zone boxes (F7 ▸ toggle_zone_preview, or whenever the
    Scene Triggers dialog is open). Reads the raw scene rule list
    (``self.triggers`` — zone rules with on.bbox) so DISABLED rules still
    show, greyed; per-rule phase colours come from ``self._zone_vis``, the
    small dict the window glue pushes after every engine poll
    (app/game.py::TriggersMixin._on_camera_poll). Line rendering reuses the
    DIAG shaders (viewport_diag module)."""

    zone_preview_on = False
    _zone_vis = {}
    _zone_sel = None              # uid the trigger dialog currently edits

    def toggle_zone_preview(self) -> bool:
        self.zone_preview_on = not self.zone_preview_on
        self.update()
        return self.zone_preview_on

    def set_zone_preview(self, on: bool) -> bool:
        self.zone_preview_on = bool(on)
        self.update()
        return self.zone_preview_on

    def delete_trigger_zone(self):
        """Delete key on a zone selection (outliner row / _select_at): drop
        the rule from the scene list and notify the window glue so the live
        engine + open dialog follow. Returns ("zone", uid) for the status line."""
        uid = (self._sel or {}).get("uid")
        rules = list(getattr(self, "triggers", None) or [])
        keep = [r for r in rules if r.get("uid") != uid]
        if len(keep) == len(rules):
            return None
        self.triggers = keep
        self._zone_sel = None
        self._set_selection(None, None, None, None)
        cb = getattr(self, "on_triggers_changed", None)
        if cb is not None:
            cb(keep)
        self.update()
        return ("zone", uid)

    def _zone_boxes(self):
        """(centers, halves, colors, uids) for every zone rule in the scene."""
        centers, halves, cols, uids = [], [], [], []
        vis = getattr(self, "_zone_vis", None) or {}
        sel = getattr(self, "_zone_sel", None)
        for rule in getattr(self, "triggers", []) or []:
            on = (rule or {}).get("on") or {}
            # click.zone rules with their OWN bbox are invisible buttons (§6.20b)
            # — they preview (and pick) exactly like camera zones
            if on.get("event") not in ("zone", "click.zone"):
                continue
            bbox = on.get("bbox") or {}
            lo, hi = bbox.get("min"), bbox.get("max")
            if not (isinstance(lo, (list, tuple))
                    and isinstance(hi, (list, tuple))
                    and len(lo) == 3 and len(hi) == 3):
                continue
            lo = np.asarray(lo, "f8")
            hi = np.asarray(hi, "f8")
            uid = str(rule.get("uid") or "")
            phase = ("off" if not rule.get("enabled", True)
                     else sel == uid and "edit" or vis.get(uid, "armed"))
            centers.append((lo + hi) / 2.0)
            halves.append(np.maximum((hi - lo) / 2.0, 1e-3))
            cols.append(ZONE_PHASE_COLORS.get(phase,
                                              ZONE_PHASE_COLORS["armed"]))
            uids.append(uid)
        if not centers:
            return None, None, None, None
        return (np.asarray(centers, "f8"), np.asarray(halves, "f8"),
                np.asarray(cols, "f4"), uids)

    def _paint_zone_boxes(self, mvp, eye):
        if not (self.zone_preview_on or getattr(self, "_zone_edit", False)):
            return
        centers, halves, cols, uids = self._zone_boxes()
        if centers is None:
            return
        attrs = _zone_thick_data(centers, halves, cols)
        prog = getattr(self, "_zone_prog", None)
        if prog is None:
            prog = self._zone_prog = self.ctx.program(vertex_shader=_ZONE_VERT,
                                                      fragment_shader=_FRAG)
        dpr = (self.devicePixelRatio()
               if hasattr(self, "devicePixelRatio") else 1.0)
        w = max(getattr(self, "width", lambda: 1)() * dpr, 1.0)
        h = max(getattr(self, "height", lambda: 1)() * dpr, 1.0)
        vbo = self.ctx.buffer(np.ascontiguousarray(attrs).tobytes())
        vao = self.ctx.vertex_array(prog, [(vbo, "3f 3f 1f 1f 3f",
                                           "in_p0", "in_p1", "in_t", "in_s",
                                           "in_col")])
        prog["u_mvp"].write(mb(np.ascontiguousarray(mvp, "f4")))
        prog["u_thick"].value = (2.0 * ZONE_LINE_PX * dpr / w,
                                 2.0 * ZONE_LINE_PX * dpr / h)
        self.ctx.disable(moderngl.BLEND)
        vao.render(moderngl.TRIANGLES, vertices=len(attrs))
        vao.release()
        vbo.release()
