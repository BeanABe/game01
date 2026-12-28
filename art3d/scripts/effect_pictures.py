# Author: Vu Le Minh
"""Makes the pictures that lie on the grass, from drawings on a magenta background:
python art3d/scripts/effect_pictures.py <folder with the drawings> [names of the pictures to make]
Marks and splats become squares, the arrow lane and the furrow become one tile that repeats without a seam."""
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

FROM = Path(sys.argv[1])
ONLY = sys.argv[2:]
TO = Path(__file__).resolve().parents[2] / 'public' / 'assets' / 'effects'
TO.mkdir(parents=True, exist_ok=True)
# How the name of each drawing begins, and what it becomes.
NAMES = {
    'mark-danger': 'Glowing danger', 'crack': 'Cartoon earth', 'lane-arrows': 'Glowing rightward', 'lane-track': 'Top-down',
    'splat-cream': 'Whipped', 'splat-peel': 'Squashed banana', 'splat-flame': 'Magic blue', 'splat-paint': 'Bright green', 'splat-icicle': 'Shattered ice',
    'splat-snowball': 'Snowball', 'splat-water': 'Turquoise', 'splat-fish': 'Cute fish',
}
# One drawing with six pictures: three beside each other, two rows.
SHEET, CELLS = 'Six playful', ('splat-soup', 'splat-tomato', 'puddle', 'ring-wind', 'ring-snow', 'ring-sound')


def drawing(begins):
    return Image.open(next(p for p in FROM.glob('*.png') if p.name.lower().startswith(begins.lower()))).convert('RGB')


def cut_out(img, no_pink=False):
    """The drawing without its background. Only the rim next to the background is touched, so pink parts inside stay.
    `no_pink`: a drawing without pink parts, where every trace of the background can go, also in narrow gaps."""
    a = np.asarray(img).astype(np.float32) / 255
    ground = np.median(a[:8].reshape(-1, 3), 0)
    pink = np.clip((np.minimum(a[..., 0], a[..., 2]) - a[..., 1]) / (min(ground[0], ground[2]) - ground[1]), 0, 1)
    if no_pink:
        ink = np.array([0.27, 0.11, 0.12], np.float32)  # the outline: all that ever touches the background
        rgb = np.where(pink[..., None] > 0.05, ink, a)
        return Image.fromarray((np.dstack([rgb, np.clip(1.06 - pink * 1.12, 0, 1)]) * 255).round().astype(np.uint8), 'RGBA')
    clear = pink > 0.9

    def grown(mask, k):
        return np.asarray(Image.fromarray((mask * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(2 * k + 1))) > 127

    alpha = np.where(clear, 0, np.where(grown(clear, 3), np.clip((0.95 - pink) / 0.9, 0, 1), 1))
    known = ~grown(clear, 4)
    rgb = np.where(known[..., None], a, 0)
    for _ in range(14):  # the rim and a little beyond take the colour of the outline inside
        total, count = np.zeros_like(rgb), np.zeros(known.shape, np.float32)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            k = np.roll(known, (dy, dx), (0, 1))
            total += np.roll(rgb, (dy, dx), (0, 1)) * k[..., None]
            count += k
        new = ~known & (count > 0)
        rgb[new] = total[new] / count[new][:, None]
        known |= new
    return Image.fromarray((np.dstack([rgb, alpha]) * 255).round().astype(np.uint8), 'RGBA')


def save(img, name, size):
    img.resize(size, Image.LANCZOS).save(TO / f'{name}.webp', quality=88, method=6, exact=True)
    print(name, size, (TO / f'{name}.webp').stat().st_size // 1024, 'KB')


def square(name, size, img=None, air=0.02):
    """The content in the middle of a square, with a little air around it."""
    img = img or cut_out(drawing(NAMES[name]))
    x0, y0, x1, y1 = img.getchannel('A').point(lambda v: 255 * (v > 30)).getbbox()
    half = max(x1 - x0, y1 - y0) / 2 * (1 + air)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    save(img.crop([round(v) for v in (cx - half, cy - half, cx + half, cy + half)]), name, (size, size))


def tile(name, x, y, period, size, blend=0):
    """One period of a pattern that repeats along x. `blend` pixels at the end glide over to what comes before the start."""
    img = np.asarray(cut_out(drawing(NAMES[name]))).astype(np.float32)
    out = img[y[0]:y[1], x:x + period].copy()
    if blend:
        k = np.linspace(0, 1, blend)[None, :, None]
        out[:, -blend:] = out[:, -blend:] * (1 - k) + img[y[0]:y[1], x - blend:x] * k
    save(Image.fromarray(out.clip(0, 255).astype(np.uint8), 'RGBA'), name, size)


def cell(name, size):
    img, i = drawing(SHEET), CELLS.index(name)
    w, h = img.width // 3, img.height // 2
    square(name, size, cut_out(img.crop((i % 3 * w, i // 3 * h, (i % 3 + 1) * w, (i // 3 + 1) * h)), no_pink=name != 'splat-soup'))


jobs = [(square, name, 384 if name.startswith('splat') else 512) for name in NAMES if not name.startswith('lane')]
jobs += [(tile, 'lane-arrows', 543, (165, 558), 271, (128, 192)), (tile, 'lane-track', 200, (225, 520), 1087, (1024, 256), 60)]
jobs += [(cell, name, 384) for name in CELLS]
jobs = [job for job in jobs if not ONLY or job[1] in ONLY]
with ThreadPoolExecutor(4) as pool:
    for done in [pool.submit(job[0], *job[1:]) for job in jobs]:
        done.result()
