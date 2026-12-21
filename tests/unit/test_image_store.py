"""Image-attachment store tests (mindmap/images.py) — Qt-free.

Feature (2026-12-10): images attach to topics/assets as assets/images/<uid>
copies with <uid>.json tag sidecars; the gallery searches/filters on those.
"""

import json
import sys
from pathlib import Path

import pytest

from mindmap import images

# ------------------------------------------------------------------ helpers
def _png(tmp_path, name="pic.png", body=b"\x89PNG\r\n\x1a\nfake"):
    p = tmp_path / name
    p.write_bytes(body)
    return p


def _sidecar(uid, folder):
    return json.loads((folder / f"{uid}.json").read_text(encoding="utf-8"))


# ------------------------------------------------------------------- import
def test_import_writes_uid_picture_and_matching_tag_json(tmp_path):
    folder = tmp_path / "assets" / "images"
    src = _png(tmp_path)
    owner = {"kind": "topic", "uid": "t-1", "label": "Characters"}
    rec = images.import_image(src, owner=owner, tags="ref, character",
                              folder=folder)
    assert rec is not None
    uid = rec["uid"]
    assert (folder / f"{uid}.png").exists()            # <uid>.<ext> copy
    assert (folder / f"{uid}.json").exists()           # SAME uid sidecar
    side = _sidecar(uid, folder)
    assert side["uid"] == uid
    assert side["file"] == f"{uid}.png"
    assert side["title"] == "pic.png"                  # original name kept
    assert side["owner"] == owner
    assert side["tags"] == ["ref", "character"]
    assert side["created"]


def test_import_skips_unsupported_and_missing(tmp_path):
    folder = tmp_path / "imgs"
    assert images.import_image(tmp_path / "model.glb", folder=folder) is None
    assert images.import_image(tmp_path / "gone.png", folder=folder) is None
    assert list(folder.glob("*")) == []                # nothing half-written


def test_import_renames_source_to_uid_without_collisions(tmp_path):
    folder = tmp_path / "imgs"
    src = _png(tmp_path, "same.png")
    a = images.import_image(src, tags="x", folder=folder)
    b = images.import_image(src, tags="y", folder=folder)
    assert a["uid"] != b["uid"]
    assert (folder / f"{a['uid']}.png").exists()
    assert (folder / f"{b['uid']}.png").exists()       # same source twice = 2 uids


def test_owner_defaults_to_unsorted_library(tmp_path):
    rec = images.import_image(_png(tmp_path), owner=None,
                              folder=tmp_path / "imgs")
    assert rec["owner"] == {"kind": "library", "uid": "", "label": "Unsorted"}


def test_import_images_batch_merges_shared_and_per_file_tags(tmp_path):
    folder = tmp_path / "imgs"
    one, two = _png(tmp_path, "a.png"), _png(tmp_path, "b.jpg")
    recs = images.import_images([one, two, tmp_path / "x.txt"],
                                owner={"kind": "asset", "uid": "a-1",
                                       "label": "Herbert"},
                                tags="concept",
                                per_file={str(one): "ref; close-up"},
                                folder=folder)
    assert len(recs) == 2                              # txt skipped
    tags = {r["title"]: r["tags"] for r in recs}
    assert tags["a.png"] == ["concept", "ref", "close-up"]
    assert tags["b.jpg"] == ["concept"]


# -------------------------------------------------------------- normalize
def test_normalize_tags_dedupes_and_splits():
    assert images.normalize_tags("a, b;a ,  c") == ["a", "b", "c"]
    assert images.normalize_tags(["x", None, " x ", "y"]) == ["x", "y"]
    assert images.normalize_tags("") == []
    assert images.normalize_tags(None) == []
    assert images.normalize_tags("Red, RED, red") == ["Red"]   # first casing wins


def test_split_supported_routes_drops():
    pics, glbs, other = images.split_supported(
        ["a.png", "b.GLB", "c.webp", "d.txt", "e.jpeg"])
    assert pics == ["a.png", "c.webp", "e.jpeg"]
    assert glbs == ["b.GLB"]
    assert other == ["d.txt"]


# ------------------------------------------------------------------- reads
def test_scan_library_skips_corrupt_sidecars(tmp_path):
    folder = tmp_path / "imgs"
    good = images.import_image(_png(tmp_path), tags="ok", folder=folder)
    (folder / "junk.json").write_text("{not json", encoding="utf-8")
    (folder / "shape.json").write_text('{"hello": 1}', encoding="utf-8")
    recs = images.scan_library(folder)
    assert [r["uid"] for r in recs] == [good["uid"]]


def test_image_path_finds_by_sidecar_and_by_glob(tmp_path):
    folder = tmp_path / "imgs"
    rec = images.import_image(_png(tmp_path), folder=folder)
    assert images.image_path(rec["uid"], folder).name == rec["file"]
    # sidecar lost its file key -> the <uid>.<ext> glob still finds the picture
    (folder / f"{rec['uid']}.json").unlink()
    assert images.image_path(rec["uid"], folder).name == rec["file"]


