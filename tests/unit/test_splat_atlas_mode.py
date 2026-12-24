"""P1 (redesignSplatRender.md): atlas mode resolution + residency routing.

Pure-logic tests, no GL: mode resolution, the word-wise live mask rebuild
(equivalence against the old bool/packbits oracle), the diff span, the fade
range table, atlas age-out and the chunk_ready / atlas_settled gates.
"""

import numpy as np
import pytest


# ------------------------------------------------------------ mode resolution
def test_resolve_mode_precedence():
    from mindmap.app.viewport_splat_atlas import resolve_mode
    assert resolve_mode(None, "auto", True) == "draw"      # P1.5 re-arm
    assert resolve_mode(None, "auto", False) == "off"
    assert resolve_mode(None, "check", True) == "check"   # config explicit
    assert resolve_mode(None, "off", True) == "off"
    assert resolve_mode(None, "draw", False) == "draw"    # explicit draw sticks
    assert resolve_mode("draw", "off", True) == "draw"    # env wins
    assert resolve_mode("1", None, True) == "check"       # legacy alias
    assert resolve_mode("bogus", "check", False) == "check"
    assert resolve_mode("", "auto", True) == "draw"


def test_config_validator_rejects_unknown_atlas(tmp_path, monkeypatch):
    import json
    from mindmap import config
    bad = tmp_path / "mindmap.json"
    bad.write_text(json.dumps({"splat": {"atlas": "yes"}}), encoding="utf-8")
    with pytest.raises(ValueError):
        config.splat_atlas(config.load_config(bad))
    ok = tmp_path / "ok.json"
    ok.write_text(json.dumps({"splat": {"atlas": "draw"}}), encoding="utf-8")
    assert config.splat_atlas(config.load_config(ok)) == "draw"


