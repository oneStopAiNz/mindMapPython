"""Diagnostic SSIM compare: our viewport capture vs a web golden.

Framing differs by design (web screenshot includes the Ionic header and has a
different aspect), so we crop the golden header band and resize. Filler
skylines are random per web boot UNLESS our capture loads a web-saved
scene.json (which persists the exact 1500 cubes) — the recommended comparison
mode is: capture with `main.py tests/compat/corpus/scene_boot.json`.

Usage: python scripts/compare_ssim.py ours.png golden.png [--header-crop 78]
"""

import sys
from pathlib import Path

import numpy as np
from PIL import Image


def _gray(img):
    return np.asarray(img.convert("L"), dtype=np.float64) / 255.0


def ssim(a, b, win=11):
    from numpy.lib.stride_tricks import sliding_window_view
    ga, gb = _gray(a), _gray(b)
    h = min(ga.shape[0], gb.shape[0])
    w = min(ga.shape[1], gb.shape[1])
    ga, gb = ga[:h, :w], gb[:h, :w]
    va = sliding_window_view(ga, (win, win))
    vb = sliding_window_view(gb, (win, win))
    mu_a, mu_b = va.mean(axis=(2, 3)), vb.mean(axis=(2, 3))
    sa = va.std(axis=(2, 3))
    sb = vb.std(axis=(2, 3))
    cov = ((va - mu_a[..., None, None]) * (vb - mu_b[..., None, None])).mean(axis=(2, 3))
    c1, c2 = 0.01 ** 2, 0.03 ** 2
    s = ((2 * mu_a * mu_b + c1) * (2 * cov + c2)) / \
        ((mu_a ** 2 + mu_b ** 2 + c1) * (sa ** 2 + sb ** 2 + c2))
    return float(s.mean())


def main():
    ours_p, gold_p = Path(sys.argv[1]), Path(sys.argv[2])
    crop = 78
    if "--header-crop" in sys.argv:
        crop = int(sys.argv[sys.argv.index("--header-crop") + 1])
    ours = Image.open(ours_p).convert("RGB")
    gold = Image.open(gold_p).convert("RGB").crop((0, crop, gold_size := Image.open(gold_p).size[0],
                                                   Image.open(gold_p).size[1]))
    gold = gold.resize(ours.size)
    print("SSIM =", round(ssim(ours, gold), 4), "(diagnostic; <0.97 expected until "
          "lighting/material calibration + framing harness in Phase 13)")


if __name__ == "__main__":
    main()
