"""Single-file splat captures inside the global atlas.

A lone ``.ply``/``.splat`` keeps its private GPU record. As soon as a scene
shows two or more splat assets (another capture, or a LOD bundle), each capture
gets a slot range in the shared atlas instead, so the global sort can put the
splats of all assets into one depth order (viewport_splat_atlas_draw.py).

Two copies of one file are two records: the sort keeps one depth per slot, and
each copy has its own transform.
"""

from __future__ import annotations

from mindmap.app.splat_atlas_mode import atlas_key

#: share of the atlas whole captures may take next to a LOD bundle, which needs
#: the rest for its levels / in a scene of captures only
SOLO_SHARE_BUNDLE, SOLO_SHARE = 0.5, 0.95


def admit(sizes, room: int) -> set:
    """Keys of ``{key: splats}`` that go into the atlas: smallest first while
    they fit in ``room``. One giant capture must not push out small ones."""
    out = set()
    for key, n in sorted(sizes.items(), key=lambda kv: (kv[1], str(kv[0]))):
        if n > room:
            break
        room -= n
        out.add(key)
    return out


class SplatSoloMixin:
    """State: ``_atlas_solo`` ({id(node): node} the atlas owns this paint)."""

    _atlas_solo = {}                # replaced, never mutated in place

    def _is_solo(self, node) -> bool:
        return id(node) in self._atlas_solo

    def _solo_feed(self, nodes, frame: int, feed, mode: str) -> None:
        """Pick, place and queue this paint's captures (called by the mirror
        before any bundle record, so they cannot be evicted by one)."""
        atlas = self._atlas
        self._atlas_solo = {}
        atlas.reserved = 0
        solos = {atlas_key(n): n for n in nodes if not n.get("_bundle")
                 and self._splat_payloads.get(n.get("sha")) is not None}
        if mode != "draw" or not solos or getattr(self, "_gpu_sorter", None) is None:
            return
        files = {n.get("file") for n in self.asset_nodes
                 if n.get("kind") == "splat" and n.get("visible", True)}
        bundles = sum(1 for f, st in self._splat_bundles.items()
                      if f in files and st.complete())
        if len(solos) + bundles < 2:
            return
        sizes = {k: int(self._splat_payloads[n["sha"]]["n"]) for k, n in solos.items()}
        share = SOLO_SHARE_BUNDLE if bundles else SOLO_SHARE
        picked = admit(sizes, int(share * atlas.capacity))
        owned = {}
        # resident ones first: stamping them keeps make_room off their slots
        for key in sorted(picked, key=lambda k: (k not in atlas.atlas, str(k))):
            if key not in atlas.atlas and not atlas.atlas.make_room(sizes[key], frame):
                continue                        # stays on its private record
            node = solos[key]
            feed(key, self._splat_payloads[node["sha"]], False)
            if key in atlas.atlas:
                owned[id(node)] = node
                atlas.reserved += sizes[key]
        self._atlas_solo = owned

    def _solo_progress(self) -> None:
        """Upload fraction for the loading display; a finished capture gives its
        private GPU copy back."""
        atlas = self._atlas
        for node in self._atlas_solo.values():
            key = atlas_key(node)
            if atlas.ready(key):
                self._splat_gpu.drop(node["sha"])
            done, n = atlas._rec[key]
            self.asset_stats["splat_upload"] = round(done / max(1, n), 3)

    def _solo_settled(self) -> bool:
        return all(self._atlas.ready(atlas_key(n)) for n in self._atlas_solo.values()
                   if n.get("visible", True) and any(n is a for a in self.asset_nodes))

    def _atlas_owns(self, node) -> bool:
        """True when the paint loop must not give this node a private record:
        bundle chunks in draw mode, and captures the atlas has or is receiving.
        A capture that is already drawable privately keeps drawing that way
        until its atlas copy is complete, so adding an asset never blinks."""
        if node.get("_bundle"):
            return self._atlas_mode() == "draw"
        if not self._is_solo(node):
            return False
        if self._atlas.ready(atlas_key(node)):
            return True
        e = self._splat_gpu.entries.get(node["sha"])
        return not (e is not None and e["resident"] and e["rec"] is not None
                    and e["rec"].ready)
