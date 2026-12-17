import numpy as np

from mindmap.app.keymap import SPEC_BINDINGS
from mindmap.app.viewport_lod_rings import SPHERE_SEGMENTS, sphere_vertices


def test_star_key_bound_to_lod_rings():
    rows = [b for b in SPEC_BINDINGS if b.key == "*"]
    assert [b.action for b in rows] == ["toggle_lod_rings"]


def test_sphere_vertices_lie_on_radius_about_centre():
    centre = np.array([1.0, -2.0, 3.0])
    v = sphere_vertices(centre, 5.0)
    assert v.shape == (3 * SPHERE_SEGMENTS * 2, 3)
    assert np.allclose(np.linalg.norm(v - centre, axis=1), 5.0, atol=1e-4)
