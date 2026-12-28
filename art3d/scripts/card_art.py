# Author: Vu Le Minh
"""Gets the drawn reward cards ready for cards.py: the mascot cut out, the card without it, and how far every
point of the mascot is from its edge.
python art3d/scripts/card_art.py <folder with <number>_<name>_<rarity>.png files>     Writes art3d/cards.

The frames of all cards of one rarity are the same, so whatever is not frame or background is the mascot."""
import json
import math
import re
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'cards'
RARITIES = ('common', 'rare', 'legendary')
W, H = 350, 508  # the size of a card on its sheet
LOWER = 2  # the drawings sit this much higher than the frame that cards.py builds
FAR = {'common': 26, 'rare': 34, 'legendary': 40}  # how much a colour may differ from the background
GAPS = {
    ('miso-pon', 'rare'): [(138, 184, 160, 181, 178, 182), (214, 184, 236, 187, 258, 193)],
    ('miso-pon', 'legendary'): [(78, 210, 100, 202, 142, 195), (206, 193, 240, 198, 268, 206)],
    ('kin-paka', 'legendary'): [(98, 226, 100, 212, 107, 202, 114, 196, 118, 184)],
}
LEAST = 110  # smaller bits stay on the card
PUFF = 26  # how far from its edge a character keeps rising
GAME = ROOT.parent
Y, X = np.mgrid[0:H, 0:W]
WINDOW = (X > 34) & (X < 316) & (Y > 84) & (Y < 422)
RIM = WINDOW & ~((X > 38) & (X < 312) & (Y > 88) & (Y < 418))


def read(path):
    sheet = Image.new('RGBA', (W, H), 'white')
    sheet.alpha_composite(Image.open(path).convert('RGBA').crop((0, 0, W, H - LOWER)), (0, LOWER))
    return sheet.convert('RGB')


def passes(mask, *filters):
    img = Image.fromarray(np.uint8(mask) * 255)
    for f in filters:
        img = img.filter(f)
    return np.asarray(img) > 0


def along_rows(on, ok):
    """Spreads `on` over every unbroken run of `ok` in its row."""
    runs = np.cumsum(~np.pad(ok, ((0, 0), (0, 1)))).reshape(ok.shape[0], -1)[:, :-1]
    return ok & (np.bincount(runs.ravel(), (on & ok).ravel())[runs] > 0)


def grown(seed, ok):
    """Everything in `ok` that the seed can reach."""
    on = seed & ok
    while True:
        more = along_rows(along_rows(on, ok).T, ok.T).T
        if (more == on).all():
            return on
        on = more


def pieces(mask, least):
    """Only the parts of the mask with at least so many pixels."""
    keep, left = np.zeros_like(mask), mask.copy()
    while left.any():
        first = np.zeros_like(mask)
        first.flat[left.argmax()] = True
        part = grown(first, left)
        left &= ~part
        if part.sum() >= least:
            keep |= part
    return keep


def smooth(colors, known, degree):
    def terms(at):
        x, y = (X[at] - 175) / 140, (Y[at] - 245) / 190
        return np.stack([x ** i * y ** j for i in range(degree + 1) for j in range(degree + 1 - i)], -1)
    fit = np.linalg.lstsq(terms(known), colors[known], rcond=None)[0]
    return (terms(np.ones((H, W), bool)) @ fit).reshape(H, W, 3)


def plugged(name, rarity):
    """Where steam or a sparkle cuts the outline of a mascot, this closes it."""
    img = Image.new('L', (W, H))
    for line in GAPS.get((name, rarity), ()):
        ImageDraw.Draw(img).line(line, 255, 3)
    return np.asarray(img) > 0


def shadows(art, ground):
    """The drawn shadow on the ground: a wide area a bit darker than what is around it, without a line."""
    dark = (ground - art).mean(2)
    even = (np.abs((ground - art) - dark[..., None]).max(2) < 26) & (dark > 7) & (dark < 72) & (Y > 340)
    return even


