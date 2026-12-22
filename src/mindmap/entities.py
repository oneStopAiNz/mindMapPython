"""Shared scene-entity behaviour: the floating text label, the point light and
the per-component (Light / Text / Box) colour that Topics and GLB Assets both
carry.

Phase 13. The web original grew text / light / colour only on topics. The port
lifts that cluster into an entity model:

    SceneEntity (abstract)  -- the shared behaviour lives HERE
        ├── TopicEntity      -- a mind-map topic box
        └── AssetEntity      -- an imported GLB

``SceneEntity`` subclasses ``dict``, so an entity *is* the same mapping the rest
of the app already reads and writes (``t["pos"]``, ``component_colors(t)``,
``encode_scene`` …). The subclasses only ADD methods, which keeps every existing
consumer and test untouched. The payoff the user asked for: put a new shared
feature on ``SceneEntity`` and both entity kinds inherit it automatically — no
need to remember to wire it up twice.

Concrete entities describe only *where they are and how big they are* (the four
abstract primitives: ``position`` / ``rotation`` / ``size`` / ``text_depth``);
everything else — text on/off, light on/off, colour overrides, the label and
light transforms — is computed by the base from those primitives.
"""

from __future__ import annotations

import math
from abc import ABC, abstractmethod

import numpy as np

from mindmap.io import entity_meta
from mindmap.io.scene_json import component_colors, set_component_color
from mindmap.render.matrix import trs
from mindmap.spec_constants import TOPIC

# User-adjustable label transform. The T-popup drives both from the shared
# SceneEntity, so a topic and an asset behave identically. There are TWO layers:
#   * the BAKED ABSOLUTE value stored on the entity (saved to scene.json):
#       text_size (factor), text_offset (world x,y,z), text_rotation (euler x,y,z
#       radians). These may exceed a single slider sweep because Apply composes.
#   * a per-drag slider DELTA (live preview only, never stored): the popup opens
#       at neutral and "Apply" folds delta -> absolute (size multiplies, offset /
#       rotation add), then resets the sliders — so you can grow past 300 % by
#       applying repeatedly.
# The compose_* helpers are the single source of truth for that fold + its clamps,
# shared by the panel (which shows the resulting absolute) and the window.
TEXT_SIZE_MIN = 0.5            # delta slider range (one sweep)
TEXT_SIZE_MAX = 3.0
TEXT_SIZE_DEFAULT = 1.0
TEXT_SIZE_ABS_MIN = 0.05       # baked absolute guard rails
TEXT_SIZE_ABS_MAX = 50.0
TEXT_OFFSET_LIMIT = 200.0      # delta slider range per axis, world units
TEXT_OFFSET_ABS_LIMIT = 5000.0
TEXT_ROT_LIMIT = 180.0         # delta slider range per axis, degrees


def _f(v, default):
    try:
        return float(v)
    except (TypeError, ValueError):
        return default


def clamp_size_delta(factor) -> float:
    v = _f(factor, TEXT_SIZE_DEFAULT)
    return max(TEXT_SIZE_MIN, min(TEXT_SIZE_MAX, v))


def clamp_size_abs(factor) -> float:
    v = _f(factor, TEXT_SIZE_DEFAULT)
    return max(TEXT_SIZE_ABS_MIN, min(TEXT_SIZE_ABS_MAX, v))


def clamp_offset_delta(offset, default=(0.0, 0.0, 0.0)) -> tuple:
    if offset is None:
        return default
    vals = [ _f(v, d) for v, d in zip(offset, default) ] if hasattr(offset, '__iter__') else None
    if vals is None or len(vals) != 3:
        return default
    return tuple(max(-TEXT_OFFSET_LIMIT, min(TEXT_OFFSET_LIMIT, v)) for v in vals)


def _clamp_axis(v, lim):
    return max(-lim, min(lim, v))


def clamp_offset_abs(offset, default=(0.0, 0.0, 0.0)) -> tuple:
    if offset is None or not hasattr(offset, '__iter__'):
        return default
    vals = [_f(v, d) for v, d in zip(offset, default)]
    if len(vals) != 3:
        return default
    return tuple(_clamp_axis(v, TEXT_OFFSET_ABS_LIMIT) for v in vals)


def _wrap_rad(v) -> float:
    two = 2.0 * math.pi
    v = math.fmod(v, two)
    if v > math.pi:
        v -= two
    elif v < -math.pi:
        v += two
    return v


def clamp_rot_delta(deg) -> float:
    """Delta slider degrees -> clamped radians (per axis, ±TEXT_ROT_LIMIT°)."""
    v = _f(deg, 0.0)
    v = max(-TEXT_ROT_LIMIT, min(TEXT_ROT_LIMIT, v))
    return math.radians(v)


