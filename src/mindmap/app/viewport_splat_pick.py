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
rig there (app/walk.py). The walk itself is untouched: the walker owns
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
        c = np.asarray(C[lo:hi], "f8")
        w = c @ A.T + tv
        v = w - o
        along = v @ d
        # clamp the float-noise case (centre exactly on the ray) instead of
        # rejecting it: perp2 only feeds a <= tol comparison anyway
        perp2 = np.maximum((v * v).sum(1) - along * along, 0.0)
        with np.errstate(invalid="ignore"):
            ok = (along > near)
            if AL is not None:
                ok &= np.asarray(AL[lo:hi], "f4") > alpha_cut
            if S is not None and pick_sigma > 0.0:
                # world semi-axes u = s @ |A| per splat; radius from the
                # geometric mean, not the max axis (see PICK_SIGMA above)
                u = np.maximum(np.asarray(S[lo:hi], "f8") @ absA, 1e-12)
                r = pick_sigma * np.cbrt(u.prod(1))
            else:
                r = np.zeros(hi - lo)
            tol = np.maximum(r, px_tol * along / max(focal_px, 1e-6))
            hit = ok & (perp2 <= tol * tol)
        if not hit.any():
            continue
        hs = np.flatnonzero(hit)
        keep = hs[np.argsort(along[hs], kind="stable")][:topk]
        cands.extend((float(along[k]), float(perp2[k]), lo + int(k),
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
        ``(payload, model)`` pairs whose CPU centres are still resident:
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
            yield payload, self._splat_model(node)
        for node in self._bundle_draw_nodes():
            if node.get("_prefetch"):
                continue
            payload = self._splat_payloads.get(node.get("sha"))
            if payload is None or payload.get("center") is None:
                continue
            yield payload, np.asarray(node["_model"], "f8")

    def _splat_bbox_reject(self, o, d, payload, M):
        """True when the ray misses the payload's HARD bbox (not the robust
        node AABB: the latter drops the outlier halo on purpose, but those
        splats are still drawn and clickable — store piazzo lesson)."""
        mn = payload.get("bbox_min", payload.get("robust_min"))
        mx = payload.get("bbox_max", payload.get("robust_max"))
        if mn is None or mx is None:
            return True
        A, tv = np.asarray(M, "f8")[:3, :3], np.asarray(M, "f8")[:3, 3]
        ctr = (A @ ((np.asarray(mn, "f8") + np.asarray(mx, "f8")) * 0.5)
               + tv)[None, :]
        half = (np.abs(A) @ ((np.asarray(mx, "f8")
                             - np.asarray(mn, "f8")) * 0.5))[None, :]
        return not math.isfinite(float(self._slabs(o, d, ctr - half,
                                                   ctr + half)[0]))

    def pick_splat(self, x, y):
        """Ray through the viewport pixel -> the single splat face under the
        cursor, or None. Cross-payload merge applies the SAME front-shell band
        + centring, so a nearer asset's grazing edge cannot beat a solidly
        centred splat a hair behind it. Returns ``{"payload", "index",
        "point", "dist", "perp"}``."""
        o, d = self._ray(x, y)
        focal = self._splat_focal_px()
        found = []
        for payload, M in self._splat_pick_sources():
            if self._splat_bbox_reject(o, d, payload, M):
                continue
            for hit in splat_ray_hits(payload, M, o, d, focal):
                found.append((hit, payload))
        if not found:
            return None
        tmin = min(h[0][0] for h in found)
        pool = [f for f in found if f[0][0] <= tmin + _pick_band(tmin, focal)]
        (t, idx, point, perp), payload = min(pool, key=lambda f: (f[0][3],
                                                                  f[0][0]))
        return {"payload": payload, "index": idx, "point": point,
                "dist": t, "perp": perp}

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
        gesture AND the walker turns its head to face the splat (eye stays
        planted; step()'s look-easing animates the turn)."""
        if not (self.walk.active and e.modifiers() & Qt.ControlModifier):
            return False
        if not self.pivot_splat_at(e.position().x(), e.position().y()):
            return False
        self.walk.face(self.walk.pivot)
        self.walk.walk_to(self.walk.pivot)
        self.on_status("walk: turning to face the splat pivot and walking to it "
                       "— any movement key takes over")
        return True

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
        self.walk.pivot = [px, py, pz]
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
