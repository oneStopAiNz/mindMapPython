"""Single-splat click picking + the walk-mode splat-pivot gesture.

`pick()` (app/viewport_pick.py) ray-tests AABBs only — a splat asset is one
box, so a plain click can never reach an individual Gaussian. This module adds
the per-splat path: a dedicated ray-vs-centres scan over the CPU-side payload
arrays every splat already keeps (`center`, `scale`, `alpha`
in ``_splat_payloads[sha]``), so a click resolves to ONE splat centre in world
space — deliberately not the asset root/node origin, which sits at the capture
median the decoder normalised the data onto (viewport_splat.py `_splat_recompute`).

Selection quality (learned the hard way on the first ship): "nearest centre
along the ray inside a largest-axis sphere" picked GRAZING splats whose
centres sat far sideways of the cursor, and gossamer floaters (alpha just
above the 0.008 draw cut) stole hits from the solid surface the user saw.
The scan therefore uses a volume-equivalent sigma radius, a pick-time alpha
floor, and a front-shell band in which the splat CENTRE most under the ray
wins. `MINDMAP_SPLAT_PICK_DEBUG=1` prints the chosen splat plus its screen
error in px for every pick.

The gesture: while WALK mode is active, Ctrl+left-click finds that splat,
floats the insertion helper (``axis_marker`` + ``axis_marker_y``) onto it, and
queues the point on ``walk.pivot`` — the next walk exit re-anchors the orbit
rig there (app/walk.py). The pick also resolves the splat's thin-axis surface
normal: Ctrl+double-click on a point clearly ABOVE or BELOW the eye walks
there the rise/sink-and-square-up way — climb or sink to the point's height
and stand on that normal, arriving orthogonal to the face instead of tilting
at it from off-height (see walk_to).
The walk itself is untouched: the walker owns
camera.target every tick, so the pivot only lands when walking ends.

Cost model: the scan runs on click only, in fixed-size numpy chunks over the
hit-tested nodes (hard-bbox AABB reject first), so a 5M-splat capture costs a
few tens of ms for one event — never per-frame.
"""

from __future__ import annotations

import math
import os
import sys

import numpy as np

from PySide6.QtCore import Qt

from mindmap.app.viewport_splat_bundle import is_bundle_path
from mindmap.app.viewport_splats import SPLAT_NEAR
from mindmap.app.walk import WALK_TO_RISE
from mindmap.assets.splat_math import qrot_wxyz
from mindmap.render.matrix import look_at, perspective
from mindmap.spec_constants import CAMERA

#: rows per numpy chunk (bounds the f8 scratch to ~24 MB)
PICK_CHUNK = 1 << 20
#: a splat counts as hit when the ray passes within this many times its
#: VOLUME-EQUIVALENT sigma (geometric mean of the three world semi-axes, the
#: same measure viewport_splat_bundle._cull_pad uses). Deliberately NOT the
#: largest axis: needle/flat splats would get huge spheres that grab grazing
#: rays far from their centres — the "wrong splat, many px off" failure.
PICK_SIGMA = 2.0
#: world-scale pick tolerance floor, in screen pixels: a splat smaller than
#: one pixel still covers its quad, so clicks may be up to this far (in px)
#: outside its footprint and must still grab it
PICK_PX_TOL = 4.0
#: pick-time alpha floor: far above the draw cut (0.008), because gossamer
#: floater splats that are invisible on screen must not steal hits from the
#: solid surface the user actually clicked (piazzo-style halo floaters)
SPLAT_PICK_ALPHA = 0.25
#: per chunk, the N front-most hits advance to the centring stage
PICK_TOPK = 6
#: front-shell band: hits up to this fraction of ray distance (or this many
#: screen px) behind the very front count as "same surface layer"
PICK_BAND_FRAC = 0.06
PICK_BAND_PX = 8.0


def _pick_band(tmin, focal_px):
    """Same band rule for the per-payload stage and the cross-payload merge."""
    return max(PICK_BAND_FRAC * tmin,
               PICK_BAND_PX * tmin / max(focal_px, 1e-6))