def characters(rarity, names, arts):
    """For every drawing the mask of its mascot, and the background they all share."""
    a = np.stack([np.asarray(i, float) for i in arts])
    walls = np.stack([plugged(n, rarity) for n in names])
    same = WINDOW & (a.std(0).mean(2) < 4)
    middle = np.median(a, 0)
    ground = np.broadcast_to(np.median(middle[same], 0), (H, W, 3)) if rarity == 'common' else smooth(middle, same, 2)
    low = (Y > 378) & (Y < 420) & (X > 84) & (X < 268)  # here all of them have their shadow
    for turn in range(4):
        far = np.abs(a - ground).max(3)
        shade = np.stack([shadows(p, ground) for p in a])
        outside = np.stack([grown(RIM, WINDOW & ~w & ((d < FAR[rarity] + 14 * (turn < 2)) | s)) for d, s, w in zip(far, shade, walls)])
        if rarity == 'common':
            break
        # What is background on some of the cards shows what lies behind the mascots of the others.
        free = outside & ~shade
        seen = free.sum(0)
        known = (seen > 3) & ~low
        shared = np.nanmedian(np.where(free[..., None] | (seen < 1)[..., None], a, np.nan), 0)
        soft = smooth(shared, known, 5)
        ground = np.where(known[..., None], shared, soft)
    thin, back = [ImageFilter.MinFilter(3)] * 2, [ImageFilter.MaxFilter(3)] * 2
    masks = []
    for o in outside:
        every = WINDOW & ~o
        core = pieces(passes(every, *thin, *back) & every, LEAST)
        fine = grown(core, every & passes(core, ImageFilter.MaxFilter(15)))  # whiskers and tips belong to it
        masks.append(np.sum([n for n in split(fine) if not (n & RIM).any()], 0) > 0)
    return masks, ground, shade


def split(mask):
    """The separate parts of a mask, the biggest first."""
    out, left = [], mask.copy()
    while left.any():
        first = np.zeros_like(mask)
        first.flat[left.argmax()] = True
        out.append(grown(first, left))
        left &= ~out[-1]
    return sorted(out, key=lambda m: -m.sum())


def depth(mask):
    """How far every point of the mask is from its edge, up to PUFF."""
    edge = np.argwhere(mask & ~passes(mask, ImageFilter.MinFilter(3))).astype(np.float32)
    out = np.zeros((H, W), np.float32)
    inside = np.argwhere(mask)
    for i in range(0, len(inside), 4000):
        some = inside[i:i + 4000]
        gap = ((some[:, None, :].astype(np.float32) - edge) ** 2).sum(2).min(1)
        out[some[:, 0], some[:, 1]] = np.minimum(np.sqrt(gap) + 0.5, PUFF)
    return out


def one_rarity(job):
    rarity, files = job
    arts = {n: read(p) for n, p in files.items()}
    big = lambda img: img.resize((W * 2, H * 2), Image.LANCZOS)
    sharp = ImageFilter.UnsharpMask(1.6, 70, 2)
    masks, ground, shade = characters(rarity, list(arts), arts.values())
    ground = Image.fromarray(np.uint8(np.clip(ground, 0, 255)))
    for (name, art), mask, dim in zip(arts.items(), masks, shade):
        # The card behind the mascot: the shared background, with a soft change to what is drawn there.
        # Its shadow goes too: the game draws one that follows the mascot.
        dim = dim & ~mask & ~grown(RIM, dim)  # but not the sea
        dim = passes(dim, ImageFilter.MinFilter(3), ImageFilter.MaxFilter(3), ImageFilter.MaxFilter(5))
        hole = Image.fromarray(np.uint8((passes(mask, ImageFilter.MaxFilter(9)) | dim) & WINDOW) * 255).filter(ImageFilter.GaussianBlur(1.2))
        big(Image.composite(ground, art, hole)).filter(sharp).save(OUT / f'{name}-{rarity}.png')
        edge = big(Image.fromarray(np.uint8(mask) * 255).filter(ImageFilter.MaxFilter(3))).filter(ImageFilter.GaussianBlur(1.6))
        cut = big(art).filter(sharp).convert('RGBA')
        cut.putalpha(edge.point(lambda v: max(0, min(255, (v - 90) * 3))))
        far = ~passes(mask, ImageFilter.MaxFilter(13))
        cut.paste((74, 53, 40, 0), (0, 0), big(Image.fromarray(np.uint8(far) * 255)))  # one colour where nobody looks, for small files
        cut.save(OUT / f'{name}-{rarity}-mascot.png')
        # Depth, and which part every point belongs to: 1 is the mascot, the others float around it.
        part = np.zeros((H, W), np.float32)
        for i, m in enumerate(split(mask)):
            part[m] = i + 1
        np.save(OUT / f'{name}-{rarity}.npy', np.stack([depth(mask), part]))


# ---- the back, the same for every card ---------------------------------------------------------

def star(cx, cy, r, inner=0.5):
    return [(cx + math.sin(i * math.pi / 5) * r * (1 if i % 2 == 0 else inner), cy - math.cos(i * math.pi / 5) * r * (1 if i % 2 == 0 else inner)) for i in range(10)]


