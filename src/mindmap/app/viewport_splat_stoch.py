"""Viewport integration of the experimental stochastic renderer (P6). Composed
into Viewport; opt-in via ``splat.stochastic`` / ``MINDMAP_SPLAT_STOCH=1`` (set on
``splat_stochastic`` at boot). The shipped sorted path is untouched when off.

Kept in its own module by the 500-line rule (viewport_splat_atlas.py is hot).
"""

from __future__ import annotations


class StochMixin:
    """Needs: ctx, _gpu_sorter, _atlas_mode(), _rt_fbo/_rt_tex/_rt_depth_tex,
    fog_enabled, asset_stats."""

    splat_stochastic = False        # set from config/env at startup (app/main.py)
    _stoch_renderer = None

    def _stoch_on(self) -> bool:
        """True when the experimental stochastic renderer should draw this frame
        (mode on, atlas draw path, GPU sorter present). Creates the renderer
        lazily on first use."""
        if not getattr(self, "splat_stochastic", False):
            return False
        if self._atlas_mode() != "draw" or self._gpu_sorter is None:
            return False
        if getattr(self, "_stoch_renderer", None) is None:
            from mindmap.config import splat_stochastic_samples
            from mindmap.render.splatstoch import StochRenderer
            self._stoch_renderer = StochRenderer(
                self.ctx, rest_samples=splat_stochastic_samples())
        return True

    def _stoch_sort(self, count, atlas, model, view, draw, cull, attr, base,
                    live=None, extra=()):
        """Sort-free compaction for the stochastic draw (prep bake + count +
        identity order; no radix)."""
        self._gpu_sorter.compact_only(
            count, atlas.tex[0], atlas.w[0], model, view, draw.buf_order, cull,
            indirect=draw.buf_cmd, live=live or draw.masks[0].buf, attr_tex=attr,
            w_attr=atlas.w_attr, rows=atlas.attr_rows, base=base,
            capacity=atlas.capacity, extra=extra)

    def _stoch_render(self, draw, atlas, view, mvp, model, vw, vh, focal, eye,
                      has_sh, tone, fade_ranges, refresh=False):
        """Stochastic pass + accumulate + composite into the scene RT (replaces
        AtlasDraw.draw). The caller ran compact_only (identity order + count)."""
        self._stoch_renderer.render(self, draw, atlas, view, mvp, model,
                                    vw, vh, focal, eye, has_sh, tone, fade_ranges,
                                    refresh=refresh)
        self.asset_stats["stoch_frames"] = getattr(self._stoch_renderer, "seed", 0)