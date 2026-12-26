"""Orbit camera for the preview viewport.

Button semantics follow the original web app's OrbitControls subclass, but the
strict web-parity constraint was lifted (PLAN.md §12 D25): the app now extends
the scheme with a dedicated up/down mouse pan.

Button mapping:
    LEFT   = PAN (ground-plane; camera screen-plane when screen_space_panning)
    MIDDLE = PAN UP/DOWN along world Y
    RIGHT  = ROTATE (orbit)
    WHEEL  = DOLLY
Clamps: distance 100..800 (View ▸ Free Zoom lifts this to 5..20000),
polar <= 90 deg, home pose = (0,200,-400)@origin.

The projection's clip planes AND focal length (vertical FOV) live on the
camera (near/far/fov, Camera ▸ Camera Clipping Planes…): paint, picking and
the SAO depth uniforms all read them, so the pick ray always matches what the
frame shows. Since 2026-12-26 all three persist per scene (scene.json
`camera_view`); the spec values are only the defaults for scenes that
predate the feature.
"""

from __future__ import annotations

import math

from mindmap.spec_constants import CAMERA, CONTROLS

# keep the pivot in a sane band around the skyline/topics
MIN_TARGET_Y = -100.0
MAX_TARGET_Y = 600.0

# frustum clip-plane bands for set_clipping() (Camera ▸ Camera Clipping
# Planes…); the defaults still come from the CAMERA spec
CLIP_NEAR_MIN = 0.01
CLIP_NEAR_MAX = 100.0
CLIP_FAR_MIN = 100.0
CLIP_FAR_MAX = 20000.0

# focal-length band for set_fov()/set_focal_length(): generous lens range
# around the spec 60 deg (≈ 20.8 mm on a 24 mm-tall sensor).
FOV_MIN = 5.0
FOV_MAX = 150.0
FOCAL_SENSOR_MM = 24.0      # vertical sensor height mapping mm <-> degrees


def fov_from_focal_mm(mm: float) -> float:
    """35mm-equivalent vertical focal length -> vertical FOV degrees."""
    return math.degrees(2.0 * math.atan(FOCAL_SENSOR_MM / 2.0 / max(float(mm), 0.1)))


def focal_mm_from_fov(fov_deg: float) -> float:
    """Vertical FOV degrees -> 35mm-equivalent vertical focal length (mm)."""
    half = math.tan(math.radians(max(0.1, min(179.9, float(fov_deg)))) / 2.0)
    return FOCAL_SENSOR_MM / 2.0 / max(half, 1e-9)

# free-zoom bands (View ▸ Free Zoom): the spec dolly clamp is replaced by these
# wide safety rails — never zero distance (NaN spherical), never beyond the
# far-plane ceiling the clipping dialog can set.
FREE_MIN_DISTANCE = 5.0
FREE_MAX_DISTANCE = 20000.0


