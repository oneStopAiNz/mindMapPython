"""Binary baking for the HTML export: text meshes, GLB payloads, assets.

Everything is derived from the app's OWN runtime pipeline so the viewer
matches the viewport 1:1 by construction:

* text labels are tessellated with ``render.textgeom.build_text_mesh``
  (helvetiker_bold, the exact rig the viewport paints);
* GLB models go through ``assets.glb.load_payload`` and Gaussian splat
  captures (.ply/.splat) through ``assets.splat.load_payload`` (or the live
  viewport's already-parsed payload cache — GUI export reuses it, no 30 MB
  re-parse); splats are packed into the exact RGBA32F/16F texel layout of
  ``render/splatpack.py`` so the viewer uploads the bytes verbatim; SOG LOD
  bundles (``lod-meta.json``) bake one level into a static splat payload
  (``htmlexport/bundle.py``);
* asset seating / legacy-lift healing / world AABBs replicate
  ``Viewport._asset_mark_ready`` / ``_asset_recompute`` / ``_splat_recompute``
  here, Qt-free, so a headless CLI export lands every model exactly where
  the app shows it.
"""

from __future__ import annotations

import copy
import hashlib
import io
from pathlib import Path

import numpy as np

from mindmap.assets.culler import bounds_from_parts
from mindmap.assets.glb import AssetError, load_payload
from mindmap.assets.splat import is_splat_file
from mindmap.assets.sog_lod_tree import is_bundle_path
from mindmap.assets.splat import load_payload as load_splat_payload
from mindmap.entities import AssetEntity
from mindmap.render.matrix import trs
from mindmap.render.splatpack import pack_core, pack_shape, pack_sh, tile_width
from mindmap.render.textgeom import build_text_mesh
from mindmap.spec_constants import TOPIC

from .binfmt import BinBuilder
from .bundle import bake_bundle_payload

DATA_FONTS = Path(__file__).resolve().parent.parent / "data" / "fonts"


# --------------------------------------------------------------------- text
class TextBaker:
    """Bake each distinct label message ONCE into the bin buffer.

    Keyed by message text (the viewport caches per uid; equal messages are
    equal meshes), so multi-scene exports stay compact.
    """

    def __init__(self, bin_: BinBuilder, face=None) -> None:
        self.bin = bin_
        self._face = face
        self._cache: dict[str, str] = {}     # message -> text key
        self.meshes: dict[str, dict] = {}    # key -> {"pos": ref, "nor": ref}

    def face(self):
        if self._face is None:
            from mindmap.render.typeface import TypeFace
            self._face = TypeFace(DATA_FONTS / "helvetiker_bold.typeface.json")
        return self._face

    def bake(self, message: str) -> str | None:
        """Return the text key for ``message`` (None when nothing to draw)."""
        msg = str(message or "")
        if not msg.strip():
            return None
        if msg in self._cache:
            return self._cache[msg]
        mesh = build_text_mesh(self.face(), msg)
        if mesh is None or not len(mesh["position"]):
            return None
        key = hashlib.sha1(("v1|" + msg).encode("utf-8")).hexdigest()[:16]
        self.meshes[key] = {
            "pos": self.bin.add_floats(mesh["position"]),
            "nor": self.bin.add_floats(mesh["normal"]),
        }
        self._cache[msg] = key
        return key


