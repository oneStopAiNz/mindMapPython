"""GLSL passes of the exact, deterministic GPU splat sorter (render/splatsort_gpu.py).

The sort is an LSD radix sort on the full 32-bit depth key, three stable
passes of 11 bits (2048 digits). The earlier single pass used 1024 depth
buckets over the scene's depth range, so splats within one bucket came out in
index order instead of depth order. On flat walls and ground, where neighbours
sit at almost the same depth, that error flips blend order and shows as
flicker whenever the bucket edges move. An exact key removes the quantization
and the moving edges.

Every pass is a two-level stable counting sort:
  ghist    one workgroup per GROUP (8192) entries: counts each digit of its
           group into colpre[group][digit]. Integer counts, order-free.
  colscan  one workgroup: turns colpre into per-group prefixes per digit (in
           place) and the exclusive scan of the digit totals into start[].
  scatter  one workgroup per GROUP entries: sorts the group's (digit, local
           position) keys in shared memory (bitonic) so equal digits sit
           together in position order, and writes each entry to
           start[d] + colpre[group][d] + rank_in_group. Stable by construction.

Keys: depth is >= 0, so sortable(depth) = bits | 0x80000000 is monotonic, and
the prep tag dep[i] equals that value for a drawable splat. Ascending ~key is
far-first. A culled splat has tag 0, i.e. key 0xFFFFFFFF, which sorts last.

Ping-pong: init writes (key, index) into buffer A, pass 0 A->B, pass 1 B->A,
and pass 2 A->order (the instance VBO), skipping culled entries so the tail
keeps the CULL_SLOT sentinel written by prep.

GROUP is 8192 (8 keys per thread at local size 1024); the shared key array is
32 KB, within the 48 KB shared limit every target GPU offers.

DENSE variants (INIT_D / GHIST_D / SCATTER_D + splatsort_dense.py's prep —
P1.5/P2 of redesignSplatRender.md, the upstream projector-cache shape): the
prep dispatch compacts survivors to rank-indexed attr rows + dep/rk tags,
INIT_D gathers [0, m) while counting m into the indirect command, and the
three sort passes read m FROM THE COMMAND BUFFER and early-out past it — the
radix touches survivors only, never the culled tail of the span. No sentinel
pre-fill: the draw's instanceCount bounds the order buffer exactly.
"""

from __future__ import annotations

DIGITS = 2048
GROUP = 8192
PASS_SHIFTS = (0, 11, 22)

INIT = """#version 430
layout(local_size_x = 1024) in;
layout(std430, binding = 6) buffer D { uint d[]; } dep;
layout(std430, binding = 9) buffer KA { uint k[]; } ka;
layout(std430, binding = 10) buffer IA { uint v[]; } ia;
layout(std430, binding = 7) buffer C { uint c[4]; } cmd;   // DrawArraysIndirect
uniform int n;
void main() {
    uint i = gl_GlobalInvocationID.x;
    if (i >= uint(n)) return;
    uint t = dep.d[i];
    ka.k[i] = (t == 0u) ? 0xFFFFFFFFu : ~t;
    ia.v[i] = i;
    if (t != 0u) atomicAdd(cmd.c[1], 1u);                 // survivors
}
"""

GHIST = """#version 430
layout(local_size_x = 1024) in;
layout(std430, binding = 9) buffer KA { uint k[]; } ka;
layout(std430, binding = 14) buffer C { uint c[]; } colpre;
uniform int n;
uniform uint shift;
shared uint sh[2048];
void main() {
    uint t = gl_LocalInvocationID.x;
    uint g = gl_WorkGroupID.x;
    sh[t] = 0u;
    sh[t + 1024u] = 0u;
    barrier();
    uint base = g * 8192u;
    for (uint k = 0u; k < 8u; k++) {
        uint i = base + t + k * 1024u;
        if (i < uint(n)) atomicAdd(sh[(ka.k[i] >> shift) & 2047u], 1u);
    }
    barrier();
    colpre.c[g * 2048u + t] = sh[t];
    colpre.c[g * 2048u + t + 1024u] = sh[t + 1024u];
}
"""