def clamp_rot_abs(rad) -> float:
    return _wrap_rad(_f(rad, 0.0))


def _three(vals, each, default=(0.0, 0.0, 0.0)):
    """Normalise any iterable to a 3-tuple applying ``each(value, default)``;
    short / non-iterable / bad input falls back to ``default`` per component."""
    if vals is None or not hasattr(vals, "__iter__"):
        return tuple(each(d, d) for d in default)
    got = list(vals)
    if len(got) != 3:
        return tuple(each(d, d) for d in default)
    return tuple(each(g, d) for g, d in zip(got, default))


# --- the baked absolute lives under the plain keys the codec already writes ----
def read_text_size(data, default=TEXT_SIZE_DEFAULT) -> float:
    return clamp_size_abs(data.get("text_size", default))


def write_text_size(data, factor) -> None:
    if factor is not None:
        data["text_size"] = clamp_size_abs(factor)


def read_text_offset(data) -> tuple:
    return clamp_offset_abs(data.get("text_offset"))


def write_text_offset(data, offset) -> None:
    if offset is not None:
        data["text_offset"] = list(clamp_offset_abs(offset))


def read_text_rotation(data) -> tuple:
    return _three(data.get("text_rotation"),
                  lambda v, d: clamp_rot_abs(v if v is not None else d))


def write_text_rotation(data, rad) -> None:
    if rad is not None:
        data["text_rotation"] = list(read_text_rotation({"text_rotation": rad}))


# --- fold a slider delta onto the baked absolute (Apply) / compose for preview --
def compose_text_size(baked, delta) -> float:
    return clamp_size_abs(_f(baked, TEXT_SIZE_DEFAULT) * clamp_size_delta(delta))


def compose_text_offset(baked, delta) -> tuple:
    b = clamp_offset_abs(baked)
    d = clamp_offset_delta(delta)
    return tuple(_clamp_axis(b[i] + d[i], TEXT_OFFSET_ABS_LIMIT) for i in range(3))


def compose_text_rotation(baked, delta) -> tuple:
    b = _three(baked, lambda v, d: clamp_rot_abs(v if v is not None else d))
    # delta is a 3-tuple of radians (from clamp_rot_delta per axis)
    d = _three(delta, lambda v, dd: clamp_rot_abs(v if v is not None else dd))
    return tuple(_wrap_rad(b[i] + d[i]) for i in range(3))


