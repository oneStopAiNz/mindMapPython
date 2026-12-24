"""The table-driven record decoder equals the reference decode + packers."""

from pathlib import Path

import numpy as np
import pytest

from mindmap.assets.sog_fast import decode_record
from mindmap.assets.sog_lod import decode_slices
from mindmap.assets.sog_lod_blocks import build_blocks
from mindmap.assets.sog_lod_tree import load_lod_index
from mindmap.render.splatpack import pack_core

FIX = Path(__file__).resolve().parents[1] / "fixtures" / "sog_lod_tiny"


@pytest.mark.parametrize("degree", [0, 1, 2, 3])
def test_matches_the_reference_decoder(degree):
    index = load_lod_index(FIX / "lod-meta.json")
    refs = build_blocks(index, target=10 ** 9).refs
    for key, rr in refs.items():
        want = decode_slices(index, rr, degree, "k")
        got = decode_record(index, rr, degree, "k")
        assert got["n"] == want["n"] and got["has_sh"] == want["has_sh"]
        assert np.array_equal(got["_pk_core"], pack_core(want))
        assert np.array_equal(got["_pk_sh"], want["_pk_sh"])
        a = got["_pk_shape"].reshape(-1, 12).astype("f4")
        b = want["_pk_shape"].reshape(-1, 12).astype("f4")
        assert np.array_equal(a[:, 4:], b[:, 4:])
        assert np.abs(a[:, :4] - b[:, :4]).max() < 2e-3        # f4 vs f8 maths
        for k in ("bbox_min", "bbox_max", "robust_min", "robust_max"):
            assert np.allclose(got[k], want[k], atol=1e-5), k


def test_pivot_shift_equals_shifting_afterwards():
    index = load_lod_index(FIX / "lod-meta.json")
    rr = next(iter(build_blocks(index).refs.values()))
    piv = np.array([1.5, -2.25, 0.125])
    raw, moved = decode_record(index, rr, 1, "k"), decode_record(index, rr, 1, "k", piv)
    assert moved["_shifted"] and not raw["_shifted"]
    assert np.array_equal(moved["center"], raw["center"] - piv.astype("f4"))
    assert np.allclose(moved["bbox_min"], raw["bbox_min"] - piv, atol=1e-5)
    assert np.shares_memory(moved["center"], moved["_pk_core"])


def test_concurrent_opens_decode_a_chunk_once(monkeypatch):
    import threading
    import time
    from concurrent.futures import ThreadPoolExecutor
    from mindmap.assets import sog_lod as S
    made = []

    class Slow:
        nbytes = 10

        def __init__(self, path):
            made.append(threading.get_ident())
            time.sleep(0.05)
    monkeypatch.setattr(S, "ChunkTextures", Slow)
    with ThreadPoolExecutor(6) as ex:
        got = list(ex.map(lambda _i: S.open_chunk("nowhere/once/meta.json"), range(6)))
    assert len(made) == 1 and all(g is got[0] for g in got)
    S._chunks.clear()
