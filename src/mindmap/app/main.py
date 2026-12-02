"""MindMapApp entry point.

Phases 0+ will grow the GUI here. Current behavior:
    mindmapapp [--check] [scene.json]
      --check  : headless self-test (deps import, data assets present, contract OK)
      scene    : path to a scene.json to open (later phases; stored for launch)
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path


def _data_root() -> Path:
    return Path(__file__).resolve().parent.parent / "data"


def check() -> int:
    ok = True
    try:
        import moderngl  # noqa: F401
        import numpy  # noqa: F401
        import pygltflib  # noqa: F401
        import trimesh  # noqa: F401
    except ImportError as e:
        print(f"[check] dependency missing: {e}")
        ok = False

    required = [
        "fonts/helvetiker_bold.typeface.json",
        "textures/grid.jpg",
        "icons/lightIcon.png", "icons/lightIcon_alpha.png",
        "icons/settingsIcon.png", "icons/settingsIcon_diff.png",
        "icons/colorPallette.png", "icons/colorPallette_alpha.png",
        "icons/backButton.png", "icons/backButton_alpha.png",
        "icons/typographyIcon.png", "icons/typographyIcon_alpha.png",
        "icons/dimensions.png", "icons/dimensions_alpha.png",
        "icons/home.svg",
    ]
    for rel in required:
        if not (_data_root() / rel).exists():
            print(f"[check] missing asset: {rel}")
            ok = False

    from mindmap.spec_constants import CAMERA, CONTROLS, TWEEN, WORLD
    assert CAMERA.fov == 60.0 and CONTROLS.damping_factor == 0.05
    assert TWEEN.settle_offset == (0.0, 100.0, -200.0)
    assert WORLD.fog_density_exp2 == 0.002

    print("[check] OK" if ok else "[check] FAILED")
    return 0 if ok else 1


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="mindmapapp")
    ap.add_argument("scene", nargs="?", help="scene.json to open")
    ap.add_argument("--check", action="store_true", help="headless self-test")
    args = ap.parse_args(argv)

    if args.check:
        return check()

    # GUI comes in Phase 0 spike; keep the seam obvious.
    print("MindMapApp: GUI bootstrap lands in Phase 0 (see PLAN.md §7). "
          "Use --check for the headless self-test.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
