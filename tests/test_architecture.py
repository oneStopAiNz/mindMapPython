"""Architecture gate for this repo (adapted from a sibling project's gate).

The checks here are the conventions AGENTS.md promises, and must PASS:
- every Python module under src/, tests/ and scripts/ is < 500 lines,
  with a ratchet: files already over the limit are listed in DEBT below
  and may never grow past their recorded size; after splitting one,
  remove its entry (a resolved entry that fits must be deleted).
- no relative private-symbol imports inside the package
  (`from .sibling import _hidden` couples modules; shared code belongs
  in a public module).

Checks from the source project that intentionally do NOT apply here:
PySide6-only-through-facade (this app imports PySide6 directly by
design) and sibling-tab imports (no tab structure).
"""
from __future__ import annotations

import ast
from pathlib import Path

MAX_LINES = 500
ROOT = Path(__file__).resolve().parent.parent

SCOPED_DIRS = ("src", "tests", "scripts")

# Pre-existing violations: path -> line count recorded when the gate was
# added. Shrink these by splitting modules, then delete the entry.
DEBT: dict[str, int] = {
    # viewport_actions.py split its gizmo api into viewport_gizmo.py on
    # 2026-12-19 and is back under the 500-line limit (entry removed).
    "src/mindmap/app/window.py": 560,
    "tests/unit/test_html_export.py": 559,
}


def _project_files() -> list[Path]:
    files: list[Path] = []
    for d in SCOPED_DIRS:
        base = ROOT / d
        if not base.is_dir():
            continue
        files.extend(
            p for p in sorted(base.rglob("*.py"))
            if "__pycache__" not in p.parts
        )
    return files


def test_every_module_under_500_lines():
    over = []
    grown = []
    resolved = []
    for path in _project_files():
        try:
            n = len(path.read_text(encoding="utf-8").splitlines())
        except (OSError, UnicodeDecodeError):
            continue
        rel = path.relative_to(ROOT).as_posix()
        if rel in DEBT:
            if n > DEBT[rel]:
                grown.append(f"{rel}: {n} lines (debt cap {DEBT[rel]})")
            elif n <= MAX_LINES:
                resolved.append(f"{rel}: now {n} lines - remove it from DEBT")
        elif n > MAX_LINES:
            over.append(f"{rel}: {n}")
    msg = []
    if over:
        msg.append("over-long modules:\n" + "\n".join(over))
    if grown:
        msg.append("debt files grew past their cap:\n" + "\n".join(grown))
    if resolved:
        msg.append("debt cleared, list is stale:\n" + "\n".join(resolved))
    assert not msg, "\n".join(msg)


def test_no_private_cross_module_imports_in_package():
    bad = []
    for path in _project_files():
        tree = ast.parse(path.read_text(encoding="utf-8"), str(path))
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom) and node.level:
                for alias in node.names:
                    if alias.name.startswith("_") and \
                            not alias.name.startswith("__"):
                        rel = path.relative_to(ROOT).as_posix()
                        bad.append(f"{rel}: from "
                                   f"{chr(46) * node.level}"
                                   f"{node.module or ''} import {alias.name}")
    assert not bad, "private cross-module imports:\n" + "\n".join(sorted(bad))
