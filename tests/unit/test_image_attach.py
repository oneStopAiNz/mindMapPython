"""Image attachments + gallery: viewport wiring, window flow, widget tests.

Covers (2026-12-10 feature): stable asset uids (the sidecar owner link),
MainWindow.attach_image_files through a scripted tag dialog, and the
GalleryWindow filtering / tag editing / slideshow / fullscreen behaviour.
"""

import json
import os
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest
from PIL import Image

pytest.importorskip("PySide6")

from mindmap import images

from PySide6.QtCore import Qt

ASSETS = sorted((Path(__file__).resolve().parents[2] / "assets").glob("*.glb"))


def _png(tmp_path, name="pic.png", color=(10, 200, 60), size=(16, 10)):
    p = tmp_path / name
    Image.new("RGB", size, color).save(p)
    return p


def _sidecar(uid, folder):
    return json.loads((folder / f"{uid}.json").read_text(encoding="utf-8"))


# ------------------------------------------------- stable asset identity (uid)
def test_normalize_carries_asset_uid():
    from mindmap.assets.manifest import normalize, derive_uid
    e = normalize([{"file": "a/a.glb", "uid": "keep-me",
                    "transform": {"scale": 100}}])[0]
    assert e["uid"] == "keep-me"
    # no stored uid -> a STABLE derived one (never empty; the bug fix)
    blank = normalize([{"file": "a/a.glb", "transform": {}}])[0]
    assert blank["uid"] == derive_uid("a/a.glb", "a", 0) != ""


@pytest.fixture(scope="module")
def vp(qapp):
    from mindmap.app.viewport import Viewport
    v = Viewport()
    v.resize(800, 600)
    return v


@pytest.mark.skipif(not ASSETS, reason="no sample glbs")
def test_asset_uid_survives_manifest_roundtrip(vp):
    """Image sidecars link owners by uid — an asset must keep one identity
    across save/load (previously a fresh uuid every load orphaned them)."""
    from mindmap.app.viewport import Viewport
    vp.add_asset_paths([str(ASSETS[0])])
    vp._asset_pump(budget=10)
    node = vp.asset_nodes[-1]
    assert node["uid"]
    saved = vp.save_state()
    assert saved["assets"][-1]["uid"] == node["uid"]
    vp2 = Viewport()
    vp2.load_state(saved)
    vp2._asset_pump(budget=50)
    assert vp2.asset_nodes[-1]["uid"] == node["uid"]


@pytest.mark.skipif(not ASSETS, reason="no sample glbs")
def test_duplicate_asset_gets_fresh_uid(vp):
    from mindmap.render.gizmo import TransformAdapter
    vp.add_asset_paths([str(ASSETS[0])])
    src = vp.asset_nodes[-1]
    vp._set_selection("asset", src, None, None, adapter=TransformAdapter(src))
    vp.duplicate_selected()
    dup = vp.asset_nodes[-1]
    assert dup["uid"] and dup["uid"] != src["uid"]


# ------------------------------------------- legacy (uid-less) scene stability
# Regression (2026-12-10): sub-scenes saved before assets carried a "uid" get a
# fresh RANDOM uid every reload, so image sidecars (linked by owner uid) stopped
# matching the selected asset — the gallery "did not recognise" it. The manifest
# now derives a STABLE uid from (file, name, occurrence) when none is stored.
def _legacy_scene(name="LegacyChair"):
    from mindmap.io.scene_json import encode_scene
    doc = encode_scene({
        "camera": {"position": [0, 200, -400], "rotation": [0, 0, 0]},
        "target": [0, 0, 0], "topics": [], "links": [],
        "fillers": [{"gridPoint": 0.0, "colors": (0.73, 0.73, 0.73),
                     "cubes": [{"pos": [0, 20, 0], "scale": [40, 40, 40],
                                "rot": [0, 0, 0]}]}],
        "assets": [{"file": ASSETS[0].as_posix(), "name": name, "message": name,
                    "transform": {"position": [0, 0, 0], "rotation": [0, 0, 0],
                                  "scale": [100, 100, 100]},
                    "visible": True, "cullable": True}],
    })
    doc["assets"][0].pop("uid", None)          # pre-feature shape: no identity
    return doc


