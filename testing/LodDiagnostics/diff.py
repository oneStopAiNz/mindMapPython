"""Pixel diff for the two LodDiagnostics frames (full.png vs lod.png).

Usage:  .\\.venv\\Scripts\\python.exe testing\\LodDiagnostics\\diff.py [a.png b.png]

Prints MAE / PSNR / SSIM plus a per-band breakdown (the frame is where the
LOD ramp should keep sharpness: a block stuck coarse shows as a soft region),
and writes diff_heat.png (amplified |a-b|) next to the images.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "scripts"))
from compare_ssim import ssim                                   # noqa: E402


def main(a: str, b: str):
    ia, ib = Image.open(a).convert("RGB"), Image.open(b).convert("RGB")
    if ia.size != ib.size:
        ib = ib.resize(ia.size)
    A = np.asarray(ia, "f8") / 255.0
    B = np.asarray(ib, "f8") / 255.0
    d = np.abs(A - B).mean(2)
    mse = float(((A - B) ** 2).mean())
    print(f"image      : {ia.size[0]}x{ia.size[1]}")
    print(f"MAE        : {d.mean() * 255:.3f} / 255")
    print(f"PSNR       : {float('inf') if mse == 0 else -10 * np.log10(mse):.2f} dB")
    print(f"SSIM(gray) : {ssim(ia, ib):.4f}")
    print(f"max |diff| : {d.max() * 255:.1f} / 255   (>0.2 diff on {100 * (d > 0.2).mean():.2f}% of px)")
    h, w = d.shape
    for r in range(4):                                        # 4x4 region grid
        for c in range(4):
            band = d[r * h // 4:(r + 1) * h // 4, c * w // 4:(c + 1) * w // 4]
            flag = " <-- different" if band.mean() > 0.02 else ""
            print(f"  region {r}{c}: mean|d| {band.mean() * 255:6.2f}{flag}")
    out = Path(a).parent / "diff_heat.png"
    heat = np.clip(d * 6.0, 0, 1)
    Image.fromarray((heat * 255).astype(np.uint8)).save(out)
    print(f"heat       : {out}")


if __name__ == "__main__":
    argv = sys.argv[1:] or [str(HERE / "full.png"), str(HERE / "lod.png")]
    main(argv[0], argv[1])
