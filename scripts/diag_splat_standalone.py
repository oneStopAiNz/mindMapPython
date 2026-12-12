"""Diagnostic: render a Gaussian splat capture in a standalone moderngl
context (splat plan M2). Proves the shader chain (EWA projection, SH, blend,
fog) and the CPU bucket sort before any viewport plumbing; also validates the
GLB-on-top paint order (D-b) by drawing a lambert cube AFTER the splats.

Usage: python scripts/diag_splat_standalone.py [capture.ply|.splat] [out.png]
"""

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import moderngl
import numpy as np

from mindmap.app.shaders import (FRAG_GROUND, FRAG_LAMBERT, FRAG_SPLAT,
                                 VERT_GROUND, VERT_LAMBERT, VERT_SPLAT)
from mindmap.assets.splat import load_payload
from mindmap.render.matrix import look_at, mb, perspective, trs
from mindmap.render.procedural import cube_geometry
from mindmap.render.splatgpu import SplatGpu
from mindmap.render.splatsort import sort_depths, sort_order
from mindmap.spec_constants import CAMERA, WORLD


def main(ply="assets/splats/dragon.ply", out="tmp/diag_splat.png"):
    ctx = moderngl.create_standalone_context()
    print("GL:", ctx.info["GL_VERSION"], "|", ctx.info["GL_RENDERER"])

    t0 = time.perf_counter()
    payload = load_payload(ply)
    print(f"decoded {payload['n']} splats fmt={payload['fmt']} "
          f"({time.perf_counter() - t0:.2f}s)")

    w, h = 1214, 695
    fbo_tex = ctx.texture((w, h), 4)
    fbo = ctx.framebuffer(color_attachments=[fbo_tex],
                          depth_attachment=ctx.depth_renderbuffer((w, h)))
    fbo.use()
    ctx.clear(*WORLD.background, 1.0, depth=1.0)

    # camera framing the splat like a placed GLB (node scale 100, seated)
    scale = 100.0
    lift = -payload["seat_min_y"] * scale
    model = trs(position=(0.0, lift, 0.0), scale=(scale,) * 3)
    r = max(payload["half"]) * scale
    eye = np.array([1.5, 1.05, 1.9]) * r
    view = look_at(eye, np.array([0.0, lift * 0.5, 0.0]))
    proj = perspective(CAMERA.fov, w / h, CAMERA.near, CAMERA.far)
    vp = proj @ view
    focal = (0.5 * h / np.tan(np.radians(CAMERA.fov) / 2),) * 2

    # ---- ground first (opaque, writes depth: splats must test against it)
    p_ground = ctx.program(vertex_shader=VERT_GROUND, fragment_shader=FRAG_GROUND)
    gx = 4000.0
    gv = np.array([[-gx, 0, -gx], [gx, 0, -gx], [gx, 0, gx],
                   [-gx, 0, -gx], [gx, 0, gx], [-gx, 0, gx]], "f4")
    gbuf = ctx.buffer(gv.tobytes())
    gvao = ctx.simple_vertex_array(p_ground, gbuf, "in_position")
    p_ground["u_mvp"].write(mb(vp))
    p_ground["u_camera_pos"].write(eye.astype("f4").tobytes())
    ctx.enable(moderngl.DEPTH_TEST)
    gvao.render()

    # ---- splats (sorted far-first; no depth write)
    p_splat = ctx.program(vertex_shader=VERT_SPLAT, fragment_shader=FRAG_SPLAT)
    t1 = time.perf_counter()
    order = sort_order(sort_depths(payload["center"], model, view))
    t_sort = time.perf_counter() - t1
    sg = SplatGpu(ctx, p_splat, payload)
    t2 = time.perf_counter()
    sg.draw(view, vp, model, (w, h), focal, eye)
    print(f"sort {t_sort * 1000:.1f} ms | draw {(time.perf_counter() - t2) * 1000:.1f} ms "
          f"| vram {sg.gpu_bytes / 1e6:.0f} MB | GL error: {ctx.error}")

    # ---- opaque cube drawn AFTER splats => must visibly sit on top (D-b)
    p_lam = ctx.program(vertex_shader=VERT_LAMBERT, fragment_shader=FRAG_LAMBERT)
    v, n = cube_geometry()
    vb, nb = ctx.buffer(v.tobytes()), ctx.buffer(n.tobytes())
    cvao = ctx.vertex_array(p_lam, [(vb, "3f", "in_position"),
                                    (nb, "3f", "in_normal")])
    p_lam["u_mvp"].write(mb(vp))
    p_lam["u_camera_pos"].write(eye.astype("f4").tobytes())
    p_lam["uEm"].value = 0.4
    p_lam["u_color"].write(np.array([0.1, 0.4, 0.9], "f4").tobytes())
    r = float(np.max(payload["half"])) * scale
    p_lam["u_model"].write(mb(trs(position=(0.0, lift + 0.55 * r, 0.0),
                                  rotation_euler=(0, 0.6, 0), scale=(0.5 * r,) * 3)))
    cvao.render()
    print("after cube, GL error:", ctx.error)

    data = fbo_tex.read()
    arr = np.frombuffer(data, np.uint8).reshape(h, w, 4)[::-1]
    bg = np.array([int(c * 255) for c in WORLD.background])
    diff = np.abs(arr[..., :3].astype("i2") - bg).sum(axis=2)
    print(f"non-background coverage: {(diff > 24).mean() * 100:.1f}%")
    from PIL import Image
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    # moderngl tex.read() is already RGBA in attachment order — no BGR swap
    Image.fromarray(np.ascontiguousarray(arr[..., :3])).save(out)
    print("saved", out)
    sg.release()
    fbo.release()


if __name__ == "__main__":
    main(*sys.argv[1:])