def test_derive_uid_is_stable_and_distinct():
    from mindmap.assets.manifest import derive_uid
    assert derive_uid("a.glb", "Chair", 0) == derive_uid("a.glb", "Chair", 0)
    assert derive_uid("a.glb", "Chair", 0) != derive_uid("a.glb", "Chair", 1)
    assert derive_uid("a.glb", "Chair", 0) != derive_uid("b.glb", "Chair", 0)


def test_legacy_manifest_uid_survives_reload():
    if not ASSETS:
        pytest.skip("no sample glbs")
    from mindmap.assets.manifest import normalize
    from mindmap.io.scene_json import decode_scene
    from mindmap.app.viewport import Viewport
    doc = _legacy_scene()
    assert "uid" not in doc["assets"][0]

    def load_uid():
        v = Viewport(boot_scene=False)
        v.set_assets(decode_scene(doc)["assets"])
        v._asset_pump(budget=50)
        return v.asset_nodes[0]["uid"]

    first = load_uid()
    assert first and first == load_uid()        # stable across reloads


def test_legacy_two_same_name_assets_get_distinct_uids():
    from mindmap.assets.manifest import normalize
    entries = [{"file": "a.glb", "name": "Chair", "transform": {}},
               {"file": "a.glb", "name": "Chair", "transform": {}}]
    uids = [e["uid"] for e in normalize(entries)]
    assert len(set(uids)) == 2                   # occurrence-indexed, no clash


@pytest.mark.skipif(not ASSETS, reason="no sample glbs")
def test_attach_survives_legacy_subscene_reload(qapp, tmp_path, monkeypatch):
    """The reported bug: enter a legacy sub-scene, attach, reopen -> gallery
    still recognises the selected asset."""
    monkeypatch.setenv("MINDMAP_IMAGES_DIR", str(tmp_path / "imgs"))
    monkeypatch.setattr("mindmap.app.images_ui.AttachImagesDialog",
                        _StubAttachDialog)
    from mindmap.render.gizmo import TransformAdapter
    from mindmap.io.scene_json import decode_scene
    from mindmap.app.window import MainWindow
    doc = _legacy_scene()

    win = MainWindow(boot_scene=False)
    win.viewport.set_assets(decode_scene(doc)["assets"])
    win.viewport._asset_pump(budget=50)
    node = win.viewport.asset_nodes[0]
    win.viewport._set_selection("asset", node, None, None,
                                adapter=TransformAdapter(node))
    win.attach_image_files([str(_png(tmp_path))], owner="auto")
    uid1 = node["uid"]

    win2 = MainWindow(boot_scene=False)        # fresh session, same legacy file
    win2.viewport.set_assets(decode_scene(doc)["assets"])
    win2.viewport._asset_pump(budget=50)
    node2 = win2.viewport.asset_nodes[0]
    win2.viewport._set_selection("asset", node2, None, None,
                                 adapter=TransformAdapter(node2))
    owner = win2._image_owner()
    assert owner and owner["uid"] == uid1        # identity held across reloads
    assert any(r["owner"]["uid"] == uid1 for r in images.scan_library())
    assert win2._resolve_gallery_owner(node2["uid"])[0] == "asset"


# ------------------------------------------------------------ attach flow
class _StubAttachDialog:
    """Stands in for AttachImagesDialog: accepts with fixed tags."""
    Accepted = 1

    def __init__(self, parent, files, known_tags=()):
        self.files, self.known = list(files), list(known_tags)

    def exec(self):
        return 1                                    # Accepted

    def file_tags(self):
        return {f: ["attached"] for f in self.files}


def _window(qapp):
    from mindmap.app.window import MainWindow
    return MainWindow()


