"""Cut the coin, the energy ball, the wand and the gift out of the original artwork.

Author: Vu Le Minh

The source sheets are JPEGs: several drawings per sheet, a pale background and
a baked ground shadow. Every drawing has a closed dark outline, so the
background is flood-filled from the border and stops at the outline.

Usage:  python tools/cut_assets.py [path/to/Origins]
Needs:  Pillow, numpy and scipy.
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

ROOT = Path(__file__).resolve().parent.parent
SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "Origins"
OUT = ROOT / "public" / "assets"

# name: (sheet, crop box as fractions of the sheet, output height, keep only the biggest piece)
SPRITES = {
    "energy": ("buff", (0.06, 0.32, 0.175, 0.67), 120, True),
    "wand": ("buff", (0.43, 0.32, 0.58, 0.67), 120, True),
    "gift": ("buff", (0.60, 0.34, 0.77, 0.67), 120, True),
    "coin": ("buff", (0.79, 0.36, 0.95, 0.65), 90, True),
}


def pale(rgb):
    """Background, paper texture and beige shadow: light and nearly grey."""
    rgb = rgb.astype(int)
    hi, lo = rgb.max(2), rgb.min(2)
    return (lo > 165) & (hi - lo < 48)


def reachable(allowed, seeds):
    labels, _ = ndi.label(allowed)
    hit = np.unique(labels[seeds & allowed])
    return np.isin(labels, hit[hit > 0])


def border(shape):
    b = np.zeros(shape, bool)
    b[[0, -1], :] = True
    b[:, [0, -1]] = True
    return b


def finish(rgb, solid, height, name):
    solid = ndi.binary_erosion(solid, iterations=2)
    ys, xs = np.where(solid)
    box = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
    # Premultiply so the pale background cannot bleed into the edge when shrinking.
    a = solid.astype(np.float32)[..., None]
    pm = np.dstack([rgb * a, a * 255]).astype(np.uint8)
    im = Image.fromarray(pm, "RGBa").crop(box)
    w = max(1, round(im.width * height / im.height))
    im = im.resize((w, height), Image.LANCZOS).convert("RGBA")
    im.save(OUT / f"{name}.png", optimize=True)
    print(f"{name:10} {im.size}")


def cut(name, sheet, frac, height, biggest):
    im = Image.open(SRC / "Chars" / f"{sheet}.jpeg").convert("RGB")
    w, h = im.size
    im = im.crop((int(frac[0] * w), int(frac[1] * h), int(frac[2] * w), int(frac[3] * h)))
    rgb = np.asarray(im)
    air = pale(rgb)
    solid = ~reachable(air, border(rgb.shape[:2]))
    if biggest:
        labels, n = ndi.label(solid)
        sizes = ndi.sum(solid, labels, range(1, n + 1))
        solid = labels == (int(np.argmax(sizes)) + 1)
    finish(rgb, solid, height, name)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(max_workers=4) as pool:
        jobs = [pool.submit(cut, key, *spec) for key, spec in SPRITES.items()]
        for job in jobs:
            job.result()
