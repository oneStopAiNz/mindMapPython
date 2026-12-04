"""mindmap — pure-native Python re-implementation of the sandbox2 MindMap app.

Modules
    spec_constants : numeric/behavioural values the app uses (originally recovered
                     from the deployed web app; docs/parity-spec.md is the
                     historical record — parity is no longer enforced, PLAN §12 D25)
    app            : PySide6 shell (window, keymap, popups).
    render         : moderngl engine (camera, materials, post-FX, gizmo, text).
    assets         : GLB loading pipeline, frustum culling, VRAM cache.
    io             : scene.json persistence + web-app compatibility.
"""

__version__ = "0.1.0"
