"""imagePlane entity (app/image_plane.py) — model, persistence, undo, paint.

Rules under test:
  * the scene carries at most ONE plane; loading a PNG makes a record whose
    outliner NAME is the file name and whose pixels resolve through the
    scene-folder contract (same as assets);
  * opacity/visibility are clamped, undoable edits; delete clears the
    "plane" selection; the record is never pickable (it lives outside
    asset_nodes, so PickMixin.pick cannot see it);
  * scene.json round-trips the additive "image_plane" key (legacy files
    decode to None and keep their bytes);
  * the paint hook mirrors the snapshot video overlay: visible + alpha>0
    renders the full-screen quad, hidden/alpha 0 skips, a broken file warns
    ONCE and a replaced uid releases the old texture.
"""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from pathlib import Path

import pytest                                    # noqa: E402
from PIL import Image                            # noqa: E402

from mindmap.app.history import HistoryMixin     # noqa: E402
from mindmap.app.image_plane import ImagePlaneMixin    # noqa: E402
from mindmap.app.viewport_actions import ActionsMixin  # noqa: E402
from mindmap.io.scene_json import decode_scene, encode_scene, norm_plane  # noqa: E402


# --------------------------------------------------------------------- stubs
class _Gizmo:
    def __init__(self):
        self.attached = "unset"
        self.visible = False

    def attach(self, obj):
        self.attached = obj


class Stub(HistoryMixin, ImagePlaneMixin):
    """Minimal host for the plane model + undo: scene lists, status sink,
    selection sink, update counter (no Qt, no GL)."""

    def __init__(self, scene_dir=""):
        self.hist_init()
        self.topics, self.links, self.fillers = [], [], []
        self.asset_nodes, self.asset_manifest = [], []
        self.scene_dir = scene_dir
        self.updates = 0
        self.msgs = []
        self.on_status = self.msgs.append
        self._sel = {"kind": None, "uid": None, "obj": None, "filler": None,
                     "adapter": None}
        self.gizmo = _Gizmo()
        self.select_mode = True
        self.pure_select = False
        self.nodes_selected = []
        self._text_cache, self._text_gc = {}, []     # history._restore touches these
        self._asset_queue, self._splat_queue = [], []

    def nodes_to_manifest(self):
        return []

    def update(self):
        self.updates += 1

    def _set_selection(self, kind, obj, uid=None, filler=None, adapter=None):
        self._sel = {"kind": kind, "uid": uid, "obj": obj, "filler": filler,
                     "adapter": adapter}
        self.gizmo.attach(adapter if adapter is not None else obj)

    def _rebuild_dynamic(self):
        pass

    def _asset_pending_sync(self):
        pass


class ActionsStub(ActionsMixin, Stub):
    """delete_selected / save_state / iter_load_state on a bare host."""

    def __init__(self, scene_dir=""):
        super().__init__(scene_dir)
        self.camera = _Cam()
        self.source_video = ""

    def set_assets(self, entries):
        self.assets_seen = entries
        return 0


class _Cam:
    near = 1.0
    far = 1000.0
    free_zoom = False
    screen_space_panning = False
    target = [0.0, 0.0, 0.0]
    distance = 447.21
    elevation = 0.4
    azimuth = 0.0

    def position(self):
        return (0.0, 200.0, -400.0)

    def set_clipping(self, n, f):
        _Cam.near, _Cam.far = n, f


def _png(tmp: Path, name="snapshot.png", w=6, h=4) -> Path:
    p = tmp / name
    Image.new("RGBA", (w, h), (10, 200, 30, 255)).save(str(p), "PNG")
    return p


# ----------------------------------------------------------------- norm_plane
def test_norm_plane_is_total_and_clamped():
    assert norm_plane(None) is None
    assert norm_plane("junk") is None
    assert norm_plane({"file": "  "}) is None
    rec = norm_plane({"file": "shots\\snap.png", "opacity": "0.25",
                      "visible": "x", "w": "8", "h": "bogus"})
    assert rec["file"] == "shots/snap.png"
    assert rec["name"] == "snap.png"          # defaults to the PNG basename
    assert rec["opacity"] == 0.25
    assert rec["visible"] is True and rec["w"] == 8 and rec["h"] == 0
    assert norm_plane({"file": "a.png", "opacity": 7})["opacity"] == 1.0
    assert norm_plane({"file": "a.png", "opacity": -2})["opacity"] == 0.0


def test_scene_json_roundtrip_and_legacy_inert():
    base = {"topics": [], "links": [], "fillers": [],
            "camera": {"position": [0.0, 200.0, -400.0]}}
    out = encode_scene(dict(base))            # no plane -> key absent
    assert "image_plane" not in out
    rec = norm_plane({"uid": "u1", "file": "shots/snap.png", "name": "snap.png",
                      "opacity": 0.4, "visible": True, "w": 6, "h": 4,
                      "notes": ["aligned with the GLB"]})
    out = encode_scene(dict(base, image_plane=rec))
    assert out["image_plane"] == rec
    assert decode_scene(out)["image_plane"] == rec
    assert decode_scene({})["image_plane"] is None      # legacy scenes


