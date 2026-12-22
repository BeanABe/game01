"""Cut game sprites out of the original artwork.

Author: Vu Le Minh

The source sheets are JPEGs: several drawings per sheet, a pale background and
a baked ground shadow. Every drawing has a closed dark outline, so the
background is flood-filled from the border and stops at the outline.

Usage:  python tools/cut_assets.py [path/to/Origins]
Needs:  Pillow, numpy, scipy, and pdfimages (Poppler) for the house picture.
"""
import subprocess
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

ROOT = Path(__file__).resolve().parent.parent
SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "Origins"
OUT = ROOT / "public" / "assets"

# name: (sheet, crop box as fractions of the sheet, output height, keep only the biggest piece)
SPRITES = {
    "bean": ("boy02", (0, 0, 1, 1), 200, True),
    "bean-big": ("boy02", (0, 0, 1, 1), 440, True),
    "be": ("girl02", (0, 0, 1, 1), 200, True),
    "be-big": ("girl02", (0, 0, 1, 1), 440, True),
    "dog": ("enemy02", (0.04, 0.40, 0.275, 0.85), 130, True),
    "cat": ("enemy02", (0.28, 0.40, 0.505, 0.85), 130, True),
    "blaster": ("weapons", (0.04, 0.10, 0.30, 0.48), 120, True),
    "sprinkler": ("defense", (0.24, 0.28, 0.48, 0.78), 180, True),
    "milk": ("buff", (0.23, 0.30, 0.39, 0.67), 120, True),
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
    solid = ~reachable(pale(rgb), border(rgb.shape[:2]))
    if biggest:
        labels, n = ndi.label(solid)
        sizes = ndi.sum(solid, labels, range(1, n + 1))
        solid = labels == (int(np.argmax(sizes)) + 1)
    finish(rgb, solid, height, name)


# Loose outline around the house on the brief's cover picture (1344 x 756).
HOUSE = [(320, 240), (386, 206), (382, 162), (361, 156), (362, 138), (440, 108), (574, 46), (592, 48),
         (672, 146), (651, 160), (651, 228), (702, 264), (688, 278), (688, 366), (632, 392), (570, 424),
         (536, 408), (518, 416), (470, 404), (455, 398), (402, 370), (376, 364), (341, 342), (341, 250),
         (322, 246)]


def cut_house():
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(["pdfimages", "-j", "-f", "1", "-l", "1", str(SRC / "guide.pdf"), f"{tmp}/cover"], check=True)
        rgb = np.asarray(Image.open(next(Path(tmp).glob("cover-*"))).convert("RGB"))
    area = Image.new("1", (rgb.shape[1], rgb.shape[0]))
    ImageDraw.Draw(area).polygon(HOUSE, fill=1)
    area = np.asarray(area)
    c = rgb.astype(int)
    grass = (c[..., 1] > c[..., 0] + 8) & (c[..., 1] > c[..., 2] + 30)
    # Only the upper half touches the pale paper; lower down, pale means wall or air conditioner.
    sky = pale(rgb) & (np.arange(rgb.shape[0])[:, None] < 235)
    outside = reachable(sky | grass | ~area, ~area)
    solid = ndi.binary_opening(area & ~outside, iterations=1)
    labels, n = ndi.label(solid)
    solid = labels == (int(np.argmax(ndi.sum(solid, labels, range(1, n + 1)))) + 1)
    ys = np.where(solid)[0]
    finish(rgb, solid, int(ys.max() - ys.min()), "house")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(max_workers=4) as pool:
        jobs = [pool.submit(cut, key, *spec) for key, spec in SPRITES.items()] + [pool.submit(cut_house)]
        for job in jobs:
            job.result()
