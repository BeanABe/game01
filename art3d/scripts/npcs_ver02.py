# Author: Vu Le Minh
"""The people of the town, after their drawings in Origins/NPCs.
blender --background --python art3d/scripts/npcs_ver02.py [-- grandma-ver02 ...]"""
import json
import math
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.dont_write_bytecode = True
import kit  # noqa: E402
import people  # noqa: E402
import soft_people  # noqa: E402
import teachers_ver02  # noqa: E402
from be_ver02 import skirt  # noqa: E402
from kids_ver02 import boots  # noqa: E402
from npc_kit import *  # noqa: E402,F403
from npc_kit import _dot  # noqa: E402
from parents import _held, _swap  # noqa: E402
from parents_ver02 import bare_arms, bow, buttons, open_chest, open_coat  # noqa: E402
from people import Build, _armed, idle, walk  # noqa: E402
import soft  # noqa: E402
from soft import Figure, LINE, slits, track  # noqa: E402
from soft_people import _hair_paint  # noqa: E402

TITLES = kit.titles()
LIGHT = ('#fbcb9f', '#f3a27c', '#e08c66', '#f59a80')
TAN = ('#e6a878', '#d9825a', '#b9704a', '#e5805f')
OLD = ('#edb588', '#e08d6a', '#c27f58', '#ee9079')
WORN = ('#e3ab80', '#d57a5c', '#b0714e', '#dd8468')
GREY, SILVER = ('#8f8b8d', '#b9b4b5', '#5d595c'), ('#a19a9b', '#c9c2c2', '#6f696c')
BLACK, BROWN = ('#36302f', '#6a5c58', '#1f1a1a'), ('#4d3a34', '#80655a', '#2e2220')


def figure(name, top, pieces, build, clips=None, held=False):
    model = person(f'{name}-ver02', TITLES[name], {**top, **pieces}, build, clips, held)
    model.category = 'npcs'
    return model


def stoop(clips, back, up):
    """The same movements with a bent back and the head pushed forward."""
    def bent(base):
        def pose(t):
            out = base(t)
            for bone, k in (('spine', back), ('head', -up)):
                w = dict(out.get(bone, {}))
                x, y, z = w.get('turn', (0, 0, 0))
                w['turn'] = (x + k, y, z)
                out[bone] = w
            return out
        return pose
    return [(n, f, bent(m)) for n, f, m in clips]


# ---- the grandmother ------------------------------------------------------------------------------------------------------------

def grandma():
    tones(OLD, SILVER)
    use_face(0)
    plum_, deep, light, olive = '#7c4660', '#553046', '#946078', '#7d8352'
    rows = ((0.112, 0.17, 0.142), (0.25, 0.1695, 0.139), (0.42, 0.166, 0.134))
    big, small = sprig(), sprig(big=False)
    stamps = [(0, 0.035, 0.285, 0.03, -0.1, big), (0, 0.075, 0.625, 0.017, -0.35, small), (0, -0.125, 0.2, 0.026, 0.1, small), (0, 0.13, 0.19, 0.024, -0.2, small), (1, 0.11, 0.21, 0.027, 0.0, big), (1, -0.12, 0.215, 0.025, 0.1, small),
              (2, -0.04, 0.135, 0.0235, 2.4, small), (3, -0.04, 0.135, 0.0235, -2.4, small), (2, -0.02, 0.05, 0.016, 2.6, plum()), (3, -0.07, 0.09, 0.016, 0, plum()), (2, 0.06, 0.12, 0.018, 0, plum()), (3, 0.06, 0.12, 0.018, 0, plum())]
    sash_print = prints([(0, -0.1, 0.5, 0.0115, 0.5, small)])
    pieces, belt, bone, whole = kimono(plum_, deep, light, rows, stamps, ARM_WRIST - 0.035, 0.05, olive, edge='#87506b', inner='#efe2c8', sash_paint=[(lambda p: 0.3 * fade(p[:, 2], 0.5, 0.55), '#949a68'), *sash_print])

    def cords():
        ring = ring_at(belt, 0.489, 0.001, 40)
        cream = felt(wash('#d9bd8c', (lambda p: 0.5 * fade(np.sin((p[:, 0] + p[:, 1] * 0.7 + p[:, 2]) * 2 * math.pi / 0.009), -0.2, 0.8), '#f0dcb4')), 0.1)
        x, y, z = on_surface(belt, 0, 0.489)
        knot = [rope([(-0.017, y - 0.004, z + 0.002, 0.0066), (-0.006, y - 0.0095, z + 0.0095, 0.0066), (0.008, y - 0.011, z + 0.002, 0.0066), (0.0, y - 0.0095, z - 0.0095, 0.0066), (-0.011, y - 0.008, z - 0.002, 0.0064)], 5),
                rope([(0.018, y - 0.004, z - 0.001, 0.0066), (0.008, y - 0.008, z - 0.0085, 0.0062), (-0.006, y - 0.0125, z + 0.0, 0.0062), (0.006, y - 0.0085, z + 0.0105, 0.0066), (0.017, y - 0.004, z + 0.003, 0.006)], 5)]
        top_ = keep(0.004, swell(belt, 0.0045), lambda p: 0.541 - p[:, 2], lambda p: p[:, 2] - 0.5565)
        return [sculpt(rope([(*q, 0.0058) for q in ring], 0, closed=True), 0.0021, cream, 'spine', 0.6), sculpt(join(0.001, *knot), 0.0019, cream, 'spine', 0.6), sculpt(top_, 0.0027, felt('#e9d3b4'), 'spine', 0.6)]

    def pad():
        """The flat bow on the back."""
        y = on_surface(belt, 0, 0.49, front=False)[1]
        shape = join(0.006, egg((0, y + 0.02, 0.494), (0.122, 0.031, 0.066), 5, 3), egg((0, y + 0.02, 0.558), (0.117, 0.027, 0.02), 4, 2.4))
        shape = swell(shape, lambda p: -0.0016 * bump(p[:, 2], 0.448, 0.002) + 0.0014 * np.sin(p[:, 0] * 40 + 1) * fade(p[:, 2], 0.5, 0.56))
        tail = egg((0.0, y + 0.008, 0.428), (0.086, 0.0165, 0.026), 5, 4)
        at_ = lambda p: (p[:, 0], p[:, 2], np.where(p[:, 1] > y + 0.03, 1, 0))
        layers = [(lambda p: 0.35 * fade(p[:, 2], 0.5, 0.57), '#9aa06d'), *prints([(1, 0.035, 0.507, 0.0195, -0.15, sprig())], at_)]
        rim = [(x, 0.497 + z) for x, z in ((-0.1, -0.042), (0.1, -0.042), (0.09, 0.0), (0.086, 0.045))]
        return [sculpt(shape, 0.0031, felt(wash(olive, *layers), 0.2), 'spine', 0.9, borders=lambda p: wash(olive, *layers)(p, None)), sculpt(tail, 0.0031, felt(olive, 0.2), 'spine', 0.8),
                stitches(down(shape, rim[:2], False, 0.0004), 'spine', '#c3bd84'), stitches(down(shape, [(-0.108, 0.46), (-0.108, 0.54)], False, 0.0004), 'spine', '#c3bd84'), stitches(down(shape, [(0.108, 0.46), (0.108, 0.54)], False, 0.0004), 'spine', '#c3bd84')]

    def bun_hair():
        """Combed back from a parting into a bun low on the neck."""
        rnd = np.random.default_rng(3)
        edge = lambda p: np.interp(np.abs(turned_round(p, *HAIR_AT[:2])), (0, 0.45, 0.8, 1.05, 1.3, 1.6, 1.9, 2.4, 3.15), (1.0, 0.985, 0.955, 0.915, 0.9, 0.895, 0.835, 0.79, 0.782)) - p[:, 2]
        base = keep(0.014, egg(HAIR_AT, HAIR_R * 1.04, 2.1), edge)
        locks = []
        for k in (1, -1):
            for i in range(8):  # from the parting, around the temple and over the ear to the nape
                away = i / 7
                locks.append(sweep([(0.06 * k if i < 6 else 2.6 * k, abs(0.66 - 0.11 * i) + 0.03), ((0.5 + 0.09 * i) * k, 0.92 - 0.075 * i), ((1.08 + 0.1 * i) * k, 1.28 - 0.085 * i), ((1.62 + 0.09 * i) * k, 1.47 - 0.05 * i), ((2.25 + 0.05 * i) * k, 1.68), ((2.85 + 0.02 * i) * k, 1.86)], 0.0225, (0.008, 0.026, 0.029, 0.023, 0.015, 0.014), 0.7, 0.007))
            locks.append(rope([(*on_scalp(1.16 * k, 1.25, 0.002), 0.012), (*on_scalp(1.2 * k, 1.5, 0.002), 0.01), (*on_scalp(1.22 * k, 1.68, 0.0), 0.002)], 5, 0.6, (0, 1, 0)))
        for i in range(5):  # the crown, seen from behind
            a = math.pi + (i - 2) * 0.42
            locks.append(lock((a, 0.12), (math.pi + (i - 2) * 0.2, 1.75), 0.045, (0.012, 0.022, 0.012), tip=0.012))
        middle = on_scalp(math.pi, 1.98, 0.052)
        puffs = [egg(middle, (0.064, 0.05, 0.052), 2.1)]
        for i in range(7):
            x = (i - 3) / 3
            puffs.append(rope([(0.055 * x * 0.4, middle[1] - 0.012, middle[2] + 0.05, 0.013), (0.055 * x, middle[1] + 0.034 * (1 - 0.6 * x * x), middle[2] + 0.018, 0.018), (0.058 * x, middle[1] + 0.036 * (1 - 0.6 * x * x), middle[2] - 0.02, 0.0175), (0.055 * x * 0.4, middle[1] + 0.0, middle[2] - 0.05, 0.012)], 5))
        return combed(locks, base, silver_hair, melt_=0.0045) + [sculpt(join(0.0045, *puffs), 0.0029, silver_hair, 'head', 0.7, 'hair', share=0.34)]
    top = {'Head': lambda: on_head(face((0.0165, 0.0145, 0.0125), 0.35, 0.95, sag=0.004)), 'Neck': neck, 'Eyes': lambda: on_head(happy_eyes()), 'Brows': lambda: on_head(brow([(0.048, 0.936), (0.066, 0.945), (0.086, 0.944), (0.106, 0.932)], 0.0056, '#8d8688', '#b5aeb0')),
           'Mouth': lambda: on_head(drawn([(-0.034, 0.797), (-0.018, 0.7865), (0, 0.783), (0.018, 0.7865), (0.034, 0.797)], 0.0052, '#8a4a3a', 'mouth', 0.0022, 'eye', 0.4)),
           'Lines': lambda: on_head(lines([(0.03, 0.823), (0.043, 0.808), (0.047, 0.79)], [(0.112, 0.862), (0.124, 0.866)], [(0.111, 0.853), (0.123, 0.85)], [(0.05, 0.78), (0.054, 0.769)], width=0.003)), 'Hair': lambda: on_head(bun_hair())}
    return figure('grandma', top, {**pieces, 'Cord': cords, 'Pad': pad, 'Hands': hands, 'Legs': lambda: low_legs(0.02, '#efe8df'), 'Sandals': lambda: sandals_for('#74415a', '#6f4c33', sock='#f3ece3', strap_light='#96607a')}, Build(size=1.13, arm_thick=1.02))


# ---- the office worker -----------------------------------------------------------------------------------------------------------------

def swept_hair():
    """Full hair combed to the right and back from a parting on the left; the temples are grey."""
    grey_at = lambda p: fade(ax(p), 0.118, 0.142) * (1 - fade(p[:, 2], 0.925, 0.955)) * (1 - fade(p[:, 1], 0.07, 0.11))
    base = keep(0.012, egg(HAIR_AT, HAIR_R * 1.0, 2.1), soft_people._hairline)
    locks = []
    for i in range(7):  # the wave above the forehead
        locks.append(sweep([(0.62, 0.86 - 0.11 * i), (0.3 - 0.12 * i, 0.72 - 0.09 * i), (-0.35 - 0.12 * i, 0.84 - 0.08 * i), (-0.85 - 0.13 * i, 1.0 - 0.02 * i), (-1.2 - 0.17 * i, 1.16 + 0.03 * i)], 0.04, (0.01, 0.042, 0.046, 0.034, 0.014), 0.6))
    for i in range(5):  # the other side
        locks.append(sweep([(0.62, 0.8 - 0.14 * i), (0.95 + 0.18 * i, 0.88 - 0.08 * i), (1.22 + 0.22 * i, 1.08), (1.45 + 0.26 * i, 1.3 + 0.06 * i)], 0.034, (0.01, 0.024, 0.024, 0.01), 0.55))
    for i in range(9):  # the back
        a = math.pi + (i - 4) * 0.36
        locks.append(sweep([(math.pi + (i - 4) * 0.2, 0.12), (a, 0.7), (a, 1.3), (math.pi + (i - 4) * 0.33, 1.95 + 0.05 * (i % 2))], 0.041, (0.03, 0.036, 0.024, 0.006), 0.55))
    for i in range(8):
        a = math.pi + (i - 3.5) * 0.42
        locks.append(sweep([(a, 0.5), (a + 0.1, 1.0), (a + 0.04, 1.62)], 0.036, (0.03, 0.036, 0.022), 0.55))
    return combed(locks, base, lambda p, n: silver_hair(p, n, '#83807f', grey_at))


