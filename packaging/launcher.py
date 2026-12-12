"""Frozen entry point for the MindMapApp exe.

Kept separate from mindmap.app.main so the package is imported once under its
real name (PyInstaller runs this file as __main__); main() parses argv as usual,
so the exe supports every CLI mode (--check, --screenshot, scene.json,
--export-html) exactly like `mindmapapp` does from source.
"""

import sys

from mindmap.app.main import main

if __name__ == "__main__":
    sys.exit(main())
