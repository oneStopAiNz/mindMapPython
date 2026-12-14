"""GLB -> CPU render payloads (Phase 12).

Uses trimesh for parsing/assembly; geometry is baked into asset-LOCAL space
(scene graph frames applied), so a node only needs one uniform model matrix
per draw — deliberately avoiding divisor-instancing grammar per decision D16.
Payloads are deduplicated by file SHA1: 200 references to the same file cost
one geometry upload (spec: PLAN §6.13).
"""

from __future__ import annotations

import hashlib
from pathlib import Path

import numpy as np


class AssetError(RuntimeError):
    def __init__(self, path: str, kind: str, detail: str = ""):
        super().__init__(f"{kind}:{path}:{detail}")
        self.path, self.kind, self.detail = path, kind, detail


# SHA1s of the byte-identical placeholder GLBs ai/stubglb.py writes until a
# real text-to-3D model replaces them (deterministic mesh, so every stub file
# shares one hash). tests/unit/test_stub_quarantine.py pins this: if trimesh's
# exporter changes the bytes, that test fails and the new hash goes here.
# Loading these would put a flat pedestal slab flush on y=0 — visible ground
# clipping — so they quarantine like any bad file: outliner shows "failed",
# the node never renders.
STUB_SHA1 = frozenset({"2ebac8049f423e7f4a7114e93c228f755db25725"})


def file_sha1(path) -> str:
    h = hashlib.sha1()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _has_draco(path) -> bool:
    try:
        head = Path(path).read_bytes()[:2_000_000]
    except OSError:
        return False
    return b"KHR_draco_mesh_compression" in head


def load_payload(path) -> dict:
    """Return {"sha", "file", "parts": [...], "tris", "bytes_cpu"} or raise
    AssetError with kind in {not-found, stub, parse, draco-required}."""
    p = Path(path)
    if not p.exists():
        raise AssetError(str(p), "not-found")
    sha = file_sha1(p)
    if sha in STUB_SHA1:
        raise AssetError(str(p), "stub",
                         "placeholder pedestal — replace with the real model")
    if _has_draco(p):
        try:
            import fast_draco  # noqa: F401
        except ImportError:
            raise AssetError(str(p), "draco-required",
                             "install extra: draco (fast-draco)")
    import trimesh
    try:
        scene = trimesh.load(str(p), force="scene")
    except Exception as e:                      # quarantine-grade parse failure
        kind = "draco-required" if "draco" in str(e).lower() else "parse"
        raise AssetError(str(p), kind, str(e)[:200])

    parts = []
    tri_count = 0
    est = 0
    for name, geom in scene.geometry.items():
        # bake graph frame relative to scene root (first node carrying this geom)
        frame = np.eye(4)
        for node in scene.graph.nodes_geometry:
            transform, geom_name = scene.graph[node]
            if geom_name == name:
                frame = np.asarray(transform, "f8")
                break
        v = np.asarray(geom.vertices, "f8") @ frame[:3, :3].T + frame[:3, 3]
        faces = np.asarray(geom.faces, "i4")
        try:
            nrm = geom.vertex_normals
        except Exception:
            nrm = np.tile([0.0, 0.0, 1.0], (len(v), 1))
        uv = None
        try:
            if geom.visual is not None and geom.visual.uv is not None:
                uv = np.asarray(geom.visual.uv, "f4")
        except Exception:
            uv = None
        if uv is None:
            uv = np.zeros((len(v), 2), "f4")
        tex = None
        color = np.array([0.8, 0.8, 0.8, 1.0], "f4")
        try:
            mat = getattr(geom.visual, "material", None)
            if mat is not None:
                # trimesh 5.x: PBRMaterial.baseColorTexture, float 0..1 factors;
                # trimesh 4.x alias: .image; SimpleMaterial: main_color uint8
                cf = getattr(mat, "baseColorFactor", None)
                if cf is None:
                    cf = getattr(mat, "main_color", None)
                if cf is not None:
                    raw = np.asarray(cf, "f8")
                    c = raw / 255.0 if raw.max() > 1.0 else raw
                    color = np.array([c[0], c[1], c[2], 1.0], "f4")
                img = getattr(mat, "baseColorTexture", None)
                if img is None:
                    img = getattr(mat, "image", None)      # trimesh 4 alias
                if img is not None:
                    from PIL import Image
                    im = img.convert("RGBA") if hasattr(img, "convert") \
                        else Image.open(img).convert("RGBA")
                    arr = np.asarray(im)[::-1].copy()      # GL bottom-up
                    tex = {"w": arr.shape[1], "h": arr.shape[0], "rgba": arr}
        except Exception:
            tex = None
        tris = len(faces)
        tri_count += tris
        est += v.nbytes + np.asarray(nrm, "f4").nbytes + uv.nbytes + faces.nbytes
        if tex:
            est += tex["w"] * tex["h"] * 4
        parts.append({
            "position": np.asarray(v, "f4"),
            "normal": np.asarray(nrm, "f4"),
            "uv": uv,
            "indices": faces,
            "color": color,
            "texture": tex,
            "bbox_min": v.min(axis=0).astype("f4") if len(v) else np.zeros(3, "f4"),
            "bbox_max": v.max(axis=0).astype("f4") if len(v) else np.zeros(3, "f4"),
        })
    if not parts:
        raise AssetError(str(p), "parse", "no geometry")
    return {"sha": sha, "file": str(p), "parts": parts,
            "tris": int(tri_count), "bytes_cpu": int(est)}
