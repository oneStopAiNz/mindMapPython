"""Splat atlas textures (phase 4 step 2): slot -> texel mapping, checked without GL.

FakeCtx stands in for moderngl: its textures are numpy arrays with the same
write/read viewport semantics, so SplatAtlasGpu runs its real index math.
"""

import numpy as np
import pytest

from mindmap.render.splatatlas_gpu import SplatAtlasGpu, bytes_per_splat, texel_runs
from mindmap.render.splatpack import pack_core, pack_sh, pack_shape, sh_stride


class FakeTex:
    def __init__(self, size, dtype):
        self.w, self.h = size
        self.arr = np.zeros((self.h, self.w, 4), dtype)
        self.dtype = dtype
        self.filter = self.repeat_x = self.repeat_y = None

    def write(self, data, viewport):
        x, y, w, h = viewport
        self.arr[y:y + h, x:x + w] = np.frombuffer(data, self.dtype).reshape(h, w, 4)

    def read(self, viewport):
        x, y, w, h = viewport
        return np.ascontiguousarray(self.arr[y:y + h, x:x + w]).tobytes()

    def release(self):
        pass


class FakeFbo:
    def __init__(self, tex):
        self.tex = tex

    def read(self, viewport, components, dtype):
        x, y, w, h = viewport
        return np.ascontiguousarray(self.tex.arr[y:y + h, x:x + w]).astype(dtype).tobytes()

    def release(self):
        pass


class FakeCtx:
    def texture(self, size, comps, dtype):
        return FakeTex(size, dtype)

    def framebuffer(self, color_attachments):
        return FakeFbo(color_attachments[0])


def _payload(rng, n):
    q = rng.normal(size=(n, 4))
    q /= np.linalg.norm(q, axis=1, keepdims=True)
    return {"n": n, "has_sh": True,
            "center": rng.uniform(-4, 4, (n, 3)).astype("f4"),
            "quat": q.astype("f2"),
            "scale": np.exp(rng.uniform(-6, -3, (n, 3))).astype("f2"),
            "color": rng.uniform(-0.5, 1.5, (n, 3)).astype("f2"),
            "alpha": rng.uniform(0.02, 1.0, n).astype("f4"),
            "sh": rng.uniform(-1, 1, (n, 45)).astype("f2")}


