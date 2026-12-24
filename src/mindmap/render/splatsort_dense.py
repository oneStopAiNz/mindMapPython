"""Dense survivor-sort pipeline (P1.5/P2 of redesignSplatRender.md).

The upstream supersplat-viewer shape: the prep pass both CULLS and COMPACTS —
every surviving splat atomically claims a dense rank, bakes its F3 attribute
texels at that rank, and tags its depth key. The radix then runs over the
GPU-side survivor count m (read from the indirect command's instanceCount
word), never the CPU-side span n: culled splats cost one early-out per
invocation, not a slot in every pass. The order buffer ends up holding
ATTRIBUTE ROWS, so the draw is four texelFetches with no sentinel tail.

GpuDenseSorter subclasses the proven legacy GpuSplatSorter (shared depth-tag,
key/index ping-pong, colpre and command buffers) and adds: the rank map
(binding 15), the prep's claim counter (rng word 2) and the dense shader
variants from splatsort_passes. Callers own the attribute texture: allocate
rows, watch m, grow (rows doubling is rare; overflow frames drop the excess
survivors instead of corrupting the draw).
"""

from __future__ import annotations

import numpy as np

from mindmap.render.splatattr import PREP_ATTR_BODY, PREP_ATTR_DECL, fade_array
from mindmap.render.splatsort_gpu import (GpuSplatSorter, _BITS_DRAW,
                                          _barrier)
from mindmap.render.splatsort_passes import (GHIST_D, GROUP, INIT_A, INIT_B,
                                             PASS_SHIFTS, SCAN_D, SCATTER_D)

_LOCAL = 128

# P6 stochastic: the draw needs no depth order (hardware depth test orders the
# opaque kept samples), so the radix chain is skipped. The order buffer is just
# the identity permutation of dense attribute ranks 0..m-1; this dispatch writes
# it GPU-side, bounded by the survivor count the scan landed in the indirect cmd.
_FILL_IDENTITY = """#version 430
layout(local_size_x = 128) in;
layout(std430, binding = 5) buffer O { uint o[]; } outp;
layout(std430, binding = 7) buffer C { uint c[4]; } cmd;
uniform int n;
void main() {
    uint gx = gl_GlobalInvocationID.x;
    if (gx >= uint(n) || gx >= cmd.c[1]) return;
    outp.o[gx] = gx;
}
"""

