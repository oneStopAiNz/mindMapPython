"""GL 4.3 compute splat depth-sorter (splat plan M4) + per-frame visibility
cull (M6).

GpuSplatSorter produces the same far-first uint32 draw permutation as
render.splatsort.sort_order, but ON THE GPU: a 5M-splat capture re-sorts
during orbit without ever touching the main thread (the CPU sorter costs
~90 ms of UI-blocking time at that size). Algorithm: 1024-bucket counting
sort — minmax pass, shared-memory histograms, one-workgroup Hillis-Steele
scan, atomic scatter. Non-stable within a bucket, which is fine: equal-depth
splats are interchangeable for painter-order blending (bucket width is
scene-extent/1024, sub-visual for soft splats).

Centers are read via texelFetch from the SAME RGBA32F core texture the splat
vertex program uses (vec4 = center.xyz|alpha) — zero per-frame uploads; a sort
is 4 dispatches and the permutation lands straight in the instance order VBO.

M6 CULL: the minmax pass doubles as a visibility prep. It tests each splat
against the camera (near plane, alpha cut, its own screen radius against the
frustum with a radius-sized margin), tags it in a depth SSBO and pre-fills the
order buffer with the cull sentinel. Histogram and scatter then skip untagged
splats, so survivors pack at the head of the buffer far-first and the tail
stays sentinel — which VERT_SPLAT rejects with one integer compare BEFORE any
texture fetch. Roughly half of a capture is behind the viewer at any moment;
those instances now cost nothing. `sort_into(..., cull=…)` carries the camera;
without it every splat sorts (the original M4 behaviour the tests pin).

F1/F3 additions (splat fps fix): the scan dispatch writes the survivor total
straight into the instanceCount of a DrawArraysIndirect command, so the draw
is sized on the GPU with no CPU readback (the old KeptRing readback is gone),
and the prep
dispatch can run the attribute pre-pass — per-splat clip pos, conic, quad
basis and SH-lit colour packed into the 32 B attr row (2 bit-packed
RGBA32F texels, P2c) that VERT_SPLAT_ATTR
turns into a cheap vertex stage. The GLSL chunks and the numpy oracle live in
render/splatattr.py, keeping this module inside the 500-line budget.

Requires GL >= 4.3; the caller probes and keeps the CPU sorter as fallback
(app/viewport_splats.py). GLSL traps handled: atomic* first args must be
lvalues (buffer members), so min/max run on the sortable-uint float encoding
(sign-flip mapping); intBitsToFloat takes int; local_size_x must be a literal
constant; a stored depth is tagged with bit 31 (never set for a positive
float), so 0 means "culled" without a second buffer.
"""

from __future__ import annotations

import numpy as np

import moderngl

from mindmap.render.splatsort import CULL_SLOT, draw_command
from mindmap.render.splatattr import PREP_ATTR_BODY, PREP_ATTR_DECL
from mindmap.render.splatsort_passes import (DIGITS, GROUP, GHIST, COLSCAN,
                                             INIT, PASS_SHIFTS, SCATTER)

#: GL barrier bits. Shader writes to an SSBO are NOT automatically coherent
#: with the NEXT dispatch — the spec requires an explicit dependency, and
#: drivers do reorder (measured: without this the histogram had not landed
#: when the scan read it, so the scatter lost a third of the splats).
#: Between the four dispatches only SSBO traffic is involved; before the draw
#: the order VBO, the indirect command, and the attr/core textures the
#: attribute pass imageStore()d into must all be visible.
_BITS_STAGE = 0x2000 | 0x200                                   # SSBO | buffer update
_BITS_DRAW = _BITS_STAGE | 0x1 | 0x8 | 0x20 | 0x40  # + vtx attr | tex fetch | image | command

_glMemoryBarrier = None
_glMemoryBarrier_probed = False