class SceneEntity(dict, ABC):
    """Abstract base for a scene object that can show text + cast a light.

    Backed by the entity's own dict, so it stays a drop-in for all the existing
    mapping-shaped code. Mutating methods write straight through to that dict,
    which is the object the viewport stores — so the change is seen by
    ``save_state`` / ``encode_scene`` with no extra plumbing."""

    kind = "entity"

    @classmethod
    def of(cls, data):
        """View ``data`` as this entity type. Returns it unchanged when it is
        already one (so edits mutate the stored object); otherwise wraps a copy
        (paint treats entities as read-only)."""
        return data if isinstance(data, cls) else cls(data)

    # ------------------------------------------------------- primitives (abstract)
    @abstractmethod
    def position(self) -> tuple:
        """World-space body centre (x, y, z)."""

    @abstractmethod
    def rotation(self) -> tuple:
        """Body orientation, euler XYZ (radians)."""

    @abstractmethod
    def size(self) -> float:
        """Representative full height, used to scale the label."""

    @abstractmethod
    def text_depth(self) -> float:
        """Forward push of the label from the anchor, in world units."""

    # ------------------------------------------------------------------- text
    def text_key(self):
        """Stable cache key for the built text mesh (``uid`` for both kinds)."""
        return self.get("uid")

    def message(self) -> str:
        return self.get("message") or ""

    def has_text(self) -> bool:
        return bool(str(self.get("message") or "").strip())

    def set_message(self, msg) -> None:
        self["message"] = "" if msg is None else str(msg)

    def text_scale(self) -> float:
        return TOPIC.text_scale

    def text_size(self) -> float:
        """Font-size factor the T popup sets (``1.0`` = the auto scale). Clamped
        so a bad or foreign save can't shrink the label away or blow it up."""
        return read_text_size(self)

    def set_text_size(self, factor) -> None:
        """Store the font-size factor; ``None`` / invalid leaves it untouched."""
        write_text_size(self, factor)

    def text_offset(self) -> tuple:
        """World-unit nudge the T popup sets, added to the label anchor."""
        return read_text_offset(self)

    def set_text_offset(self, offset) -> None:
        """Store the (x, y, z) label offset; ``None`` / invalid leaves it alone."""
        write_text_offset(self, offset)

    def text_rotation(self) -> tuple:
        """Local label spin (euler x, y, z radians) about the text's own centre."""
        return read_text_rotation(self)

    def set_text_rotation(self, rad) -> None:
        """Store the (rx, ry, rz) label rotation; ``None`` / invalid is ignored."""
        write_text_rotation(self, rad)

    def label_anchor(self) -> tuple:
        """Where the base of the label sits (x, y, z)."""
        return self.position()

    def text_transform(self) -> np.ndarray:
        """Model matrix for the label: face-flip + forward push + scale, shared
        by every entity kind (matches the original topic text chain). On top of
        the auto ``text_scale`` the user's baked absolute ``text_size`` multiplies,
        ``text_offset`` nudges the anchor, and ``text_rotation`` spins the text —
        all applied to the mesh in its OWN local frame, so rotation is about the
        centre of the text (the mesh is centred in x/y at its origin), not about
        the parent entity. Topics and assets behave identically."""
        ax, ay, az = self.label_anchor()
        dx, dy, dz = self.text_offset()
        rx, ry, rz = self.text_rotation()
        s = self.text_scale() * self.text_size()
        return (trs(position=(ax + dx, ay + dy, az + dz), rotation_euler=self.rotation())
                @ trs(rotation_euler=(0.0, math.pi, 0.0))
                @ trs(position=(0.0, 0.0, self.text_depth()))
                @ trs(rotation_euler=(rx, ry, rz))
                @ np.diag([s, s, s, 1.0]))

    # ------------------------------------------------------------------ light
    def may_have_light(self) -> bool:
        """Topics always may; assets only when one was attached at import."""
        return True

    def light_off(self) -> bool:
        return bool(self.get("light_off", False))

    def light_on(self) -> bool:
        return self.may_have_light() and not self.light_off()

    def set_light(self, on: bool) -> None:
        self["light_off"] = not bool(on)

    def toggle_light(self) -> bool:
        """Flip the light, returning the new on/off state. An asset with no
        light yet gains one instead of being silently switched off."""
        if self.kind == "asset" and not self.may_have_light():
            self["has_light"] = True
            self["light_off"] = False
            return True
        self.set_light(not self.light_on())
        return self.light_on()

    def light_position(self) -> tuple:
        x, y, z = self.position()
        return (x, y + TOPIC.light_offset[1], z + TOPIC.light_offset[2])

    def light_color(self) -> tuple:
        return tuple(float(c) * TOPIC.light_intensity for c in self.colors()["light"])

    # ------------------------------------------------------------------ colour
    def colors(self) -> dict:
        return component_colors(self)

    def set_color(self, kind: str, rgb) -> None:
        set_component_color(self, kind, rgb)

    def glitch(self) -> bool:
        return bool(self.get("glitch", False))

    # ------------------------------------------- notes / tags / documents
    # Additive knowledge fields (io/entity_meta.py owns shapes + caps). Every
    # entity kind inherits them: topics, GLB assets AND splat records.
    def notes(self) -> list:
        return entity_meta.read_notes(self)

    def set_notes(self, lines) -> None:
        entity_meta.write_notes(self, lines)

    def append_note(self, line: str) -> bool:
        """Add one explanation line (ignored when blank/duplicate/full)."""
        clean = entity_meta.norm_lines([line], 1, entity_meta.NOTE_MAX_CHARS)
        if not clean or clean[0] in self.notes():
            return False
        if len(self) and len(self.notes()) >= entity_meta.NOTES_MAX:
            return False
        self.set_notes(self.notes() + [clean[0]])
        return True

    def tags(self) -> list:
        return entity_meta.read_tags(self)

    def set_tags(self, tags) -> None:
        entity_meta.write_tags(self, tags)

    def add_tag(self, tag: str) -> bool:
        t = entity_meta._line(tag, entity_meta.TAG_MAX_CHARS).lstrip("#")
        if not t or t.casefold() in {x.casefold() for x in self.tags()}:
            return False
        if len(self.tags()) >= entity_meta.TAGS_MAX:
            return False
        self.set_tags(self.tags() + [t])
        return True

    def documents(self) -> list:
        return entity_meta.read_documents(self)

    def set_documents(self, docs) -> None:
        entity_meta.write_documents(self, docs)

    def attach_document(self, ref: str, name: str = "") -> bool:
        doc = entity_meta.norm_doc({"url" if "://" in str(ref) else "file": ref,
                                    "name": name} if name else ref)
        if not doc:
            return False
        got = self.documents()
        key = doc.get("url") or doc.get("file")
        if any((d.get("url") or d.get("file")) == key for d in got):
            return False
        self.set_documents(got + [doc])
        return True

    def detach_document(self, index: int) -> bool:
        got = self.documents()
        if not (0 <= index < len(got)):
            return False
        got.pop(index)
        self.set_documents(got)
        return True


