"""Image attachments — Qt-free store for pictures attached to topics / assets.

Feature (2026-12-10, app addition): select a topic or GLB asset, press `i`,
pick image files + tags. Each chosen file is COPIED into the assets folder
under ``images/`` under a fresh uid, and its metadata is written beside it as
a JSON sidecar with the SAME uid stem:

    assets/images/<uid>.png        the picture (kept in its original format)
    assets/images/<uid>.json       {"uid", "file", "title", "owner", "tags",
                                    "created"}

The sidecar is the link: ``owner`` records ``{kind, uid, label}`` of the
topic / asset it was attached to, and ``tags`` is what the gallery window
(app/gallery.py) searches and edits live. Images are deliberately OUTSIDE
scene.json: attachments survive save/load cycles through the entity uid, the
web app never sees them, and they are not part of the undo system.

The folder defaults to ``<repo>/assets/images`` (the GLB assets folder's
sibling); in a packaged (PyInstaller-frozen) build there is no repo, so it
defaults to ``assets/images`` next to the exe instead. It can always be
redirected with ``MINDMAP_IMAGES_DIR`` (tests, relocated projects). Kept
Qt-free so it is unit-testable without a QApplication.
"""

from __future__ import annotations

import json
import os
import shutil
import sys
import time
import uuid
from pathlib import Path

# formats the attach dialog / gallery drop accept (lower-case suffixes)
IMAGE_EXTS = (".png", ".jpg", ".jpeg", ".gif", ".bmp", ".webp", ".tif", ".tiff")
OWNER_KINDS = ("topic", "asset", "library")


def images_dir() -> Path:
    """Target folder: MINDMAP_IMAGES_DIR env wins; else assets/images under
    the project root (src/mindmap/images.py -> parents[2] == repo root).
    Frozen (PyInstaller) builds have no repo layout — the parents[2] hop would
    land in the temp extraction dir, so use assets/images beside the exe."""
    env = os.environ.get("MINDMAP_IMAGES_DIR")
    if env:
        return Path(env)
    if getattr(sys, "frozen", False):
        exe = Path(sys.executable).resolve()
        if exe.parent.parent.name == "Contents":      # macOS .app bundle:
            # assets ship beside MindMapApp.app, not in Contents/MacOS
            return exe.parents[3] / "assets" / "images"
        return exe.parent / "assets" / "images"
    return Path(__file__).resolve().parents[2] / "assets" / "images"


def is_image_path(path) -> bool:
    return Path(str(path)).suffix.lower() in IMAGE_EXTS


def split_supported(paths) -> tuple:
    """Drag-drop routing helper: split a path list into (images, models, other).
    models = GLB meshes + Gaussian splat captures (.ply/.splat) — the viewport
    loader sorts those apart by manifest kind."""
    images, glbs, other = [], [], []
    for p in paths or []:
        s = str(p)
        low = s.lower()
        if is_image_path(s):
            images.append(s)
        elif low.endswith((".glb", ".ply", ".splat")) or low.endswith("lod-meta.json"):
            glbs.append(s)
        else:
            other.append(s)
    return images, glbs, other


def normalize_tags(tags) -> list:
    """Coerce anything (str 'a,b;c', iterable, None) into a clean tag list:
    trimmed, non-empty, casefold-deduped, original casing of first occurrence."""
    if tags is None:
        return []
    if isinstance(tags, str):
        parts = tags.replace(";", ",").replace("\n", ",").split(",")
    else:
        parts = [str(t) for t in tags if t is not None]
    out, seen = [], set()
    for p in parts:
        tag = " ".join(str(p).split())          # collapse inner whitespace
        if tag and tag.lower() not in seen:
            seen.add(tag.lower())
            out.append(tag)
    return out


