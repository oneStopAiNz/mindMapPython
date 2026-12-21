"""Post-build smoke: prove a --screenshot PNG really shows the app.

Why exit codes are not enough: a frozen GUI that dies (or boots a black
window) can still leave a 0 behind — or a 1 for the wrong reason. This gate
asserts the capture exists, parses, is big enough to be the viewport, and is
NOT a flat frame (all-black / all-one-colour = window up, GL dead).

Used by .github/workflows/release.yml after ``MindMapApp --screenshot`` on
each OS, and runnable by hand:

    python scripts/verify_shot.py dist/shot.png [min-width]
"""

from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageStat


def verdict(png: Path, min_width: int = 640) -> list[str]:
    """Return a list of failure messages ([] means the shot looks alive)."""
    problems: list[str] = []
    if not png.is_file():
        return [f"missing screenshot file: {png}"]
    if png.stat().st_size < 5_000:
        problems.append(f"screenshot is only {png.stat().st_size} bytes "
                        "(trivial/empty PNG)")
    try:
        img = Image.open(png).convert("RGB")
    except Exception as e:                       # noqa: BLE001 - report, not raise
        return problems + [f"PNG does not parse: {e}"]

    w, h = img.size
    if w < min_width or h < min_width // 2:
        problems.append(f"capture {w}x{h} smaller than {min_width}x"
                        f"{min_width // 2} (viewport never realised?)")

    st = ImageStat.Stat(img)
    # The app's scene is deliberately dark (night sky, navy grid) — mean alone
    # would fail a good frame. A dead GL path (clear colour, no geometry) is a
    # flat or near-flat image: low contrast everywhere. Contrast is the signal.
    peak_mean = max(st.mean)
    peak_std = max(st.stddev)
    if peak_std < 4.0:
        problems.append(f"frame is a flat colour (stddev {peak_std:.1f}, "
                        f"mean {[round(m) for m in st.mean]}) — no scene drawn")
    elif peak_mean < 20.0 and peak_std < 12.0:
        problems.append(f"frame is dark with almost no contrast (mean "
                        f"{[round(m) for m in st.mean]}, stddev "
                        f"{[round(s, 1) for s in st.stddev]}) — GL painted "
                        "only the clear colour?")
    return problems


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print(__doc__)
        return 2
    png = Path(argv[1])
    min_width = int(argv[2]) if len(argv) > 2 else 640
    problems = verdict(png, min_width)
    if problems:
        for p in problems:
            print(f"[verify_shot] FAIL: {p}")
        return 1
    img = Image.open(png)
    st = ImageStat.Stat(img.convert("RGB"))
    print(f"[verify_shot] OK: {png} {img.size[0]}x{img.size[1]} "
          f"(mean {[round(m) for m in st.mean]}, "
          f"stddev {[round(s, 1) for s in st.stddev]})")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