def _naive(first, count, width):
    return [(t % width, t // width) for t in range(first, first + count)]


def _covered(runs, width):
    out = []
    for x, y, w, h, _ in runs:
        out += [(x + i, y + j) for j in range(h) for i in range(w)]
    return out


@pytest.mark.parametrize("first,count,width", [
    (0, 1, 8), (5, 3, 8), (7, 2, 8), (0, 16, 8), (3, 40, 8), (8, 8, 8),
    (6, 27, 5), (13, 1, 5), (0, 0, 8),
])
def test_texel_runs_cover_exactly_the_naive_texels(first, count, width):
    runs = texel_runs(first, count, width)
    assert len(runs) <= 3
    assert sorted(_covered(runs, width)) == sorted(_naive(first, count, width))


def test_texel_runs_source_offsets_follow_the_texel_order():
    first, count, width = 6, 27, 5
    for x, y, w, h, src in texel_runs(first, count, width):
        for j in range(h):
            for i in range(w):
                t = first + src + j * w + i
                assert (t % width, t // width) == (x + i, y + j)


def test_bytes_per_splat_matches_the_three_textures():
    assert bytes_per_splat(1) == 16 + 3 * 8 + sh_stride(1) * 8
    assert bytes_per_splat(3) == 16 + 3 * 8 + sh_stride(3) * 8


def test_records_round_trip_through_their_slots():
    rng = np.random.default_rng(7)
    atlas = SplatAtlasGpu(FakeCtx(), capacity=300, sh_degree=1)
    a, b = _payload(rng, 37), _payload(rng, 101)
    sa = atlas.place("a", a["n"], frame=1)
    sb = atlas.place("b", b["n"], frame=1)
    assert sa == 0 and sb == 37
    bps = bytes_per_splat(1)
    for _ in range(40):                                  # small budget: many slices
        if atlas.ready("a") and atlas.ready("b"):
            break
        atlas.upload("a", a, 5 * bps)
        atlas.upload("b", b, 5 * bps)
    assert atlas.ready("a") and atlas.ready("b")
    for key, pl in (("a", a), ("b", b)):
        assert atlas.check(key, pl)
        for i in (0, pl["n"] // 2, pl["n"] - 1):
            core, shape = atlas.read_splats(key, i)
            want_core = pack_core({"n": 1, "center": pl["center"][i:i + 1],
                                   "alpha": pl["alpha"][i:i + 1]})
            assert np.allclose(core[0], want_core[0])
            want_shape = pack_shape({"n": 1, "quat": pl["quat"][i:i + 1],
                                     "scale": pl["scale"][i:i + 1],
                                     "color": pl["color"][i:i + 1]})
            assert np.allclose(shape, want_shape.reshape(-1, 4), atol=1e-3)


def test_sh_texels_follow_the_packer_at_the_slot():
    rng = np.random.default_rng(3)
    atlas = SplatAtlasGpu(FakeCtx(), capacity=50, sh_degree=1)
    pa, pb = _payload(rng, 10), _payload(rng, 12)
    atlas.place("a", 10, 1)
    atlas.place("b", 12, 1)
    atlas.upload("a", pa, 10**9)
    atlas.upload("b", pb, 10**9)
    start = atlas.atlas.range_of("b")[0]
    k = sh_stride(1)
    sh_want = pack_sh(pb, 1).reshape(-1, 4)
    raw = atlas.tex[2].arr.reshape(-1, 4)
    assert np.allclose(raw[start * k:(start + 12) * k], sh_want, atol=1e-3)


def test_live_words_set_exactly_the_ranges_bits():
    from mindmap.render.splatatlas_gpu import live_words
    words = live_words([(0, 3), (40, 2)], 64)
    assert words.dtype == np.dtype("<u4") and len(words) == 2
    assert int(words[0]) == 0b111 and int(words[1]) == 0x300
    rng = np.random.default_rng(11)
    cap = 200
    bits = np.zeros(cap, bool)
    ranges = []
    pos = 0
    while pos < cap:
        s = pos + int(rng.integers(0, 9))
        ln = int(rng.integers(0, 15))
        if s + ln > cap:
            break
        ranges.append((s, ln))
        bits[s:s + ln] = True
        pos = s + ln + 1
    w = live_words(ranges, cap)
    got = np.unpackbits(w.view(np.uint8), bitorder="little")[:cap].astype(bool)
    assert np.array_equal(got, bits)


def test_lru_evicts_an_unused_record_when_the_atlas_is_full():
    rng = np.random.default_rng(5)
    atlas = SplatAtlasGpu(FakeCtx(), capacity=100, sh_degree=1)
    assert atlas.place("a", 60, frame=1) == 0
    assert atlas.place("b", 40, frame=2) == 60
    assert atlas.place("b", 40, frame=2) == 60           # same frame: no eviction
    assert atlas.place("c", 50, frame=3) == 0            # evicts "a" (oldest, unused)
    assert "a" not in atlas.atlas
    assert "a" not in atlas._rec and "c" in atlas._rec
    assert atlas.place("b", 40, frame=3) == 60           # touched this frame: kept
    assert atlas.place("d", 50, frame=3) is None         # "b" and "c" are used this frame
    pl = _payload(rng, 50)
    atlas.upload("c", pl, 10**9)
    assert atlas.ready("c") and atlas.check("c", pl)


def test_capacity_and_attr_rows_clamp_to_free_vram(monkeypatch):
    """TDR guard (render/glinfo.py, 2026-12-19): an oversized
    splat.lod_budget must never demand more eager VRAM than the driver
    reports free; unknown VRAM keeps the config number untouched. (Attr
    rows are deliberately NOT clamped — a near-zero clamp would silently
    drop every survivor; a failed attr allocation instead trips the
    existing _attr_off degradation to the fat draw program.)"""
    import mindmap.render.splatatlas_gpu as sag

    monkeypatch.setattr(sag, "vram_slots", lambda bps, **kw: 64)
    atlas = SplatAtlasGpu(FakeCtx(), capacity=1000, sh_degree=1)
    assert atlas.capacity == 64                        # the 1000 was refused
    atlas.ensure_attr(12_000)                          # rows follow the ask
    assert atlas.attr_rows == 12_000

    monkeypatch.setattr(sag, "vram_slots", lambda bps, **kw: None)
    atlas = SplatAtlasGpu(FakeCtx(), capacity=1000, sh_degree=1)
    assert atlas.capacity == 1000                      # unknown -> config wins
