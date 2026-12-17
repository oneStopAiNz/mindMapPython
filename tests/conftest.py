import os
import sys
from pathlib import Path

# Allow running tests without installing the package (editable install is preferred).
SRC = Path(__file__).resolve().parent.parent / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

# The splat atlas draw mode (P1, .opencode/plan/redesignSplatRender.md) must be
# an explicit per-test choice, never an accident of the developer's local
# config/mindmap.json: this pin forces the classic per-record path. Tests that
# exercise atlas behaviour set Viewport._atlas_active ("draw"/"check") directly.
os.environ.setdefault("MINDMAP_SPLAT_ATLAS", "off")
