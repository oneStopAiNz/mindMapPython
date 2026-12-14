"""Text-to-3D asset STUBS + prompt sidecars (distill feature, 2026-12-14).

When the distilled map wants a 3D object for a section, we do NOT have a real
model yet. So we write:

    assets/<slug>.glb          a deterministic placeholder primitive (a low-poly
                               "pedestal" box on a base) the viewer can already
                               place, cull, tint and label like any GLB
    assets/<slug>.prompt.txt   the text-to-3D PROMPT + context, sitting RIGHT
                               NEXT TO the stub, ready to paste into a
                               text-to-3D tool later

Once you generate the real model, drop it on top of the same <slug>.glb and the
scene shows it with zero edits (the manifest references the filename, and the
GLB pipeline dedupes by SHA1 so the swap is automatic).

Until then the VIEWER treats stubs as failures: assets.glb.load_payload matches
the stub bytes against assets.glb.STUB_SHA1 and quarantines them (kind "stub"),
so the asset shows "· failed" in the outliner and never renders — the pedestal's
base slab sits flush on y=0 and clips the ground plane. Keep the two in step:
if _stub_mesh() or trimesh's exporter changes the bytes, extend STUB_SHA1
(tests/unit/test_stub_quarantine.py pins this).

Files are NEVER overwritten if the user already supplied one — an existing
.glb is left untouched. Qt-free; trimesh does the GLB authoring so it loads
straight back through mindmap.assets.glb.load_payload.
"""

from __future__ import annotations

import os
import re
import time
from pathlib import Path

# a stable, instantly-recognisable placeholder: base slab + a tall marker box
STUB_SIZE = 60.0          # world units — matches manifest default_layout scale


class StubError(RuntimeError):
    pass


def slugify(name: str) -> str:
    """Filesystem-safe, collision-light stem for an asset name. Windows-illegal
    characters and runs of whitespace/underscores collapse to single '-'
    (matches the subscene sanitizer's spirit, hyphenated like the asset library)."""
    s = str(name or "").strip().lower()
    s = re.sub(r"[^\w\s-]", "", s, flags=re.UNICODE)
    s = re.sub(r"[\s_-]+", "-", s).strip("-")
    return (s[:48] or "asset")


def prompt_text(name: str, prompt: str, *, section: str = "", summary: str = "",
                source: str = "", timestamp: str = "") -> str:
    """The .prompt.txt body: the generation prompt plus enough context that a
    human (or a future text-to-3D tool) can act on it without the app open."""
    stamp = time.strftime("%Y-%m-%d %H:%M")
    lines = [
        "Text-to-3D generation prompt",
        "=" * 60,
        f"Asset name : {name}",
        f"Stub GLB   : {slugify(name)}.glb  (replace this file with the real model)",
        f"Generated  : {stamp}",
        f"Source     : {source or 'video distill'}",
    ]
    if timestamp:
        lines.append(f"Timestamp  : {timestamp}")
    if section:
        lines.append(f"Section    : {section}")
    if summary:
        lines.append(f"Context    : {summary}")
    lines += [
        "",
        "PROMPT (paste into a text-to-3D model, keep the name/shape readable):",
        "-" * 60,
        prompt.strip(),
        "-" * 60,
        "",
        "Suggested: single watertight mesh, Y-up, roughly unit scale, centred on",
        "the origin; the app seats it on the ground plane and applies its own scale.",
        "Saving the result over the stub .glb wires it into the scene automatically.",
        "",
    ]
    return "\n".join(lines)


def _stub_mesh():
    """trimesh scene: a flat base slab + an upright marker box, both at y>=0 so
    the viewer's ground-seating keeps it on the plane."""
    try:
        import trimesh
    except ImportError as e:            # pragma: no cover - trimesh is a hard dep
        raise StubError("trimesh is required to author stub GLBs") from e
    h = STUB_SIZE * 0.15
    base = trimesh.creation.box(extents=(STUB_SIZE, h, STUB_SIZE))
    base.apply_translation((0, h / 2.0, 0))
    post = trimesh.creation.box(extents=(STUB_SIZE * 0.28, STUB_SIZE, STUB_SIZE * 0.28))
    post.apply_translation((0, h + STUB_SIZE / 2.0, 0))
    sphere = trimesh.creation.icosphere(radius=STUB_SIZE * 0.28)
    sphere.apply_translation((0, h + STUB_SIZE + STUB_SIZE * 0.20, 0))
    return trimesh.util.concatenate([base, post, sphere])


def write_stub(assets_dir, name: str, prompt: str, *, force: bool = False,
               section: str = "", summary: str = "", source: str = "",
               timestamp: str = "") -> dict:
    """Create <slug>.glb (if absent) + always rewrite the sidecar. Returns
    {glb, sidecar, slug, created_glb}. The sidecar is regenerated so the prompt
    stays current; the GLB is only written when missing (never clobber real work)."""
    adir = Path(assets_dir)
    adir.mkdir(parents=True, exist_ok=True)
    slug = slugify(name)
    glb = adir / f"{slug}.glb"
    sidecar = adir / f"{slug}.prompt.txt"
    created = False
    if force or not glb.exists():
        try:
            data = _stub_mesh().export(file_type="glb")
        except Exception as e:          # noqa: BLE001 - authoring is best-effort
            raise StubError(f"could not build stub GLB for {name!r}: {e}") from e
        glb.write_bytes(data if isinstance(data, (bytes, bytearray)) else bytes(data))
        created = True
    body = prompt_text(name, prompt or f"a stylised 3D object for '{name}'",
                       section=section, summary=summary, source=source,
                       timestamp=timestamp)
    sidecar.write_text(body, encoding="utf-8")
    return {"glb": str(glb), "sidecar": str(sidecar), "slug": slug,
            "created_glb": created}


def ensure_plan_assets(assets_dir, plan, *, scene_dir=None, force=False,
                       source="", log=None):
    """Walk the plan's sections and materialise every prop stub + sidecar.
    Returns the list of created entries [{slug, glb, sidecar, section}]."""
    say = log or (lambda m: None)
    out = []
    for sec in plan.get("sections") or []:
        prop = sec.get("prop") or {}
        name = prop.get("name") or sec.get("title")
        if not name:
            continue
        rec = write_stub(assets_dir, name, prop.get("prompt", ""),
                         section=sec.get("title", ""),
                         summary=sec.get("summary", ""), source=source,
                         force=force)
        out.append({"slug": rec["slug"], "section": sec.get("title", ""), **rec})
        say(f"stub {rec['slug']}.glb "
            + ("created" if rec["created_glb"] else "kept (already present)")
            + f" + {Path(rec['sidecar']).name}")
    return out