COLSCAN = """#version 430
layout(local_size_x = 1024) in;
layout(std430, binding = 14) buffer C { uint c[]; } colpre;
layout(std430, binding = 3) buffer S { uint s[]; } start;
uniform int ng;
shared uint sh[1024];
void main() {
    int t = int(gl_LocalInvocationID.x);
    uint a = 0u;                                          // digit 2t
    uint b = 0u;                                          // digit 2t+1
    for (int g = 0; g < ng; g++) {
        uint i0 = uint(g) * 2048u + uint(2 * t);
        uint v0 = colpre.c[i0];
        uint v1 = colpre.c[i0 + 1u];
        colpre.c[i0] = a;                                 // exclusive over groups
        colpre.c[i0 + 1u] = b;
        a += v0;
        b += v1;
    }
    sh[t] = a + b;
    barrier();
    for (int off = 1; off < 1024; off <<= 1) {
        uint v = (t >= off) ? sh[t - off] : 0u;
        barrier();
        sh[t] += v;
        barrier();
    }
    uint excl = sh[t] - (a + b);
    start.s[2 * t] = excl;
    start.s[2 * t + 1] = excl + a;
}
"""

SCATTER = """#version 430
layout(local_size_x = 1024) in;
layout(std430, binding = 9) buffer KA { uint k[]; } ka;
layout(std430, binding = 10) buffer IA { uint v[]; } ia;
layout(std430, binding = 11) buffer KB { uint k[]; } kb;
layout(std430, binding = 12) buffer IB { uint v[]; } ib;
layout(std430, binding = 5) buffer O { uint o[]; } outp;
layout(std430, binding = 3) buffer S { uint s[]; } start;
layout(std430, binding = 14) buffer C { uint c[]; } colpre;
uniform int n;
uniform uint shift;
uniform int final_pass;
shared uint key[8192];
shared int first[2048];
void main() {
    uint t = gl_LocalInvocationID.x;
    uint g = gl_WorkGroupID.x;
    uint base = g * 8192u;
    for (uint k = 0u; k < 8u; k++) {
        uint j = t + k * 1024u;
        uint i = base + j;
        key[j] = (i < uint(n))
            ? ((((ka.k[i] >> shift) & 2047u) << 13) | j)
            : 0xFFFFFFFFu;
    }
    barrier();
    for (uint kk = 2u; kk <= 8192u; kk <<= 1) {
        for (uint jj = kk >> 1; jj > 0u; jj >>= 1) {
            for (uint q = 0u; q < 4u; q++) {
                uint p = t + q * 1024u;
                uint i = (p / jj) * (jj << 1) + (p % jj);
                uint ixj = i + jj;
                uint a = key[i];
                uint b = key[ixj];
                bool up = (i & kk) == 0u;
                if ((a > b) == up) { key[i] = b; key[ixj] = a; }
            }
            barrier();
        }
    }
    for (uint p = t; p < 8192u; p += 1024u) {
        uint kv = key[p];
        if (kv == 0xFFFFFFFFu) continue;
        uint d = kv >> 13;
        if (p == 0u || (key[p - 1u] >> 13) != d) first[d] = int(p);
    }
    barrier();
    for (uint p = t; p < 8192u; p += 1024u) {
        uint kv = key[p];
        if (kv == 0xFFFFFFFFu) continue;
        uint d = kv >> 13;
        uint i = base + (kv & 8191u);
        if (final_pass == 1 && ka.k[i] == 0xFFFFFFFFu) continue;   // culled tail
        uint pos = start.s[d] + colpre.c[g * 2048u + d] + uint(int(p) - first[d]);
        if (final_pass == 1) {
            outp.o[pos] = ia.v[i];
        } else {
            kb.k[pos] = ka.k[i];
            ib.v[pos] = ia.v[i];
        }
    }
}
"""

# -------------------------------------------------------------------- dense
# P1.5/P2 dense chain (splatsort_dense.py drives these). Same two-level
# stable counting sort, but every pass is bounded by the GPU-side survivor
# count cmd.c[1] instead of the CPU-side span n: culled splats cost one
# early-out, not a radix slot.

