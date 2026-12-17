"""Bundle cull boxes: visibility and the paint pass must cull on the PADDED
box (hard centre bbox + 3 sigma splat reach), never on the tight robust
(p1-p99 centre) box the LOD choice uses. On coarse levels most splats paint
outside their robust box, so a robust-box cull pops whole chunks at the screen
edge while their content is still in frame (the L6-cap pop report). Split out
of test_splat_refine.py for the module-size rule; the fixture helpers mirror
that file."""

import json
import os
import shutil
import time
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np
import pytest

from mindmap.assets.culler import aabb_visible, frustum_planes
from mindmap.app.viewport_splat_refine import block_boxes, block_cull_boxes
from mindmap.render.matrix import look_at, perspective

pytest.importorskip("PySide6")

FIX = Path(__file__).resolve().parents[1] / "fixtures" / "sog_lod_tiny"


@pytest.fixture()
def vp(qapp):
    from mindmap.app.viewport import Viewport
    v = Viewport(boot_scene=False)
    v.splat_lod_bundles = True
    v.resize(800, 600)
    return v


@pytest.fixture()
def bundle(tmp_path):
    root = tmp_path / "bundle"
    shutil.copytree(FIX / "0_0", root / "0_0")
    shutil.copytree(FIX / "0_0", root / "1_0")
    lod = json.loads((FIX / "lod-meta.json").read_text(encoding="utf-8"))
    lod["filenames"] = ["0_0/meta.json", "1_0/meta.json"]
    leaf_b = lod["tree"]["children"][1]["lods"]
    leaf_b["0"]["file"], leaf_b["1"]["file"] = 1, 1
    leaf_b["1"]["offset"] = 1300
    (root / "lod-meta.json").write_text(json.dumps(lod), encoding="utf-8")
    return root / "lod-meta.json"


def _drive(vp, until, timeout=30.0):
    t0 = time.time()
    while time.time() - t0 < timeout:
        vp._splat_pump(ms=None)
        vp._bundle_poll()
        if until():
            return True
        time.sleep(0.005)
    return False


def _open(vp, bundle):
    vp.set_assets([{"file": str(bundle), "kind": "splat", "name": "bundle"}])
    assert _drive(vp, lambda: vp.asset_nodes[0]["state"] == "ready")
    return vp._splat_bundles[str(bundle)], vp.asset_nodes[0]


def test_block_cull_boxes_wrap_the_robust_boxes(vp, bundle):
    st, node = _open(vp, bundle)
    model = np.asarray(vp._bundle_model(node, st), "f8")
    c0, h0 = block_boxes(st, model)
    c1, h1 = block_cull_boxes(st, model)
    assert (h1 > h0).all()                     # strictly padded by 3 sigma
    assert np.all(c1 - h1 <= c0 - h0 + 1e-6)   # containment per corner
    assert np.all(c1 + h1 >= c0 + h0 - 1e-6)


def test_draw_nodes_are_boxed_by_the_padded_cull_box(vp, bundle):
    """The paint pass culls on node center/half; those must be the padded box,
    or coarse splats pop at the screen edge."""
    st, node = _open(vp, bundle)
    model = np.asarray(vp._bundle_model(node, st), "f8")
    checked = 0
    for n in vp._bundle_draw_nodes():
        if n.get("_prefetch"):
            continue
        p = vp._splat_payloads[n["sha"]]
        mn = np.asarray(p["cull_mn"], "f8")
        mx = np.asarray(p["cull_mx"], "f8")
        A, t = model[:3, :3], model[:3, 3]
        want_c = A @ ((mn + mx) * 0.5) + t
        want_h = np.abs(A) @ ((mx - mn) * 0.5)
        assert np.allclose(n["center"], want_c, atol=1e-4)
        assert np.allclose(n["half"], want_h, atol=1e-4)
        checked += 1
    assert checked == st.blocks.n


def test_refine_visibility_follows_the_padded_box(vp, bundle):
    st, node = _open(vp, bundle)
    model = np.asarray(vp._bundle_model(node, st), "f8")
    eye = np.array([0.0, 0.0, 6.0])
    proj = perspective(60.0, 4 / 3, 0.1, 500.0)
    view = look_at(eye, np.array([0.0, 0.0, 0.0]))
    vp._bundle_refine(proj @ view, view, eye, 600)
    planes = frustum_planes(proj @ view)
    assert st.visible.tolist() == \
        aabb_visible(*block_cull_boxes(st, model), planes).tolist()


