"""Viewport view-settings layer: fog state, clip-plane/focal record, hooks.

Split out of app/viewport_paint.py on 2026-12-26 (the Camera-menu persistence
work pushed that module past the 500-line gate); composed into Viewport as
ViewMixin. Everything the Camera menu and scene.json's `camera_view` record
touch lives here; the paint pass only calls _apply_fog_uniform() per frame.

The fog attributes mirror render/fog.py's uniform set and default to the spec
constants, so a scene without the record renders exactly the pre-feature
black exp2 look. Like the clip planes they are render settings — never undo
steps — but they persist with the scene (io/scene_json.norm_camera_view).
"""

from __future__ import annotations

from mindmap.render.fog import fog_signature, set_fog_uniforms
from mindmap.spec_constants import CAMERA

# Fog shaping bounds (Camera ▸ Fog Settings…, app/fog_dialog.py): generous
# guards — the dialog's sliders sit inside these. min == max distance is legal
# (a hard fog wall); u_fog_max <= u_fog_min only means "no cap" when max == 0.
FOG_CLAMPS = {
    "fog_color": lambda v: tuple(max(0.0, min(1.0, float(x))) for x in tuple(v)[:3]),
    "fog_density": lambda v: max(0.0, min(1.0, float(v))),
    "fog_falloff": lambda v: max(0.05, min(8.0, float(v))),
    "fog_opacity": lambda v: max(0.0, min(1.0, float(v))),
    "fog_min_distance": lambda v: max(0.0, min(20000.0, float(v))),
    "fog_max_distance": lambda v: max(0.0, min(20000.0, float(v))),
}


class ViewMixin:
    """Mixed into Viewport; needs the fog_* attributes (app/viewport.py),
    self.camera, self.p_* programs and self.update."""

    # ------------------------------------------------------------------ painting
    def _apply_fog_uniform(self):
        """Camera ▸ Black Fog + Fog Settings: the whole fog uniform set
        (render/fog.py) gates the depth fade in the six fragment programs that
        apply it (topics, text, links/arrows, ground, GLB textures, splats).
        Written from paintGL only — the context must be current (D24) — and
        skipped while the fog state is unchanged. The baked spec constants are
        gone since 2026-12-26: dialog edits retint/reshape the fog live, with
        no shader rebuild. Programs that never receive the uniforms (diag
        scripts) compile with them at zero — density 0 there means an
        unfogged diagnostic render."""
        sig = fog_signature(self)
        if sig == getattr(self, "_fog_sig", None):
            return
        self._fog_sig = sig
        for p in (self.p_lambert, self.p_text, self.p_basic, self.p_ground,
                  self.p_tex, self.p_splat,
                  getattr(self, "p_splat_attr", None)):
            if p is not None:
                set_fog_uniforms(p, self)

    def set_fog(self, enabled: bool) -> bool:
        """Flip the black fog; the paint pass applies the uniforms, then
        updates. Returns the new state (menu checkables sync on it)."""
        self.fog_enabled = bool(enabled)
        self.update()
        self._view_changed()
        return self.fog_enabled

    # ---- fog shaping (Camera ▸ Fog Settings…, app/fog_dialog.py) --------------
    def set_fog_attr(self, name: str, value) -> float | tuple:
        """Set one fog shape attribute (clamped). A render setting like the
        on/off gate: never an undo step. paint applies the new uniforms."""
        v = FOG_CLAMPS[name](value)
        setattr(self, name, v)
        self.update()
        return v

    def fog_settings(self) -> dict:
        """The live fog state in the scene.json `camera_view.fog` shape."""
        return {"enabled": bool(self.fog_enabled),
                "color": [float(c) for c in self.fog_color],
                "density": float(self.fog_density),
                "falloff": float(self.fog_falloff),
                "opacity": float(self.fog_opacity),
                "min_distance": float(self.fog_min_distance),
                "max_distance": float(self.fog_max_distance)}

    def apply_fog_settings(self, d: dict) -> dict:
        """Bulk-apply a (scene-loaded) fog record; clamps through the shared
        table but defers repaint to one update. Missing keys keep their live
        values; a full record (io/scene_json.norm_fog) is the norm on load.
        Returns the effective dict."""
        self.fog_enabled = bool(d.get("enabled", self.fog_enabled))
        for key, attr in (("color", "fog_color"), ("density", "fog_density"),
                          ("falloff", "fog_falloff"), ("opacity", "fog_opacity"),
                          ("min_distance", "fog_min_distance"),
                          ("max_distance", "fog_max_distance")):
            if key in d:
                setattr(self, attr, FOG_CLAMPS[attr](d[key]))
        self.update()
        self._view_changed()
        return self.fog_settings()

    def _view_changed(self):
        """Notify the shell that camera/fog render settings moved outside a
        menu click (scene load, dialog enable flips) so it can re-tick the
        Camera menu and re-sync open dialogs. Plain attribute hook, like
        on_history in app/history.py."""
        cb = getattr(self, "on_view_settings", None)
        if cb is not None:
            try:
                cb()
            except Exception:                       # noqa: BLE001 — UI glue
                pass

    def camera_view_state(self) -> dict:
        """The scene.json `camera_view` record read off the live camera + fog
        (io/scene_json.norm_camera_view sanitises; save_state embeds it)."""
        c = self.camera
        return {"near": float(c.near), "far": float(c.far),
                "fov": float(getattr(c, "fov", CAMERA.fov)),
                "fog": self.fog_settings()}

    # ---- focal length (the clipping dialog's third slider) --------------------
    def set_focal_length(self, focal_mm: float) -> tuple[float, float]:
        """The clipping dialog's Focal length slider: vertical 35mm-equivalent
        mm -> camera.fov. Returns the effective (fov_deg, focal_mm) pair."""
        eff = self.camera.set_focal_length(focal_mm)
        self.update()
        return eff

    def set_fov(self, fov_deg: float) -> float:
        """Direct vertical FOV route (scene load, snapshot replay, Reset)."""
        eff = self.camera.set_fov(fov_deg)
        self.update()
        return eff