def worker():
    tones(OLD, BLACK)
    use_face(0)
    c, light, deep = '#45444a', '#5b5a61', '#302f35'
    skins, whole, bone, arm, body = jacket(c, light, deep)

    def details():
        out = [flap(whole, 0.098 * k, 0.408, color=c, light=light, turn=-0.06 * k) for k in (1, -1)]
        out.append(sculpt(strip(whole, [(0.062, 0.561), (0.1, 0.566)], 0.0058, -0.003, 0.0044, 0), 0.0021, light, 'spine', 0.4))
        out += [sculpt(egg(on_surface(whole, 0.0125, z, 0.002), (0.0098, 0.0044, 0.0098), 2, 2.6), 0.0015, wash('#2a292e', (lambda p: 0.5 * fade(p[:, 2], 0.4, 0.56), '#55545c')), 'spine', 0.5, 'shiny') for z in (0.515, 0.452)]
        spots = [ring_on_arm(arm, ARM_WRIST - 0.034 - 0.014 * i, 0.001, 8)[2] for i in range(2)]
        return out + both(*[sculpt(egg(q, (0.0052, 0.0052, 0.0052)), 0.0013, '#2a292e', 'armLowL', 0.3, 'shiny') for q in spots])
    top = {'Head': lambda: on_head(face((0.0205, 0.0195, 0.0165), 0.45, 0.35, wings=False)), 'Neck': neck, 'Eyes': lambda: on_head(tired_eyes((0.0255, 0.0165), (0.0118, 0.0142), 0.3, -0.12)),
           'Brows': lambda: on_head(brow([(0.036, 0.941), (0.056, 0.952), (0.082, 0.949), (0.108, 0.929)], 0.0108, '#322c2b', '#5b514e')), 'Mouth': lambda: on_head(smile(0.037, 0.785, 0.008, 0.0042)),
           'Lines': lambda: on_head(lines([(0.034, 0.827), (0.048, 0.812), (0.052, 0.795)], [(0.088, 0.822), (0.1, 0.814)], [(0.086, 0.812), (0.097, 0.802)], [(0.02, 0.985), (0.0, 0.982)], width=0.0032)),
           'Glasses': lambda: on_head(glasses('#2f2c2f', '#625c60', 0.0575, 0.036, 5.0, 0.95)[0]), 'Lenses': lambda: on_head(glasses('#2f2c2f', '#625c60', 0.0575, 0.036, 5.0, 0.95)[1]), 'Hair': lambda: on_head(swept_hair())}
    return figure('worker', top, {'Shirt': shirt_and_tie('#f5f3ef', '#4f7fae', '#7aa5cd', '#365e88'), 'Jacket': skins, 'Details': details, 'Hands': hands, 'Trousers': lambda: straight_trousers(c, '#2c2b31'), 'Shoes': leather_shoes}, Build(size=1.3, hip=0.375, neck=0.74, hand=1.06))


# ---- the police officer --------------------------------------------------------------------------------------------------------------------

def blossom(at, r, n=5, petal=(0.0, -1.0, 0.0), thick=0.3):
    """Five petals with a notch, looking to the front; gives a shape."""
    c, parts = np.array(at, float), []
    for i in range(n):
        a = 2 * math.pi * i / n
        d = np.array((math.sin(a), 0, math.cos(a)))
        parts.append(egg(c + d * r * 0.58, (0.36 * r, thick * r, 0.46 * r), 2.0, 2.0, spin(0, a, 0)))
    return join(0.12 * r, *parts)


def peaked_cap(navy='#2c3454', light='#46507a', deep='#1d2338'):
    """A stiff cap: a band, a wide crown that rises in front, a black strap and a short peak, with a badge."""
    cy, base = 0.004, 0.974
    band = loft([(base - 0.004, 0, cy, 0.1815, 0.1785), (base + 0.02, 0, cy, 0.183, 0.18), (base + 0.052, 0, cy, 0.187, 0.184)], 2.05, 0.005)
    crown = loft([(base + 0.044, 0, cy, 0.187, 0.184), (base + 0.07, 0, cy, 0.216, 0.212), (base + 0.1, 0, cy, 0.24, 0.236), (base + 0.127, 0, cy, 0.232, 0.228), (base + 0.146, 0, cy, 0.18, 0.176), (base + 0.153, 0, cy, 0.09, 0.09)], 2.05, 0.012)
    lift = lambda p: p + np.stack([0 * p[:, 0], 0 * p[:, 0], 0.16 * (p[:, 1] - cy) * fade(p[:, 2], base + 0.04, base + 0.11)], 1)  # higher in front
    crown = Form(lambda p, f=crown: f(lift(p)) * 0.95, crown.lo - 0.045, crown.hi + 0.045)
    crown = swell(crown, lambda p: -0.0022 * bump(lift(p)[:, 2], base + 0.107, 0.0024) + 0.0012 * np.sin(5 * turned_round(p, 0, cy) + 1))
    hollow = loft([(base - 0.03, 0, cy, 0.17, 0.167), (base + 0.03, 0, cy, 0.17, 0.167)], 2.05, 0.005)
    strap = [(0.187 * math.sin(a), cy - 0.184 * math.cos(a), base + 0.012 - 0.004 * math.cos(a), 0.0115) for a in np.linspace(-1.42, 1.42, 24)]
    strap = rope(strap, 2, 0.36, (0, 0, 1))
    front = lambda x, z: (x, float(front_of(crown, -0.42)(x, z)[0]), z)
    z0 = base + 0.088
    y0 = front(0, z0)[1]
    silver = lambda a, b: wash('#c9c9cc', (lambda p: 0.7 * fade(p[:, 2], a, b), '#ffffff'))
    flower = blossom((0, y0 - 0.006, z0 + 0.004), 0.025)
    wreath = []
    for k in (1, -1):
        for i in range(6):
            a = math.pi - 0.35 - 0.42 * i
            x, z = 0.037 * math.sin(a) * k, z0 + 0.002 + 0.037 * math.cos(a)
            for far, tilt in ((1.0, 0.5), (0.8, -0.45)):
                xx, zz = x * (0.86 + 0.2 * far), z0 + (z - z0) * (0.86 + 0.2 * far)
                wreath.append(egg((xx, front(xx, zz)[1] - 0.003, zz), (0.0046, 0.0034, 0.0105), 2, 2, spin(0, (a - math.pi / 2 + tilt) * k + (0 if k > 0 else 0), 0)))
    skins = [sculpt(cut(0.003, band, hollow), 0.0035, felt(wash(navy, (lambda p: 0.3 + 0 * p[:, 0], deep)), 0.16), 'head'), sculpt(crown, 0.0041, felt(wash(navy, (lambda p: 0.4 * fade(p[:, 2], base + 0.09, base + 0.18), light)), 0.18), 'head'),
             sculpt(strap, 0.0024, wash('#1c1c22', (lambda p: 0.4 * bump(p[:, 2], base + 0.014, 0.004), '#50505c')), 'head', 0.6, 'shiny'), visor(base - 0.004, '#20253b', '#3a4264', 0.148),
             sculpt(flower, 0.0016, silver(z0 - 0.02, z0 + 0.03), 'head', 0.5, 'metal'), sculpt(join(0.001, *wreath), 0.0015, silver(z0 - 0.03, z0 + 0.04), 'head', 0.4, 'metal'), knob((0, y0 - 0.0135, z0 + 0.004), 0.0062, 'head', '#d9d2bd', '#ffffff')]
    skins += both(knob((0.1835, -0.03, base + 0.0125), 0.0125, 'head', deep=0.9))
    return lean(skins, -0.1, base)