def _norm_owner(owner) -> dict:
    """Owner link shape: {kind, uid, label}. None/'' -> the Unsorted shelf."""
    if not isinstance(owner, dict) or not (owner.get("uid") or ""):
        return {"kind": "library", "uid": "", "label": "Unsorted"}
    kind = owner.get("kind") if owner.get("kind") in OWNER_KINDS else "topic"
    return {"kind": kind, "uid": str(owner["uid"]),
            "label": str(owner.get("label") or "").strip()}


def sidecar_path(uid, folder=None) -> Path:
    return (Path(folder) if folder else images_dir()) / f"{uid}.json"


def image_path(uid, folder=None) -> Path | None:
    """The picture file for a uid: wherever its sidecar says, else the first
    <uid>.<ext> on disk (tolerates a moved/renamed sidecar)."""
    base = Path(folder) if folder else images_dir()
    side = sidecar_path(uid, base)
    if side.exists():
        try:
            fname = json.loads(side.read_text(encoding="utf-8")).get("file") or ""
            hit = base / fname
            if fname and hit.exists():
                return hit
        except (OSError, ValueError):
            pass
    for ext in IMAGE_EXTS:
        hit = base / f"{uid}{ext}"
        if hit.exists():
            return hit
    return None


# ------------------------------------------------------------------- import
def import_image(src, owner=None, tags=None, folder=None, now=None) -> dict | None:
    """Copy one picture into the images folder under a fresh uid and write its
    sidecar. Returns the record dict, or None when src is missing/unreadable
    or not an accepted image format."""
    src = Path(str(src))
    if not src.is_file() or not is_image_path(src):
        return None
    base = Path(folder) if folder else images_dir()
    base.mkdir(parents=True, exist_ok=True)
    uid = str(uuid.uuid4())
    ext = src.suffix.lower()
    dest = base / f"{uid}{ext}"
    try:
        shutil.copy2(src, dest)
    except OSError:
        return None
    rec = {
        "uid": uid,
        "file": dest.name,
        "title": src.name,                       # original name, display only
        "owner": _norm_owner(owner),
        "tags": normalize_tags(tags),
        "created": now or time.strftime("%Y-%m-%dT%H:%M:%S"),
    }
    sidecar_path(uid, base).write_text(
        json.dumps(rec, indent=2, ensure_ascii=False), encoding="utf-8")
    return rec


def import_images(sources, owner=None, tags=None, per_file=None, folder=None) -> list:
    """Batch import. `tags` applies to every file; `per_file` maps source path
    -> extra tags. Returns the records that landed (bad formats skipped)."""
    records = []
    for src in sources or []:
        file_tags = list(normalize_tags(tags))
        file_tags += normalize_tags((per_file or {}).get(str(src)))
        rec = import_image(src, owner=owner, tags=file_tags, folder=folder)
        if rec is not None:
            records.append(rec)
    return records