# ----------------------------------------------------------------- model api
def test_add_makes_named_single_plane(tmp_path):
    vp = Stub()
    png = _png(tmp_path, "snapshot.png", 1280, 720)
    rec = vp.add_image_plane(png)
    assert rec["name"] == "snapshot.png"      # item name == PNG name (user rule)
    assert rec["opacity"] == 0.5 and rec["visible"] is True
    assert (rec["w"], rec["h"]) == (1280, 720)
    rec2 = vp.add_image_plane(_png(tmp_path, "second.png"))
    assert vp.image_plane is rec2 and rec2["uid"] != rec["uid"]   # REPLACE, v1


def test_file_stores_scene_relative_and_resolves(tmp_path):
    shots = tmp_path / "shots"
    shots.mkdir()
    png = _png(shots, "snap.png")
    vp = Stub(scene_dir=str(tmp_path))
    rec = vp.add_image_plane(png)
    assert rec["file"] == "shots/snap.png"    # relative like assets/documents
    assert Path(vp.plane_source(rec)).exists()
    vp2 = Stub()                              # abs path outside a scene dir
    rec2 = vp2.add_image_plane(png)
    assert Path(rec2["file"]).is_absolute()
    assert vp2.plane_source(rec2) == rec2["file"]


def test_broken_png_rejected_once_with_status(tmp_path):
    vp = Stub()
    bad = tmp_path / "not-a-png.png"
    bad.write_bytes(b"definitely not an image")
    assert vp.add_image_plane(bad) is None
    assert vp.image_plane is None
    assert any("cannot read" in m for m in vp.msgs)


def test_opacity_visible_setters_and_delete(tmp_path):
    vp = Stub()
    assert vp.set_plane_opacity(0.3) is None          # none loaded yet
    vp.add_image_plane(_png(tmp_path))
    assert vp.set_plane_opacity(2.0) == 1.0           # clamped both ways
    assert vp.set_plane_opacity(-1) == 0.0
    assert vp.set_plane_visible(False) is False
    res = vp.delete_image_plane()
    assert res == ("plane", "snapshot.png")
    assert vp.image_plane is None
    assert vp.delete_image_plane() is None


def test_delete_selected_routes_plane_kind(tmp_path):
    vp = ActionsStub()
    vp.add_image_plane(_png(tmp_path))
    rec = vp.image_plane
    vp._sel = {"kind": "plane", "uid": rec["uid"], "obj": None,
               "filler": None, "adapter": None}
    res = vp.delete_selected()
    assert res == ("plane", "snapshot.png")
    assert vp.image_plane is None and vp._sel["kind"] is None


def test_selecting_a_plane_keeps_the_gizmo_detached(tmp_path):
    from mindmap.app.viewport_pick import PickMixin

    class PS(PickMixin, Stub):
        pass

    vp = PS()
    vp.add_image_plane(_png(tmp_path))
    rec = vp.image_plane
    msg = vp._select_at(("plane", rec))
    assert "image plane" in msg and vp._sel["kind"] == "plane"
    assert vp._sel["obj"] is None and vp.gizmo.attached is None
    assert vp.sel_center() is None            # nothing to fly to


# ---------------------------------------------------------------------- undo
def test_plane_edits_undo_redo_as_one_steps(tmp_path):
    vp = Stub()
    rec = vp.add_image_plane(_png(tmp_path))
    uid = rec["uid"]
    vp.set_plane_opacity(0.9)
    vp.delete_image_plane()
    assert vp.image_plane is None
    assert vp.undo()                          # plane back at 0.9
    assert vp.image_plane["uid"] == uid and vp.image_plane["opacity"] == 0.9
    assert vp.undo()                          # opacity back to the default
    assert vp.image_plane["opacity"] == 0.5
    assert vp.undo()                          # add itself undone -> none
    assert vp.image_plane is None
    assert vp.redo() and vp.image_plane["uid"] == uid   # identity survives


def test_plane_identity_moves_the_fingerprint(tmp_path):
    vp = Stub()
    before = vp._fingerprint()
    rec = vp.add_image_plane(_png(tmp_path))
    assert vp._fingerprint() != before
    f0 = vp._fingerprint()
    rec["opacity"] = 0.33
    assert vp._fingerprint() != f0            # a slider nudge earns an undo step
    rec["opacity"] = 0.5
    assert vp._fingerprint() == f0            # back to the same value, same fp


# --------------------------------------------------------------------- paint
class _U:
    def __init__(self):
        self.value = None