class OrbitCamera:
    def __init__(self):
        self.target = [0.0, 0.0, 0.0]
        # View ▸ Free Zoom: set before the first _clamp_dist call below.
        self.free_zoom = False
        # derive spherical from CAMERA.start_position relative to start_target
        px, py, pz = CAMERA.start_position
        tx, ty, tz = CAMERA.start_target
        dx, dy, dz = px - tx, py - ty, pz - tz
        self.distance = math.sqrt(dx * dx + dy * dy + dz * dz)
        self.distance = self._clamp_dist(self.distance)
        self.elevation = math.asin(max(-1.0, min(1.0, dy / self.distance)))
        self.azimuth = math.atan2(dx, -dz)     # 0 => behind camera on -Z, like web home
        self.screen_space_panning = CONTROLS.screen_space_panning
        # frustum clip planes + focal length (Camera ▸ Camera Clipping Planes…):
        # live state; since 2026-12-26 persisted per scene via scene.json's
        # additive `camera_view` key — scenes without it start from the spec
        # defaults exactly like the old always-session-only behaviour did.
        self.near = CAMERA.near
        self.far = CAMERA.far
        self.fov = CAMERA.fov

    # ---- derived state -------------------------------------------------------
    def position(self) -> tuple[float, float, float]:
        d = self.distance
        return (
            self.target[0] + d * math.cos(self.elevation) * math.sin(self.azimuth),
            self.target[1] + d * math.sin(self.elevation),
            self.target[2] - d * math.cos(self.elevation) * math.cos(self.azimuth),
        )

    def _clamp_dist(self, d: float) -> float:
        if self.free_zoom:
            return max(FREE_MIN_DISTANCE, min(FREE_MAX_DISTANCE, d))
        return max(CONTROLS.min_distance, min(CONTROLS.max_distance, d))

    @staticmethod
    def _clamp_y(y: float) -> float:
        return max(MIN_TARGET_Y, min(MAX_TARGET_Y, y))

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

    def set_clipping(self, near: float, far: float) -> tuple[float, float]:
        """Retune the frustum clip planes (Camera ▸ Camera Clipping Planes…).
        Clamped into the CLIP_* bands; a pair with near >= far keeps the far
        plane and pulls near down to half of it. Returns the effective pair."""
        near = max(CLIP_NEAR_MIN, min(CLIP_NEAR_MAX, float(near)))
        far = max(CLIP_FAR_MIN, min(CLIP_FAR_MAX, float(far)))
        if near >= far:
            near = far * 0.5
        self.near, self.far = near, far
        return self.near, self.far

    def set_fov(self, fov_deg: float) -> float:
        """Retune the projection's vertical field of view (the dialog's
        *Focal length* slider routes mm through here). Clamped to the FOV_*
        band; returns the effective degrees."""
        self.fov = max(FOV_MIN, min(FOV_MAX, float(fov_deg)))
        return self.fov

    def set_focal_length(self, focal_mm: float) -> tuple[float, float]:
        """35mm-equivalent vertical focal length -> set_fov(). Returns the
        effective (fov_deg, focal_mm) pair (the mm is re-derived so the two
        readings can never disagree at the clamped band edges)."""
        fov = self.set_fov(fov_from_focal_mm(focal_mm))
        return fov, focal_mm_from_fov(fov)

    def set_free_zoom(self, on: bool) -> bool:
        """View ▸ Free Zoom: swap the spec 100..800 dolly clamp for the wide
        FREE_MIN..FREE_MAX safety rails. Turning it OFF re-clamps the current
        distance at once, instead of snapping on the next wheel tick."""
        self.free_zoom = bool(on)
        if not self.free_zoom:
            self.distance = self._clamp_dist(self.distance)
        return self.free_zoom

    def pan(self, dx_px: float, dy_px: float, view_h: int = 600) -> None:
        """Left-drag pan. screen_space_panning=False (default): pan along the
        world XZ ground; True: pan along the camera's screen plane, which gives
        a vertical component as soon as the camera looks down."""
        k = self.distance / max(view_h, 1) * 1.6
        ca, sa = math.cos(self.azimuth), math.sin(self.azimuth)
        right = (ca, 0.0, sa)
        if self.screen_space_panning:
            se, ce = math.sin(self.elevation), math.cos(self.elevation)
            glide = (-sa * se, ce, ca * se)      # camera up projected for screen pan
        else:
            glide = (sa, 0.0, -ca)               # ground-forward
        self.target[0] += (-dx_px * right[0] + dy_px * glide[0]) * k
        self.target[1] = self._clamp_y(self.target[1] + dy_px * glide[1] * k)
        self.target[2] += (-dx_px * right[2] + dy_px * glide[2]) * k

    def pan_vertical(self, dy_px: float, view_h: int = 600) -> None:
        """Middle-drag: raise/lower the pivot along world Y (up/down pan).
        Dragging down moves the content down = pivot rises, matching the
        content-follows-cursor convention of pan()."""
        k = self.distance / max(view_h, 1) * 1.6
        self.target[1] = self._clamp_y(self.target[1] + dy_px * k)

    def set_state(self, position, target) -> None:
        """Restore camera from scene.json camera.position + controls.target."""
        tx, ty, tz = target
        self.target = [tx, ty, tz]
        px, py, pz = position
        dx, dy, dz = px - tx, py - ty, pz - tz
        self.distance = self._clamp_dist(math.sqrt(dx * dx + dy * dy + dz * dz))
        self.elevation = math.asin(max(-1.0, min(1.0, dy / max(self.distance, 1e-6))))
        self.azimuth = math.atan2(dx, -dz)
