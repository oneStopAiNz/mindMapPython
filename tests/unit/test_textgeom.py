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
    # "Topic 1" single-line-ish widths in font units (SIZE=74 scale): ~<600
    m = build_text_mesh(face, "Topic")
    p = m["position"]
    w = p[:, 0].max() - p[:, 0].min()
    assert 100 < w < 600
