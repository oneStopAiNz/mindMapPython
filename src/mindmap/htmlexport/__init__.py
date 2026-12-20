"""Self-sustaining HTML viewer export.

Public entry points (all feed one builder, ``export_runtime_html``):

    export_scene_html(out, scene_path, ...)       headless / CLI, scene file
    export_viewport_html(out, viewport, ...)      live GUI scene (unsaved edits)
    export_document_html(out, doc, ...)           a web-shaped document dict

The result is ONE html file (or a ``mode="split"`` pair) carrying every scene
of the ``o`` sub-scene graph: topics, per-component colours, 3D text meshes,
skyline fillers, link curves + arrow cones, GLB geometry + PNG textures,
Gaussian splat captures (packed in the app's exact GPU texture layout), SOG
LOD bundles (baked to one static LOD level — see ``htmlexport/bundle.py``)
and the scene cameras — plus the viewer chrome: identical orbit/pan/dolly mouse
behaviour, silhouette-outline selection, the ``f`` focus tween and ``o``
sub-scene switching with Alt+Left/Home/Right history. No editing features,
no external requests, no libraries.
"""

from __future__ import annotations

from pathlib import Path

from .build import build_scene
from .collect import (SceneLibrary, runtime_from_document,
                      runtime_from_viewport)
from .pack import write_html
from .style import style_dict

__all__ = ["export_scene_html", "export_viewport_html",
           "export_document_html", "export_runtime_html", "stats_report"]


def _build_meta(lib: SceneLibrary, baker, tb, stats: dict, root_key: str,
                flags: dict, title: str) -> dict:
    scenes = {}
    while lib.pending():
        key = lib.next_key()
        rec = lib.records[key]
        runtime = rec.get("runtime") or runtime_from_document(rec["doc"])
        scenes[key] = build_scene(rec, runtime, baker, tb,
                                  lambda raw, k=key: lib.key_for_link(k, raw),
                                  stats, default_dir=lib.root_dir)
    return {
        "format": 1, "title": title, "root": root_key,
        "style": style_dict(), "flags": flags,
        "payloads": baker.exported, "texts": tb.meshes,
        "scenes": scenes,
    }


