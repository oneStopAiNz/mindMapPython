"""Matrix convention guard tests.

The engine uses MATHEMATICAL numpy matrices (clip = P @ V @ M @ p) uploaded via
mb() (transpose -> GLSL column-major). These regression tests encode that
convention against the web app's observed layout: from the home pose, Topic 1
(x=-100) renders on the RIGHT of screen and Topic 2 (x=+200) on the LEFT,
Topic 3 far-back is above center.
"""

import numpy as np

from mindmap.render.camera import OrbitCamera
from mindmap.render.matrix import look_at, mb, perspective, trs
from mindmap.spec_constants import CAMERA


def project(pos, scale=(50, 100, 50)):
    cam = OrbitCamera()
    eye = np.array(cam.position(), dtype="f8")
    P = perspective(CAMERA.fov, 1214 / 695, CAMERA.near, CAMERA.far)
    V = look_at(eye, tuple(cam.target))
    M = trs(position=(pos[0], pos[1] - 20.0, pos[2]), scale=scale)
    clip = P @ V @ M @ np.array([0.0, 0.0, 0.0, 1.0])
    return clip[:3] / clip[3]


def test_home_pose_looks_at_origin():
    n = project((0, 20, 0))
    assert abs(n[0]) < 0.02 and abs(n[1]) < 0.02 and -1 < n[2] < 1


def test_web_screen_layout():
    # topic1 x=-100,z=-190 => right half, below center (as in 01_home.jpg)
    n1 = project((-100, 70, -190))
    assert n1[0] > 0.15 and n1[1] < 0
    # topic2 x=+200 => left edge
    n2 = project((200, 70, -190))
    assert n2[0] < -0.5
    # topic3 z=+190 => behind origin: higher on screen, mid-left
    n3 = project((150, 70, 190))
    assert n3[1] > 0.15


def test_trs_translation_unscaled_in_column3():
    M = trs(position=(-100, 50, -190), scale=(50, 100, 50))
    assert np.allclose(M[:3, 3], [-100, 50, -190])
    assert M[3, 3] == 1.0
    p = M @ np.array([0.0, 0.0, 0.0, 1.0])
    assert np.allclose(p[:3], [-100, 50, -190])


def test_mb_uploads_column_major_and_depth_in_range():
    n = project((-100, 70, -190))
    assert -1.0 <= n[2] <= 1.0
    M = trs(position=(1, 2, 3))
    b = mb(M)
    assert len(b) == 64
    # GLSL sees G = numpy(bytes interpreted column-major) == M itself
    G = np.frombuffer(b, "f4").reshape(4, 4).T
    assert np.allclose(G, M, atol=1e-6)