def _probe_barrier():
    """Resolve glMemoryBarrier (GL 4.3 core). opengl32.dll only exports GL 1.1,
    so the entry point must come from wglGetProcAddress with a current context
    — same ctypes route render/splatgpu.py uses for glDepthMask."""
    global _glMemoryBarrier, _glMemoryBarrier_probed
    if _glMemoryBarrier_probed:
        return _glMemoryBarrier
    _glMemoryBarrier_probed = True
    import ctypes
    try:
        try:                                    # Windows: wglGetProcAddress
            windll = ctypes.windll
            windll.opengl32.wglGetProcAddress.restype = ctypes.c_void_p
            ptr = windll.opengl32.wglGetProcAddress(b"glMemoryBarrier")
            if not ptr or ptr in (1, 2, 3, 4):   # (FARPROC)-1..-4 are failures
                raise OSError("wglGetProcAddress")
            fn = ctypes.WINFUNCTYPE(None, ctypes.c_uint)(ptr)
        except AttributeError:                    # Linux/BSD: libGL / glX
            lib = ctypes.CDLL("libGL.so.1")
            try:
                lib.glXGetProcAddressARB.restype = ctypes.c_void_p
                ptr = lib.glXGetProcAddressARB(b"glMemoryBarrier")
                if not ptr:
                    raise OSError("glXGetProcAddressARB")
                fn = ctypes.CFUNCTYPE(None, ctypes.c_uint)(ptr)
            except (AttributeError, OSError):
                fn = ctypes.CFUNCTYPE(None, ctypes.c_uint)(
                    lib.glMemoryBarrier)
        _glMemoryBarrier = fn
    except (AttributeError, OSError):
        _glMemoryBarrier = False
    return _glMemoryBarrier


def _barrier(ctx, bits=_BITS_STAGE):
    """Order this context's shader memory accesses. Drivers without the entry
    point fall back to a full sync (correct, just slower)."""
    fn = _probe_barrier()
    if fn:
        fn(bits)
    else:
        ctx.finish()


_LOCAL = 128

_COMMON = """
uniform int n;
layout(std430, binding = 6) buffer D { uint d[]; } dep;
uint sortable(float f) {                 // monotonic float->uint ordering
    uint b = floatBitsToInt(f);
    return (b & 0x80000000u) != 0u ? ~b : (b | 0x80000000u);
}
"""

_CS_PREP = ("""#version 430
layout(local_size_x = 128) in;
layout(std430, binding = 1) buffer R { uint r[2]; } rng;
layout(std430, binding = 5) buffer O { uint o[]; } outp;
uniform mat4 mv, mvp;
uniform sampler2D u_core, u_shape;
uniform int u_w, u_ws, u_cull, u_live;
layout(std430, binding = 8) buffer L { uint w[]; } live;   // 1 bit/slot (atlas)
uniform vec2 u_viewport, u_focal;
uniform float u_near, u_alpha_cut, u_max_radius, u_min_px, u_margin, u_pad_px;
@ATTRD@
""" + _COMMON + """
void main() {
    int i = int(gl_GlobalInvocationID.x);
    if (i >= n) return;
    outp.o[i] = @SENT@u;                            // CULL_SLOT until scattered
    vec4 core = texelFetch(u_core, ivec2(i % u_w, i / u_w), 0);
    // row 2 of view*model (GLSL mat4 indexes [col][row]):
    float d = -((mv[0][2]*core.x + mv[1][2]*core.y + mv[2][2]*core.z)
                + mv[3][2]);
    bool keep = u_cull == 0;
    if (!keep && d > u_near && core.w >= u_alpha_cut) {
        // the splat's own screen extent, capped exactly like its quad
        int k = i * 3 + 1;                          // shape texel 1: scale
        vec4 sd = texelFetch(u_shape, ivec2(k % u_ws, k / u_ws), 0);
        vec3 scl = vec3(length(mv[0].xyz), length(mv[1].xyz),
                        length(mv[2].xyz));
        float smax = max(sd.x * scl.x, max(sd.y * scl.y, sd.z * scl.z));
        float rpx = min(2.6 * smax * u_focal.x / max(d, 1e-6), u_max_radius);
        vec4 cp = mvp * vec4(core.xyz, 1.0);        // clip.w == d here
        float mg = u_margin * rpx + u_pad_px;
        keep = rpx >= u_min_px
            && abs(cp.x) <= d * (1.0 + 2.0 * mg / u_viewport.x)
            && abs(cp.y) <= d * (1.0 + 2.0 * mg / u_viewport.y);
    }
    if (u_live != 0 && ((live.w[i >> 5] >> (i & 31)) & 1u) == 0u) keep = false;
    if (!keep) { dep.d[i] = 0u; return; }           // 0 marks "not drawable"
    float dq = max(d, 0.0);
@ATTR@
    dep.d[i] = floatBitsToInt(dq) | 0x80000000u;
    uint k = sortable(dq);
    atomicMin(rng.r[0], k);
    atomicMax(rng.r[1], k);
}
""".replace("@SENT@", str(CULL_SLOT))).replace("@ATTRD@", PREP_ATTR_DECL) \
   .replace("@ATTR@", PREP_ATTR_BODY.replace("ATTR_DST", "i")
            .replace("ATTR_COL", ""))

