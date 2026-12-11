"""Embed the Image Gallery attachments (§6.12 of Functions.md) per entity.

Attachments live OUTSIDE scene.json — ``<images dir>/<uid>.png`` plus a
``<uid>.json`` sidecar whose ``owner.uid`` names the topic/asset they belong
to. The viewer cannot browse that folder, so the exporter scans the same
library the gallery does (``MINDMAP_IMAGES_DIR`` respected, default
``assets/images``) and embeds every picture owned by an exported entity.

Tiff is converted to PNG (browsers cannot render it); every other supported
format rides in as its original bytes — one deduped blob per file.
"""

from __future__ import annotations

import hashlib
import io
from pathlib import Path

from mindmap import images as imglib

MIME_BY_EXT = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
               ".gif": "image/gif", ".bmp": "image/bmp", ".webp": "image/webp"}


def _picture_bytes(rec: dict, folder: Path) -> tuple | None:
    """(bytes, mime) for a sidecar record; tif/tiff re-encoded as PNG."""
    pic = imglib.image_path(rec["uid"], folder)
    if pic is None:
        return None
    try:
        data = pic.read_bytes()
    except OSError:
        return None
    ext = pic.suffix.lower()
    if ext in (".tif", ".tiff"):
        try:
            from PIL import Image
            buf = io.BytesIO()
            Image.open(pic).convert("RGBA").save(buf, format="PNG")
            return buf.getvalue(), "image/png"
        except Exception:
            return None
    return data, MIME_BY_EXT.get(ext, "image/png")


def embed_images(meta: dict, bin_, log=None, folder=None) -> dict:
    """Attach meta["images"] = {entity_uid: [{ref, mime, title, tags, uid}]}.
    Returns {"attached": n_entities, "images": n_pictures}."""
    log = log or (lambda m: None)
    folder = Path(folder) if folder else None
    try:
        library = imglib.scan_library(folder)
    except OSError:
        library = []
    owners = set()
    for scene in meta["scenes"].values():
        for t in scene["topics"]:
            if t.get("uid"):
                owners.add(str(t["uid"]))
        for a in scene["assets"]:
            if a.get("uid"):
                owners.add(str(a["uid"]))
    by_owner: dict[str, list] = {}
    cache: dict[str, dict] = {}      # content sha -> first bin ref
    count = 0
    for rec in library:
        uid = str(rec["owner"].get("uid") or "")
        if uid not in owners:
            continue
        got = _picture_bytes(rec, folder)
        if got is None:
            log(f"html-export: image {rec['uid']} for {uid} unreadable — skipped")
            continue
        data, mime = got
        sha = hashlib.sha1(data).hexdigest()
        if sha in cache:
            ref = dict(cache[sha])            # identical bytes uploaded once
        else:
            ref, _ = bin_.add_png(data)
            ref["mime"] = mime
            cache[sha] = ref
        by_owner.setdefault(uid, []).append(
            {"img": ref, "uid": rec["uid"], "title": rec.get("title") or "",
             "tags": list(rec.get("tags") or [])})
        count += 1
    meta["images"] = by_owner
    log(f"html-export: {count} attached picture(s) for "
        f"{len(by_owner)} entity/entities")
    return {"pictures": count, "pictureOwners": len(by_owner)}