# -------------------------------------------------------------------- assets
class AssetBaker:
    """Parse + bake every distinct GLB / splat file once (sha-keyed, like the
    app).

    ``provider`` (optional) maps an absolute path to an already-parsed
    payload dict — the GUI export passes the live viewport's cache (GLB and
    splat) so parsed models are never re-read from disk. ``lod_level`` picks
    the SOG bundle level to bake (None = coarsest; see htmlexport/bundle.py).
    """

    def __init__(self, bin_: BinBuilder, provider=None, log=None,
                 lod_level=None) -> None:
        self.bin = bin_
        self._provider = provider
        self._log = log or (lambda m: None)
        self.lod_level = lod_level
        self._by_path: dict[str, str | None] = {}     # file -> sha (None = failed)
        self._payloads: dict[str, dict] = {}          # sha -> raw payload
        self.exported: dict[str, dict] = {}           # sha -> JSON metadata
        self.failed: dict[str, str] = {}              # file -> reason

    # -- parsing ------------------------------------------------------------
    def _raw(self, path: Path) -> dict | None:
        key = str(path)
        if key in self._by_path:
            return self._payloads.get(self._by_path[key]) if self._by_path[key] else None
        payload = None
        if self._provider is not None:
            payload = self._provider(path)
        if payload is None:
            try:
                if is_bundle_path(path):
                    payload = bake_bundle_payload(path, self.lod_level)
                    n = int(payload["n"])
                    self._log(f"html-export: baked LOD bundle {path.parent.name}"
                              f" L{payload['lod']} ({n} splats, SH off)")
                    if payload["lod"] != payload["lod_requested"]:
                        self._log(f"html-export: LOD level "
                                  f"{payload['lod_requested']} out of range for "
                                  f"{path.parent.name}, clamped to "
                                  f"L{payload['lod']} (levels 0.."
                                  f"{payload['lod']})")
                else:
                    fn = (load_splat_payload if is_splat_file(path)
                          else load_payload)
                    payload = fn(str(path))
            except AssetError as e:
                self.failed[key] = f"{e.kind}:{e.detail}" if e.detail else e.kind
                self._by_path[key] = None
                self._log(f"html-export: quarantined {path.name} ({e.kind})")
                return None
            except Exception as e:                    # noqa: BLE001 — exporter must not die
                self.failed[key] = f"parse:{e}"
                self._by_path[key] = None
                self._log(f"html-export: quarantined {path.name} ({e})")
                return None
        sha = payload["sha"]
        self._by_path[key] = sha
        self._payloads.setdefault(sha, payload)
        if "seat_min_y" not in payload:
            payload["seat_min_y"] = min(
                float(np.asarray(p["bbox_min"], "f8")[1]) for p in payload["parts"])
        return payload

    # -- export --------------------------------------------------------------
    def ensure(self, path: Path) -> dict | None:
        """Bake the file once; returns the JSON payload metadata (or None)."""
        payload = self._raw(path)
        if payload is None:
            return None
        sha = payload["sha"]
        if sha in self.exported:
            return self.exported[sha]
        if payload.get("kind") == "splat":
            meta = self._ensure_splat(payload)
        else:
            meta = self._ensure_glb(payload)
        self.exported[sha] = meta
        return meta

    def _ensure_glb(self, payload: dict) -> dict:
        parts = []
        for p in payload["parts"]:
            tex = self._texture(p["texture"]) if p.get("texture") is not None else None
            parts.append({
                "pos": self.bin.add_floats(p["position"]),
                "nor": self.bin.add_floats(p["normal"]),
                "uv": self.bin.add_floats(p["uv"]),
                "idx": self.bin.add_indices(p["indices"]),
                "color": [float(v) for v in p["color"]],
                "tex": tex,
            })
        return {"file": Path(payload["file"]).name, "parts": parts,
                "seatMinY": float(payload.get("seat_min_y", 0.0))}

    def _ensure_splat(self, payload: dict) -> dict:
        """GPU texture layout from render/splatpack.py, stored raw: the viewer
        wraps the refs in typed-array views and uploads them as the very
        RGBA32F/RGBA16F textures the app's SplatGpu builds."""
        n = int(payload["n"])
        has_sh = bool(payload.get("has_sh"))
        meta = {
            "file": Path(payload["file"]).name, "kind": "splat",
            "fmt": payload.get("fmt"), "n": n, "hasSh": has_sh,
            "approxShape": bool(payload.get("approx_shape")),
            "seatMinY": float(payload.get("seat_min_y", 0.0)),
            # HARD bbox (payload frame): the viewer's per-Gaussian pivot pick
            # culls on it, never on the robust node box (that one drops the
            # drawn outlier halo — the piazzo lesson, viewport_splat_pick).
            "bboxMin": [float(v) for v in payload.get(
                "bbox_min", payload.get("robust_min", (0.0, 0.0, 0.0)))],
            "bboxMax": [float(v) for v in payload.get(
                "bbox_max", payload.get("robust_max", (1.0, 1.0, 1.0)))],
            "core": self.bin.add_floats(pack_core(payload)),
            "shape": self.bin.add_halfs(pack_shape(payload)),
            "wCore": tile_width(max(n, 1)),
            "wShape": tile_width(max(n * 3, 1)),
        }
        if has_sh:
            meta["sh"] = self.bin.add_halfs(pack_sh(payload))
            meta["wSh"] = tile_width(n * 16)
        return meta

    def _texture(self, t: dict) -> dict | None:
        from PIL import Image
        arr = np.ascontiguousarray(t["rgba"], "u1")
        if arr.size == 0:
            return None
        img = Image.fromarray(arr, "RGBA")
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        ref, _sha = self.bin.add_png(buf.getvalue())
        ref["w"], ref["h"] = int(t["w"]), int(t["h"])
        return ref


# ------------------------------------------------- node placement replication
def _resolve_asset_file(raw: str, scene_dir: Path) -> Path | None:
    """Manifest ``file`` -> existing absolute path (literal, scene-dir and
    cwd relative are all honoured; the app stores absolute paths but folders
    move together as a unit)."""
    f = Path(str(raw or ""))
    if not str(raw).strip():
        return None
    for p in (f, scene_dir / str(raw), Path.cwd() / str(raw)):
        try:
            if p.is_file():
                return p.resolve()
        except OSError:
            continue
    return None


