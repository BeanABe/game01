# Author: Vu Le Minh
"""The two teachers of the School Yard, ver02, after their drawings.
blender --background --python art3d/scripts/teachers_ver02.py [-- teacher-1-ver02 ...]"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.dont_write_bytecode = True
import people  # noqa: E402
import soft_people  # noqa: E402
from kids_ver02 import build_all  # noqa: E402
from parents import DAD, MOM, _held  # noqa: E402
from parents_ver02 import ARMPIT, OPEN_NECK, bag, bow, buttons, collar, creased, long_sleeve, open_chest, open_coat, swinging  # noqa: E402
from soft import bump, cut, egg, fade, ink, join, keep, loft, mirrored, rope, sculpt, skin_of, slits, spin, swell, wash  # noqa: E402
from soft_people import *  # noqa: E402,F403
from soft_people import ARM_ELBOW, ARM_WRIST, Shoe, _hair_paint, _hairline  # noqa: E402

ax = lambda p: np.abs(p[:, 0])
BROWN, LEATHER, LEATHER_DARK, SOLE_BROWN = ('#573d31', '#97705a', '#33221c'), '#a5683a', '#74421f', '#5d3a22'


def brown_hair():
    soft_people.HAIR, soft_people.HAIR_LIGHT, soft_people.HAIR_DARK = BROWN


def shirt_form(rows, arm=None, tip=OPEN_NECK[0], wide=OPEN_NECK[1]):
    """A shirt with buttons that is tucked in and hangs over the belt a little."""
    body = loft([(z, 0, 0, a, b) for z, a, b in rows], people.BP, 0.012)
    whole = join(0.014, body, mirrored(arm)) if arm else body

    def by(p):
        yoke = -0.0015 * bump(p[:, 2], 0.618 - 0.01 * np.cos(p[:, 0] * 22), 0.002) * fade(p[:, 1], 0.02, 0.05) * (ax(p) < 0.13)
        hang = 0.0042 * np.cos(9 * turned_round(p) + 0.6) * bump(p[:, 2], 0.375, 0.022) * (ax(p) < 0.18)
        placket = -0.0018 * (bump(p[:, 0], 0.0135, 0.0018) + bump(p[:, 0], -0.0135, 0.0018)) * fade(-p[:, 1], 0.02, 0.05)
        return yoke + hang + placket + (ARMPIT(p) + armhole(p) if arm else 0)
    whole = swell(whole, by)
    return cut(0.005, whole, *neck_hole(tip, wide)), whole, body


def cord(form, low, color, light):
    """A lanyard: two sides that meet at the height `low`; its upper end lies under the collar."""
    y = front_of(form)
    sides = [rope([(x * k, float(y(x * k, z)[0]) - 0.0035, z, 0.0052) for x, z in ((0.0035, low), (0.0135, low + (0.6 - low) * 0.45), (0.029, 0.612), (0.043, 0.648), (0.056, 0.672))], 5, 0.5, (1, 0, 0)) for k in (1, -1)]
    return sculpt(join(0, *sides), 0.0017, wash(color, (lambda p: 0.4 * fade(np.cos(p[:, 2] * 2 * math.pi / 0.008), 0.2, 0.9), light)), 'spine', 0.5, folds=0.5)


def leather(color, dark):
    return wash(color, (lambda p: 0.35 * fade(p[:, 2], 0.05, 0.075), '#c98a55'), (lambda p: 0.45 * fade(-p[:, 2], -0.042, -0.026), dark))


def neat_hair():
    """Short hair with a parting on the left, combed over to the other side."""
    rnd = np.random.default_rng(5)
    j = lambda s: float(rnd.uniform(-s, s))
    base = keep(0.012, egg(HAIR_AT, HAIR_R * 1.0, 2.1), lambda p: _hairline(p) + 0.012 * fade(-p[:, 1], 0.06, 0.12))
    low = lambda a: float(np.interp(abs(a), (0.9, 1.12, 1.4, 1.75, 2.2, 3.15), (1.2, 1.5, 1.45, 1.85, 2.08, 2.12)))
    locks, part = [], 0.62
    for i in range(20):  # sides and back, close to the head
        a = 1.0 + (2 * math.pi - 2.0) * (i + 0.5) / 20
        a = a if a < math.pi else a - 2 * math.pi
        s = 1 if a > 0 else -1
        locks.append(lock((a, 0.85), (a + 0.05 * s + j(0.03), low(a) + j(0.03)), 0.0235, (0, 0.006, 0.001)))
        locks.append(lock((a - 0.1 * s, 0.35), (a + 0.06 * s + j(0.04), low(a) - 0.3 + j(0.05)), 0.03, (0.003, 0.0115, 0.011)))
    for k in (1, -1):
        locks.append(lock((1.1 * k, 1.05), (1.2 * k, 1.62), 0.0155, (0, 0.002, 0.0)))
    for i in range(9):  # over the forehead, from the parting to the right
        t = i / 8
        locks.append(lock((part - 0.1 - 0.25 * t, 0.78 - 0.45 * t), (0.28 - 1.5 * t + j(0.03), 0.99 + 0.05 * math.sin(3 * t) + 0.16 * t * t + 0.035 * (i % 2)), 0.031, (0.008, 0.019, 0.011)))
    for i in range(6):  # a second, higher wave
        t = i / 5
        locks.append(lock((part - 0.15 - 0.6 * t, 0.62 - 0.3 * t), (-0.1 - 1.35 * t, 0.8 + 0.1 * t + 0.04 * (i % 2)), 0.034, (0.01, 0.027, 0.021)))
    for i in range(4):  # the short side of the parting
        locks.append(lock((part + 0.12, 0.7 - 0.13 * i), (1.02 + 0.13 * i, 1.12 + 0.03 * i), 0.0265, (0.004, 0.0115, 0.006)))
    for i in range(7):
        a = 1.2 + (2 * math.pi - 2.4) * (i + 0.5) / 7
        locks.append(lock((a - 0.3, 0.06), (a + 0.12, 0.95 + j(0.06)), 0.039, (0.007, 0.0165, 0.017)))
    return [sculpt(join(0.0055, base, *locks), 0.0029, _hair_paint, 'head', 0.7, 'hair', folds=1.0, share=0.34)]


# ---- the teacher with the whistle ----------------------------------------------------------------------------------

def derbies():
    """Brown laced leather shoes with a stitched toe."""
    s = Shoe(0.094, 0.96, 0.0465)
    x = lambda p: np.abs(p[:, 0] - 0.088)
    s.slab(0.0, 0.0145, 0.0015, wash(SOLE_BROWN, (lambda p: 0 * p[:, 0], SOLE_BROWN)), lambda p: -0.004 * fade(-np.abs(p[:, 1] + 0.012), -0.022, -0.012) * fade(-p[:, 2], -0.008, -0.002))
    s.slab(0.0135, 0.0245, 0.003, '#7d4d2c', lambda p: -0.0009 * np.abs(np.cos(p[:, 1] * 2 * math.pi / 0.012)) ** 6)
    seam = lambda p: -0.0014 * bump(p[:, 1] + 0.099 - 1.2 * x(p) ** 1.4, 0, 0.0018) - 0.0008 * bump(p[:, 1] + 0.093 - 1.2 * x(p) ** 1.4, 0, 0.0013) - 0.0014 * bump(p[:, 1], 0.03 + (0.06 - p[:, 2]) * 0.4, 0.0018)
    s.body(leather(LEATHER, LEATHER_DARK), seam, 'rubber')
    s.layer([lambda p: x(p) - 0.0335 - 0.08 * (p[:, 1] + 0.05), lambda p: 0.0085 - x(p), lambda p: p[:, 1] - 0.012, lambda p: -0.091 - p[:, 1], lambda p: 0.045 - p[:, 2]], -0.001, 0.003, '#8f5730', 'rubber', 0.5)
    s.tongue('#8f5730', 0.0185)
    s.laces((-0.056, -0.068, -0.08), '#4a2c18', 0.0205, 0.0036)
    s.bow('#4a2c18', -0.048)
    return s.done()


def whistle(form):
    y = float(front_of(form)(0, 0.51)[0]) - 0.02
    silver = wash('#cdd4dc', (lambda p: 0.5 * fade(p[:, 2], 0.505, 0.525), '#f6f9fc'), (lambda p: 0.4 * fade(-p[:, 2], -0.497, -0.485), '#8993a0'))
    shell = join(0.006, egg((0.004, y, 0.503), (0.0225, 0.0135, 0.0235), 2.6, 2.0), rope([(0.0, y, 0.5185, 0.0118), (-0.036, y, 0.5215, 0.0088)], 0, 0.95, (0, 1, 0)))
    shell = cut(0.0015, shell, egg((-0.004, y - 0.004, 0.5275), (0.0075, 0.0095, 0.0075), 5))
    shell = swell(shell, lambda p: -0.0012 * bump(np.hypot(p[:, 0] - 0.004, p[:, 2] - 0.503), 0.0145, 0.0016))
    ring = rope([(0.0105 * math.cos(a), y + 0.004, 0.539 + 0.0105 * math.sin(a), 0.0024) for a in np.linspace(0, 2 * math.pi, 14, endpoint=False)], 3, closed=True)
    clasp = egg((0, y + 0.006, 0.5535), (0.0062, 0.0055, 0.0085), 3)
    return [sculpt(shell, 0.0016, silver, 'spine', 0.8, 'metal'), sculpt(join(0, ring, clasp), 0.0013, '#aab3be', 'spine', 0.5, 'metal'), sculpt(egg((0.004, y - 0.0128, 0.503), (0.006, 0.0022, 0.006)), 0.0012, '#5b646f', 'spine', 0, 'metal')]


def teacher_1():
    """A light blue shirt with rolled-up sleeves, a whistle, dark blue trousers and brown leather shoes."""
    brown_hair()
    use_face(1.0)
    blue, light, shade = '#b9dcf3', '#dcf0fb', '#7fa9cb'
    arm = keep(0.006, rope([(*mid(SHOULDER, ELBOW, -0.2), 0.05), (*SHOULDER, 0.059), (*mid(SHOULDER, ELBOW, 0.5), 0.0625), (*ELBOW, 0.0605), (*mid(ELBOW, WRIST, 0.4), 0.059)]), lambda p: arm_way(p) - ARM_ELBOW * 1.12)
    rows = ((0.342, 0.142, 0.113), (0.354, 0.161, 0.129), (0.38, 0.168, 0.135), (0.44, 0.1615, 0.1295), (0.5, 0.1545, 0.125), (0.58, 0.144, 0.117), (0.64, 0.1305, 0.1045), (0.685, 0.098, 0.083), (0.71, 0.067, 0.061))
    shape, whole, body = shirt_form(rows, arm)
    wave = lambda p: -0.0042 * np.maximum(0, np.sin(arm_way(p) * 2 * math.pi / 0.033 + np.cos(round_arm(p)))) * fade(arm_way(p), 0.055, 0.085) * in_sleeve(p)
    shape = swell(shape, wave)
    bone = dressed(body, arm)
    a, b = ARM_ELBOW * 0.98, ARM_ELBOW * 1.27
    roll = rope([(*mid(SHOULDER, ELBOW, 0.95), 0.0645), (*mid(SHOULDER, ELBOW, 1.1), 0.0665), (*mid(ELBOW, WRIST, 0.5), 0.0635)], 2)
    roll = keep(0.006, cut(0.004, roll, rope([(*mid(SHOULDER, ELBOW, 1.12), 0.05), (*mid(ELBOW, WRIST, 0.9), 0.0535)], 0)), lambda p: a - arm_way(p), lambda p: arm_way(p) - b)
    roll = swell(roll, lambda p: -0.0028 * bump(arm_way(p), (a + b) / 2 + 0.004 * np.sin(2 * round_arm(p)), 0.0028) + 0.0018 * np.cos(5 * round_arm(p)) - 0.0012 * bump(arm_way(p), b - 0.006, 0.0016))
    paint = wash(blue, (lambda p: 0.5 * fade(p[:, 2], 0.55, 0.68), light), (lambda p: 0.35 * fade(-p[:, 2], -0.42, -0.35), shade))
    wear = lambda: [sculpt(shape, 0.0037, paint, bone), *both(sculpt(roll, 0.0031, wash(blue, (lambda p: 0.45 + 0 * p[:, 0], light)), 'armLowL', 0.9)), collar(whole, light, '#f3fafe'),
                    buttons(whole, [(0.0, z) for z in (0.375, 0.42, 0.468, 0.56, 0.605)], '#f4fafd', lift=0.0018)]
    top = {'Head': lambda: on_head(head(size=1.2, blush=0.35)), 'Neck': neck, 'Eyes': lambda: on_head(grown_eyes((0.0235, 0.0175), (0.0132, 0.0155))), 'Brows': lambda: on_head(brows(BROWN[2], 0.934, 0.0088)), 'Mouth': lambda: on_head(smile(0.045)),
           'Glasses': lambda: on_head(glasses('#7a3b28', '#b0674a', 0.0585, 0.0405, 4.6, 1.0)[0]), 'Lenses': lambda: on_head(glasses('#7a3b28', '#b0674a', 0.0585, 0.0405, 4.6, 1.0)[1]),
           'Hair': lambda: on_head(neat_hair())}
    return person('teacher-1-ver02', 'Teacher with a whistle, ver02', {**top, 'Chest': lambda: open_chest(body), 'Shirt': wear, 'Whistle': lambda: [cord(whole, 0.556, '#3b3f47', '#6a707c'), *whistle(whole)], 'Hands': lambda: hands(1.0),
                                                                       'Trousers': lambda: trousers('#38527a', '#22344f', 0.09, slim=1.0), 'Shoes': derbies}, DAD, _held((-1.25, -0.3, 0)), held=True)


# ---- the teacher with the chalk pouch --------------------------------------------------------------------------------

def half_up():
    """Hair to the shoulders; the upper half is combed back to a bow."""
    skins = long_hair(False, low=0.712, seed=6, part=0.85, fringe=0.98)
    back = on_scalp(math.pi, 1.12, 0.03)
    locks = []
    for k in (1, -1):
        for d, r in ((0.95, 0.019), (1.12, 0.021), (1.3, 0.018)):
            way = [(1.45, d + 0.05, 0.5), (1.9, d + 0.02, 0.95), (2.45, d + 0.0, 1.0), (2.95, 1.1 + 0.25 * (d - 1.12), 0.75)]
            pts = [(*on_scalp(a * k, q, 0.012 + 0.014 * min(1, (a - 1.45) / 0.5)), r * w) for a, q, w in way]
            locks.append(rope(pts, 6, 0.6, (0, 0, 1)))
    for x, low, r in ((0.0, 0.76, 0.024), (0.02, 0.785, 0.016), (-0.02, 0.78, 0.017)):  # what hangs from the bow
        locks.append(rope([(x * 0.3, back[1] - 0.004, back[2], r * 0.7), (x, back[1] + 0.013, back[2] - 0.045, r), (x * 1.6, back[1] + 0.008, back[2] - 0.09, r * 0.85), (x * 1.3 + 0.006, back[1] - 0.004, low, 0.001)], 6, 0.6, (1, 0, 0)))
    skins.append(sculpt(join(0.003, *locks), 0.0026, _hair_paint, 'head', 0.7, 'hair', folds=1.0, share=0.36))
    mint, pink = '#a9e4d6', '#f5a9c4'
    ribbon = bow((0, float(back[1]) + 0.021, float(back[2])), mint, '#6dbfae', 'head', 1.15, 0.05, False)
    p = ribbon[0].pts
    ribbon[0].color = np.where((p[:, :1] < 0), ribbon[0].color * (ink(pink) / ink(mint)), ribbon[0].color)
    ribbon[1].color = ribbon[1].color * (ink('#fff1a8') / ink(mint))
    return skins + ribbon




def loafers():
    s = Shoe(0.066, 0.93, 0.0465)
    x = lambda p: np.abs(p[:, 0] - 0.088)
    s.slab(0.0, 0.0125, 0.001, SOLE_BROWN, lambda p: -0.004 * fade(-np.abs(p[:, 1] + 0.012), -0.022, -0.012) * fade(-p[:, 2], -0.007, -0.002))
    s.slab(0.0115, 0.0205, 0.0025, '#7d4d2c')
    apron = lambda p: np.hypot(x(p) / 0.0325, np.maximum(0, -(p[:, 1] + 0.07)) / 0.05) - 1
    s.body(leather('#a8693b', LEATHER_DARK), lambda p: 0.0022 * bump(apron(p), 0.0, 0.055) * fade(-p[:, 1], 0.035, 0.05) * fade(p[:, 2], 0.035, 0.05), 'rubber')
    y = lambda p: p[:, 1] + 0.062 + 0.12 * x(p)
    s.layer([lambda p: np.abs(y(p)) - 0.0125, lambda p: np.where((np.abs(y(p)) < 0.0042) & (x(p) < 0.0165), 0.004, -0.004), lambda p: 0.026 - p[:, 2]], -0.001, 0.0032, '#8a5229', 'rubber', 0.5)
    return s.done()


def around(form, z):
    """Points around a shape; the height is a function of the angle."""
    out = []
    for a in np.linspace(0, 2 * math.pi, 30, endpoint=False):
        t, h = np.linspace(0.04, 0.36, 800), z(a)
        d = form(np.column_stack([math.sin(a) * t, -math.cos(a) * t, np.full(800, h)]))
        r = t[np.nonzero(d < 0)[0][-1]]
        out.append((math.sin(a) * r, -math.cos(a) * r, h))
    return out


def pouch(form, bone):
    """The red pouch: a window with chalks and a white V."""
    red, dark, pale = '#d9474f', '#a42b38', '#fff1ec'
    y0 = float(front_of(form)(0.118, 0.352)[0]) - 0.017
    m = spin(0, 0, 0.62)
    at = lambda x, y, z: tuple(np.array((0.118, y0, 0.348)) + m @ np.array((x, y, z)))
    local = lambda p: (p - np.array(at(0, 0, 0))) @ m
    box = egg(at(0, 0, 0), (0.053, 0.0245, 0.05), 5, 5, m)
    box = cut(0.002, box, egg(at(0, -0.026, 0.0145), (0.0375, 0.0105, 0.0165), 6, 6, m))
    flap = keep(0.003, skin_of(egg(at(0, 0, 0), (0.053, 0.0245, 0.05), 5, 5, m), -0.002, 0.0042), lambda p: 0.0335 - local(p)[:, 2] + 0.0 * p[:, 0])
    box = swell(box, lambda p: -0.0012 * bump(np.abs(local(p)[:, 0]), 0.0465, 0.0016))
    sticks = [(rope([(*at(-0.0262 + 0.0175 * i, -0.0165, -0.004), 0.0074), (*at(-0.0262 + 0.0175 * i, -0.0165, 0.0225 + 0.003 * (i % 2)), 0.0072)], 0), c) for i, c in enumerate(('#ffffff', '#fdf2c4', '#ffffff', '#ffd3e0'))]
    vee = keep(0.0015, skin_of(egg(at(0, 0, 0), (0.053, 0.0245, 0.05), 5, 5, m), -0.002, 0.0022), lambda p: np.abs(local(p)[:, 2] + 0.036 - 0.62 * np.abs(local(p)[:, 0])) - 0.0052, lambda p: local(p)[:, 1] + 0.012, lambda p: local(p)[:, 2] + 0.006)
    knob_ = egg(at(0, -0.0285, 0.0385), (0.0062, 0.0036, 0.0062), 2, 2, m)
    return [sculpt(box, 0.0024, wash(red, (lambda p: 0.35 * fade(p[:, 2], 0.33, 0.39), '#ef7672')), bone, 0.9), sculpt(flap, 0.0021, dark, bone, 0.6), *[sculpt(f, 0.0016, c, bone, 0.4) for f, c in sticks], sculpt(vee, 0.0017, pale, bone, 0.2), sculpt(knob_, 0.0013, '#ffd98a', bone, 0.4, 'metal')]


def card(form):
    """The name card in its pink frame."""
    y = float(front_of(form)(0, 0.5)[0]) - 0.0105
    tilt = spin(0.06)
    e = lambda x, dy, z, r, p=6: egg((x, y + dy, z), r, p, p, tilt)
    lines = [rope([(0.004, y - 0.0068, z, 0.0021), (x, y - 0.0068, z, 0.0021)], 0) for z, x in ((0.5055, 0.034), (0.4965, 0.036), (0.4875, 0.026))]
    head_ = [e(-0.021, -0.0072, 0.499, (0.0062, 0.0022, 0.0066), 2), e(-0.021, -0.007, 0.4885, (0.0098, 0.002, 0.0055), 3)]
    clip = [rope([(0, y + 0.003, 0.5305, 0.0055), (0, y - 0.001, 0.541, 0.0065), (0, y + 0.002, 0.551, 0.005)], 3, 0.7, (1, 0, 0))]
    return [sculpt(e(0, 0, 0.4975, (0.0515, 0.0052, 0.0345)), 0.0018, wash('#f29db0', (lambda p: 0.4 * fade(p[:, 2], 0.51, 0.53), '#ffc6d2')), 'spine', 0.8), sculpt(e(0, -0.0034, 0.4955, (0.0435, 0.0032, 0.0262)), 0.0016, '#fffdf9', 'spine', 0.2),
            sculpt(e(-0.021, -0.005, 0.4955, (0.0148, 0.0024, 0.0178)), 0.0014, '#9cc9e8', 'spine', 0), sculpt(head_[0], 0.0012, '#f3c19c', 'spine', 0), sculpt(head_[1], 0.0012, BROWN[0], 'spine', 0),
            sculpt(join(0, *lines), 0.0012, '#97a0ac', 'spine', 0), sculpt(clip[0], 0.0015, '#c3cad3', 'spine', 0.5, 'metal')]


def teacher_2():
    """A green cardigan over a cream blouse, a name card, a pouch of chalk, blue trousers and loafers."""
    brown_hair()
    use_face(0.25)
    green, light, deep, rib = '#93cba3', '#b9e2c2', '#5f9a78', '#7fbb92'
    cream, white, tan = '#fbf1dc', '#fffaf0', '#dcc8a0'
    thin = ((0.342, 0.14, 0.112), (0.354, 0.153, 0.122), (0.38, 0.157, 0.1255), (0.44, 0.1545, 0.1245), (0.5, 0.151, 0.1215), (0.58, 0.141, 0.1145), (0.64, 0.127, 0.1015), (0.685, 0.095, 0.08), (0.71, 0.065, 0.059))
    blouse, whole, plain = shirt_form(thin)
    under = lambda: [sculpt(blouse, 0.0039, wash(cream, (lambda p: 0.5 * fade(p[:, 2], 0.5, 0.66), white), (lambda p: 0.3 * fade(-p[:, 2], -0.42, -0.35), tan)), 'spine'), collar(whole, white, '#ffffff', outer), buttons(whole, [(0.0, z) for z in (0.375, 0.42, 0.562, 0.606)], '#e2cf9f', lift=0.0018)]
    rows = ((0.286, 0.184, 0.15), (0.34, 0.178, 0.1445), (0.42, 0.1655, 0.1335))
    arm = long_sleeve(ARM_WRIST - 0.03, 0.005)
    edge = lambda z: np.radians(19 + 8 * fade(z, 0.3, 0.45) + 9 * fade(z, 0.55, 0.69))
    wave = lambda p: 0.0038 * np.cos(6 * turned_round(p) + 0.8) * fade(-p[:, 2], -0.42, -0.31)
    coat, outer, inner, gap = open_coat(rows, arm, edge, wave, 0.286)
    bone = swinging(bag(rows, 0.0085), arm, 0.4, 0.38, 0.12)
    ribs_ = lambda p: 0.0011 * np.cos(p[:, 2] * 2 * math.pi / 0.0088)
    border = swell(keep(0.002, skin_of(outer, -0.0075, 0.0046), lambda p: -gap(p) - 0.0005, lambda p: gap(p) - 0.0185, lambda p: p[:, 1] + 0.0, lambda p: 0.2865 - p[:, 2], lambda p: 0.02 * (in_sleeve(p, 0.09) - 0.5)), ribs_)
    hem = swell(keep(0.002, skin_of(outer, -0.006, 0.004), lambda p: np.where(p[:, 1] < 0, -gap(p) + 0.018, -1.0), lambda p: p[:, 2] - 0.3235, lambda p: 0.2865 - p[:, 2]), lambda p: 0.0011 * np.cos(turned_round(p) * 92))
    pocket = swell(strip(outer, [(-0.128, 0.375), (-0.083, 0.372)], 0.0098, -0.003, 0.0046, 0), lambda p: 0.0009 * np.cos(p[:, 0] * 2 * math.pi / 0.0075))
    y = front_of(outer)
    line = lambda z: float(np.interp(z, (0.3, 0.45, 0.55, 0.69), (19, 27, 27, 36)))
    knobs = []
    for z in (0.335, 0.44, 0.49, 0.54):
        x = 0.0
        for t in np.linspace(0.02, 0.12, 200):  # in the middle of the ribbed edge
            q = np.array([(t, float(y(t, z)[0]), z)])
            if gap(q)[0] > 0.009:
                x = t
                break
        knobs.append(egg((x, float(y(x, z)[0]) - 0.0062, z), (0.0085, 0.0034, 0.0085)))
    dark = wash(rib, (lambda p: 0.5 * fade(-np.cos(p[:, 2] * 2 * math.pi / 0.0088), 0.0, 0.9), deep))
    dark2 = wash(rib, (lambda p: 0.5 * fade(-np.cos(turned_round(p) * 92), 0.0, 0.9), deep))
    knit = lambda: [sculpt(coat, 0.0036, wash(green, (lambda p: 0.45 * fade(p[:, 2], 0.5, 0.67), light), (lambda p: fade(-inner(p), -0.0035, -0.0005) * (1 - in_sleeve(p, 0.1)), deep)), bone, folds=0.8), sculpt(border, 0.0026, dark, bone, 0.6, share=0.5), sculpt(hem, 0.0026, dark2, bone, 0.8, share=0.5),
                    sculpt(pocket, 0.002, rib, bone, 0.5, share=0.5), sculpt(join(0, *knobs), 0.0014, wash('#d9c49a', (lambda p: 0.3 + 0 * p[:, 0], '#f6e8c6')), bone, 0.4, 'shiny'), *both(sculpt(cuff(0.0515, 0.62, 1.02, 30), 0.0026, ribbed(rib, deep, 30, round_arm), 'armLowL', 0.9, crisp=False, share=0.6))]
    z = lambda a: 0.392 - 0.017 * math.sin(a)
    belt = rope([(*q, 0.0128) for q in around(outer, z)], 3, 0.38, (0, 0, 1), True)
    follow = swinging(outer, None, 0.4, 0.38, 0.12)
    strap = lambda: [sculpt(belt, 0.0024, wash('#8a5a3a', (lambda p: 0.4 * fade(p[:, 2], 0.395, 0.41), '#b3805a')), follow, 0.7, 'rubber')]
    top = {'Head': lambda: on_head(head(size=1.12, blush=0.8)), 'Neck': neck, 'Eyes': lambda: on_head(grown_eyes((0.0255, 0.0232), (0.0168, 0.0208), 2)), 'Brows': lambda: on_head(brows(BROWN[0], 0.94, 0.005)), 'Mouth': lambda: on_head(smile(0.041, 0.789, 0.012)), 'Hair': lambda: on_head(half_up())}
    return person('teacher-2-ver02', 'Teacher with a chalk pouch, ver02', {**top, 'Chest': lambda: open_chest(plain), 'Blouse': under, 'Cardigan': knit, 'Card': lambda: [cord(whole, 0.553, '#dd6a7d', '#f5a3b0'), *card(whole)], 'Belt': strap, 'Pouch': lambda: pouch(outer, 'hips'), 'Hands': hands,
                                                                           'Trousers': lambda: trousers('#41608f', '#2b4267', 0.128, slim=0.9), 'Ankles': legs, 'Shoes': loafers}, MOM, _held((-1.25, -0.3, 0)), held=True)


MODELS = {'teacher-1-ver02': teacher_1, 'teacher-2-ver02': teacher_2}

def build(name):
    """One of them, for the batches of BlenderBud."""
    from soft import track
    track(f'{name}-ver02', 'characters')
    info = MODELS[f'{name}-ver02']().save()
    print('BUILT', info['name'], 'size', *info['size'], 'triangles', info['triangles'])


if __name__ == '__main__':
    build_all(MODELS)