def police():
    tones(LIGHT, BLACK)
    use_face(0)
    c, light, deep = '#303a5c', '#46527c', '#20273f'
    skins, whole, bone, arm, body = jacket(c, light, deep, rows=((0.322, 0.178, 0.143), (0.4, 0.165, 0.134), (0.46, 0.161, 0.131)), tip=0.575, vent=False)
    leather, shine = '#232329', '#4a4a55'

    def box_at(deg, z, r, bone_='hips', lid=0.42, stud=True, up=0.0):
        """A leather box on the belt with a flap."""
        a = math.radians(deg)
        way = np.array((math.sin(a), -math.cos(a), 0))
        c_ = hit(body, (0, 0, z), way)[0] + way * (r[1] * 0.8 + 0.004)
        m = spin(0, 0, a)
        shape = egg(c_, r, 5, 5, m)
        local = lambda p: (p - c_) @ m
        cover = keep(0.003, skin_of(shape, -0.003, 0.0038), lambda p: (1 - 2 * lid) * r[2] + 0.004 * np.cos(local(p)[:, 0] * 40) - local(p)[:, 2])
        out = [sculpt(shape, 0.0026, wash(leather, (lambda p: 0.35 * fade(p[:, 2], z, z + r[2]), shine)), bone_, 0.9, 'rubber'), sculpt(cover, 0.0022, wash(leather, (lambda p: 0.5 * fade(p[:, 2], z, z + r[2]), shine)), bone_, 0.6, 'rubber')]
        if stud:
            out.append(sculpt(egg(tuple(c_ + m @ np.array((0, -r[1] - 0.004, 0.004))), (0.0058, 0.004, 0.0058), rot=m), 0.0012, wash('#e0c98a', (lambda p: 0.5 + 0 * p[:, 0], '#fff3c8')), bone_, 0.3, 'metal'))
        return out

    def details():
        out = [belt_around(body, 0.402, 0.0135, 0.0105, leather, shine)]
        out += [buckle(on_surface(body, 0, 0.402, 0.013)[1], 0.402)]
        out += box_at(-38, 0.392, (0.039, 0.021, 0.041)) + box_at(148, 0.394, (0.034, 0.019, 0.039)) + box_at(-148, 0.394, (0.034, 0.019, 0.039))
        a = math.radians(40)  # the radio on the belt
        way = np.array((math.sin(a), -math.cos(a), 0))
        r0 = hit(body, (0, 0, 0.4), way)[0] + way * 0.018
        m = spin(0, 0, a)
        at_ = lambda x, y, z: tuple(r0 + m @ np.array((x, y, z)))
        out += [sculpt(egg(at_(0, 0, 0.004), (0.019, 0.0145, 0.036), 5, 5, m), 0.0024, wash(leather, (lambda p: 0.4 * fade(p[:, 2], 0.4, 0.44), shine)), 'hips', 0.8, 'rubber'), sculpt(rope([(*at_(0.008, 0, 0.034), 0.0058), (*at_(0.008, 0, 0.075), 0.0046), (*at_(0.008, 0, 0.085), 0.006)], 0), 0.0019, leather, 'hips', 0.6, 'rubber'),
                sculpt(join(0, *[egg(at_(x, -0.0145, z), (0.0032, 0.0018, 0.0022), 3, 3, m) for x in (-0.007, 0, 0.007) for z in (-0.004, 0.004, 0.012)]), 0.0009, '#6d6d7a', 'hips', 0)]
        x, y, z = on_surface(whole, 0.07, 0.642, 0.013)  # the microphone at the shoulder
        tilt = spin(0.25, -0.12, 0.15)
        mic = egg((x, y, z), (0.0255, 0.015, 0.032), 4, 4, tilt)
        slots = lambda p: -0.0016 * (np.abs(np.sin(((p - (x, y, z)) @ tilt)[:, 2] * math.pi / 0.0075)) < 0.45) * fade(-p[:, 1], -y + 0.006, -y + 0.01) * fade(0.0145 - np.abs(((p - (x, y, z)) @ tilt)[:, 0]), 0, 0.002)
        out.append(sculpt(swell(mic, slots), 0.0018, wash('#2b2b32', (lambda p: 0.4 * fade(p[:, 2], z, z + 0.026), '#5b5b68')), 'spine', 0.8, 'rubber'))
        turns, coil = 11, []
        for i in range(turns * 7 + 1):
            t = i / (turns * 7)
            q = on_surface(whole, 0.064 + 0.03 * t ** 1.4 + 0.012 * math.sin(math.pi * t), 0.612 - 0.164 * t, 0.007)
            g = 2 * math.pi * i / 7
            coil.append((q[0] + 0.0058 * math.cos(g), q[1] + 0.0046 * math.sin(g), q[2], 0.0024))
        coil.append((*at_(0.0, 0.0, 0.036), 0.0024))
        out.append(sculpt(rope(coil, 2), 0.0015, '#1d1d23', dressed(whole), 0.25, 'rubber', share=0.35))
        gold = [(0.0115, 0.532), (0.0115, 0.474), (0.0115, 0.352)]
        out += [knob(on_surface(whole, x_, z_, 0.0015), 0.0105, 'spine' if z_ > 0.44 else 'hips') for x_, z_ in gold]
        for k in (1, -1):
            out += [sculpt(badge(whole, boxy(0.086 * k, 0.53, 0.0335, 0.032, 0.35), -0.004, 0.0044), 0.0024, felt(c, 0.2), 'spine', 0.6, share=0.45), flap(whole, 0.086 * k, 0.555, 0.0355, 0.0125, 0.0078, c, light, 'spine'), knob(on_surface(whole, 0.086 * k, 0.55, 0.0085), 0.0058, 'spine')]
        tab = keep(0.003, skin_of(whole, -0.003, 0.0052), lambda p: np.abs(p[:, 1] - 0.004) - 0.0175, lambda p: 0.079 - ax(p), lambda p: ax(p) - 0.142, lambda p: 0.6 - p[:, 2])
        out.append(sculpt(tab, 0.0025, wash(c, (lambda p: 0.6 + 0 * p[:, 0], light)), 'spine', 0.6, share=0.45))
        q = hit(whole, (0.1, 0.004, 0.6), (0, 0, 1))[0]
        out += both(sculpt(egg((q[0], q[1], q[2] + 0.005), (0.0078, 0.0078, 0.005)), 0.0014, wash('#e0b659', (lambda p: 0.5 * fade(p[:, 2], q[2], q[2] + 0.009), '#ffe9a8')), 'spine', 0.4, 'metal'))
        shield = lambda s: [(x * s, 0.079 - z * s) for x, z in ((-0.024, 0.026), (0, 0.031), (0.024, 0.026), (0.025, 0.0), (0.0165, -0.02), (0, -0.033), (-0.0165, -0.02), (-0.025, 0.0))]
        petals = [(r * math.sin(a), 0.079 - r * math.cos(a)) for a in np.linspace(0, 2 * math.pi, 40, endpoint=False) for r in [0.0135 * (0.62 + 0.38 * abs(math.cos(2.5 * a)) ** 0.6)]]
        out += both(sculpt(on_arm(arm, shield(1.0), -0.003, 0.0036), 0.002, '#e8dcb8', 'armUpL', 0.5), sculpt(on_arm(arm, shield(0.84), -0.002, 0.0048), 0.0018, '#27304e', 'armUpL', 0), sculpt(on_arm(arm, petals, -0.002, 0.0062), 0.0014, '#f2eee4', 'armUpL', 0))
        return out
    top = {'Head': lambda: on_head(face((0.0125, 0.0115, 0.0098), 0.35, 0.95)), 'Neck': neck, 'Eyes': lambda: on_head(dot_eyes(0.0155, 0.025)), 'Brows': lambda: on_head(brow([(0.042, 0.931), (0.06, 0.941), (0.082, 0.94), (0.104, 0.926)], 0.0085, '#33292a', '#5b4c4a')),
           'Mouth': lambda: on_head(drawn([(-0.026, 0.8), (-0.013, 0.7925), (0, 0.79), (0.013, 0.7925), (0.026, 0.8)], 0.0048, '#7a3a30', 'mouth', 0.0022, 'eye', 0.4)), 'Hair': lambda: on_head(hair(True, 6)), 'Cap': lambda: on_head(peaked_cap())}
    return figure('police', top, {'Shirt': shirt_and_tie('#f8f7f4', '#3f74b4', '#6d9dd6', '#2b568c'), 'Jacket': skins, 'Details': details, 'Hands': hands, 'Trousers': lambda: straight_trousers(c, deep), 'Shoes': leather_shoes}, Build(size=1.3, hip=0.37, neck=0.73, hand=1.06))


# ---- the school guard -------------------------------------------------------------------------------------------------------------------------

def guard():
    from kids_ver02 import tee
    tones(OLD, GREY)
    use_face(0)
    blue, pale, lime, trim, silver = '#9dbbe6', '#bcd2f2', '#b9e03a', '#4d6133', '#cfd0cc'
    shape, bone, paint, end = tee(blue, '#7394c6', 0.95, light=pale, vee=(0.625, 0.058))
    hem = keep(0.002, skin_of(shape, -0.004, 0.0026), lambda p: end - 0.0145 - arm_way(p), lambda p: 0.14 - ax(p), lambda p: 0.44 - p[:, 2])
    tucked = lambda f: keep(0.008, f, lambda p: 0.401 - p[:, 2])
    placket = cut(0.0015, strip(shape.whole, [(0, 0.46), (0, 0.66)], 0.0125, -0.006, 0.003, 0), neck_hole(0.625, 0.058)[1])
    wing = [(0.0445, 0.8), (0.1, 0.8), (0.102, 0.69), (0.062, 0.622), (0.0045, 0.652), (0.035, 0.716)]
    shirt = lambda: [sculpt(tucked(shape), 0.0034, felt(paint, 0.14), bone, shape.line), sculpt(hem, 0.0025, pale, bone, 0.3, share=0.4), sculpt(placket, 0.0022, pale, 'spine', 0.4), turndown(shape.whole, wing, blue, pale, 0.672),
                     *[sculpt(egg(on_surface(shape.whole, 0, z, 0.004), (0.0062, 0.0028, 0.0062)), 0.0013, '#dfe9f8', 'spine', 0.3, 'shiny') for z in (0.5, 0.545, 0.59)]]
    outer = trunk(0.0125, 0.41, 0.72)
    holes = mirrored(rope([(*mid(SHOULDER, ELBOW, -0.12), 0.0665), (*mid(SHOULDER, ELBOW, 1.0), 0.1)], 0))
    half = lambda z: np.interp(z, (0.4, 0.468, 0.5, 0.69, 0.72), (-0.02, -0.02, 0.008, 0.062, 0.064))
    gap = Form(lambda p: smax_(ax(p) - half(p[:, 2]), p[:, 1] + 0.02), (-0.08, -0.24, 0.4), (0.08, 0.0, 0.76))
    cloth_ = cut(0.004, keep(0.003, outer, lambda p: 0.4145 - p[:, 2]), trunk(-0.004, 0.36, 0.74), gap, holes, egg((0, 0.006, 0.735), (0.09, 0.086, 0.052)))
    seen = lambda p: np.where(p[:, 1] < 0, ax(p) - half(p[:, 2]), 9.0)  # how far from the front opening
    edge_ = lambda p: np.minimum(np.minimum(seen(p), holes(p)), np.where(p[:, 1] > 0, -(0.052 - length((p - (0, 0.006, 0.735)) / (0.09, 0.086, 0.052)) * 0.052) * 1.0, 9.0))
    silver_front = lambda p: np.abs(ax(p) - half(p[:, 2]) - 0.0265) - 0.0125
    silver_back = lambda p: np.abs(ax(p) - 0.052 - 0.12 * (p[:, 2] - 0.44)) - 0.0145
    bands_ = lambda p: np.minimum(np.where(p[:, 1] < 0, silver_front(p), silver_back(p)) + np.where(p[:, 2] < 0.468, 9.0, 0), np.abs(p[:, 2] - 0.4465) - 0.0135)
    vest_layers = [(lambda p: 0.35 * fade(p[:, 2], 0.55, 0.68), '#d3ee62'), (lambda p: sharp(bands_(p)), silver), (lambda p: sharp(np.minimum(edge_(p) - 0.0062, 0.4205 - 9 + 0 * p[:, 0])) * 0 + sharp(np.minimum(edge_(p) - 0.0062, p[:, 2] - 0.4205)), trim)]
    flick = lambda p, n: warmer(wash(lime, *vest_layers)(p, n), sharp(bands_(p)) * 0.5 * (noise(p / 0.0055, 9) - 0.45) + 0.12 * (noise(p / 0.02, 4) - 0.5))
    vest = lambda: [sculpt(swell(cloth_, lambda p: 0.0011 * sharp(bands_(p), 0.0016)), 0.003, flick, dressed(outer), borders=lambda p: wash(lime, *vest_layers)(p, None)), sculpt(rope([(*on_surface(outer, 0.004, z, 0.001), 0.0022) for z in (0.418, 0.44, 0.464)], 2), 0.0012, trim, 'spine', 0)]
    waist = loft([(0.3, 0, 0, 0.142, 0.114), (0.352, 0, 0, 0.155, 0.124), (0.392, 0, 0, 0.1545, 0.1235)], people.BP, 0.006)

    def low():
        navy, seam = '#38456c', '#262f4c'
        hips = sculpt(swell(waist, lambda p: -0.0016 * bump(ax(p), 0.105 - 0.5 * (0.39 - p[:, 2]), 0.0022) * (p[:, 1] < 0)), 0.0036, felt(navy, 0.16), 'hips')
        y = on_surface(waist, 0, 0.386, 0.011)[1]
        out = [hips, belt_around(waist, 0.3855, 0.0125, 0.0075, '#26262b', '#4d4d57'), buckle(y, 0.3855, 0.0205, 0.0155)]
        for a in (-0.62, 0.62, 1.5, -1.5, 2.5, -2.5):
            q = ring_at(waist, 0.3855, 0.007, 2, (a, a + 0.001))[0]
            out.append(sculpt(egg(tuple(q), (0.0062, 0.0062, 0.0175), 4, 5, spin(0, 0, a)), 0.0018, navy, 'hips', 0.5))
        b0 = ring_at(waist, 0.375, 0.017, 2, (0.95, 0.951))[0]
        end_ = b0 + np.array((0.012, -0.004, -0.17))
        t = lambda k: tuple(b0 + (end_ - b0) * k)
        out += [sculpt(rope([(*t(0.32), 0.0118), (*t(0.93), 0.0118)], 0), 0.0022, wash('#f2622f', (lambda p: 0.4 * fade(-p[:, 1], -b0[1] + 0.002, -b0[1] + 0.012), '#ff9a66')), 'hips', 0.8, 'shiny'), sculpt(join(0.002, rope([(*t(0.93), 0.0122), (*t(1.0), 0.0112)], 0), rope([(*t(-0.16), 0.0128), (*t(0.3), 0.0128)], 0), rope([(*t(0.29), 0.0148), (*t(0.32), 0.0148)], 0), rope([(*t(-0.2), 0.0095), (*t(-0.16), 0.0105)], 0)), 0.0021, wash('#2b2b30', (lambda p: 0.3 * noise(p / 0.01, 2), '#60606a')), 'hips', 0.7, 'rubber')]
        return out + straight_trousers(navy, seam, slim=1.02)
    frames = lambda i: on_head(glasses('#4e4a4d', '#8a8488', 0.0545, 0.0335, 3.8, 0.62)[i])
    top = {'Head': lambda: on_head(face((0.0205, 0.0185, 0.016), 0.4, 0.6, sag=0.004)), 'Neck': neck, 'Eyes': lambda: on_head(happy_eyes(0.024, 0.0115)), 'Brows': lambda: on_head(brow([(0.042, 0.93), (0.06, 0.944), (0.084, 0.943), (0.106, 0.927)], 0.0115, '#77716f', '#a29b99')),
           'Mouth': lambda: on_head(smile(0.043, 0.783, 0.0125, 0.0042)), 'Lines': lambda: on_head(lines([(0.034, 0.826), (0.05, 0.808), (0.056, 0.79)], [(0.122, 0.866), (0.134, 0.872)], [(0.121, 0.857), (0.133, 0.854)], [(0.088, 0.812), (0.092, 0.797)], width=0.003)),
           'Glasses': lambda: frames(0), 'Lenses': lambda: frames(1), 'Hair': lambda: on_head(hair(True, 7)), 'Cap': lambda: on_head(cap('#4563a6', '#4563a6', '#5d7dc0'))}
    return figure('guard', top, {'Shirt': shirt, 'Chest': lambda: open_chest(shape.whole), 'Vest': vest, 'Hands': lambda: hands(1.0), 'Trousers': low, 'Shoes': lambda: leather_shoes('#36363a', '#5b5b60', '#232326')}, Build(size=1.24, hip=0.37, neck=0.725, hand=1.06, arm_thick=1.04))