def export_runtime_html(out, runtime: dict, *, scene_path=None,
                        mode: str = "inline", log=None, images_dir=None,
                        splat_lod=None) -> dict:
    """Pack a collect.py runtime dict (root scene, already tuned) -> HTML.
    ``scene_path`` anchors sub-scene link resolution (its folder is the
    embedded root); omit for unsaved/boot scenes (resolved against cwd).
    ``images_dir`` overrides the gallery attachment folder scanned for
    entity-owner pictures (default: MINDMAP_IMAGES_DIR / assets/images).
    ``splat_lod`` selects the SOG bundle level to bake (None = coarsest)."""
    log = log or (lambda m: None)
    out_path = Path(out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    lib = SceneLibrary(log)
    root_key = lib.add_root_runtime(runtime, scene_path)
    from .bake import AssetBaker, TextBaker
    from .binfmt import BinBuilder
    bb = BinBuilder()
    baker = AssetBaker(bb, provider=runtime.get("_payload_provider"),
                       log=log, lod_level=splat_lod)
    tb = TextBaker(bb)
    stats = {"topics": 0, "assets": 0, "parts": 0, "splats": 0,
             "fillerCubes": 0}
    title = Path(scene_path).name if scene_path else str(runtime.get("_title")
                                                         or "boot scene")
    meta = _build_meta(lib, baker, tb, stats, root_key, runtime["flags"], title)
    meta["stats"] = stats
    from .attach import embed_images
    img_stats = embed_images(meta, bb, log=log, folder=images_dir)
    sizes = write_html(out_path, meta, bb.bytes(), mode)
    sizes.update(scenes=len(meta["scenes"]),
                 textures=sum(sum(1 for q in p.get("parts", []) if q.get("tex"))
                              for p in baker.exported.values()),
                 **img_stats)
    sizes.update(stats)
    sizes["lodBundles"] = sum(1 for p in baker._payloads.values()
                              if p.get("fmt") == "sog-lod")
    sizes["warnings"] = [r["key"] for r in lib.records.values() if r["recreated"]]
    if baker.failed:
        sizes["quarantined"] = dict(baker.failed)
    return sizes


# ------------------------------------------------------------------- public
def export_scene_html(out, scene_path, mode: str = "inline", log=None,
                      tune=None, splat_lod=None) -> dict:
    """Headless: scene.json on disk (+ its 'o' sub-scene graph) -> HTML.
    ``tune(runtime)`` may adjust the root state before packing (CLI env)."""
    log = log or (lambda m: None)
    import json
    doc = json.loads(Path(scene_path).read_text(encoding="utf-8"))
    runtime = runtime_from_document(doc)
    if tune:
        tune(runtime)
    log(f"html-export: collecting scenes from {Path(scene_path).name}")
    return export_runtime_html(out, runtime, scene_path=scene_path,
                               mode=mode, log=log, splat_lod=splat_lod)


def export_document_html(out, doc: dict, base_dir=None, mode: str = "inline",
                         log=None, tune=None, splat_lod=None) -> dict:
    """A web-shaped scene document (e.g. the deterministic boot map)."""
    log = log or (lambda m: None)
    runtime = runtime_from_document(doc)
    if tune:
        tune(runtime)
    hint = Path(base_dir or Path.cwd()) / "boot.json"
    return export_runtime_html(out, runtime, scene_path=str(hint),
                               mode=mode, log=log, splat_lod=splat_lod)


def boot_document() -> dict:
    """The default opening map as a web-shaped scene document (encode →
    decode round trip keeps the exporter on exactly the runtime shape a
    saved scene produces)."""
    from mindmap.app.bootscene import boot_fillers, boot_links, boot_topics
    from mindmap.io.scene_json import encode_scene
    from mindmap.spec_constants import CAMERA
    return encode_scene({
        "camera": {"position": list(CAMERA.start_position), "rotation": [0.0, 0.0, 0.0]},
        "target": list(CAMERA.start_target),
        "topics": boot_topics(), "links": boot_links(), "fillers": boot_fillers(),
    })


def export_viewport_html(out, viewport, scene_path=None, mode: str = "inline",
                         log=None, images_dir=None, splat_lod=None) -> dict:
    """GUI: the LIVE viewport state (edits included) -> HTML. Sub-scene links
    still resolve against ``scene_path``'s folder and are read from disk,
    mirroring the app's 'o' navigation."""
    log = log or (lambda m: None)
    runtime = runtime_from_viewport(viewport)
    runtime["_payload_provider"] = _viewport_payload_provider(viewport)
    runtime["_title"] = str(scene_path or "boot scene")
    return export_runtime_html(out, runtime, scene_path=scene_path,
                               mode=mode, log=log, images_dir=images_dir,
                               splat_lod=splat_lod)


def _viewport_payload_provider(vp):
    """Reuse the app's already-parsed GLB (and splat) payloads — no 30 MB
    re-parse at export time. Splat paths live in the SEPARATE splat caches
    (``_splat_files`` / ``_splat_payloads``, viewport_splats.py); they are
    consulted only when the GLB map misses, so a same-sha collision can
    never route a splat node into the GLB baker. LOD bundle SUMMARY payloads
    carry placement stats but no splat arrays — they are skipped so the
    baker decodes the bundle's baked level from disk instead of crashing."""
    by_path = {}
    for raw, sha in getattr(vp, "_asset_files", {}).items():
        try:
            by_path[str(Path(raw).resolve())] = sha
        except OSError:
            by_path[str(raw)] = sha
    payloads = getattr(vp, "_asset_payloads", {})
    splat_by_path = {}
    for raw, sha in getattr(vp, "_splat_files", {}).items():
        try:
            splat_by_path[str(Path(raw).resolve())] = sha
        except OSError:
            splat_by_path[str(raw)] = sha
    splat_payloads = getattr(vp, "_splat_payloads", {})

    def provider(path: Path):
        resolved = str(Path(path).resolve())
        sha = by_path.get(resolved) or by_path.get(str(path))
        payload = payloads.get(sha) if sha else None
        if payload is not None:
            return payload
        ssha = splat_by_path.get(resolved) or splat_by_path.get(str(path))
        cand = splat_payloads.get(ssha) if ssha else None
        if cand is None or cand.get("kind") != "splat":
            return None
        # a bundle SUMMARY (fmt "sog-lod" from viewport_splat_bundle) has no
        # center array; handing it to the baker used to crash the export
        return cand if cand.get("center") is not None else None
    return provider


def stats_report(sizes: dict) -> str:
    mb = sizes.get("htmlBytes", 0) / (1024 * 1024)
    parts = (f"{sizes.get('scenes', 0)} scene(s), {sizes.get('topics', 0)} topics, "
             f"{sizes.get('assets', 0)} assets"
             + (f" ({sizes['splats']} splat(s))" if sizes.get("splats") else "")
             + (f", {sizes['lodBundles']} LOD bundle(s)"
                if sizes.get("lodBundles") else "")
             + f", {sizes.get('parts', 0)} model parts, "
             f"{sizes.get('pictures', 0)} pictures, "
             f"{mb:.1f} MB html")
    if mb > 64:
        parts += " (large inline html — --split writes a <name>.bin sidecar)"
    if sizes.get("quarantined"):
        parts += f", {len(sizes['quarantined'])} quarantined asset(s)"
    return parts
