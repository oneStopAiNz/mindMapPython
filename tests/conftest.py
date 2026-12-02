import sys
from pathlib import Path

# Allow running tests without installing the package (editable install is preferred).
SRC = Path(__file__).resolve().parent.parent / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))