# ---- the woman with the shopping bag ---------------------------------------------------------------------------------------------------------------

def shopper():
    tones(LIGHT, BLACK)
    use_face(0)
    must, pale, deep, rib = '#c99a37', '#deb65a', '#9a7022', '#b98a2c'
    cream, teal = '#f6e9d3', '#4f7a75'
    thin = trunk(-0.004, 0.42)
    blouse = cut(0.005, swell(thin, lambda p: -0.0016 * (bump(p[:, 0], 0.0125, 0.0018) + bump(p[:, 0], -0.0125, 0.0018)) * fade(-p[:, 1], 0.02, 0.05)), *neck_hole()[:1])
    wing = [(0.036, 0.8), (0.088, 0.8), (0.09, 0.71), (0.052, 0.638), (0.0045, 0.664), (0.031, 0.716)]
    shirt = lambda: [sculpt(blouse, 0.0042, felt(cream, 0.1), 'spine'), turndown(thin, wing, cream, '#fffaf0', 0.684, high=0.0135, stand=(0.071, 0.0655, 0.7135, 0.0095)), *[sculpt(egg(on_surface(thin, 0, z, 0.002), (0.0052, 0.0028, 0.0052)), 0.0012, '#e6d3b0', 'spine', 0.3, 'shiny') for z in (0.47, 0.52, 0.57, 0.62)]]
    rows = ((0.312, 0.186, 0.152), (0.35, 0.181, 0.147), (0.42, 0.1675, 0.135))
    arm = long_sleeve(ARM_WRIST - 0.03, 0.006, 0.002)
    edge = lambda z: np.radians(16 + 4 * fade(z, 0.3, 0.45) + 12 * fade(z, 0.56, 0.69))
    coat, outer, inner, gap = open_coat(rows, arm, edge, lambda p: 0.0026 * np.cos(6 * turned_round(p) + 0.8) * fade(-p[:, 2], -0.42, -0.31), 0.312)
    bone = swinging(bag(rows, 0.0085), arm, 0.35, 0.38, 0.12)
    ribs_ = lambda p: 0.0012 * np.cos(p[:, 2] * 2 * math.pi / 0.0095)
    border = swell(keep(0.002, skin_of(outer, -0.0075, 0.0046), lambda p: -gap(p) - 0.0005, lambda p: gap(p) - 0.0175, lambda p: p[:, 1], lambda p: 0.3125 - p[:, 2], lambda p: 0.02 * (in_sleeve(p, 0.09) - 0.5)), ribs_)
    hem = swell(keep(0.002, skin_of(outer, -0.006, 0.0036), lambda p: np.where(p[:, 1] < 0, -gap(p) + 0.017, -1.0), lambda p: p[:, 2] - 0.342, lambda p: 0.3125 - p[:, 2]), lambda p: 0.0015 * np.cos(turned_round(p) * 64))
    r1 = felt(wash(rib, (lambda p: 0.45 * fade(-np.cos(p[:, 2] * 2 * math.pi / 0.0095), 0.0, 0.9), deep)), 0.1)
    r2 = felt(wash(rib, (lambda p: 0.55 * fade(-np.cos(turned_round(p) * 64), 0.0, 0.9), deep)), 0.1)
    wool = lambda p: 0.0008 * (noise(p / 0.0065, 3) - 0.5)

    def cardigan():
        out = [sculpt(swell(coat, wool), 0.0035, felt(wash(must, (lambda p: 0.4 * fade(p[:, 2], 0.5, 0.67), pale), (lambda p: fade(-inner(p), -0.0035, -0.0005) * (1 - in_sleeve(p, 0.1)), deep)), 0.32, 0.0075), bone, folds=0.8), sculpt(border, 0.0026, r1, bone, 0.6, share=0.5), sculpt(hem, 0.0026, r2, bone, 0.8, share=0.5)]
        for k in (1, -1):
            out += [sculpt(swell(badge(outer, boxy(0.118 * k, 0.405, 0.034, 0.036, 0.35), -0.004, 0.0056), wool), 0.0026, felt(must, 0.3, 0.0075), bone, 0.6, share=0.45), sculpt(swell(badge(outer, boxy(0.118 * k, 0.436, 0.035, 0.0068, 0.4), -0.004, 0.0078), lambda p: 0.0009 * np.cos(p[:, 0] * 2 * math.pi / 0.0075)), 0.0022, rib, bone, 0.5, share=0.5)]
        for z in (0.33, 0.405, 0.48):
            x = float(np.linspace(0.02, 0.14, 300)[np.argmax([gap(np.array([on_surface(outer, t, z)]))[0] > 0.009 for t in np.linspace(0.02, 0.14, 300)])])
            out.append(sculpt(egg(on_surface(outer, x, z, 0.0065), (0.0108, 0.0044, 0.0108), 2, 2.6), 0.0015, wash('#6b4632', (lambda p: 0.4 * fade(p[:, 2], z, z + 0.01), '#946a50')), bone, 0.5, 'shiny'))
        cuff_ = keep(0.006, rope([(*mid(ELBOW, WRIST, 0.55), 0.052), (*mid(ELBOW, WRIST, 0.85), 0.054), (*mid(ELBOW, WRIST, 1.1), 0.05)], 2), lambda p: arm_way(p) - (ARM_WRIST - 0.012), lambda p: ARM_WRIST - 0.05 - arm_way(p))
        return out + both(sculpt(swell(cuff_, ribs(30, round_arm, 0.0013)), 0.0026, ribbed(rib, deep, 30, round_arm), 'armLowL', 0.9, crisp=False, share=0.6))

    def bag_():
        """The cloth bag at her right side with leeks, bread and a tray of meat."""
        cx, cy = -0.262, 0.045
        turn = spin(0, 0, 0.35)
        local = lambda p: (p - (cx, cy, 0)) @ turn
        at_ = lambda x, y, z: tuple(np.array((cx, cy, z)) + turn @ np.array((x, y, 0)))
        body = Form(lambda p: loft_(np.concatenate([local(p)[:, :2], p[:, 2:]], 1)), (cx - 0.12, cy - 0.12, 0.2), (cx + 0.12, cy + 0.12, 0.47))
        loft_ = loft([(0.212, 0, 0, 0.055, 0.03), (0.228, 0, 0, 0.082, 0.044), (0.27, 0, 0, 0.094, 0.052), (0.34, 0, 0, 0.089, 0.047), (0.41, 0, 0, 0.079, 0.039), (0.452, 0, 0, 0.076, 0.037)], 2.5, 0.006)
        well = loft([(0.33, 0, 0, 0.076, 0.036), (0.41, 0, 0, 0.0715, 0.0325), (0.5, 0, 0, 0.0715, 0.0325)], 2.5, 0.006)
        hole = Form(lambda p: well(np.concatenate([local(p)[:, :2], p[:, 2:]], 1)), (cx - 0.1, cy - 0.1, 0.33), (cx + 0.1, cy + 0.1, 0.5))
        folds_ = lambda p: 0.0032 * np.sin(local(p)[:, 0] * 60 + 2 * np.sin(p[:, 2] * 25)) * fade(-p[:, 2], -0.4, -0.3) - 0.0014 * bump(p[:, 2], 0.436, 0.0018)
        sack = cut(0.003, swell(body, folds_), hole)
        canvas = felt(wash('#e9dcc6', (lambda p: 0.3 * fade(-p[:, 2], -0.28, -0.22), '#cdbb9f'), (lambda p: fade(-hole(p), -0.003, 0.0) * 0.6, '#b8a585')), 0.22, 0.006)
        straps = []
        for y in (-0.036, 0.036):
            a, b = np.array(at_(0.045, y, 0.43)), np.array(at_(-0.045, y, 0.43))
            top_ = np.array((-0.098, 0.028 if y > 0 else 0.0, 0.7))
            straps += [rope([(*a, 0.0105), (*(a * 0.75 + top_ * 0.25 + (-0.012, 0.5 * y, 0)), 0.0105), (*(a * 0.35 + top_ * 0.65 + (-0.03, 0.7 * y, 0)), 0.0105), (*top_, 0.0105)], 5, 0.4, (0.6, 0.0, 0.2)),
                       rope([(*b, 0.0105), (*(b * 0.7 + top_ * 0.3 + (-0.022, 0.6 * y, 0)), 0.0105), (*(b * 0.3 + top_ * 0.7 + (-0.034, 0.8 * y, 0)), 0.0105), (*(top_ + (0.004, 0, 0.002)), 0.0105)], 5, 0.4, (0.6, 0.0, 0.2))]
        out = [sculpt(sack, 0.0033, canvas, 'spine'), sculpt(join(0.002, *straps), 0.0029, canvas, 'spine', 0.7)]
        for i, (x, y, dx) in enumerate(((0.012, 0.012, 0.018), (0.034, 0.008, 0.045))):  # leeks
            a, b = np.array(at_(x, y, 0.36)), np.array(at_(x + dx * 0.4, y + 0.004, 0.52))
            out.append(sculpt(rope([(*a, 0.0135), (*b, 0.0145)], 0), 0.0024, wash('#f3f3e2', (lambda p: fade(p[:, 2], 0.45, 0.5), '#a9cf7a'), (lambda p: 0.4 * fade(np.sin(p[:, 0] * 900), 0, 1), '#dfe8c4')), 'spine', 0.8))
            for j, (lx, h) in enumerate(((-0.02, 0.105), (0.018, 0.12), (0.002, 0.09))):
                tip_ = b + turn @ np.array((lx + dx * 0.5, 0.006 * (j - 1), 0)) + (0, 0, h)
                out.append(sculpt(rope([(*b, 0.0125), (*((b + tip_) / 2 + (0, 0, 0.004)), 0.0128), (*tip_, 0.0088)], 5, 0.5, tuple(turn @ np.array((1.0, 0, 0)))), 0.0023, felt(wash('#4f8f3f', (lambda p: 1 - fade(p[:, 2], b[2], b[2] + 0.04), '#93c266'), (lambda p: 0.35 * fade(p[:, 2], 0.6, 0.64), '#3a7434')), 0.2), 'spine', 0.8))
        c1 = at_(-0.04, 0.004, 0.47)
        loaf = join(0.008, egg(c1, (0.031, 0.024, 0.05), 3, 3, turn), egg(at_(-0.04, 0.004, 0.512), (0.027, 0.021, 0.018), rot=turn))
        gather = rope([(*at_(-0.04, 0.004, 0.528), 0.012), (*at_(-0.04, 0.004, 0.54), 0.0062), (*at_(-0.041, 0.004, 0.555), 0.016), (*at_(-0.042, 0.004, 0.566), 0.0215)], 4, 0.6, tuple(turn @ np.array((1.0, 0, 0))))
        out += [sculpt(loaf, 0.0029, felt(wash('#c98a45', (lambda p: 0.55 * fade(noise(p / 0.022, 3), 0.45, 0.8), '#e6b877'), (lambda p: 0.35 * fade(np.sin((p[:, 2] + 0.4 * p[:, 0]) * 230), 0.7, 0.95), '#f6e0b8')), 0.2), 'spine', 0.8, 'shiny'), sculpt(swell(gather, lambda p: 0.0012 * np.sin(p[:, 0] * 500)), 0.0023, '#e9dfd0', 'spine', 0.6, 'shiny'),
                sculpt(rope([(*(np.array(at_(-0.04, 0.004, 0.5405)) + (0.0085 * math.cos(a), 0.0075 * math.sin(a), 0)), 0.0028) for a in np.linspace(0, 6.283, 10, endpoint=False)], 2, closed=True), 0.0014, '#d09a3a', 'spine', 0.2)]
        m2 = turn @ spin(0.22, 0.12, 0)
        c2 = np.array(at_(0.022, -0.02, 0.468))
        tray = lambda x, y, z: tuple(c2 + m2 @ np.array((x, y, z)))
        out += [sculpt(cut(0.002, egg(tray(0, 0, 0), (0.041, 0.0095, 0.031), 5, 5, m2), egg(tray(0, -0.0085, 0), (0.0345, 0.0065, 0.0245), 5, 5, m2)), 0.0018, '#fbfaf7', 'spine', 0.7), sculpt(join(0.002, *[egg(tray(x, -0.0055, z), (0.0118, 0.0052, 0.0112), 2.3, 2.3, m2 @ spin(0, 0.5, 0)) for x in (-0.021, 0.0, 0.021) for z in (-0.0115, 0.0115)]), 0.0017, wash('#e58f8c', (lambda p: 0.7 * fade(noise(p / 0.0075, 5), 0.5, 0.75), '#fbd9d2')), 'spine', 0.2, 'shiny')]
        return out

    def flats():
        s = Shoe(0.058, 0.86, 0.0455)
        x = lambda p: np.abs(p[:, 0] - 0.088)
        s.slab(0.0, 0.0105, 0.0008, '#4b3a33')
        s.body(felt(wash('#7a6157', (lambda p: 0.4 * fade(p[:, 2], 0.035, 0.055), '#97796c')), 0.16), lambda p: 0.0016 * bump(p[:, 2], 0.056, 0.004), 'cloth')
        s.bow('#5f4a42', -0.083)
        return s.done()
    rows2 = ((0.115, 0.214, 0.18), (0.2, 0.196, 0.163), (0.3, 0.172, 0.141), (0.38, 0.152, 0.122), (0.44, 0.147, 0.118))
    pleats = lambda: skirt(teal, '#365a56', '#689690', 0.115, 14, rows2, swinging(bag(rows2[:-1], 0), None, 0.85, 0.36, 0.12, 0.55), 0.0095)
    band = keep(0.003, swell(trunk(0.0, 0.4), 0.0035), lambda p: 0.438 - p[:, 2], lambda p: p[:, 2] - 0.462)
    face_ = lambda: on_head(face((0.0118, 0.0112, 0.0095), 0.3, 1.0))
    top = {'Head': face_, 'Neck': neck, 'Eyes': lambda: on_head(dot_eyes(0.0155, 0.0245, 0.069, 1)), 'Brows': lambda: on_head(brow([(0.05, 0.935), (0.068, 0.942), (0.09, 0.934)], 0.0036, '#40322f')),
           'Mouth': lambda: on_head(drawn([(-0.027, 0.806), (-0.014, 0.7965), (0, 0.7935), (0.014, 0.7965), (0.027, 0.806)], 0.0046, '#8a3f36', 'mouth', 0.0022, 'eye', 0.4)), 'Hair': lambda: on_head(bob(0.752, [([(0.16, 0.3), (0.0, 0.8), (-0.3, 1.16)], 0.036), ([(0.14, 0.25), (-0.35, 0.8), (-0.68, 1.27)], 0.04), ([(0.12, 0.2), (-0.7, 0.8), (-0.98, 1.38)], 0.036), ([(0.2, 0.3), (0.42, 0.8), (0.66, 1.2)], 0.036), ([(0.24, 0.25), (0.75, 0.8), (0.97, 1.36)], 0.036)], 0.822, 8))}
    return figure('shopper', top, {'Chest': bare_neck, 'Blouse': shirt, 'Cardigan': cardigan, 'Skirt': lambda: pleats() + [sculpt(band, 0.003, felt(teal, 0.16), 'spine', 0.6)], 'Bag': bag_, 'Hands': hands, 'Legs': low_legs, 'Shoes': flats}, Build(size=1.2, hip=0.42, neck=0.82, head=1.02, arm=1.12, wide=0.96, foot=1.0))


