"""Unit tests for the typeface parser + text geometry pipeline (Phase 4)."""

from pathlib import Path

import numpy as np
import pytest

from mindmap.render.textgeom import build_text_mesh
from mindmap.render.typeface import TypeFace, classify_rings

FONT = Path(__file__).resolve().parents[2] / "src" / "mindmap" / "data" / "fonts" / \
    "helvetiker_bold.typeface.json"


@pytest.fixture(scope="module")
def face():
    return TypeFace(FONT)


def test_font_file_loads(face):
    assert "A" in face.glyphs


def test_glyph_contours_and_winding(face):
    outers, holes = classify_rings(face.contours("B"))
    assert len(outers) == 1 and len(holes) == 2         # B has two counters
    outers, holes = classify_rings(face.contours("o"))
    assert len(outers) == 1 and len(holes) == 1


def test_advance_and_space(face):
    assert face.advance("o") > 0.3
    assert face.is_space(" ")
    assert face.is_space("~") or True                   # unknown must not crash


def test_mesh_generation_caps_oriented(face):
    for txt in ["A", "B", "o", "Topic 1\nEdited Stuff", "SubTopic 1"]:
        m = build_text_mesh(face, txt)
        p, n = m["position"], m["normal"]
        assert len(p) % 3 == 0 and len(p) > 0
        assert np.isfinite(p).all() and np.isfinite(n).all()
        t = len(p) // 3
        pb, nb = p.reshape(t, 3, 3), n.reshape(t, 3, 3)
        fb = np.isclose(pb[:, :, 2], -2.0).all(axis=1)
        ft = np.isclose(pb[:, :, 2], 52.0).all(axis=1)
        assert nb[fb][:, :, 2].mean() < -0.99           # bottom caps face down
        assert nb[ft][:, :, 2].mean() > 0.99            # top caps face up


def test_empty_message_yields_none(face):
    assert build_text_mesh(face, "") is None


def test_dimensions_sane(face):
    # "Topic" width in font units at SIZE=100 scale
    m = build_text_mesh(face, "Topic")
    p = m["position"]
    w = p[:, 0].max() - p[:, 0].min()
    assert 100 < w < 600


# ---------------------------------------------------------------------------
# regressions for the y-flip / bevel-direction bugs (font is y-up natively;
# three uses it UNFLIPPED, and the bevel offsets follow three's getBevelVec)

def test_glyph_upright(face):
    # 'T': wide crossbar must be ABOVE the narrow stem, not below
    p = build_text_mesh(face, "T")["position"]
    y0, y1 = p[:, 1].min(), p[:, 1].max()
    band = (y1 - y0) / 3.0
    top = p[p[:, 1] > y1 - band]
    bot = p[p[:, 1] < y0 + band]
    sx_top = top[:, 0].max() - top[:, 0].min()
    sx_bot = bot[:, 0].max() - bot[:, 0].min()
    assert sx_top > 2.0 * sx_bot


def test_multiline_stacks_downward(face):
    # line 2 must sit BELOW line 1 (three: offsetY -= line_height)
    p = build_text_mesh(face, "I\nI")["position"]
    cap = np.isclose(p[:, 2], -2.0)
    ys = np.sort(p[cap, 1])
    cuts = np.where(np.diff(ys) > 10)[0]
    assert len(cuts) >= 1
    split = ys[cuts].mean()
    upper, lower = p[cap & (p[:, 1] > split)], p[cap & (p[:, 1] <= split)]
    assert len(upper) > 0 and len(lower) > 0
    assert 120 < abs(upper[:, 1].mean() - lower[:, 1].mean()) < 220


def test_bevel_direction(face):
    # shoulders bulge beyond the nominal cap outline; the counter narrows
    # toward the body (three "contract shape / expand holes" at z=0..depth)
    p = build_text_mesh(face, "o")["position"]
    r = np.hypot(p[:, 0], p[:, 1])
    sh = np.isclose(p[:, 2], 0.0)
    cb = np.isclose(p[:, 2], -2.0)
    assert r[sh].max() > r[cb].max() + 3.0
    assert np.sort(r[sh])[:40].mean() < np.sort(r[cb])[:40].mean() - 2.0


def test_mesh_orientation_outward(face):
    # closed mesh with consistent outward normals has positive divergence volume
    for txt in ["H", "o", "Topic 1\nEdited Stuff"]:
        m = build_text_mesh(face, txt)
        p = m["position"].reshape(-1, 3, 3)
        n = m["normal"].reshape(-1, 3, 3)[:, 0, :]
        area = 0.5 * np.linalg.norm(
            np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), axis=1)
        div = float((area * (n * p.mean(axis=1)).sum(axis=1)).sum())
        assert div > 0, txt


def test_normals_welded_smooth(face):
    # circumferential smoothing means each smooth band emits only one distinct
    # normal per ring vertex, shared by its ~4 incident corners; a flat-shaded
    # pipeline gave every corner its own (0% shared).
    m = build_text_mesh(face, "o")
    key = np.round(m["normal"].reshape(-1, 3), 4)
    _, counts = np.unique(key, axis=0, return_counts=True)
    frac_shared = counts[counts >= 2].sum() / len(key)
    assert frac_shared > 0.8


def test_side_wall_no_barrel_bleed(face):
    # the straight side wall (spans z=0..depth) must keep purely radial
    # normals: fillet/cap tilt must never smear along it. With per-band
    # vertex ownership this holds by construction — assert it.
    m = build_text_mesh(face, "o")
    p = m["position"].reshape(-1, 3, 3)
    n = m["normal"].reshape(-1, 3, 3)
    wall = (np.isclose(p[:, :, 2], 0.0).any(axis=1)
            & np.isclose(p[:, :, 2], 50.0).any(axis=1))
    assert wall.any(), "expected side-wall faces"
    assert np.abs(n[wall][:, :, 2]).max() < 0.08


def test_no_duplicate_ring_vertices(face):
    # consecutive-duplicate glyph path points produced zero-length edges
    # (division by zero in the miter math); cleaning must leave none
    for ch in "Bde8@":
        for ring in face.contours(ch):
            d = np.asarray(ring)
            step = np.linalg.norm(np.diff(np.vstack([d, d[:1]]), axis=0), axis=1)
            assert (step > 1e-7).all(), ch   # >1e-4 raw units after cleaning
