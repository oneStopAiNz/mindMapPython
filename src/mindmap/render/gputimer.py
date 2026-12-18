"""Honest GPU-side stage timers: GL_TIME_ELAPSED query pairs (P2d).

Every splat EMA in the app so far times CPU *submission* (perf_counter around
the dispatch calls). With a deep command queue that hid where frame time
actually goes — contract redesignSplatRender.md §10 P1 rows: the mirror-era
"atlas −24 %" was a submission-side illusion. A glFinish bench shows a frame's
total; these pairs attribute it: begin(key)/end() bracket GPU work (the dense
sort chain, the splat draw) and poll() collects elapsed GPU nanoseconds once,
non-blocking, one command-stream behind.

The entry points are GL 3.3 core: opengl32.dll only exports 1.1, so they must
come from wglGetProcAddress with a current context — the same ctypes loader
pattern as splatsort_gpu._probe_barrier. On probe failure every method is a
no-op, no stats are written, and harnesses fall back to the submission EMAs.

Discipline: GL_TIME_ELAPSED allows ONE active pair per context — begin() while
a pair is open is ignored (work stays untimed, never mis-attributed). Results
are collected oldest-first: a query's commands complete in stream order, so
the head is the only one worth a glGetQueryObjectuiv probe; poll() never
blocks. u32 GL_QUERY_RESULT saturates at ~4.3 s (NVIDIA), far above any frame.
"""

from __future__ import annotations

import ctypes
import os
from collections import deque

GL_TIME_ELAPSED = 0x88BF
GL_QUERY_RESULT = 0x8866
GL_QUERY_RESULT_AVAILABLE = 0x8867

_fns = None
_probed = False


def _load():
    """Resolve the query entry points once (None when unavailable). Must run
    with a current GL context — GpuTimer is built lazily inside paint."""
    global _fns, _probed
    if _probed:
        return _fns
    _probed = True
    try:
        try:                                    # Windows: wglGetProcAddress
            windll = ctypes.windll
            windll.opengl32.wglGetProcAddress.restype = ctypes.c_void_p

            def addr(name):
                p = windll.opengl32.wglGetProcAddress(name.encode("ascii"))
                if not p or p in (1, 2, 3, 4):   # (FARPROC)-1..-4 are failures
                    raise OSError("wglGetProcAddress")
                return p

            ftyp = ctypes.WINFUNCTYPE
        except AttributeError:                    # Linux/BSD: libGL / glX
            lib = ctypes.CDLL("libGL.so.1")
            try:
                lib.glXGetProcAddressARB.restype = ctypes.c_void_p

                def addr(name, _lib=lib):
                    p = _lib.glXGetProcAddressARB(name.encode("ascii"))
                    if not p:
                        raise OSError("glXGetProcAddressARB")
                    return p
            except (AttributeError, OSError):
                def addr(name, _lib=lib):       # static core GL export
                    return _lib[name]

            ftyp = ctypes.CFUNCTYPE
        _u = ctypes.c_uint
        _fns = {
            "gen": ftyp(None, _u, ctypes.POINTER(_u))(addr("glGenQueries")),
            "delq": ftyp(None, _u, ctypes.POINTER(_u))(addr("glDeleteQueries")),
            "begin": ftyp(None, _u, _u)(addr("glBeginQuery")),
            "end": ftyp(None, _u, _u)(addr("glEndQuery")),
            "get": ftyp(None, _u, _u, ctypes.POINTER(_u))(
                addr("glGetQueryObjectuiv")),
        }
    except (AttributeError, OSError):
        _fns = None
    return _fns


class GpuTimer:
    """A ring of ``depth`` query pairs. begin(key)/end() around GPU work;
    poll() drains finished pairs as [(key, ms)] (empty while the GPU lags).
    Inert unless the ``MINDMAP_SPLAT_TIMER`` env is ``"1"`` (opt-in: open
    time-elapsed pairs across a driver TDR make an un-recoverable reset
    more likely, and the stage stats are diagnostics only — the shipped
    app path therefore never queries; benches/harnesses opt in)."""

    def __init__(self, ctx, depth: int = 4):
        self.ctx = ctx
        # OPT-IN by design (2026-12-19): open query pairs across a driver
        # TDR turn a recoverable desktop hiccup into a process abort, and
        # these stats are diagnostics only. Harnesses/benches set
        # MINDMAP_SPLAT_TIMER=1; the shipped app path never touches GL
        # queries unless the user asks.
        self._f = _load() if os.environ.get("MINDMAP_SPLAT_TIMER") == "1" \
            else None
        self._free = deque()
        self._pending = deque()          # (key, id) in command-stream order
        self._open = None
        self._all = []
        self.enabled = False
        if self._f is None:
            return
        try:
            ids = (ctypes.c_uint * int(depth))()
            self._f["gen"](ctypes.c_uint(depth), ids)
            self._all = [int(i) for i in ids]
        except Exception:               # noqa: BLE001 — no queries: stay dark
            self._f = None
            return
        self._free.extend(self._all)
        self.enabled = True

    def begin(self, key: str) -> bool:
        if self._f is None or self._open is not None or not self._free:
            return False
        self._open = (key, self._free.popleft())
        try:
            self._f["begin"](GL_TIME_ELAPSED, ctypes.c_uint(self._open[1]))
        except OSError:                       # driver went away mid-session
            self._f, self._open = None, None
            return False
        return True

    def end(self) -> None:
        if self._open is None or self._f is None:
            return
        key, q = self._open
        self._open = None
        try:
            self._f["end"](GL_TIME_ELAPSED, ctypes.c_uint(q))
        except OSError:
            self._f = None
            return
        self._pending.append((key, q))

    def poll(self) -> list:
        """(key, ms) for every completed pair, oldest first, never blocking."""
        out = []
        while self._pending and self._f is not None:
            key, q = self._pending[0]
            av = ctypes.c_uint(0)
            try:
                self._f["get"](q, GL_QUERY_RESULT_AVAILABLE, ctypes.byref(av))
                if not av.value:
                    break
                ns = ctypes.c_uint(0)
                self._f["get"](q, GL_QUERY_RESULT, ctypes.byref(ns))
            except Exception:           # noqa: BLE001 — degrade to silent
                self._f = None
                break
            self._pending.popleft()
            self._free.append(q)
            out.append((key, ns.value / 1e6))
        return out

    def release(self):
        if self._f is not None and self._all:
            try:
                arr = (ctypes.c_uint * len(self._all))(*self._all)
                self._f["delq"](ctypes.c_uint(len(self._all)), arr)
            except Exception:           # noqa: BLE001
                pass
        self._all = []
        self._free.clear()
        self._pending.clear()
        self._open = None


class stage:
    """``with stage(timer, key):`` — brackets the block's GPU work; a no-op
    when the timer is None, disabled, busy or the ring is empty."""

    def __init__(self, timer, key: str):
        self.t = timer
        self.key = key
        self.on = False

    def __enter__(self):
        self.on = self.t is not None and self.t.begin(self.key)
        return self

    def __exit__(self, *exc):
        if self.on:
            self.t.end()
            self.on = False
        return False
