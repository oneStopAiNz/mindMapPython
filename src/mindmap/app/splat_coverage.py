"""Which splat ASSET is visible at a pixel (click selection, §4).

Composites the CPU-side Gaussians along the click ray like the splat shader
does (projected covariance + 0.3 px^2, alpha * exp(-d^2/2), front to back) and
returns each asset's share of the pixel. Proximity to a splat centre is not
enough: grass and floaters near the ray but contributing nothing to the pixel
used to steal clicks from the object behind them. Click-only cost.
"""

from __future__ import annotations

import numpy as np

#: pixels around the click that also count, so thin foreground (grass, twigs)
#: crossing an object does not make it a pixel hunt
COVER_PX = 8.0
#: an asset must own this share of a sampled pixel to be clickable there
COVER_MIN = 0.35
#: quad extent in sigmas (splatshaders.py) and the visibility floor
EXTENT, ALPHA_CUT = 2.6, 0.02
SPLAT_NEAR = 0.05


def near_ray_rows(C, S, AL, A, tv, o, d, focal_px, px_tol, pick_sigma,
                   alpha_cut):
    """Row indices that MIGHT pass the exact hit test of ``splat_ray_hits``:
    the same test in float32 with slack, so only a sliver of a multi-million
    splat capture pays for the f8 math."""
    seed = np.eye(3)[int(np.argmin(np.abs(d)))]
    e1 = np.cross(d, seed)
    e1 /= max(float(np.linalg.norm(e1)), 1e-12)
    axes = np.stack([d, e1, np.cross(d, e1)])            # ray frame, rows
    k = axes @ (tv - o)
    q = np.asarray(C, "f4") @ (axes @ A).T.astype("f4") + k.astype("f4")
    perp2 = q[:, 1] * q[:, 1] + q[:, 2] * q[:, 2]
    slack = 1e-4 * (np.abs(q[:, 0]) + float(np.abs(k).max())) + 1e-6
    tol = np.maximum(q[:, 0], 0.0) * (px_tol / max(focal_px, 1e-6)) + slack
    if S is not None and pick_sigma > 0.0:
        # largest |A| row sum bounds every world semi-axis, hence their mean
        grow = pick_sigma * float(np.abs(A).sum(0).max()) * 1.001
        s = np.asarray(S, "f4")
        tol += grow * np.maximum(np.maximum(s[:, 0], s[:, 1]), s[:, 2])
    keep = perp2 <= tol * tol
    if AL is not None:
        keep &= np.asarray(AL, "f4") > alpha_cut
    return np.flatnonzero(keep)


def _rays(d, focal_px, tolerant):
    """(rays, ray frame rows e1/e2): the click plus a ring COVER_PX around it."""
    seed = np.eye(3)[int(np.argmin(np.abs(d)))]
    e1 = np.cross(d, seed)
    e1 /= max(float(np.linalg.norm(e1)), 1e-12)
    E = np.stack([e1, np.cross(d, e1)])
    if not tolerant:
        return np.zeros((1, 2)), E
    a = np.arange(8) * (np.pi / 4)
    ring = np.stack([np.cos(a), np.sin(a)], 1) * (COVER_PX / focal_px)
    return np.concatenate([np.zeros((1, 2)), ring]), E


def _alphas(payload, M, o, d, focal_px, offsets, E):
    """(t, alpha (n, rays)) of one payload's splats near the click ray."""
    A, tv = np.asarray(M, "f8")[:3, :3], np.asarray(M, "f8")[:3, 3]
    S, AL, Q = payload.get("scale"), payload.get("alpha"), payload.get("quat")
    C = payload["center"]
    k = near_ray_rows(C, S, AL, A, tv, o, d, focal_px, COVER_PX + 2.0,
                      EXTENT, ALPHA_CUT)
    if not len(k):
        return None
    v = np.asarray(C[k], "f8") @ A.T + tv - o
    t = v @ d
    ok = t > SPLAT_NEAR
    k, v, t = k[ok], v[ok], t[ok]
    if not len(k):
        return None
    q = np.tile([1.0, 0, 0, 0], (len(k), 1)) if Q is None else np.asarray(Q[k], "f8")
    w, x, y, z = (q / np.maximum(np.linalg.norm(q, axis=1), 1e-9)[:, None]).T
    R = np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y),
                  2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x),
                  2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)],
                 1).reshape(-1, 3, 3)
    s = np.zeros((len(k), 3)) if S is None else np.asarray(S[k], "f8")
    uv = (v @ E.T) / t[:, None]                             # tangent plane
    J = (E[None] - uv[:, :, None] * d[None, None]) / t[:, None, None]
    B = (J @ A) @ (R * s[:, None, :])
    cov = B @ B.transpose(0, 2, 1) + np.eye(2) * (0.3 / focal_px ** 2)
    det = np.maximum(cov[:, 0, 0] * cov[:, 1, 1] - cov[:, 0, 1] ** 2, 1e-30)
    g = offsets[None] - uv[:, None]
    m2 = (cov[:, 1, 1, None] * g[..., 0] ** 2 + cov[:, 0, 0, None] * g[..., 1] ** 2
          - 2 * cov[:, 0, 1, None] * g[..., 0] * g[..., 1]) / det[:, None]
    al = np.ones(len(k)) if AL is None else np.asarray(AL[k], "f8")
    a = np.where(m2 < 2 * EXTENT ** 2, np.exp(-0.5 * m2), 0.0) * al[:, None]
    hit = a.max(1) > 0.004
    return (t[hit], np.minimum(a[hit], 0.99)) if hit.any() else None


def coverage_shares(sources, n_assets, o, d, focal_px, tolerant=True):
    """Best visible share (0..1) per asset over the sampled pixels. ``sources``
    are ``(box entry t, asset index, payload, model)``; blocks that start behind
    a depth already opaque on every sampled pixel are never scanned."""
    o, d = np.asarray(o, "f8"), np.asarray(d, "f8")
    offsets, E = _rays(d, focal_px, tolerant)
    T, X, I = np.zeros(0), np.zeros((0, len(offsets))), np.zeros(0, int)
    out = np.zeros((n_assets, len(offsets)))
    opaque = np.inf
    for t0, i, payload, M in sorted(sources, key=lambda j: j[0]):
        if t0 > opaque:
            break
        got = _alphas(payload, M, o, d, focal_px, offsets, E)
        if got is None:
            continue
        T, X = np.concatenate([T, got[0]]), np.concatenate([X, got[1]])
        I = np.concatenate([I, np.full(len(got[0]), i)])
        order = np.argsort(T, kind="stable")
        T, X, I = T[order], X[order], I[order]
        left = np.cumprod(1.0 - X, axis=0)
        if (left[-1] < 0.02).all():
            opaque = float(T[(left < 0.02).argmax(0)].max())
    if len(T):
        before = np.concatenate([np.ones((1, X.shape[1])),
                                 np.cumprod(1.0 - X, axis=0)[:-1]])
        np.add.at(out, I, before * X)
    return out.max(1)
