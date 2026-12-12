"""GL 4.3 compute splat depth-sorter (splat plan M4).

GpuSplatSorter produces the same far-first uint32 draw permutation as
render.splatsort.sort_order, but ON THE GPU: a 5M-splat capture re-sorts
during orbit without ever touching the main thread (the CPU sorter costs
~90 ms of UI-blocking time at that size). Algorithm: 1024-bucket counting
sort — minmax pass, shared-memory histograms, one-workgroup Hillis-Steele
scan, atomic scatter. Non-stable within a bucket, which is fine: equal-depth
splats are interchangeable for painter-order blending (bucket width is
scene-extent/1024, sub-visual for soft splats).

Centers are read via texelFetch from the SAME RGBA32F core texture the
splat vertex program uses (vec4 = center.xyz|alpha) — zero per-frame
uploads; a sort is 4 dispatches plus a device-side copy_buffer into the
instance order VBO. Callers must keep the texture bound; only unit 0 is used.

Requires GL >= 4.3; the caller probes and keeps the CPU sorter as fallback
(app/viewport_splats.py). GLSL traps handled: atomic* first args must be
lvalues (buffer members), so min/max run on the sortable-uint float encoding
(sign-flip mapping); intBitsToFloat takes int; local_size_x must be a
literal constant.
"""

from __future__ import annotations

import numpy as np

import moderngl

_BUCKETS = 1024
_LOCAL = 128

_COMMON = """
uniform int n; uniform mat4 mv; uniform sampler2D u_core; uniform int u_w;
uint sortable(float f) {                 // monotonic float->uint ordering
    uint b = floatBitsToInt(f);
    return (b & 0x80000000u) != 0u ? ~b : (b | 0x80000000u);
}
uint unsortable(uint k) {
    return (k & 0x80000000u) != 0u ? (k & 0x7FFFFFFFu) : ~k;
}
float depth_of(int i) {
    vec3 c = texelFetch(u_core, ivec2(i % u_w, i / u_w), 0).xyz;
    // row 2 of view*model (GLSL mat4 indexes [col][row]):
    return -((mv[0][2]*c.x + mv[1][2]*c.y + mv[2][2]*c.z) + mv[3][2]);
}
int far_bucket(float d, float lo, float hi) {
    float b = clamp((d - lo) / max(hi - lo, 1e-6) * @MAXB@.0, 0.0, @MAXB@.0);
    return @MAXB@ - int(b);              // far-first key
}
""".replace("@MAXB@", str(_BUCKETS - 1))

_CS_MINMAX = """#version 430
layout(local_size_x = 128) in;
layout(std430, binding = 1) buffer R { uint r[2]; } rng;
""" + _COMMON + """
void main() {
    int i = int(gl_GlobalInvocationID.x);
    if (i >= n) return;
    uint k = sortable(depth_of(i));
    atomicMin(rng.r[0], k);
    atomicMax(rng.r[1], k);
}
"""

_CS_HIST = """#version 430
layout(local_size_x = 128) in;
layout(std430, binding = 1) buffer R { uint r[2]; } rng;
layout(std430, binding = 2) buffer H { uint h[1024]; } hist;
""" + _COMMON + """
shared uint sh[1024];
void main() {
    for (int z = 0; z < 1024; z += 128) sh[int(gl_LocalInvocationID.x) + z] = 0u;
    barrier();
    int i = int(gl_GlobalInvocationID.x);
    if (i < n) {
        float lo = intBitsToFloat(int(unsortable(rng.r[0])));
        float hi = intBitsToFloat(int(unsortable(rng.r[1])));
        atomicAdd(sh[far_bucket(depth_of(i), lo, hi)], 1u);
    }
    barrier();
    for (int k = 0; k < 1024; k += 128) {
        int b = int(gl_LocalInvocationID.x) + k;
        if (sh[b] > 0u) atomicAdd(hist.h[b], sh[b]);
    }
}
"""

_CS_SCAN = """#version 430
layout(local_size_x = 1024) in;
layout(std430, binding = 2) buffer H { uint h[1024]; } hist;
layout(std430, binding = 3) buffer S { uint s[1024]; } start;
shared uint sh[1024];
void main() {
    int i = int(gl_LocalInvocationID.x);
    sh[i] = hist.h[i];
    barrier();
    for (int off = 1; off < 1024; off <<= 1) {
        uint v = (i >= off) ? sh[i - off] : 0u;
        barrier();
        sh[i] += v;
        barrier();
    }
    start.s[i] = sh[i] - hist.h[i];      // exclusive prefix
}
"""

