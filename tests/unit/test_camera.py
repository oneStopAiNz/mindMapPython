import math

from mindmap.render.camera import OrbitCamera
from mindmap.spec_constants import CAMERA, CONTROLS


def approx(vec, expect, tol=1e-3):
    return all(abs(a - b) <= tol for a, b in zip(vec, expect))


def test_home_pose_reproduces_start_position():
    c = OrbitCamera()
    assert approx(c.position(), CAMERA.start_position, 1e-3)
    assert approx(c.target, CAMERA.start_target)


def test_distance_clamps():
    c = OrbitCamera()
    for _ in range(50):
        c.wheel_dolly(-1000)   # zoom in hard
    assert c.distance >= CONTROLS.min_distance
    for _ in range(60):
        c.wheel_dolly(1000)    # zoom out hard
    assert c.distance <= CONTROLS.max_distance


def test_polar_clamp_never_below_floor():
    c = OrbitCamera()
    for _ in range(50):
        c.orbit(0, 200, 600)   # drag down = increase elevation
    assert c.elevation >= 0.0  # polar <= 90deg => elevation never negative


def test_set_state_roundtrip_from_saved_scene():
    c = OrbitCamera()
    c.set_state((0, 200, -400), (0, 0, 0))
    assert approx(c.position(), (0, 200, -400), 1e-3)
    c.set_state((10, 210, -390), (10, 10, 10))
    assert approx(c.target, (10, 10, 10))
    assert approx(c.position(), (10, 210, -390), 1e-3)


def test_orbit_right_drag_convention():
    c = OrbitCamera()
    az0 = c.azimuth
    c.orbit(100, 0, 600)       # right-drag left->right rotates
    assert c.azimuth != az0