def test_attach_images_to_topic_selection(qapp, tmp_path, monkeypatch):
    monkeypatch.setenv("MINDMAP_IMAGES_DIR", str(tmp_path / "imgs"))
    monkeypatch.setattr("mindmap.app.images_ui.AttachImagesDialog",
                        _StubAttachDialog)
    win = _window(qapp)
    vp = win.viewport
    t = vp.topics[0]
    vp._set_selection("topic", t, t["uid"], None)
    png = _png(tmp_path)
    n = win.attach_image_files([str(png)], owner="auto")
    assert n == 1
    recs = images.scan_library()
    assert len(recs) == 1
    # owner label snapshot is whitespace-collapsed (sidecar is file metadata)
    collapsed = " ".join(str(t["message"]).split())
    assert recs[0]["owner"] == {"kind": "topic", "uid": t["uid"],
                                "label": collapsed}
    assert recs[0]["tags"] == ["attached"]
    assert (tmp_path / "imgs" / recs[0]["file"]).exists()


def test_attach_without_selection_lands_unsorted(qapp, tmp_path, monkeypatch):
    monkeypatch.setenv("MINDMAP_IMAGES_DIR", str(tmp_path / "imgs"))
    monkeypatch.setattr("mindmap.app.images_ui.AttachImagesDialog",
                        _StubAttachDialog)
    win = _window(qapp)
    win.viewport._set_selection(None, None, None, None)
    assert win.attach_image_files([str(_png(tmp_path))], owner="auto") == 1
    assert images.scan_library()[0]["owner"]["kind"] == "library"


def test_attach_asset_selection_uses_stable_uid(qapp, tmp_path, monkeypatch):
    if not ASSETS:
        pytest.skip("no sample glbs")
    monkeypatch.setenv("MINDMAP_IMAGES_DIR", str(tmp_path / "imgs"))
    monkeypatch.setattr("mindmap.app.images_ui.AttachImagesDialog",
                        _StubAttachDialog)
    from mindmap.render.gizmo import TransformAdapter
    win = _window(qapp)
    vp = win.viewport
    vp.add_asset_paths([str(ASSETS[0])])
    node = vp.asset_nodes[-1]
    vp._set_selection("asset", node, None, None, adapter=TransformAdapter(node))
    win.attach_image_files([str(_png(tmp_path))], owner="auto")
    rec = images.scan_library()[0]
    assert rec["owner"] == {"kind": "asset", "uid": node["uid"],
                            "label": node["name"]}
    # the manifest round-trip keeps the uid, so the gallery still resolves it
    assert vp.save_state()["assets"][-1]["uid"] == node["uid"]


def test_gallery_rebind_links_record_to_selection(qapp, tmp_path, monkeypatch):
    monkeypatch.setenv("MINDMAP_IMAGES_DIR", str(tmp_path / "imgs"))
    win = _window(qapp)
    png = _png(tmp_path)
    rec = images.import_image(png, folder=tmp_path / "imgs")
    assert rec["owner"]["kind"] == "library"
    t = win.viewport.topics[0]
    win.viewport._set_selection("topic", t, t["uid"], None)
    win._gallery_rebind(rec)
    assert _sidecar(rec["uid"], tmp_path / "imgs")["owner"]["uid"] == t["uid"]


# ---------------------------------------------------------------- gallery
@pytest.fixture()
def library(tmp_path):
    folder = tmp_path / "imgs"
    a = images.import_image(_png(tmp_path, "a.png"),
                            owner={"kind": "topic", "uid": "t1", "label": "Al"},
                            tags="mountain, sunrise", folder=folder)
    b = images.import_image(_png(tmp_path, "b.jpg"),
                            owner={"kind": "asset", "uid": "x1", "label": "Be"},
                            tags="mountain", folder=folder)
    c = images.import_image(_png(tmp_path, "c.webp"), tags="sunset",
                            folder=folder)
    return folder, [a, b, c]


def _gallery(qapp, folder, **attrs):
    from mindmap.app.gallery import GalleryWindow
    win = GalleryWindow(folder=folder)
    for k, v in attrs.items():
        setattr(win, k, v)
    win.resize(1000, 700)
    win.show()
    return win


