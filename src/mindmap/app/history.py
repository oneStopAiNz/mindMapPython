"""Undo/redo history for scene edits — snapshot stacks mixed into Viewport.

Phase 14. Design:

  * One entry per USER GESTURE, not per primitive mutation. ``begin_edit()`` /
    ``end_edit()`` open/close an edit scope; nested scopes collapse into the
    outermost one (depth guard), so a compound gesture — the §7.8 filler→topic
    conversion (delete + add + text), an asset import with its annotation
    prompts, a gizmo drag — records a single undo step.
  * The recorded state is a deep-copy SNAPSHOT of the editable scene (topics,
    links, filler cubes, asset nodes) plus a selection descriptor. No
    per-command inverse math to get wrong: deletion, movement, rotation,
    scaling, text edits, colours and lights all undo uniformly.
  * ``end_edit(commit=True)`` only pushes when a fingerprint of the
    USER-VISIBLE fields changed since ``begin_edit``. Clicking a gizmo handle
    without moving it, or closing a popup with Esc, records nothing. Derived
    pump fields (asset state/sha/center/half, tour indices) are excluded so a
    background GLB load never counts as an edit.
  * Snapshots are never aliased to live dicts (deep-copied on BOTH push and
    restore), so in-place gizmo drags can't corrupt the stack.
  * GL discipline (D24): undo/redo create and release no GL objects outside a
    GL callback. Restore swaps in fresh dict copies, moves the text cache to
    ``_text_gc`` and sets the link/filler dirty flags; the next paintGL does
    all the churn, exactly like ``load_state`` does.
"""

from __future__ import annotations

import copy
import functools

HISTORY_LIMIT = 64

# Fingerprint fields: the user-editable state per scene object. Anything
# derived at runtime (asset center/half/sha/state, childViewIndex, ...) is
# deliberately absent — undo must not see pump traffic as an edit.
_TOPIC_FP = ("uid", "pos", "rot", "scale", "message", "color", "overrides",
             "light_off", "glitch", "visible", "locked", "text_size",
             "text_offset",
             "text_rotation", "_box_y", "spawn", "light_intensity", "subscene",
             "notes", "tags", "documents")
_ASSET_FP = ("uid", "file", "name", "transform", "visible", "locked",
             "cullable",
             "message", "has_light", "light_off", "brightness", "gamma",
             "contrast", "saturation", "text_size",
             "text_offset", "text_rotation", "color", "overrides", "subscene",
             "notes", "tags", "documents")
_CUBE_FP = ("pos", "rot", "scale", "_box_y")


def _dig(v):
    """Comparable plain form: numpy -> list, dict -> key-sorted tuple, scalars
    via repr (so int/float forms of the same number don't false-positive)."""
    if isinstance(v, dict):
        return tuple(sorted((k, _dig(x)) for k, x in v.items()))
    if isinstance(v, (list, tuple)):
        return tuple(_dig(x) for x in v)
    if hasattr(v, "tolist"):
        return _dig(v.tolist())
    return repr(v)


def _fp(d, keys) -> tuple:
    return tuple(_dig(d.get(k)) for k in keys)


def _plane_fp(p):
    """imagePlane record fingerprint (None = no plane): identity + file +
    visibility + opacity, so add/replace/remove/hide/opacity each flip the
    scene fingerprint and earn their undo step (app/image_plane.py)."""
    if p is None:
        return None
    try:
        op = round(float(p.get("opacity", 0.5)), 4)
    except (TypeError, ValueError):
        op = None
    return (str(p.get("uid")), str(p.get("file")), bool(p.get("visible", True)), op)


def record_edit(fn):
    """Decorator for viewport actions that ARE one user edit (add/delete/
    duplicate/link/light/message/import/annotate). Nested decorated calls
    collapse into the outer scope via begin/end's depth guard."""
    @functools.wraps(fn)
    def wrapper(self, *args, **kwargs):
        self.begin_edit()
        try:
            out = fn(self, *args, **kwargs)
        except BaseException:
            self.end_edit(commit=False)
            raise
        self.end_edit(commit=True)
        return out
    return wrapper