_PREP_D = """#version 430
layout(local_size_x = 128) in;
layout(std430, binding = 1) buffer R { uint r[4]; } rng;     // r[2] = claim ctr
layout(std430, binding = 6) buffer D { uint d[]; } dep;      // depth tag / 0
layout(std430, binding = 15) buffer K { uint r[]; } rk;      // splat -> attr row
uniform int n;
uniform int u_base;    // P2a: first slot of the live-window (1024-aligned)
uniform int u_rows;    // dense attribute row capacity (store guard)
uniform mat4 mv, mvp;
uniform sampler2D u_core, u_shape;
uniform int u_w, u_ws, u_cull, u_live;
layout(std430, binding = 8) buffer L { uint w[]; } live;     // 1 bit/slot
uniform vec2 u_viewport, u_focal;
uniform float u_near, u_alpha_cut, u_max_radius, u_min_px, u_margin, u_pad_px;
@ATTRD@
#define FADE_MAX 64
uniform int u_n_ranges;                   // cross-fade table, by atlas SLOT
uniform vec4 u_fade_ranges[FADE_MAX];
float slot_weight(int si) {               // binary search: range containing si
    if (u_n_ranges <= 0) return 1.0;
    int lo = 0, hi = u_n_ranges - 1;
    while (lo < hi) {
        int mi = (lo + hi) / 2;
        if (float(si) >= u_fade_ranges[mi].y) lo = mi + 1; else hi = mi;
    }
    vec4 fr = u_fade_ranges[lo];
    return (float(si) >= fr.x && float(si) < fr.y) ? fr.z : 1.0;
}
uniform int u_keep;    // 1: a later model group, leave other groups' tags alone
uniform vec4 u_bake_tone;                 // brightness, gamma, contrast, saturation
vec3 bake_tone(vec3 c) {                  // FRAG_SPLAT's u_tone chain, per splat
    if (u_bake_tone == vec4(1.0)) return c;
    c = (c * u_bake_tone.x - 0.5) * u_bake_tone.z + 0.5;
    c = pow(max(c, vec3(0.0)), vec3(1.0 / max(u_bake_tone.y, 0.01)));
    c = mix(vec3(dot(c, vec3(0.2126, 0.7152, 0.0722))), c, u_bake_tone.w);
    return max(c, vec3(0.0));
}
uint sortable(float f) {
    uint b = floatBitsToInt(f);
    return (b & 0x80000000u) != 0u ? ~b : (b | 0x80000000u);
}
void main() {
    int gx = int(gl_GlobalInvocationID.x);     // NOT x/y/z/r: PREP_ATTR_BODY
    if (gx >= n) return;                        // declares those at fn scope
    int i = u_base + gx;                        // absolute slot (P2a window)
    if (u_keep == 0) dep.d[i] = 0u;           // reset: INIT gathers nonzero
    // live-mask reject FIRST (P2a): dead gaps inside the window cost one
    // word read, not a projection attempt + bake. The window contains every
    // live range, so nothing that could survive is skipped by the offset.
    if (u_live != 0 && ((live.w[i >> 5] >> (i & 31)) & 1u) == 0u) return;
    dep.d[i] = 0u;                            // own slot: always reset
    vec4 core = texelFetch(u_core, ivec2(i % u_w, i / u_w), 0);
    float d = -((mv[0][2]*core.x + mv[1][2]*core.y + mv[2][2]*core.z)
                + mv[3][2]);
    bool keep = u_cull == 0;
    if (!keep && d > u_near && core.w >= u_alpha_cut) {
        int k = i * 3 + 1;                  // shape texel 1: scale
        vec4 sd = texelFetch(u_shape, ivec2(k % u_ws, k / u_ws), 0);
        vec3 scl = vec3(length(mv[0].xyz), length(mv[1].xyz),
                        length(mv[2].xyz));
        float smax = max(sd.x * scl.x, max(sd.y * scl.y, sd.z * scl.z));
        float rpx = min(2.6 * smax * u_focal.x / max(d, 1e-6), u_max_radius);
        vec4 cp = mvp * vec4(core.xyz, 1.0);
        float mg = u_margin * rpx + u_pad_px;
        keep = rpx >= u_min_px
            && abs(cp.x) <= d * (1.0 + 2.0 * mg / u_viewport.x)
            && abs(cp.y) <= d * (1.0 + 2.0 * mg / u_viewport.y);
    }
    if (!keep) return;
    // The cross-fade weight is baked HERE, the last place that knows the slot:
    // the draw only sees the dense row, which is claimed in arbitrary order.
    // Looking the slot table up by row dimmed unrelated splats, a different
    // set after every sort (shimmer while moving, dark patches at rest).
    core.w *= slot_weight(i);
    if (core.w < u_alpha_cut) return;
    // at_rank NOT "r": the spliced PREP_ATTR_BODY declares float r = quat.w
    // at function scope; a local named r would be shadowed by it (found the
    // hard way: every imageStore collapsed to lin == 4).
    uint at_rank = atomicAdd(rng.r[2], 1u);   // claim the dense attribute row
    rk.r[i] = at_rank;
    if (at_rank >= uint(u_rows)) return;      // overflow frame: NO tag, so
    float dq = max(d, 0.0);                   // INIT_A/B and the count skip it
@ATTR@
    dep.d[i] = floatBitsToInt(dq) | 0x80000000u;
    uint k = sortable(dq);
    atomicMin(rng.r[0], k);
    atomicMax(rng.r[1], k);
}
"""


