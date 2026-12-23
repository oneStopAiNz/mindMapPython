"""Fit-the-selection framing — the replacement for the deprecated 'f' fly.

The web-parity focus fly (ActionsMixin.focus_selection: bbox centre plus a
fixed (0, 100, -200) settle offset) never measured the entity, so a huge
splat/GLB framed cropped and a small topic framed mostly empty air.
frame_selection solves the camera distance from the selection's world AABB
and the live frustum angles instead, keeps the current orbit direction, and
deliberately IGNORES every camera rule (dolly clamp 100-800, free-zoom rails,
target-Y band, polar clamp): tween_camera writes raw camera state, so the
item ends up centred and fully in view, period. The old method stays for
legacy callers/tests — see Functions.md §8 and §13.
"""

from __future__ import annotations

import math

from mindmap.spec_constants import CAMERA, TOPIC, TWEEN

FRAME_MARGIN = 1.15       # breathing room: never park a box corner on an edge
FRAME_MIN_DISTANCE = 2.0  # degenerate boxes still need a positive orbit radius


class FrameMixin:
    """Viewport framing api; needs self.camera/tweens/pose_hist/_sel and
    PickMixin.sel_center (composed into the same Viewport)."""

    # ------------------------------------------------------------- selection box
    def sel_bounds(self):
        """(center, half-extents) world AABB of the current selection, or None
        when it has no spatial extent of its own (image plane, not-yet-ready
        asset). Routing mirrors sel_center; the sizes come from the same
        numbers picking and the selection outline use (asset node["half"],
        zone/link adapters, entity scale)."""
        sel = getattr(self, "_sel", None) or {}
        kind, obj = sel.get("kind"), sel.get("obj")
        if kind == "asset":
            if obj is None or obj.get("center") is None or obj.get("half") is None:
                return None
            return ([float(v) for v in obj["center"]],
                    [max(abs(float(v)), 1.0) for v in obj["half"]])
        if kind == "zone":
            a = sel.get("adapter")
            pos, scale = (a.get("pos"), a.get("scale")) if a is not None else (None, None)
            if pos is None or scale is None:
                return None
            return (list(map(float, pos)),
                    [max(abs(float(v)) / 2.0, 0.5) for v in scale])
        c = self.sel_center()
        if c is None:
            return None
        if kind == "link":
            return c, [TOPIC.arrow_select_box / 2.0] * 3
        if kind in ("topic", "filler"):
            scale = (obj or {}).get("scale") or TOPIC.default_scale
            return c, [max(abs(float(v)) / 2.0, 1.0) for v in scale]
        return None

    # ------------------------------------------------------------- distance solve
    def _frame_fit_distance(self, half) -> float:
        """Smallest orbit distance that keeps all eight AABB corners inside the
        frustum for the camera's CURRENT azimuth/elevation (axes follow
        render/camera.py's spherical convention: pos = target + d*u). Per
        corner with view-axis depth dv (toward the eye) and screen offsets
        (lx, ly) the fit needs d >= dv + lx/tan(hfov) and d >= dv +
        ly/tan(vfov); a near-plane slack rides along as a third term so close
        passes never clip the box. Pure math — no clamps, by design."""
        cam = self.camera
        az, el = cam.azimuth, cam.elevation
        u = (math.cos(el) * math.sin(az), math.sin(el), -math.cos(el) * math.cos(az))
        x = (math.cos(az), 0.0, math.sin(az))
        y = (-math.sin(el) * math.sin(az), math.cos(el), math.sin(el) * math.cos(az))
        tan_y = math.tan(math.radians(CAMERA.fov) / 2.0)
        aspect = max(self.width(), 1) / max(self.height(), 1)
        tan_x = max(tan_y * aspect, 1e-6)
        near_slack = cam.near * 1.5
        d = FRAME_MIN_DISTANCE
        for sx in (-1, 1):
            for sy in (-1, 1):
                for sz in (-1, 1):
                    v = (half[0] * sx, half[1] * sy, half[2] * sz)
                    dv = v[0] * u[0] + v[1] * u[1] + v[2] * u[2]
                    lx = abs(v[0] * x[0] + v[1] * x[1] + v[2] * x[2])
                    ly = abs(v[0] * y[0] + v[1] * y[1] + v[2] * y[2])
                    d = max(d, dv + max(lx / tan_x, ly / tan_y, near_slack))
        return d * FRAME_MARGIN

    # -------------------------------------------------------------------- action
    def frame_selection(self):
        """'f' / Edit > Frame Selection (2026-12-23): centre the selection's
        world AABB in the viewport and back off exactly far enough to fit it.
        Azimuth/elevation are preserved (no surprise roll), the pose history
        still records the target so [ / ] walk back, and a selection without a
        box (stale asset row) falls back to its centre + a topic-sized frame.
        Returns the same target label the deprecated focus_selection produced
        (None = nothing to frame) for the status bar."""
        bounds = self.sel_bounds()
        center = self.sel_center() if bounds is None else bounds[0]
        if center is None:
            return None
        half = bounds[1] if bounds is not None else [s / 2.0 for s in TOPIC.default_scale]
        self.pose_hist.push(tuple(center))
        d = self._frame_fit_distance(half)
        az, el = self.camera.azimuth, self.camera.elevation
        pos = (center[0] + d * math.cos(el) * math.sin(az),
               center[1] + d * math.sin(el),
               center[2] - d * math.cos(el) * math.cos(az))
        self.tween_camera(target=tuple(center), position=pos,
                          duration=TWEEN.focus_duration_ms)
        kind = self._sel["kind"]
        obj = self._sel["obj"]
        return (self._sel["uid"] if kind == "topic"
                else self._sel["filler"] if kind == "filler"
                else f"{obj.get('a')}->{obj.get('b')} arrow" if kind == "link"
                else obj.get("name") if obj is not None else kind)