def _near_ray_rows(C, S, AL, A, tv, o, d, focal_px, px_tol, pick_sigma,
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


def splat_ray_hits(payload, model, o, d, focal_px, chunk_rows=PICK_CHUNK,
                   px_tol=PICK_PX_TOL, pick_sigma=PICK_SIGMA,
                   alpha_cut=SPLAT_PICK_ALPHA, near=SPLAT_NEAR,
                   topk=PICK_TOPK):
    """Individual splats the ray ``o + t·d`` hits UNDER THE CURSOR, best
    first — ``(t, index, world_point, perp)`` tuples from the front shell.

    ``payload`` is a decoded splat payload (``center``/``scale``/``alpha``),
    ``model`` maps its local (median-normalised) space to world. A splat is a
    candidate when the perpendicular distance from its centre to the ray is
    within ``pick_sigma`` times its volume-equivalent world sigma — floored
    by ``px_tol · t / focal_px`` so sub-pixel splats stay clickable — and its
    alpha is opaque enough to actually show. Within the front shell
    (``_pick_band`` behind the nearest candidate) the splats whose CENTRES are
    closest to the ray sort first, so a pick lands under the cursor instead
    of on a grazing needle far to its side."""
    M = np.asarray(model, "f8")
    A, tv = M[:3, :3], M[:3, 3]
    C = payload.get("center")
    S = payload.get("scale")
    AL = payload.get("alpha")
    if C is None or not len(C):
        return []
    o = np.asarray(o, "f8")
    d = np.asarray(d, "f8")
    absA = np.abs(A).T
    n = len(C)
    cands = []                               # (along, perp2, idx, point)
    for lo in range(0, n, chunk_rows):
        hi = min(lo + chunk_rows, n)
        near_ray = _near_ray_rows(C[lo:hi], None if S is None else S[lo:hi],
                                  None if AL is None else AL[lo:hi], A, tv,
                                  o, d, focal_px, px_tol, pick_sigma, alpha_cut)
        if not len(near_ray):
            continue
        c = np.asarray(C[lo:hi][near_ray], "f8")
        w = c @ A.T + tv
        v = w - o
        along = v @ d
        # clamp the float-noise case (centre exactly on the ray) instead of
        # rejecting it: perp2 only feeds a <= tol comparison anyway
        perp2 = np.maximum((v * v).sum(1) - along * along, 0.0)
        with np.errstate(invalid="ignore"):
            ok = (along > near)
            if AL is not None:
                ok &= np.asarray(AL[lo:hi][near_ray], "f4") > alpha_cut
            if S is not None and pick_sigma > 0.0:
                # world semi-axes u = s @ |A| per splat; radius from the
                # geometric mean, not the max axis (see PICK_SIGMA above)
                u = np.maximum(np.asarray(S[lo:hi][near_ray], "f8") @ absA, 1e-12)
                r = pick_sigma * np.cbrt(u.prod(1))
            else:
                r = np.zeros(len(near_ray))
            tol = np.maximum(r, px_tol * along / max(focal_px, 1e-6))
            hit = ok & (perp2 <= tol * tol)
        if not hit.any():
            continue
        hs = np.flatnonzero(hit)
        keep = hs[np.argsort(along[hs], kind="stable")][:topk]
        cands.extend((float(along[k]), float(perp2[k]), lo + int(near_ray[k]),
                      w[int(k)].copy()) for k in keep)
    if not cands:
        return []
    tmin = min(c[0] for c in cands)
    pool = [c for c in cands if c[0] <= tmin + _pick_band(tmin, focal_px)]
    pool.sort(key=lambda c: (c[1], c[0]))    # centred first, then near
    return [(c[0], c[2], c[3], math.sqrt(c[1])) for c in pool[:topk]]


def splat_ray_hit(payload, model, o, d, focal_px, **kw):
    """The single best hit of ``splat_ray_hits`` (front shell, most-centred),
    or None. Returns ``(t, index, world_point, perp)``."""
    hits = splat_ray_hits(payload, model, o, d, focal_px, **kw)
    return hits[0] if hits else None


def splat_face_normal(payload, model, index):
    """Unit world-space direction of the picked splat's THIN covariance axis
    — the face normal the user sees, since 3DGS splats lie flat on the
    captured surface. The shader builds Sigma = R^T S^2 R with R's GLSL
    columns as the standard wxyz rotation, so the ellipsoid axis k is the
    local e_k rotated by the splat quaternion (qrot_wxyz) — then mapped by
    the node transform. Only DISC-like splats qualify: puffy blobs (or
    needles, whose thin axis is arbitrary) return None so the caller falls
    back to the pick ray; same when the payload lacks usable quat/scale."""
    Q, S = payload.get("quat"), payload.get("scale")
    if Q is None or S is None or index is None \
            or index >= len(Q) or index >= len(S):
        return None
    q = np.asarray(Q[index], "f8")
    s = np.abs(np.asarray(S[index], "f8"))
    if q.shape != (4,) or s.shape != (3,) \
            or not np.all(np.isfinite(q)) or not np.all(np.isfinite(s)):
        return None
    nq = float(np.linalg.norm(q))
    if nq < 1e-9:
        return None
    srt = np.sort(s)
    if srt[0] > 0.5 * srt[2] or srt[1] < 0.6 * srt[2]:
        return None                       # not a flat facet: axis is noise
    e = np.zeros(3)
    e[int(np.argmin(s))] = 1.0
    A = np.asarray(model, "f8")[:3, :3]
    n = A @ qrot_wxyz(q / nq, e)          # thin axis: local -> payload -> world
    L = float(np.linalg.norm(n))
    return tuple(float(v) for v in n / L) if L > 1e-9 else None


class SplatPickMixin:
    """Viewport mixin: splat-face hit-testing + the pivot gesture. Needs the
    PickMixin ray/AABB helpers, the SplatMixin node list/model, the bundle
    pseudo-nodes, and the walk controller + status hook."""

    # ------------------------------------------------------------------ picking
    def _splat_focal_px(self) -> float:
        """Same focal the paint/sort passes use (device-pixel heights)."""
        ctx = getattr(self, "ctx", None)
        vh = ctx.viewport[3] if ctx is not None else self.height()
        return 0.5 * float(vh) / math.tan(math.radians(CAMERA.fov) / 2.0)

    def _splat_pick_sources(self):
        """Every splat the user can actually see right now, as
        ``(payload, model, asset node)`` triples whose CPU centres are still resident:
        plain PLY/SPZ payloads and the SOG bundle's currently-drawn chunks
        (prefetch records are skipped — nothing of them is on screen)."""
        for node in self.asset_nodes:
            if node.get("kind") != "splat" or node.get("state") != "ready" \
                    or not node.get("visible", True) \
                    or is_bundle_path(node.get("file", "")):
                continue
            payload = self._splat_payloads.get(node.get("sha"))
            if payload is None or payload.get("center") is None:
                continue
            yield payload, self._splat_model(node), node
        for node in self._bundle_draw_nodes():
            if node.get("_prefetch"):
                continue
            payload = self._splat_payloads.get(node.get("sha"))
            if payload is None or payload.get("center") is None:
                continue
            yield payload, np.asarray(node["_model"], "f8"), node.get("_owner")

    def _splat_bbox_entry(self, o, d, payload, M):
        """Entry t of the payload's HARD bbox, inf = miss (not the robust
        node AABB: the latter drops the outlier halo on purpose, but those
        splats are still drawn and clickable — store piazzo lesson)."""
        mn = payload.get("bbox_min", payload.get("robust_min"))
        mx = payload.get("bbox_max", payload.get("robust_max"))
        if mn is None or mx is None:
            return math.inf
        A, tv = np.asarray(M, "f8")[:3, :3], np.asarray(M, "f8")[:3, 3]
        ctr = (A @ ((np.asarray(mn, "f8") + np.asarray(mx, "f8")) * 0.5)
               + tv)[None, :]
        half = (np.abs(A) @ ((np.asarray(mx, "f8")
                             - np.asarray(mn, "f8")) * 0.5))[None, :]
        return float(self._slabs(o, d, ctr - half, ctr + half)[0])

    def _splat_surfaces(self, o, d, nodes):
        """``{id(node): t}`` of the front-most Gaussian surface each splat
        ASSET shows under the ray (inf = the ray passes through a gap). A node
        with nothing resident on the CPU is absent. Blocks are visited front to
        back and those starting behind the best surface are never scanned."""
        want = {id(n) for n in nodes}
        focal = self._splat_focal_px()
        out, todo = {}, []
        for payload, M, node in self._splat_pick_sources():
            if id(node) in want:
                out[id(node)] = math.inf
                t0 = self._splat_bbox_entry(o, d, payload, M)
                if math.isfinite(t0):
                    todo.append((t0, len(todo), payload, M, id(node)))
        front = math.inf
        for t0, _, payload, M, key in sorted(todo, key=lambda j: j[:2]):
            if t0 > front + (_pick_band(front, focal) if front < math.inf else 0.0):
                break
            for hit in splat_ray_hits(payload, M, o, d, focal):
                out[key] = min(out[key], hit[0])
                front = min(front, hit[0])
        return out

    def _splat_front(self, o, d, nodes):
        """The splat asset the user SEES under the ray. Surfaces within one
        pick band read as touching, so the smaller asset wins there (an object
        lying on a captured floor). Returns ``(node | None, conclusive)``;
        conclusive False = no surface hit, or some capture is not resident."""
        ts = self._splat_surfaces(o, d, nodes)
        front = min(ts.values(), default=math.inf)
        if not math.isfinite(front):
            return None, len(ts) == len(nodes)
        edge = front + _pick_band(front, self._splat_focal_px())
        pool = [n for n in nodes if ts.get(id(n), math.inf) <= edge]
        return min(pool, key=lambda n: float(np.prod(n["half"]))), True

    def pick_splat(self, x, y):
        """Ray through the viewport pixel -> the single splat face under the
        cursor, or None. Cross-payload merge applies the SAME front-shell band
        + centring, so a nearer asset's grazing edge cannot beat a solidly
        centred splat a hair behind it. Returns ``{"payload", "index",
        "point", "dist", "perp", "normal"}`` — normal = the picked splat's
        thin-axis world normal flipped toward the camera (None when the
        payload cannot supply it)."""
        o, d = self._ray(x, y)
        focal = self._splat_focal_px()
        found = []
        for payload, M, _node in self._splat_pick_sources():
            if not math.isfinite(self._splat_bbox_entry(o, d, payload, M)):
                continue
            for hit in splat_ray_hits(payload, M, o, d, focal):
                found.append((hit, payload, M))
        if not found:
            return None
        tmin = min(h[0][0] for h in found)
        pool = [f for f in found if f[0][0] <= tmin + _pick_band(tmin, focal)]
        (hit, payload, M) = min(pool, key=lambda f: (f[0][3], f[0][0]))
        (t, idx, point, perp) = hit
        n = splat_face_normal(payload, M, idx)
        if n is not None and (n[0] * (o[0] - point[0]) + n[1] * (o[1] - point[1])
                              + n[2] * (o[2] - point[2])) < 0.0:
            n = (-n[0], -n[1], -n[2])      # two-sided: keep the camera's side
        return {"payload": payload, "index": idx, "point": point,
                "dist": t, "perp": perp, "normal": n}

    # ------------------------------------------------------------- diagnostics
    def _splat_screen_px(self, p):
        """World point -> viewport pixel through the exact matrices _ray
        inverts, so the error figure always describes the same pick math."""
        proj = perspective(CAMERA.fov, max(self.width(), 1) / max(self.height(), 1),
                           self.camera.near, self.camera.far)
        view = look_at(self.camera.position(), self.camera.target)
        clip = proj @ view @ np.array([p[0], p[1], p[2], 1.0], "f8")
        ndc = clip[:3] / clip[3]
        return ((ndc[0] + 1) / 2 * self.width(), (1 - ndc[1]) / 2 * self.height())

    # ------------------------------------------------------------------- pivot
    def splat_pivot_press(self, e) -> bool:
        """mousePressEvent hook: walk-mode Ctrl+left-click. True when the
        gesture consumed the press (pivot placed); a miss falls through to
        normal selection."""
        return bool(self.walk.active
                    and e.button() == Qt.LeftButton
                    and e.modifiers() & Qt.ControlModifier
                    and self.pivot_splat_at(e.position().x(),
                                            e.position().y()))

    def splat_pivot_double(self, e) -> bool:
        """mouseDoubleClickEvent hook: Ctrl+double-click = the same pivot
        gesture AND the walker walks TO it: it turns to face the splat and
        strides over. When the picked point stands clearly ABOVE or BELOW the
        eye and its face reads as a wall (horizontal-ish surface normal),
        walk_to takes the rise/sink-and-square-up path (§8): the eye climbs
        or sinks to the point's own height and rests WALK_TO_STANDOFF out ON
        the surface normal, so the arrival view looks straight INTO the face
        — orthogonal to it — instead of craning up at a high wall point from
        the floor (or staring down at a low one from hover)."""
        if not (self.walk.active and e.modifiers() & Qt.ControlModifier):
            return False
        x, y = e.position().x(), e.position().y()
        if not self.pivot_splat_at(x, y):
            return False
        w = self.walk
        n = (self._approach_normal(x, y) if w.pivot is not None
             and w.eye is not None
             and abs(w.pivot[1] - w.eye[1]) >= WALK_TO_RISE else None)
        w.walk_to(w.pivot, n)
        self.on_status("walk: turning to the splat pivot and walking there — "
                       "any movement key takes over")
        return True

    def _approach_normal(self, x, y):
        """Horizontal, viewer-side unit normal at the queued pivot: the
        picked splat's thin axis projected onto the walking plane when it
        leans wall-like, else (payload without a normal) the reverse pick
        ray ≈ the viewing direction. None when the available direction is
        (nearly) VERTICAL — a flat floor/table facet or a straight-down ray
        — because then there is no face to square up against."""
        n = getattr(self.walk, "pivot_normal", None)
        if n is None:
            _, d = self._ray(x, y)
            hx, hz = -float(d[0]), -float(d[2])
        else:
            hx, hz = n[0], n[2]
        hl = math.hypot(hx, hz)
        return None if hl < 0.2 else (hx / hl, 0.0, hz / hl)

    def pivot_splat_at(self, x, y) -> bool:
        """The Ctrl+click gesture (walk mode): float the insertion helper onto
        the splat under the cursor and make it the orbit pivot for the walk
        exit. Returns False (caller falls through to normal selection) when no
        splat was hit."""
        hit = self.pick_splat(x, y)
        if hit is None:
            return False
        px, py, pz = (float(v) for v in hit["point"])
        self.axis_marker = [px, pz]
        self.axis_marker_y = py
        self.axis_marker_floats = True   # Add Topic honours the floated height
        self.walk.pivot = [px, py, pz]
        self.walk.pivot_normal = hit.get("normal")
        sx, sy = self._splat_screen_px((px, py, pz))
        off = math.hypot(sx - x, sy - y)
        self.on_status(f"splat pivot ({px:.1f}, {py:.1f}, {pz:.1f}) · {off:.1f} px "
                       "from cursor · orbit centres here when walk ends")
        if os.environ.get("MINDMAP_SPLAT_PICK_DEBUG") == "1":
            print(f"[splat-pick] idx={hit['index']} t={hit['dist']:.2f} "
                  f"perp={hit['perp']:.3f} screen_off={off:.1f}px "
                  f"point=({px:.3f}, {py:.3f}, {pz:.3f})",
                  file=sys.stderr)
        self.update()
        return True