def test_a_block_whose_reach_grazes_the_frustum_edge_stays_visible(vp, bundle):
    """The pop regression in miniature: shrink the block (auto-fit leaves it
    hundreds of units wide), sit a camera 12 units in front and slide it down
    until the block's robust box is fully OUT past the top plane while its
    padded box (3 sigma splat reach) still grazes it — the band where the old
    cull dropped visible content. Refine must keep such a block visible."""
    st, node = _open(vp, bundle)
    node["transform"]["scale"] = [0.01, 0.01, 0.01]
    model = np.asarray(vp._bundle_model(node, st), "f8")
    rc, rh = block_boxes(st, model)
    cc, ch = block_cull_boxes(st, model)
    b = int(np.argmax((ch - rh).max(1)))       # the block with the most slack
    ex, ey, ez = cc[b]
    proj = perspective(60.0, 4 / 3, 0.1, 500.0)
    fwd = np.array([0.0, 0.0, 1.0])
    hit = None
    for dy in np.arange(0.0, 14.0, 0.02):
        eye = np.array([ex, ey - dy, ez - 12.0])
        view = look_at(eye, eye + fwd)
        planes = frustum_planes(proj @ view)
        tight = bool(aabb_visible(rc[b:b + 1], rh[b:b + 1], planes)[0])
        padded = bool(aabb_visible(cc[b:b + 1], ch[b:b + 1], planes)[0])
        if padded and not tight:
            hit = (eye, view)
            break
    assert hit is not None, "no reach-band pose for this fixture"
    eye, view = hit
    vp._bundle_refine(proj @ view, view, eye, 600)
    assert bool(st.visible[b])                 # visibility follows the PADDED box


# ------------------------------------------------ first-exposure warm uploads
class _WarmRec:
    def __init__(self, cost=1024):
        self.ready = False
        self.last_written = 0
        self._cost = cost

    def upload(self, left, end):
        self.ready = True
        self.last_written = self._cost

    def progress(self):
        return 1.0 if self.ready else 0.0


class _WarmCache:
    def __init__(self, cost=1024):
        self.entries = {}
        self.cost = cost

    def touch(self, sha, payload, frame):
        e = self.entries.setdefault(sha, {"bytes": 1, "last_seen": frame,
                                          "resident": True,
                                          "rec": _WarmRec(self.cost)})
        return e["rec"]

    def drop(self, sha):
        return False


def test_warm_pass_uploads_drawn_records_without_visibility(vp, bundle):
    """The first-tilt pop fix: every block's drawn record is touched and
    streamed by the paint pass even before the block is ever on screen."""
    st, _node = _open(vp, bundle)
    st.visible = np.zeros(st.blocks.n, bool)   # nothing has been on screen
    cache = vp._splat_gpu = _WarmCache()
    _l, _e, streaming = vp._bundle_warm_drawn(1, 1 << 20, None)
    want = {st.chunks[(b, int(st.drawn[b]))]["sha"] for b in range(st.blocks.n)}
    assert set(cache.entries) == want          # every drawn record touched
    assert all(e["rec"].ready for e in cache.entries.values())
    assert streaming                           # first pass reports pumping...
    _l, _e, again = vp._bundle_warm_drawn(2, 1 << 20, None)
    assert not again                           # ...and the second finds it done


def test_warm_pass_respects_the_upload_budget(vp, bundle):
    """One paint's byte budget can run out mid-warm: the pass stops early and
    reports streaming so the paint loop keeps pumping."""
    st, _node = _open(vp, bundle)
    st.visible = np.zeros(st.blocks.n, bool)
    big = 1 << 18                              # the budget itself drains at once
    cache = vp._splat_gpu = _WarmCache(cost=big + 1)
    _l, _e, streaming = vp._bundle_warm_drawn(1, big, None)
    assert streaming
    assert len(cache.entries) < st.blocks.n    # stopped when the bytes ran out