def resolve_asset_nodes(entries, baker: AssetBaker, scene_dir: Path) -> list:
    """Manifest entries -> export-ready asset node records (Qt-free twin of
    ``Viewport._asset_mark_ready`` + ``_asset_recompute`` / ``_splat_recompute``).

    Applies the D23 legacy-lift healing and the D22 derived seat, bakes the
    world AABB used for picking / labels / lights, and drops entries whose
    model cannot be resolved or parsed (the viewer shows what the app shows).
    Splat entries keep their manifest ``kind`` so the viewer routes them to
    the splat renderer instead of the GLB part passes.
    """
    out = []
    for e in entries or []:
        cand = _resolve_asset_file(e.get("file"), scene_dir)
        if cand is None:
            continue
        meta = baker.ensure(cand)
        if meta is None:
            continue
        sha = baker._by_path[str(cand)]
        payload = baker._payloads[sha]
        node = copy.deepcopy(dict(e))
        node["sha"] = sha
        node["kind"] = str(e.get("kind") or ("splat" if is_splat_file(cand)
                                             else "glb"))
        node["name"] = str(e.get("name") or cand.stem)
        node["transform"] = {
            "position": [float(v) for v in e["transform"]["position"]],
            "rotation": [float(v) for v in e["transform"]["rotation"]],
            "scale": [float(v) for v in e["transform"]["scale"]]}
        node["visible"] = bool(node.get("visible", True))
        node["message"] = str(node.get("message") or "")
        node["subscene"] = str(node.get("subscene") or "")
        _heal_and_seat(node, meta)
        if payload.get("kind") == "splat":
            c, h = _splat_world_aabb(payload, node)
        else:
            c, h = bounds_from_parts(payload["parts"],
                                     trs(position=node["effPos"],
                                         rotation_euler=node["transform"]["rotation"],
                                         scale=node["transform"]["scale"]))
        node["center"] = [float(v) for v in c]
        node["half"] = [float(v) for v in h]
        # Snapshot AFTER center/half land: AssetEntity copies its data (the
        # app works on live nodes via AssetEntity.of), and an early copy
        # silently parked every asset point light at the world origin —
        # missing/miscoloured lights in the viewer.
        ent = AssetEntity(node)
        node["tint"] = [float(v) for v in ent.part_tint()]
        node["lightPos"] = [float(v) for v in ent.light_position()]
        node["lightColor"] = [float(v) for v in ent.light_color()]
        node["hasLight"] = bool(ent.light_on())
        out.append(node)
    return out


def entity_text(node, text_baker: TextBaker):
    """Bake an asset node's label mesh key + model matrix (SceneEntity chain)."""
    ent = AssetEntity(node)
    if not ent.has_text():
        return None, None
    key = text_baker.bake(ent.message())
    if key is None:
        return None, None
    return key, _as_list(ent.text_transform())


# --------------------------------------------------------------- small twins
def _heal_and_seat(node: dict, meta: dict) -> None:
    """_asset_mark_ready (D23) + _asset_seat/_asset_effective_pos (D22)."""
    base_lift = -float(meta.get("seatMinY", 0.0)) * 100.0
    tr = node["transform"]
    y = tr["position"][1]
    if abs(base_lift) > 1e-6:
        for k in (4, 3, 2, 1):
            sig = base_lift * k
            if abs(y - sig) <= max(1e-3, abs(sig) * 1e-6):
                tr["position"][1] = y - sig
                break
    seat = -float(meta.get("seatMinY", 0.0)) * tr["scale"][1]
    node["effPos"] = [tr["position"][0], tr["position"][1] + seat,
                      tr["position"][2]]


def _splat_world_aabb(payload: dict, node: dict):
    """Viewport._splat_recompute twin: world AABB of the oriented ROBUST
    (p1-p99) payload box under the node's trs transform (center/half feed
    picking, labels, lights and the splat draw order — the app's
    _paint_splats sorts nodes by exactly these centroids)."""
    M = np.asarray(trs(position=node["effPos"],
                       rotation_euler=node["transform"]["rotation"],
                       scale=node["transform"]["scale"]), "f8")
    A = M[:3, :3]
    mn = np.asarray(payload["robust_min"], "f8")
    mx = np.asarray(payload["robust_max"], "f8")
    c = A @ ((mn + mx) * 0.5) + M[:3, 3]
    h = np.abs(A) @ ((mx - mn) * 0.5)
    return c, h


def _as_list(mat) -> list:
    return [float(v) for v in np.asarray(mat, "f4").reshape(16)]


def box_model(topic: dict) -> np.ndarray:
    """Topic box world matrix exactly as _paint_topic_boxes builds it."""
    oy = float(topic.get("_box_y", TOPIC.box_y_offset))
    return trs(position=(topic["pos"][0], topic["pos"][1] + oy, topic["pos"][2]),
               rotation_euler=topic.get("rot", (0, 0, 0)),
               scale=topic["scale"])