def test_gallery_loads_library_and_thumbs(qapp, library):
    folder, _ = library
    win = _gallery(qapp, folder)
    try:
        assert len(win.records()) == 3
        assert win.thumbs.count() == 3
        assert win.current_record() is not None
    finally:
        win.close()


def test_gallery_tag_search_filters_strip(qapp, library):
    folder, _ = library
    win = _gallery(qapp, folder)
    try:
        win.search.setText("mountain")
        assert win.thumbs.count() == 2
        win.search.setText("mountain sunrise")
        assert win.thumbs.count() == 1
        assert win.current_record()["title"] == "a.png"
        win.search.setText("")
        assert win.thumbs.count() == 3
    finally:
        win.close()


def test_gallery_checked_tags_filter(qapp, library):
    folder, _ = library
    win = _gallery(qapp, folder)
    try:
        tags = {win.tag_panel.item(i).data(Qt.UserRole): i
                for i in range(win.tag_panel.count())}
        assert set(tags) == {"mountain", "sunrise", "sunset"}
        win.tag_panel.item(tags["sunset"]).setCheckState(Qt.Checked)
        assert win.thumbs.count() == 1
        assert win.current_record()["title"] == "c.webp"
        win.tag_panel.item(tags["sunset"]).setCheckState(Qt.Unchecked)
        assert win.thumbs.count() == 3
    finally:
        win.close()


def test_gallery_owner_filter(qapp, library):
    folder, _ = library
    win = _gallery(qapp, folder)
    try:
        win.set_owner_filter("t1", "Al")
        assert win.thumbs.count() == 1
        assert win.current_record()["title"] == "a.png"
        assert "Owner" in win.owner_chip.text()
        win.clear_owner_filter()
        assert win.thumbs.count() == 3
    finally:
        win.close()


def test_gallery_step_wraps_and_syncs_thumb(qapp, library):
    folder, _ = library
    win = _gallery(qapp, folder)
    try:
        win.show_index(0)
        win.step(1)
        assert win._pos == 1 and win.thumbs.currentRow() == 1
        win.step(-2)                                 # wraps to the last
        assert win._pos == win.thumbs.count() - 1
    finally:
        win.close()


def test_gallery_tag_edit_writes_sidecar(qapp, library):
    folder, recs = library
    win = _gallery(qapp, folder)
    try:
        idx = next(i for i, r in enumerate(win._shown) if r["uid"] == recs[0]["uid"])
        win.show_index(idx)
        assert [win.cur_tags.item(i).data(Qt.UserRole)
                for i in range(win.cur_tags.count())] == ["mountain", "sunrise"]
        win.tag_add.setText("golden hour")           # Enter -> _add_tag
        win._add_tag()
        assert _sidecar(recs[0]["uid"], folder)["tags"] == \
            ["mountain", "sunrise", "golden hour"]
        win.show_index(idx)
        chips = [win.cur_tags.item(i).data(Qt.UserRole)
                 for i in range(win.cur_tags.count())]
        assert "golden hour" in chips                # chip carries the tag
        win.cur_tags._clicked(win.cur_tags.item(chips.index("golden hour")))
        assert _sidecar(recs[0]["uid"], folder)["tags"] == ["mountain", "sunrise"]
    finally:
        win.close()


def test_gallery_slideshow_timer_advances(qapp, library):
    folder, _ = library
    win = _gallery(qapp, folder)
    try:
        win.interval.setCurrentIndex(0)              # 1 s
        win.set_playing(True)
        assert win._timer.isActive()
        assert win._timer.interval() == 1000
        pos = win._pos
        win._timer.timeout.emit()                    # simulate a tick
        assert win._pos == (pos + 1) % 3
        win.set_playing(False)
        assert not win._timer.isActive()
    finally:
        win.close()