# ------------------------------------------------------------ live mask
def _oracle(ranges, capacity):                        # the pre-P1 implementation
    bits = np.zeros(-(-int(capacity) // 32) * 32, bool)
    for start, length in ranges:
        bits[int(start):int(start) + int(length)] = True
    return np.packbits(bits, bitorder="little").view("<u4").copy()


def _clip(ranges, cap):
    """Clip to [0, cap) exactly as live_words does, dropping empty rows.
    Returns (start, LENGTH) pairs — the oracle's (and live_words') input shape."""
    out = []
    for s, l in ranges:
        a, b = max(0, int(s)), min(cap, int(s) + int(l))
        if a < b:
            out.append((a, b - a))
    return out


@pytest.mark.parametrize("ranges,cap", [
    ([(0, 3), (40, 2)], 64),
    ([(0, 32)], 64), ([(0, 33)], 64), ([(1, 31)], 64), ([(3, 29)], 64),
    ([(32, 32)], 64), ([(0, 0)], 64), ([(5, 0)], 64), ([(64, 5)], 64),
    ([(60, 10)], 64), ([(0, 97)], 97), ([(0, 100)], 96),
    ([(-4, 8)], 32), ([(10, 5), (11, 3), (40, 40)], 100),
    ([(30, 4)], 64), ([(31, 33)], 64), ([(33, 31)], 64), ([(1, 33)], 64),
    ([(0, 64)], 64), ([(5, 59)], 64),
])
def test_live_words_matches_the_bit_array_oracle(ranges, cap):
    from mindmap.render.splatatlas_gpu import live_words
    got = live_words(ranges, cap)
    want = _oracle(_clip(ranges, cap), cap)
    assert got.dtype == np.dtype("<u4")
    assert got.shape == want.shape, (got, want)
    assert np.array_equal(got, want), (got.hex(), want.hex())


def test_live_words_random_ranges_match_oracle():
    rng = np.random.default_rng(21)
    cap = 1000
    for _ in range(30):
        ranges = []
        for _ in range(rng.integers(0, 9)):
            s = int(rng.integers(-10, cap + 10))
            ranges.append((s, int(rng.integers(0, 200))))
        from mindmap.render.splatatlas_gpu import live_words
        got = live_words(ranges, cap)
        want = _oracle(_clip(ranges, cap), cap)
        assert np.array_equal(got, want)


def test_live_patches_rebuild_exactly_the_changed_words():
    from mindmap.render.splatatlas_gpu import live_patches, live_words
    rng = np.random.default_rng(4)
    cap = 4096
    pool = [(s, int(rng.integers(1, 61))) for s in range(0, cap - 61, 61)]
    prev, mask = None, np.zeros(cap // 32, "<u4")
    for _ in range(60):
        cur = {r for r in pool if rng.random() < 0.6}
        if prev is not None and rng.random() < 0.5:        # usual: a small edit
            cur = prev ^ {pool[int(rng.integers(len(pool)))]}
        for first, words in live_patches(cur, prev, cap):
            mask[first:first + len(words)] = words
        assert np.array_equal(mask, live_words(sorted(cur), cap))
        prev = cur
    assert live_patches(prev, prev, cap) == []              # unchanged: no upload
    one = live_patches({(64, 32)}, set(), 1 << 20)
    assert [(f, len(w)) for f, w in one] == [(2, 1)]


# ------------------------------------------------------------ fade table
class _FA:
    """Minimal atlas stand-in: known slot ranges only."""
    def __init__(self, ranges):
        class _A:
            def __init__(self, rr):
                self.rr = rr

            def range_of(self, key):
                return self.rr.get(key)
        self.atlas = _A(ranges)


def test_fade_table_rows_sorted_deduped_and_sparse():
    from mindmap.app.viewport_splat_atlas import fade_table
    atlas = _FA({"a": (0, 10), "b": (10, 20), "c": (40, 5)})
    members = [
        {"sha": "a", "_fade": 1.0},            # opaque: absent
        {"sha": "b", "_fade": 0.4},            # fade-old partner
        {"sha": "c", "_fade": 0.25},           # blend partner
        {"sha": "b", "_fade": 0.7},            # same slot again: dimmer wins
        {"sha": "d", "_fade": 0.5},            # not placed: absent
    ]
    rows = fade_table(members, atlas)
    assert rows == [(10, 30, 0.4), (40, 45, 0.25)]


def test_fade_table_empty_when_nothing_fades():
    from mindmap.app.viewport_splat_atlas import fade_table
    atlas = _FA({"a": (0, 10)})
    assert fade_table([{"sha": "a"}], atlas) == []


# ------------------------------------------------------------ atlas records
class FakeTex:
    def __init__(self, size, dtype):
        self.w, self.h = size
        self.dtype = dtype
        self.filter = self.repeat_x = self.repeat_y = None

    def write(self, data, viewport=None):
        pass

    def release(self):
        pass


class FakeCtx:
    def texture(self, size, comps, dtype):
        return FakeTex(size, dtype)

    def framebuffer(self, color_attachments):
        return None


def _payload(n):
    rng = np.random.default_rng(n)
    return {"n": n, "has_sh": True,
            "center": rng.uniform(-4, 4, (n, 3)).astype("f4"),
            "quat": np.ones((n, 4), "f2"),
            "scale": np.exp(rng.uniform(-6, -3, (n, 3))).astype("f2"),
            "color": rng.uniform(-0.5, 1.5, (n, 3)).astype("f2"),
            "alpha": rng.uniform(0.02, 1.0, n).astype("f4"),
            "sh": rng.uniform(-1, 1, (n, 45)).astype("f2")}


def test_age_out_frees_anything_unplaced_stalls_ago():
    from mindmap.render.splatatlas_gpu import SplatAtlasGpu
    a = SplatAtlasGpu(FakeCtx(), capacity=200, sh_degree=0)
    pl = _payload(50)
    assert a.place("p", 50, frame=0) is not None
    a.upload("p", pl, 60)                       # partial
    assert not a.ready("p")
    assert a.place("q", 40, frame=0) is not None
    a.upload("q", _payload(40), 1 << 30)        # complete
    assert a.ready("q")
    assert a.age_out(30, 60) == 0               # nothing stale yet
    assert a.place("q", 40, frame=50) is not None   # re-referenced: restamped
    assert a.age_out(101, 60) == 1              # p (unplaced since 0) aged out
    assert "p" not in a._rec and "p" not in a.atlas
    assert "q" in a.atlas                       # fresh stamp saved q
    assert a.age_out(160, 60) == 1              # q abandoned too -> ages (LRU teeth)
    assert "q" not in a.atlas
    assert a.range_ready("q") is False and not a.all_ready(["q"])
    assert a.all_ready([])


def test_all_ready_and_range_ready_semantics():
    from mindmap.render.splatatlas_gpu import SplatAtlasGpu
    a = SplatAtlasGpu(FakeCtx(), capacity=100, sh_degree=0)
    assert not a.range_ready("missing") and not a.ready("missing")
    a.place("m", 10, frame=1)
    assert not a.range_ready("m")               # placed but nothing uploaded
    a.upload("m", _payload(10), 1 << 30)
    assert a.range_ready("m") and a.all_ready([])


# ------------------------------------------------- residency routing (mixin)
def _make_vp():
    """A bare object wearing the atlas mixin — enough for chunk_ready,
    atlas_settled and _atlas_mode (no GL, no Viewport)."""
    from mindmap.app.viewport_splat_atlas import SplatAtlasMixin

    class VPProbe(SplatAtlasMixin):
        def __init__(self):
            self.asset_stats = {}
            self._splat_bundles = {}
            self._splat_payloads = {}
            self._splat_gpu = type("G", (), {"entries": {}})()

    return VPProbe()


def test_chunk_ready_routes_per_record_when_off():
    vp = _make_vp()
    vp._atlas_active = "off"
    assert not vp.chunk_ready("x")              # no entries yet
    vp._splat_gpu.entries["x"] = {"resident": True, "rec": type("R", (), {"ready": True})()}
    assert vp.chunk_ready("x")


def test_chunk_ready_and_settled_use_atlas_in_draw_mode():
    vp = _make_vp()
    vp._atlas_active = "draw"
    assert not vp.chunk_ready("x")              # no atlas made yet
    vp._atlas = type("A", (), {"ready": lambda s, k: k == "ok"})()

    class _B:
        n = 2

    class _ST:
        complete = lambda s: True
        blocks = _B()
        drawn = np.array([1, 1])
        chunks = {(0, 1): {"sha": "x"}, (1, 1): {"sha": "ok"}}

    vp._splat_bundles["b"] = _ST()
    assert vp.chunk_ready("ok") and not vp.chunk_ready("x")
    assert not vp.atlas_settled()               # "x" (drawn, resident) missing
    vp._splat_bundles["b"].chunks[(0, 1)] = {"sha": "ok"}
    assert vp.atlas_settled()
    vp._atlas_active = "off"                    # per-record gate ignores atlas
    assert vp.atlas_settled()


# ------------------------------------------------- mirror pressure throttle
class _FakeSlotAtlas:
    def __init__(self):
        self.ranges = {}
        self.used_n = 0

    def __contains__(self, key):
        return key in self.ranges

    def alloc(self, key, n, frame):
        self.ranges[key] = (self.used_n, n)
        self.used_n += n
        return self.ranges[key]

    def range_of(self, key):
        return self.ranges.get(key)

    def used(self):
        return self.used_n


class _FakeAtlas:
    """Atlas double: place records and report a fixed pressure; nothing ever
    finishes uploading (ready False) so the intake decision is what gets tested."""
    def __init__(self, pressure):
        self.atlas = _FakeSlotAtlas()
        self.capacity = 1000
        self._p = float(pressure)
        self.placed = []
        self._rec = {}

    def pressure(self):
        return self._p

    def partial_count(self):
        return 0

    def place(self, key, n, frame):
        self.placed.append(key)
        rng = self.atlas.alloc(key, n, frame)
        self._rec.setdefault(key, [0, n])
        return rng[0]

    def ready(self, key):
        return False

    def upload(self, key, payload, budget):
        return 0

    def check(self, key, payload):
        return True


def _mirror_nodes():
    pl = lambda sha, n: {"sha": sha, "n": n}
    nodes = [
        {"_bundle": True, "sha": "p1"},                       # visible primary
        {"_bundle": True, "sha": "pf1", "_role": "pf"},       # prefetch (secondary)
        {"_bundle": True, "sha": "fb1", "_role": "fb"},       # blend partner
        {"_bundle": True, "sha": "fo1", "_role": "fo"},       # fade-old
    ]
    payloads = {x["sha"]: pl(x["sha"], 100) for x in nodes}
    return nodes, payloads


def test_mirror_serves_primaries_and_refuses_secondaries_when_tight():
    vp = _make_vp()
    vp._atlas_active = "draw"
    vp._atlas = _FakeAtlas(0.95)                  # above HIGH -> tight
    nodes, payloads = _mirror_nodes()
    vp._splat_payloads = payloads

    class _B:
        n = 1

    class _ST:
        complete = lambda s: True
        blocks = _B()
        drawn = np.array([3])
        chunks = {(0, 3): {"sha": "warm1", "n": 50}}

    vp._splat_bundles = {"s": _ST()}
    vp._splat_payloads["warm1"] = {"sha": "warm1", "n": 50}
    streaming = vp._atlas_mirror(nodes, frame=1)
    assert streaming
    # tight: visible primaries still serve; OFF-SCREEN warm + secondaries gate
    assert "p1" in vp._atlas.placed
    assert "warm1" not in vp._atlas.placed
    assert not any(k in vp._atlas.placed for k in ("pf1", "fb1", "fo1"))
    assert vp.asset_stats["atlas_tight"] == 1 and vp.asset_stats["atlas_skipped"] == 4
    # hysteresis: still tight at 0.85 (between LOW 0.80 and HIGH 0.92)
    vp._atlas._p = 0.85
    vp._atlas_mirror(nodes, frame=2)
    assert vp._atlas_tight
    # below LOW: released, gated records accepted again
    vp._atlas._p = 0.7
    vp._atlas.placed.clear()
    vp._atlas_mirror(nodes, frame=3)
    assert not vp._atlas_tight
    assert {"pf1", "fb1", "fo1"} <= set(vp._atlas.placed)


def test_mirror_sticky_blend_cap_keeps_resident_partners():
    """A blend partner already resident keeps its slot even when higher-priority
    incoming partners overflow the cap — the drawn blend set must not reshuffle
    (which re-triggered the global sort on a still camera)."""
    from mindmap.app.viewport_splat_atlas import ATLAS_BLEND_CAP
    vp = _make_vp()
    vp._atlas_active = "draw"
    vp._atlas = _FakeAtlas(0.5)                   # not tight
    vp._splat_bundles = {}                        # no warm pass
    nodes = [{"_bundle": True, "sha": "fb_low", "_role": "fb", "_lod_prio": 0.0}]
    for i in range(ATLAS_BLEND_CAP + 12):         # overflow the cap with newcomers
        nodes.append({"_bundle": True, "sha": f"fb{i}", "_role": "fb",
                      "_lod_prio": 100.0 + i})
    vp._splat_payloads = {n["sha"]: {"sha": n["sha"], "n": 10} for n in nodes}
    vp._atlas.place("fb_low", 10, 0)              # resident BEFORE this paint
    vp._atlas.placed.clear()
    vp._atlas_mirror(nodes, frame=1)
    assert "fb_low" in vp._atlas.placed           # sticky: resident survives
    assert vp.asset_stats["atlas_skipped"] == 13  # 1 resident + 47 new = cap 48


def test_mirror_check_mode_never_throttles():
    vp = _make_vp()
    vp._atlas_active = "check"
    vp._atlas = _FakeAtlas(0.99)
    nodes, payloads = _mirror_nodes()
    vp._splat_payloads = payloads
    vp._splat_bundles = {}
    vp._atlas_mirror(nodes, frame=1)
    assert {"p1", "pf1", "fb1", "fo1"} <= set(vp._atlas.placed)
