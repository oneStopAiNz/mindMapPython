"""Diagnostic: render the preview scene in a fully standalone moderngl context.

If THIS produces the scene, engine code is fine and the QOpenGLWidget
integration is the suspect. Run: python scripts/diag_standalone.py out.png
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import moderngl
import numpy as np

from mindmap.app.viewport import (
    FRAG_BASIC, FRAG_GROUND, FRAG_LAMBERT, VERT_BASIC, VERT_GROUND, VERT_LAMBERT,
    _arrow, _box_edges, _catmull, _cube_geometry, boot_links, boot_topics,
)
from mindmap.render.camera import OrbitCamera
from mindmap.render.matrix import look_at, mb, perspective, trs
from mindmap.spec_constants import CAMERA, TOPIC, WORLD


def main(out_path: str):
    ctx = moderngl.create_standalone_context()
    print("GL:", ctx.info["GL_VERSION"], "|", ctx.info["GL_RENDERER"])
    w, h = 1214, 695
    fbo_tex = ctx.texture((w, h), 4)
    fbo_depth = ctx.depth_renderbuffer((w, h))
    fbo = ctx.framebuffer(color_attachments=[fbo_tex], depth_attachment=fbo_depth)
    fbo.use()

    p_lam = ctx.program(vertex_shader=VERT_LAMBERT, fragment_shader=FRAG_LAMBERT)
    p_basic = ctx.program(vertex_shader=VERT_BASIC, fragment_shader=FRAG_BASIC)
    p_ground = ctx.program(vertex_shader=VERT_GROUND, fragment_shader=FRAG_GROUND)
    ctx.enable(moderngl.DEPTH_TEST)

    cam = OrbitCamera()
    proj = perspective(CAMERA.fov, w / h, CAMERA.near, CAMERA.far)
    eye = cam.position()
    view = look_at(eye, cam.target)
    mvp = proj @ view
    cam_np = np.array(eye, "f4")

    ctx.clear(*WORLD.background, 1.0, depth=1.0)

    # ground
    gx = 4000.0
    gverts = np.array([[-gx, 0, -gx], [gx, 0, -gx], [gx, 0, gx],
                       [-gx, 0, -gx], [gx, 0, gx], [-gx, 0, gx]], "f4")
    vbo = ctx.buffer(gverts.tobytes())
    vao = ctx.simple_vertex_array(p_ground, vbo, "in_position")
    p_ground["u_mvp"].write(mb(mvp))
    p_ground["u_camera_pos"].write(cam_np.tobytes())
    vao.render()
    print("ground ok")

    # boxes
    v, n = _cube_geometry()
    vb = ctx.buffer(v.tobytes())
    nb = ctx.buffer(n.tobytes())
    cube_vao = ctx.vertex_array(p_lam, [(vb, "3f", "in_position"), (nb, "3f", "in_normal")])
    p_lam["u_mvp"].write(mb(mvp))
    p_lam["u_camera_pos"].write(cam_np.tobytes())
    err = ctx.error
    if err != "GL_NO_ERROR":
        print("GL ERROR before boxes:", err)
    for t in boot_topics():
        model = trs(position=(t["pos"][0], t["pos"][1] + TOPIC.box_y_offset, t["pos"][2]),
                   scale=t["scale"])
        p_lam["u_model"].write(mb(model))
        p_lam["u_color"].write(np.array(t["color"], "f4").tobytes())
        cube_vao.render()
    err = ctx.error
    print("after boxes, GL error:", err)

    # links + arrows
    line_pts, arrow_pts = [], []
    for lk in boot_links():
        topics = boot_topics()
        a = next(t for t in topics if t["uid"] == lk["a"])
        b = next(t for t in topics if t["uid"] == lk["b"])
        pa = np.array([a["pos"][0], a["pos"][1] + TOPIC.box_y_offset, a["pos"][2]])
        pb = np.array([b["pos"][0], b["pos"][1] + TOPIC.box_y_offset, b["pos"][2]])
        mid = (pa + pb) / 2
        mid[1] += TOPIC.link_mid_raise
        pts = _catmull(pa, mid, pb)
        for i in range(len(pts) - 1):
            line_pts.append(pts[i].tolist())
            line_pts.append(pts[i + 1].tolist())
        arrow_pts.append(_arrow(pts[11] - pts[10], pts[10], size=TOPIC.arrow_scale[0] * 0.9))
    p_basic["u_mvp"].write(mb(mvp))
    p_basic["u_camera_pos"].write(cam_np.tobytes())
    p_basic["u_color"].write(np.array(TOPIC.link_color, "f4").tobytes())
    lb = ctx.buffer(np.array(line_pts, "f4").tobytes())
    lvao = ctx.simple_vertex_array(p_basic, lb, "in_position")
    lvao.render(moderngl.LINES, vertices=len(line_pts))
    ab = ctx.buffer(np.vstack(arrow_pts).astype("f4").tobytes())
    avao = ctx.simple_vertex_array(p_basic, ab, "in_position")
    avao.render(moderngl.TRIANGLES, vertices=sum(len(a) for a in arrow_pts))
    print("after links, GL error:", ctx.error)

    fbo.release()
    data = fbo_tex.read()
    arr = np.frombuffer(data, np.uint8).reshape(h, w, 4)[::-1]
    stats = arr.reshape(-1, 4).sum(axis=0)[:3]
    print("corner px:", arr[0, 0], "| center px:", arr[h // 2, w // 2], "| channel sums:", stats)

    try:
        from PIL import Image
        Image.fromarray(np.dstack([arr[..., 2], arr[..., 1], arr[..., 0]]), "RGB").save(out_path)
        print("saved", out_path)
    except ImportError:
        print("PIL missing; wrote raw")
        Path(out_path + ".raw").write_bytes(data)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "tmp/diag_standalone.png")
