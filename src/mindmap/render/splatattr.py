"""F3 GPU attribute pre-pass: per-splat draw data + the numpy oracle.

The fat vertex program (render/splatshaders.py VERT_SPLAT) recomputes the
whole splat — covariance, 2D conic, eigen quad basis and the full SH-3 colour
— four times per splat (once per quad corner), each time through random
texelFetch access into the core/shape/SH textures. That vertex work measured
~10 ms per frame for a 3M-splat view on an RTX 2060 (scripts/bench_splat_fps.py
stage probe), the single biggest line item of the splat pass.

The GL 4.3 compute sorter (render/splatsort_gpu.py) already touches every
splat once in its prep dispatch, linearly through the same textures. This
module carries the GLSL chunks that extend that pass to also emit the final
draw attributes - clip pos, conic, quad basis, colour, alpha, fog distance -
into a per-payload RGBA32F attr texture (4 texels/splat, texel i*4+k). The
app then renders with VERT_SPLAT_ATTR, whose only per-vertex work is those
four fetches and a corner offset. Same maths, evaluated once per splat
instead of four times, in the coalesced access order the GPU is good at.

`attr_cpu` below is the numpy twin of the pack (like splatsort.visible_mask
is the twin of the cull test) — a test oracle, not a render path: the CPU
sort fallback keeps drawing with the fat vertex program.
"""

from __future__ import annotations

import numpy as np

from mindmap.render.splatpack import SH_COEFFS

#: RGBA32F texels written per splat (clip | conic+alpha | basis | color+fog)
TEX_ATTR = 4

#: prep-shader file-scope chunk: uniforms + the SH fetch helper. Spliced in
#: right after the shape sampler declaration of _CS_PREP.
PREP_ATTR_DECL = """
uniform mat4 u_model;
uniform mat3 u_it;
uniform vec3 u_cam_pos;
uniform int u_wsh, u_has_sh, u_wa, u_attr_on;
uniform int u_shs, u_shd;               // SH texels per splat, SH degree uploaded
uniform sampler2D u_sh;
uniform writeonly image2D u_attr;
vec3 sh_at_(int si, int j) {
    int lin = si * u_shs + j;
    return texelFetch(u_sh, ivec2(lin % u_wsh, lin / u_wsh), 0).rgb;
}
"""

