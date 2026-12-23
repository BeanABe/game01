"""Clean the pictures of the Snowy Day visitors and of the yard decorations.

Author: Vu Le Minh

The pictures already have a see-through background, but a pale rim, a baked
ground shadow and bits of the neighbouring drawing are still in them. Paper and
shadow are warm and pale, so they are flood-filled from outside and stop at the
dark outline of each drawing.

Usage:  python tools/cut_snow.py [path/to/Origins]
Needs:  Pillow, numpy and scipy.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

ROOT = Path(__file__).resolve().parent.parent
SRC = (Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "Origins") / "Chars"
OUT = ROOT / "public" / "assets"

# name: (picture, output height or None to keep the size, paper also shows between the legs)
VISITORS = {
    "penguin": ("02_penguin_bandit", 230, False), "frostling": ("03_frost_slime", 160, True),
    "imp": ("04_snowball_imp", 170, True), "fox": ("05_arctic_fox", 180, True),
    "bear": ("08_polar_bear", 270, False), "spirit": ("10_frost_spirit", 220, False),
    "frostking": ("03_frost_slime", None, True), "snowman": ("01_snowman", None, False),
    "yeti": ("06_baby_yeti", None, True), "golem": ("07_icicle_golem", None, True),
    "snowbot": ("09_snow_blower_bot", None, False),
}
DECOR = {"pond": "01_koi_pond", "shrine": "02_fox_shrine", "sakura": "03_sakura_tree", "lantern": "04_stone_lantern"}


def load(path):
    return np.asarray(Image.open(path).convert("RGBA")).copy()


def reachable(allowed, seeds):
    labels, _ = ndi.label(allowed)
    hit = np.unique(labels[seeds & allowed])
    return np.isin(labels, hit[hit > 0])


def clean(px, legs=False, beams=False, smallest=None, gaps=False):
    """Mask of the drawing itself. smallest: drop loose pieces below this size; None keeps only the biggest."""
    px = np.pad(px, ((4, 4), (4, 4), (0, 0)))
    rgb, air = px[..., :3].astype(int), px[..., 3] == 0
    r, b = rgb[..., 0], rgb[..., 2]
    lo, hi = rgb.min(2), rgb.max(2)
    warm = (lo > 150) & (r >= b + 3) & (hi - lo < 48)
    if beams:  # light painted beside the lantern; the game draws its own
        warm |= (lo > 120) & (r > 225)
    rim = (lo > 165) & (ndi.distance_transform_edt(~air) <= 3)
    out = reachable(air | warm | rim, air)
    if legs:
        holes, n = ndi.label(warm & ~out)
        low = np.arange(px.shape[0])[:, None] > px.shape[0] * 0.6
        for i in range(1, n + 1):
            hole = holes == i
            if hole.sum() > 40 and (hole & low).sum() == hole.sum():
                out |= ndi.binary_dilation(hole, iterations=1)
    if gaps:  # bare paper between branches and beams
        holes, n = ndi.label((lo > 228) & (r >= b + 5) & (hi - lo < 26) & ~out)
        big = np.flatnonzero(ndi.sum(holes > 0, holes, range(1, n + 1)) > 25) + 1
        out |= ndi.binary_dilation(np.isin(holes, big), iterations=1)
    solid = ndi.binary_erosion(~out, iterations=1)
    labels, n = ndi.label(solid)
    sizes = ndi.sum(solid, labels, range(1, n + 1))
    keep = [int(np.argmax(sizes)) + 1] if smallest is None else np.flatnonzero(sizes >= smallest) + 1
    return px, np.isin(labels, keep)


def close_edge(px, colour):
    """The sheet was cut through a hand: round its corners and draw the missing outline."""
    a = px[..., 3] > 0
    rows = np.flatnonzero(a[:, -1])
    for part in np.split(rows, np.flatnonzero(np.diff(rows) > 1) + 1):
        n = len(part)
        wide = max(2, min(5, n // 6))
        extra = np.zeros((px.shape[0], wide, 4), np.uint8)
        for k, y in enumerate(part):
            t = (k + 0.5) / n * 2 - 1
            reach = round(wide * np.sqrt(max(0, 1 - t ** 4)))
            extra[y, :reach] = px[y, -1]
            extra[y, max(0, reach - 3):reach] = (*colour, 255)
        px = np.concatenate([px, extra], 1)
        break
    return px


def save(px, solid, height, name):
    ys, xs = np.where(solid)
    a = ndi.gaussian_filter(solid.astype(np.float32), 0.6) * ndi.binary_dilation(solid)  # soft edge
    # Colours of the drawing spread outwards, so that the pale rim cannot shine through the edge.
    near = ndi.distance_transform_edt(~solid, return_distances=False, return_indices=True)
    rgb = px[..., :3][near[0], near[1]].astype(np.float32)
    im = Image.fromarray(np.dstack([rgb * a[..., None], a * 255]).astype(np.uint8), "RGBa")
    im = im.crop((int(xs.min()) - 1, int(ys.min()) - 1, int(xs.max()) + 2, int(ys.max()) + 2))
    if height:
        im = im.resize((max(1, round(im.width * height / im.height)), height), Image.LANCZOS)
    im.convert("RGBA").save(OUT / f"{name}.png", optimize=True)
    print(f"{name:14} {im.size}")


def visitor(name, picture, height, legs):
    px = load(SRC / "Snow" / f"{picture}.png")
    if name == "penguin":  # the left end of its sack is on the snowman's picture, 65 pixels lower
        other = load(SRC / "Snow" / "01_snowman.png")
        strip = other[65:65 + px.shape[0], -20:]
        strip[:, :, 3] *= (np.arange(strip.shape[0])[:, None] > 140).astype(np.uint8)
        px = np.concatenate([strip, px], 1)
    elif name in ("yeti", "golem"):
        px = close_edge(px, (62, 92, 122) if name == "yeti" else (38, 74, 98))
    save(*clean(px, legs), height, name)


if __name__ == "__main__":
    for key, spec in VISITORS.items():
        visitor(key, *spec)
    for key, picture in DECOR.items():
        for folder, season, end in ((SRC / "Decor", "normal", ""), (SRC / "Decor" / "Snow", "snowy", "-snow")):
            px = load(folder / f"{season}_{picture}.png")
            save(*clean(px, False, key == "lantern" and not end, 45, key == "shrine" or key + end == "sakura-snow"), None, key + end)