# ---- the two children at the summer party ----------------------------------------------------------------------------------------------------------------

def boy_():
    tones(TAN, BROWN)
    use_face(0)
    navy, deep, light, must = '#36426b', '#232b4a', '#47547f', '#a67b32'
    rows = ((0.198, 0.171, 0.142), (0.3, 0.1645, 0.1345), (0.42, 0.162, 0.13))
    fan = wave_fan(navy)
    waves = lambda place, spots, r: [(place, u, v, r, 0, fan) for u, v in spots]
    dots = lambda place, spots: [(place, u, v, r, 0, [(_dot(1.0), '#8fb4c8')]) for u, v, r in spots]
    hill = [(0.07, 0.315), (0.005, 0.278), (0.128, 0.278), (0.066, 0.245), (-0.052, 0.238), (0.187, 0.24), (0.008, 0.205), (0.126, 0.206), (0.068, 0.17)]
    behind = [(0.0, 0.29), (-0.06, 0.252), (0.06, 0.252), (0.0, 0.215), (0.12, 0.215), (-0.12, 0.215), (-0.06, 0.18), (0.06, 0.18)]
    stamps = waves(0, hill, 0.06) + waves(1, behind, 0.06) + waves(0, [(0.09, 0.61), (0.045, 0.575), (0.13, 0.575)], 0.042) + waves(1, [(0.1, 0.6), (0.06, 0.568), (0.13, 0.565), (-0.11, 0.59)], 0.042)
    for place in (2, 3):
        stamps += [(place, u, v, 0.05, math.pi, fan) for u, v in ((-0.02, 0.055), (0.03, 0.09), (-0.065, 0.09), (-0.02, 0.125))] + dots(place, [(0.075, 0.06, 0.009), (-0.1, 0.045, 0.008)])
    stamps += dots(0, [(0.035, 0.385, 0.0095), (0.06, 0.405, 0.0065), (0.012, 0.36, 0.006), (-0.11, 0.33, 0.009), (-0.125, 0.29, 0.0065)]) + dots(1, [(-0.02, 0.6, 0.009), (0.01, 0.625, 0.0065), (0.05, 0.37, 0.009)])
    pieces, belt, bone, whole = kimono(navy, deep, light, rows, stamps, ARM_ELBOW + 0.028, 0.06, must, edge='#3d4973', inner=None, thread='#a9c0d2', sash_paint=[(lambda p: 0.35 * bump(p[:, 2], 0.49, 0.03), '#c39a4c')], obi=(0.442, 0.53))

    def knot():
        y = on_surface(belt, 0, 0.486, front=False)[1]
        loops = [egg((0.052 * k, y + 0.018, 0.486), (0.043, 0.021, 0.038), 4, 3.2) for k in (1, -1)]
        loops = [swell(f, lambda p: 0.0016 * np.sin(p[:, 2] * 260 + 2 * np.sign(p[:, 0]))) for f in loops]
        out = [sculpt(join(0.003, *loops), 0.0029, felt(wash(must, (lambda p: 0.4 * fade(0.05 - ax(p), 0, 0.04), '#7d5a20')), 0.2), 'spine', 0.8), sculpt(egg((0, y + 0.021, 0.486), (0.02, 0.0265, 0.044), 4, 4), 0.0027, felt(wash(must, (lambda p: 0.3 + 0 * p[:, 0], '#c39a4c')), 0.2), 'spine', 0.8)]
        for z in (0.481, 0.492):
            out.append(stitches(ring_at(belt, z, 0.0004), 'spine', '#ecd9a6', closed=True))
        return out + [stitches([(x_, y + 0.0482, z) for z in np.linspace(0.455, 0.517, 6)], 'spine', '#ecd9a6') for x_ in (-0.009, 0.009)]
    tufts = ((-1.25, 0.95, 0.105), (-1.75, 0.75, 0.1), (1.2, 0.8, 0.11), (1.75, 1.0, 0.1), (0.35, 0.22, 0.085), (-0.6, 0.5, 0.07), (2.5, 0.7, 0.08), (-2.4, 0.8, 0.085), (1.5, 1.25, 0.085), (-1.5, 1.3, 0.085))
    top = {'Head': lambda: on_head(face((0.0135, 0.0125, 0.0105), 0.45, 0.75)), 'Neck': neck, 'Eyes': lambda: on_head(eyes(0.94)), 'Brows': lambda: on_head(brow([(0.038, 0.934), (0.056, 0.947), (0.08, 0.946), (0.106, 0.93)], 0.0092, '#43322d', '#6a5148')),
           'Mouth': lambda: on_head(mouth(0.024, 0.8045, 0.019)), 'Hair': lambda: on_head(hair(False, 12, tufts, 0.3, 1.35))}
    return figure('boy', top, {**pieces, 'Bow': knot, 'Hands': lambda: hands(1.0), 'Legs': lambda: low_legs(0.03), 'Geta': lambda: sandals_for('#4a342d', '#7a5136', True, strap_light='#6a5046')}, Build(size=0.97))


def pinwheel():
    """A paper windmill on a stick; its wheel is a bone of its own."""
    c = np.array(PALM) * (-1, 1, 1)
    stick = rope([(c[0], c[1], c[2] - 0.06, 0.0068), (c[0], c[1], c[2] + 0.2, 0.0062)], 0)
    hub = c + (0, -0.018, 0.2)
    sails = []
    for i in range(4):
        a = math.pi / 2 * i + 0.35
        u, v = np.array((math.cos(a), 0, math.sin(a))), np.array((-math.sin(a), 0, math.cos(a)))
        color = ('#f0c62f', '#3f9a94')[i % 2]

        rows = []
        for r in np.linspace(0, 1, 26):  # a petal of paper, its far edge rolled to the front
            line = []
            for t in np.linspace(0, 1, 9):
                far, wide = 0.012 + 0.098 * r, 0.06 * math.sin(math.pi * min(1.0, 0.08 + 0.86 * r ** 1.15))
                out_ = 0.006 + 0.026 * math.sin(math.pi * 0.62 * t) * math.sin(math.pi * min(1, 0.1 + 0.85 * r))
                line.append((*(hub + u * (far - 0.018 * t * r) + v * (0.02 * r - 0.004 + wide * t) - np.array((0, out_, 0))), 0.0034))
            rows.append(rope(line, 0))
        parts = rows
        sails.append(sculpt(join(0.004, *parts), 0.0018, felt(wash(color, (lambda p, c1=u: 0.35 * fade((p - hub) @ c1, 0.03, 0.08), ('#fbe27a', '#6cc0b8')[i % 2])), 0.12), 'gripWheel', 0.7))
    pin = sculpt(egg(hub + (0, -0.03, 0), (0.0115, 0.0095, 0.0115)), 0.0016, wash('#b98e62', (lambda p: 0.5 * fade(p[:, 2], hub[2], hub[2] + 0.01), '#dcb88c')), 'gripWheel', 0.5)
    axle = sculpt(rope([(*c + (0, 0, 0.2), 0.0055), (*hub + (0, -0.024, 0), 0.0045)], 0), 0.0015, '#8a6142', 'gripWheel', 0.4)
    return [sculpt(stick, 0.002, felt('#8a6142', 0.25), 'gripR', 0.7), *sails, pin, axle], hub