_CS_SCATTER = """#version 430
layout(local_size_x = 128) in;
layout(std430, binding = 1) buffer R { uint r[2]; } rng;
layout(std430, binding = 3) buffer S { uint s[1024]; } start;
layout(std430, binding = 4) buffer U { uint c[1024]; } cur;
layout(std430, binding = 5) buffer O { uint o[]; } outp;
""" + _COMMON + """
void main() {
    int i = int(gl_GlobalInvocationID.x);
    if (i >= n) return;
    float lo = intBitsToFloat(int(unsortable(rng.r[0])));
    float hi = intBitsToFloat(int(unsortable(rng.r[1])));
    int fb = far_bucket(depth_of(i), lo, hi);
    outp.o[start.s[fb] + atomicAdd(cur.c[fb], 1u)] = uint(i);
}
"""


class GpuSplatSorter:
    """One pipeline for the whole viewport; stateless across payloads —
    the caller's destination VBO is bound as the scatter output (SSBO
    binding 5) so the permutation lands IN the instance buffer, GPU-side,
    with no CPU round trip. Writing a VBO via compute then reading it as a
    vertex attribute is core-GL legal (same buffer object)."""

    def __init__(self, ctx: moderngl.Context):
        self.ctx = ctx
        self._cs_minmax = ctx.compute_shader(source=_CS_MINMAX)
        self._cs_hist = ctx.compute_shader(source=_CS_HIST)
        self._cs_scan = ctx.compute_shader(source=_CS_SCAN)
        self._cs_scatter = ctx.compute_shader(source=_CS_SCATTER)
        self.buf_rng = ctx.buffer(np.array([0xFFFFFFFF, 0], "u4").tobytes())
        self.buf_hist = ctx.buffer(np.zeros(_BUCKETS, "u4").tobytes())
        self.buf_start = ctx.buffer(np.zeros(_BUCKETS, "u4").tobytes())
        self.buf_cur = ctx.buffer(np.zeros(_BUCKETS, "u4").tobytes())
        self._readback = None
        self._readback_n = 0

    @staticmethod
    def supported(ctx) -> bool:
        try:                                     # "4.3.0 NVIDIA ..." / "3.3.0"
            parts = str(ctx.info["GL_VERSION"]).split(" ")[0].split(".")
            return (int(parts[0]), int(parts[1])) >= (4, 3)
        except (KeyError, ValueError, IndexError):
            return False

    # ------------------------------------------------------------------ core
    def sort_into(self, n: int, core_tex, w_core: int, model, view, dst) -> None:
        """Sort the first n splats of core_tex (RGBA32F center|alpha) far-first,
        writing the u32 permutation directly into dst (the instance order
        VBO, at least n*4 bytes)."""
        if n == 0:
            return
        self.buf_rng.bind_to_storage_buffer(binding=1)
        self.buf_hist.bind_to_storage_buffer(binding=2)
        self.buf_start.bind_to_storage_buffer(binding=3)
        self.buf_cur.bind_to_storage_buffer(binding=4)
        dst.bind_to_storage_buffer(binding=5)
        self.buf_rng.write(np.array([0xFFFFFFFF, 0], "u4").tobytes())
        self.buf_hist.write(np.zeros(_BUCKETS, "u4").tobytes())
        self.buf_cur.write(np.zeros(_BUCKETS, "u4").tobytes())
        mv = np.asarray(view, "f4") @ np.asarray(model, "f4")
        mvb = np.ascontiguousarray(np.asarray(mv, "f4").T, "f4").tobytes()
        groups = (n + _LOCAL - 1) // _LOCAL
        core_tex.use(0)
        for cs in (self._cs_minmax, self._cs_hist, self._cs_scatter):
            cs["n"].value = n
            cs["mv"].write(mvb)
            cs["u_core"].value = 0
            cs["u_w"].value = w_core
        self._cs_minmax.run(groups)
        self._cs_hist.run(groups)
        self._cs_scan.run(1)
        self._cs_scatter.run(groups)

    # --------------------------------------------------- test/compat helper
    def run_numpy(self, centers, model, view, core_tex=None, w_core=None):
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
            w_core = 2048 if n <= 2048 else 16384
            h_core = (n + w_core - 1) // w_core
            buf = np.zeros((h_core * w_core, 4), "f4")
            buf[:n] = packed
            core_tex = self.ctx.texture((w_core, h_core), 4, dtype="f4")
            core_tex.write(buf.tobytes())
        if self._readback is None or n > self._readback_n:
            if self._readback is not None:
                self._readback.release()
            self._readback = self.ctx.buffer(None, reserve=n * 4)
            self._readback_n = n
        self.sort_into(n, core_tex, w_core, model, view, self._readback)
        out = np.frombuffer(self._readback.read(), "u4", count=n).copy()
        if own:
            core_tex.release()
        return out

    def release(self):
        for b in (self.buf_rng, self.buf_hist, self.buf_start, self.buf_cur,
                  self._readback):
            if b is not None:
                try:
                    b.release()
                except Exception:
                    pass
        for cs in (self._cs_minmax, self._cs_hist, self._cs_scan,
                   self._cs_scatter):
            cs.release()
