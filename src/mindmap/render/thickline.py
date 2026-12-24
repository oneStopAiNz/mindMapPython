"""Driver-proof screen-space thick lines (constant-pixel ribbons).

``glLineWidth``/``p_basic.line_width`` > 1 is silently ignored on the
Windows/NVIDIA core profile this app runs in — the same wall the F7 zone
boxes hit (``app/viewport_diag.py``'s ``_ZONE_VERT`` explains the trick) and
the reason ``LINE_WIDTH_ROTATE`` never reached the rotate gizmo rings.

Fix: ship every line segment as a TWO-TRIANGLE RIBBON. The vertex shader
expands each endpoint perpendicular to the segment in aspect-corrected
screen space and applies it as a constant-pixel NDC offset, so the stroke is
exactly ``width_px`` LOGICAL pixels wide on any DPI and any driver.
Segments touching the near plane fall back to a thin line instead of
exploding. Pure numpy + GLSL here; the zone pass keeps its box-specific
builder for now.
"""

from __future__ import annotations

import moderngl
import numpy as np

from mindmap.render.matrix import mb

# Attributes: segment endpoints (p0, p1), endpoint selector t, ribbon side s,
# flat colour. (0/1 in t picks which end this vertex sits on; s = -0.5/+0.5
# are the two sides of the ribbon.)
THICK_LINE_VERT = """#version 330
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

THICK_LINE_FRAG = """#version 330
in vec3 v_col;
out vec4 f_col;
void main() {
    f_col = vec4(v_col, 1.0);
}
"""

# 6 verts per segment (two triangles): (t, s) endpoint-selector + side pairs
_TS = np.array([[0.0, -0.5], [0.0, 0.5], [1.0, -0.5],
                [1.0, -0.5], [0.0, 0.5], [1.0, 0.5]], "f4")


def ribbon_attributes(points, color) -> np.ndarray:
    """(2n, 3) line-list vertices -> (6n, 11) f4 attribute rows p0 p1 t s col.

    Consecutive vertex PAIRS are the segments (moderngl.LINES grammar), so an
    odd point count is a programming error and reshape() says so."""
    seg = np.asarray(points, "f8").reshape(-1, 2, 3)
    p0 = np.repeat(seg[:, 0], 6, axis=0).astype("f4")
    p1 = np.repeat(seg[:, 1], 6, axis=0).astype("f4")
    ts = np.tile(_TS, (len(seg), 1))
    col = np.tile(np.asarray(color, "f4").reshape(1, 3), (len(ts), 1))
    return np.concatenate([p0, p1, ts[:, :1], ts[:, 1:], col], axis=1)


def draw_thick_segments(viewport, mvp, points, color, width_px):
    """Draw one (2n, 3) line list as constant-pixel screen-space ribbons.

    GL discipline (D24): creates buffers/VAO and lazily compiles + caches the
    program on the viewport, so it must run from paintGL only. The viewport
    needs ``ctx``, ``width()/height()`` and (optionally) ``devicePixelRatio``;
    width_px counts LOGICAL pixels, i.e. the same visual weight at any DPI."""
    ctx = viewport.ctx
    prog = getattr(viewport, "_thick_line_prog", None)
    if prog is None:
        prog = viewport._thick_line_prog = ctx.program(
            vertex_shader=THICK_LINE_VERT, fragment_shader=THICK_LINE_FRAG)
    attrs = ribbon_attributes(points, color)
    dpr = (viewport.devicePixelRatio()
           if hasattr(viewport, "devicePixelRatio") else 1.0)
    w = max(viewport.width() * dpr, 1.0)
    h = max(viewport.height() * dpr, 1.0)
    vbo = ctx.buffer(np.ascontiguousarray(attrs).tobytes())
    vao = ctx.vertex_array(prog, [(vbo, "3f 3f 1f 1f 3f", "in_p0", "in_p1",
                                   "in_t", "in_s", "in_col")])
    prog["u_mvp"].write(mb(np.ascontiguousarray(mvp, "f4")))
    prog["u_thick"].value = (2.0 * width_px * dpr / w, 2.0 * width_px * dpr / h)
    vao.render(moderngl.TRIANGLES, vertices=len(attrs))
    vao.release()
    vbo.release()
