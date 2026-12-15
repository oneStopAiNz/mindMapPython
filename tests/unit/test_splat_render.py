"""GPU render tests for the splat pipeline (plan M2 + depth-order revision).

Deterministic pixel gates on a synthetic 3-splat scene: projection placement,
per-channel colors, gaussian falloff, the coverage attachment, and the
superseded-D-b ordering contract: splats blend OVER opaque geometry behind
them, while nearer opaque geometry still occludes (and zero-coverage) them.
"""

import os
import struct

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np
import pytest

pytestmark = pytest.mark.gpu
pytest.importorskip("moderngl")

FIELDS = ["x", "y", "z", "f_dc_0", "f_dc_1", "f_dc_2", "opacity",
          "scale_0", "scale_1", "scale_2", "rot_0", "rot_1", "rot_2",
          "rot_3"]
_ROWS = [(-2.0, 0), (0.0, 1), (2.0, 2)]          # x, colour channel


def _write_ply(tmp_path):
    hdr = ["ply", "format binary_little_endian 1.0", f"element vertex {len(_ROWS)}"]
    hdr += [f"property float {f}" for f in FIELDS] + ["end_header"]
    vals = []
    for x, ch in _ROWS:
        dc = [-1.5] * 3
        dc[ch] = 2.5
        vals.append([x, 1.0, 0.0] + dc + [3.0, -1.0, -1.0, -1.0, 1, 0, 0, 0])
    body = b"".join(struct.pack("<" + "f" * len(FIELDS), *v) for v in vals)
    f = tmp_path / "s.ply"
    f.write_bytes(("\n".join(hdr) + "\n").encode() + body)
    return f


@pytest.fixture()
def scene(tmp_path):
    moderngl = pytest.importorskip("moderngl")
    from mindmap.app.shaders import FRAG_SPLAT, VERT_SPLAT
    from mindmap.assets.splat import load_payload
    from mindmap.render.matrix import look_at, perspective
    from mindmap.render.splatgpu import SplatGpu
    from mindmap.render.splatsort import sort_depths, sort_order

    try:
        ctx = moderngl.create_standalone_context()
    except Exception:
        pytest.skip("no standalone GL context available")
    payload = load_payload(_write_ply(tmp_path))
    w, h = 640, 480
    col = ctx.texture((w, h), 4)
    cov_tex = ctx.texture((w, h), 1, dtype="f1")   # UNORM R8 (NOT "u1": integer
    # textures sample as 0 through sampler2D — the whole fade silently dies)
    fbo = ctx.framebuffer(color_attachments=[col, cov_tex],
                          depth_attachment=ctx.depth_renderbuffer((w, h)))
    fbo.use()
    ctx.clear(0.0, 0.0, 0.0, 1.0, depth=1.0)
    cov_clear = ctx.framebuffer(color_attachments=[cov_tex])
    cov_clear.clear(color=(0.0, 0.0, 0.0, 0.0))   # mirrors viewport _paint_frame
    ctx.enable(moderngl.DEPTH_TEST)
    prog = ctx.program(vertex_shader=VERT_SPLAT, fragment_shader=FRAG_SPLAT)
    model = np.eye(4, dtype="f4")
    eye = np.array([0.0, 0.0, 8.0])
    view = look_at(eye, np.array([0.0, 0.0, 0.0]))
    proj = perspective(60.0, w / h, 0.05, 100.0)
    vp = proj @ view
    focal = (0.5 * h / np.tan(np.radians(60.0) / 2),) * 2
    sg = SplatGpu(ctx, prog, payload)
    sg.update_order(sort_order(sort_depths(payload["center"], model, view)))

    def px():                      # (h,w,4) RGBA, row 0 = TOP of the image
        return np.frombuffer(col.read(), np.uint8).reshape(h, w, 4)[::-1]

    def cov():                     # (h,w) coverage bytes, row 0 = TOP
        return np.frombuffer(cov_tex.read(), np.uint8).reshape(h, w)[::-1]

    yield dict(ctx=ctx, sg=sg, payload=payload, px=px, cov=cov, fbo=fbo,
               w=w, h=h, view=view, vp=vp, model=model, focal=focal, eye=eye)
    sg.release()
    cov_clear.release()
    fbo.release()
    ctx.release()


