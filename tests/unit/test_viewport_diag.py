"""Diagnostic overlay (` key): box geometry and key binding."""

import numpy as np

from mindmap.app.keymap import SPEC_BINDINGS, GLOBAL_KEYS, Keymap
from mindmap.app.viewport_diag import DIAG_FAR, DIAG_NEAR, box_vertices


def test_each_box_is_twelve_edges_on_its_own_extent():
    centers = np.array([[1.0, 2.0, 3.0], [-4.0, 0.0, 0.5]])
    halves = np.array([[1.0, 0.5, 2.0], [0.25, 0.25, 0.25]])
    v = box_vertices(centers, halves)
    assert v.shape == (2 * 24, 3) and v.dtype == np.float32
    for b in range(2):
        pts = v[b * 24:(b + 1) * 24]
        lo, hi = centers[b] - halves[b], centers[b] + halves[b]
        assert np.allclose(pts.min(axis=0), lo) and np.allclose(pts.max(axis=0), hi)
        corners = {tuple(p) for p in pts}
        assert len(corners) == 8                       # eight distinct corners
        # every edge joins corners that differ in exactly one axis
        for e in range(12):
            a, z = pts[2 * e], pts[2 * e + 1]
            assert np.count_nonzero(np.abs(a - z) > 1e-6) == 1


def test_near_and_far_colours_are_distinct_and_dark_red_is_dark():
    assert DIAG_NEAR[1] > DIAG_NEAR[0] and DIAG_NEAR[1] > DIAG_NEAR[2]
    assert DIAG_FAR[0] > DIAG_FAR[1] and max(DIAG_FAR) < 0.5


def test_box_distance_is_zero_inside_and_to_the_nearest_face_or_corner():
    from mindmap.assets.sog_lod_select import box_distance
    c, h = np.zeros((1, 3)), np.ones((1, 3))
    assert box_distance(c, h, [0.5, 0.0, 0.0])[0] == 0.0          # camera inside the box
    assert np.isclose(box_distance(c, h, [3.0, 0.0, 0.0])[0], 2.0)  # beside the x = 1 face
    assert np.isclose(box_distance(c, h, [2.0, 2.0, 0.0])[0], np.sqrt(2.0))  # past a corner


def test_backtick_toggles_diagnostics():
    rows = [b for b in SPEC_BINDINGS if b.key == "`"]
    assert [b.action for b in rows] == ["toggle_diagnostics"]
    assert rows[0].when == ()


def test_backslash_toggles_lod_osd():
    """App addition (2026-12-24): the `\\` key toggles the LOD budget numbers
    panel (app/viewport_lod_osd.py) — the diagnostic for vanishing chunks."""
    rows = [b for b in SPEC_BINDINGS if b.key == "\\"]
    assert [b.action for b in rows] == ["toggle_lod_osd"]
    assert rows[0].when == ()
    assert "\\" in GLOBAL_KEYS
    km = Keymap()
    hits = []
    km.handlers["toggle_lod_osd"] = lambda: hits.append("osd")
    assert km.dispatch("\\") == "toggle_lod_osd"
    assert hits == ["osd"]