# ------------------------------------------------------------------ reading
def read_record(uid, folder=None) -> dict | None:
    side = sidecar_path(uid, folder)
    if not side.exists():
        return None
    try:
        rec = json.loads(side.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if not isinstance(rec, dict) or not rec.get("uid"):
        return None
    rec["owner"] = _norm_owner(rec.get("owner"))
    rec["tags"] = normalize_tags(rec.get("tags"))
    rec.setdefault("file", f"{rec['uid']}.png")
    rec.setdefault("title", rec["file"])
    rec.setdefault("created", "")
    return rec


def scan_library(folder=None) -> list:
    """Every valid sidecar in the images folder, oldest import first (stable
    gallery order). Corrupt / foreign JSON is skipped, never crashes."""
    base = Path(folder) if folder else images_dir()
    if not base.is_dir():
        return []
    records = []
    for side in sorted(base.glob("*.json")):
        rec = read_record(side.stem, base)
        if rec is not None:
            records.append(rec)
    records.sort(key=lambda r: (str(r.get("created") or ""), r["uid"]))
    return records


def owner_records(owner_uid, folder=None) -> list:
    return [r for r in scan_library(folder)
            if r["owner"].get("uid") == str(owner_uid)]


# ------------------------------------------------------------------ tag edits
def write_record(rec, folder=None) -> dict:
    sidecar_path(rec["uid"], folder).write_text(
        json.dumps(rec, indent=2, ensure_ascii=False), encoding="utf-8")
    return rec


def set_tags(uid_or_rec, tags, folder=None) -> dict | None:
    """Replace an image's tag list (normalised) and save its sidecar."""
    rec = uid_or_rec if isinstance(uid_or_rec, dict) else read_record(uid_or_rec, folder)
    if rec is None:
        return None
    rec["tags"] = normalize_tags(tags)
    return write_record(rec, folder)


def add_tag(uid_or_rec, tag, folder=None) -> dict | None:
    rec = uid_or_rec if isinstance(uid_or_rec, dict) else read_record(uid_or_rec, folder)
    if rec is None:
        return None
    rec["tags"] = normalize_tags(list(rec.get("tags") or []) + normalize_tags(tag))
    return write_record(rec, folder)


def remove_tag(uid_or_rec, tag, folder=None) -> dict | None:
    rec = uid_or_rec if isinstance(uid_or_rec, dict) else read_record(uid_or_rec, folder)
    if rec is None:
        return None
    drop = {t.lower() for t in normalize_tags(tag)}
    rec["tags"] = [t for t in rec.get("tags") or [] if t.lower() not in drop]
    return write_record(rec, folder)


def rebind_owner(uid_or_rec, owner, folder=None) -> dict | None:
    """Point an existing image at a (new) topic/asset — the gallery's fix for
    a duplicate's new uid or an orphaned 'Unsorted' import."""
    rec = uid_or_rec if isinstance(uid_or_rec, dict) else read_record(uid_or_rec, folder)
    if rec is None:
        return None
    rec["owner"] = _norm_owner(owner)
    return write_record(rec, folder)


def delete_image(uid_or_rec, folder=None) -> bool:
    """Remove the sidecar AND the picture. True if anything was deleted."""
    uid = uid_or_rec["uid"] if isinstance(uid_or_rec, dict) else str(uid_or_rec)
    gone = False
    side = sidecar_path(uid, folder)
    if side.exists():
        side.unlink()
        gone = True
    pic = image_path(uid, folder)
    if pic is not None and pic.exists():
        pic.unlink()
        gone = True
    return gone


# ------------------------------------------------------------------- search
def tag_counts(folder_or_records=None) -> dict:
    """{tag: how many images carry it} — gallery sidebar labels."""
    records = folder_or_records
    if records is None or not isinstance(records, list):
        records = scan_library(records)
    counts: dict[str, int] = {}
    for rec in records:
        for tag in rec.get("tags") or []:
            counts[tag] = counts.get(tag, 0) + 1
    return counts


def _query_tokens(query) -> list:
    """Search text -> casefolded tokens (comma / space separated)."""
    if isinstance(query, str):
        parts = query.replace(";", ",").replace(" ", ",").split(",")
    else:
        parts = [str(q) for q in query or []]
    return [p.strip().lower() for p in parts if p.strip()]


def matches_tags(rec, query, mode: str = "and") -> bool:
    """Every token (and) / any token (or) must be a case-insensitive
    SUBSTRING of one of the image's tags."""
    tokens = _query_tokens(query)
    if not tokens:
        return True
    tags = [t.lower() for t in rec.get("tags") or []]
    hit = [any(tok in t for t in tags) for tok in tokens]
    return all(hit) if mode == "and" else any(hit)


def search(records=None, query="", mode: str = "and", owner_uid=None,
           folder=None) -> list:
    """Gallery search: filter the library by tag text (+ and/or), and/or
    restrict to one topic/asset's images. records=None scans the folder."""
    if records is None:
        records = scan_library(folder)
    out = list(records)
    if owner_uid:
        out = [r for r in out if r["owner"].get("uid") == str(owner_uid)]
    if _query_tokens(query):
        out = [r for r in out if matches_tags(r, query, mode)]
    return out