def back():
    if (OUT / 'back.png').exists() and not (GAME / 'public/assets/pictures').exists():
        return  # outside the game's folder the finished back is used
    k = 2  # drawn twice as big, then made smaller
    img = Image.new('RGB', (W * 2 * k, H * 2 * k), '#2c5a47')
    d = ImageDraw.Draw(img)
    at = lambda *v: [x * k for x in v]
    d.rounded_rectangle(at(14, 31, 684, 984), 52 * k, fill='#3f7f63')
    d.rounded_rectangle(at(48, 66, 650, 950), 40 * k, fill='#f5c542')
    d.rounded_rectangle(at(56, 74, 642, 942), 34 * k, fill='#4d9474')
    clip = Image.new('L', img.size)
    ImageDraw.Draw(clip).rounded_rectangle(at(56, 74, 642, 942), 34 * k, fill=255)
    sky = Image.new('RGB', img.size, '#4d9474')
    p = ImageDraw.Draw(sky)
    for row in range(-1, 16):
        for col in range(-1, 9):
            x, y = 349 + (col - 4 + row % 2 / 2) * 84, 508 + (row - 7) * 64
            p.polygon([(u * k, v * k) for u, v in star(x, y, 13)], fill='#62ab89')
    img.paste(sky, (0, 0), clip)
    for r, color in ((232, '#8a5a1c'), (226, '#f5c542'), (206, '#8a5a1c'), (201, '#d8effa')):
        d.ellipse(at(349 - r, 440 - r, 349 + r, 440 + r), fill=color)
    scene = Image.new('RGBA', img.size)
    q = ImageDraw.Draw(scene)
    q.ellipse(at(40, 510, 658, 900), fill='#a9d478')
    for name, x, foot, tall in (('house', 349, 566, 300), ('bean-1', 243, 622, 176), ('be-1', 455, 622, 164)):
        shot = Image.open(GAME / f'public/assets/pictures/{name}.webp').convert('RGBA')
        size = (round(shot.width * tall / shot.height * k), tall * k)
        scene.alpha_composite(shot.resize(size, Image.LANCZOS), (round(x * k - size[0] / 2), (foot - tall) * k))
    ring = Image.new('L', img.size)
    ImageDraw.Draw(ring).ellipse(at(349 - 201, 440 - 201, 349 + 201, 440 + 201), fill=255)
    img.paste(scene, (0, 0), Image.fromarray(np.minimum(np.asarray(ring), np.asarray(scene.getchannel('A')))))
    for x, y, r in ((349, 150, 44), (262, 172, 28), (436, 172, 28)):
        d.polygon([(u * k, v * k) for u, v in star(x, y, r + 7, 0.53)], fill='#8a5a1c')
        d.polygon([(u * k, v * k) for u, v in star(x, y, r, 0.52)], fill='#ffe08a')
    d.rounded_rectangle(at(116, 736, 582, 872), 40 * k, fill='#8a5a1c')
    d.rounded_rectangle(at(123, 743, 575, 865), 34 * k, fill='#fbf5e6')
    for text, size, y in (('Peaceful House', 54, 784), ('DEFENSE', 40, 834)):
        font = ImageFont.truetype(str(GAME / 'node_modules/@fontsource/fredoka/files/fredoka-latin-700-normal.woff'), size * k)
        d.text((349 * k, y * k), text, '#4a3528' if size > 45 else '#d9622b', font, 'mm')
    img.resize((W * 2, H * 2), Image.LANCZOS).save(OUT / 'back.png')


if __name__ == '__main__':
    start = time.time()
    OUT.mkdir(exist_ok=True)
    found = {r: {} for r in RARITIES}
    for path in sorted(Path(sys.argv[1]).rglob('*.png')):
        name, _, rarity = path.stem.rpartition('_')
        if rarity in found:
            found[rarity][re.sub(r'^\d+-', '', name.replace('_', '-'))] = path
    assert len({tuple(f) for f in found.values()}) == 1, 'every character needs all three rarities'
    with Pool(3) as pool:
        pool.map(one_rarity, found.items())
    back()
    told = GAME / 'src/config/mascots.json'  # who they are and where they come from
    told = {m['id']: m for m in json.loads(told.read_text(encoding='utf8'))} if told.exists() else {}
    names = [told.get(n, {'id': n, 'name': n.replace('-', ' ').title()}) for n in found['common']]
    (OUT / 'cards.json').write_text(json.dumps(names, ensure_ascii=False, indent=1) + '\n', encoding='utf8')
    print(len(names) * 3, 'cards', f'{time.time() - start:.0f} s')