#: prep-shader main-body chunk, spliced after the depth tag is computed and
#: BEFORE the minmax atomics: a det<=0 splat the vertex program would reject
#: must also vanish from the order buffer here (the fat pass degenerates it at
#: draw time; the slim pass would blit stale attributes for it instead).
#: Requires: core, d, dq, sd already fetched, keep == true.
PREP_ATTR_BODY = """
    if (u_attr_on == 1) {
        vec4 qq = texelFetch(u_shape, ivec2((i * 3) % u_ws, (i * 3) / u_ws), 0);
        vec4 sdt = texelFetch(u_shape, ivec2((i * 3 + 1) % u_ws,
                                             (i * 3 + 1) / u_ws), 0);
        vec4 cd = texelFetch(u_shape, ivec2((i * 3 + 2) % u_ws,
                                            (i * 3 + 2) / u_ws), 0);
        vec4 wp = u_model * vec4(core.xyz, 1.0);
        vec4 cvv = mv * vec4(core.xyz, 1.0);
        vec4 cp2 = mvp * vec4(core.xyz, 1.0);     // cull-branch cp is out of scope
        // computeCov3D, ported token-for-token from VERT_SPLAT:
        float r = qq.x, x = qq.y, y = qq.z, z = qq.w;
        mat3 R = mat3(vec3(1.0 - 2.0 * (y * y + z * z), 2.0 * (x * y - r * z),
                           2.0 * (x * z + r * y)),
                      vec3(2.0 * (x * y + r * z), 1.0 - 2.0 * (x * x + z * z),
                           2.0 * (y * z - r * x)),
                      vec3(2.0 * (x * z - r * y), 2.0 * (y * z + r * x),
                           1.0 - 2.0 * (x * x + y * y)));
        mat3 DS = mat3(vec3(sdt.x, 0.0, 0.0), vec3(0.0, sdt.y, 0.0),
                       vec3(0.0, 0.0, sdt.z));
        mat3 MS = DS * R;
        mat3 S3 = transpose(MS) * MS;
        vec3 w0 = vec3(mv[0][0], mv[1][0], mv[2][0]);
        vec3 w1 = vec3(mv[0][1], mv[1][1], mv[2][1]);
        vec3 w2 = vec3(mv[0][2], mv[1][2], mv[2][2]);
        vec3 T0 = u_focal.x * (w0 + cvv.x * w2 / dq) / dq;
        vec3 T1 = u_focal.y * (w1 + cvv.y * w2 / dq) / dq;
        float ca = dot(T0, S3 * T0) + 0.3;
        float cb = dot(T0, S3 * T1);
        float cc = dot(T1, S3 * T1) + 0.3;
        float det = ca * cc - cb * cb;
        if (det <= 1e-9) { dep.d[i] = 0u; return; }
        float mid = 0.5 * (ca + cc);
        float disc = sqrt(max(mid * mid - det, 0.0));
        float l1 = mid + disc, l2 = mid - disc;
        vec2 u1 = abs(cb) > 1e-6 ? normalize(vec2(cb, l1 - ca))
                                 : (ca >= cc ? vec2(1.0, 0.0) : vec2(0.0, 1.0));
        vec2 u2 = vec2(-u1.y, u1.x);
        float e1 = min(2.6 * sqrt(max(l1, 0.0)), u_max_radius);
        float e2 = min(2.6 * sqrt(max(l2, 0.0)), u_max_radius);
        // DC colour + SH bands (the VERT_SPLAT block, once per splat now)
        vec3 col = cd.rgb;
        if (u_has_sh == 1) {
            vec3 daw = normalize(wp.xyz - u_cam_pos);
            vec3 dai = u_it * daw;
            vec3 dir = normalize(vec3(dai.x, -dai.z, dai.y));
            float X = dir.x, Y = dir.y, Z = dir.z;
            float xx = X * X, yy = Y * Y, zz = Z * Z;
            float xy = X * Y, yz = Y * Z, xz = X * Z;
            const float C1 = 0.4886025111690151;
            col += vec3(-C1 * Y * sh_at_(i, 1).r + C1 * Z * sh_at_(i, 2).r
                        - C1 * X * sh_at_(i, 3).r,
                        -C1 * Y * sh_at_(i, 1).g + C1 * Z * sh_at_(i, 2).g
                        - C1 * X * sh_at_(i, 3).g,
                        -C1 * Y * sh_at_(i, 1).b + C1 * Z * sh_at_(i, 2).b
                        - C1 * X * sh_at_(i, 3).b);
            const float D0 = 1.0925484305920792, D1 = -1.0925484305920792;
            const float D2 = 0.31539156525252005, D4 = 0.5462742152960396;
            if (u_shd >= 2) {
                col += D0 * xy * sh_at_(i, 4) + D1 * yz * sh_at_(i, 5)
                     + D2 * (2.0 * zz - xx - yy) * sh_at_(i, 6)
                     + D1 * xz * sh_at_(i, 7) + D4 * (xx - yy) * sh_at_(i, 8);
            }
            const float E0 = -0.5900435899266435, E1 = 2.890611442640579;
            const float E2 = -0.4570457994644658, E3 = 0.3731763325901154;
            const float E5 = 1.4453057213202894;
            if (u_shd >= 3) {
                col += E0 * Y * (3.0 * xx - yy) * sh_at_(i, 9)
                     + E1 * xy * Z * sh_at_(i, 10)
                     + E2 * Y * (4.0 * zz - xx - yy) * sh_at_(i, 11)
                     + E3 * Z * (2.0 * zz - 3.0 * xx - 3.0 * yy) * sh_at_(i, 12)
                     + E2 * X * (4.0 * zz - xx - yy) * sh_at_(i, 13)
                     + E5 * Z * (xx - yy) * sh_at_(i, 14)
                     + E0 * X * (xx - 3.0 * yy) * sh_at_(i, 15);
            }
        }
        // ATTR_DST: source index i for the per-record bake, dense survivor
        // rank r for the atlas chain (splatsort_gpu / splatsort_dense).
        int lin = int(ATTR_DST) * 4;
        imageStore(u_attr, ivec2((lin + 0) % u_wa, (lin + 0) / u_wa), cp2);
        imageStore(u_attr, ivec2((lin + 1) % u_wa, (lin + 1) / u_wa),
                   vec4(vec3(cc, -cb, ca) / det, core.w));
        imageStore(u_attr, ivec2((lin + 2) % u_wa, (lin + 2) / u_wa),
                   vec4(e1 * u1, e2 * u2));
        imageStore(u_attr, ivec2((lin + 3) % u_wa, (lin + 3) / u_wa),
                   vec4(max(col, 0.0), length(wp.xyz - u_cam_pos)));
    }
"""