def _draw_splats(sc):
    sc["sg"].draw(sc["view"], sc["vp"], sc["model"], (sc["w"], sc["h"]),
                  sc["focal"], sc["eye"])


def _draw_cube(sc, z):
    """Opaque lambert cube at (0,0,z) exactly like the app draws it BEFORE
    the splat pass."""
    import moderngl
    from mindmap.app.shaders import FRAG_LAMBERT, VERT_LAMBERT
    from mindmap.render.matrix import mb, trs
    from mindmap.render.procedural import cube_geometry
    ctx = sc["ctx"]
    sc["fbo"].use()
    p = ctx.program(vertex_shader=VERT_LAMBERT, fragment_shader=FRAG_LAMBERT)
    v, n = cube_geometry()
    vb, nb = ctx.buffer(v.tobytes()), ctx.buffer(n.tobytes())
    vao = ctx.vertex_array(p, [(vb, "3f", "in_position"),
                               (nb, "3f", "in_normal")])
    p["u_mvp"].write(mb(sc["vp"]))
    p["u_camera_pos"].write(np.asarray(sc["eye"], "f4").tobytes())
    p["uEm"].value = 0.9
    p["u_color"].write(np.array([0.0, 0.0, 1.0], "f4").tobytes())
    p["uPlCount"].value = 0
    p["u_model"].write(mb(trs(position=(0.0, 0.0, z), scale=(3.0, 3.0, 3.0))))
    ctx.disable(moderngl.BLEND)
    vao.render()
    vao.release(); vb.release(); nb.release()