class GpuSplatSorter:
    """One pipeline for the whole viewport; stateless across payloads —
    the caller's destination VBO is bound as the scatter output (SSBO
    binding 5) so the permutation lands IN the instance buffer, GPU-side,
    with no CPU round trip. Writing a VBO via compute then reading it as a
    vertex attribute is core-GL legal (same buffer object)."""

    def __init__(self, ctx: moderngl.Context):
        self.ctx = ctx
        self._cs_prep = ctx.compute_shader(source=_CS_PREP)
        self._cs_init = ctx.compute_shader(source=INIT)
        self._cs_ghist = ctx.compute_shader(source=GHIST)
        self._cs_colscan = ctx.compute_shader(source=COLSCAN)
        self._cs_scatter = ctx.compute_shader(source=SCATTER)
        self.buf_rng = ctx.buffer(np.array([0xFFFFFFFF, 0], "u4").tobytes())
        self.buf_start = ctx.buffer(np.zeros(DIGITS, "u4").tobytes())
        self.buf_colpre = None        # per-group digit counts, grown on demand
        self._colpre_groups = 0
        self.buf_ka = self.buf_kb = self.buf_ia = self.buf_ib = None
        self._pair_n = 0
        self.buf_dep = None           # per-splat depth tags, grown on demand
        self._dep_n = 0
        self.buf_cmd_default = ctx.buffer(draw_command(0))   # when no indirect given
        self.buf_live_none = ctx.buffer(np.zeros(1, "u4").tobytes())   # no live mask
        self._sent = np.full(1, CULL_SLOT, "u4")
        self._readback = None
        self._readback_n = 0

    @staticmethod
    def supported(ctx) -> bool:
        try:                                     # "4.3.0 NVIDIA ..." / "3.3.0"
            parts = str(ctx.info["GL_VERSION"]).split(" ")[0].split(".")
            return (int(parts[0]), int(parts[1])) >= (4, 3)
        except (KeyError, ValueError, IndexError):
            return False

    def _grow(self, n: int) -> None:
        """Depth-tag SSBO sized for the biggest capture seen (5M -> 20 MB)."""
        if self._dep_n >= n:
            return
        if self.buf_dep is not None:
            self.buf_dep.release()
        self.buf_dep = self.ctx.buffer(reserve=n * 4)
        self._dep_n = n

    def _grow_colpre(self, groups: int) -> None:
        """Per-group digit counts: groups x DIGITS u32 (20M -> 2441 groups, 20 MB)."""
        if self._colpre_groups >= groups:
            return
        if self.buf_colpre is not None:
            self.buf_colpre.release()
        self.buf_colpre = self.ctx.buffer(reserve=groups * DIGITS * 4)
        self._colpre_groups = groups

    def _grow_pairs(self, n: int) -> None:
        """Ping-pong (key, index) arrays for the radix passes: 4 x n u32 (20M -> 320 MB)."""
        if self._pair_n >= n:
            return
        for name in ("buf_ka", "buf_kb", "buf_ia", "buf_ib"):
            old = getattr(self, name)
            if old is not None:
                old.release()
        self.buf_ka = self.ctx.buffer(reserve=n * 4)
        self.buf_kb = self.ctx.buffer(reserve=n * 4)
        self.buf_ia = self.ctx.buffer(reserve=n * 4)
        self.buf_ib = self.ctx.buffer(reserve=n * 4)
        self._pair_n = n

    # ------------------------------------------------------------------ core
    def sort_into(self, n: int, core_tex, w_core: int, model, view, dst,
                  cull=None, indirect=None, live=None) -> None:
        """Sort the first n splats of core_tex (RGBA32F center|alpha) far-first,
        writing the u32 permutation directly into dst (the instance order
        VBO, at least n*4 bytes).

        `cull` — the dict from viewport_splats.splat_cull_params — turns on the
        M6 visibility pass; splats the camera cannot see are tagged 0 and keep
        the CULL_SLOT value in the order buffer. Without it every splat sorts
        (M4 behaviour). When the dict also carries an `attr` texture (F3, see
        render/splatattr.py) the prep dispatch writes the per-splat draw
        attributes into it and the pass additionally rejects splats whose 2D
        covariance is degenerate (the fat vertex program's det guard).

        `indirect` (a 16-byte DrawArraysIndirect buffer, e.g. SplatGpu.buf_cmd)
        receives the survivor count as its instanceCount via the scan dispatch,
        so the draw itself is sized on the GPU: no readback, no stale cap.

        `live` (a u32 buffer, bit i = slot i is drawn; needs cull) restricts the
        sort to the slots a global atlas draw uses (render/splatatlas_gpu.py)."""
        if n == 0:
            return
        (live if live is not None else self.buf_live_none).bind_to_storage_buffer(binding=8)
        self._grow(n)
        sgroups = (n + GROUP - 1) // GROUP
        self._grow_colpre(sgroups)
        self._grow_pairs(n)
        self.buf_rng.bind_to_storage_buffer(binding=1)
        self.buf_start.bind_to_storage_buffer(binding=3)
        dst.bind_to_storage_buffer(binding=5)
        self.buf_dep.bind_to_storage_buffer(binding=6)
        cmd = indirect if indirect is not None else self.buf_cmd_default
        cmd.bind_to_storage_buffer(binding=7)
        self.buf_colpre.bind_to_storage_buffer(binding=14)
        self.buf_rng.write(np.array([0xFFFFFFFF, 0], "u4").tobytes())
        cmd.write(b"\x00\x00\x00\x00", offset=4)       # survivor count restarts at 0
        _barrier(self.ctx)                     # last frame's shader writes to
                                               # these SSBOs vs. this sort
        mv = np.asarray(view, "f4") @ np.asarray(model, "f4")
        mvb = np.ascontiguousarray(mv.T, "f4").tobytes()
        groups = (n + _LOCAL - 1) // _LOCAL
        core_tex.use(0)
        cs = self._cs_prep
        cs["n"].value = n
        cs["mv"].write(mvb)
        cs["u_core"].value = 0
        cs["u_w"].value = w_core
        cs["u_cull"].value = 1 if cull else 0
        cs["u_live"].value = 1 if live is not None else 0
        cs["u_shape"].value = 1
        attr = cull.get("attr") if cull else None
        cs["u_attr"].value = 3
        cs["u_attr_on"].value = 1 if attr is not None else 0
        cs["u_sh"].value = 2
        if attr is not None:
            attr.bind_to_image(3, read=False, write=True)
            cs["u_wa"].value = int(cull["w_attr"])
            cs["u_model"].write(np.ascontiguousarray(
                np.asarray(cull["model"], "f4").T, "f4").tobytes())
            cs["u_it"].write(np.ascontiguousarray(
                np.asarray(cull["model_it"], "f4").T, "f4").tobytes())
            cull["sh_tex"].use(2)
            cs["u_wsh"].value = int(cull["w_sh"])
            cs["u_shs"].value = int(cull.get("sh_stride", 16))    # full degree 3
            cs["u_shd"].value = int(cull.get("sh_degree", 3))
            cs["u_has_sh"].value = 1 if cull["has_sh"] else 0
            cs["u_cam_pos"].value = tuple(float(v) for v in cull["cam_pos"])
        else:
            core_tex.use(2)                         # any bound texture on unit 2
            cs["u_wa"].value = w_core               # branch dead: values free
            cs["u_model"].write(mvb)
            cs["u_it"].write(np.zeros(9, "f4").tobytes())   # mat3 uniform
            cs["u_wsh"].value = w_core
            cs["u_shs"].value = 1
            cs["u_shd"].value = 0
            cs["u_has_sh"].value = 0
            cs["u_cam_pos"].value = (0.0, 0.0, 0.0)
        if cull:
            cull["shape_tex"].use(1)
            cs["u_ws"].value = int(cull["w_shape"])
            cs["mvp"].write(np.ascontiguousarray(
                np.asarray(cull["mvp"], "f4").T, "f4").tobytes())
            cs["u_viewport"].value = tuple(float(v) for v in cull["viewport"])
            cs["u_focal"].value = tuple(float(v) for v in cull["focal"])
            cs["u_near"].value = float(cull.get("near", 0.05))
            cs["u_alpha_cut"].value = float(cull.get("alpha_cut", 0.008))
            cs["u_max_radius"].value = float(cull.get("max_radius", 512.0))
            cs["u_min_px"].value = float(cull.get("min_px", 0.5))
            cs["u_margin"].value = float(cull.get("margin", 1.0))
            cs["u_pad_px"].value = float(cull.get("pad_px", 0.0))
        else:
            core_tex.use(1)                         # u_shape unused: bind valid
            cs["u_ws"].value = w_core
            cs["mvp"].write(mvb)
            cs["u_viewport"].value = (1.0, 1.0)
            cs["u_focal"].value = (0.0, 0.0)
            cs["u_near"].value = -1e30
            cs["u_alpha_cut"].value = 0.0
            cs["u_max_radius"].value = 1e30
            cs["u_min_px"].value = 0.0
            cs["u_margin"].value = 1.0
            cs["u_pad_px"].value = 0.0
        cs.run(groups)
        _barrier(self.ctx)                     # dep[] must be visible
        self._cs_init["n"].value = n
        self.buf_ka.bind_to_storage_buffer(binding=9)
        self.buf_ia.bind_to_storage_buffer(binding=10)
        self._cs_init.run((n + 1023) // 1024)
        _barrier(self.ctx)                     # keys/indices/survivors visible
        src, dst_pair = (self.buf_ka, self.buf_ia), (self.buf_kb, self.buf_ib)
        for pass_no, shift in enumerate(PASS_SHIFTS):
            last = pass_no == len(PASS_SHIFTS) - 1
            if last:
                dst_pair = (None, dst)          # final pass writes the order VBO
            src[0].bind_to_storage_buffer(binding=9)
            src[1].bind_to_storage_buffer(binding=10)
            if dst_pair[0] is not None:
                dst_pair[0].bind_to_storage_buffer(binding=11)
                dst_pair[1].bind_to_storage_buffer(binding=12)
            self._cs_ghist["n"].value = n
            self._cs_ghist["shift"].value = shift
            self._cs_ghist.run(sgroups)
            _barrier(self.ctx)                 # per-group digit counts complete
            self._cs_colscan["ng"].value = sgroups
            self._cs_colscan.run(1)
            _barrier(self.ctx)                 # digit starts and colpre complete
            self._cs_scatter["n"].value = n
            self._cs_scatter["shift"].value = shift
            self._cs_scatter["final_pass"].value = 1 if last else 0
            self._cs_scatter.run(sgroups)
            _barrier(self.ctx)                 # this pass's output complete
            if not last:
                src, dst_pair = dst_pair, src
        _barrier(self.ctx, _BITS_DRAW)         # order VBO, cmd and attr visible to draw

    # --------------------------------------------------- test/compat helper
    def run_numpy(self, centers, model, view, core_tex=None, w_core=None,
                  cull=None, shape_tex=None, w_shape=None):
        """Returns the permutation as a numpy array (readback; test oracle
        comparisons only — the render path uses sort_into)."""
        n = len(centers)
        if n == 0:
            return np.zeros(0, "u4")
        own = core_tex is None
        if own:                              # pack a throwaway core texture
            packed = np.zeros((n, 4), "f4")
            packed[:, :3] = np.ascontiguousarray(centers, "f4")
            packed[:, 3] = 1.0
            w_core = w_core or (2048 if n <= 2048 else 16384)
            h_core = (n + w_core - 1) // w_core
            buf = np.zeros((h_core * w_core, 4), "f4")
            buf[:n] = packed
            core_tex = self.ctx.texture((w_core, h_core), 4, dtype="f4")
            core_tex.write(buf.tobytes())
        if cull is not None and shape_tex is None:
            shape_tex, w_shape = core_tex, w_core   # scale read from the same tex
            cull = dict(cull, shape_tex=shape_tex, w_shape=w_shape or w_core)
        if self._readback is None or n > self._readback_n:
            if self._readback is not None:
                self._readback.release()
            self._readback = self.ctx.buffer(reserve=n * 4)
            self._readback_n = n
        self._readback.write(np.full(n, CULL_SLOT, "u4").tobytes())
        self.sort_into(n, core_tex, w_core, model, view, self._readback, cull)
        out = np.frombuffer(self._readback.read(), "u4", count=n).copy()
        if own:
            core_tex.release()
        return out

    def release(self):
        for b in (self.buf_rng, self.buf_start, self.buf_colpre, self.buf_ka,
                  self.buf_kb, self.buf_ia, self.buf_ib,
                  self.buf_dep, self.buf_cmd_default, self.buf_live_none,
                  self._readback):
            if b is not None:
                try:
                    b.release()
                except Exception:
                    pass
        for cs in (self._cs_prep, self._cs_init, self._cs_ghist,
                   self._cs_colscan, self._cs_scatter):
            cs.release()
