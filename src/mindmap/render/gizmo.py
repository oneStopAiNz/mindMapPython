"""TransformControls-equivalent gizmo: translate / rotate / scale.

Behaviours follow the original web app (docs/parity-spec.md §4, §4.1 last row):
  w/e/r -> mode, q -> local/world space, drag mutates the attached topic,
  handles are constant-screen-size, picked analytically (capsule/plane/sphere),
  orbit disabled while dragging (handled by viewport).
App extension (parity constraint lifted, PLAN §12 D25): the whole gizmo can be
scaled via size_factor — shortcut keys +/- (gizmo_grow / gizmo_shrink). Default
is SIZE_DEFAULT; '-' shrinks all the way to SIZE_MIN (0.001) so the gizmo can
be made vanishing when zoomed into the pivot, Ctrl+0/reset returns to default.
On top of that the size auto-shrinks when the camera closes in on the pivot
(SIZE_AUTO_CAP), so the gizmo shrinks with the view instead of engulfing it.

This module is pure math + vertex soup; rendering happens in the viewport's
basic program (fog-defeated by passing the gizmo center as camera position,
depth-test disabled by drawing after the scene).
"""

from __future__ import annotations

import math

import numpy as np

AXES = {"x": 0, "y": 1, "z": 2}

# shortcut-step scaling of the gizmo (Gizmo.bump_size)
SIZE_STEP = 1.25
# floor: the gizmo size is constant-screen-ish (world floor LEN), so zoomed into
# the pivot it can tower over the object; '-' may shrink it to a sliver.
SIZE_MIN = 0.001
SIZE_MAX = 3.0
# default size +/- grow from (Ctrl+0/reset returns here); all geometry and
# pick tolerances scale with the factor
SIZE_DEFAULT = 0.4

# Gizmo line thicknesses for the viewport pass. LINE_WIDTH_DEFAULT stays the
# plain GL line width of the 1 px passes (link arms etc. through p_basic).
# LINE_WIDTH_ROTATE is SCREEN PIXELS: glLineWidth > 1 is ignored on the
# Windows/NVIDIA core profile, so the rotate rings draw as screen-space
# ribbons (render/thickline.py) — raising it thickens them for real now.
LINE_WIDTH_DEFAULT = 1.0
LINE_WIDTH_ROTATE = 10.0   # rotate rings read too thin at the default width

# auto-shrink (2026-12-22): the LEN world floor makes the gizmo balloon when
# the camera moves closer to the pivot than LEN. The floor is therefore capped
# at SIZE_AUTO_CAP x camera distance, so near the pivot the gizmo shrinks in
# proportion to the view instead of towering over the object. Set to 0 to keep
# the old constant-LEN-when-close behaviour; +/- (size_factor) stack on top.
SIZE_AUTO_CAP = 1.0

# TransformAdapter (the asset-node gizmo target) lives in sceneops.py next to
# its LinkHelperAdapter sibling — moved 2026-12-22 to keep gizmo.py under the
# 500-line module cap; re-exported here so existing imports keep working.
from mindmap.render.sceneops import TransformAdapter  # noqa: F401,E402


AXIS_DIRS = {
    "x": np.array([1.0, 0.0, 0.0]),
    "y": np.array([0.0, 1.0, 0.0]),
    "z": np.array([0.0, 0.0, 1.0]),
}
AXIS_COLORS = {
    "x": (1.0, 0.12, 0.12),
    "y": (0.18, 1.0, 0.18),
    "z": (0.25, 0.5, 1.0),
}
HOVER_COLOR = (1.0, 1.0, 0.0)


def rotmat(euler_xyz) -> np.ndarray:
    cx, sx = math.cos(euler_xyz[0]), math.sin(euler_xyz[0])
    cy, sy = math.cos(euler_xyz[1]), math.sin(euler_xyz[1])
    cz, sz = math.cos(euler_xyz[2]), math.sin(euler_xyz[2])
    rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]], dtype="f8")
    ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]], dtype="f8")
    rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]], dtype="f8")
    return rz @ ry @ rx