class _Prog:
    def __init__(self):
        self.uniforms = {}

    def __getitem__(self, key):
        return self.uniforms.setdefault(key, _U())


class _Tex:
    def __init__(self):
        self.used = self.released = 0
        self.filter = None
        self.repeat_x = self.repeat_y = True

    def use(self, unit):
        self.used += 1

    def release(self):
        self.released += 1


class _Vao:
    def __init__(self):
        self.draws = 0

    def render(self, mode):
        self.draws += 1


class _Buf:
    def __init__(self, data):
        self.data = data

    def release(self):
        pass


class _Ctx:
    def __init__(self):
        self.progs, self.texs, self.vaos = [], [], []
        self.blend_func = None
        self.enabled = set()

    def program(self, vertex_shader, fragment_shader):
        pr = _Prog()
        self.progs.append(pr)
        return pr

    def buffer(self, data):
        return _Buf(data)

    def vertex_array(self, prog, layout):
        v = _Vao()
        self.vaos.append(v)
        return v

    def texture(self, size, channels, data=None):
        t = _Tex()
        self.texs.append(t)
        return t

    def enable(self, m):
        self.enabled.add(m)

    def disable(self, m):
        self.enabled.discard(m)


def test_paint_hook_matches_the_overlay_and_skips_hidden(tmp_path):
    vp = Stub()
    rec = vp.add_image_plane(_png(tmp_path))
    ctx = _Ctx()
    vp._paint_planes(ctx, 800, 600)
    assert len(ctx.texs) == 1 and len(ctx.vaos) == 1
    vao, prog = ctx.vaos[0], ctx.progs[0]
    assert vao.draws == 1 and prog["uAlpha"].value == rec["opacity"]
    assert prog["uTex"].value == 0
    rec["opacity"] = 0.25
    vp._paint_planes(ctx, 800, 600)           # same uid -> same texture, no reload
    assert len(ctx.texs) == 1 and vao.draws == 2
    assert prog["uAlpha"].value == 0.25
    rec["visible"] = False
    vp._paint_planes(ctx, 800, 600)
    assert vao.draws == 2                     # hidden: untouched
    rec["visible"] = True
    rec["opacity"] = 0.0
    vp._paint_planes(ctx, 800, 600)
    assert vao.draws == 2                     # fully transparent: skipped
    vp.image_plane = None
    vp._paint_planes(ctx, 800, 600)
    assert ctx.texs[0].released == 1          # gone -> queued texture released


def test_paint_replaces_texture_per_uid(tmp_path):
    vp = Stub()
    vp.add_image_plane(_png(tmp_path, "one.png"))
    ctx = _Ctx()
    vp._paint_planes(ctx, 800, 600)
    assert len(ctx.texs) == 1
    # Replace with a second plane: old texture releases, new one decodes.
    vp.add_image_plane(_png(tmp_path, "two.png"))
    vp._paint_planes(ctx, 800, 600)
    assert len(ctx.texs) == 2 and ctx.texs[0].released == 1


def test_paint_warns_once_when_the_file_is_gone(tmp_path):
    """The PNG vanished between the header read (add) and the first pixel
    decode (paint): warn ONCE for the uid, no per-frame re-read spam."""
    vp = Stub()
    png = _png(tmp_path, "gone.png")
    vp.add_image_plane(png)
    png.unlink()
    ctx = _Ctx()
    vp._paint_planes(ctx, 800, 600)
    assert ctx.texs == [] and ctx.vaos == []  # nothing uploaded, nothing drawn
    assert sum("failed to load" in m for m in vp.msgs) == 1
    vp._paint_planes(ctx, 800, 600)
    assert sum("failed to load" in m for m in vp.msgs) == 1


# ------------------------------------------------------- real-viewport glue
def test_viewport_save_load_roundtrip(qapp, tmp_path):
    """Full Viewport: save_state carries the additive key, load_state restores
    the record (uid/opacity/name), and a scene without one clears it."""
    from mindmap.app.viewport import Viewport
    vp = Viewport(on_status=lambda m: None, boot_scene=False)
    vp.scene_dir = str(tmp_path)
    rec = vp.add_image_plane(_png(tmp_path, "snap.png", 64, 48))
    saved = vp.save_state()
    assert saved["image_plane"]["file"] == "snap.png"       # scene-relative
    vp2 = Viewport(on_status=lambda m: None, boot_scene=False)
    vp2.scene_dir = str(tmp_path)
    vp2.load_state(saved)
    assert vp2.image_plane["uid"] == rec["uid"]
    assert vp2.image_plane["name"] == "snap.png"
    assert vp2.image_plane["opacity"] == rec["opacity"]
    vp2.load_state({"topics": [], "links": [], "fillers": [],
                    "camera": {"position": {"x": 0, "y": 0, "z": 0}}})
    assert vp2.image_plane is None                          # legacy scene clears