INIT_A = """#version 430
layout(local_size_x = 1024) in;
layout(std430, binding = 6) buffer D { uint d[]; } dep;
layout(std430, binding = 15) buffer K { uint r[]; } rk;   // source splat -> attr row
layout(std430, binding = 16) buffer N { uint c[]; } cnt;  // survivors per block
uniform int n;
uniform int u_base;              // P2a: live-window start (1024-aligned)
shared uint sh[1024];
void main() {
    // Pass A: per-block survivor counts (exact gather positions come from
    // SCAN_D, so equal-depth ties keep index order EVERY sort — an atomic
    // arrival order made the blend of coplanar splats flicker per frame).
    // dep/rk are absolute-slot indexed; cnt is WINDOW-local (one block entry
    // per dispatched workgroup), which is what SCAN_D and INIT_B both read.
    uint t = gl_LocalInvocationID.x;
    uint g = gl_GlobalInvocationID.x;
    uint keep = (g < uint(n) && dep.d[uint(u_base) + g] != 0u) ? 1u : 0u;
    sh[t] = keep;
    barrier();
    if (t == 0u) {
        uint s = 0u;
        for (uint k = 0u; k < 1024u; k++) s += sh[k];
        cnt.c[gl_WorkGroupID.x] = s;
    }
}
"""

SCAN_D = """#version 430
layout(local_size_x = 1024) in;
layout(std430, binding = 16) buffer N { uint c[]; } cnt;
layout(std430, binding = 7) buffer C { uint c[4]; } cmd;
uniform int nb;
uniform int u_rows;            // clamp: never claim a gather slot past the cap
shared uint sh[1024];
shared uint total;
void main() {
    // single workgroup: exclusive scan of the block counts IN PLACE, the
    // (clamped) survivor total lands in the indirect instanceCount word
    int t = int(gl_LocalInvocationID.x);
    uint carry = 0u;
    for (int b0 = 0; b0 < nb; b0 += 1024) {
        int b = b0 + t;
        uint v = (b < nb) ? cnt.c[b] : 0u;
        sh[t] = v;
        barrier();
        for (int off = 1; off < 1024; off <<= 1) {
            uint x = (t >= off) ? sh[t - off] : 0u;
            barrier();
            sh[t] += x;
            barrier();
        }
        if (b < nb) cnt.c[b] = carry + sh[t] - v;
        if (t == 0) total = sh[1023];
        barrier();
        carry += total;
        barrier();
    }
    if (t == 0) cmd.c[1] = min(carry, uint(u_rows));
}
"""

INIT_B = """#version 430
layout(local_size_x = 1024) in;
layout(std430, binding = 6) buffer D { uint d[]; } dep;
layout(std430, binding = 15) buffer K { uint r[]; } rk;
layout(std430, binding = 16) buffer N { uint c[]; } cnt;
layout(std430, binding = 9) buffer KA { uint k[]; } ka;
layout(std430, binding = 10) buffer IA { uint v[]; } ia;
uniform int n;
uniform int u_rows;
uniform int u_base;              // P2a: live-window start (1024-aligned)
shared uint sh[1024];
void main() {
    // Pass B: deterministic per-block placement — a shared scan of the
    // survivor flags gives each kept splat its exact gather slot (block base
    // + local rank), so equal keys keep source-index order across frames.
    // dep/rk are absolute-slot indexed (window); ka/ia are dense ranks.
    uint t = gl_LocalInvocationID.x;
    uint g = gl_GlobalInvocationID.x;
    uint i = uint(u_base) + g;                   // absolute slot
    bool alive = g < uint(n);
    uint keep = (alive && dep.d[i] != 0u) ? 1u : 0u;
    sh[t] = keep;
    barrier();
    for (int off = 1; off < 1024; off <<= 1) {
        uint x = (t >= off) ? sh[t - off] : 0u;
        barrier();
        sh[t] += x;
        barrier();
    }
    if (!alive || keep == 0u) return;
    uint rank = sh[t] - keep;                   // exclusive local rank
    uint pos = cnt.c[gl_WorkGroupID.x] + rank;  // exclusive block base
    ka.k[pos] = ~dep.d[i];
    ia.v[pos] = rk.r[i];
}
"""