class HistoryMixin:
    """Viewport undo/redo; needs self.topics/links/fillers/asset_nodes/_sel
    plus the paint dirty flags (all real Viewports have them). Stubs without
    hist_init() degrade to no-ops instead of crashing."""

    def hist_init(self):
        self.undo_stack: list[dict] = []
        self.redo_stack: list[dict] = []
        self._hist_depth = 0
        self._hist_pending: tuple | None = None
        self.on_history = None               # window wires menu sync here

    # ------------------------------------------------------------- capturing
    def _fingerprint(self) -> tuple:
        return (
            tuple(_fp(t, _TOPIC_FP) for t in self.topics),
            tuple(sorted((str(l.get("a")), str(l.get("b")), _dig(l.get("helper")))
                       for l in self.links)),
            tuple((_dig(c.get("gridPoint")), _dig(c.get("colors")),
                   tuple(_fp(q, _CUBE_FP) for q in c.get("cubes", [])))
                  for c in self.fillers),
            tuple(_fp(n, _ASSET_FP) for n in self.asset_nodes),
            _plane_fp(getattr(self, "image_plane", None)),
        )

    def _selection_desc(self) -> dict:
        s = getattr(self, "_sel", None) or {}
        kind, obj = s.get("kind"), s.get("obj")
        link = None
        if kind == "link" and obj is not None:
            idx = next((i for i, l in enumerate(getattr(self, "links", ()))
                        if l is obj), 0)
            link = [str(obj.get("a")), str(obj.get("b")), idx]
        return {"kind": kind,
                "uid": s.get("uid") if kind == "topic" else None,
                "asset_uid": obj.get("uid") if kind == "asset" and obj is not None else None,
                "plane_uid": s.get("uid") if kind == "plane" else None,
                "zone_uid": s.get("uid") if kind == "zone" else None,
                "filler": list(s["filler"]) if s.get("filler") else None,
                "link": link}

    def _snapshot(self) -> dict:
        return {"topics": copy.deepcopy(list(self.topics)),
                "links": copy.deepcopy(list(self.links)),
                "fillers": copy.deepcopy(self.fillers),
                "asset_nodes": copy.deepcopy(list(self.asset_nodes)),
                # imagePlane (app/image_plane.py): one record dict or None
                "image_plane": copy.deepcopy(getattr(self, "image_plane", None)),
                "sel": self._selection_desc()}

    # --------------------------------------------------------------- scoping
    def begin_edit(self):
        """Open an undo scope; only the outermost call takes the snapshot."""
        if getattr(self, "_hist_depth", None) is None:
            return
        if self._hist_depth == 0:
            self._hist_pending = (self._snapshot(), self._fingerprint())
        self._hist_depth += 1

    def end_edit(self, commit: bool = True):
        """Close a scope. The outermost one pushes the pending snapshot only
        if the user-visible scene actually changed (and ``commit``)."""
        if getattr(self, "_hist_depth", None) is None or self._hist_depth == 0:
            return
        self._hist_depth -= 1
        if self._hist_depth > 0:
            return
        pending, fp0 = self._hist_pending or (None, None)
        self._hist_pending = None
        if commit and pending is not None and self._fingerprint() != fp0:
            self.undo_stack.append(pending)
            if len(self.undo_stack) > HISTORY_LIMIT:
                del self.undo_stack[:-HISTORY_LIMIT]
            self.redo_stack.clear()
            self._history_notify()

    def clear_history(self):
        """Scene load starts a fresh document — undoing across a load is
        never what the user means."""
        self.undo_stack = []
        self.redo_stack = []
        self._hist_pending = None
        self._hist_depth = 0
        self._history_notify()

    # ------------------------------------------------------------ undo / redo
    def can_undo(self) -> bool:
        return bool(getattr(self, "undo_stack", None))

    def can_redo(self) -> bool:
        return bool(getattr(self, "redo_stack", None))

    def undo(self) -> bool:
        if not self.can_undo() or getattr(self, "_hist_depth", 0) > 0:
            return False          # refuse mid-gesture / while a popup edit is open
        snap = self.undo_stack.pop()
        self.redo_stack.append(self._snapshot())
        self._restore(snap)
        self._history_notify()
        return True

    def redo(self) -> bool:
        if not self.can_redo() or getattr(self, "_hist_depth", 0) > 0:
            return False
        snap = self.redo_stack.pop()
        self.undo_stack.append(self._snapshot())
        self._restore(snap)
        self._history_notify()
        return True

    # -------------------------------------------------------------- restore
    def _restore(self, snap: dict):
        # fresh copies for the live scene — the stack entry must stay pristine
        self.topics = copy.deepcopy(snap["topics"])
        self.links = copy.deepcopy(snap["links"])
        self.fillers = copy.deepcopy(snap["fillers"])
        self.asset_nodes = copy.deepcopy(snap["asset_nodes"])
        # imagePlane: assigning the (possibly None) record flips the paint pass;
        # the uid-keyed texture cache reloads itself in _paint_planes.
        if hasattr(self, "image_plane"):
            self.image_plane = copy.deepcopy(snap.get("image_plane"))
        self.asset_manifest = self.nodes_to_manifest() if self.asset_nodes else []
        self.nodes_selected = []
        # a restored pending node may have missed its pump slot (undo right
        # after an import) — re-queue its file so the loader finishes it
        for node in self.asset_nodes:
            f = node.get("file")
            if node.get("state") != "ready" and f:
                if node.get("kind") == "splat":
                    self._splat_enqueue(f)
                elif f not in self._asset_queue:
                    self._asset_queue.append(f)
        self._asset_pending_sync()
        # text meshes cache by uid; every entry may now be stale. Buffers are
        # QUEUED for release, not released here (context is not current, D24).
        for _m0, vb, nb in list(getattr(self, "_text_cache", {}).values()):
            self._text_gc.append((vb, nb))
        self._text_cache.clear()
        self._links_dirty = True
        self._filler_dirty = "all"
        self._restore_selection(snap.get("sel"))
        self.update()

    def _restore_selection(self, desc):
        if not desc:
            return
        kind = desc.get("kind")
        if kind == "topic" and desc.get("uid"):
            t = self._topic(desc["uid"])
            if t is not None:
                self._set_selection("topic", t, desc["uid"], None)
                return
        elif kind == "asset" and desc.get("asset_uid"):
            from mindmap.render.gizmo import TransformAdapter
            node = next((n for n in self.asset_nodes
                         if n.get("uid") == desc["asset_uid"]), None)
            if node is not None:
                self._set_selection("asset", node, None, None,
                                    adapter=TransformAdapter(node))
                return
        elif kind == "plane" and desc.get("plane_uid"):
            p = getattr(self, "image_plane", None)
            if p is not None and p.get("uid") == desc["plane_uid"]:
                self._set_selection("plane", None, desc["plane_uid"], None)
                return
        elif kind == "zone" and desc.get("zone_uid"):
            from mindmap.render.sceneops import ZoneAdapter
            z = next((r for r in (getattr(self, "triggers", None) or [])
                      if isinstance(r, dict)
                      and r.get("uid") == desc["zone_uid"]
                      and (r.get("on") or {}).get("event")
                      in ("zone", "click.zone")), None)
            if z is not None:
                self._zone_sel = desc["zone_uid"]
                self._set_selection("zone", z, desc["zone_uid"], None,
                                    adapter=ZoneAdapter(z))
                return
        elif kind == "filler" and desc.get("filler"):
            ci, idx = desc["filler"]
            try:
                obj = self.fillers[ci]["cubes"][idx]
            except (IndexError, KeyError, TypeError):
                obj = None
            if obj is not None:
                self._set_selection("filler", obj, None, (ci, idx))
                return
        elif kind == "link" and desc.get("link"):
            a, b, idx = desc["link"]
            cand = [l for l in self.links if str(l.get("a")) == a and str(l.get("b")) == b]
            if cand:
                lk = cand[min(idx, len(cand) - 1)]
                self._set_selection("link", lk, None, None, adapter=self._link_adapter(lk))
                return
        self._set_selection(None, None, None, None)

    def _history_notify(self):
        cb = getattr(self, "on_history", None)
        if cb is not None:
            cb()
