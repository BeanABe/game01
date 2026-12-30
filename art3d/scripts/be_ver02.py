# Author: Vu Le Minh
"""Be, ver02: her five outfits after the drawings, made like Bean's.
blender --background --python art3d/scripts/be_ver02.py [-- be-1-ver02 ...]"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.dont_write_bytecode = True
import people  # noqa: E402
from kids_ver02 import boots, build_all, hoodie, padded, raincoat, trainers  # noqa: E402
from soft import bump, cut, egg, fade, flat_shape, join, keep, loft, mirrored, rope, sculpt, skin_of, slits, swell, wash  # noqa: E402
from soft_people import *  # noqa: E402,F403
from soft_people import ARM_ELBOW, ARM_WRIST, Shoe  # noqa: E402

SMALL = people.Build(size=0.95)
PINK, PINK_DEEP, PINK_LIGHT, ROSE, ROSE_DEEP = '#f9b0c3', '#e2879f', '#ffd0db', '#f18aa3', '#cf637f'


def girl(n, title, pieces, hat=None, hood=False, clip=False):
    """Be: rounder eyes with lashes, thin brows, long hair."""
    top = {'Head': lambda: on_head(head(ears=bool(hat or hood))), 'Neck': neck, 'Eyes': lambda: on_head(eyes(1.04, 3)), 'Brows': lambda: on_head(brows(high=0.947, thick=0.0052)), 'Mouth': lambda: on_head(mouth(0.041, 0.812, 0.039)),
           'Hair': lambda: on_head(long_hair(hat is not None or hood, hood))}
    if hat:
        top['Hat'] = lambda: on_head(hat())
    if clip:
        top['Clips'] = lambda: on_head(hair_clip())
    return person(f'be-{n}-ver02', f'Be ver02, {title}', {**top, **pieces}, SMALL)


def velcro(color=PINK, deep=ROSE, pale='#fff6f7'):
    """Pink running shoes with two straps."""
    s = Shoe()
    x = lambda p: np.abs(p[:, 0] - 0.088)
    s.slab(0.0, 0.012, 0.0005, ROSE_DEEP, lambda p: -0.002 * np.abs(np.cos(p[:, 1] * math.pi / 0.0165)) ** 8 * fade(-p[:, 2], -0.011, -0.004))
    s.slab(0.009, 0.0285, 0.0028, wash('#ffffff', (lambda p: 0.35 * fade(-p[:, 2], -0.02, -0.01), '#e6cdd8')))
    s.body(wash(color, (lambda p: 0.35 * fade(-p[:, 2], -0.05, -0.025), deep)))
    s.layer([lambda p: p[:, 1] + 0.105 - 1.5 * x(p) ** 1.35, lambda p: p[:, 2] - 0.05], -0.002, 0.0028, pale, k=0.003)
    s.layer([lambda p: -(p[:, 1] - 0.026 - (0.075 - p[:, 2]) * 0.35), lambda p: p[:, 2] - 0.085], -0.002, 0.0026, deep)
    s.layer([lambda p: np.abs(p[:, 2] - 0.052 - 0.3 * (p[:, 1] + 0.03) ** 2 * 10) - 0.0052, lambda p: np.abs(p[:, 1] + 0.028) - 0.045, lambda p: 0.024 - x(p)], -0.001, 0.0024, pale, outline=0.15)
    s.tongue(color, trim=pale)
    for c in (-0.036, -0.062):
        s.layer([lambda p, c=c: np.abs(p[:, 1] - c + (0.1 - p[:, 2]) * 0.18) - 0.0102, lambda p: 0.05 - p[:, 2]], -0.001, 0.0058, wash(pale, (lambda p: 0.6 * fade(p[:, 0] - 0.088, 0.024, 0.026), '#f3c9d4')), outline=0.7, k=0.004)
    return s.done()


def be_1():
    """The pink padded jacket with cap and turned-up jeans."""
    jacket, _ = padded(PINK, PINK_DEEP, PINK_LIGHT, '#b9607c', ('#d9809a', '#fbe3ea'))
    return girl(1, 'pink padded jacket', {'Shirt': lambda: undershirt('#fff5ea', '#ecd9c4'), **jacket, 'Hands': hands, 'Trousers': lambda: trousers('#46527c', '#333d60', 0.104, cuffs='#8ba4d0'), 'Shoes': velcro},
                lambda: cap(PINK, PINK, PINK_DEEP, '#ffffff'))


def be_2():
    """The track suit: red with a white chevron, a stand-up collar and stripes down the arms."""
    c, dark, light, white = '#f26a70', '#c9474f', '#ff9590', '#fffaf8'
    body, arm = trunk(0.004, 0.362), sleeve((0.05, 0.058, 0.057, 0.055, 0.054, 0.051))
    arm = keep(0.012, arm, lambda p: arm_way(p) - (ARM_WRIST - 0.012))
    folds = slits([(0.085, 0.602), (0.106, 0.572), (0.118, 0.53)], [(-0.085, 0.604), (-0.108, 0.57), (-0.119, 0.53)], [(0.1, 0.398), (0.125, 0.402), (0.15, 0.42)], [(-0.1, 0.4), (-0.127, 0.404), (-0.15, 0.418)], depth=0.0055, wide=0.0095, fading=True)
    ax = lambda p: np.abs(p[:, 0])

    def by(p):
        s, r, a = arm_way(p), round_arm(p), turned_round(p)
        on = in_sleeve(p)
        bend = -0.005 * (bump(s, ARM_ELBOW + 0.006 * np.sin(2 * r), 0.0075) + 0.7 * bump(s, ARM_ELBOW - 0.028 + 0.008 * np.cos(r), 0.007)) * fade(np.cos(r + 0.9), -0.3, 0.7)
        bunch = 0.0035 * np.sin(s * 2 * math.pi / 0.027 + 1.4 * np.cos(r)) * fade(s, ARM_WRIST - 0.07, ARM_WRIST - 0.035)
        return folds(p) + (bend + bunch) * on + (0.004 + 0.0025 * np.cos(9 * a)) * fade(-p[:, 2], -0.45, -0.395) * (1 - on) + armhole(p)
    whole = swell(join(0.018, body, mirrored(arm)), by)
    coat = cut(0.006, whole, egg((0, 0.002, 0.735), (0.074, 0.07, 0.058)))
    bone = dressed(body, arm)
    tall = loft([(0.655, 0, 0.0, 0.089, 0.082), (0.69, 0, 0.0, 0.076, 0.07), (0.728, 0, 0.002, 0.071, 0.066)], 2.1, 0.006)
    tall = cut(0.004, tall, loft([(0.6, 0, 0, 0.07, 0.064), (0.69, 0, 0, 0.066, 0.06), (0.76, 0, 0.002, 0.0625, 0.058)], 2.1, 0.004), Form(lambda p: smax(np.abs(p[:, 0]) - 0.35 * (p[:, 2] - 0.672) - 0.002, p[:, 1], 0.003), (-0.04, -0.12, 0.67), (0.04, 0, 0.75)))
    paint = wash(c, (lambda p: 0.45 * fade(p[:, 2], 0.56, 0.68), light), (lambda p: 0.3 * fade(-p[:, 2], -0.44, -0.36), dark))
    chevron = strip(coat, [(-0.15, 0.585), (0, 0.527), (0.15, 0.585)], 0.0165, -0.003, 0.002, 0)
    chevron = keep(0.001, chevron, lambda p: ax(p) - 0.1235)
    side = keep(0.0015, skin_of(coat, -0.003, 0.002), lambda p: np.abs(p[:, 1] - 0.0) - 0.0068, lambda p: 0.085 - ax(p), lambda p: 0.61 - p[:, 2] - 0.8 * np.maximum(0, ax(p) - 0.12), lambda p: arm_way(p) - ARM_WRIST + 0.024)
    slit = [strip(coat, [(0.07 * k, 0.462), (0.1 * k, 0.41)], 0.0062, -0.003, 0.0034, 0) for k in (1, -1)]
    jacket = lambda: [sculpt(coat, 0.0039, paint, bone, folds=1.1), *bands(dark, '#a5333c'), sculpt(tall, 0.003, wash(c, (lambda p: 0.3 * fade(p[:, 2], 0.7, 0.725), light)), 'spine', 0.8),
                      sculpt(join(0, chevron, side), 0.0024, white, bone, 0.15, share=0.4), sculpt(join(0, *slit), 0.002, white, bone, 0.35)]
    return girl(2, 'track suit', {'Jacket': jacket, 'Zip': lambda: zipper(coat, dressed(body), 0.336, 0.655, white, '#d6dbe4'), 'Hands': hands, 'Shorts': lambda: shorts('#39405f', '#272d47', trim='#ffffff'), 'Legs': legs,
                                  'Socks': lambda: socks('#fffdfb', ((0.148, 0.154, ROSE), (0.136, 0.142, ROSE)), 0.182), 'Shoes': lambda: trainers(ROSE, ROSE_DEEP, cap_='#ffffff', line=ROSE)}, clip=True)


def skirt(color, deep, light, low=0.262, count=15, rows=((0.262, 0.202, 0.17), (0.29, 0.187, 0.156), (0.33, 0.162, 0.132), (0.38, 0.142, 0.115)), bone=None, deep_fold=0.0135):
    """A short pleated skirt that swings a little with the legs."""
    form = loft([(z, 0, 0, a, b) for z, a, b in rows], 2.2, 0.006)
    hole = loft([(low - 0.03, 0, 0, rows[0][1] - 0.004, rows[0][2] - 0.004)] + [(z, 0, 0, a - 0.013, b - 0.013) for z, a, b in rows[1:-1]], 2.2, 0.006)
    top = rows[-1][0]
    fold = lambda p: turned_round(p) * count / (2 * math.pi)
    saw = lambda p: (lambda f: np.where(f < 0.78, f / 0.78, (1 - f) / 0.22))(fold(p) % 1)
    by = lambda p: deep_fold * (saw(p) - 0.4) * fade(-p[:, 2], -top + 0.015, -top + 0.105) - 0.0014 * bump(p[:, 2], low + 0.014, 0.0022)
    form = cut(0.003, swell(form, by), swell(hole, by))

    def swinging(p):
        t, left = 0.55 * (1 - fade(p[:, 2], 0.26, 0.36)), fade(p[:, 0], -0.08, 0.08)
        return {'hips': 1 - t, 'legUpL': t * left, 'legUpR': t * (1 - left)}
    return [sculpt(form, 0.0036, wash(color, (lambda p: 0.7 * (1 - fade(saw(p), 0.0, 0.45)) * fade(-p[:, 2], -top + 0.02, -top + 0.08), deep), (lambda p: 0.5 * fade(saw(p), 0.6, 1.0), light)), bone or swinging, folds=1.1, share=0.34)]


def be_3():
    """The purple hoodie with a big star, a pleated skirt and leggings."""
    c, dark, light = '#c8b1ee', '#a487d6', '#e2d4fb'
    return girl(3, 'star hoodie', {'Shirt': lambda: undershirt('#fff5ea', '#ecd9c4'), 'Hoodie': hoodie(c, dark, light, '#7c5cb2', (0, 0.553, 0.047)), 'Hood': lambda: hood_down(c, dark), 'Hands': hands, 'Skirt': lambda: skirt('#f796b0', '#d96a8b', '#ffbccd'),
                                   'Leggings': lambda: trousers('#454155', '#312d40', 0.092, slim=0.8), 'Shoes': lambda: trainers(ROSE, ROSE_DEEP, cap_='#ffffff', line=ROSE)})


def be_4():
    """The mint raincoat with its pink lining, and pink boots."""
    c, dark, light = '#93dcc2', '#5fb798', '#c4f2e1'
    coat, shape, bone = raincoat(c, dark, light, '#f7a3b9', ('#ffe48f', '#e0ac3c'), '#f7a3b9')
    end = ARM_WRIST - 0.012

    def tabs():
        band = keep(0.003, skin_of(shape, -0.003, 0.0042), lambda p: np.abs(arm_way(p) - end + 0.032) - 0.0085, lambda p: 0.17 - np.abs(p[:, 0]))
        return [sculpt(band, 0.0027, wash(c, (lambda p: 0.45 + 0 * p[:, 0], light)), bone, 0.5, 'rubber', share=0.4)]
    return girl(4, 'mint raincoat', {'Shirt': lambda: undershirt('#f7a3b9', '#e2879f'), **coat, 'Tabs': tabs, 'Hands': hands, 'Leggings': lambda: trousers('#46527c', '#333d60', 0.12, slim=0.8),
                                     'Boots': lambda: boots('#f593ab', '#d2647f', '#ffb7c7', '#fbc4d0', '#ffd3dc', '#fff4f6')}, hood=True)


def be_5():
    """Yellow dungarees with pink patches, a cream jumper and a hat with a pompom."""
    c, dark, light, wool = '#fbd87f', '#dba945', '#ffeeb5', '#fff6e8'
    body, arm = trunk(0.0, 0.362), sleeve((0.05, 0.057, 0.0565, 0.055, 0.054, 0.05))
    arm = keep(0.012, arm, lambda p: arm_way(p) - (ARM_WRIST - 0.012))

    def by(p):
        s, r, on = arm_way(p), round_arm(p), in_sleeve(p)
        bend = -0.005 * (bump(s, ARM_ELBOW + 0.006 * np.sin(2 * r), 0.0075) + 0.7 * bump(s, ARM_ELBOW - 0.028 + 0.008 * np.cos(r), 0.007)) * fade(np.cos(r + 0.9), -0.3, 0.7)
        return (bend + 0.0038 * np.sin(s * 2 * math.pi / 0.027 + 1.4 * np.cos(r)) * fade(s, ARM_WRIST - 0.07, ARM_WRIST - 0.035)) * on + armhole(p)
    whole, hole = swell(join(0.018, body, mirrored(arm)), by), neck_hole()[:1]
    jumper, bone = cut(0.006, whole, *hole), dressed(body, arm)
    band = neckband(whole, hole, 0.016, 0.005)
    shirt = lambda: [sculpt(jumper, 0.0038, wash(wool, (lambda p: 0.3 * fade(-p[:, 2], -0.6, -0.4), '#e2d2bb')), bone), sculpt(swell(band, lambda p: 0.0008 * np.cos(60 * turned_round(p))), 0.0026, '#f0e2cb', bone, 0.4, share=0.5), *bands('#f3e6d0', '#cdb898', hem=False)]
    # the bib lies on the trunk, wider below, and goes all the way round at the waist
    wear = swell(trunk(0.0085, 0.33), lambda p: (0.005 + 0.003 * np.cos(7 * turned_round(p) + 1)) * fade(-p[:, 2], -0.46, -0.38))
    ax = lambda p: np.abs(p[:, 0])
    half = lambda z: np.interp(z, (0.44, 0.475, 0.53, 0.6), (0.4, 0.118, 0.089, 0.083))
    bib = keep(0.004, wear, lambda p: np.where(p[:, 1] < 0, ax(p) - half(p[:, 2]), p[:, 2] - 0.455), lambda p: p[:, 2] - 0.592)
    bib = cut(0.002, bib, swell(trunk(0.0, 0.3), -0.003))
    seam = lambda p: np.where(p[:, 1] < 0, half(p[:, 2]) - ax(p), 0.455 - p[:, 2])
    bib = swell(bib, lambda p: -0.0013 * bump(np.minimum(seam(p), 0.592 - p[:, 2]), 0.008, 0.0022) - 0.0016 * bump(p[:, 2], 0.447, 0.0024) - 0.0016 * bump(p[:, 2], 0.418, 0.0024))
    hang = dressed(body)
    patch_ = boxy(0, 0.527, 0.043, 0.034, 0.35)
    inside = flat_shape(patch_)
    pocket = swell(badge(wear, patch_, -0.004, 0.0052, 0.003), lambda p: -0.0014 * np.maximum(0, np.cos((p[:, 0] + p[:, 2]) * 2 * math.pi / 0.0085)) * bump(inside(p), -0.0065, 0.0018))
    y = front_of(wear)
    buckles, rings, straps = [], [], []
    for k in (1, -1):
        x = 0.066 * k
        yy = float(y(x, 0.577)[0])
        buckles.append(egg((x, yy - 0.0065, 0.571), (0.0105, 0.0042, 0.0105), 2, 2.4))
        rings.append(rope([(x + 0.017 * a, yy - 0.0055, 0.592 + 0.0125 * b, 0.0028) for a, b in ((1, 1), (-1, 1), (-1, -0.4), (-0.35, -1.1), (0.35, -1.1), (1, -0.4))], 3, closed=True))
        line = [(x, yy - 0.0035, 0.59, 0.0165), (0.071 * k, float(y(0.071, 0.625)[0]) - 0.002, 0.628, 0.0165), (0.076 * k, -0.05, 0.6885, 0.0165), (0.074 * k, 0.012, 0.7015, 0.0165), (0.06 * k, 0.072, 0.673, 0.0165), (0.045 * k, 0.108, 0.62, 0.0165), (0.026 * k, 0.1265, 0.54, 0.0165), (0.016 * k, 0.133, 0.45, 0.0165)]
        straps.append(rope(line, 5, 0.27, (1, 0, 0.0)))
    dungarees = lambda: [sculpt(bib, 0.0032, wash(c, (lambda p: 0.4 * fade(p[:, 2], 0.52, 0.59), light)), hang), sculpt(pocket, 0.0021, wash('#f9a4b9', (lambda p: 0.4 * fade(p[:, 2], 0.52, 0.55), '#ffc4d1')), hang, 0.5),
                         sculpt(join(0, *straps), 0.0029, wash(c, (lambda p: 0.3 + 0 * p[:, 0], light)), hang, 0.8, share=0.4), sculpt(join(0, *buckles, *rings), 0.0016, '#b9c0cc', hang, 0.4, 'shiny')]

    def knees():
        legs_ = rope([(0.079, 0, 0.27, 0.071), (KNEE[0], -0.002, KNEE[2], 0.0685), (0.0855, 0.002, 0.15, 0.066)], 5)
        out = []
        for k in (1, -1):
            shape = [(x * k, z) for x, z in boxy(0.084, 0.208, 0.029, 0.029, 0.35)]
            f = flat_shape(shape)
            sewn = swell(badge(legs_ if k > 0 else mirrored(legs_), shape, -0.004, 0.0052, 0.003), lambda p, f=f: -0.0013 * np.maximum(0, np.cos((p[:, 0] + p[:, 2]) * 2 * math.pi / 0.0085)) * bump(f(p), -0.0055, 0.0017))
            out.append(sculpt(sewn, 0.0021, wash('#f9a4b9', (lambda p: 0.4 * fade(p[:, 2], 0.2, 0.23), '#ffc4d1')), on_legs, 0.5))
        return out
    return girl(5, 'dungarees', {'Jumper': shirt, 'Dungarees': dungarees, 'Hands': hands, 'Trousers': lambda: trousers(c, dark, 0.108, cuffs='#fff0cc'), 'Patches': knees, 'Shoes': lambda: trainers(ROSE, ROSE_DEEP, cap_='#ffffff', line=ROSE)}, bobble_hat)


MODELS = {f'be-{i}-ver02': f for i, f in enumerate((be_1, be_2, be_3, be_4, be_5), 1)}

def build(name):
    """One of them, for the batches of BlenderBud."""
    info = MODELS[f'{name}-ver02']().save()
    print('BUILT', info['name'], 'size', *info['size'], 'triangles', info['triangles'])


if __name__ == '__main__':
    build_all(MODELS)