GHIST_D = """#version 430
layout(local_size_x = 1024) in;
layout(std430, binding = 9) buffer KA { uint k[]; } ka;
layout(std430, binding = 14) buffer C { uint c[]; } colpre;
layout(std430, binding = 7) buffer CC { uint c[4]; } cmd;
uniform uint shift;
shared uint sh[2048];
void main() {
    uint t = gl_LocalInvocationID.x;
    uint g = gl_WorkGroupID.x;
    uint m = cmd.c[1];                       // survivors counted by INIT_D
    sh[t] = 0u;
    sh[t + 1024u] = 0u;
    barrier();
    uint base = g * 8192u;
    if (base < m) {                          // groups past the head: zeros only
        for (uint k = 0u; k < 8u; k++) {
            uint i = base + t + k * 1024u;
            if (i < m) atomicAdd(sh[(ka.k[i] >> shift) & 2047u], 1u);
        }
    }
    barrier();
    colpre.c[g * 2048u + t] = sh[t];
    colpre.c[g * 2048u + t + 1024u] = sh[t + 1024u];
}
"""

SCATTER_D = """#version 430
layout(local_size_x = 1024) in;
layout(std430, binding = 9) buffer KA { uint k[]; } ka;
layout(std430, binding = 10) buffer IA { uint v[]; } ia;
layout(std430, binding = 11) buffer KB { uint k[]; } kb;
layout(std430, binding = 12) buffer IB { uint v[]; } ib;
layout(std430, binding = 5) buffer O { uint o[]; } outp;
layout(std430, binding = 3) buffer S { uint s[]; } start;
layout(std430, binding = 14) buffer C { uint c[]; } colpre;
layout(std430, binding = 7) buffer CC { uint c[4]; } cmd;
uniform uint shift;
uniform int final_pass;
shared uint key[8192];
shared int first[2048];
void main() {
    uint t = gl_LocalInvocationID.x;
    uint g = gl_WorkGroupID.x;
    uint m = cmd.c[1];
    uint base = g * 8192u;
    for (uint k = 0u; k < 8u; k++) {
        uint j = t + k * 1024u;
        uint i = base + j;
        key[j] = (i < m)
            ? ((((ka.k[i] >> shift) & 2047u) << 13) | j)
            : 0xFFFFFFFFu;
    }
    barrier();
    for (uint kk = 2u; kk <= 8192u; kk <<= 1) {
        for (uint jj = kk >> 1; jj > 0u; jj >>= 1) {
            for (uint q = 0u; q < 4u; q++) {
                uint p = t + q * 1024u;
                uint i = (p / jj) * (jj << 1) + (p % jj);
                uint ixj = i + jj;
                uint a = key[i];
                uint b = key[ixj];
                bool up = (i & kk) == 0u;
                if ((a > b) == up) { key[i] = b; key[ixj] = a; }
            }
            barrier();
        }
    }
    for (uint p = t; p < 8192u; p += 1024u) {
        uint kv = key[p];
        if (kv == 0xFFFFFFFFu) continue;
        uint d = kv >> 13;
        if (p == 0u || (key[p - 1u] >> 13) != d) first[d] = int(p);
    }
    barrier();
    for (uint p = t; p < 8192u; p += 1024u) {
        uint kv = key[p];
        if (kv == 0xFFFFFFFFu) continue;
        uint d = kv >> 13;
        uint i = base + (kv & 8191u);
        uint pos = start.s[d] + colpre.c[g * 2048u + d] + uint(int(p) - first[d]);
        if (final_pass == 1) {
            outp.o[pos] = ia.v[i];          // attribute row (dense)
        } else {
            kb.k[pos] = ka.k[i];
            ib.v[pos] = ia.v[i];
        }
    }
}
"""
