"""Benchmark: GPU compute re-sort + splat draw at capture scale (plan M4).

Synthesises an N-splat payload (no file IO), builds the full GPU pipeline
(SplatGpu textures + GpuSplatSorter) and measures the per-frame cost of
re-sorting during continuous camera motion — the scenario the CPU sorter
cannot serve at multi-million splats (it blocks the Qt main thread).

Usage: python scripts/bench_splat_sort.py [--n 5000000] [--frames 30]
Keys are emitted in the app's perf-row style for perf.csv comparison:
  splat_n, splat_sort_ms (GPU), splat_draw_ms, splat_cpu_sort_ms (oracle)
"""

import argparse
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import moderngl
import numpy as np

from mindmap.render.camera import OrbitCamera
from mindmap.render.matrix import look_at, perspective, trs
from mindmap.render.splatgpu import SplatGpu
from mindmap.render.splatsort import sort_depths, sort_order
from mindmap.render.splatsort_gpu import GpuSplatSorter
from mindmap.spec_constants import CAMERA, WORLD


def synth_payload(n, seed=0):
    rng = np.random.default_rng(seed)
    center = rng.uniform(-40, 40, (n, 3)).astype("f4")
    q = rng.normal(size=(n, 4)).astype("f4")
    q /= np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-9)
    return {
        "kind": "splat", "fmt": "bench", "file": "<synthetic>", "sha": "bench",
        "n": n, "center": center,
        "quat": q.astype("f2"),
        "scale": np.exp(rng.uniform(-9, -4, (n, 3))).astype("f2"),
        "color": rng.uniform(0, 1, (n, 3)).astype("f2"),
        "alpha": rng.uniform(0.05, 0.9, n).astype("f2"),
        "sh": None, "has_sh": False, "approx_shape": False,
        "bbox_min": center.min(0), "bbox_max": center.max(0),
        "half": ((center.max(0) - center.min(0)) * 0.5).astype("f4"),
        "seat_min_y": float(center.min(0)[1]), "bytes_cpu": 0,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=5_000_000)
    ap.add_argument("--frames", type=int, default=30)
    a = ap.parse_args()

    ctx = moderngl.create_standalone_context(require=430)
    print("GL:", ctx.info["GL_VERSION"], "|", ctx.info["GL_RENDERER"])
    if not GpuSplatSorter.supported(ctx):
        print("no compute support — aborting")
        return 1

    payload = synth_payload(a.n)
    w, h = 1280, 720
    fbo = ctx.framebuffer(color_attachments=[ctx.texture((w, h), 4)],
                          depth_attachment=ctx.depth_renderbuffer((w, h)))
    fbo.use()
    prog = ctx.program(
        vertex_shader=__import__("mindmap.app.shaders", fromlist=["VERT_SPLAT"])
        .VERT_SPLAT,
        fragment_shader=__import__("mindmap.app.shaders", fromlist=["FRAG_SPLAT"])
        .FRAG_SPLAT)
    t0 = time.perf_counter()
    sg = SplatGpu(ctx, prog, payload)
    up_s = time.perf_counter() - t0
    sorter = GpuSplatSorter(ctx)

    cam = OrbitCamera()
    model = trs(position=(0, 0, 0), scale=(1, 1, 1))
    focal = (0.5 * h / np.tan(np.radians(CAMERA.fov) / 2),) * 2
    sort_ms = draw_ms = 0.0
    ctx.clear(*WORLD.background, 1.0, depth=1.0)
    ctx.enable(moderngl.DEPTH_TEST)
    for f in range(a.frames):
        ang = f * 0.11
        eye = np.array([np.cos(ang), 0.4, np.sin(ang)]) * 90.0
        view = look_at(eye, np.zeros(3))
        proj = perspective(CAMERA.fov, w / h, CAMERA.near, CAMERA.far)
        vp = proj @ view
        t1 = time.perf_counter()
        sorter.sort_into(payload["n"], sg.tex_core, sg.w_core, model, view,
                         sg.buf_order)
        ctx.finish()
        sort_ms += time.perf_counter() - t1
        t2 = time.perf_counter()
        sg.draw(view, vp, model, (w, h), focal, eye)
        ctx.finish()
        draw_ms += time.perf_counter() - t2
        err = ctx.error
        if err != "GL_NO_ERROR":
            print("GL error:", err)
            break

    # CPU oracle timing for the SAME workload (what the fallback costs)
    t3 = time.perf_counter()
    sort_order(sort_depths(payload["center"], model, view))
    cpu_ms = (time.perf_counter() - t3) * 1000

    nf = max(a.frames, 1)
    print(f"splat_n={a.n} upload={up_s:.1f}s vram={sg.gpu_bytes / 1e6:.0f}MB "
          f"splat_sort_ms={sort_ms / nf * 1000:.2f} "
          f"splat_draw_ms={draw_ms / nf * 1000:.2f} "
          f"splat_cpu_sort_ms={cpu_ms:.1f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
