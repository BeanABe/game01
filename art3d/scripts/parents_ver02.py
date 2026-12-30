# Author: Vu Le Minh
"""Dad and Mom, ver02: three outfits each, after the drawings, cut on Bean's measures and fitted to grown-ups.
blender --background --python art3d/scripts/parents_ver02.py [-- dad-1-ver02 ...]"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.dont_write_bytecode = True
import people  # noqa: E402
from be_ver02 import skirt  # noqa: E402
from kids_ver02 import build_all, cape, tee, trainers  # noqa: E402
from parents import DAD, MOM, _aiming, _held, _with_staff  # noqa: E402
from soft import Form, bump, cut, egg, fade, flat_shape, join, keep, length, loft, mirrored, only, rope, sculpt, skin_of, slits, smax, swell, wash  # noqa: E402
from soft_people import *  # noqa: E402,F403
from soft_people import ARM_ELBOW, ARM_WRIST, Shoe  # noqa: E402

ax = lambda p: np.abs(p[:, 0])
NAIL = '#fbfaf8'


# ---- what both of them use ---------------------------------------------------------------------------------------

def bare_neck():
    form = loft([(0.6, 0, 0, 0.095, 0.078), (0.655, 0, 0, 0.09, 0.075), (0.69, 0, 0.0, 0.064, 0.06)], 2.1, 0.008)
    return [sculpt(form, 0.0045, wash(SKIN, (lambda p: 0.35 * fade(p[:, 2], 0.66, 0.69), SKIN_DEEP)), 'spine', 0, 'skin')]


def bag(rows, thin=0.0):
    """The shape of a garment: rows below the waist, the body above."""
    body = [(z, 0, 0, a + thin, b + thin) for z, a, b in people.BODY if z >= 0.5]
    return loft([(z, 0, 0, a + thin, b + thin) for z, a, b in sorted(rows)] + body, people.BP, 0.008)


def long_sleeve(end=ARM_WRIST - 0.012, wide=0.0, grow=0.0):
    pts = ((mid(SHOULDER, ELBOW, -0.2), 0.05), (SHOULDER, 0.0585), (mid(SHOULDER, ELBOW, 0.5), 0.058), (ELBOW, 0.0555 + wide * 0.45), (mid(ELBOW, WRIST, 0.55), 0.0545 + wide * 0.8), (mid(ELBOW, WRIST, 1.25), 0.052 + wide * 1.1))
    drop = lambda i: 0.35 * wide * (0, 0, 0, 0.4, 0.8, 1.1)[i]
    form = rope([(p[0] - drop(i), p[1], p[2] - drop(i), r + grow) for i, (p, r) in enumerate(pts)])
    return keep(0.008, form, lambda p: arm_way(p) - end)


def creased(p, deep=0.0055):
    """Folds at the bend of the elbow and cloth pushed together above the hand."""
    s, r = arm_way(p), round_arm(p)
    bend = -deep * (bump(s, ARM_ELBOW + 0.006 * np.sin(2 * r), 0.0075) + 0.7 * bump(s, ARM_ELBOW - 0.028 + 0.008 * np.cos(r), 0.007)) * fade(np.cos(r + 0.9), -0.3, 0.7)
    return bend + 0.0036 * np.sin(s * 2 * math.pi / 0.027 + 1.4 * np.cos(r)) * fade(s, ARM_WRIST - 0.07, ARM_WRIST - 0.035)


ARMPIT = slits([(0.08, 0.602), (0.103, 0.572), (0.116, 0.53)], [(-0.08, 0.604), (-0.105, 0.57), (-0.117, 0.53)], depth=0.0055, wide=0.0095, fading=True)


OPEN_NECK = (0.625, 0.061)  # the V of an open shirt: the height of its tip, half its width far above


def open_chest(form, tip=OPEN_NECK[0]):
    """The skin in an open shirt: it lies just under the cloth and runs up into the neck without a step."""
    skin = keep(0.004, swell(form, -0.0048), lambda p: ax(p) - 0.075, lambda p: tip - 0.03 - p[:, 2], lambda p: p[:, 1] - 0.02)
    throat = rope([(0, 0.0, 0.64, 0.05), (0, 0.003, 0.7, 0.053), (0, 0.004, 0.74, 0.0535)])
    return [sculpt(join(0.022, skin, throat), 0.0036, wash(SKIN, (lambda p: 0.4 * fade(p[:, 2], 0.675, 0.715), SKIN_DEEP)), 'spine', 0, 'skin')]


def two_sides(half):
    """A flat shape from its right half, a line that starts and ends in the middle."""
    return flat_shape(half + [(-x, z) for x, z in reversed(half)])


def collar(form, color, light, over=None):
    """The turned-down collar of an open shirt, cut from one piece: it stands around the neck, folds over and ends in two points in front.
    `form` is the shirt before the neck is cut out; `over` is what else the collar lies on, such as a vest."""
    base = join(0.014, form, over) if over else form
    behind = two_sides([(0.0, 0.8), (0.1, 0.8), (0.103, 0.697), (0.095, 0.68), (0.06, 0.671), (0.0, 0.668)])
    wing = flat_shape([(0.0465, 0.8), (0.101, 0.8), (0.103, 0.685), (0.066, 0.611), (0.0045, 0.643), (0.037, 0.716)])
    way = lambda p: np.where(p[:, 1] < 0, wing(np.stack([ax(p), p[:, 1], p[:, 2]], 1)), behind(p))
    fold = keep(0.004, skin_of(base, -0.009, 0.0098), way, lambda p: 0.6 - p[:, 2])
    fold = swell(fold, lambda p: -0.0011 * bump(way(p), -0.0062, 0.0015) * np.where(p[:, 1] < 0, fade(ax(p), 0.022, 0.034), 1.0))  # the seam along its edge
    stand = rope([(0.0745 * math.sin(a), 0.001 - 0.069 * math.cos(a), 0.7125 - 0.006 * math.cos(a), 0.0112) for a in np.linspace(0.6, math.tau - 0.6, 22)], 3)
    return sculpt(join(0.006, fold, stand), 0.0024, wash(color, (lambda p: 0.45 * fade(p[:, 2], 0.68, 0.715), light)), 'spine', 0.9, share=0.4)


def buttons(form, spots, color='#ffffff', r=0.0052, lift=0.003):
    y = front_of(form)
    return sculpt(join(0, *[egg((x, float(y(x, z)[0]) - lift, z), (r, 0.0026, r * 0.72), 2, 2.4) for x, z in spots]), 0.0013, color, dressed(form), 0.3, 'shiny')


def bow(at, color, deep, bone, size=1.0, tails=0.09, front=True, wide=0.36):
    """Two loops, two ends and a knot."""
    x, y, z = at
    d = -1 if front else 1
    s = size
    parts = []
    for k in (1, -1):
        parts.append(rope([(x + 0.004 * k, y, z, 0.011 * s), (x + 0.03 * k * s, y + 0.012 * d, z + 0.016 * s, 0.02 * s), (x + 0.057 * k * s, y + 0.012 * d, z + 0.012 * s, 0.0205 * s), (x + 0.07 * k * s, y + 0.006 * d, z + 0.002 * s, 0.013 * s)], 5, 0.5, (0, 0, 1)))
        parts.append(rope([(x + 0.003 * k, y, z, 0.01 * s), (x + 0.018 * k * s, y + 0.01 * d, z - tails * 0.45, 0.0145 * s), (x + 0.032 * k * s, y + 0.007 * d, z - tails, 0.017 * s)], 5, wide, (1, 0, 0)))
    parts[1], parts[3] = (keep(0.002, f, lambda p, k=k: z - tails * 0.96 - 0.35 * (np.abs(p[:, 0] - x) - 0.028 * s) - p[:, 2]) for f, k in ((parts[1], 1), (parts[3], -1)))
    knot = egg((x, y + 0.008 * d, z), (0.0135 * s, 0.0115 * s, 0.0155 * s), 2.6)
    way = lambda p: np.arctan2(p[:, 2] - z, np.abs(p[:, 0] - x) + 1e-6)
    form = swell(join(0.004, *parts), lambda p: 0.0016 * np.cos(way(p) * 13) * fade(length(p - np.array(at)), 0.012, 0.02))
    return [sculpt(form, 0.0024, wash(color, (lambda p: 0.55 * fade(0.03 * s - length(p - np.array(at)), 0, 0.018), deep)), bone, 0.8), sculpt(knot, 0.0024, color, bone, 0.8)]


def swinging(body, arm=None, share=0.8, top=0.4, low=0.12, knee=0.0):
    """Long cloth: like dressed(), and its lower part follows the legs, near the ground also the lower legs."""
    upper = dressed(body, arm)

    def bone(p):
        out = upper(p)
        t, left = share * (1 - fade(p[:, 2], low, top)), fade(p[:, 0], -0.08, 0.08)
        k = knee * (1 - fade(p[:, 2], 0.12, 0.26))
        hips = out['hips']
        out['hips'] = hips * (1 - t)
        for s, side in (('L', left), ('R', 1 - left)):
            out[f'legUp{s}'], out[f'legLow{s}'] = hips * t * side * (1 - k), hips * t * side * k
        return out
    return bone


def fluff(points, r, color, shade, bone, closed=True, count=None, seed=1, outline=0.8):
    """A fur edge along (x, y, z) points: a soft roll of little tufts."""
    rnd = np.random.default_rng(seed)
    line = curve([(*p, r) if len(p) == 3 else p for p in points], 10, closed)
    if closed:
        line = line[:-1]
    steps = np.linalg.norm(np.diff(line[:, :3], axis=0, append=line[:1, :3] if closed else line[-1:, :3]), axis=1)
    total = steps.sum()
    n = count or int(total / (r * 0.26))
    at = np.interp(np.arange(n) / n * total, np.concatenate([[0], np.cumsum(steps)])[:len(line)], np.arange(len(line)))
    puffs = []
    for i, u in enumerate(at):
        c = line[int(u) % len(line)]
        a = i * 2.4
        t = line[(int(u) + 1) % len(line)][:3] - line[int(u) - 1][:3]
        t /= max(np.linalg.norm(t), 1e-9)
        e = np.cross(t, (0.3, 0.2, 0.93))
        e /= np.linalg.norm(e)
        f = np.cross(t, e)
        way = e * math.cos(a) + f * math.sin(a)
        q = c[:3] + way * c[3] * 0.42
        tip = q + (way * 0.55 + t * rnd.uniform(-0.3, 0.3) + (0, 0, -0.25)) * c[3] * rnd.uniform(0.8, 1.15)
        puffs.append(rope([(*q, c[3] * 0.44), (*((q + tip) / 2), c[3] * 0.36), (*tip, c[3] * 0.1)], 2))
    core = rope([(*c[:3], c[3] * 0.6) for c in line[::3]], 0, closed=closed)
    deep = lambda p: 0.55 * fade(-core(p), -c[3] * 0.45, c[3] * 0.05)
    return sculpt(join(r * 0.12, core, *puffs), max(0.0026, r * 0.11), wash(color, (deep, shade)), bone, outline, folds=0.8, share=0.36)


def loop_at(form, z, n=22, lift=0.0, p=people.BP):
    """Points around a garment at a height."""
    out = []
    for a in np.linspace(0, 2 * math.pi, n, endpoint=False):
        way = np.array((math.sin(a), -math.cos(a)))
        t = np.linspace(0.02, 0.36, 700)
        d = form(np.column_stack([way[0] * t, way[1] * t, np.full(700, z)]))
        r = t[np.argmax(d > 0)] + lift
        out.append((way[0] * r, way[1] * r, z))
    return out


# ---- Dad -----------------------------------------------------------------------------------------------------------

def dad(n, title, pieces, clips):
    use_face(1.0)
    top = {'Head': lambda: on_head(head(size=1.22, blush=0.3)), 'Neck': neck, 'Eyes': lambda: on_head(grown_eyes((0.0235, 0.0165), (0.0128, 0.0146))), 'Brows': lambda: on_head(brows(high=0.93, thick=0.0088)),
           'Mouth': lambda: on_head(smile(), disc((-0.092, 0.822), (0.0036, 0.0036), '#a8683f', 'head', 0.0016, seg=16, rings=2, look='skin')),
           'Glasses': lambda: on_head(glasses('#2f2826', '#6a5c58', 0.0575, 0.0375, 5.0, 0.95)[0]), 'Lenses': lambda: on_head(glasses('#2f2826', '#6a5c58', 0.0575, 0.0375, 5.0, 0.95)[1]),
           'Hair': lambda: on_head(hair(seed=9, part=0.75, calm=0.8, tufts=((-1.15, 0.42, 0.075), (-1.45, 0.62, 0.07), (-0.8, 0.3, 0.06))))}
    return person(f'dad-{n}-ver02', f'Dad ver02, {title}', {**top, **pieces}, DAD, clips, held=True)


def dad_1():
    """A white polo shirt with blue, shorts and badminton shoes."""
    blue, navy, light = '#3f86cc', '#33508c', '#6fa9e4'
    shape, bone, paint, end = tee('#fbfcff', '#cdd6ea', light='#ffffff', vee=OPEN_NECK)
    stripe = keep(0.002, skin_of(shape, -0.004, 0.0024), lambda p: np.abs(p[:, 1] - 0.002) - 0.021, lambda p: 0.068 - ax(p), lambda p: 0.59 - p[:, 2] - 0.8 * np.maximum(0, ax(p) - 0.12), lambda p: arm_way(p) - end + 0.004)
    hem = keep(0.002, skin_of(shape, -0.004, 0.0028), lambda p: end - 0.0145 - arm_way(p), lambda p: 0.14 - ax(p))
    placket = strip(shape.whole, [(0, 0.572), (0, 0.66)], 0.0125, -0.006, 0.0036, 0)
    placket = cut(0.0015, placket, neck_hole(*OPEN_NECK)[1])
    placket = swell(placket, lambda p: -0.0011 * bump(ax(p), 0.0095, 0.0012))
    shirt = lambda: [sculpt(shape, 0.0033, paint, bone, shape.line), sculpt(join(0, stripe, hem), 0.0025, blue, bone, 0.3, share=0.4), sculpt(placket, 0.0022, blue, bone, 0.5), collar(shape.whole, blue, light),
                     buttons(shape.whole, ((0, 0.582), (0, 0.61)), lift=0.0045)]
    return dad(1, 'badminton', {'Chest': lambda: open_chest(shape.whole), 'Shirt': shirt, 'Hands': lambda: hands(1.0), 'Shorts': lambda: shorts(navy, '#24396b', 0.215, trim='#a9cdf3'), 'Legs': legs, 'Socks': lambda: socks('#fbfcff', high=0.142),
                                'Shoes': lambda: trainers(blue, '#2a66a8', stripes='#ffffff')}, _held((-1.25, -0.3, 0)))


def sandals():
    """Straw sandals over white socks with a parted toe."""
    s = Shoe(0.1, 0.92, 0.043)
    s.hole = None
    s.slab(0.0, 0.0085, 0.004, '#5d3b22')
    s.slab(0.007, 0.0215, 0.0062, wash('#b98a54', (lambda p: 0.5 * fade(np.cos(p[:, 1] * 2 * math.pi / 0.0085), -0.2, 0.9), '#8f6438')), lambda p: 0.0009 * np.cos(p[:, 1] * 2 * math.pi / 0.0085))
    part = lambda p: -0.0075 * bump(p[:, 0], 0.0985, 0.0032) * fade(-p[:, 1], 0.095, 0.125)
    s.body(wash('#fbfaf6', (lambda p: 0.3 * fade(-p[:, 2], -0.05, -0.02), '#c9cad8')), part)
    top = s.top
    for k in (1, -1):
        pts = []
        for t in np.linspace(0, 1, 7):
            x, y = 0.0985 + (0.088 + 0.049 * k - 0.0985) * t ** 0.85, -0.108 + 0.098 * t
            pts.append((x, y, float(top(np.array([x - 0.008 * k * t ** 3]), np.array([y]))[0]) + 0.003 - 0.03 * t ** 5, 0.0078))
        s.add(rope(pts, 4, 0.75, (0, 0, 1)), 0.0024, wash('#7a4a2a', (lambda p: 0.4 * fade(p[:, 2], 0.07, 0.085), '#a06a40')), 0.6)
    s.add(rope([(0.0985, -0.11, 0.03, 0.005), (0.0985, -0.108, float(top(np.array([0.0985]), np.array([-0.108]))[0]) + 0.006, 0.007)], 0), 0.0022, '#7a4a2a', 0.5)
    leg = rope([(0.0875, 0.006, 0.06, 0.0435), (0.087, 0.006, 0.13, 0.044)], 0)
    leg = swell(leg, lambda p: -0.0012 * bump(ax(p) - 0.088, 0.0, 0.002) * (p[:, 1] > 0))
    return s.done() + both(sculpt(leg, 0.0034, '#fbfaf6', 'legLowL', 0.8))


def bare_arms(start=ARM_ELBOW + 0.012):
    """Hands with the arm only from `start` metres below the shoulder, as far as the sleeve shows it: the rest came through the cloth."""
    out = hands(1.0)
    for s in out:
        only(s, arm_way(np.asarray(s.pts)) > start)
    return out


def dad_2():
    """The samurai: a kimono, wide pleated trousers, a golden sash and an open coat with broad sleeves."""
    haori, lining, border, kimono, gold = '#2f3b5e', '#1f2740', '#5f88b6', '#40609a', '#dbab3f'
    under = trunk(0.004, 0.36)
    under = swell(under, lambda p: ARMPIT(p))
    shirt = cut(0.004, under, *neck_hole(0.6, 0.06, 0.004))
    half = lambda z: np.interp(z, (0.14, 0.2, 0.32, 0.45, 0.55, 0.64, 0.7, 0.75), (0.106, 0.098, 0.084, 0.069, 0.065, 0.0655, 0.069, 0.071))  # the open front of the coat
    below = lambda p: np.minimum(np.maximum(ax(p) - half(p[:, 2]) - 0.018, p[:, 1] + 0.02), 0.672 - p[:, 2])  # what one can see of the clothes under it; the rest came out below the arm
    lap = lambda line, color, low, high, wide=0.0165: sculpt(swell(strip(under, line, wide, low, high, 5, 0.003), lambda p: 0 * p[:, 0]), 0.0024, color, 'spine', 0.5)
    around = lambda a, b, z, r, color, start, drop: sculpt(rope([(a * math.sin(t), 0.003 - b * math.cos(t), z - 0.004 * math.cos(t) - drop * float(fade(math.cos(t), 0.25, 0.75)), r * (1 - 0.45 * float(fade(math.cos(t), 0.3, 0.75)))) for t in np.linspace(start, math.tau - start, 24)], 3), 0.0024, color, 'spine', 0.6)  # the bands go on behind the neck
    chest = lambda: [sculpt(keep(0.004, shirt, below), 0.0042, wash(kimono, (lambda p: 0.3 * fade(-p[:, 2], -0.5, -0.42), '#2c4574')), dressed(under)),
                     lap([(-0.056, 0.715), (-0.04, 0.665), (-0.004, 0.61)], '#ffffff', -0.004, 0.003, 0.012), lap([(0.056, 0.715), (0.038, 0.665), (-0.006, 0.596)], '#ffffff', -0.004, 0.0042, 0.012), around(0.0665, 0.0615, 0.7105, 0.0095, '#ffffff', 0.92, 0.006), around(0.0785, 0.073, 0.7025, 0.0105, '#5678b4', 0.8, 0.02),
                     lap([(-0.0775, 0.71), (-0.054, 0.645), (-0.006, 0.575)], '#5678b4', -0.004, 0.0056), lap([(0.0775, 0.71), (0.052, 0.64), (0.0, 0.565), (-0.075, 0.478)], '#5678b4', -0.004, 0.0088)]
    sash = loft([(0.402, 0, 0, 0.166, 0.134), (0.44, 0, 0, 0.1675, 0.1355), (0.478, 0, 0, 0.164, 0.132)], people.BP, 0.007)
    sash = keep(0.004, sash, below)
    sash = swell(sash, lambda p: -0.0026 * (bump(p[:, 2], 0.425 + 0.004 * np.sin(turned_round(p) * 2), 0.0028) + bump(p[:, 2], 0.452 + 0.004 * np.cos(turned_round(p) * 3), 0.0028)))
    rows = ((0.2, 0.2, 0.166), (0.32, 0.181, 0.147), (0.42, 0.171, 0.138))
    arm, inner_arm = long_sleeve(ARM_WRIST - 0.022, 0.036), long_sleeve(9, 0.036, -0.0085)
    inner_arm = keep(0.004, inner_arm, lambda p: ARM_ELBOW + 0.02 - arm_way(p))
    outer = join(0.016, bag(rows, 0.009), mirrored(arm))
    wave = lambda p: 0.004 * np.cos(7 * turned_round(p) + 0.6) * fade(-p[:, 2], -0.42, -0.25) * (1 - in_sleeve(p, 0.1)) + creased(p, 0.004) * in_sleeve(p, 0.1) * (arm_way(p) < ARM_WRIST - 0.06) + armhole(p, 0.002)
    outer = swell(outer, wave)
    hollow = swell(bag(((0.16, 0.2, 0.166), *rows), 0.0), lambda p: 0.004 * np.cos(7 * turned_round(p) + 0.6) * fade(-p[:, 2], -0.42, -0.25))
    gap = lambda p: ax(p) - half(p[:, 2])  # how far from the open front
    nape = two_sides([(0.0, 0.8), (0.0935, 0.8), (0.0955, 0.7), (0.089, 0.682), (0.05, 0.672), (0.0, 0.67)])
    opening = Form(lambda p: smax(gap(p), p[:, 1] + 0.02, 0.002), (-0.14, -0.22, 0.14), (0.14, 0.0, 0.78))
    coat = cut(0.003, outer, hollow, mirrored(inner_arm), opening, egg((0, 0.004, 0.74), (0.082, 0.078, 0.07)))
    bone = swinging(bag(rows, 0.009), arm, 0.75, 0.38, 0.12)
    rail = keep(0.003, skin_of(outer, -0.0105, 0.0066), lambda p: np.where(p[:, 1] < 0, np.maximum(-gap(p) - 0.0005, gap(p) - 0.0245), nape(p)), lambda p: 0.199 - p[:, 2])
    rail = cut(0.004, rail, egg((0, 0.004, 0.745), (0.0835, 0.0795, 0.066)))
    mons = [badge(outer, [(0.111 * k + 0.0115 * math.cos(a), 0.585 + 0.0115 * math.sin(a)) for a in np.linspace(0, 6.283, 18, endpoint=False)], -0.003, 0.0028) for k in (1, -1)]
    paint = wash(haori, (lambda p: 0.4 * fade(p[:, 2], 0.55, 0.68), '#465680'), (lambda p: fade(-hollow(p), -0.0035, -0.0005) * (1 - in_sleeve(p, 0.1)), lining), (lambda p: fade(-inner_arm(p * np.where(p[:, :1] < 0, -1, 1) ** np.array((1, 0, 0))), -0.0035, -0.0005) * in_sleeve(p, 0.12), lining))
    wear = lambda: [sculpt(coat, 0.0039, paint, bone), sculpt(rail, 0.0027, wash(border, (lambda p: 0.4 * fade(p[:, 2], 0.5, 0.66), '#86a9cf')), bone, 0.6, share=0.4), sculpt(join(0, *mons), 0.0019, '#e8eef8', bone, 0)]

    def hakama():
        pants = skirt('#3a4468', '#232b47', '#525e88', 0.08, 13, rows=((0.08, 0.198, 0.166), (0.2, 0.182, 0.15), (0.32, 0.163, 0.132), (0.42, 0.151, 0.12)), bone=swinging(under, None, 0.9, 0.36, 0.12, 0.7), deep_fold=0.0105)
        return pants
    return dad(2, 'samurai', {'Chest': lambda: open_chest(under, 0.6), 'Kimono': chest, 'Haori': wear, 'Obi': lambda: [sculpt(sash, 0.0034, wash(gold, (lambda p: 0.35 * bump(p[:, 2], 0.44, 0.01), '#f3cf75')), 'hips', 0.8), *bow((0, -0.142, 0.442), gold, '#a87c22', 'hips', 0.95, 0.1)],
                              'Hakama': hakama, 'Hands': bare_arms, 'Sandals': sandals}, _held((-0.95, 0.1, -0.75)))


def dad_3():
    """The inventor: a vest with glowing marks over a white shirt with rolled-up sleeves."""
    vest, dark, light, glow, white = '#4f7a94', '#39596e', '#6f9bb4', '#74ecf5', '#fbfcff'
    body = loft([(0.325, 0, 0, 0.161, 0.129), (0.38, 0, 0, 0.1595, 0.1275), (0.44, 0, 0, 0.157, 0.1265), (0.5, 0, 0, 0.1535, 0.1245), (0.58, 0, 0, 0.1435, 0.1165), (0.64, 0, 0, 0.13, 0.104), (0.685, 0, 0, 0.097, 0.082), (0.71, 0, 0, 0.066, 0.06)], people.BP, 0.008)
    arm = keep(0.006, rope([(*mid(SHOULDER, ELBOW, -0.2), 0.05), (*SHOULDER, 0.0585), (*mid(SHOULDER, ELBOW, 0.5), 0.062), (*mid(SHOULDER, ELBOW, 1.0), 0.0615)]), lambda p: arm_way(p) - ARM_ELBOW * 0.92)
    whole = swell(join(0.014, body, mirrored(arm)), lambda p: ARMPIT(p) + armhole(p) - 0.004 * np.maximum(0, np.sin(arm_way(p) * 2 * math.pi / 0.03 + np.cos(round_arm(p)))) * fade(arm_way(p), 0.06, 0.09) * in_sleeve(p) - 0.0022 * bump(p[:, 0], 0.012, 0.0022) * fade(-p[:, 1], 0.02, 0.05))
    shirt = cut(0.005, whole, *neck_hole(*OPEN_NECK))
    bone = dressed(body, arm, elbow=False)
    roll = rope([(*mid(SHOULDER, ELBOW, 0.78), 0.0665), (*mid(SHOULDER, ELBOW, 0.92), 0.0685), (*mid(SHOULDER, ELBOW, 1.06), 0.066)], 2)
    a, b = ARM_ELBOW * 0.78, ARM_ELBOW * 1.06
    roll = keep(0.006, cut(0.004, roll, rope([(*mid(SHOULDER, ELBOW, 0.95), 0.053), (*mid(SHOULDER, ELBOW, 1.4), 0.056)], 0)), lambda p: a - arm_way(p), lambda p: arm_way(p) - b)
    roll = swell(roll, lambda p: -0.0026 * bump(arm_way(p), (a + b) / 2 + 0.004 * np.sin(2 * round_arm(p)), 0.0028) + 0.0018 * np.cos(5 * round_arm(p)))
    wear = lambda: [sculpt(shirt, 0.0037, wash(white, (lambda p: 0.3 * fade(-p[:, 2], -0.45, -0.34), '#c5cfe0')), bone), *both(sculpt(roll, 0.0031, white, 'armUpL', 0.9)), collar(whole, white, '#ffffff', cloth_), buttons(whole, [(0.0, z) for z in (0.37, 0.43, 0.49, 0.55, 0.61)], '#dfe5ee', lift=0.0018)]
    outer, inner = trunk(0.018, 0.34, 0.72), trunk(-0.006, 0.3, 0.74)  # it lies close to the shirt
    edge = lambda z: np.radians(17 + 15 * fade(z, 0.54, 0.69))
    gap = lambda p: (np.abs(turned_round(p)) - edge(p[:, 2])) * 0.14
    front = Form(lambda p: smax(gap(p), p[:, 1] + 0.02, 0.002), (-0.14, -0.22, 0.3), (0.14, 0.0, 0.78))
    holes = mirrored(rope([(*mid(SHOULDER, ELBOW, -0.05), 0.066), (*mid(SHOULDER, ELBOW, 1.0), 0.09)], 0))
    cloth_ = keep(0.004, outer, lambda p: 0.362 - p[:, 2])
    pads = lambda p: 0.0022 * np.sin(p[:, 2] * 2 * math.pi / 0.016) * fade(np.abs(turned_round(p)), 1.9, 2.2) * fade(p[:, 2], 0.46, 0.48) * fade(-p[:, 2], -0.6, -0.58)
    body_ = cut(0.008, swell(cloth_, pads), inner, front, holes, egg((0, 0.004, 0.735), (0.085, 0.08, 0.05)))
    seam = lambda p: -0.0016 * (bump(gap(p), 0.0125, 0.0018) * (p[:, 1] < 0) + bump(p[:, 2], 0.397, 0.002))
    body_ = swell(body_, seam)
    hang = dressed(body)
    on = lambda line, wide, low, high: strip(outer, line, wide, low, high, 3)
    pair = lambda line, *more: join(0, on(line, *more), on([(-x, z) for x, z in line], *more))
    shield = lambda s: [(-0.093 + x * s, 0.585 + z * s) for x, z in ((-0.024, 0.021), (0, 0.027), (0.024, 0.021), (0.0235, -0.002), (0.0155, -0.018), (0, -0.0295), (-0.0155, -0.018), (-0.0235, -0.002))]
    marks = lambda: [sculpt(body_, 0.0031, wash(vest, (lambda p: 0.4 * fade(p[:, 2], 0.55, 0.67), light), (lambda p: fade(-(p[:, 2] - 0.397), -0.001, 0.001) + fade(-gap(p), -0.0135, -0.0115) * (p[:, 1] < 0), dark)), hang),
                     sculpt(pair([(0.062, 0.53), (0.098, 0.512), (0.135, 0.52)], 0.0022, -0.002, 0.001), 0.0017, dark, hang, 0),
                     sculpt(pair([(0.068, 0.462), (0.108, 0.425)], 0.0105, -0.003, 0.0026), 0.0022, dark, hang, 0.3), sculpt(pair([(0.07, 0.46), (0.106, 0.427)], 0.0068, -0.002, 0.0046), 0.0019, wash(glow, (lambda p: 0.4 + 0 * p[:, 0], '#c9fbff')), hang, 0.2, 'shiny'),
                     sculpt(on([(0.076, 0.585), (0.112, 0.585)], 0.0118, -0.003, 0.0026), 0.0022, dark, hang, 0.3), sculpt(on([(0.079, 0.585), (0.109, 0.585)], 0.0078, -0.002, 0.0046), 0.0019, wash(glow, (lambda p: 0.4 + 0 * p[:, 0], '#c9fbff')), hang, 0.2, 'shiny'),
                     sculpt(badge(outer, shield(1.18), -0.003, 0.003), 0.0021, dark, hang, 0.4), sculpt(badge(outer, shield(0.92), -0.002, 0.005), 0.0019, glow, hang, 0.2, 'shiny'), sculpt(badge(outer, shield(0.52), -0.002, 0.0066), 0.0017, '#c9fbff', hang, 0, 'shiny'),
                     sculpt(keep(0.003, skin_of(outer, -0.003, 0.0034), lambda p: np.abs(np.abs(turned_round(p)) - 1.02) - 0.17, lambda p: np.abs(p[:, 2] - 0.655) - 0.016, lambda p: -holes(p) + 0.002), 0.0022, wash(glow, (lambda p: 0.4 + 0 * p[:, 0], '#c9fbff')), hang, 0.4, 'shiny')]
    return dad(3, 'inventor', {'Chest': lambda: open_chest(body), 'Shirt': wear, 'Vest': marks, 'Hands': lambda: hands(1.0), 'Trousers': lambda: trousers('#4a4e5b', '#343743', 0.1, slim=0.95), 'Shoes': lambda: trainers('#5f8098', '#436075', '#eef2f5')}, _aiming())


# ---- Mom -----------------------------------------------------------------------------------------------------------

def beanie(color='#5a5054', dark='#40383c', light='#766a6e'):
    """A knitted hat with a ribbed edge and a short brim; its top flops back a little."""
    cy, base = 0.004, 0.965
    r = lambda p: turned_round(p, 0, cy)
    dome = join(0.05, egg((0, cy, base + 0.05), (0.19, 0.187, 0.148), 2.0, 2.3), egg((0.01, cy + 0.045, base + 0.135), (0.12, 0.115, 0.075)))
    dome = keep(0.008, dome, lambda p: base + 0.03 - p[:, 2])
    dome = swell(cut(0.003, dome, egg((0, cy, base), (0.172, 0.17, 0.15))), lambda p: knitted(p, cy, 0.0105, 54, 0.0009) + 0.0045 * np.cos(5 * r(p) + 1 + 9 * (p[:, 2] - base)) * fade(p[:, 2], base + 0.075, base + 0.12) - 0.006 * bump(p[:, 2], base + 0.079 + 0.006 * np.sin(3 * r(p)), 0.007))
    ring = [(0.186 * math.cos(a), cy + 0.1835 * math.sin(a), base + 0.034, 0.0345) for a in np.linspace(0, 2 * math.pi, 28, endpoint=False)]
    edge = swell(rope(ring, 2, 0.34, (0, 0, 1), True), lambda p: 0.0023 * np.cos(46 * r(p)))
    skins = [sculpt(dome, 0.0036, wash(color, (lambda p: 0.4 * fade(p[:, 2], base + 0.1, base + 0.19), light)), 'head', crisp=False, share=0.36),
             sculpt(edge, 0.0031, wash(light, (lambda p: 0.85 * fade(-np.cos(46 * r(p)), -0.1, 0.9), dark)), 'head', 0.9, crisp=False, share=0.5), visor(base + 0.004, color, light, 0.152)]
    return lean(skins, -0.1, base)


def mom(n, title, pieces, clips):
    use_face(0.25)
    top = {'Head': lambda: on_head(head(size=1.12, blush=0.6)), 'Neck': neck, 'Eyes': lambda: on_head(grown_eyes((0.0255, 0.0225), (0.0165, 0.0202), 2)), 'Brows': lambda: on_head(brows(high=0.938, thick=0.0058)),
           'Mouth': lambda: on_head(grin()), 'Hair': lambda: on_head(long_hair(True, low=0.7, seed=11, part=0.15, fringe=0.98)), 'Hat': lambda: on_head(beanie())}
    return person(f'mom-{n}-ver02', f'Mom ver02, {title}', {**top, **pieces}, MOM, clips, held=True)


def jumper(color, dark, light, band):
    """A long-sleeved shirt with knitted bands."""
    body, arm = trunk(0.0, 0.362), long_sleeve()
    whole = swell(join(0.018, body, mirrored(arm)), lambda p: ARMPIT(p) + creased(p) * in_sleeve(p) + armhole(p))
    holes = neck_hole()[:1]
    form, bone = cut(0.006, whole, *holes), dressed(body, arm)
    ring = swell(neckband(whole, holes, 0.02, 0.0056), lambda p: 0.0007 * np.cos(60 * turned_round(p)))
    return lambda: [sculpt(form, 0.0039, wash(color, (lambda p: 0.4 * fade(p[:, 2], 0.56, 0.68), light), (lambda p: 0.3 * fade(-p[:, 2], -0.44, -0.36), dark)), bone), sculpt(ring, 0.0026, band, bone, 0.5, share=0.5), *bands(band, '#1c2a4e')], whole


def mom_1():
    """The cook: a blue shirt under a long cream apron, turned-up jeans and canvas shoes."""
    blue, navy, cream, seam, light = '#5da7e2', '#2f4377', '#f8ebcd', '#d3ba8b', '#fff8e6'
    shirt, whole = jumper(blue, '#3f86c4', '#86c2f0', navy)
    rows = ((0.188, 0.199, 0.161), (0.3, 0.18, 0.146), (0.42, 0.1665, 0.1345))
    outer, inner = bag(rows, 0.008), bag(((0.15, 0.2, 0.162), *rows), 0.0)
    wave = lambda p: 0.0055 * np.cos(7 * turned_round(p) + 0.8) * fade(-p[:, 2], -0.42, -0.24) - 0.004 * bump(p[:, 2], 0.462 + 0.003 * np.cos(4 * turned_round(p)), 0.006) + 0.002 * np.cos(18 * turned_round(p)) * bump(p[:, 2], 0.445, 0.014)
    half = lambda z: np.radians(np.interp(z, (0.19, 0.46, 0.53, 0.6), (84, 80, 46, 35)))
    side = lambda p: (np.abs(turned_round(p)) - half(p[:, 2])) * 0.15
    apron = keep(0.004, cut(0.003, swell(outer, wave), swell(inner, wave)), side, lambda p: p[:, 2] - 0.598)
    rim = lambda p: np.maximum(np.maximum(side(p), p[:, 2] - 0.598), 0.19 - p[:, 2])
    apron = swell(apron, lambda p: -0.0013 * bump(rim(p), -0.009, 0.002))
    bone = swinging(outer, None, 0.8, 0.4, 0.12)
    shape = [(0.082 + x, 0.335 + z) for x, z in ((-0.046, 0.04), (0.046, 0.04), (0.046, -0.03), (0.034, -0.042), (-0.034, -0.042), (-0.046, -0.03))]
    bags = []
    for k in (1, -1):
        pts = [(x * k, z) for x, z in shape]
        f = flat_shape(pts)
        bags.append(swell(badge(swell(outer, wave), pts, -0.004, 0.0056, 0.0035), lambda p, f=f: -0.0014 * bump(f(p), -0.0055, 0.0016) - 0.0014 * bump(p[:, 2], 0.361, 0.0018)))
    y = front_of(outer)
    ties = []
    for k in (1, -1):
        x = 0.07 * k
        ties.append(rope([(x, float(y(x, 0.585)[0]) - 0.001, 0.585, 0.0135), (0.073 * k, float(y(0.073, 0.635)[0]) + 0.004, 0.637, 0.0135), (0.075 * k, -0.045, 0.695, 0.0135), (0.066 * k, 0.02, 0.712, 0.0135), (0.045 * k, 0.075, 0.697, 0.0135), (0.0, 0.092, 0.685, 0.0135)], 5, 0.3, (1, 0, 0)))
    belt = [(x, yy, z) for x, yy, z in loop_at(whole, 0.462, 30, 0.003) if yy > -0.05]
    belt = sorted(belt, key=lambda q: -math.atan2(q[0], -q[1]) if q[0] >= 0 else -math.atan2(q[0], -q[1]) - 2 * math.pi)
    belt = rope([(*q, 0.0115) for q in belt], 3, 0.35, (0, 0, 1))
    wear = lambda: [sculpt(apron, 0.0036, wash(cream, (lambda p: 0.4 * fade(p[:, 2], 0.45, 0.59), light), (lambda p: 0.25 * fade(-p[:, 2], -0.3, -0.2), seam)), bone), sculpt(join(0, *bags), 0.0025, wash(cream, (lambda p: 0.55 + 0 * p[:, 0], light)), bone, 0.6, share=0.4),
                    sculpt(join(0, *ties), 0.0027, light, 'spine', 0.8), sculpt(belt, 0.0026, light, dressed(outer), 0.7), *bow((0, 0.143, 0.462), cream, seam, 'spine', 1.05, 0.12, False)]
    return mom(1, 'cook', {'Shirt': shirt, 'Chest': bare_neck, 'Apron': wear, 'Hands': hands, 'Jeans': lambda: trousers('#44639a', '#2f4875', 0.125, cuffs='#9db8d8', slim=0.95), 'Ankles': legs, 'Shoes': lambda: trainers('#474857', '#30313d', cap_='#ffffff', line='#474857')},
               _held((-1.94, 0, math.pi - 0.25)))


def open_coat(rows, arm, edge, wave, low, thick=0.0085, grow=0.0):
    """A coat that may stand open in front: its cloth, its outside, and how far a point is from the front edge."""
    outer = join(0.016, bag(rows, thick + grow), mirrored(arm))
    outer = swell(outer, lambda p: wave(p) * (1 - in_sleeve(p, 0.1)) + creased(p) * in_sleeve(p, 0.1) + armhole(p) + ARMPIT(p))
    inner = swell(bag((((rows[0][0] - 0.05), *rows[0][1:]), *rows), grow), lambda p: wave(p) - 0.005 * fade(p[:, 2], 0.45, 0.52))  # thicker where the folds of the armpits are
    gap = lambda p: (np.abs(turned_round(p)) - edge(p[:, 2])) * 0.14
    tools = [inner, egg((0, 0.002, 0.735), (0.078, 0.074, 0.058))]
    tools.append(Form(lambda p: smax(gap(p), p[:, 1] + 0.02, 0.002), (-0.16, -0.24, low - 0.05), (0.16, 0.0, 0.78)))
    return cut(0.003, outer, *tools), outer, inner, gap


def mom_2():
    """The fire mage: a red coat with cream borders, a short cape on the shoulders and a long one behind."""
    red, deep, light, gold, cream, brown = '#de5450', '#a8353f', '#f47d70', '#f0b43f', '#fbe5ad', '#7f4d2d'
    rows = ((0.205, 0.2, 0.164), (0.32, 0.178, 0.144), (0.42, 0.164, 0.132))
    arm = cut(0.003, long_sleeve(ARM_WRIST - 0.022, 0.014), keep(0.003, long_sleeve(9, 0.014, -0.009), lambda p: ARM_ELBOW + 0.01 - arm_way(p)))
    edge = lambda z: np.radians(12 + 14 * (1 - fade(z, 0.205, 0.42)) + 12 * fade(z, 0.6, 0.63))
    wave = lambda p: 0.0055 * np.cos(7 * turned_round(p) + 0.8) * fade(-p[:, 2], -0.42, -0.24)
    coat, outer, inner, gap = open_coat(rows, arm, edge, wave, 0.205)
    coat = keep(0.004, coat, lambda p: p[:, 2] - 0.645)  # the short cape covers it from here on
    bone = swinging(bag(rows, 0.0085), arm, 0.8, 0.4, 0.12)
    border = keep(0.002, skin_of(outer, -0.0075, 0.0034), lambda p: -gap(p) - 0.0005, lambda p: np.minimum(gap(p) - 0.018, p[:, 2] - 0.2325), lambda p: 0.206 - p[:, 2], lambda p: p[:, 2] - 0.63, lambda p: np.where(p[:, 2] < 0.24, -1.0, p[:, 1] + 0.01), lambda p: 0.02 * (in_sleeve(p, 0.09) - 0.5))
    ends = keep(0.002, skin_of(outer, -0.0075, 0.0034), lambda p: ARM_WRIST - 0.056 - arm_way(p), lambda p: 0.2 - ax(p))
    tunic = loft([(0.236, 0, 0, 0.17, 0.138), (0.33, 0, 0, 0.16, 0.128), (0.42, 0, 0, 0.152, 0.121), (0.5, 0, 0, 0.1525, 0.1235), (0.58, 0, 0, 0.1425, 0.1155), (0.64, 0, 0, 0.1285, 0.1025), (0.685, 0, 0, 0.095, 0.08), (0.7, 0, 0, 0.075, 0.066)], people.BP, 0.008)
    tunic = swell(tunic, lambda p: 0.0035 * np.cos(9 * turned_round(p)) * fade(-p[:, 2], -0.42, -0.26))
    tunic = cut(0.005, tunic, *neck_hole(0.655, 0.045))
    belt = swell(loft([(0.412, 0, 0, 0.1755, 0.1435), (0.437, 0, 0, 0.1765, 0.1445), (0.462, 0, 0, 0.1745, 0.1425)], people.BP, 0.006), lambda p: -0.0012 * (bump(p[:, 2], 0.4185, 0.0016) + bump(p[:, 2], 0.4555, 0.0016)))
    y = float(front_of(belt)(0, 0.437)[0])
    buckle = rope([(0.029 * a, y - 0.002, 0.437 + 0.0225 * b, 0.0058) for a, b in ((1, 0.8), (0.8, 1), (-0.8, 1), (-1, 0.8), (-1, -0.8), (-0.8, -1), (0.8, -1), (1, -0.8))], 2, closed=True)
    pin = rope([(-0.026, y - 0.004, 0.437, 0.0038), (0.022, y - 0.005, 0.437, 0.0036)], 0)
    wear = lambda: [sculpt(coat, 0.0039, wash(red, (lambda p: 0.4 * fade(p[:, 2], 0.5, 0.66), light), (lambda p: fade(-inner(p), -0.0035, -0.0005) * (1 - in_sleeve(p, 0.1)), deep)), bone), sculpt(join(0, border, ends), 0.0029, cream, bone, 0.6, share=0.4)]
    strap = lambda: [sculpt(belt, 0.0032, wash(brown, (lambda p: 0.4 * bump(p[:, 2], 0.445, 0.008), '#a56a41')), 'hips', 0.8), sculpt(join(0.002, buckle, pin), 0.0021, wash(gold, (lambda p: 0.5 * fade(p[:, 2], 0.44, 0.46), '#ffe08c')), 'hips', 0.6, 'shiny')]

    def shoulders(p):
        t = 0.85 * fade(ax(p), 0.1, 0.24)
        return {'spine': 1 - t, 'armUpL': t * (p[:, 0] > 0), 'armUpR': t * (p[:, 0] <= 0)}
    short = loft([(0.522, 0, 0, 0.325, 0.187), (0.58, 0, 0, 0.274, 0.172), (0.63, 0, 0, 0.224, 0.15), (0.665, 0, 0, 0.176, 0.121), (0.692, 0, 0, 0.106, 0.088)], 2.1, 0.005)
    swing_ = lambda p: 0.0065 * np.cos(8 * turned_round(p) + 0.4) * fade(-p[:, 2], -0.65, -0.55)
    out = swell(short, swing_)
    under = swell(loft([(0.48, 0, 0, 0.35, 0.195), (0.522, 0, 0, 0.315, 0.177), (0.58, 0, 0, 0.264, 0.162), (0.63, 0, 0, 0.214, 0.14), (0.665, 0, 0, 0.165, 0.11)], 2.1, 0.005), swing_)
    gap2 = lambda p: (np.abs(turned_round(p)) - np.radians(9 + 17 * (1 - fade(p[:, 2], 0.54, 0.68)))) * 0.17
    front = Form(lambda p: smax(gap2(p), p[:, 1] + 0.02, 0.002), (-0.2, -0.24, 0.48), (0.2, 0.0, 0.72))
    small = cut(0.003, out, under, front, egg((0, 0.002, 0.74), (0.082, 0.078, 0.062)))
    band = keep(0.002, skin_of(out, -0.0105, 0.0034), lambda p: -under(p) - 0.0015, lambda p: -gap2(p) * (p[:, 1] < 0) - 0.0008, lambda p: np.minimum(np.where(p[:, 1] < 0, gap2(p) - 0.014, 1.0), p[:, 2] - 0.5455), lambda p: 0.5235 - p[:, 2], lambda p: p[:, 2] - 0.692)
    yy = front_of(out)
    knobs = [egg((0.044 * k, float(yy(0.044 * k, 0.648)[0]) - 0.005, 0.648), (0.0135, 0.0095, 0.012)) for k in (1, -1)]
    chain = rope([(-0.042, knobs[0].lo[1] + 0.004, 0.646, 0.0036), (-0.02, knobs[0].lo[1] - 0.003, 0.638, 0.0036), (0.02, knobs[0].lo[1] - 0.003, 0.638, 0.0036), (0.042, knobs[0].lo[1] + 0.004, 0.646, 0.0036)], 5)
    capelet = lambda: [sculpt(small, 0.0039, wash(red, (lambda p: 0.45 * fade(p[:, 2], 0.58, 0.68), light), (lambda p: fade(-under(p), -0.0035, -0.0005), deep)), shoulders), sculpt(band, 0.0029, cream, shoulders, 0.6, share=0.4), sculpt(join(0, *knobs, chain), 0.0019, wash(gold, (lambda p: 0.5 * fade(p[:, 2], 0.648, 0.656), '#ffe08c')), 'spine', 0.6, 'shiny')]

    def high_boots():
        from kids_ver02 import boots
        out_ = boots(brown, '#4e2d1a', '#a0673f', '#5d3720', '#8d5836')
        cuff_ = rope([(0.0857, 0.003, 0.118, 0.077), (0.0855, 0.003, 0.2, 0.0715)], 0)
        zig = lambda p: 0.134 + 0.014 * np.abs(((leg_round(p) * 5 / (2 * math.pi)) % 1) - 0.5) * 2 - p[:, 2]
        cuff_ = keep(0.004, cut(0.003, cuff_, rope([(0.0857, 0.003, 0.1, 0.069), (0.0855, 0.003, 0.24, 0.0635)], 0)), zig, lambda p: p[:, 2] - 0.186)
        return out_ + both(sculpt(cuff_, 0.0031, wash('#a56e48', (lambda p: 0.4 * fade(p[:, 2], 0.15, 0.185), '#c08a60')), 'legLowL', 0.8))
    return mom(2, 'fire mage', {'Chest': bare_neck, 'Tunic': lambda: [sculpt(tunic, 0.0042, wash('#544752', (lambda p: 0.3 * fade(p[:, 2], 0.5, 0.65), '#6d5d6a')), swinging(tunic, None, 0.8, 0.4, 0.12))], 'Robe': wear, 'Belt': strap, 'Shoulders': capelet,
                                'Hood': lambda: hood_down(red, deep, 1.08, 0.014, 23), 'Cape': lambda: cape(red, deep, light, gold, 0.58), 'Leggings': lambda: trousers('#443b44', '#2f2830', 0.13, slim=0.88), 'Boots': high_boots, 'Hands': hands}, _with_staff())


def flakes(form, spots):
    """Snow crystals sewn on the hem."""
    lines = []
    for x, z, r in spots:
        for i in range(3):
            a = math.pi * i / 3 + math.pi / 6
            c, s = math.cos(a) * r, math.sin(a) * r * 0.62
            lines.append(strip(form, [(x - c, z - s), (x + c, z + s)], 0.0021, -0.002, 0.0022, 0))
            for k in (1, -1):
                for b in (0.6, -0.6):
                    t = a + b
                    lines.append(strip(form, [(x + 0.55 * c * k, z + 0.55 * s * k), (x + (0.55 * c + 0.36 * r * math.cos(t)) * k, z + (0.55 * s + 0.36 * r * 0.62 * math.sin(t)) * k)], 0.0016, -0.002, 0.002, 0))
    return join(0, *lines)


def mom_3():
    """The snow coat with fur at every edge, mittens and fur boots."""
    ice, deep, light, white, shade = '#9fd3f2', '#6aa9d4', '#d2edfc', '#fdfeff', '#bcd0e6'
    rows = ((0.185, 0.214, 0.174), (0.3, 0.189, 0.153), (0.42, 0.168, 0.136))
    arm = long_sleeve(ARM_WRIST - 0.016, 0.004)
    wave = lambda p: 0.005 * np.cos(6 * turned_round(p) + 0.8) * fade(-p[:, 2], -0.42, -0.24)
    coat, outer, inner, _ = open_coat(rows, arm, lambda z: -1.0 + 0 * z, wave, 0.185)
    bone = swinging(bag(rows, 0.0085), arm, 0.8, 0.4, 0.12)
    placket = swell(strip(outer, [(0, 0.19), (0, 0.42), (0, 0.665)], 0.0215, -0.004, 0.0058, 0, 0.004), lambda p: 0.0009 * np.sin(p[:, 2] * 420 + 3 * np.sin(p[:, 0] * 300)))
    slit = join(0, *[strip(outer, [(0.074 * k, 0.405), (0.118 * k, 0.442)], 0.0082, -0.003, 0.0044, 0) for k in (1, -1)])
    marks = flakes(outer, [(x * k, z, r) for k in (1, -1) for x, z, r in ((0.072, 0.258, 0.028), (0.135, 0.263, 0.025), (0.1, 0.315, 0.016), (0.158, 0.32, 0.013))])
    y = front_of(outer)
    cords = [rope([(x * k, float(y(x * k, z)[0]) - 0.006, z, 0.0042) for x, z in ((0.05, 0.645), (0.054, 0.615), (0.052, 0.585), (0.055, 0.56))], 4) for k in (1, -1)]
    balls = [fluff([(0.055 * k + 0.006 * math.cos(a), float(y(0.055 * k, 0.548)[0]) - 0.0125, 0.548 + 0.004 * math.sin(a)) for a in (0, 2.1, 4.2)], 0.0125, white, shade, 'spine', count=14) for k in (1, -1)]
    c = np.array(mid(ELBOW, WRIST, 0.9))
    u, v = np.array((1, 0, 1)) / math.sqrt(2), np.array((0, 1.0, 0))
    wrist = [tuple(c + (u * math.cos(a) + v * math.sin(a)) * 0.041) for a in np.linspace(0, 2 * math.pi, 9, endpoint=False)]
    neck_ = []
    for deg, r in ((13, 0.026), (40, 0.034), (80, 0.038), (120, 0.041), (150, 0.044), (180, 0.045)):
        a = math.radians(deg)
        neck_.append((0.122 * math.sin(a), 0.01 - 0.116 * math.cos(a), 0.65 + 0.054 * float(fade(deg, 10, 110)), r))
    neck_ += [(-x, yy, z, r) for x, yy, z, r in reversed(neck_[:-1])]
    wear = lambda: [sculpt(coat, 0.0041, wash(ice, (lambda p: 0.5 * fade(p[:, 2], 0.5, 0.66), light), (lambda p: 0.35 * fade(-p[:, 2], -0.36, -0.22), deep)), bone), sculpt(placket, 0.0031, white, bone, 0.5), sculpt(slit, 0.0023, white, bone, 0.5), sculpt(marks, 0.0018, '#ffffff', bone, 0, folds=0.3, share=0.5), sculpt(join(0, *cords), 0.0019, white, 'spine', 0.5)]
    fur = lambda: [fluff(loop_at(outer, 0.192, 26, -0.002), 0.027, white, shade, bone), *both(fluff(wrist, 0.025, white, shade, 'armLowL', seed=3)), fluff(neck_, 0.04, white, shade, 'spine', closed=False, seed=5), *balls,
                   sculpt(swell(egg((0, 0.14, 0.65), (0.118, 0.066, 0.086), 2.3), lambda p: 0.003 * np.cos(p[:, 0] * 70)), 0.0045, wash(ice, (lambda p: 0.4 * fade(p[:, 2], 0.65, 0.73), light)), 'spine')]

    def scarf():
        ring = rope([(0.064 * math.cos(a), 0.002 + 0.06 * math.sin(a), 0.703, 0.021) for a in np.linspace(0, 6.283, 16, endpoint=False)], 3, closed=True)
        return [sculpt(swell(ring, lambda p: 0.0016 * np.cos(40 * turned_round(p) + p[:, 2] * 200)), 0.0032, wash('#64a0b6', (lambda p: 0.4 * fade(p[:, 2], 0.7, 0.72), '#8cc1d3')), 'spine', 0.6)]

    def warm_boots():
        from kids_ver02 import boots
        ring = [(0.0855 + 0.0555 * math.cos(a), 0.003 + 0.0555 * math.sin(a), 0.172) for a in np.linspace(0, 2 * math.pi, 10, endpoint=False)]
        pair = boots('#eef4fc', '#a9bfd8', '#ffffff', '#c6d6e8', '#f6faff')
        for s in pair:  # snow white has no dark folds
            s.color = np.where(s.color.min(1, keepdims=True) > 0.3, 0.45 * s.color + 0.55 * np.array((0.87, 0.92, 0.98)), s.color)
        return pair + both(fluff(ring, 0.026, white, shade, 'legLowL', seed=8))
    return mom(3, 'snow coat', {'Coat': wear, 'Scarf': scarf, 'Fur': fur, 'Leggings': lambda: trousers('#46618a', '#304669', 0.13, slim=0.85), 'Boots': warm_boots, 'Mittens': lambda: hands(mitten='#fbfdff')}, _with_staff())


MODELS = {'dad-1-ver02': dad_1, 'dad-2-ver02': dad_2, 'dad-3-ver02': dad_3, 'mom-1-ver02': mom_1, 'mom-2-ver02': mom_2, 'mom-3-ver02': mom_3}

def build(name):
    """One of them, for the batches of BlenderBud."""
    from soft import track
    track(f'{name}-ver02', 'characters')
    info = MODELS[f'{name}-ver02']().save()
    print('BUILT', info['name'], 'size', *info['size'], 'triangles', info['triangles'])


if __name__ == '__main__':
    build_all(MODELS)
