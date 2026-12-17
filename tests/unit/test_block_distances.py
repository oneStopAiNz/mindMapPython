import numpy as np
from types import SimpleNamespace

from mindmap.app.viewport_splat_refine import block_boxes, block_distances
from mindmap.assets.sog_lod_select import box_distance
from mindmap.render.matrix import trs


def _surface(mn, mx, n=60):
    """Dense points on the six faces of an axis-aligned box."""
    g = np.linspace(0.0, 1.0, n)
    u, v = np.meshgrid(g, g)
    pts = []
    for axis in range(3):
        for side in (mn[axis], mx[axis]):
            p = np.empty((n * n, 3))
            others = [a for a in range(3) if a != axis]
            p[:, axis] = side
            p[:, others[0]] = mn[others[0]] + u.ravel() * (mx[others[0]] - mn[others[0]])
            p[:, others[1]] = mn[others[1]] + v.ravel() * (mx[others[1]] - mn[others[1]])
            pts.append(p)
    return np.concatenate(pts)


def test_rest_pose_matches_world_aabb_distance():
    st = SimpleNamespace(box_mn=np.array([[-1.0, -4.0, -1.0]]), box_mx=np.array([[1.0, 4.0, 1.0]]))
    model = trs(position=(3.0, -2.0, 5.0), scale=(2.0, 2.0, 2.0))
    eye = np.array([20.0, 7.0, -11.0])
    centers, halves = block_boxes(st, model)
    assert np.allclose(block_distances(st, model, eye)[0],
                       box_distance(centers, halves, eye)[0], atol=1e-9)


def test_tilted_pose_matches_true_rotated_box():
    st = SimpleNamespace(box_mn=np.array([[-1.0, -4.0, -1.0]]), box_mx=np.array([[1.0, 4.0, 1.0]]))
    model = trs(position=(3.0, -2.0, 5.0), rotation_euler=(-1.2, 0.4, 0.1), scale=(2.5, 2.5, 2.5))
    A, t = model[:3, :3], model[:3, 3]
    eye = np.array([14.0, 9.0, -6.0])
    world = _surface(st.box_mn[0], st.box_mx[0]) @ A.T + t
    brute = np.min(np.linalg.norm(world - eye, axis=1))
    exact = block_distances(st, model, eye)[0]
    centers, halves = block_boxes(st, model)
    aabb = box_distance(centers, halves, eye)[0]
    assert abs(exact - brute) < 0.05
    assert aabb < exact - 0.1          # the old world-AABB distance reads closer
