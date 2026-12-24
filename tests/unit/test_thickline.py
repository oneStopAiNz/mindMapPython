"""Screen-space thick-line ribbon builder (render/thickline.py).

Pure-math gate for the rotate-gizmo thickness fix: glLineWidth > 1 is ignored
on the app's core profile, so rings draw as two-triangle ribbons whose width
the shader controls. These tests pin the vertex grammar the shader expects —
no Qt, no GL."""

import numpy as np

from mindmap.render.thickline import _TS, ribbon_attributes


def test_ribbon_shape_and_layout():
    pts = np.array([[0, 0, 0], [1, 0, 0], [2, 0, 0], [2, 3, 0]], "f4")
    col = (1.0, 0.25, 0.0)
    attrs = ribbon_attributes(pts, col)
    assert attrs.shape == (12, 11)               # 2 segments x 6 verts, 11 f4
    for k in range(2):
        seg = attrs[k * 6:(k + 1) * 6]
        p0 = pts.reshape(-1, 2, 3)[k, 0]
        p1 = pts.reshape(-1, 2, 3)[k, 1]
        assert np.allclose(seg[:, 0:3], p0)      # p0 repeated per row
        assert np.allclose(seg[:, 3:6], p1)
        assert np.allclose(seg[:, 6:8], _TS)     # (t, s) ribbon template
        assert np.allclose(seg[:, 8:11], np.tile(col, (6, 1)))


def test_ribbon_is_two_triangles_per_segment():
    # the (t, s) pairs must trace a quad: (0,-), (0,+), (1,-), (1,-), (0,+), (1,+)
    want = [(0.0, -0.5), (0.0, 0.5), (1.0, -0.5),
            (1.0, -0.5), (0.0, 0.5), (1.0, 0.5)]
    assert [tuple(r) for r in _TS] == want


def test_odd_vertex_count_is_a_programming_error():
    import pytest
    with pytest.raises(ValueError):
        ribbon_attributes(np.zeros((3, 3), "f4"), (1, 0, 0))


def test_thick_segments_still_ship_as_line_lists():
    """Gizmo circle primitives remain (2n, 3) LINES lists — the paint pass
    converts them to ribbons, so picking/geometry stay untouched."""
    from mindmap.render.gizmo import Gizmo
    g = Gizmo()
    g.mode = "rotate"
    g.target = {"pos": [0, 0, 0], "rot": [0, 0, 0], "scale": [1, 1, 1]}
    g.enabled = g.visible = True
    rings = [p for p in g.primitives(np.array([0.0, 0.0, -300.0]))
             if p[1] == "circle"]
    assert rings and all(len(p[0]) % 2 == 0 for p in rings)