class GpuDenseSorter(GpuSplatSorter):
    """Adds the dense chain to the legacy sorter (per-record path keeps using
    sort_into unchanged; one object serves both)."""

    def __init__(self, ctx):
        super().__init__(ctx)
        self._cs_prep_d = ctx.compute_shader(
            source=_PREP_D.replace("@ATTRD@", PREP_ATTR_DECL)
            .replace("@ATTR@", PREP_ATTR_BODY.replace("ATTR_DST", "at_rank")
                     .replace("ATTR_COL", "bake_tone")))
        self._cs_init_a = ctx.compute_shader(source=INIT_A)
        self._cs_scan_d = ctx.compute_shader(source=SCAN_D)
        self._cs_init_b = ctx.compute_shader(source=INIT_B)
        self._cs_ghist_d = ctx.compute_shader(source=GHIST_D)
        self._cs_scatter_d = ctx.compute_shader(source=SCATTER_D)
        self._cs_ident = ctx.compute_shader(source=_FILL_IDENTITY)
        self.buf_rng = ctx.buffer(
            np.array([0xFFFFFFFF, 0, 0, 0], "u4").tobytes())
        self.buf_rk = None
        self._rk_n = 0
        self.buf_cnt = None
        self._cnt_n = 0

    # ------------------------------------------------------------------ core
    def _grow_rk(self, n: int) -> None:
        if self._rk_n >= n:
            return
        if self.buf_rk is not None:
            self.buf_rk.release()
        self.buf_rk = self.ctx.buffer(reserve=n * 4)
        self._rk_n = n

    def _grow_cnt(self, blocks: int) -> None:
        if self._cnt_n >= blocks:
            return
        if self.buf_cnt is not None:
            self.buf_cnt.release()
        self.buf_cnt = self.ctx.buffer(reserve=blocks * 4)
        self._cnt_n = blocks

    def _bind_common_prep(self, cs, cull, core_tex, w_core, mvb, attr_tex,
                          w_attr):
        """Uniform state for the dense prep: the legacy sort_into's camera /
        cull / attr bundle minus the fat-path branches (dense always bakes)."""
        cs["n"].value = int(cull["n"])
        cs["mv"].write(np.ascontiguousarray(
            np.asarray(mvb, "f4").T, "f4").tobytes())
        cs["mvp"].write(np.ascontiguousarray(
            np.asarray(cull["mvp"], "f4").T, "f4").tobytes())
        core_tex.use(0)
        cs["u_core"].value = 0
        cs["u_w"].value = int(w_core)
        cull["shape_tex"].use(1)
        cs["u_shape"].value = 1
        cs["u_ws"].value = int(cull["w_shape"])
        cs["u_cull"].value = 1
        cs["u_live"].value = 1
        cs["u_viewport"].value = tuple(float(v) for v in cull["viewport"])
        cs["u_focal"].value = tuple(float(v) for v in cull["focal"])
        cs["u_near"].value = float(cull.get("near", 0.05))
        cs["u_alpha_cut"].value = float(cull.get("alpha_cut", 0.008))
        cs["u_max_radius"].value = float(cull.get("max_radius", 512.0))
        cs["u_min_px"].value = float(cull.get("min_px", 0.5))
        cs["u_margin"].value = float(cull.get("margin", 1.0))
        cs["u_pad_px"].value = float(cull.get("pad_px", 0.0))
        used, table = fade_array(cull.get("fades") or ())
        cs["u_n_ranges"].value = used
        cs["u_fade_ranges"].write(table.tobytes())
        attr_tex.bind_to_image(3, read=False, write=True)
        cs["u_attr"].value = 3
        cs["u_wa"].value = int(w_attr)
        cs["u_model"].write(np.ascontiguousarray(
            np.asarray(cull["model"], "f4").T, "f4").tobytes())
        cs["u_it"].write(np.ascontiguousarray(
            np.asarray(cull["model_it"], "f4").T, "f4").tobytes())
        cull["sh_tex"].use(2)
        cs["u_sh"].value = 2
        cs["u_wsh"].value = int(cull["w_sh"])
        cs["u_shs"].value = int(cull.get("sh_stride", 16))
        cs["u_shd"].value = int(cull.get("sh_degree", 3))
        cs["u_has_sh"].value = 1 if cull["has_sh"] else 0
        cs["u_cam_pos"].value = tuple(float(v) for v in cull["cam_pos"])
        cs["u_bake_tone"].value = tuple(
            float(v) for v in cull.get("tone", (1.0, 1.0, 1.0, 1.0)))

    def _run_prep(self, n, base, core_tex, w_core, view, model, cull, live,
                  attr_tex, w_attr, rows, extra):
        """Cull + compact + bake, once per model group. The first group's window
        [base, base+n) must cover every group: it also clears the depth tags.
        ``extra`` groups (dicts n/base/model/cull/live, slots disjoint from all
        others) then add their survivors to the same dense rows, so whatever
        follows sees one splat set, whichever asset a splat came from."""
        cs = self._cs_prep_d
        groups = [{"n": n, "base": base, "model": model, "cull": cull,
                   "live": live}, *extra]
        for k, g in enumerate(groups):
            mv = np.asarray(view, "f4") @ np.asarray(g["model"], "f4")
            g["live"].bind_to_storage_buffer(binding=8)
            self._bind_common_prep(cs, {**g["cull"], "n": g["n"]}, core_tex,
                                   w_core, mv, attr_tex, w_attr)
            cs["u_attr_on"].value = 1           # the bake is the point
            cs["u_rows"].value = int(rows)
            cs["u_base"].value = int(g["base"])
            cs["u_keep"].value = 1 if k else 0
            cs.run((g["n"] + _LOCAL - 1) // _LOCAL)
            _barrier(self.ctx)

    def sort_dense(self, n: int, core_tex, w_core: int, model, view, dst,
                   cull, indirect, live, attr_tex, w_attr: int,
                   rows: int, base: int = 0, most: int | None = None,
                   extra=()) -> None:
        """Dense variant of sort_into: bakes attributes for the survivors of
        the cull into attr_tex (rows x w_attr packed RGBA32F — 2 texels, the P2c
        32 B row — per survivor)
        and writes the survivor rows, far-first, into dst. `indirect` receives
        the survivor count as its instanceCount. Returns nothing; read
        indirect word 1 (async) to size `rows` growth.

        P2a: the prep + INIT dispatches cover the live-window [base, base+n)
        — an aligned span around the sorted slot ranges — instead of the
        whole address space 0..span. dep/rk stay absolute-slot indexed
        (grown to base+n); cnt/ka/ia and the radix stay in window/dense-rank
        space, so the deterministic compaction is unchanged.

        ``most``: an upper bound on the survivors (the live splats in the
        window). The radix passes are sized by it, not by the window: a small
        drawn set scattered over a big atlas otherwise pays for the gaps.

        ``extra``: further model groups sorted together with this one
        (``_run_prep``); [base, base+n) and ``most`` must cover them too."""
        if n == 0:
            return
        self._grow(base + n)                 # dep is ABSOLUTE-slot indexed
        self._grow_rk(base + n)
        self._grow_cnt((n + 1023) // 1024)
        pairs = max(1, n if most is None else min(n, int(most)))
        sgroups = (pairs + GROUP - 1) // GROUP
        self._grow_colpre(sgroups)
        self._grow_pairs(pairs)
        self.buf_rng.bind_to_storage_buffer(binding=1)
        self.buf_start.bind_to_storage_buffer(binding=3)
        dst.bind_to_storage_buffer(binding=5)
        self.buf_dep.bind_to_storage_buffer(binding=6)
        indirect.bind_to_storage_buffer(binding=7)
        self.buf_colpre.bind_to_storage_buffer(binding=14)
        self.buf_rk.bind_to_storage_buffer(binding=15)
        self.buf_rng.write(np.array([0xFFFFFFFF, 0, 0, 0], "u4").tobytes())
        indirect.write(b"\x00\x00\x00\x00", offset=4)   # survivor count restarts
        _barrier(self.ctx)

        self._run_prep(n, base, core_tex, w_core, view, model, cull, live,
                       attr_tex, w_attr, rows, extra)

        # deterministic compaction: count per block, scan the bases (clamped
        # survivor total lands in the indirect count), place by index order —
        # equal depths gather identically EVERY sort (flicker fix)
        self.buf_cnt.bind_to_storage_buffer(binding=16)
        self.buf_ka.bind_to_storage_buffer(binding=9)
        self.buf_ia.bind_to_storage_buffer(binding=10)
        s1024 = (n + 1023) // 1024
        self._cs_init_a["n"].value = n
        self._cs_init_a["u_base"].value = int(base)
        self._cs_init_a.run(s1024)
        _barrier(self.ctx)
        self._cs_scan_d["nb"].value = s1024
        self._cs_scan_d["u_rows"].value = int(rows)
        self._cs_scan_d.run(1)
        _barrier(self.ctx)
        self._cs_init_b["n"].value = n
        self._cs_init_b["u_base"].value = int(base)
        self._cs_init_b.run(s1024)
        _barrier(self.ctx)

        src, dst_pair = (self.buf_ka, self.buf_ia), (self.buf_kb, self.buf_ib)
        for pass_no, shift in enumerate(PASS_SHIFTS):
            last = pass_no == len(PASS_SHIFTS) - 1
            if last:
                dst_pair = (None, dst)
            src[0].bind_to_storage_buffer(binding=9)
            src[1].bind_to_storage_buffer(binding=10)
            if dst_pair[0] is not None:
                dst_pair[0].bind_to_storage_buffer(binding=11)
                dst_pair[1].bind_to_storage_buffer(binding=12)
            self._cs_ghist_d["shift"].value = shift
            self._cs_ghist_d.run(sgroups)
            _barrier(self.ctx)
            self._cs_colscan["ng"].value = sgroups
            self._cs_colscan.run(1)
            _barrier(self.ctx)
            self._cs_scatter_d["shift"].value = shift
            self._cs_scatter_d["final_pass"].value = 1 if last else 0
            self._cs_scatter_d.run(sgroups)
            _barrier(self.ctx)
            if not last:
                src, dst_pair = dst_pair, src
        _barrier(self.ctx, _BITS_DRAW)   # order, cmd and the baked attr visible

    def compact_only(self, n, core_tex, w_core, model, view, dst, cull,
                     indirect, live, attr_tex, w_attr, rows, base=0,
                     capacity=None, extra=()):
        """P6 stochastic sort-free path: prep (cull + compact + bake the attr
        rows by claimed rank) + the count scan, then an IDENTITY order buffer
        (ranks 0..m-1). No INIT_B gather, no radix — the opaque depth-tested
        stochastic draw orders splats in hardware, so no depth permutation is
        needed. ``capacity`` sizes the identity fill (the order buffer length)."""
        if n == 0:
            return
        self._grow(base + n)
        self._grow_rk(base + n)
        self._grow_cnt((n + 1023) // 1024)
        self.buf_rng.bind_to_storage_buffer(binding=1)
        dst.bind_to_storage_buffer(binding=5)
        self.buf_dep.bind_to_storage_buffer(binding=6)
        indirect.bind_to_storage_buffer(binding=7)
        self.buf_rk.bind_to_storage_buffer(binding=15)
        self.buf_rng.write(np.array([0xFFFFFFFF, 0, 0, 0], "u4").tobytes())
        indirect.write(b"\x00\x00\x00\x00", offset=4)
        _barrier(self.ctx)
        self._run_prep(n, base, core_tex, w_core, view, model, cull, live,
                       attr_tex, w_attr, rows, extra)
        self.buf_cnt.bind_to_storage_buffer(binding=16)
        s1024 = (n + 1023) // 1024
        self._cs_init_a["n"].value = n
        self._cs_init_a["u_base"].value = int(base)
        self._cs_init_a.run(s1024)
        _barrier(self.ctx)
        self._cs_scan_d["nb"].value = s1024
        self._cs_scan_d["u_rows"].value = int(rows)
        self._cs_scan_d.run(1)
        _barrier(self.ctx)
        cap = int(capacity if capacity is not None else rows)
        self._cs_ident["n"].value = cap
        self._cs_ident.run((cap + _LOCAL - 1) // _LOCAL)
        _barrier(self.ctx, _BITS_DRAW)

    def release(self):
        super().release()
        for name in ("buf_rk", "buf_cnt"):
            b = getattr(self, name)
            if b is not None:
                try:
                    b.release()
                except Exception:               # noqa: BLE001
                    pass
            setattr(self, name, None)