def girl_():
    tones(LIGHT, BLACK)
    use_face(0)
    coral, deep, light, yellow = '#e0787a', '#b75257', '#ec9592', '#eebb35'
    rows = ((0.168, 0.178, 0.148), (0.3, 0.1675, 0.137), (0.42, 0.162, 0.13))
    glory, leaf_ = morning_glory(), leaves_only()
    front_ = [(0.02, 0.335, 0.034, -0.1), (0.1, 0.375, 0.028, 0.4), (-0.115, 0.29, 0.025, 0.2), (0.075, 0.232, 0.032, 0.2), (-0.015, 0.225, 0.024, -0.5), (0.15, 0.29, 0.023, 0), (0.08, 0.655, 0.02, 0.2), (-0.09, 0.62, 0.02, -0.2), (-0.12, 0.37, 0.018, 0)]
    back_ = [(0.0, 0.625, 0.024, 0.1), (-0.09, 0.59, 0.02, 0.4), (0.09, 0.59, 0.02, -0.3), (-0.1, 0.34, 0.03, 0.2), (0.09, 0.33, 0.026, -0.2), (0.0, 0.24, 0.032, 0.1), (-0.12, 0.23, 0.024, 0), (0.13, 0.235, 0.025, 0.3)]
    stamps = [(0, u, v, r, t, glory) for u, v, r, t in front_] + [(1, u, v, r, t, glory) for u, v, r, t in back_]
    stamps += [(0, u, v, 0.013, t, leaf_) for u, v, t in ((-0.055, 0.29, 0.4), (0.11, 0.315, -0.3), (-0.07, 0.385, 0), (0.025, 0.285, 1.0), (0.115, 0.6, 0))] + [(1, u, v, 0.014, t, leaf_) for u, v, t in ((-0.045, 0.3, 0.4), (0.045, 0.37, -0.3), (0.06, 0.25, 1.0), (-0.05, 0.655, 0))]
    for place in (2, 3):
        stamps += [(place, u, v, r, t, glory) for u, v, r, t in ((-0.03, 0.055, 0.02, 2.6), (-0.075, 0.125, 0.021, 3.0), (0.0, 0.15, 0.021, 2.6), (0.07, 0.085, 0.022, 3.1), (0.085, 0.16, 0.019, 3.0))] + [(place, u, v, 0.012, 2.8, leaf_) for u, v in ((-0.045, 0.09), (0.035, 0.115), (0.04, 0.045))]
    pieces, belt, bone, whole = kimono(coral, deep, light, rows, stamps, ARM_WRIST - 0.038, 0.052, yellow, edge='#e78886', inner=None, thread='#f6cfc4', sash_paint=[(lambda p: 0.35 * bump(p[:, 2], 0.5, 0.02), '#f7d468')], obi=(0.44, 0.54))

    def ribbon():
        y = on_surface(belt, 0, 0.5, front=False)[1]
        big = bow((0, y + 0.017, 0.512), yellow, '#c18d1c', 'spine', 1.75, 0.142, False, 0.42)
        return big

    def clip():
        c_ = on_scalp(0.82, 0.98, 0.026)
        skins = bow((0, 0, 0), yellow, '#c18d1c', 'head', 0.42, 0.001, True)
        skins = [skins[0], skins[1]]
        n = c_ - HAIR_AT
        a = math.atan2(n[0], -n[1])
        m = spin(0, 0.45, 0) @ np.eye(3)
        m = spin(-0.55, 0, a) @ spin(0, 0.35, 0)
        for s in skins:
            s.pts, s.normal = s.pts @ m.T + c_ * 1.0, s.normal @ m.T
        return skins
    toy, hub = pinwheel()
    lifted = (-0.62, -0.42, -0.52)
    clips = _swap(idle=_armed(idle, lifted, (0.0, -0.12, 0)), walk=_armed(walk, (-0.6, -0.5, -0.45), (0.0, -0.12, 0)), sit=_armed(people.sit, lifted, (0.0, -0.1, 0)), wave=_armed(people.wave, lifted, (0.0, -0.12, 0)), hold=_armed(idle, (-0.42, -0.7, -0.15), (0.0, 0, 0)), cheer=_held((0, 0, 0))[3][2])

    def spun(base, turns):
        def pose(t):
            return {**base(t), 'gripWheel': {'turn': (0, -2 * math.pi * turns * t, 0)}}
        return pose
    clips = [(n, f, spun(m, max(1, round(f / 30)))) for n, f, m in clips]
    before = dict(soft_people.HANDS)
    for k, (a, b) in before.items():
        soft_people.HANDS[k] = (a, HOLD)
    top = {'Head': lambda: on_head(face((0.0122, 0.0115, 0.0098), 0.35, 1.0)), 'Neck': neck, 'Eyes': lambda: on_head(dot_eyes(0.0168, 0.0268, 0.07, 0)), 'Brows': lambda: on_head(brow([(0.044, 0.94), (0.062, 0.951), (0.084, 0.949), (0.104, 0.936)], 0.004, '#40322f')),
           'Lids': lambda: on_head(both(drawn([(0.05, 0.893), (0.062, 0.905), (0.078, 0.9055), (0.092, 0.894)], 0.003, '#6b4a3d', 'head', 0.0015, steps=5))),
           'Mouth': lambda: on_head(mouth(0.038, 0.812, 0.037)), 'Hair': lambda: on_head(bob(0.728, [([(0.0, 0.2), (0.0, 0.8), (-0.07, 1.27)], 0.046), ([(0.03, 0.2), (0.16, 0.8), (0.2, 1.24)], 0.034), ([(-0.05, 0.2), (-0.27, 0.8), (-0.42, 1.25)], 0.042), ([(0.05, 0.2), (0.4, 0.8), (0.58, 1.24)], 0.042), ([(-0.1, 0.2), (-0.6, 0.8), (-0.86, 1.32)], 0.04), ([(0.1, 0.2), (0.7, 0.8), (0.95, 1.33)], 0.038)], 0.768, 14, 1.03)), 'Clip': lambda: on_head(clip())}
    model = figure('girl', top, {**pieces, 'Bow': ribbon, 'Pinwheel': lambda: toy, 'Hands': hands, 'Legs': lambda: low_legs(0.03), 'Geta': lambda: sandals_for('#c8474c', '#7a5136', True, strap_light='#e8787a')}, Build(size=0.92), clips, held=True)
    k = 0.92
    model.bones['gripWheel'] = ('gripR', tuple(hub * k), tuple((hub + (0, -0.05, 0)) * k))
    return model


# ---- the farmer ------------------------------------------------------------------------------------------------------------------------------------------------

def farmer():
    tones(WORN, GREY)
    use_face(0)
    denim, light, deep, cream = '#4a5a80', '#6778a0', '#333f5e', '#f0e6d2'
    rows = ((0.325, 0.181, 0.146), (0.4, 0.17, 0.138), (0.46, 0.163, 0.133))
    stop = ARM_ELBOW * 0.92
    arm = keep(0.006, rope([(*mid(SHOULDER, ELBOW, -0.2), 0.05), (*SHOULDER, 0.0595), (*mid(SHOULDER, ELBOW, 0.5), 0.064), (*mid(SHOULDER, ELBOW, 1.0), 0.066)]), lambda p: arm_way(p) - stop)
    edge = lambda z: np.radians(17 + 5 * fade(z, 0.4, 0.55) + 9 * fade(z, 0.58, 0.7) + 4 * (1 - fade(z, 0.32, 0.4)))
    outer = swell(join(0.014, bag(rows, 0.0085), mirrored(arm)), lambda p: ARMPIT(p) + armhole(p, 0.0022) - 0.0014 * bump(p[:, 2], 0.632, 0.0018) * (ax(p) < 0.125) - 0.0012 * bump(p[:, 2], rows[0][0] + 0.013, 0.0016) + 0.003 * np.cos(5 * turned_round(p) + 0.4) * fade(-p[:, 2], -0.42, -0.34))
    inner = bag(((0.27, *rows[0][1:]), *rows), -0.002)
    gap = lambda p: (np.abs(turned_round(p)) - edge(p[:, 2])) * 0.14
    front_ = Form(lambda p: smax_(gap(p), p[:, 1] + 0.02), (-0.16, -0.24, 0.27), (0.16, 0.0, 0.78))
    coat = cut(0.003, outer, inner, egg((0, 0.002, 0.735), (0.078, 0.074, 0.058)), front_)
    bone = dressed(bag(rows, 0.0085), arm, elbow=False)
    worn = felt(wash(denim, (lambda p: 0.4 * fade(p[:, 2], 0.5, 0.68), light), (lambda p: fade(-inner(p), -0.0035, -0.0005) * (1 - in_sleeve(p, 0.1)), deep), (lambda p: 0.5 * bump(gap(p) * (p[:, 1] < 0) + 1.0 * (p[:, 1] >= 0), 0.006, 0.004), light)), 0.34, 0.009)
    a, b = ARM_ELBOW * 0.8, ARM_ELBOW * 1.1
    roll = rope([(*mid(SHOULDER, ELBOW, 0.78), 0.071), (*mid(SHOULDER, ELBOW, 0.95), 0.0745), (*mid(SHOULDER, ELBOW, 1.12), 0.0725)], 2)
    roll = keep(0.007, cut(0.004, roll, rope([(*mid(SHOULDER, ELBOW, 0.97), 0.058), (*mid(SHOULDER, ELBOW, 1.4), 0.0605)], 0)), lambda p: a - arm_way(p), lambda p: arm_way(p) - b)
    wing = [(0.044, 0.8), (0.102, 0.8), (0.104, 0.69), (0.086, 0.618), (0.034, 0.64), (0.042, 0.71)]

    def shirt():
        edge_band = keep(0.0025, skin_of(outer, -0.0085, 0.0026), lambda p: -gap(p) - 0.0025, lambda p: gap(p) - 0.0175, lambda p: p[:, 1] + 0.01, lambda p: rows[0][0] + 0.001 - p[:, 2], lambda p: p[:, 2] - 0.655)
        out = [sculpt(coat, 0.0037, worn, bone), sculpt(edge_band, 0.0025, felt(wash(denim, (lambda p: 0.3 + 0 * p[:, 0], light)), 0.24, 0.009), bone, 0.7, share=0.45), *both(sculpt(swell(roll, lambda p: 0.002 * np.cos(4 * round_arm(p))), 0.0031, felt('#aeb6c6', 0.24, 0.008), 'armUpL', 0.9)), turndown(outer, wing, denim, light, 0.664, high=0.0115, stand=(0.0775, 0.0725, 0.711, 0.0112))]
        for z in (0.352, 0.42, 0.49, 0.56):
            t = np.linspace(-0.14, -0.02, 400)
            x = float(t[len(t) - 1 - np.argmax([gap(np.array([on_surface(outer, q, z)]))[0] > 0.0085 for q in t[::-1]])])
            out.append(sculpt(egg(on_surface(outer, x, z, 0.0022), (0.0088, 0.0042, 0.0088), 2, 2.6), 0.0014, wash('#8d7a55', (lambda p: 0.4 * fade(p[:, 2], z, z + 0.008), '#b7a47c')), bone, 0.4, 'shiny'))
        pocket = badge(outer, [(0.066, 0.575), (0.108, 0.575), (0.108, 0.53), (0.087, 0.518), (0.066, 0.53)], -0.004, 0.0042)
        out.append(sculpt(pocket, 0.0023, worn, bone, 0.5, share=0.45))
        for line in ([(0.0685, 0.572), (0.0685, 0.532), (0.087, 0.521), (0.1055, 0.532), (0.1055, 0.572)],):
            out.append(stitches(down(pocket, line, lift=0.0002, n=30), bone, '#a9b2c8', 0.0125, 0.004, 0.0011))
        return out
    under = trunk(-0.003, 0.37)
    front = keep(0.004, under, lambda p: gap(p) - 0.04, lambda p: p[:, 1] + 0.005, lambda p: 0.398 - p[:, 2])  # only what the open shirt shows; the rest came out under the arm
    vest = lambda: [sculpt(swell(cut(0.006, front, egg((0, -0.03, 0.72), (0.074, 0.12, 0.066))), slits([(-0.05, 0.44), (-0.01, 0.43), (0.04, 0.445)], [(-0.04, 0.5), (0.0, 0.49), (0.03, 0.5)], depth=0.004, wide=0.007, fading=True)), 0.004, felt(cream, 0.12), 'spine')]

    def low():
        dark, seam, mauve = '#51454a', '#372e33', '#5f638c'
        out = trousers(dark, seam, 0.158, slim=1.16)
        leg = rope([(0.0785, 0, 0.3, 0.086), (0.084, 0, 0.18, 0.082)], 0)
        side = lambda p: 0.1 - ax(p)
        spot = lambda y0, z0, w, h: (lambda p: smax_(np.abs(p[:, 1] - y0) - w, np.abs(p[:, 2] - z0) - h))
        for z, h, lift, w in ((0.246, 0.031, 0.0065, 0.036), (0.27, 0.0115, 0.0105, 0.0385)):
            out += both(sculpt(keep(0.004, skin_of(leg, -0.012, lift - 0.001), spot(0.0, z, w, h), side), 0.0027, felt(dark, 0.2), 'legUpL', 0.6, share=0.45))
        waist = loft([(0.33, 0, 0, 0.15, 0.121), (0.37, 0, 0, 0.1525, 0.1225), (0.41, 0, 0, 0.1515, 0.122)], people.BP, 0.006)
        out.append(sculpt(swell(waist, lambda p: 0.0018 * np.cos(p[:, 2] * 260 + 2 * np.sin(3 * turned_round(p)))), 0.0034, felt(mauve, 0.2), 'hips'))
        y = on_surface(waist, 0, 0.392)[1]
        return out + bow((0.004, y - 0.006, 0.394), mauve, '#454870', 'hips', 0.62, 0.075)

    def band():
        """A towel with dots around the head, knotted behind."""
        cy, z0 = 0.004, 0.985
        ring = [(0.1835 * math.sin(a), cy - 0.1755 * math.cos(a), z0 + 0.012 * math.cos(a), 0.0335 - 0.006 * (1 - math.cos(a)) / 2) for a in np.linspace(0, 2 * math.pi, 32, endpoint=False)]
        cloth_ = swell(rope(ring, 2, 0.3, (0, 0, 1), True), lambda p: 0.0026 * np.sin(p[:, 2] * 150 + 2.2 * np.sin(3 * turned_round(p, 0, cy))))

        def dotted(p):
            u, v = turned_round(p, 0, cy) * 0.18 / 0.0215, p[:, 2] / 0.0185
            v0 = np.floor(v)
            u = u + 0.5 * (v0 % 2)
            return np.hypot((u - np.floor(u) - 0.5) * 0.0215, (v - v0 - 0.5) * 0.0185) - 0.0044
        layers = [(lambda p: sharp(dotted(p)), '#3b456e')]
        cotton = wash('#f1ece2', *layers)
        kx, ky, kz = 0, cy + 0.187, z0 - 0.018
        tails = [rope([(0.004 * k, ky, kz, 0.013), (0.022 * k, ky + 0.024, kz - 0.036, 0.0185), (0.034 * k, ky + 0.03, kz - 0.082, 0.0235)], 5, 0.36, (1, 0, 0.2)) for k in (1, -1)]
        d2 = lambda p: (lambda u, v: np.hypot((u - np.floor(u) - 0.5) * 0.019, (v - np.floor(v) - 0.5) * 0.019) - 0.0042)(p[:, 0] / 0.019 + 0.5 * (np.floor(p[:, 2] / 0.019) % 2), p[:, 2] / 0.019)
        spots_ = wash('#f1ece2', (lambda p: sharp(d2(p)), '#3b456e'))
        return [sculpt(cloth_, 0.0026, felt(cotton, 0.1), 'head', 0.9, borders=lambda p: cotton(p, None)), sculpt(join(0.004, *tails), 0.0025, felt(spots_, 0.1), 'head', 0.9, borders=lambda p: spots_(p, None)), sculpt(egg((kx, ky + 0.009, kz), (0.022, 0.018, 0.0205), 2.5), 0.0025, felt(spots_, 0.1), 'head', 0.9, borders=lambda p: spots_(p, None))]
    wrinkles = [[(0.026, 0.83), (0.044, 0.81), (0.05, 0.785)], [(0.032, 0.862), (0.045, 0.846), (0.07, 0.838)], [(0.108, 0.862), (0.124, 0.866)], [(0.108, 0.851), (0.123, 0.846)], [(0.0, 0.948), (0.02, 0.952), (0.045, 0.962)], [(0.009, 0.902), (0.011, 0.92)], [(0.066, 0.812), (0.072, 0.79)], [(0.0, 0.752), (0.014, 0.754)]]
    top = {'Head': lambda: on_head(face((0.0285, 0.029, 0.0235), 0.45, 0.3, [(lambda p: 0.35 * fade(noise(p / 0.017, 12), 0.72, 0.84) * fade(ax(p), 0.05, 0.08), WORN[2])], wings=True, sag=0.008, ear=1.12)), 'Neck': neck,
           'Eyes': lambda: on_head(tired_eyes((0.0235, 0.0145), (0.0098, 0.0112), 0.36, 0.42)), 'Brows': lambda: on_head(brow([(0.026, 0.9), (0.046, 0.9155), (0.075, 0.933), (0.104, 0.929)], 0.0125, '#6b6668', '#949092')),
           'Mouth': lambda: on_head(smile(0.036, 0.7855, -0.0135, 0.005)), 'Lines': lambda: on_head(lines(*wrinkles, width=0.0036)), 'Hair': lambda: on_head(hair(False, 21, (), 0.2, 0.8), combed(spiky(5), keep(0.01, egg(HAIR_AT, HAIR_R * 1.0, 2.1), lambda p: 0.94 - p[:, 2]), soft_people._hair_paint)), 'Band': lambda: on_head(band())}
    return figure('farmer', top, {'Chest': lambda: open_chest(under), 'Undershirt': vest, 'Shirt': shirt, 'Hands': lambda: bare_arms(0.1), 'Trousers': low, 'Boots': lambda: boots('#6c7040', '#4b4e2b', '#868a55', '#5a5d35', '#7f8450')}, Build(size=1.2, hip=0.365, neck=0.735, hand=1.12, foot=1.04, head=1.1, face=(0.92, 1.0, 1.02)), stoop(people.CLIPS, 0.17, 0.12))


