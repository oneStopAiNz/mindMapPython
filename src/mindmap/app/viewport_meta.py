"""Knowledge-field (notes / tags / documents) helpers for the Viewport.

Split out so the entity-meta edit path + the hover badge live together and keep
the other viewport modules inside the 500-line limit. Composed into Viewport
(mindmap.app.viewport) as ``MetaMixin``. Topics, GLB assets AND splat records
all resolve through ``SceneEntity`` here — one code path for all three kinds.
"""

from __future__ import annotations

from mindmap.entities import AssetEntity, TopicEntity
from mindmap.io import entity_meta

from mindmap.app.history import record_edit


class MetaMixin:
    """Needs self.topics / self.asset_nodes / self.scene_dir / self.update()."""

    def entity_from_uid(self, uid):
        """(kind, entity) for a topic, asset/splat or imagePlane uid, or (None, None)."""
        if not uid:
            return None, None
        t = self._topic(uid)
        if t is not None:
            return "topic", t
        a = next((n for n in self.asset_nodes if n.get("uid") == uid), None)
        if a is not None:
            return "asset", a
        p = getattr(self, "image_plane", None)
        if p is not None and p.get("uid") == uid:
            return "plane", p
        return None, None

    def selected_entity(self):
        """Resolve the current selection to a (kind, entity) pair for the meta
        panel; fillers / links / empty selection return (None, None). Asset
        picks store the node itself (uid None), so resolve those by object."""
        sel = getattr(self, "_sel", None) or {}
        if sel.get("kind") == "asset" and sel.get("obj") is not None:
            return self.entity_from_uid(sel["obj"].get("uid"))
        return self.entity_from_uid(sel.get("uid"))

    @record_edit
    def set_entity_meta(self, uid, notes, tags, documents) -> bool:
        """Apply the meta panel's three lists to the entity with ``uid`` (any
        kind). Passing None for a field leaves it untouched; a list clears it.
        Asset/splat edits refresh the manifest so a save keeps them."""
        kind, ent = self.entity_from_uid(uid)
        if ent is None:
            return False
        if notes is not None:
            entity_meta.write_notes(ent, notes)
        if tags is not None:
            entity_meta.write_tags(ent, tags)
        if documents is not None:
            entity_meta.write_documents(ent, documents)
        if kind == "asset":
            try:
                self.asset_manifest = self.nodes_to_manifest()
            except AttributeError:
                pass
        self.update()
        return True

    def meta_badge(self, ent) -> str:
        """One-line summary of an entity's knowledge fields ('' when it has
        none) — the hover hint and status-bar read-out share this."""
        if not ent:
            return ""
        n = entity_meta.read_notes(ent)
        tg = entity_meta.read_tags(ent)
        dc = entity_meta.read_documents(ent)
        bits = []
        if n:
            bits.append(f"{len(n)} note{'s' if len(n) != 1 else ''}")
        if tg:
            shown = " · ".join("#" + t for t in tg[:3])
            bits.append(shown + (" …" if len(tg) > 3 else ""))
        if dc:
            bits.append(f"{len(dc)} doc{'s' if len(dc) != 1 else ''}")
        return "  |  ".join(bits)

    def hover_hint(self, x, y):
        """Status hint on hover: the §6.14 seekable-video note (unchanged) plus,
        for any topic/asset carrying knowledge fields, a badge listing note /
        tag / document counts. De-duped by the hint TEXT so moving between
        equally-hinted entities stays quiet and a change re-fires. NB pick()
        yields a topic UID but the asset node dict itself (§pick docstring)."""
        sel = self.pick(x, y)
        node = None
        if sel and sel[0] == "topic":
            node = self._topic(sel[1])
        elif sel and sel[0] == "asset" and isinstance(sel[1], dict):
            node = sel[1]
        hint = ""
        if node is not None:
            tsec = node.get("time")
            badge = self.meta_badge(node)
            if tsec is not None:
                from mindmap.ai.timecode import format_tc
                seek = f"seekable video topic [{format_tc(tsec)}] — double-click to play"
                hint = f"{seek}  |  {badge}" if badge else seek
            else:
                hint = badge
        if hint == getattr(self, "_hover_seek_hint", None):
            return None
        self._hover_seek_hint = hint
        return hint or None