def ray_segment_dist(o, d, a, b):
    """min distance between ray(o, d normalized, s>=0) and segment a-b (t in [0,1]).

    Returns (distance, s) where s is the ray parameter at the closest point.
    Least-squares solve + axis-aligned clamping.
    """
    ab = b - a
    r = o - a
    A = float(d @ d)
    B = float(d @ ab)
    C = float(ab @ ab)
    D1 = float(d @ r)
    D2 = float(ab @ r)
    denom = A * C - B * B
    if abs(denom) < 1e-12 or C < 1e-12:
        s = max(0.0, -D1 / A)
        p = o + d * s
        t = max(0.0, min(1.0, float((p - a) @ ab) / C)) if C > 1e-12 else 0.0
        q = a + ab * t
        return float(np.linalg.norm(p - q)), s
    t = (A * D2 - B * D1) / denom
    t = max(0.0, min(1.0, t))
    s = (B * t - D1) / A
    s = max(0.0, s)
    p = o + d * s
    q = a + ab * t
    return float(np.linalg.norm(p - q)), s


class Gizmo:
    """Attached to one topic dict {"pos","rot","scale"} (lists, mutated in place)."""

    LEN = 120.0  # base length in world units; scaled by camera distance below

    def __init__(self):
        self.mode = "translate"
        self.space = "local"
        self.visible = False
        self.enabled = True
        self.size_factor = SIZE_DEFAULT  # shortcut-scaled gizmo size (+/-), starts at default
        self.target = None
        self.hover = None            # (kind, axis) or None
        self._drag = None

    # ------------------------------------------------------------------ api
    def attach(self, topic: dict | None):
        self.target = topic
        self.visible = topic is not None and self.enabled

    def set_mode(self, mode: str):
        self.mode = mode
        self._drag = None

    def center(self) -> np.ndarray:
        t = self.target
        oy = t.get("_box_y", -20.0)
        return np.array([t["pos"][0], t["pos"][1] + oy, t["pos"][2]], dtype="f8")

    def basis(self) -> dict:
        if self.space == "world":
            return {a: AXIS_DIRS[a] for a in "xyz"}
        R = rotmat(self.target["rot"])
        return {a: R @ AXIS_DIRS[a] for a in "xyz"}

    def size(self, cam_eye) -> float:
        """Gizmo arm length in world units: constant-screen (0.24*dist) far
        out, LEN floor when moderately close — but auto-shrunk near the pivot
        (floor capped at SIZE_AUTO_CAP * dist) so it never engulfs the view."""
        dist = float(np.linalg.norm(cam_eye - self.center()))
        floor = self.LEN if not SIZE_AUTO_CAP else min(self.LEN, dist * SIZE_AUTO_CAP)
        return max(floor, 0.24 * dist) * self.size_factor

    def bump_size(self, up: bool) -> float:
        """Scale the whole gizmo (geometry AND pick tolerances, since everything
        derives from size()). Returns the clamped new factor."""
        f = self.size_factor * (SIZE_STEP if up else 1.0 / SIZE_STEP)
        self.size_factor = max(SIZE_MIN, min(SIZE_MAX, f))
        return self.size_factor

    def reset_size(self) -> float:
        self.size_factor = SIZE_DEFAULT
        return self.size_factor

    # ------------------------------------------------------------------ geometry
    def primitives(self, cam_eye):
        """[(vertices (n,3) f4, kind, axis, draw('lines'|'tris'), color)]"""
        if not (self.visible and self.target is not None):
            return []
        c = self.center()
        L = self.size(cam_eye)
        basis = self.basis()
        prims = []

        def line(a, b, kind, axis, col):
            prims.append((np.array([a, b], "f4"), kind, axis, "lines", col))

        def cone(tip, direction, kind, axis, col, r=None, l=None):
            r = r if r is not None else L * 0.07
            l = l if l is not None else L * 0.18
            direction = np.asarray(direction, "f8")
            d = direction / max(np.linalg.norm(direction), 1e-9)
            up = np.array([0.0, 0.0, 1.0]) if abs(d[2]) < 0.9 else np.array([1.0, 0.0, 0.0])
            x = np.cross(up, d); x /= np.linalg.norm(x)
            y = np.cross(d, x)
            base = tip - d * l
            segs = 10
            tris = []
            for i in range(segs):
                a0, a1 = 2 * math.pi * i / segs, 2 * math.pi * (i + 1) / segs
                p0 = base + x * math.cos(a0) * r + y * math.sin(a0) * r
                p1 = base + x * math.cos(a1) * r + y * math.sin(a1) * r
                tris += [p0.tolist(), p1.tolist(), tip.tolist()]
            prims.append((np.array(tris, "f4"), kind, axis, "tris", col))

        if self.mode == "translate":
            for a in "xyz":
                b = basis[a]
                end = c + b * L
                line(c, end, "axis", a, AXIS_COLORS[a])
                cone(end, b, "axis", a, AXIS_COLORS[a])
            # plane squares (small grey corner quads, like the web)
            for (a1, a2) in (("x", "y"), ("y", "z"), ("x", "z")):
                u, v = basis[a1], basis[a2]
                k = L * 0.3
                q = [c, c + u * k, c + u * k + v * k, c + v * k]
                prims.append((np.array([q[0], q[1], q[2], q[0], q[2], q[3]], "f4"),
                              "plane", a1 + a2, "tris", (0.55, 0.55, 0.55)))
        elif self.mode == "rotate":
            R = L * 0.85
            for a in "xyz":
                b = basis[a]
                other = np.array([0.0, 0.0, 1.0]) if abs(b[2]) < 0.9 else np.array([1.0, 0.0, 0.0])
                u = np.cross(b, other); u /= np.linalg.norm(u)
                v = np.cross(b, u)
                pts = []
                segs = 40
                for i in range(segs):
                    t0, t1 = 2 * math.pi * i / segs, 2 * math.pi * (i + 1) / segs
                    pts += [(c + u * math.cos(t0) * R + v * math.sin(t0) * R).tolist(),
                            (c + u * math.cos(t1) * R + v * math.sin(t1) * R).tolist()]
                prims.append((np.array(pts, "f4"), "circle", a, "lines", AXIS_COLORS[a]))
            line(c, c + b * L * 0.15, "trackball", "c", (0.9, 0.9, 0.9))
        else:  # scale
            corners = [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]
            # solid boxes (was wireframe): 6 quad faces, index = i*4 + j*2 + k
            faces = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1),
                     (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
            shade = (1.0, 0.72, 0.92, 0.62, 0.84, 0.5)  # per-face brightness

            def box(mid, half, axis, col):
                """Solid cube centered at `mid`, half-extent `half`, one flat
                shaded 'tris' primitive per face (p_basic has no normals, so
                the brightness differences fake the 3D read)."""
                base = np.array(col, "f8")
                for f, k in zip(faces, shade):
                    q = [mid + (np.array(corners[i], "f8") - 0.5) * 2.0 * half
                         for i in f]
                    tris = [q[0].tolist(), q[1].tolist(), q[2].tolist(),
                            q[0].tolist(), q[2].tolist(), q[3].tolist()]
                    prims.append((np.array(tris, "f4"), "scube", axis,
                                  "tris", tuple(base * k)))
            s = L * 0.07
            for a in "xyz":
                b = basis[a]
                end = c + b * L
                line(c, end, "saxis", a, AXIS_COLORS[a])
                box(end, s, a, AXIS_COLORS[a])
            # center cube = uniform scale
            box(c, s * 1.2, "all", (0.9, 0.9, 0.9))
        return prims

    # ------------------------------------------------------------------ picking
    def pick(self, o, d, cam_eye):
        """Returns (kind, axis) nearest hit or None."""
        if not (self.visible and self.target is not None):
            return None
        c = self.center()
        L = self.size(cam_eye)
        basis = self.basis()
        best, best_t = None, 1e18
        for a in "xyz":
            b = basis[a]
            end = c + b * L
            dist, s = ray_segment_dist(o, d, c, end)
            tol = L * (0.09 if self.mode != "rotate" else 0.07)
            if self.mode == "rotate":
                # circle ring: intersect plane
                n = b
                denom = float(d @ n)
                if abs(denom) > 1e-9:
                    tt = float((c - o) @ n) / denom
                    if tt > 0:
                        p = o + d * tt
                        r = float(np.linalg.norm(p - c))
                        if abs(r - L * 0.85) < L * 0.07 and tt < best_t:
                            best, best_t = ("circle", a), tt
            elif self.mode == "scale":
                s_end = c + b * L
                dist2 = float(np.linalg.norm(np.cross(o - s_end, d)))
                if dist2 < L * 0.11 and dist < best_t:
                    best, best_t = ("scube", a), dist
                if dist < L * 0.09 and s < best_t:
                    best, best_t = ("saxis", a), s
            else:
                if dist < tol and s < best_t:
                    best, best_t = ("axis", a), s
        if self.mode == "translate":
            for pair in (("x", "y"), ("y", "z"), ("x", "z")):
                nrm = np.cross(basis[pair[0]], basis[pair[1]])
                denom = float(d @ nrm)
                if abs(denom) < 1e-9:
                    continue
                tt = float((c - o) @ nrm) / denom
                if tt <= 0:
                    continue
                p = o + d * tt
                du = p - c
                k = L * 0.3
                if 0 < float(du @ basis[pair[0]]) < k and 0 < float(du @ basis[pair[1]]) < k \
                        and tt < best_t:
                    best, best_t = ("plane", pair[0] + pair[1]), tt
        if self.mode == "scale":
            denom_all = c - o
            dist_c = float(np.linalg.norm(np.cross(denom_all, d)))
            if dist_c < L * 0.12:
                best = ("scube", "all")
        return best

    # ------------------------------------------------------------------ drag
    def begin_drag(self, handle, o, d, cam_eye):
        kind, axis = handle
        c = self.center()
        L = self.size(cam_eye)
        basis = self.basis()
        self._drag = {"kind": kind, "axis": axis,
                      "start_pos": list(self.target["pos"]),
                      "start_rot": list(self.target["rot"]),
                      "start_scale": list(self.target["scale"]),
                      # same anchor offset center() uses — assets/arrow links
                      # have _box_y 0, topics -20; hardcoding -20 made their
                      # first drag step jump 20 units in y.
                      "box_y": float(self.target.get("_box_y", -20.0))}
        if kind in ("axis", "saxis") or (kind == "scube" and axis != "all"):
            b = basis.get(axis, np.array([1.0, 0.0, 0.0])) if axis in "xyz" else basis[axis]
            view = c - np.asarray(cam_eye, "f8")
            view /= max(np.linalg.norm(view), 1e-9)
            n = np.cross(b, view)          # plane contains axis AND camera eye
            nn = np.linalg.norm(n)
            if nn < 1e-9:                  # looking straight down the axis: bail
                self._drag = None
                return
            n = n / nn
            self._drag["plane_n"] = n
            # Grab offset measured ON the axis: drags move DELTAS from this, so
            # the object never jumps to the cursor. (Old bug: the first move
            # added the whole center->hit vector — an instant snap-in offset —
            # and near-parallel rays projected to astronomic distances.)
            p0 = self._axis_hit(o, d, c, b)
            self._drag["t0"] = float((p0 - c) @ b)
            self._drag["start_hit"] = p0.tolist()
            if kind != "axis":
                t0 = self._drag["t0"]
                self._drag["saxis_t0"] = t0 if abs(t0) > 1e-3 else L * 0.1
        elif kind == "plane":
            b1, b2 = basis[axis[0]], basis[axis[1]]
            dn = np.asarray(d, "f8")
            dn = dn / max(np.linalg.norm(dn), 1e-12)
            # Screen-facing drag plane through the gizmo centre (Blender-style):
            # cursor motion maps ~1:1 to world units at the gizmo depth, so
            # sensitivity is uniform and — unlike the constraint-plane solve —
            # a cursor sliding toward the plane's horizon cannot diverge.
            self._drag["plane_n"] = -dn
            p0 = self._hit(o, d, c, -dn)               # ray point nearest the centre
            if p0 is None:
                self._drag = None
                return
            self._drag["start_hit"] = p0.tolist()
            self._drag["k0"] = (float((p0 - c) @ b1), float((p0 - c) @ b2))
        elif kind == "circle":
            self._drag["plane_n"] = n = basis[axis]
            p0 = self._hit(o, d, c, n)
            self._drag["start_hit"] = p0.tolist() if p0 is not None else None
            if p0 is not None:
                self._drag["circle_v0"] = (p0 - c).tolist()
        else:  # trackball / scube-all
            n = -np.asarray(d, "f8")
            self._drag["plane_n"] = n
            p0 = self._hit(o, d, c, n)
            self._drag["start_hit"] = p0.tolist() if p0 is not None else None
            if kind == "scube":
                dirv = np.array([1.0, 1.0, 1.0]) / math.sqrt(3.0)
                v = float((p0 - c) @ dirv) if p0 is not None else 0.0
                self._drag["all_t0"] = v if abs(v) > 1e-3 else L * 0.1
            else:
                self._drag["k0"] = ((p0 - c).tolist() if p0 is not None
                                    else [0.0, 0.0, 0.0])

    def _hit(self, o, d, c, n):
        denom = float(d @ n)
        if abs(denom) < 1e-6:
            return None
        t = float((c - o) @ n) / denom
        if t < 0:
            return None
        return o + d * t

    @staticmethod
    def _axis_hit(o, d, c0, b):
        """Closest point ON the axis line to the (degenerate) ray lying in the plane."""
        r = o - c0
        A = float(d @ d)
        B = float(d @ b)
        C = float(b @ b)
        D1 = float(d @ r)
        D2 = float(b @ r)
        denom = A * C - B * B
        if abs(denom) < 1e-12 or C < 1e-12:
            return c0
        u = (A * D2 - B * D1) / denom
        return c0 + b * u

    GRAZE_TOL = 0.02      # |cos| below which a drag ray is "in-plane": refuse, never teleport

    def drag(self, o, d, cam_eye):
        if not self._drag or not self.target:
            return False
        drag = self._drag
        kind, axis = drag["kind"], drag["axis"]
        o = np.asarray(o, "f8")
        d = np.asarray(d, "f8")
        c0 = np.array([drag["start_pos"][0],
                       drag["start_pos"][1] + drag.get("box_y", -20.0),
                       drag["start_pos"][2]])
        basis = self.basis()
        if kind == "axis":
            b = basis[axis]
            # Closest approach of the mouse ray to the axis: bounded for EVERY
            # cursor position (a ray-plane solve explodes near edge-on angles).
            t = float((self._axis_hit(o, d, c0, b) - c0) @ b)
            dt = t - drag.get("t0", 0.0)
            self.target["pos"] = [drag["start_pos"][i] + dt * b[i] for i in range(3)]
            return True
        if kind == "saxis" or (kind == "scube" and axis != "all"):
            b = basis[axis]
            t = float((self._axis_hit(o, d, c0, b) - c0) @ b)
            t0 = drag.get("saxis_t0", 1.0)
            f = max(t / t0, 0.02) if abs(t0) > 1e-6 else 1.0
            idx = AXES[axis]
            self.target["scale"] = [s * (f if i == idx else 1.0)
                                    for i, s in enumerate(drag["start_scale"])]
            return True
        denom = float(d @ drag["plane_n"])
        if abs(denom) < self.GRAZE_TOL:      # nearly edge-on: refuse this step
            return False
        p = self._hit(o, d, c0, drag["plane_n"])
        if p is None:
            return False
        if kind == "plane":
            du = p - c0
            a1, a2 = axis[0], axis[1]
            k0 = drag.get("k0", (0.0, 0.0))
            k1 = float(du @ basis[a1]) - k0[0]
            k2 = float(du @ basis[a2]) - k0[1]
            pos = list(drag["start_pos"])
            for i in range(3):
                pos[i] += basis[a1][i] * k1 + basis[a2][i] * k2
            self.target["pos"] = pos
            return True
        if kind == "circle":
            v0 = np.array(drag.get("circle_v0", [0.0, 0.0, 0.0]), "f8")
            if float(np.linalg.norm(v0)) < 1e-9:
                return False
            v = p - c0
            b = basis[axis]
            cos_ = np.clip(float(v0 @ v) / (max(np.linalg.norm(v0) * np.linalg.norm(v), 1e-9)), -1, 1)
            ang = math.acos(cos_) * float(np.sign(np.dot(np.cross(v0, v), b)))
            r = list(drag["start_rot"])
            r[AXES[axis]] += ang
            self.target["rot"] = r
            return True
        if kind == "scube" and axis == "all":
            dirv = np.array([1.0, 1.0, 1.0]) / math.sqrt(3.0)
            t = float((p - c0) @ dirv)
            t0 = drag.get("all_t0", 1.0)
            f = max(t / t0, 0.02) if abs(t0) > 1e-6 else 1.0
            self.target["scale"] = [s * f for s in drag["start_scale"]]
            return True
        if kind == "trackball":
            du = (p - c0) - np.array(drag.get("k0", [0.0, 0.0, 0.0]), "f8")
            self.target["pos"] = [drag["start_pos"][i] + du[i] for i in range(3)]
            return True
        return False

    def end_drag(self):
        self._drag = None

    def active_handle(self):
        if self._drag:
            return (self._drag["kind"], self._drag["axis"])
        return None