def test_splat_projection_and_colors(scene):
    _draw_splats(scene)
    assert scene["ctx"].error == "GL_NO_ERROR"
    arr, h = scene["px"](), scene["h"]
    fx = 0.5 * scene["h"] / np.tan(np.radians(60.0) / 2)
    # splats at x=-2,0,2 depth 8 -> px x = 320 +- fx*2/8 = 320 +- 104
    for k, cx in enumerate((int(320 - fx / 4), 320, int(320 + fx / 4))):
        row = arr[h // 2, cx][:3].astype("f4")
        assert row[k] > 180, f"splat {k} center color {row.tolist()}"
        off = [c for j, c in enumerate(row) if j != k]
        assert max(off) < 90, f"splat {k} channel crosstalk {row.tolist()}"
    near = arr[h // 2, 320 + 30][:3].astype("f4")
    assert 10 < near[1] < 160, f"unexpected falloff profile {near.tolist()}"
    assert arr[20, 20, :3].sum() < 30, "corner should stay background"


def test_coverage_attachment_records_splat_alpha(scene):
    _draw_splats(scene)
    cov = scene["cov"]().astype("f4")
    h = scene["h"] // 2
    assert cov[h, 320] > 230, "splat core must write near-total coverage"
    assert cov[20, 20] < 4, "no splat coverage away from the blobs"


def test_splats_blend_over_opaque_behind_them(scene):
    """The user-reported bug, inverted and locked: an opaque cube BEHIND the
    splat plane must not punch through the cloud."""
    _draw_cube(scene, -3.0)
    _draw_splats(scene)
    center = scene["px"]()[scene["h"] // 2, 320][:3].astype("f4")
    assert center[1] > 150, f"splat must win over the cube behind it: {center}"
    assert center[2] < 140, f"cube bleeding through splat: {center}"


def test_two_captures_draw_with_shared_and_distinct_payloads(scene):
    """M5: two overlapping splat payloads on one RT — distinct payloads get
    their own SplatGpu; the SAME payload reused by two nodes must survive the
    shared order-buffer ownership dance without GL errors."""
    ctx, w, h = scene["ctx"], scene["w"], scene["h"]
    from mindmap.render.matrix import trs
    from mindmap.render.splatgpu import SplatGpu
    from mindmap.render.splatsort import sort_depths, sort_order
    other = dict(scene["payload"])          # second node, same rows is fine
    sg2 = SplatGpu(ctx, scene["sg"].prog, other)
    view, vp, focal, eye = (scene["view"], scene["vp"], scene["focal"],
                            scene["eye"])
    mA = trs(position=(0.5, 0.0, 0.0))
    mB = trs(position=(-0.5, 0.0, 0.5))
    for sg, M in ((scene["sg"], mA), (sg2, mB), (scene["sg"], mB)):
        ordr = sort_order(sort_depths(other["center"], M, view))
        sg.update_order(ordr)
        sg.draw(view, vp, M, (w, h), focal, eye)
        assert ctx.error == "GL_NO_ERROR"
    arr = scene["px"]()
    cy = h // 2
    band = arr[cy - 30:cy + 30, 200:440, :3].reshape(-1, 3)
    # interpenetrating clouds must both rasterise through the overlap window
    assert int((band.sum(axis=1) > 30).sum()) > 1000
    assert sg2.gpu_bytes > 0
    sg2.release()


def test_nearer_opaque_still_occludes_splats(scene):
    """The other half: a cube IN FRONT depth-rejects splat fragments — no
    colour AND no coverage may leak over it."""
    _draw_cube(scene, 2.0)
    _draw_splats(scene)
    center = scene["px"]()[scene["h"] // 2, 320][:3].astype("f4")
    assert center[2] > 150 and center[1] < 120, \
        f"front cube must hide the splat: {center.tolist()}"
    assert scene["cov"]()[scene["h"] // 2, 320] < 4, \
        "depth-rejected splat fragments must not mark coverage"
    assert scene["ctx"].error == "GL_NO_ERROR"


def test_composite_fades_ao_over_coverage():
    """REGRESSION GATE for the shipped bug: the scene-RT coverage attachment
    must be SAMPLEABLE by the composite. moderngl dtype "u1" is an INTEGER
    texture that reads as 0 through sampler2D — the AO-fade silently died.
    Runs the real FRAG_COMPOSITE against a controlled coverage texture (left
    half covered, right half clear) so a format regression fails loudly."""
    import moderngl
    from mindmap.render.sao import FRAG_COMPOSITE, VERT_QUAD
    try:
        ctx = moderngl.create_standalone_context()
    except Exception:
        pytest.skip("no standalone GL context available")
    w, h = 8, 4
    SCENE, AOV = 200, 102                       # AO 0.4: clear -> *0.408
    scene = ctx.texture((w, h), 4)
    scene.write(np.full((h, w, 4), SCENE, np.uint8).tobytes())
    ao = ctx.texture((w, h), 4)
    ao.write(np.full((h, w, 4), AOV, np.uint8).tobytes())
    cov = np.zeros((h, w), np.uint8)
    cov[:, :w // 2] = 255                       # left half fully covered
    c_t = ctx.texture((w, h), 1, dtype="f1")    # the format that WORKS
    c_t.write(cov.tobytes())
    out = ctx.texture((w, h), 4)
    rt = ctx.framebuffer(color_attachments=[out])
    p = ctx.program(vertex_shader=VERT_QUAD, fragment_shader=FRAG_COMPOSITE)
    p["uColor"].value = 0
    p["uMask"].value = 1
    p["uCov"].value = 2
    p["uUseMask"].value = 1.0
    quad = ctx.buffer(np.array([-1, -1, 3, -1, -1, 3], "f4").tobytes())
    vao = ctx.vertex_array(p, [(quad, "2f", "in_xy")])
    ctx.disable(moderngl.DEPTH_TEST)
    ctx.disable(moderngl.BLEND)
    rt.use()
    scene.use(0)
    ao.use(1)
    c_t.use(2)
    vao.render(moderngl.TRIANGLES)
    res = np.frombuffer(out.read(), np.uint8).reshape(h, w, 4)
    left = int(res[h // 2, 1, 0])              # coverage present
    right = int(res[h // 2, -2, 0])            # AO applied
    assert left > SCENE * 0.9, f"AO must not darken covered px: {left}"
    assert SCENE * 0.30 < right < SCENE * 0.55, \
        f"AO must darken uncovered px: {right}"
    assert ctx.error == "GL_NO_ERROR"


def test_streamed_upload_matches_the_oneshot_upload(tmp_path):
    """M6: a 5M capture is ~850 MB of textures, so the viewport streams it in
    slices instead of one paint (that single paint froze the UI for ~1.4 s).
    The slices must land byte-identical to the one-shot upload."""
    moderngl = pytest.importorskip("moderngl")
    from mindmap.app.shaders import FRAG_SPLAT, VERT_SPLAT
    from mindmap.assets.splat import load_payload
    from mindmap.render.splatgpu import SplatGpu

    try:
        ctx = moderngl.create_standalone_context()
    except Exception:
        pytest.skip("no standalone GL context available")
    pl = load_payload(_write_ply(tmp_path))
    prog = ctx.program(vertex_shader=VERT_SPLAT, fragment_shader=FRAG_SPLAT)
    full = SplatGpu(ctx, prog, pl)
    assert full.ready and full.progress() == 1.0
    streamed = SplatGpu(ctx, prog, pl, upload_bytes=0)
    assert not streamed.ready
    streamed.draw(np.eye(4, dtype="f4"), np.eye(4, dtype="f4"),
                  np.eye(4, dtype="f4"), (64, 48), (40.0, 40.0), (0, 0, 8))
    assert ctx.error == "GL_NO_ERROR"          # a half-uploaded record draws nothing
    steps = 0
    while not streamed.upload(256):
        steps += 1
        assert steps < 5000, "stream never finished"
    for a, b in ((full.tex_core, streamed.tex_core),
                 (full.tex_shape, streamed.tex_shape),
                 (full.tex_sh, streamed.tex_sh)):
        assert a.read() == b.read(), "slice upload differs from the one-shot"
    assert streamed.gpu_bytes == full.gpu_bytes
    full.release()
    streamed.release()
    ctx.release()


def test_coverage_format_is_float_backed():
    """The exact mistake, pinned: an integer-typed (u1) coverage texture
    samples as 0, which is indistinguishable from 'no splats' downstream."""
    import moderngl
    try:
        ctx = moderngl.create_standalone_context()
    except Exception:
        pytest.skip("no standalone GL context available")
    from mindmap.render.sao import FRAG_COMPOSITE, VERT_QUAD
    w, h = 4, 4
    for dtype, should_sample in (("f1", True), ("u1", False)):
        scene = ctx.texture((w, h), 4)
        scene.write(np.full((h, w, 4), 200, np.uint8).tobytes())
        ao = ctx.texture((w, h), 4)
        ao.write(np.full((h, w, 4), 102, np.uint8).tobytes())
        c_t = ctx.texture((w, h), 1, dtype=dtype)
        c_t.write(np.full((h, w), 255, np.uint8).tobytes())
        out = ctx.texture((w, h), 4)
        rt = ctx.framebuffer(color_attachments=[out])
        p = ctx.program(vertex_shader=VERT_QUAD, fragment_shader=FRAG_COMPOSITE)
        p["uColor"].value = 0
        p["uMask"].value = 1
        p["uCov"].value = 2
        p["uUseMask"].value = 1.0
        quad = ctx.buffer(np.array([-1, -1, 3, -1, -1, 3], "f4").tobytes())
        vao = ctx.vertex_array(p, [(quad, "2f", "in_xy")])
        ctx.disable(moderngl.DEPTH_TEST)
        ctx.disable(moderngl.BLEND)
        rt.use()
        scene.use(0)
        ao.use(1)
        c_t.use(2)
        vao.render(moderngl.TRIANGLES)
        v = np.frombuffer(out.read(), np.uint8)[0]
        sampled = v > 180                       # 255 coverage -> AO faded out
        assert sampled == should_sample, f"dtype {dtype}: got {v}"
        scene.release(); ao.release(); c_t.release(); out.release()
        rt.release(); p.release(); vao.release(); quad.release()