class TopicEntity(SceneEntity):
    """A mind-map topic box. Reproduces the original text / light transforms
    exactly, so painting routes through the shared base with no visual change."""

    kind = "topic"

    def _box_y(self) -> float:
        return float(self.get("_box_y", TOPIC.box_y_offset))

    def position(self):
        p = self["pos"]
        return (float(p[0]), float(p[1]) + self._box_y(), float(p[2]))

    def rotation(self):
        return tuple(float(v) for v in self.get("rot", (0.0, 0.0, 0.0)))

    def size(self):
        return float(self["scale"][1])

    def text_depth(self):
        return float(self["scale"][2]) / 2.0 + 1.0

    def label_anchor(self):
        p = self["pos"]
        return (float(p[0]), float(p[1]) + self._box_y() + 0.16 * self.size(), float(p[2]))

    def light_position(self):
        p = self["pos"]
        return (float(p[0]), float(p[1]) + TOPIC.light_offset[1],
                float(p[2]) + TOPIC.light_offset[2])


class AssetEntity(SceneEntity):
    """An imported GLB. Its body centre / extent come from the world AABB the
    loader pump already derived (``center`` / ``half``); text + light float above
    that. Optional features are toggled by the import dialog and the t / c / l
    keys, exactly like a topic."""

    kind = "asset"

    def _center(self):
        c = self.get("center")
        # bounds_from_parts stores a numpy array — never truth-test it directly
        return (float(c[0]), float(c[1]), float(c[2])) if c is not None else None

    def _half(self):
        h = self.get("half")
        return (float(h[0]), float(h[1]), float(h[2])) if h is not None else (0.0, 0.0, 0.0)

    def position(self):
        c = self._center()
        return c if c is not None else (0.0, 0.0, 0.0)

    def rotation(self):
        tr = self.get("transform") or {}
        return tuple(float(v) for v in tr.get("rotation", (0.0, 0.0, 0.0)))

    def full_height(self):
        return 2.0 * self._half()[1]

    def size(self):
        return self.full_height()

    def text_depth(self):
        return 0.0

    def may_have_light(self):
        return bool(self.get("has_light", False))

    def label_anchor(self):
        cx, cy, cz = self.position()
        hy = self._half()[1]
        return (cx, cy + hy + max(4.0, hy * 0.08), cz)

    def light_position(self):
        cx, cy, cz = self.position()
        hy = self._half()[1]
        return (cx, cy + hy * 0.5, cz)

    def text_scale(self):
        # keep the label the same visual proportion as a topic's box label
        # (TOPIC.text_scale for a 100-unit-tall box), scaled to the model height.
        return max(0.02, TOPIC.text_scale * self.size() / 100.0)

    # ---- asset tone: brightness + gamma + contrast + saturation ------------
    TONE_KEYS = ("brightness", "gamma", "contrast", "saturation")

    def brightness(self) -> float:
        return float(self.get("brightness", 1.0))

    def set_brightness(self, b: float) -> None:
        self["brightness"] = max(0.0, float(b))

    def tone(self) -> tuple:
        """(brightness, gamma, contrast, saturation). Every component is
        NEUTRAL at 1.0, so scenes saved before the tone dialog — or entries
        missing any key — render exactly as they used to."""
        return tuple(float(self.get(k, 1.0)) for k in AssetEntity.TONE_KEYS)

    def set_tone(self, **kw) -> None:
        """Write tone sliders onto the entity dict; None values are skipped.
        gamma floors at 0.1 (pow's exponent guard); the rest clamp at 0."""
        for k, v in kw.items():
            if v is None:
                continue
            self[k] = max(0.1 if k == "gamma" else 0.0, float(v))

    def part_tint(self) -> tuple:
        """Multiplier applied to each GLB part's material colour: the Box colour
        tinted by the brightness scalar. White base + 1.0 => unchanged."""
        box = self.colors()["box"]
        br = self.brightness()
        return tuple(min(4.0, float(c) * br) for c in box)


def tone_vec(node) -> tuple:
    """(brightness, gamma, contrast, saturation) of any asset-node mapping —
    AssetEntity or plain dict (bundle chunk pseudo nodes). Missing keys read
    1.0 = neutral, so pre-tone scenes keep their old look."""
    return tuple(float(node.get(k, 1.0)) for k in AssetEntity.TONE_KEYS)
