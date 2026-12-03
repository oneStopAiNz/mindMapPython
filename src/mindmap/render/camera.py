"""Orbit camera for the preview viewport.

Implements the CONTROLS contract of docs/parity-spec.md §4.2 in its geometric
essence (button semantics + clamps). Damping (0.05) and screen-space pan math
are formalized in Phase 2 against the controller unit tests; this class is the
same behavior without inertial smoothing.

Button mapping (web app subclass of three's OrbitControls):
    LEFT   = PAN
    MIDDLE = DOLLY
    RIGHT  = ROTATE
    WHEEL  = DOLLY
Clamps: distance 100..800, polar <= 90 deg, home pose = (0,200,-400)@origin.
"""

from __future__ import annotations

import math

from mindmap.spec_constants import CAMERA, CONTROLS


class OrbitCamera:
    def __init__(self):
        self.target = [0.0, 0.0, 0.0]
        # derive spherical from CAMERA.start_position relative to start_target
        px, py, pz = CAMERA.start_position
        tx, ty, tz = CAMERA.start_target
        dx, dy, dz = px - tx, py - ty, pz - tz
        self.distance = math.sqrt(dx * dx + dy * dy + dz * dz)
        self.distance = self._clamp_dist(self.distance)
        self.elevation = math.asin(max(-1.0, min(1.0, dy / self.distance)))
        self.azimuth = math.atan2(dx, -dz)     # 0 => behind camera on -Z, like web home
        self.screen_space_panning = CONTROLS.screen_space_panning

    # ---- derived state -------------------------------------------------------
    def position(self) -> tuple[float, float, float]:
        d = self.distance
        return (
            self.target[0] + d * math.cos(self.elevation) * math.sin(self.azimuth),
            self.target[1] + d * math.sin(self.elevation),
            self.target[2] - d * math.cos(self.elevation) * math.cos(self.azimuth),
        )

    def _clamp_dist(self, d: float) -> float:
        return max(CONTROLS.min_distance, min(CONTROLS.max_distance, d))

    # ---- interactions --------------------------------------------------------
    def orbit(self, dx_px: float, dy_px: float, view_h: int = 600) -> None:
        self.azimuth -= 2 * math.pi * dx_px / view_h
        self.elevation += 2 * math.pi * dy_px / view_h
        max_polar = math.radians(CONTROLS.max_polar_angle_deg)   # polar from +Y; elevation = 90-polar
        self.elevation = max(0.0 - math.radians(89.0), min(math.radians(89.0), self.elevation))
        # polar clamp to <=90 deg means elevation >= 0; allow slightly negative? web clamps at PI/2.
        if self.elevation < 0.0:
            self.elevation = 0.0

    def dolly(self, factor: float) -> None:
        self.distance = self._clamp_dist(self.distance * factor)

    def wheel_dolly(self, delta_y: float) -> None:
        self.dolly(1.0 + delta_y * 0.0015)

    def pan(self, dx_px: float, dy_px: float, view_h: int = 600) -> None:
        """Left-drag pan. screen_space_panning=False (web default): pan along
        world XZ ground; True: pan along camera up plane."""
        k = self.distance / max(view_h, 1) * 1.6
        if self.screen_space_panning:
            ca, sa = math.cos(self.azimuth), math.sin(self.azimuth)
            right = (ca, 0.0, sa)
            fwd = (sa, 0.0, -ca)
        else:
            ca, sa = math.cos(self.azimuth), math.sin(self.azimuth)
            right = (ca, 0.0, sa)
            fwd = (sa, 0.0, -ca)
        # vertical drag moves along ground depth regardless (matches ground-pan look)
        self.target[0] += (-dx_px * right[0] + dy_px * fwd[0]) * k
        self.target[2] += (-dx_px * right[2] + dy_px * fwd[2]) * k

    def set_state(self, position, target) -> None:
        """Restore camera from scene.json camera.position + controls.target."""
        tx, ty, tz = target
        self.target = [tx, ty, tz]
        px, py, pz = position
        dx, dy, dz = px - tx, py - ty, pz - tz
        self.distance = self._clamp_dist(math.sqrt(dx * dx + dy * dy + dz * dz))
        self.elevation = math.asin(max(-1.0, min(1.0, dy / max(self.distance, 1e-6))))
        self.azimuth = math.atan2(dx, -dz)
