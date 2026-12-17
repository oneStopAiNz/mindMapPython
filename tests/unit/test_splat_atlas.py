"""Slot allocator for the splat atlas (assets/splat_atlas.py): pure Python."""

from mindmap.assets.splat_atlas import SlotAtlas


def test_ranges_are_contiguous_and_disjoint():
    a = SlotAtlas(100)
    r1 = a.alloc("a", 30, frame=1)
    r2 = a.alloc("b", 20, frame=1)
    assert r1 == (0, 30) and r2 == (30, 20)
    assert a.used() == 50
    assert a.range_of("b") == (30, 20)


def test_same_key_keeps_its_range():
    a = SlotAtlas(100)
    first = a.alloc("a", 30, frame=1)
    assert a.alloc("a", 30, frame=2) == first


def test_freed_ranges_merge_and_are_reused():
    a = SlotAtlas(100)
    a.alloc("a", 30, frame=1)
    a.alloc("b", 30, frame=1)
    a.alloc("c", 40, frame=1)
    a.free("a")
    a.free("b")
    assert a.alloc("d", 60, frame=2) == (0, 60)      # a and b merged into one 60-slot gap


def test_least_recently_used_record_is_evicted_when_full():
    a = SlotAtlas(100)
    a.alloc("old", 50, frame=1)
    a.alloc("new", 50, frame=5)
    got = a.alloc("fresh", 40, frame=6)              # both are older than this frame
    assert got == (0, 40)
    assert "old" not in a and "new" in a


def test_records_used_this_frame_are_never_evicted():
    a = SlotAtlas(100)
    a.alloc("a", 60, frame=7)
    a.alloc("b", 40, frame=7)
    assert a.alloc("c", 10, frame=7) is None         # everything is in use this frame
    assert "a" in a and "b" in a


def test_too_large_or_empty_requests_are_refused():
    a = SlotAtlas(100)
    assert a.alloc("big", 101, frame=1) is None
    assert a.alloc("empty", 0, frame=1) is None
    assert a.used() == 0


def test_free_of_unknown_key_is_a_no_op():
    a = SlotAtlas(100)
    a.free("nothing")
    assert a.alloc("a", 100, frame=1) == (0, 100)