# ---- the elder with the bowl ------------------------------------------------------------------------------------------------------------------------------------------

def elder():
    """He sits cross-legged on a folded blanket with a bowl of coins before him; only his back, head and arms move."""
    tones(WORN, GREY)
    use_face(0)
    olive, light, deep, dark, grey = '#5f6844', '#7b845a', '#424a2f', '#4a4654', '#b5aa9c'
    m = Figure('npcs', 'elder-ver02', TITLES['elder'])
    m.line = LINE
    head_shift = np.array((0, -0.085, -0.225))
    m.bones = {'root': (None, (0, 0, 0), (0, 0, 0.1)), 'hips': ('root', (0, 0.03, 0.08), (0, 0.03, 0.16)), 'spine': ('hips', (0, 0.03, 0.16), (0, -0.05, 0.45)), 'head': ('spine', (0, -0.075, 0.485), (0, -0.085, 0.84)), 'eyes': ('head', (0, -0.225, 0.69), (0, -0.225, 0.75)), 'mouth': ('head', (0, -0.225, 0.595), (0, -0.225, 0.63)), 'arms': ('spine', (0, -0.06, 0.36), (0, -0.25, 0.27))}
    rag = lambda form, z, seed=1: (lambda p: z + 0.018 * (2 * np.abs(((turned_round(p, 0, 0.03) * 6.5 + 1.2 * np.sin(turned_round(p, 0, 0.03) * 3 + seed)) % 1) - 0.5) - 0.5) * 1.2 - p[:, 2])  # above 0 below the torn edge
    coat_ = loft([(0.05, 0, 0.055, 0.205, 0.145), (0.12, 0, 0.052, 0.203, 0.15), (0.2, 0, 0.04, 0.19, 0.148), (0.3, 0, 0.015, 0.182, 0.137), (0.39, 0, -0.018, 0.165, 0.118), (0.45, 0, -0.045, 0.125, 0.096), (0.485, 0, -0.06, 0.082, 0.078)], 2.3, 0.012)
    left = rope([(0.125, -0.03, 0.41, 0.06), (0.172, -0.055, 0.35, 0.068), (0.198, -0.09, 0.275, 0.071), (0.178, -0.16, 0.232, 0.066), (0.128, -0.2, 0.233, 0.058)], 6)
    end_l = lambda p: -(p - (0.1, -0.218, 0.234)) @ np.array((0.83, 0.55, 0.0)) - 0.003 + 0.004 * np.sin(np.arctan2(p[:, 2] - 0.233, p[:, 1] + 0.2) * 9)
    arm_ = keep(0.004, left, end_l)
    folds_ = slits([(0.13, 0.31), (0.17, 0.3), (0.21, 0.315)], [(0.14, 0.27), (0.18, 0.262), (0.22, 0.28)], depth=0.006, wide=0.009, fading=True, front=None)
    hole_l = rope([(0.16, -0.18, 0.234, 0.045), (0.08, -0.23, 0.236, 0.052)], 0)
    whole = join(0.016, coat_, mirrored(arm_))
    vee = flat_shape([(-0.062, 0.53), (0.062, 0.53), (0.03, 0.36), (0.055, 0.2), (0.07, 0.0), (-0.07, 0.0), (-0.055, 0.2), (-0.03, 0.36)])
    front_ = Form(lambda p: np.maximum(vee(p), p[:, 1] + 0.03), (-0.08, -0.25, 0.0), (0.08, -0.03, 0.53))
    whole = swell(whole, lambda p: 0.0045 * np.sin(p[:, 2] * 38 + 2 * np.sin(5 * p[:, 0] * 6)) * fade(p[:, 1], 0.0, 0.08) * 0.7 + 0.0026 * np.cos(6 * turned_round(p, 0, 0.03)) * fade(-p[:, 2], -0.25, -0.1) - 0.0018 * bump(p[:, 0], 0, 0.002) * (p[:, 1] > 0.05) * 0)
    inside = loft([(0.0, 0, 0.05, 0.19, 0.132), (0.12, 0, 0.048, 0.188, 0.137), (0.2, 0, 0.036, 0.176, 0.135), (0.24, 0, 0.03, 0.17, 0.13)], 2.3, 0.01)
    coat = cut(0.004, whole, front_, inside, mirrored(hole_l), egg((0, -0.075, 0.51), (0.077, 0.073, 0.05)), Form(lambda p: -rag(None, 0.082)(p) * 0.8, (-0.25, -0.2, 0.0), (0.25, 0.25, 0.11)), *[egg((x, y, z), (0.0105, 0.05, 0.0085), rot=spin(0, 0, r)) for x, y, z, r in ((0.198, -0.17, 0.222, 0.7), (-0.19, -0.18, 0.226, -0.7), (0.11, 0.19, 0.105, 0.2))])

    def body(p):
        on = fade(coat_(p) - np.minimum(left(p), left(p * (-1, 1, 1))), -0.02, 0.05)
        t = fade(p[:, 2], 0.1, 0.3) * (1 - 0.8 * on)
        return {'arms': on * 0.8, 'spine': t, 'hips': np.clip(1 - t - 0.8 * on, 0, 1)}
    faded = lambda p, n: grainy(wash(olive, (lambda q: 0.45 * fade(q[:, 2], 0.3, 0.46), light), (lambda q: 0.5 * fade(noise(q / 0.06, 5), 0.55, 0.8), '#6f6240'), (lambda q: 0.8 * fade(-inside(q), -0.004, 0.0), deep), (lambda q: 0.45 * fade(-q[:, 2], -0.12, -0.08), '#8f8560'))(p, n), 0.34 * (noise(p / 0.0075, 3) - 0.5) + 0.2 * (noise(p / 0.05, 4) - 0.5))

    def patch_(form, at, way, size, color, bone_, turn=0.0, thread='#a39a90'):
        """A square of other cloth, sewn on with big stitches."""
        way = np.array(way, float) / np.linalg.norm(way)
        up = np.array((0, 0, 1.0)) if abs(way[2]) < 0.8 else np.array((0, -1.0, 0))
        u = np.cross(up, way)
        u /= np.linalg.norm(u)
        v = np.cross(way, u)
        u, v = u * math.cos(turn) + v * math.sin(turn), v * math.cos(turn) - u * math.sin(turn)
        c = hit(form, at, way, 0.3)[0]
        a, b = size
        rim = lambda p: smax_(np.abs((p - c) @ u) - a - 0.0022 * np.sin((p @ v) * 190), np.abs((p - c) @ v) - b - 0.0022 * np.sin((p @ u) * 170 + 1), 0.006)
        f = keep(0.002, skin_of(form, -0.004, 0.0038), rim, lambda p: 0.045 - (p - c) @ way - 0.03 - 0.045)
        r = max(a, b) * 1.5 + 0.01
        f.lo, f.hi = np.maximum(f.lo, c - r), np.minimum(f.hi, c + r)
        out = [sculpt(f, 0.0024, lambda p, n: grainy(wash(color)(p, n), 0.4 * (noise(p / 0.006, 8) - 0.5)), bone_, 0.4, share=0.45)]
        for s, t, along, across in [(k * a, q * b, u, v) for k in (1, -1) for q in (-0.62, 0.0, 0.62)] + [(q * a, k * b, v, u) for k in (1, -1) for q in (-0.62, 0.0, 0.62)]:
            p0 = c + u * s + v * t
            ends = hit(f if False else swell(form, 0.0026), np.array([p0 - along * 0.0085 - way * 0.05, p0 + along * 0.0085 - way * 0.05]), way, 0.12)
            out.append(stitches(ends, bone_, thread, 1.0, 0.0085, 0.0026))
        return out

    def wear():
        lap = lambda k: [(0.028 * k, 0.29), (0.029 * k, 0.36), (0.052 * k, 0.447), (0.078 * k, 0.442), (0.069 * k, 0.42), (0.088 * k, 0.413), (0.067 * k, 0.35)]
        out = [sculpt(coat, 0.0036, faded, body), sculpt(join(0, *[badge(whole, lap(k), -0.004, 0.0066, 0.003) for k in (1, -1)]), 0.0024, felt(wash(olive, (lambda p: 0.45 + 0 * p[:, 0], light)), 0.3, 0.008), 'spine', 0.8, share=0.45)]
        ring = rope([(0.084 * math.sin(a), -0.066 - 0.079 * math.cos(a), 0.482 - 0.016 * math.cos(a) - 0.012 * abs(math.sin(a)), 0.0165) for a in np.linspace(0.75, math.tau - 0.75, 20)], 3, 0.6, (0, 0, 1))
        out.append(sculpt(ring, 0.0029, felt(wash(olive, (lambda p: 0.4 + 0 * p[:, 0], light)), 0.3, 0.008), 'spine', 0.8))
        out += patch_(whole, (-0.17, -0.06, 0.32), (-0.75, -0.62, 0.15), (0.0275, 0.025), '#6d6c80', 'spine', 0.15) + patch_(whole, (0.15, -0.045, 0.385), (0.62, -0.5, 0.6), (0.026, 0.023), '#9b7568', 'spine', -0.35)
        return out + patch_(whole, (-0.085, 0.05, 0.215), (-0.25, 1.0, 0.0), (0.034, 0.04), '#746a72', 'hips', 0.12) + patch_(whole, (0.16, 0.02, 0.33), (0.85, 0.55, 0.1), (0.026, 0.03), '#9b7568', 'spine', 0.1)

    def inner():
        chest = loft([(0.1, 0, -0.02, 0.1, 0.085), (0.25, 0, -0.03, 0.12, 0.096), (0.38, 0, -0.035, 0.128, 0.094), (0.45, 0, -0.055, 0.1, 0.078), (0.485, 0, -0.068, 0.068, 0.062)], 2.2, 0.01)
        y = front_of(chest)
        folds2 = []
        for k in (1, -1):
            for i in range(2):
                pts = [(x * k, z) for x, z in ((0.052 - 0.02 * i, 0.478), (0.036 - 0.02 * i, 0.42), (-0.012 - 0.016 * i, 0.35), (-0.05, 0.29))]
                folds2.append(rope([(x, float(y(x, z)[0]) - 0.002 - 0.003 * (k > 0) + 0.001 * i, z, 0.013) for x, z in pts], 5, 0.32, (1, 0, 0.6)))
        skin = rope([(0, -0.055, 0.42, 0.052), (0, -0.07, 0.48, 0.052), (0, -0.085, 0.53, 0.054)], 0)
        return [sculpt(join(0.004, chest, *folds2), 0.0036, felt(wash(grey, (lambda p: 0.3 * fade(-p[:, 2], -0.35, -0.25), '#8f8578')), 0.24, 0.008), 'spine'), sculpt(skin, 0.005, soft_people.SKIN, 'spine', 0, 'skin')]

    def legs_():
        """Two thick folded legs; the feet are hidden under them."""
        thigh = rope([(0.07, 0.07, 0.115, 0.078), (0.15, 0.0, 0.118, 0.086), (0.19, -0.075, 0.112, 0.08), (0.15, -0.145, 0.1, 0.07), (0.075, -0.16, 0.092, 0.06), (0.0, -0.145, 0.082, 0.05)], 6)
        shape = keep(0.012, join(0.02, mirrored(thigh), egg((0, 0.07, 0.1), (0.16, 0.12, 0.075), 2.4)), lambda p: 0.036 - p[:, 2])
        shape = swell(shape, lambda p: 0.0042 * np.sin(ax(p) * 90 + p[:, 2] * 45 + 2 * np.sin(p[:, 1] * 40)) * fade(ax(p), 0.03, 0.08) - 0.007 * bump(p[:, 0], 0.012, 0.006) * fade(-p[:, 1], 0.08, 0.12))
        cloth_ = lambda p, n: grainy(wash(dark, (lambda q: 0.35 * fade(q[:, 2], 0.1, 0.19), '#625e6e'), (lambda q: 0.8 * fade(0.03 - ax(q), 0, 0.01) * fade(-q[:, 1], 0.1, 0.13), '#5d4c4c'))(p, n), 0.36 * (noise(p / 0.0085, 6) - 0.5) + 0.16 * (noise(p / 0.05, 2) - 0.5))
        out = [sculpt(shape, 0.0039, cloth_, 'hips')]
        return out + patch_(shape, (-0.13, -0.11, 0.105), (-0.15, -1.0, 0.18), (0.034, 0.033), '#7b6d6e', 'hips', 0.06) + patch_(shape, (0.16, -0.08, 0.11), (0.9, -0.62, 0.2), (0.026, 0.032), '#7b6262', 'hips', -0.1)

    def cupped():
        """Both hands side by side, palms up."""
        fan = []
        base = np.array((0.03, -0.262, 0.243))
        palm = join(0.012, egg((0.034, -0.245, 0.24), (0.036, 0.042, 0.021), 2.4, rot=spin(-0.1, -0.35, 0.35)), rope([(0.125, -0.198, 0.236, 0.036), (0.08, -0.222, 0.238, 0.0335), (0.05, -0.238, 0.24, 0.032)], 4))
        palm = cut(0.016, palm, egg((0.022, -0.262, 0.274), (0.034, 0.04, 0.024)))
        for i in range(4):
            x = 0.058 - 0.0165 * i
            fan.append(rope([(x, -0.268 - 0.003 * i, 0.238 - 0.0025 * i, 0.0118), (x - 0.007, -0.297 - 0.002 * i, 0.238 - 0.002 * i, 0.0113), (x - 0.013, -0.317 - 0.002 * i, 0.25 - 0.002 * i, 0.0102)], 4))
        thumb = rope([(0.066, -0.248, 0.256, 0.0135), (0.056, -0.275, 0.269, 0.012), (0.044, -0.293, 0.272, 0.0102)], 4)
        form = join(0.0045, palm, *fan, thumb)
        paint = felt(wash(soft_people.SKIN, (lambda p: 0.45 * fade(-p[:, 1], 0.295, 0.325), soft_people.SKIN_RED)), 0.08, 0.007)
        return both(sculpt(form, 0.0024, paint, 'arms', 0.9, 'skin'))

    def mat():
        low = swell(egg((0, 0.005, 0.0115), (0.277, 0.226, 0.0118), 7, 2.6), lambda p: 0.002 * np.sin(p[:, 0] * 30 + 1))
        high = swell(egg((0, 0.007, 0.0325), (0.268, 0.219, 0.0118), 7, 2.6), lambda p: 0.002 * np.sin(p[:, 0] * 26 + p[:, 1] * 20))
        side = egg((-0.262, 0.006, 0.022), (0.022, 0.22, 0.0215), 6, 2.2)
        wool = lambda p, n: grainy(wash('#a89a8c')(p, n), 0.4 * (noise(p / 0.0065, 3) - 0.5) + 0.2 * (noise(p / 0.06, 4) - 0.5))
        return [sculpt(join(0.003, low, high, side), 0.0045, wool, 'root')]

    def bowl():
        c = np.array((0.0, -0.375, 0.0))
        round_ = lambda p: np.hypot(p[:, 0] - c[0], p[:, 1] - c[1])
        out_ = loft([(0.0, *c[:2], 0.045, 0.045), (0.011, *c[:2], 0.05, 0.05), (0.03, *c[:2], 0.079, 0.079), (0.058, *c[:2], 0.098, 0.098), (0.074, *c[:2], 0.1, 0.1)], 2.0, 0.005)
        well = loft([(0.021, *c[:2], 0.05, 0.05), (0.035, *c[:2], 0.071, 0.071), (0.06, *c[:2], 0.0885, 0.0885), (0.1, *c[:2], 0.091, 0.091)], 2.0, 0.01)
        glaze_ = lambda p, n: grainy(wash('#d9ccb0', (lambda q: 0.6 * fade(noise(np.stack([np.arctan2(q[:, 0], q[:, 1] - c[1]) * 2.2, q[:, 2] / 0.0085, 0 * q[:, 0]], 1), 5), 0.56, 0.76), '#7b8fa6'), (lambda q: 0.5 * fade(noise(q / 0.012, 9), 0.7, 0.86), '#8a765c'))(p, n), 0.2 * (noise(p / 0.02, 3) - 0.5))
        coin = lambda x, y, z, col, hi, t: [sculpt(swell(egg((x, y, z), (0.0205, 0.0205, 0.0036), 2, 6, spin(*t)), lambda p, x=x, y=y: -0.0009 * bump(np.hypot(p[:, 0] - x, p[:, 1] - y), 0.0165, 0.0014) + 0.0008 * (np.hypot(p[:, 0] - x, p[:, 1] - y) < 0.0085)), 0.0014, wash(col, (lambda p: 0.5 * fade(p[:, 2], z, z + 0.004), hi)), 'root', 0.5, 'metal')]
        return [sculpt(cut(0.004, out_, well), 0.0028, glaze_, 'root', 0.9, 'glaze')] + coin(-0.026, -0.385, 0.0315, '#c79a35', '#f4d478', (0.1, 0.08, 0)) + coin(0.021, -0.39, 0.0315, '#a4a7ad', '#e6e9ee', (0.08, -0.12, 0)) + coin(0.0, -0.352, 0.033, '#b98a30', '#efcb6a', (-0.12, 0.05, 0))

    def lower(skins):
        for s in skins:
            s.pts = s.pts * (0.94, 1, 1) + head_shift
        return skins
    stubble = [(lambda p: 0.75 * fade(noise(p / 0.0048, 13), 0.5, 0.72) * fade(-p[:, 1], 0.03, 0.07) * np.clip(np.exp(-((p[:, 2] - 0.765) / 0.02) ** 2 - (ax(p) / 0.062) ** 4) + 0.9 * np.exp(-((p[:, 2] - 0.813) / 0.0085) ** 2 - (ax(p) / 0.05) ** 4), 0, 1), '#8a8587')]
    tufts = ((-1.2, 1.0, 0.1), (-1.75, 0.8, 0.095), (1.25, 0.85, 0.11), (1.8, 1.05, 0.1), (0.2, 0.2, 0.09), (-0.5, 0.35, 0.075), (2.5, 0.8, 0.08), (-2.4, 0.9, 0.09), (1.5, 1.4, 0.085), (-1.5, 1.45, 0.085), (3.1, 1.2, 0.07))
    pieces = {'Head': lambda: lower(on_head(face((0.0295, 0.03, 0.026), 0.95, 0.35, stubble, wings=True, sag=0.004, ear=1.08))), 'Eyes': lambda: lower(on_head(tired_eyes((0.0215, 0.0165), (0.0122, 0.0142), 0.2, -0.22))), 'Brows': lambda: lower(on_head(brow([(0.032, 0.946), (0.052, 0.952), (0.078, 0.943), (0.106, 0.917)], 0.0118, '#77727a', '#a19ca2'))),
              'Mouth': lambda: lower(on_head(drawn([(-0.034, 0.7975), (-0.017, 0.7885), (0, 0.7865), (0.017, 0.7885), (0.034, 0.7975)], 0.005, '#7a3d30', 'mouth', 0.0024, 'eye', 0.4))), 'Lines': lambda: lower(on_head(lines([(0.034, 0.828), (0.05, 0.81), (0.055, 0.792)], [(0.108, 0.862), (0.124, 0.866)], [(0.108, 0.851), (0.123, 0.846)], [(0.0, 0.982), (0.022, 0.98)], width=0.0034))),
              'Hair': lambda: lower(on_head(hair(False, 17, tufts, 0.25, 1.3))), 'Coat': wear, 'Shirt': inner, 'Legs': legs_, 'Hands': cupped, 'Mat': mat, 'Bowl': bowl}
    for piece, make in pieces.items():
        m.pieces[piece] = soft.kept('elder-ver02', piece, lambda: flat([make]))
    s_ = lambda t, k=1, o=0.0: math.sin(2 * math.pi * k * t + o)
    blink = lambda t, *at: 0.12 if any(abs(t - a) < 0.02 for a in at) else 1

    def sits(t):
        return {'spine': {'turn': (0.012 * s_(t), 0, 0), 'size': 1 + 0.006 * s_(t)}, 'head': {'turn': (0.03 * s_(t, 1, 0.8), 0, 0.05 * s_(t, 1, 1.6))}, 'arms': {'turn': (0.012 * s_(t, 1, 0.5), 0, 0)}, 'eyes': {'size': blink(t, 0.35, 0.8)}}

    def thanks(t):
        k = kit.fade(t, 0, 0.35) * (1 - kit.fade(t, 0.62, 1))
        return {'spine': {'turn': (0.2 * k, 0, 0)}, 'head': {'turn': (0.32 * k, 0, 0)}, 'arms': {'turn': (-0.16 * k, 0, 0)}, 'eyes': {'size': 1 - 0.85 * k}, 'mouth': {'size': 1 + 0.12 * k}}

    def looks(t):
        k = math.sin(2 * math.pi * t)
        return {**sits(t), 'head': {'turn': (-0.06, 0.05 * k, 0.42 * k)}}
    m.clips = [('idle', 90, sits), ('thanks', 60, thanks), ('look', 90, looks)]
    return m


MODELS = {'grandma': grandma, 'worker': worker, 'police': police, 'guard': guard, 'shopper': shopper, 'boy': boy_, 'girl': girl_, 'farmer': farmer, 'elder': elder}

def build(name):
    start = time.time()
    track(f'{name}-ver02', 'npcs')
    info = MODELS[name]().save()
    print('BUILT', info['name'], 'size', *info['size'], 'triangles', info['triangles'], 'seconds', round(time.time() - start))


if __name__ == '__main__':
    for name in sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else MODELS:
        build(name.replace('-ver02', ''))
