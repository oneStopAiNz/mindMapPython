"""Device-memory introspection: NVX_gpu_memory_info via ctypes (2026-12-19).

Why this exists: splat.lod_budget / splat.gpu_cache_gb are user numbers, and
an oversized pair (budget 16 M + caches 10 GB) makes the app demand ~6 GB of
EAGER texture allocations on a 6 GB card. WDDM then pages the scene during
navigation, the 3D engine stalls past the TDR watchdog, and the driver resets
under the app (observed 2026-12-19: System event 4101 four times in six
minutes, each followed ~4 s later by an nvoglv64 fastfail 0xc0000409 in
python.exe — the "app dies mid-orbit" incident). These helpers ask the driver
what the GPU actually has, so every eager allocation is clamped at the source:
SplatAtlasGpu capacity/attr rows, viewport.py's GpuCache caps.

Detection probes the NVX pnames directly rather than reading an extension
list: on NVIDIA core-profile contexts glGetString(GL_EXTENSIONS) returns
NULL (removed in 3.0) and even glGetStringi enumeration missed the extension
here while the counters themselves read fine (measured RTX 2060, driver
617.14). A driver without the extension writes nothing and sets
GL_INVALID_ENUM — consumed via glGetError before returning, and the value is
treated as unknown (None), so callers keep their config-only budgets.

glGetIntegerv / glGetError are GL 1.1: opengl32.dll / libGL export them
directly — configure the ctypes prototypes IN PLACE (wrapping a _FuncPtr in
CFUNCTYPE builds a callback trampoline whose call is an access violation —
bisected the hard way 2026-12-19). Call sites are paint/init paths, so a
current context exists; without one the calls are documented no-ops and the
result is simply None.
"""

from __future__ import annotations

import ctypes

GL_GPU_MEMORY_INFO_TOTAL_AVAILABLE_MEMORY_NVX = 0x9048
GL_GPU_MEMORY_INFO_CURRENT_AVAILABLE_VIDEX_NVX = 0x9049

#: Headroom kept back from the driver-reported free memory so the compositor,
#: the next frame's transient uploads and Qt never chase the last megabyte.
MARGIN_KIB = 320 * 1024

_fns = None
_probed = False


def _probe():
    """Resolve (glGetIntegerv, glGetError) once; None when libGL is missing."""
    global _fns, _probed
    if _probed:
        return _fns
    try:
        try:                                    # Windows: opengl32.dll
            static = ctypes.windll.opengl32
        except AttributeError:                    # Linux/BSD: libGL
            static = ctypes.CDLL("libGL.so.1")
        gi = static.glGetIntegerv
        gi.restype = None
        gi.argtypes = [ctypes.c_uint, ctypes.POINTER(ctypes.c_int)]
        ge = static.glGetError
        ge.restype = ctypes.c_uint
        ge.argtypes = []
        _fns = {"geti": gi, "err": ge}
    except (AttributeError, OSError):
        _fns = None
    _probed = True
    return _fns


def _clear_errors(fns):
    """Consume any GL_INVALID_ENUM our pname probe may have raised (bounded)."""
    try:
        for _ in range(16):
            if fns["err"]() == 0:
                return
    except OSError:
        pass


def vram_kib():
    """(total_kib, available_kib) driver-reported, or None when unknown."""
    fns = _probe()
    if fns is None:
        return None
    try:
        _clear_errors(fns)
        tot = ctypes.c_int(0)
        av = ctypes.c_int(0)
        fns["geti"](GL_GPU_MEMORY_INFO_TOTAL_AVAILABLE_MEMORY_NVX,
                    ctypes.byref(tot))
        fns["geti"](GL_GPU_MEMORY_INFO_CURRENT_AVAILABLE_VIDEX_NVX,
                    ctypes.byref(av))
    except OSError:
        _clear_errors(fns)
        return None
    _clear_errors(fns)
    if tot.value <= 0:
        return None
    return int(tot.value), max(0, int(av.value))


def free_bytes(margin_kib: int = MARGIN_KIB):
    """Bytes the app may still EAGERLY allocate now (driver-reported free
    minus the working margin), or None when unknown."""
    v = vram_kib()
    if v is None:
        return None
    return max(0, v[1] - int(margin_kib)) * 1024


def vram_slots(bytes_per_item: int, floor: int = 0,
               margin_kib: int = MARGIN_KIB):
    """Items affordable at bytes_per_item each from free_bytes(); None when
    the query is unavailable (callers keep their config-only number)."""
    fb = free_bytes(margin_kib)
    if fb is None:
        return None
    return max(int(floor), fb // max(1, int(bytes_per_item)))


def clamp_cache_bytes(cache, floor: int = 256 * 1024 * 1024,
                      margin_kib: int = MARGIN_KIB) -> None:
    """Shrink a GpuCache-like object's .cap_bytes to the VRAM actually free
    (never below `floor`); no-op when the driver query is unavailable."""
    fb = free_bytes(margin_kib)
    if fb is None or cache.cap_bytes <= fb:
        return
    cache.cap_bytes = max(int(floor), int(fb))
