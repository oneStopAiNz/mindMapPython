"""render/glinfo.py — the VRAM overcommit guard (2026-12-19 TDR incident).

The pure helpers are tested against a faked vram_kib (no GL); one GPU-marked
test checks the real query returns sane bounds (or None on non-NVIDIA).
"""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest

pytest.importorskip("moderngl")

from mindmap.render import glinfo


def test_vram_slots_and_free_bytes_math(monkeypatch):
    gib = 1024 * 1024  # KiB per GiB
    monkeypatch.setattr(glinfo, "vram_kib", lambda: (8 * gib, 2 * gib))
    # margin comes off the AVAILABLE figure; 320 MiB default
    expect = (2 * gib - glinfo.MARGIN_KIB) * 1024
    assert glinfo.free_bytes() == expect
    assert glinfo.vram_slots(184) == expect // 184
    assert glinfo.vram_slots(184, floor=10 ** 9) == 10 ** 9   # floor wins low
    assert glinfo.vram_slots(0) == expect                      # bps>=1 clamp


def test_clamp_cache_bytes(monkeypatch):
    class C:
        def __init__(self, cap):
            self.cap_bytes = cap

    gib = 1024 ** 3
    monkeypatch.setattr(glinfo, "vram_kib",
                        lambda: (6 * 1024 * 1024, (2 * 1024 - 320) * 1024))
    c = C(10 * gib)                      # oversized 10 GB config on a 6 GB card
    glinfo.clamp_cache_bytes(c)
    assert c.cap_bytes <= 2 * gib        # clamped under the reported free pool
    small = C(64 * 1024 * 1024)          # under-budget caps untouched
    glinfo.clamp_cache_bytes(small)
    assert small.cap_bytes == 64 * 1024 * 1024


def test_unknown_vram_leaves_budgets_alone(monkeypatch):
    class C:
        cap_bytes = 10 * 1024 ** 3

    monkeypatch.setattr(glinfo, "vram_kib", lambda: None)
    assert glinfo.free_bytes() is None
    assert glinfo.vram_slots(184) is None
    c = C()
    glinfo.clamp_cache_bytes(c)          # no query -> keep the config number
    assert c.cap_bytes == 10 * 1024 ** 3


def test_dead_probe_degrades_to_none():
    """If the entry points are unresolvable (no libGL) or no context was
    current at probe time, every helper returns None — the app keeps its
    config-only budgets instead of clamping against garbage."""
    saved = glinfo._fns, glinfo._probed
    try:
        glinfo._fns, glinfo._probed = None, True
        assert glinfo.vram_kib() is None
        assert glinfo.free_bytes() is None
        assert glinfo.vram_slots(184) is None

        class C:
            cap_bytes = 10 * 1024 ** 3

        c = C()
        glinfo.clamp_cache_bytes(c)
        assert c.cap_bytes == 10 * 1024 ** 3
    finally:
        glinfo._fns, glinfo._probed = saved


def test_real_driver_query_bounds():
    moderngl = pytest.importorskip("moderngl")
    try:
        ctx = moderngl.create_standalone_context(require=430)
    except Exception:
        pytest.skip("no GL context available")
    try:
        v = glinfo.vram_kib()
        if v is None:
            pytest.skip("NVX_gpu_memory_info absent (non-NVIDIA driver)")
        tot, av = v
        assert tot > 0 and 0 <= av <= tot
        assert glinfo.free_bytes(0) == av * 1024
    finally:
        ctx.release()