def test_gallery_fullscreen_hides_chrome(qapp, library):
    folder, _ = library
    win = _gallery(qapp, folder)
    try:
        win.toggle_fullscreen()
        assert win.isFullScreen()
        assert not win.bar_host.isVisible() and not win.thumbs.isVisible()
        win.toggle_fullscreen()
        assert not win.isFullScreen()
        assert win.bar_host.isVisible() and win.thumbs.isVisible()
    finally:
        win.close()


def test_gallery_rebind_hook(qapp, library):
    folder, recs = library
    hits = []
    win = _gallery(qapp, folder, on_rebind=hits.append)
    try:
        idx = next(i for i, r in enumerate(win._shown) if r["uid"] == recs[2]["uid"])
        win.show_index(idx)                          # the Unsorted one
        win.act_rebind()
        assert hits and hits[0]["uid"] == recs[2]["uid"]
    finally:
        win.close()


def test_gallery_delete_removes_files(qapp, library, monkeypatch):
    from mindmap.app import gallery as gallery_mod
    folder, recs = library
    monkeypatch.setattr(gallery_mod.QMessageBox, "question",
                        staticmethod(lambda *a, **k: gallery_mod.QMessageBox.Yes))
    win = _gallery(qapp, folder)
    try:
        idx = next(i for i, r in enumerate(win._shown) if r["uid"] == recs[0]["uid"])
        win.show_index(idx)
        win.act_delete()
        assert not (folder / recs[0]["file"]).exists()
        assert not (folder / f"{recs[0]['uid']}.json").exists()
        assert len(win.records()) == 2
    finally:
        win.close()


def test_gallery_resolve_owner_live_label(qapp, library):
    folder, recs = library
    win = _gallery(qapp, folder,
                   resolve_owner=lambda uid: ("topic", "Renamed")
                   if uid == "t1" else None)
    try:
        idx = next(i for i, r in enumerate(win._shown) if r["uid"] == recs[0]["uid"])
        win.show_index(idx)
        assert "Renamed" in win.caption.text()
        # a lost owner reads "(missing)"; unsorted never does
        unsorted = next(i for i, r in enumerate(win._shown)
                        if r["owner"]["kind"] == "library")
        win.show_index(unsorted)
        assert "Unsorted" in win.caption.text()
    finally:
        win.close()


# ---------------------------------------------------------------- canvas
def test_canvas_zoom_fit_and_clamps(qapp, tmp_path):
    from PySide6.QtGui import QPixmap
    from mindmap.app.image_canvas import ImageCanvas, ZOOM_MAX, ZOOM_MIN
    c = ImageCanvas()
    c.show()                                     # real viewport geometry
    c.resize(300, 200)
    qapp.processEvents()
    c.set_pixmap(QPixmap(str(_png(tmp_path, size=(400, 300)))))
    assert c.has_image()
    fit = c.current_scale()
    assert fit < 1.0                                 # big image fits shrunk
    c.actual_size()
    assert c.current_scale() == pytest.approx(1.0)
    for _ in range(60):
        c.zoom(1.25)
    assert c.current_scale() <= ZOOM_MAX + 1e-9
    for _ in range(120):
        c.zoom(1 / 1.25)
    assert c.current_scale() >= ZOOM_MIN - 1e-9


def test_canvas_double_click_forwards_fullscreen(qapp):
    from PySide6.QtCore import QEvent, QPointF, Qt
    from PySide6.QtGui import QMouseEvent
    from PySide6.QtWidgets import QWidget
    host = QWidget()
    hits = []
    host.toggle_fullscreen = lambda: hits.append(1)  # window() contract
    from mindmap.app.image_canvas import ImageCanvas
    c = ImageCanvas(host)
    c.set_pixmap(None)
    ev = QMouseEvent(QEvent.Type.MouseButtonDblClick, QPointF(5, 5),
                     QPointF(5, 5), QPointF(5, 5),
                     Qt.MouseButton.LeftButton, Qt.MouseButton.LeftButton,
                     Qt.KeyboardModifier.NoModifier)
    c.mouseDoubleClickEvent(ev)
    assert hits == [1]