# ---------------------------------------------------------------- tag edits
def test_add_remove_set_tags_round_trip(tmp_path):
    folder = tmp_path / "imgs"
    rec = images.import_image(_png(tmp_path), tags="one", folder=folder)
    images.add_tag(rec["uid"], "two, three", folder)
    assert _sidecar(rec["uid"], folder)["tags"] == ["one", "two", "three"]
    images.add_tag(rec["uid"], "TWO", folder)          # casefold dedupe
    assert _sidecar(rec["uid"], folder)["tags"] == ["one", "two", "three"]
    images.remove_tag(rec["uid"], "Three", folder)
    assert _sidecar(rec["uid"], folder)["tags"] == ["one", "two"]
    assert images.set_tags(rec["uid"], "x;y", folder)["tags"] == ["x", "y"]
    assert images.add_tag("missing-uid", "x", folder) is None
    assert images.remove_tag("missing-uid", "x", folder) is None


def test_rebind_owner_points_at_new_entity(tmp_path):
    folder = tmp_path / "imgs"
    rec = images.import_image(_png(tmp_path), folder=folder)
    assert rec["owner"]["kind"] == "library"
    images.rebind_owner(rec["uid"], {"kind": "topic", "uid": "t9",
                                     "label": "Renamed"}, folder)
    assert _sidecar(rec["uid"], folder)["owner"] == {
        "kind": "topic", "uid": "t9", "label": "Renamed"}


def test_delete_image_removes_both_files(tmp_path):
    folder = tmp_path / "imgs"
    rec = images.import_image(_png(tmp_path), folder=folder)
    assert images.delete_image(rec["uid"], folder) is True
    assert not (folder / f"{rec['uid']}.png").exists()
    assert not (folder / f"{rec['uid']}.json").exists()
    assert images.delete_image(rec["uid"], folder) is False   # idempotent


# ------------------------------------------------------------------ search
@pytest.fixture()
def library(tmp_path):
    folder = tmp_path / "imgs"
    a = images.import_image(_png(tmp_path, "a.png"),
                            owner={"kind": "topic", "uid": "t1", "label": "A"},
                            tags="mountain, sunrise", folder=folder)
    b = images.import_image(_png(tmp_path, "b.jpg"),
                            owner={"kind": "asset", "uid": "x1", "label": "B"},
                            tags="mountain", folder=folder)
    c = images.import_image(_png(tmp_path, "c.webp"), tags="sunset",
                            folder=folder)
    return folder, [a, b, c]


def test_search_and_mode_substring_casefold(library):
    folder, _ = library
    assert sorted(r["title"] for r in images.search(folder=folder,
                                                    query="MOUNT")) == \
        ["a.png", "b.jpg"]
    assert [r["title"] for r in images.search(folder=folder,
                                              query="mountain sunrise")] == ["a.png"]
    assert images.search(folder=folder, query="nothing") == []
    assert len(images.search(folder=folder, query="")) == 3


def test_search_or_mode_and_owner_filter(library):
    folder, _ = library
    assert sorted(r["title"] for r in images.search(folder=folder,
                                                    query="sunrise,sunset",
                                                    mode="or")) == \
        ["a.png", "c.webp"]
    assert [r["uid"] for r in images.search(folder=folder, owner_uid="t1")] == \
        [library[1][0]["uid"]]
    assert [r["uid"] for r in images.owner_records("x1", folder)] == \
        [library[1][1]["uid"]]


def test_tag_counts(library):
    folder, _ = library
    assert images.tag_counts(folder) == {"mountain": 2, "sunrise": 1,
                                         "sunset": 1}


def test_matches_tags_semantics():
    rec = {"tags": ["Close-Up", "concept art"]}
    assert images.matches_tags(rec, "close-up")
    assert images.matches_tags(rec, "art concept")
    assert not images.matches_tags(rec, "art close-x")
    assert images.matches_tags(rec, "art", mode="or")
    assert images.matches_tags(rec, "")                  # empty = match all


# -------------------------------------------------------------------- env
def test_images_dir_env_override(tmp_path, monkeypatch):
    monkeypatch.setenv("MINDMAP_IMAGES_DIR", str(tmp_path / "elsewhere"))
    assert images.images_dir() == tmp_path / "elsewhere"
    monkeypatch.delenv("MINDMAP_IMAGES_DIR")
    got = images.images_dir()
    assert got.parent.name == "assets" and got.name == "images"
    assert (Path(got).is_absolute())


def test_images_dir_default_is_repo_assets_images():
    root = Path(images.__file__).resolve().parents[2]
    assert images.images_dir() == root / "assets" / "images"


# ------------------------------------------------------------ frozen builds
def test_images_dir_frozen_plain_binary(tmp_path, monkeypatch):
    """win/linux onefile: assets/images sit beside the extracted launcher."""
    exe = tmp_path / "MindMapApp"
    exe.write_text("")                      # parent dir exists -> resolve() clean
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "executable", str(exe))
    assert images.images_dir() == exe.resolve().parent / "assets" / "images"


def test_images_dir_frozen_mac_app_bundle(tmp_path, monkeypatch):
    """macOS BUNDLE: the exe lives in Contents/MacOS; assets ship beside the .app."""
    mac = tmp_path / "MindMapApp.app" / "Contents" / "MacOS"
    mac.mkdir(parents=True)
    exe = mac / "MindMapApp"
    exe.write_text("")
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "executable", str(exe))
    assert images.images_dir() == tmp_path / "assets" / "images"