def attr_cpu(pl, model, view, mvp, focal_px, viewport_px, cam_pos,
             alpha_cut=0.008, near=0.05, max_radius=512.0, min_px=0.35,
             margin=2.0, sh_degree=3):
    """(attrs (n,4,4) f4, keep (n,) bool) — the numpy twin of the pre-pass.

    attrs[i][k] is texel i*4+k of the GPU attr texture (module docstring).
    Rows for culled splats are zero — the order buffer keeps them at
    CULL_SLOT, so nothing ever reads them. Float64 math then f32 store; tests
    compare against the GPU pack with a tolerance covering that (plus the
    fma/reassociation slop of the shader).
    """
    c = np.asarray(pl["center"], "f8")
    n = len(c)
    attrs = np.zeros((n, TEX_ATTR, 4), "f4")
    m = np.asarray(model, "f8")
    v = np.asarray(view, "f8")
    full = np.asarray(mvp, "f8") @ m
    mv = v @ m
    if n == 0:
        return attrs, np.zeros(0, bool)
    w = c @ m[:3, :3].T + m[:3, 3]
    cv = c @ mv[:3, :3].T + mv[:3, 3]
    cp = np.concatenate([c, np.ones((n, 1), "f8")], 1) @ full.T   # clip xyzw
    d = -cv[:, 2]
    a = np.asarray(pl["alpha"], "f8")
    keep = np.isfinite(d) & (d > near) & (a >= alpha_cut)
    if not keep.any():
        return attrs, keep
    s = np.asarray(pl["scale"], "f8")
    scl = np.linalg.norm(m[:3, :3], axis=0)
    smax = np.maximum.reduce([s[:, 0] * scl[0], s[:, 1] * scl[1],
                              s[:, 2] * scl[2]])
    fx, fy = float(focal_px[0]), float(focal_px[1])
    rpx = np.minimum(2.6 * smax * fx / np.maximum(d, 1e-6), float(max_radius))
    keep &= rpx >= float(min_px)
    mg = float(margin) * rpx
    mx = d + 2.0 * mg * d / float(viewport_px[0])
    my = d + 2.0 * mg * d / float(viewport_px[1])
    keep &= (np.abs(cp[:, 0]) <= mx) & (np.abs(cp[:, 1]) <= my)

    j = np.flatnonzero(keep)
    if j.size == 0:
        return attrs, keep
    q = np.asarray(pl["quat"], "f8")[j]
    sd = np.asarray(pl["scale"], "f8")[j]
    r, x, y, z = q[:, 0], q[:, 1], q[:, 2], q[:, 3]
    col0 = np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - r * z),
                     2 * (x * z + r * y)], -1)
    col1 = np.stack([2 * (x * y + r * z), 1 - 2 * (x * x + z * z),
                     2 * (y * z - r * x)], -1)
    col2 = np.stack([2 * (x * z - r * y), 2 * (y * z + r * x),
                     1 - 2 * (x * x + y * y)], -1)
    R = np.stack([col0, col1, col2], -1)             # [row][col]
    MS = R * sd[:, :, None]                          # DS @ R: row i scaled
    S3 = np.transpose(MS, (0, 2, 1)) @ MS
    w0, w1, w2 = mv[0, :3], mv[1, :3], mv[2, :3]
    dj = d[j]
    cvj = cv[j]
    T0 = fx * (w0 + cvj[:, 0:1] * w2 / dj[:, None]) / dj[:, None]
    T1 = fy * (w1 + cvj[:, 1:2] * w2 / dj[:, None]) / dj[:, None]
    ST0 = np.einsum("ki,kij->kj", T0, S3)
    ST1 = np.einsum("ki,kij->kj", T1, S3)
    ca = np.einsum("ki,ki->k", T0, ST0) + 0.3
    cb = np.einsum("ki,ki->k", T0, ST1)
    cc = np.einsum("ki,ki->k", T1, ST1) + 0.3
    det = ca * cc - cb * cb
    bad = det <= 1e-9
    keep[j[bad]] = False
    j = j[~bad]
    if j.size == 0:
        return attrs, keep
    ca, cb, cc, det = ca[~bad], cb[~bad], cc[~bad], det[~bad]
    mid = 0.5 * (ca + cc)
    disc = np.sqrt(np.maximum(mid * mid - det, 0.0))
    l1, l2 = mid + disc, mid - disc
    alt = np.where(ca >= cc, 1.0, 0.0)
    u1x = np.where(np.abs(cb) > 1e-6, cb, alt)
    u1y = np.where(np.abs(cb) > 1e-6, l1 - ca, 1.0 - alt)
    ln = np.sqrt(u1x * u1x + u1y * u1y)
    u1x, u1y = u1x / ln, u1y / ln
    u2x, u2y = -u1y, u1x
    e1 = np.minimum(2.6 * np.sqrt(np.maximum(l1, 0.0)), float(max_radius))
    e2 = np.minimum(2.6 * np.sqrt(np.maximum(l2, 0.0)), float(max_radius))

    col = np.asarray(pl["color"], "f8")[j].copy()
    shraw = pl.get("sh")
    if shraw is not None and pl.get("has_sh"):
        # pack_sh layout: 16 slots, coefficient j of f_rest in slot j (1..15),
        # slot 0 unused (DC lives in color) — mirror that here.
        per = np.asarray(shraw).shape[1] // 3
        shc = np.asarray(shraw, "f8").reshape(len(c), 3, per).transpose(0, 2, 1)
        shc = np.concatenate([np.zeros((len(c), 1, 3), "f8"), shc], 1)
        shc = shc[j]                                   # (k,16,3) coef-major
        # the GPU stores and evaluates only the configured degree (splatpack.sh_stride)
        shc[:, 1 + SH_COEFFS.get(sh_degree, 0):, :] = 0.0
        daw = w[j] - np.asarray(cam_pos, "f8")
        daw = daw / np.maximum(np.linalg.norm(daw, axis=1, keepdims=True), 1e-9)
        IT = np.transpose(np.linalg.inv(m[:3, :3]))
        dai = daw @ IT.T
        dirv = np.stack([dai[:, 0], -dai[:, 2], dai[:, 1]], -1)
        dirv = dirv / np.maximum(np.linalg.norm(dirv, axis=1, keepdims=True),
                                 1e-9)
        X, Y, Z = dirv[:, 0], dirv[:, 1], dirv[:, 2]
        xx, yy, zz = X * X, Y * Y, Z * Z
        xy, yz, xz = X * Y, Y * Z, X * Z
        C1 = 0.4886025111690151
        col += C1 * np.einsum("kj,kjc->kc", np.stack([-Y, Z, -X], -1),
                              shc[:, 1:4, :])         # bands 1..3 per channel
        D0, D1, D2, D4 = (1.0925484305920792, -1.0925484305920792,
                          0.31539156525252005, 0.5462742152960396)
        b2 = np.stack([D0 * xy, D1 * yz, D2 * (2 * zz - xx - yy),
                       D1 * xz, D4 * (xx - yy)], -1)   # (k,5)
        col += np.einsum("kj,kjc->kc", b2, shc[:, 4:9, :])
        E0, E1, E2, E3, E5 = (-0.5900435899266435, 2.890611442640579,
                              -0.4570457994644658, 0.3731763325901154,
                              1.4453057213202894)
        b3 = np.stack([E0 * Y * (3 * xx - yy), E1 * xy * Z,
                       E2 * Y * (4 * zz - xx - yy),
                       E3 * Z * (2 * zz - 3 * xx - 3 * yy),
                       E2 * X * (4 * zz - xx - yy), E5 * Z * (xx - yy),
                       E0 * X * (xx - 3 * yy)], -1)    # (k,7)
        col += np.einsum("kj,kjc->kc", b3, shc[:, 9:16, :])
    col = np.maximum(col, 0.0)
    fogd = np.linalg.norm(w[j] - np.asarray(cam_pos, "f8"), axis=1)

    attrs[j, 0] = cp[j].astype("f4")
    attrs[j, 1] = np.stack([cc / det, -cb / det, ca / det, a[j]],
                           -1).astype("f4")
    attrs[j, 2] = np.stack([e1 * u1x, e1 * u1y, e2 * u2x, e2 * u2y],
                           -1).astype("f4")
    attrs[j, 3] = np.concatenate([col, fogd[:, None]], -1).astype("f4")
    return attrs, keep
