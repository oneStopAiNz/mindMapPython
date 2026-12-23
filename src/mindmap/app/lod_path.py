"""World-space rendering of a recorded LOD capture path (playback aid).

Drawn while `.` playback runs (hooked from DiagMixin._paint_diag): the
recorded eye polyline in cyan, a yellow box at the playhead sample, and red
boxes at the samples where the OSD flag string changed — so a replay shows
*where the trouble happened* in the scene, not only when. GL objects live in
a small cache dict owned by the viewport (created only inside paint, D24).
"""

from __future__ import annotations

import moderngl
import numpy as np

from mindmap.render.matrix import mb

PATH_COLOR = (0.25, 0.85, 1.00)
PATH_HEAD_COLOR = (1.0, 0.95, 0.35)
PATH_FLAG_COLOR = (1.0, 0.25, 0.20)
PATH_FLAG_MAX = 64             # newest trouble markers drawn

_PATH_VERT = """#version 330
uniform mat4 u_mvp;
in vec3 in_pos;
in vec3 in_col;
out vec3 v_col;
void main() {
    gl_Position = u_mvp * vec4(in_pos, 1.0);
    v_col = in_col;
}
"""

_PATH_FRAG = """#version 330
in vec3 v_col;
out vec4 f_col;
void main() {
    f_col = vec4(v_col, 1.0);
}
"""


def path_geometry(eyes, cur: int, flag_idx) -> np.ndarray:
    """Interleaved (pos, col) line-list rows: polyline + playhead box + red
    boxes at the flag-event samples (indices resolved by the caller)."""
    from mindmap.app.viewport_diag import box_vertices
    pts = np.asarray(eyes, "f8")
    if len(pts) < 2:
        return np.zeros((0, 6), "f4")
    seg = np.empty((2 * (len(pts) - 1), 3), "f8")
    seg[0::2], seg[1::2] = pts[:-1], pts[1:]
    verts = [seg.astype("f4"),
             box_vertices(pts[cur], np.full(3, 3.0)).astype("f4")]
    cols = [np.tile(PATH_COLOR, (len(seg), 1)).astype("f4"),
            np.tile(PATH_HEAD_COLOR, (24, 1)).astype("f4")]
    ev = list(flag_idx)[:PATH_FLAG_MAX]
    if ev:
        em = pts[np.asarray(ev, int)]
        verts.append(box_vertices(em, np.full((len(em), 3), 2.0)).astype("f4"))
        cols.append(np.tile(PATH_FLAG_COLOR, (24 * len(em), 1)).astype("f4"))
    return np.hstack([np.concatenate(verts), np.concatenate(cols)])


def paint_eye_path(ctx, mvp: np.ndarray, track, cur: int, cache: dict) -> None:
    """One LINES pass for the whole overlay; cache keeps the program between
    paints (buffers are per-frame, like the diag boxes)."""
    eyes = track.eyes()
    flag_idx = [track.sample_index(e["t"]) for e in track.flag_events[-PATH_FLAG_MAX:]]
    data = path_geometry(eyes, cur, flag_idx)
    if not len(data):
        return
    prog = cache.get("prog")
    if prog is None:
        prog = cache["prog"] = ctx.program(vertex_shader=_PATH_VERT,
                                           fragment_shader=_PATH_FRAG)
    vbo = ctx.buffer(data.tobytes())
    vao = ctx.vertex_array(prog, [(vbo, "3f 3f", "in_pos", "in_col")])
    prog["u_mvp"].write(mb(np.ascontiguousarray(mvp, "f4")))
    ctx.disable(moderngl.BLEND)
    vao.render(moderngl.LINES, vertices=len(data))
    vao.release()
    vbo.release()
