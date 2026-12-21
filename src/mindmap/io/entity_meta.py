"""Notes / tags / documents — shared knowledge fields on every scene entity.

Additive keys an entity (topic, GLB asset OR splat record) may carry:

    "notes":     [str, ...]   explanation lines (a node's summary, list-shaped)
    "tags":      [str, ...]   keywords, deduped case-insensitively
    "documents": [{"name", "file"|"url"}, ...]   reference attachments; file
                 paths are scene-relative posix (same convention as assets and
                 the scene-level "video" key) — no inline long-form text.

This module owns the shapes and caps so every reader/writer agrees: entities.py
(methods on the SceneEntity base), io/scene_json.py (topic codec), assets/
manifest.py (asset whitelist), the 'k' meta panel, the video distiller and the
HTML export. Normalisers are TOTAL — any hostile, malformed or missing value
yields a clean list, and writers drop the key entirely when empty so old scene
files keep their exact bytes. The web viewer never reads these keys (unknown
JSON is inert), keeping the scene.json contract additive-only.
"""

from __future__ import annotations

import re
from pathlib import Path

NOTE_MAX_CHARS = 240
NOTES_MAX = 24
TAG_MAX_CHARS = 32
TAGS_MAX = 32
DOCS_MAX = 16
DOC_NAME_MAX = 80
DOC_REF_MAX = 600

_WS = re.compile(r"\s+")
_SCHEME = re.compile(r"^[a-zA-Z][a-zA-Z0-9+.\-]*://")


def _line(value, max_chars: int) -> str:
    return _WS.sub(" ", str(value if value is not None else "")).strip()[:max_chars]


def norm_lines(value, cap: int, max_chars: int) -> list:
    """Any shape (str, multiline blob, list, list of dicts with text/line/note)
    -> clean de-duplicated strings, capped."""
    if isinstance(value, str):
        value = re.split(r"\n+", value)
    out: list[str] = []
    for v in value or []:
        if isinstance(v, dict):
            v = v.get("text") or v.get("line") or v.get("note")
        if isinstance(v, (list, tuple)):
            continue
        s = _line(v, max_chars)
        if s and s not in out:
            out.append(s)
        if len(out) >= cap:
            break
    return out


def read_notes(data) -> list:
    return norm_lines((data or {}).get("notes"), NOTES_MAX, NOTE_MAX_CHARS)


def write_notes(data, lines) -> None:
    clean = norm_lines(lines, NOTES_MAX, NOTE_MAX_CHARS)
    if clean:
        data["notes"] = clean
    else:
        data.pop("notes", None)


def read_tags(data) -> list:
    raw = norm_lines((data or {}).get("tags"), TAGS_MAX * 4, TAG_MAX_CHARS)
    out, seen = [], set()
    for t in raw:
        k = t.casefold()
        if k not in seen:
            seen.add(k)
            out.append(t)
        if len(out) >= TAGS_MAX:
            break
    return out


def write_tags(data, tags) -> None:
    clean = read_tags({"tags": tags})
    if clean:
        data["tags"] = clean
    else:
        data.pop("tags", None)


def norm_doc(d):
    """One document record -> {'name', 'file'|'url'} or None when unusable."""
    if isinstance(d, str):
        d = {"url" if _SCHEME.match(d.strip()) else "file": d}
    if not isinstance(d, dict):
        return None
    ref = _line(d.get("url") or d.get("file") or d.get("path"), DOC_REF_MAX)
    if not ref:
        return None
    out: dict = {}
    if _SCHEME.match(ref):
        out["url"] = ref
        guess = ref.split("://", 1)[1].rstrip("/").split("/")[-1]
    else:
        out["file"] = ref.replace("\\", "/")
        guess = Path(out["file"]).name
    name = _line(d.get("name"), DOC_NAME_MAX) or guess[:DOC_NAME_MAX] \
        or ref[:DOC_NAME_MAX]
    out["name"] = name
    return out


def read_documents(data) -> list:
    out, seen = [], set()
    for d in (data or {}).get("documents") or []:
        n = norm_doc(d)
        if not n:
            continue
        ref = n.get("url") or n.get("file")
        if ref not in seen:
            seen.add(ref)
            out.append(n)
        if len(out) >= DOCS_MAX:
            break
    return out


def write_documents(data, docs) -> None:
    clean = read_documents({"documents": docs})
    if clean:
        data["documents"] = clean
    else:
        data.pop("documents", None)


def resolve_doc(ref: str, scene_dir: str) -> str:
    """A stored file reference -> openable path (scene-relative like assets and
    the scene-level 'video' key)."""
    if _SCHEME.match(ref):
        return ref
    from pathlib import Path as _P
    p = _P(ref)
    if p.is_absolute():
        return str(p)
    return str(_P(scene_dir or ".") / ref) if scene_dir else ref
