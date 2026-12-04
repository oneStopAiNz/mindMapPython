"""D24 guard: GL-object churn only while the widget context is CURRENT.

Regression (user report 2026-12-05): the color popup's Apply ran
`_rebuild_dynamic()` straight from a button handler. The context existed but
was NOT current, so the release/create calls ran against stale handles and the
post-chain's fullscreen-quad VAO quietly disappeared — every later scene load
left SAO dead (mask all white, SHADOW TOGGLE visibly doing nothing).
"""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from mindmap.app.viewport_paint import PaintMixin


class _Rec:
    """Every attribute it hands out records a call — touching it means GL work."""

    def __init__(self, log, name):
        self.log, self.name = log, name

    def __getattr__(self, item):
        def call(*a, **k):
            self.log.append(f"{self.name}.{item}")
            return _Rec(self.log, f"{self.name}.{item}")
        return call


class _Stub(PaintMixin):
    def __init__(self, current: bool):
        self.log = []
        self.ctx = _Rec(self.log, "ctx")
        self.p_basic = _Rec(self.log, "p_basic")
        self._gl_current = current
        self._geo = {"lines_vbo": _Rec(self.log, "lines_vbo"),
                     "lines_vao": _Rec(self.log, "lines_vao")}
        self.links = []
        self._links_dirty = False
        self._filler_dirty = None
        self._text_gc = []
        self.updates = 0

    def _topic(self, uid):
        return None

    def update(self):
        self.updates += 1


def test_dynamic_rebuild_defers_when_context_not_current():
    s = _Stub(current=False)
    s._rebuild_dynamic()                       # e.g. from a button/key handler
    assert s.log == []                         # zero GL calls
    assert s._links_dirty is True              # paint will do it
    assert s.updates == 1                      # and a frame was requested


def test_dynamic_rebuild_runs_in_a_current_context():
    s = _Stub(current=True)
    # give it one real link so there IS geometry to upload
    s.links = [{"a": "x", "b": "y"}]
    s._topic = lambda uid: {"pos": [0.0, 70.0, 0.0]}
    s._rebuild_dynamic()
    assert any(c.startswith("ctx.buffer") for c in s.log)
    assert s._line_count and s._arrow_tris
    assert s._links_dirty is False


def test_dynamic_rebuild_never_creates_empty_buffers():
    """Regression (user report): deleting a linked topic pruned every link, so
    _rebuild_dynamic hit `ctx.buffer(b"")` — moderngl rejects a zero-byte buffer
    and it crashed paintGL. With no links there is no geometry, so NOTHING may be
    uploaded and the counts must be 0 (render then skips via _paint_link_overlay)."""
    class _StrictCtx:
        def __init__(self):
            self.buffers = []
        def buffer(self, data, *a, **k):
            if not data:
                raise ValueError("the buffer cannot be empty")   # moderngl rule
            self.buffers.append(bytes(data))
            return _Rec([], "buffer")
        def simple_vertex_array(self, *a, **k):
            return _Rec([], "vao")

    s = _Stub(current=True)
    s.ctx = _StrictCtx()
    s.links = []                          # zero links (all pruned)
    s._topic = lambda uid: None
    s._rebuild_dynamic()                  # must NOT raise
    assert s.ctx.buffers == []            # no empty buffer requested
    assert s._line_count == 0 and s._arrow_tris == 0
    assert "lines_vao" not in s._geo and "arrows_vao" not in s._geo


def test_filler_rebuild_defers_too():
    s = _Stub(current=False)
    s._rebuild_filler_gpu(2)
    assert s.log == [] and s._filler_dirty == 2
    s._rebuild_filler_gpu("all")
    assert s._filler_dirty == "all" and s.log == []


def test_no_context_no_gl_no_crash():
    s = _Stub(current=False)
    s.ctx = None
    s._rebuild_dynamic()
    s._rebuild_filler_gpu()
    assert s._links_dirty is True and s.log == []


def test_text_gc_waits_for_a_current_context():
    """set_message() queues popped text buffers; only paint/load may free them."""
    s = _Stub(current=False)
    s._text_gc = [(_Rec(s.log, "vb"), _Rec(s.log, "nb"))]
    s._text_gc_drain()
    assert s.log == [] and len(s._text_gc) == 1
    s._gl_current = True
    s._text_gc_drain()
    assert sorted(s.log) == ["nb.release", "vb.release"]
    assert s._text_gc == []
