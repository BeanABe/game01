# Author: Vu Le Minh
"""Visitors of the school yard: ten school things that came alive, and the boss, an alarm clock in armour."""
import people
from carpentry import block
from creatures import *  # noqa: F403
from kit import _rings, box, can, hoop, prism

INK = '#2b2f45'
STEEL, STEEL_DARK, STEEL_LIGHT = '#aab2bc', '#838c98', '#c9d0d8'
GOLD, GOLD_DARK = '#e0ab3e', '#b98228'
CREAM = '#f6f0e2'


def small(clips):
    """Short legs make small steps."""
    return [(n, f, people._sized(m, 0.6)) for n, f, m in clips]


# ---- pencil ---------------------------------------------------------------------------------------------

HEX = [(math.cos(a) + (math.cos(b) - math.cos(a)) * i / 5, math.sin(a) + (math.sin(b) - math.sin(a)) * i / 5) for a, b in ((math.radians(q), math.radians(q + 60)) for q in range(0, 360, 60)) for i in range(5)]


def hexa(rows, color, bone='spine', outline=1.0):
    """A six-sided bar with a flat front: (z or a function of the distance from the middle, radius)."""
    rings = [[(r * x, r * y, z(math.hypot(x, y)) if callable(z) else z) for x, y in HEX] for z, r in rows]
    mid = lambda ring: (0, 0, sum(p[2] for p in ring) / len(ring))
    return Part(*_rings(rings, mid(rings[0]), mid(rings[-1])), color, bone, outline)


def pencil():
    R, tip, cone = 0.168, 0.045, 0.31
    rig = Rig(hip=0.2, leg_x=0.105, ankle=0.055, shoulder=(0.15, 0.475), arm=0.3, neck=0.6, top=1.0, eyes=(-0.14, 0.575))
    yellow, side, back = '#ffc740', '#f3ab35', '#e09a2c'

    def paint(x, y, z):
        d = round((math.degrees(math.atan2(y, x)) + 90) / 60) % 6
        return yellow if d == 0 else side if d in (1, 5) else back
    front = lambda x, z: -min(0.866 * R, (R - min(abs(x), R * 0.98)) * 1.732)
    k = lambda z: max(0.002, R * (z - tip) / cone)
    body = [hexa([(lambda u: tip + cone + 0.012 - (1 - u) * cone * 1.75, R), (0.5, R), (0.72, R)], paint)]
    body += [loft([(z, 0, 0, k(z) * 0.99, k(z) * 0.99) for z in (0.13, 0.2, 0.28)], '#f2cc9d', 'spine', seg=36), hexa([(0.27, R * 0.76), (tip + cone, R * 0.985)], '#f2cc9d', outline=0), loft([(tip, 0, 0, 0.004, 0.004), (tip + 0.012, 0, 0, 0.012, 0.012), (0.09, 0, 0, k(0.09), k(0.09)), (0.135, 0, 0, k(0.135) + 0.002, k(0.135) + 0.002)], '#45424c', 'spine', seg=24)]
    body += [can(0, 0, 0.7, 0.835, 0.178, 0.178, STEEL, 'spine', seg=40)] + [hoop((0, 0, z), 0.178, 0.0095, c, 'spine', seg=36, outline=0.7) for z, c in ((0.722, STEEL_LIGHT), (0.768, STEEL_DARK), (0.812, STEEL_LIGHT))]
    body += [can(0, 0, 0.82, 1.0, 0.163, 0.157, '#f08c92', 'spine', bevel=0.05, seg=36), tube([(-0.09, -0.137, 0.87, 0.008), (-0.09, -0.132, 0.94, 0.014)], '#f9b9bb', 'spine', 8, steps=2, outline=0)]
    face = eyes(front, 0.072, 0.578, 0.046, 0.05, '#4a2f1d', (0.021, 0.024), lid=(0.014, 0.5), look=(0.006, 0.0))
    face += frown(front, 0.022, 0.606, 0.135, 0.672, 0.0115, outline=0.2)
    face.append(line([(-0.075, 0.448, 0.005), (-0.03, 0.418, 0.0065), (0.03, 0.417, 0.0065), (0.085, 0.45, 0.005)], front, bone='spine'))
    face.append(patch((-0.115, 0.49), oval(0.022, 0.013), front, '#f7a06b', 'spine', 0.003))
    nose = [tube([(0.012, -0.12, 0.5, 0.046), (0.032, -0.2, 0.505, 0.037), (0.055, -0.27, 0.51, 0.022)], '#f2cc9d', 'spine', 16, steps=2), tube([(0.054, -0.266, 0.51, 0.0235), (0.075, -0.33, 0.514, 0.004)], '#45424c', 'spine', 14, steps=1)]
    arms, legs = limbs(rig, '#f3ab35', 0.034, 0.038, high=0.25)
    clips = each(lambda m: plus(m, spine=(0, -0.13, 0)), small(BIPED), ('idle', 'walk', 'hurt'))
    return {'Body': body, 'Face': face, 'Nose': nose, 'Arms': arms, 'Legs': legs}, one_body(rig), clips, None


# ---- eraser ---------------------------------------------------------------------------------------------

def eraser():
    rig = Rig(hip=0.19, leg_x=0.14, ankle=0.055, shoulder=(0.29, 0.52), arm=0.35, neck=0.6, top=1.0, eyes=(-0.17, 0.655))
    blue, front = '#3d78c4', wall(-0.166)
    body = [loft([(0.17, 0, 0, 0.255, 0.125), (0.185, 0, 0, 0.275, 0.145), (0.5, 0, 0, 0.28, 0.15), (0.94, 0, 0, 0.27, 0.142), (0.985, 0, 0, 0.245, 0.12), (1.0, 0, 0, 0.2, 0.08)], '#f5f4ef', 'spine', 7, 52), block(0, 0, 0.315, 0.82, (0.585, 0.33), (0.585, 0.33), blue, 'spine', bevel=0.012)]
    body += [decal([(-0.285, 0.775), (-0.285, 0.8), (0.285, 0.8), (0.285, 0.775)], front, '#5f97dc', 'spine', 0.002), tube([(-0.2, -0.13, 0.9, 0.005), (-0.19, -0.128, 0.955, 0.012), (-0.12, -0.12, 0.968, 0.008)], WHITE, 'spine', 8, steps=2, outline=0)]
    a, b = 0.245, 0.1
    mask = strip(curve(-a, a, lambda u: 0.664 + b * (1 - u ** 4) * (0.62 + 0.3 * abs(u))), curve(-a, a, lambda u: 0.664 - b * (1 - u ** 4) * (0.95 - 0.35 * (1 - abs(u)) ** 2)), front, '#33456a', 'spine', 0.004)
    face = [mask] + eyes(front, 0.105, 0.652, 0.062, 0.048, INK, (0.021, 0.024), lid=(0.012, 0.42), look=(0.012, 0.002), lift=0.007, rim=0.01)
    face += frown(front, 0.03, 0.668, 0.17, 0.722, 0.009, INK, lift=0.007)
    face += [line([(-0.09, 0.51, 0.005), (-0.03, 0.488, 0.0075), (0.05, 0.492, 0.0075), (0.13, 0.535, 0.005)], front, INK, 'spine'), fang(-0.045, 0.489, 0.024, 0.05, front, 'spine', 0.006, INK), fang(-0.045, 0.489, 0.0165, 0.036, front, 'spine', 0.009)]
    arms, legs = limbs(rig, '#4e5a70', 0.037, 0.043, ('open', 'fist'))
    return {'Body': body, 'Face': face, 'Arms': arms, 'Legs': legs}, one_body(rig), small(BIPED), None


# ---- notebook -------------------------------------------------------------------------------------------

def notebook():
    rig = Rig(hip=0.2, leg_x=0.13, ankle=0.055, shoulder=(0.3, 0.52), arm=0.34, neck=0.6, top=1.0, eyes=(-0.09, 0.78))
    blue, front = '#62b3e4', wall(-0.082)
    page = lambda x0, x1, z0, z1: [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
    body = [prism(page(-0.31, 0.32, 0.2, 0.94), -0.082, -0.05, blue, 'spine', 0.014), prism(page(-0.29, 0.305, 0.21, 0.925), -0.052, 0.0, CREAM, 'spine', 0.006)]
    for i, (turn, c) in enumerate(((0.035, '#efe6d2'), (0.07, CREAM), (0.11, '#3f82b5'))):
        body.append(prism(page(-0.3, 0.31, 0.205, 0.93), 0.0 + 0.022 * i, 0.021 + 0.022 * i + 0.012 * (i == 2), c, 'spine', 0.006).turn(0, turn, 0, about=(-0.31, 0, 0.2)))
    rings = []
    for i in range(8):
        z = 0.265 + 0.088 * i
        rings += [hoop((-0.315, -0.012, z), (0.052, 0.085), 0.0105, STEEL, 'spine', seg=18), patch((-0.262, z), oval(0.014, 0.012), front, '#2f5f86', 'spine', 0.003, 2, 12)]
    face = round_eyes(front, [(-0.115, 0.765, -0.18, -0.05), (0.13, 0.785, 0.35, 0.18)], 0.078, 0.3, out=0.3)
    top, low = lambda u: 0.605 + 0.05 * u * u, lambda u: 0.605 + 0.05 * u * u - 0.175 * (1 - max(0, -u) ** 2.6) * (1 - 0.12 * max(0, u))
    face += grin(front, -0.205, 0.312, top, low, '#234a6e', rim=0.011)
    at = lambda x: (x - 0.0535) / 0.2585
    for x in (-0.135, -0.055, 0.03, 0.115, 0.2, 0.28):
        face += [fang(x, top(at(x)) + 0.012, 0.042, 0.075, front, 'spine', 0.006, DARK), fang(x, top(at(x)) + 0.004, 0.034, 0.055, front, 'spine', 0.009)]
    for x in (-0.095, -0.015, 0.07, 0.155, 0.24):
        face += [fang(x, low(at(x)) - 0.011, 0.04, -0.072, front, 'spine', 0.006, DARK), fang(x, low(at(x)) - 0.004, 0.032, -0.052, front, 'spine', 0.009)]
    curl = [decal([(0.322, 0.385), (0.115, 0.198), (0.322, 0.198)], front, '#e9dfc8', 'spine', 0.003)]
    corner = Part([(0.112, -0.086, 0.196), (0.324, -0.086, 0.392), (0.175, -0.13, 0.345), (0.2, -0.092, 0.3)], [(0, 1, 2), (0, 3, 1), (1, 3, 2), (2, 3, 0)], WHITE, 'spine', 0.8)
    arms, legs = limbs(rig, CREAM, 0.032, 0.036, 'open')
    clips = each(lambda m: raised(m, 1.5, 0.35), small(BIPED), ('idle', 'walk', 'hurt'))
    clips = each(lambda m: plus(m, spine=lambda t: (0, -0.08 + 0.06 * math.sin(TAU * t), 0)), clips, ('idle', 'walk'))
    return {'Book': body, 'Rings': rings, 'Face': face, 'Corner': curl + [corner], 'Arms': arms, 'Legs': legs}, one_body(rig), clips, None


# ---- chalkboard ------------------------------------------------------------------------------------------

def chalkboard():
    rig = Rig(hip=0.22, leg_x=0.2, ankle=0.08, shoulder=(0.5, 0.56), arm=0.4, neck=0.6, top=1.0, eyes=(-0.03, 0.695))
    wood, dark, chalk = '#bf8950', '#8a5a33', '#f0f4ea'
    front = wall(-0.026)
    body = [box((0, 0.005, 0.61), (0.86, 0.06, 0.68), '#2f6b4d', 'spine', 0.004), box((0, 0.045, 0.61), (0.9, 0.03, 0.72), dark, 'spine')]
    body += [box((0.445 * k, 0, 0.61), (0.075, 0.11, 0.79), wood, 'spine') for k in (1, -1)] + [box((0, 0, 0.97), (0.82, 0.105, 0.072), wood, 'spine'), box((0, -0.045, 0.245), (1.0, 0.2, 0.06), wood, 'spine')]
    body += [decal(p, front, '#3c7c5b', 'spine', 0.0015) for p in ([(-0.38, 0.62), (-0.12, 0.92), (-0.02, 0.92), (-0.38, 0.5)], [(0.05, 0.31), (0.38, 0.66), (0.38, 0.54), (0.16, 0.31)])]
    body += [line(p, wall(-0.056), dark, 'spine', 0.0, outline=0) for p in ([(-0.445, 0.35, 0.002), (-0.45, 0.55, 0.004), (-0.44, 0.72, 0.002)], [(0.45, 0.6, 0.002), (0.44, 0.75, 0.004), (0.45, 0.9, 0.002)])]
    body += [line([(-0.25, 0.975, 0.002), (0.0, 0.968, 0.004), (0.22, 0.976, 0.002)], wall(-0.053), dark, 'spine', 0.0), line([(-0.3, 0.25, 0.002), (0.05, 0.24, 0.004), (0.3, 0.247, 0.002)], wall(-0.146), dark, 'spine', 0.0)]
    body += [tube([(-0.29, -0.11, 0.292, 0.018), (-0.17, -0.115, 0.292, 0.018)], WHITE, 'spine', 12, steps=1, round_ends=False), box((0.24, -0.1, 0.302), (0.13, 0.06, 0.055), '#c5ab8c', 'spine'), box((0.24, -0.1, 0.282), (0.132, 0.062, 0.02), '#7d6a5a', 'spine', 0.004)]
    flat_ = lambda parts, k=0.3: [p.bend(lambda x, y, z: (x, -0.027 + (y + 0.027) * k, z)) for p in parts]
    look = []
    for k in (1, -1):
        ring = [(0.17 * k + 0.082 * math.cos(TAU * i / 26), 0.69 + 0.088 * math.sin(TAU * i / 26), 0.0095) for i in range(26)]
        look += flat_([line(ring, front, chalk, 'eyes', closed=True)])
        look.append(patch((0.155 * k, 0.682), oval(0.03, 0.04), front, chalk, 'eyes', 0.003))
    face = []
    for k in (1, -1):
        for d, w in ((0.0, 0.013), (0.022, 0.012), (0.042, 0.007)):
            face += flat_([line([(0.055 * k, 0.742 + d * 0.5, w * 0.6), (0.16 * k, 0.79 + d, w), (0.285 * k, 0.848 + d * 1.1, w * 0.7)], front, chalk, 'spine')], 0.4)
        face += flat_([line([(0.022 * k, 0.72, 0.003), (0.032 * k, 0.76, 0.005)], front, chalk, 'spine')] + [line([((0.27 + d) * k, 0.525, 0.003), ((0.3 + d) * k, 0.562, 0.005)], front, chalk, 'spine') for d in (0, 0.03, 0.06)])
    face += flat_(moustache(front, 0, 0.51, 0.215, 0.085, chalk, outline=0, lift=0.002), 0.35)
    face += flat_([line([(0.05 * k, 0.51, 0.002), (0.1 * k, 0.522, 0.0035), (0.15 * k, 0.495, 0.002)], front, '#b9cfc0', 'spine', 0.022) for k in (1, -1)], 0.8)
    limb = '#ad7a48'
    arms = rig.arms(limb, ((-0.02, 0.06), (0.25, 0.062), (0.5, 0.054), (0.75, 0.064), (0.98, 0.066)))
    legs = rig.leg_tubes(limb, 0.19, 0.08, 0.066, 0.072)
    for k, s in SIDES:
        arms += fist(rig, k, s, 0.076, limb, 1.1)
        for t0, t1, y in ((0.05, 0.3, -0.058), (0.25, 0.42, -0.055), (0.62, 0.85, -0.062)):
            a, b = rig.along(k, t0, (0.012, y, 0.012)), rig.along(k, t1, (-0.008, y, -0.008))
            arms.append(tube([(*a, 0.002), (*[(p + q) / 2 + 0.006 for p, q in zip(a, b)], 0.0045), (*b, 0.002)], dark, rig.arm_bone(k, s), 6, steps=2, outline=0))
        x = 0.2 * k
        legs += [blob((x, -0.025, 0.045), (0.088, 0.105, 0.062), limb, f'foot{s}', 2.4, 24, 12).bend(on_floor)]
        legs += [tube([(x + d, -0.068, 0.2, 0.002), (x + d * 1.2, -0.071, 0.15, 0.0045), (x + d, -0.076, 0.1, 0.002)], dark, rig.leg_bone(s), 6, steps=2, outline=0) for d in (-0.025, 0.02)]
        legs += [tube([(x + d, -0.127, 0.05, 0.0035), (x + d, -0.132, 0.024, 0.0035)], dark, f'foot{s}', 6, steps=1, outline=0) for d in (-0.028, 0.028)]
    return {'Board': body, 'Eyes': look, 'Face': face, 'Arms': arms, 'Legs': legs}, one_body(rig), small(WADDLE), None


# ---- school bag --------------------------------------------------------------------------------------------

def schoolbag():
    rig = Rig(hip=0.22, leg_x=0.125, ankle=0.07, shoulder=(0.275, 0.51), arm=0.36, neck=0.6, top=1.0, eyes=(-0.21, 0.7))
    red, dark, line_ = '#dc3f3a', '#c23431', '#9c2628'
    front, low = wall(-0.212), wall(-0.176)
    body = [loft([(0.21, 0, 0, 0.255, 0.145), (0.225, 0, 0, 0.28, 0.17), (0.5, 0, 0, 0.29, 0.175), (0.84, 0, 0, 0.285, 0.17), (0.87, 0, 0, 0.26, 0.15)], dark, 'spine', 7, 56)]
    body.append(loft([(0.505, 0, -0.005, 0.28, 0.193), (0.515, 0, -0.005, 0.303, 0.207), (0.8, 0, -0.005, 0.303, 0.207), (0.86, 0, 0, 0.297, 0.195), (0.9, 0, 0.005, 0.27, 0.165), (0.915, 0, 0.01, 0.2, 0.1)], red, 'spine', 7, 56))
    body += [line([(-0.235, 0.485, 0.003), (-0.235, 0.3, 0.003), (-0.22, 0.27, 0.003), (0.22, 0.27, 0.003), (0.235, 0.3, 0.003), (0.235, 0.485, 0.003)], low, line_, 'spine', 0.001, steps=2)]
    body += [line([(-0.262, 0.79, 0.0028), (-0.262, 0.57, 0.0028), (-0.24, 0.548, 0.0028), (0.24, 0.548, 0.0028), (0.262, 0.57, 0.0028), (0.262, 0.79, 0.0028)], front, line_, 'spine', 0.001, steps=2)]
    body += [tube([(-0.2, -0.188, 0.845, 0.006), (-0.1, -0.19, 0.862, 0.014), (0.03, -0.19, 0.862, 0.006)], '#f5908a', 'spine', 8, steps=2, outline=0)]
    metal = [dab((0, -0.215, 0.545), (0, -1, 0), (0.052, 0.05, 0.03), GOLD_DARK, 'spine', outline=1, p=2.8), dab((0, -0.24, 0.545), (0, -1, 0), (0.035, 0.035, 0.022), GOLD, 'spine', outline=0.8), dab((-0.011, -0.26, 0.557), (0, -1, 0), (0.009, 0.009, 0.004), '#fbe6a8', 'spine')]
    metal += [dab((0.205 * k, -0.176, 0.262), (0, -1, 0), (0.018, 0.018, 0.012), GOLD, 'spine', outline=0.7) for k in (1, -1)]
    face = eyes(front, 0.112, 0.7, 0.056, 0.05, '#43261d', (0.023, 0.026), lid=(0.004, 0.05), look=(-0.012, -0.012))
    face += [line([(0.062, 0.765, 0.006), (0.115, 0.782, 0.0085), (0.17, 0.808, 0.004)], front, DARK), line([(-0.165, 0.785, 0.004), (-0.12, 0.822, 0.0085), (-0.06, 0.8, 0.006)], front, DARK)]
    face.append(line([(-0.075, 0.42, 0.0045), (-0.02, 0.4, 0.007), (0.05, 0.408, 0.007), (0.11, 0.452, 0.0045)], low, DARK, 'spine'))
    face.append(line([(0.095, 0.462, 0.0035), (0.122, 0.446, 0.0035)], low, DARK, 'spine'))
    straps = [tube([(0.05, 0.0, 0.9, 0.018), (0.07, 0.0, 0.965, 0.018), (0.0, 0.0, 0.995, 0.018), (-0.07, 0.0, 0.965, 0.018), (-0.05, 0.0, 0.9, 0.018)], dark, 'spine', 12, side=(0, 1, 0))]
    for k in (1, -1):
        way = [(0.13, 0.13, 0.87), (0.17, 0.24, 0.94), (0.2, 0.36, 0.86), (0.21, 0.4, 0.66), (0.2, 0.34, 0.45), (0.17, 0.2, 0.3), (0.15, 0.13, 0.26)]
        straps.append(tube([(x * k, y, z, 0.042) for x, y, z in way], red, 'straps', 14, 0.3, steps=5))
        straps.append(tube([(x * k, y - 0.012 * (y > 0.2), z - 0.012 * (z > 0.8), 0.03) for x, y, z in way[1:4]], '#d9b48f', 'straps', 12, 0.3, steps=5, outline=0))
        straps += [box((0.2 * k, 0.33, 0.44), (0.1, 0.03, 0.05), STEEL, 'straps', 0.008).turn(0.5, 0, 0, about=(0.2 * k, 0.33, 0.44))]
        straps += [box((0.298 * k, 0.0, 0.62), (0.025, 0.14, 0.03), dark, 'spine', 0.006), hoop((0.315 * k, 0.02, 0.575), (0.014, 0.04), 0.007, STEEL, 'spine', 'x', seg=14)]
    skin_ = '#ee8584'
    arms, legs = limbs(rig, skin_, 0.036, 0.042, foot=WHITE, shoe=(0.066, 0.108, 0.062), high=0.26)
    for k, s in SIDES:
        x = 0.125 * k
        legs += [can(x, 0, 0.06, 0.135, 0.052, 0.05, WHITE, f'legLow{s}', seg=18), tube([(x - 0.055, -0.045, 0.078, 0.012), (x, -0.075, 0.1, 0.012), (x + 0.055, -0.045, 0.078, 0.012)], '#dfe3ea', f'foot{s}', 8, 0.6, side=(0, 0, 1), steps=3, outline=0.7), blob((x, -0.03, 0.012), (0.069, 0.112, 0.014), '#c9ced8', f'foot{s}', 2.4, 22, 8, 0.6).bend(on_floor)]
    bones = one_body(rig, straps=('spine', (0, 0.14, 0.88), (0, 0.38, 0.66)))
    flap = lambda m: plus(m, straps=lambda t: (0.07 * math.sin(2 * TAU * t), 0, 0.04 * math.sin(TAU * t)))
    clips = swapped(small(BIPED), idle=aim(people.idle, (-0.1, -0.12, -0.5), (0.1, -0.12, -0.5)))
    return {'Bag': body, 'Metal': metal, 'Face': face, 'Straps': straps, 'Arms': arms, 'Legs': legs}, bones, each(flap, clips), None


# ---- paper plane --------------------------------------------------------------------------------------------

def paperplane():
    rig = Rig(hip=0.45, leg_x=0.07, neck=0.6, top=1.0, eyes=(-0.05, 0.545))
    paper, shade, fold, ink = '#f9f7f0', '#dbe1e8', '#c3ccd6', '#465067'
    slant, tilt = 0.24, 0.3

    def set_(parts):
        return [p.turn(-tilt, 0, 0, about=(0, 0, 0.5)) for p in parts]
    front = lambda x, z: -0.012 - abs(x) * math.tan(slant)
    body = []
    for k in (1, -1):
        wing = [(0.0, 1.02), (0.0, 0.25), (0.49, 0.33)]
        body.append(prism([(x * k, z) for x, z in wing][::k], -0.008, 0.008, paper, 'hips', 0.002).turn(0, 0, -slant * k))
        body += [decal([(0.002 * k, 0.99), (0.002 * k, 0.257), (0.1 * k, 0.272)][::k], front, shade, 'hips', 0.003, 6), line([(0.1 * k, 0.272, 0.0035), (0.052 * k, 0.62, 0.0035), (0.003 * k, 0.985, 0.002)], front, ink, 'hips', 0.0, steps=2)]
        body.append(prism([(0.0, 1.0), (0.0, 0.24), (0.27, 0.12)], -0.007, 0.007, (shade, fold)[k > 0], 'hips', 0.002).turn(0, 0, math.pi / 2 - 0.09 * k))
        body.append(line([(0.3 * k, 0.312, 0.002), (0.27 * k, 0.42, 0.003), (0.262 * k, 0.5, 0.0015)], front, fold, 'hips', 0.001))
    face = []
    for k in (1, -1):
        face += [patch((0.155 * k, 0.535), oval(0.021, 0.034), front, ink, 'eyes', 0.006, 3, 20), patch((0.155 * k + 0.006, 0.549), oval(0.0065, 0.008), front, WHITE, 'eyes', 0.009, 2, 10)]
        face += [line([((0.24 + d) * k, 0.448, 0.0025), ((0.255 + d) * k, 0.475, 0.004)], front, '#e79a94', 'hips', 0.004) for d in (-0.03, 0, 0.03)]
    face += frown(front, 0.1, 0.572, 0.215, 0.618, 0.0085, ink, lift=0.006, bone='hips')
    face.append(line([(-0.06, 0.432, 0.004), (-0.025, 0.408, 0.0065), (0.03, 0.408, 0.0065), (0.075, 0.44, 0.004)], front, ink, 'hips', 0.006))
    legs = []
    for k, s in SIDES:
        x = 0.07 * k
        legs.append(tube([(x, 0.1, 0.36, 0.03), (x, 0.07, 0.24, 0.028), (x, 0.09, 0.12, 0.024), (x, 0.03, 0.055, 0.024)], paper, f'legUp{s}', 12, steps=4))
        legs.append(blob((x, 0.015, 0.045), (0.032, 0.055, 0.028), paper, f'legUp{s}', seg=16, rows=10))
    bones = {'root': (None, (0, 0, 0), (0, 0, 0.1)), 'hips': ('root', (0, 0, 0.45), (0, 0, 0.6)), 'eyes': ('hips', (0, -0.05, 0.545), (0, -0.05, 0.6)), **{f'legUp{s}': ('hips', (0.07 * k, 0.1, 0.33), (0.07 * k, 0.06, 0.1)) for k, s in SIDES}}
    kick = lambda m, much=0.35, roll=0.2: plus(m, hips=lambda t: (0, roll + 0.1 * math.sin(TAU * t), 0.06 * math.sin(TAU * t)), legUpL=lambda t: (much * math.sin(TAU * t), 0, 0), legUpR=lambda t: (-much * math.sin(TAU * t), 0, 0))
    clips = [('idle', 75, kick(hover(0.08, 0.05), 0.2)), ('walk', 40, kick(hover(0.1, 0.06, 0.3), 0.45, 0.15)), ('attack', 30, kick(swoop(0.08), 0.3, 0)), ('hurt', 24, kick(reel(0.08), 0.5, 0))]
    return {'Plane': set_(body), 'Face': set_(face), 'Legs': legs}, bones, clips, None


# ---- glue stick -----------------------------------------------------------------------------------------------

def gluestick():
    rig = Rig(hip=0.17, leg_x=0.09, ankle=0.055, shoulder=(0.145, 0.475), arm=0.34, neck=0.6, top=1.0, eyes=(-0.15, 0.635))
    purple, violet, lilac, blue, glue = '#9565bf', '#7a4ea6', '#b48ad8', '#57a9de', '#f3f3ee'
    R = 0.152
    front = lambda x, z: -math.sqrt(max(1e-4, R * R - x * x))
    body = [can(0, 0, 0.33, 0.8, R, R, blue, 'spine', seg=44), can(0, 0, 0.17, 0.36, 0.163, 0.163, purple, 'spine', seg=44), can(0, 0, 0.785, 0.985, 0.163, 0.159, purple, 'spine', bevel=0.02, seg=44)]
    body += [hoop((0, 0, 0.98), 0.137, 0.012, violet, 'spine', seg=32, outline=0.6), can(0, 0, 0.97, 0.984, 0.13, 0.13, lilac, 'spine', bevel=0.003, seg=32, outline=0)]
    for i in range(18):
        a = TAU * i / 18
        body.append(tube([(0.163 * math.cos(a), 0.163 * math.sin(a), z, 0.005) for z in (0.195, 0.335)], violet, 'spine', 6, steps=1, outline=0))
    n = 80
    angles = [math.radians(-78 + 156 * i / n) for i in range(n + 1)]
    top = [(R * math.sin(a), 0.725 - 0.035 * fade(math.sin(5 * a + 2.2), -0.2, 0.9) - 0.02 * (a < -0.7)) for a in angles]
    low = [(R * math.sin(a), 0.43 + 0.055 * fade(math.sin(3.2 * a + 4.0), -0.3, 0.8)) for a in angles]
    body += [strip(top, low, front, '#fbf8ee', 'spine', 0.003, 5), patch((0.035, 0.43), oval(0.013, 0.013), front, blue, 'spine', 0.005, 2, 14)]
    body += [tube([(-0.105, -0.127, 0.83, 0.005), (-0.103, -0.126, 0.9, 0.011), (-0.1, -0.124, 0.945, 0.006)], lilac, 'spine', 8, steps=2, outline=0)]
    ooze = [blob((0.075, -0.05, 0.995), (0.11, 0.09, 0.034), glue, 'spine', 2.2, 26, 10), tube([(0.1, -0.09, 1.0, 0.035), (0.148, -0.118, 0.975, 0.036), (0.155, -0.125, 0.9, 0.027), (0.155, -0.124, 0.835, 0.03)], glue, 'spine', 14, steps=4), tube([(0.05, -0.12, 1.0, 0.026), (0.062, -0.168, 0.965, 0.024), (0.063, -0.17, 0.915, 0.023)], glue, 'spine', 12, steps=4), tube([(0.12, -0.06, 1.0, 0.03), (0.178, -0.05, 0.95, 0.027), (0.18, -0.05, 0.9, 0.024)], glue, 'spine', 12, steps=4)]
    ooze += [dab((0.05, -0.1, 1.02), (0, -0.7, 1), (0.03, 0.013, 0.004), WHITE, 'spine')]
    face = round_eyes(front, [(-0.062, 0.63, -0.25, 0.1), (0.066, 0.618, 0.25, -0.25, 0.86)], 0.056, 0.26)
    wave = [(-0.095 + 0.19 * i / 28, 0.522 + 0.011 * math.sin(i / 28 * 5 * math.pi) + 0.022 * abs(2 * i / 28 - 1) ** 2, 0.0055) for i in range(29)]
    face.append(line(wave, front, INK, 'spine', 0.004, steps=1))
    for x in (-0.05, 0.062):
        face += [fang(x, 0.527, 0.02, 0.043, front, 'spine', 0.006, INK), fang(x, 0.527, 0.013, 0.03, front, 'spine', 0.009)]
    drop_front = lambda x, z: -0.03 - math.sqrt(max(1e-4, 1 - ((x - 0.31) / 0.05) ** 2 - ((z - 0.6) / 0.055) ** 2)) * 0.045
    drop = [loft([(0.545, 0.31, -0.03, 0.02, 0.018), (0.56, 0.31, -0.03, 0.04, 0.036), (0.6, 0.31, -0.03, 0.05, 0.045), (0.64, 0.31, -0.03, 0.036, 0.032), (0.69, 0.312, -0.03, 0.014, 0.013), (0.735, 0.316, -0.03, 0.002, 0.002)], '#e6eef2', 'drop', seg=22)]
    drop += [line([(0.31 + 0.019 * k + d, 0.603 + (0.006 if d == 0 else 0), 0.003) for d in (-0.009, 0, 0.009)], drop_front, INK, 'drop', 0.003, steps=2) for k in (1, -1)] + [line([(0.297, 0.585, 0.0025), (0.31, 0.578, 0.003), (0.323, 0.585, 0.0025)], drop_front, INK, 'drop', 0.003, steps=2)]
    arms, legs = limbs(rig, '#4b4b5f', 0.034, 0.038, ('open', 'fist'))
    bones = one_body(rig, drop=('spine', (0.31, -0.03, 0.55), (0.31, -0.03, 0.7)))

    def floats(base):
        def pose(t):
            out = base(t)
            out['drop'] = {'move': (0, 0, 0.03 * math.sin(TAU * t)), 'turn': (0, 0.15 * math.sin(TAU * t + 1), 0)}
            return out
        return pose
    clips = each(floats, small(BIPED))
    clips = each(lambda m: plus(m, spine=(0, 0.1, 0)), clips, ('idle', 'walk', 'hurt'))
    return {'Stick': body, 'Glue': ooze, 'Face': face, 'Drop': drop, 'Arms': arms, 'Legs': legs}, bones, clips, None


# ---- scissors ---------------------------------------------------------------------------------------------------

def scissors():
    rig = Rig(hip=0.42, leg_x=0.13, ankle=0.06, shoulder=(0.075, 0.475), arm=0.33, neck=0.6, top=1.0, eyes=(-0.075, 0.63), bladeL=('spine', (0, 0, 0.55), (0.1, 0, 0.9)), bladeR=('spine', (0, 0, 0.55), (-0.1, 0, 0.9)))
    blue, deep, sky = '#4596da', '#2f74b5', '#8cc4f0'
    blade = [(-0.172, 0.93), (-0.168, 0.76), (-0.118, 0.6), (-0.02, 0.47), (0.085, 0.36), (0.145, 0.42), (0.06, 0.58), (-0.012, 0.7), (-0.1, 0.985), (-0.14, 1.0)]
    metal = []
    for k, s, y, c in ((1, 'R', -0.03, STEEL), (-1, 'L', 0.004, '#9aa3ae')):
        flip = lambda pts: [(x * k, z) for x, z in pts][::k]
        metal.append(prism(flip(blade), y - 0.014, y + 0.014, c, f'blade{s}', 0.008))
        metal += [decal(flip([(-0.112, 0.955), (-0.02, 0.705), (0.0, 0.69), (-0.1, 0.978)][::-1]), wall(y - 0.014), STEEL_LIGHT, f'blade{s}', 0.002), decal(flip([(-0.155, 0.86), (-0.11, 0.8), (-0.1, 0.77), (-0.158, 0.82)]), wall(y - 0.014), STEEL_LIGHT, f'blade{s}', 0.002)]
        metal.append(dab((0.092 * -k, -0.052, 0.625), (0, -1, 0), (0.078, 0.078, 0.022), c, 'spine', outline=1, seg=30, p=2.3))
    metal.append(dab((0, -0.05, 0.545), (0, -1, 0), (0.085, 0.105, 0.02), STEEL, 'spine', seg=28, p=2.6, outline=0.8))
    front = wall(-0.074)
    face = eyes(front, 0.09, 0.625, 0.05, 0.047, INK, (0.02, 0.024), lid=(0.012, 0.5), look=(0.008, -0.004), rim=0.009)
    face += frown(front, 0.02, 0.645, 0.145, 0.712, 0.0095, INK, lift=0.006)
    face += grin(front, -0.05, 0.05, lambda u: 0.55 + 0.008 * u * u, lambda u: 0.55 - 0.072 * (1 - abs(u) ** 2.4) ** 0.6, '#5b2a33', ('#ee7f7a', 0.022), rim=0.008)
    face += [decal([(-0.036, 0.548), (-0.036, 0.538), (0.0, 0.528), (0.036, 0.538), (0.036, 0.548)][::1], front, WHITE, 'spine', 0.007, 2)]
    legs = []
    for k, s in SIDES:
        loop = [hoop((0, 0, 0), (0.092, 0.137), 0.037, blue, f'legUp{s}', 'y', 0.9, seg=32), hoop((0, -0.029, 0), (0.101, 0.147), 0.007, sky, f'legUp{s}', 'y', seg=32, outline=0)]
        loop += [prism([(-0.045 * k, 0.14), (0.055 * k, 0.12), (0.035 * k, 0.3), (-0.05 * k, 0.29)][::k], -0.035, 0.035, blue, f'legUp{s}', 0.02)]
        for p in loop:
            p.turn(0, 0.3 * -k).move(0.205 * k, 0, 0.225)
        legs += loop
        legs += [tube([(0.215 * k, 0, 0.075, 0.03), (0.225 * k, -0.012, 0.035, 0.02), (0.222 * k, -0.02, 0.008, 0.007)], '#474b5c', f'legUp{s}', 12, steps=2)]
    arms, _ = limbs(rig, '#474b5c', 0.029, hands='fist', start=0.05)
    snip = lambda f: lambda m: plus(m, bladeL=lambda t: (0, f(t), 0), bladeR=lambda t: (0, -f(t), 0))
    strut = lambda m: raised(m, 0.75, -0.5)
    clips = small(WADDLE)
    clips = each(strut, clips, ('idle', 'walk'))
    clips = [(n, f, snip({'idle': lambda t: 0.03 * math.sin(TAU * t), 'walk': lambda t: -0.14 * abs(math.sin(TAU * t)), 'attack': lambda t: 0.22 * pulse(t, 0, 0.3, 0.38, 0.5) - 0.24 * pulse(t, 0.4, 0.5, 0.65, 1), 'hurt': lambda t: 0.15 * math.sin(5 * math.pi * t) * (1 - t)}[n])(m)) for n, f, m in clips]
    return {'Blades': metal, 'Face': face, 'Handles': legs, 'Arms': arms}, one_body(rig), clips, None


# ---- set square ----------------------------------------------------------------------------------------------------

def setsquare():
    rig = Rig(hip=0.2, leg_x=0.1, ankle=0.055, shoulder=(0.2, 0.45), arm=0.33, neck=0.6, top=1.0, eyes=(-0.05, 0.505))
    rig.shift = {1: (0.12, 0.05), -1: (0.03, 0.0)}
    amber, pale, dark = '#f5c95c', '#fbe08e', '#b27a24'
    y0 = -0.034
    front = wall(y0)
    a, b, c = (-0.385, 0.165), (0.315, 0.165), (0.305, 1.0)
    inner = [(-0.115, 0.29), (0.19, 0.29), (0.186, 0.655)]

    def frame():
        """A triangle with a hole, as three bars that share their corners."""
        out, inn = [a, b, c], inner
        n, verts = 3, []
        for ring, y in ((out, y0), (out, -y0), (inn, y0), (inn, -y0)):
            verts += [(x, y, z) for x, z in ring]
        faces = []
        for i in range(n):
            j = (i + 1) % n
            faces += [(i, j, 6 + j, 6 + i), (3 + j, 3 + i, 9 + i, 9 + j), (3 + i, 3 + j, j, i), (6 + i, 6 + j, 9 + j, 9 + i)]
        flat_, cs = [], []
        for f in faces:  # corners of their own keep the sides flat
            m = len(flat_)
            flat_ += [verts[i] for i in f]
            cs.append((m, m + 1, m + 2, m + 3))
        colors = [amber, amber, '#dba23c', '#c98f30'] * 3
        shell = Part(flat_, cs, amber, 'spine', 0.0)
        shell.colors = colors
        core = Part(verts, faces, amber, 'spine')
        core.verts = core.verts * (1, 0.96, 1)
        return [shell, core]
    body = frame()
    body.append(prism(inner, -0.012, 0.012, '#fffbe9', 'spine', 0.002, outline=0))
    body += [decal(p, front, pale, 'spine', 0.002) for p in ([(-0.02, 0.17), (0.05, 0.17), (0.155, 0.28), (0.085, 0.28)], [(0.09, 0.17), (0.115, 0.17), (0.225, 0.285), (0.2, 0.285)], [(0.2, 0.72), (0.29, 0.83), (0.29, 0.9), (0.2, 0.79)])]
    d = Vector((c[0] - a[0], 0, c[1] - a[1]))
    long_, d = d.length, d.normalized()
    n_ = Vector((d.z, 0, -d.x))
    for i in range(2, 33):
        p = Vector((a[0], 0, a[1])) + d * (long_ * i / 34.5) + n_ * 0.012
        q = p + n_ * (0.055 if i % 5 == 0 else 0.03)
        body.append(line([(p.x, p.z, 0.0026), (q.x, q.z, 0.0026)], front, dark, 'spine', 0.0005, steps=1, seg=6))
    face = eyes(front, 0.135, 0.505, 0.06, 0.05, '#4a2f1d', (0.023, 0.027), lid=(0.01, 0.22), look=(-0.006, -0.006))
    for p in face:
        p.move(0.035, 0, 0)
    face += frown(front, 0.03, 0.548, 0.17, 0.592, 0.0085, '#4a2f1d', bone='spine')
    face[-1].move(0.035, 0, 0), face[-2].move(0.035, 0, 0)
    face.append(line([(0.0, 0.385, 0.004), (0.04, 0.365, 0.006), (0.085, 0.375, 0.006), (0.12, 0.41, 0.004)], front, '#4a2f1d', 'spine', 0.004))
    face += [patch((x, 0.432), oval(0.03, 0.017), front, '#f29d78', 'spine', 0.003) for x in (-0.135, 0.235)]
    arms, legs = limbs(rig, '#e9b04a', 0.032, 0.036, high=0.15)
    x, y, z = rig.along(-1, 1.05)
    pen = [can(x, y, z - 0.13, z + 0.15, 0.033, 0.033, '#f6f3ee', 'gripR', seg=20), can(x, y, z - 0.17, z - 0.12, 0.034, 0.034, '#c93b39', 'gripR', seg=20), can(x, y, z + 0.14, z + 0.2, 0.036, 0.03, '#e04a45', 'gripR', seg=20), can(x, y, z + 0.195, z + 0.265, 0.021, 0.012, '#c93b39', 'gripR', bevel=0.006, seg=16)]
    pen.append(dab((x - 0.006, y - 0.033, z + 0.1), (0, -1, 0), (0.014, 0.04, 0.004), '#e4534e', 'gripR'))
    rest, look = (-0.6, -0.35, 0.3), (0, 0.32, 0)
    clips = each(lambda m: aim(m, right=rest, look=look), small(BIPED))
    clips = swapped(clips, idle=aim(people.idle, rest, (0.18, -0.12, -0.5), look), attack=strike(rest, (-0.4, 0.2, 0.75), (0.05, -0.9, 0.0), look, (-0.7, 0.1, 0), (1.5, 0.2, 0.2), people._sized(attack, 0.6)))
    return {'Square': body, 'Face': face, 'Marker': pen, 'Arms': arms, 'Legs': legs}, one_body(rig, 'R'), clips, None


# ---- paint tube -------------------------------------------------------------------------------------------------------

def painttube():
    rig = Rig(hip=0.21, leg_x=0.1, ankle=0.055, shoulder=(0.17, 0.54), arm=0.33, neck=0.6, top=1.0, eyes=(-0.13, 0.68))
    red, dark, light, limb = '#e0453f', '#b83235', '#f58a80', '#704c49'
    rows = [(0.235, 0, 0, 0.21, 0.045), (0.3, 0.0, 0, 0.2, 0.075), (0.36, 0.012, 0, 0.172, 0.098), (0.43, 0.02, 0, 0.188, 0.11), (0.5, 0.008, 0, 0.17, 0.12), (0.57, 0.0, 0, 0.178, 0.13), (0.68, -0.004, 0, 0.187, 0.142), (0.79, 0.0, 0, 0.186, 0.15), (0.825, 0, 0, 0.18, 0.15)]
    front = front_of(rows)
    body = [loft(rows, red, 'spine', seg=44), loft([(0.815, 0, 0, 0.183, 0.154), (0.832, 0, 0, 0.186, 0.157), (0.845, 0, 0, 0.176, 0.15), (0.885, 0, 0, 0.09, 0.085), (0.9, 0, 0, 0.075, 0.075), (0.93, 0, 0, 0.072, 0.072)], STEEL_LIGHT, 'spine', seg=40)]
    body += [can(0, 0, 0.905, 1.0, 0.103, 0.095, '#5fae5b', 'spine', bevel=0.014, seg=36), can(0, 0, 0.99, 1.004, 0.075, 0.072, '#4a9448', 'spine', bevel=0.004, seg=28, outline=0)]
    body += [tube([(0.101 * math.cos(q), 0.101 * math.sin(q), 0.92, 0.0045), (0.097 * math.cos(q), 0.097 * math.sin(q), 0.978, 0.0045)], '#418a40', 'spine', 6, steps=1, outline=0) for q in (TAU * i / 18 for i in range(18))]
    body += [tube([(-0.215, -0.02, 0.24, 0.062), (0.215, -0.02, 0.24, 0.062)], red, 'spine', 22, steps=3, round_ends=False)]
    for k in (1, -1):  # the rolled end
        pts = [(0.226 * k, -0.02 + r * math.cos(q), 0.24 + r * math.sin(q), 0.0055) for q, r in ((TAU * 1.6 * i / 16, 0.05 * (0.15 + 0.85 * i / 16)) for i in range(17))]
        body.append(tube(pts, dark, 'spine', 6, side=(1, 0, 0), steps=1, outline=0))
    for way in ([(-0.16, 0.375, 0.002), (-0.09, 0.352, 0.006), (-0.02, 0.37, 0.002)], [(0.06, 0.47, 0.002), (0.12, 0.452, 0.006), (0.17, 0.47, 0.002)], [(-0.15, 0.49, 0.002), (-0.09, 0.478, 0.005), (-0.05, 0.488, 0.002)], [(0.05, 0.345, 0.002), (0.11, 0.33, 0.005), (0.16, 0.345, 0.002)]):
        body.append(line(way, front, dark, 'spine', 0.0))
    body += [line([(-0.13, 0.6, 0.004), (-0.135, 0.68, 0.0), (-0.13, 0.775, 0.012), (-0.105, 0.79, 0.005)][2:] , front, light, 'spine', 0.0), line([(0.1, 0.395, 0.003), (0.125, 0.41, 0.01), (0.15, 0.405, 0.003)], front, light, 'spine', 0.0)]
    face = eyes(front, 0.078, 0.678, 0.05, 0.046, '#43261d', (0.021, 0.024), lid=(0.01, 0.5), look=(0.008, 0))
    face += frown(front, 0.022, 0.692, 0.14, 0.756, 0.011, outline=0.2)
    face += [line([(0.055 * k, 0.612, 0.002), (0.085 * k, 0.604, 0.004), (0.115 * k, 0.615, 0.002)], front, dark, 'spine', 0.002) for k in (1, -1)]
    face += grin(front, -0.085, 0.095, lambda u: 0.575 - 0.022 * u * u + 0.014 * u + 0.008 * math.sin(6 * u), lambda u: 0.546 - 0.014 * u * u + 0.02 * u + 0.008 * math.sin(6 * u + 1), '#f6ead6', rim=0.008)
    face += [decal([(0.035, 0.552), (0.075, 0.558), (0.056, 0.6)], front, WHITE, 'spine', 0.008, 2, 2), line([(-0.03, 0.55, 0.0025), (-0.03, 0.574, 0.0025)], front, DARK, 'spine', 0.006, steps=1)]
    nozzle = [tube([(-0.06, -0.06, 0.245, 0.042), (-0.1, -0.125, 0.24, 0.042)], STEEL_LIGHT, 'squirt', 18, steps=1, round_ends=False)]
    nozzle += [tube([(-0.06 - 0.04 * t, -0.06 - 0.065 * t, 0.245 - 0.005 * t, 0.048), (-0.064 - 0.04 * t, -0.0665 - 0.065 * t, 0.2445 - 0.005 * t, 0.048)], STEEL_DARK, 'squirt', 16, steps=1, round_ends=False, outline=0.4) for t in (0.35, 0.65, 0.95)]
    juice = [tube([(-0.1, -0.12, 0.24, 0.027), (-0.16, -0.21, 0.225, 0.026), (-0.23, -0.27, 0.235, 0.025), (-0.3, -0.31, 0.21, 0.033), (-0.35, -0.335, 0.175, 0.04)], '#f7cf45', 'squirt', 16, steps=5), blob((-0.37, -0.35, 0.28), (0.024, 0.018, 0.017), '#f7cf45', 'squirt', seg=14, rows=8), tube([(-0.2, -0.272, 0.25, 0.003), (-0.27, -0.318, 0.24, 0.006), (-0.32, -0.35, 0.21, 0.003)], '#fdeca0', 'squirt', 6, steps=3, outline=0)]
    arms, legs = limbs(rig, limb, 0.034, 0.04)
    bones = one_body(rig, squirt=('spine', (-0.06, -0.06, 0.245), (-0.2, -0.24, 0.23)))

    def gush(base):
        def pose(t):
            out, s = base(t), math.sin(2 * TAU * t)
            out['squirt'] = {'size': 1 + 0.12 * s, 'turn': (0.05 * s, 0, 0.08 * math.sin(TAU * t))}
            return out
        return pose
    return {'Tube': body, 'Face': face, 'Nozzle': nozzle, 'Paint': juice, 'Arms': arms, 'Legs': legs}, bones, each(gush, small(BIPED)), None


# ---- the boss: School Bell Mecha -----------------------------------------------------------------------------------------

def drum(cx, cz, rows, color, bone='spine', seg=60, outline=1.0):
    """A round body that lies on its side: (y, radius) from the front to the back."""
    return loft([(-y, 0, 0, r, r) for y, r in reversed(rows)], color, bone, seg=seg, outline=outline).turn(math.pi / 2).move(cx, 0, cz)


DIGITS = {'1': [[(-0.45, 0.55), (0.1, 1.0), (0.1, -1.0)]], '2': [[(-0.55, 0.55), (-0.35, 0.92), (0.1, 1.0), (0.5, 0.72), (0.45, 0.25), (-0.1, -0.4), (-0.55, -0.95)], [(-0.55, -0.97), (0.6, -0.97)]],
          '3': [[(-0.5, 0.75), (0.0, 1.0), (0.5, 0.65), (0.3, 0.15), (-0.1, 0.05)], [(-0.1, 0.05), (0.4, -0.1), (0.55, -0.5), (0.1, -1.0), (-0.55, -0.75)]],
          '6': [[(0.4, 0.9), (-0.2, 0.7), (-0.52, 0.0), (-0.5, -0.55), (0.0, -1.0), (0.5, -0.6), (0.45, -0.15), (0.0, 0.1), (-0.45, -0.25)]],
          '9': [[(-0.4, -0.9), (0.2, -0.7), (0.52, 0.0), (0.5, 0.55), (0.0, 1.0), (-0.5, 0.6), (-0.45, 0.15), (0.0, -0.1), (0.45, 0.25)]]}


def digits(text, x, z, size, front, color, bone='spine', r=0.0062):
    out = []
    for i, c in enumerate(text):
        cx = x + (i - (len(text) - 1) / 2) * size * 1.35
        out += [line([(cx + a * size * 0.8, z + b * size, r) for a, b in stroke], front, color, bone, 0.0, steps=1 if c == '1' or len(stroke) == 2 else 4, seg=6) for stroke in DIGITS[c]]
    return out


def bellmecha():
    navy, navy_dark, navy_light = '#33557f', '#284364', '#5b80ad'
    rig = Rig(hip=0.24, leg_x=0.155, ankle=0.08, shoulder=(0.355, 0.56), arm=0.42, neck=0.6, top=0.95, eyes=(-0.17, 0.575),
              bellL=('spine', (0.17, 0, 0.8), (0.27, 0, 0.93)), bellR=('spine', (-0.17, 0, 0.8), (-0.27, 0, 0.93)), tassel=('spine', (0.09, -0.09, 0.925), (0.1, -0.1, 0.83)))
    cz, fy = 0.535, -0.158
    front = wall(fy)
    clock = [drum(0, cz, [(-0.15, 0.3), (-0.14, 0.325), (0.12, 0.33), (0.155, 0.3), (0.165, 0.24)], navy), hoop((0, -0.148, cz), 0.298, 0.022, GOLD, 'spine', 'y', seg=56), drum(0, cz, [(fy, 0.283), (-0.14, 0.286), (-0.1, 0.286)], '#fbf0d4', outline=0)]
    clock += [hoop((0, 0.05, cz), 0.329, 0.008, navy_dark, 'spine', 'y', seg=48, outline=0), hoop((0, -0.158, cz), 0.279, 0.004, '#d9c293', 'spine', 'y', seg=48, outline=0)]
    clock += [dab((0.329 * math.cos(q), y, cz + 0.329 * math.sin(q)), (math.cos(q), 0, math.sin(q)), (0.009, 0.009, 0.007), navy_light, 'spine', seg=10, rows=6) for q in (math.radians(v) for v in (35, 42, 138, 145)) for y in (-0.05, 0.0, 0.1)]
    clock += [dab((0.322 * k, 0.0, cz - 0.12), (k, 0, -0.35), (0.05, 0.05, 0.03), GOLD, 'spine', outline=0.9) for k in (1, -1)] + [dab((0.342 * k, 0.0, cz - 0.127), (k, 0, -0.35), (0.03, 0.03, 0.022), GOLD_DARK, 'spine', outline=0.6) for k in (1, -1)]
    face = []
    for i in range(12):
        q = math.radians(90 - 30 * i)
        r0, r1 = 0.238, 0.264
        face.append(line([(r * math.cos(q), cz + r * math.sin(q), 0.0062) for r in (r0, r1)], front, DARK, 'spine', 0.0, steps=1, seg=6))
    face += digits('12', 0, cz + 0.2, 0.026, front, DARK) + digits('6', 0, cz - 0.2, 0.026, front, DARK) + digits('3', 0.212, cz, 0.026, front, DARK) + digits('9', -0.212, cz, 0.026, front, DARK)
    face += [patch((0.165 * k, cz - 0.05), oval(0.034, 0.019), front, '#f59a90', 'spine', 0.002) for k in (1, -1)]
    face += [line([(-0.215, cz + 0.135, 0.004), (-0.16, cz + 0.19, 0.012), (-0.085, cz + 0.225, 0.004)], front, WHITE, 'spine', -0.004)]
    face += eyes(front, 0.098, cz + 0.035, 0.056, 0.056, '#4a2f1d', (0.027, 0.03), lid=(0.022, 0.42), look=(0.012, -0.004), rim=0.006, lift=0.005)
    face += frown(front, 0.036, cz + 0.052, 0.155, cz + 0.105, 0.0155, lift=0.012, bone='spine', outline=0.3)
    specs = []
    for k in (1, -1):
        specs += [hoop((0.1 * k, fy - 0.03, cz + 0.035), 0.077, 0.0105, '#3a3235', 'spine', 'y', seg=36, outline=0.6)]
        specs += [tube([(0.177 * k, fy - 0.03, cz + 0.045, 0.0105), (0.26 * k, fy - 0.035, cz + 0.07, 0.0105), (0.335 * k, fy + 0.02, cz + 0.09, 0.0105), (0.35 * k, -0.02, cz + 0.095, 0.0105), (0.352 * k, 0.02, cz + 0.07, 0.0105)], '#3a3235', 'spine', 10, side=(0, 0, 1), steps=4, outline=0.6)]
    specs += [tube([(-0.027, fy - 0.03, cz + 0.045, 0.0095), (0, fy - 0.036, cz + 0.058, 0.0095), (0.027, fy - 0.03, cz + 0.045, 0.0095)], '#3a3235', 'spine', 10, side=(0, 0, 1), steps=3, outline=0.6)]
    hands = []
    for k in (1, -1):
        a, b = Vector((0, fy - 0.022, cz - 0.008)), Vector((0.125 * k, fy - 0.022, cz - 0.098))
        u = (b - a).normalized()
        n = Vector((-u.z, 0, u.x))
        hands.append(tube([(*a, 0.008), (*b, 0.008)], '#4a4246', 'spine', 8, 0.6, steps=1, outline=0.7))
        tip = [b + n * 0.026, b - n * 0.026, b + u * 0.055]
        pts = [(p.x, p.z) for p in tip]
        area = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(pts, pts[1:] + pts[:1]))
        hands.append(prism(pts if area > 0 else pts[::-1], fy - 0.03, fy - 0.014, '#4a4246', 'spine', 0.004, outline=0.7))
    hands += [dab((0, fy - 0.03, cz - 0.005), (0, -1, 0), (0.03, 0.03, 0.022), GOLD, 'spine', outline=0.9), dab((-0.008, fy - 0.05, cz + 0.004), (0, -1, 0), (0.009, 0.008, 0.004), '#fbe6a8', 'spine')]
    face += [line([(-0.075, cz - 0.15, 0.005), (-0.035, cz - 0.127, 0.0075), (0.035, cz - 0.127, 0.0075), (0.08, cz - 0.147, 0.005)], front, DARK, 'spine', 0.003), line([(-0.02, cz - 0.158, 0.002), (0, cz - 0.153, 0.004), (0.02, cz - 0.158, 0.002)], front, '#e2b98e', 'spine')]
    face += [fang(0.05, cz - 0.137, 0.02, -0.04, front, 'spine', 0.004, DARK), fang(0.05, cz - 0.135, 0.0125, -0.026, front, 'spine', 0.007)]
    bells = []
    for k, s in SIDES:
        bone = f'bell{s}'
        dome = [loft([(0.0, 0, 0, 0.118, 0.118), (0.004, 0, 0, 0.142, 0.142), (0.02, 0, 0, 0.142, 0.142), (0.06, 0, 0, 0.13, 0.13), (0.1, 0, 0, 0.1, 0.1), (0.125, 0, 0, 0.055, 0.055), (0.13, 0, 0, 0.02, 0.02)], GOLD, bone, seg=44), can(0, 0, -0.002, 0.004, 0.122, 0.122, '#8d5c25', bone, 0.001, seg=36, outline=0)]
        dome += [can(0, 0, 0.125, 0.145, 0.032, 0.03, GOLD_DARK, bone, 0.005, seg=18), blob((0, 0, 0.158), (0.022, 0.022, 0.022), GOLD, bone, seg=16, rows=10), tube([(-0.075 * k, -0.095, 0.05, 0.006), (-0.06 * k, -0.082, 0.085, 0.013), (-0.035 * k, -0.06, 0.112, 0.005)], '#fbe6a8', bone, 8, steps=3, outline=0)]
        dome += [can(0, 0, -0.1, 0.01, 0.018, 0.018, STEEL_DARK, bone, 0.003, seg=14)]
        bells += [p.turn(0, 0.62 * k).move(0.228 * k, 0, 0.845) for p in dome]
        bells += [hoop((0.18 * k, 0, 0.8), 0.028, 0.01, GOLD, 'spine', seg=16).turn(0, 0.6 * k, 0, about=(0.18 * k, 0, 0.8))]
    black, black_ = '#35343d', '#4a4954'
    cap = [can(0, 0, 0.84, 0.925, 0.088, 0.08, black, 'spine', 0.006, seg=32), block(0, 0, 0.92, 0.938, (0.24, 0.24), (0.24, 0.24), black_, 'spine', 0.005).turn(0, 0, math.pi / 4), can(0, 0, 0.935, 0.947, 0.016, 0.014, black, 'spine', 0.003, seg=14)]
    cap += [tube([(0, 0, 0.944, 0.0055), (0.06, -0.055, 0.944, 0.0055), (0.092, -0.088, 0.935, 0.0055), (0.096, -0.094, 0.885, 0.0055)], '#f0b93f', 'tassel', 8, steps=3, outline=0.7), blob((0.096, -0.094, 0.88), (0.012, 0.012, 0.012), '#f0b93f', 'tassel', seg=12, rows=8, outline=0.8), can(0.096, -0.094, 0.825, 0.875, 0.018, 0.008, '#f0b93f', 'tassel', 0.004, seg=12)]
    arms = []
    for k, s in SIDES:
        P = lambda t, off=(0, 0, 0): rig.along(k, t, off)
        arms += [blob(P(0.02), (0.075, 0.075, 0.078), GOLD, f'armUp{s}', seg=28, rows=18), dab(P(0.0, (-0.01, -0.066, 0.03)), (-0.2 * k, -1, 0.5), (0.018, 0.014, 0.004), '#fbe6a8', f'armUp{s}')]
        arms += [tube([(*P(0.1), 0.034), (*P(0.52), 0.034)], STEEL, rig.arm_bone(k, s), 18, steps=2, round_ends=False), blob(P(0.48), (0.045, 0.045, 0.045), GOLD, f'armLow{s}', seg=20, rows=12)]
        arms += [tube([(*P(0.5), 0.052), (*P(0.6), 0.075), (*P(0.8), 0.08), (*P(0.9), 0.07)], navy, f'armLow{s}', 26, steps=3, round_ends=False), tube([(*P(0.86), 0.079), (*P(0.905), 0.077)], GOLD, f'armLow{s}', 26, steps=1, round_ends=False)]
        arms += [dab(P(0.68, (0.055, 0.0, 0.055)), (k, 0, 1), (0.03, 0.03, 0.014), GOLD, f'armLow{s}', outline=0.8), dab(P(0.72, (-0.01, -0.077, 0.0)), (0, -1, 0), (0.007, 0.007, 0.006), navy_light, f'armLow{s}', seg=8, rows=6)]
        arms += fist(rig, k, s, 0.078, navy, 1.08)
        x, y, z = rig.along(k, 1.08)
        arms += [tube([(x + d * 0.078 * k, y - 0.092, z + 0.022, 0.012), (x + d * 0.078 * k, y - 0.095, z - 0.03, 0.012)], navy_light, f'hand{s}', 8, 0.5, steps=1, outline=0) for d in (-0.55, 0.0, 0.55)]
    legs = []
    for k, s in SIDES:
        x = 0.155 * k
        legs += [tube([(x * 0.92, 0, 0.28, 0.045), (x, 0, 0.13, 0.043)], STEEL, rig.leg_bone(s), 18, steps=2), hoop((x * 0.9, 0, 0.262), 0.055, 0.017, GOLD, 'hips', seg=20)]
        legs += [loft([(0.05, x, 0, 0.075, 0.078), (0.1, x, 0, 0.074, 0.074), (0.165, x, 0, 0.06, 0.06), (0.175, x, 0, 0.05, 0.05)], navy, f'legLow{s}', seg=26), blob((x, -0.052, 0.175), (0.04, 0.034, 0.036), GOLD, f'legLow{s}', 2.3, 18, 12), dab((x + 0.072 * k, -0.01, 0.09), (k, -0.15, 0), (0.025, 0.025, 0.014), GOLD, f'legLow{s}', outline=0.8)]
        legs += [blob((x, -0.045, 0.045), (0.09, 0.128, 0.062), navy, f'foot{s}', 2.4, 28, 14).bend(on_floor), blob((x, -0.045, 0.012), (0.095, 0.134, 0.018), GOLD, f'foot{s}', 2.5, 28, 8).bend(on_floor), tube([(x - 0.075, -0.05, 0.075, 0.011), (x, -0.07, 0.107, 0.012), (x + 0.075, -0.05, 0.075, 0.011)], GOLD, f'foot{s}', 8, 0.7, side=(0, 1, 0), steps=3, outline=0.7), dab((x - 0.03, -0.12, 0.08), (0, -1, 0.9), (0.02, 0.012, 0.004), navy_light, f'foot{s}')]
    x, y, z = rig.along(-1, 1.08)
    wood, wood_d = '#dc9d5a', '#a86a35'
    sword = [box((x, y, z + 0.31), (0.1, 0.03, 0.47), wood, 'gripR', 0.006), box((x, y, z + 0.075), (0.2, 0.05, 0.035), '#c98647', 'gripR', 0.008), box((x, y, z - 0.03), (0.046, 0.034, 0.2), wood, 'gripR', 0.012), hoop((x, y, z - 0.14), 0.02, 0.013, wood, 'gripR', 'y', seg=16)]
    for i in range(21):
        h = z + 0.11 + 0.42 * i / 20
        sword.append(tube([(x + 0.047, y - 0.0165, h, 0.0022), (x + (0.012 if i % 5 == 0 else 0.026), y - 0.0165, h, 0.0022)], wood_d, 'gripR', 6, steps=1, outline=0))
    sword += [tube([(x + d, y - 0.0165, z + a, 0.001), (x + d + 0.004, y - 0.0165, z + (a + b) / 2, 0.003), (x + d, y - 0.0165, z + b, 0.001)], '#c4824a', 'gripR', 6, steps=2, outline=0) for d, a, b in ((-0.03, 0.15, 0.32), (-0.012, 0.3, 0.5), (-0.035, 0.4, 0.52))]
    rest, look = (-0.52, -0.42, 0.28), (0.08, 0.3, 0)
    ring = lambda m, much=0.03, beat=6: plus(m, bellL=lambda t: (0, much * math.sin(beat * TAU * t), 0), bellR=lambda t: (0, -much * math.sin(beat * TAU * t + 1), 0), tassel=lambda t: (0.12 * math.sin(TAU * t), 0.12 * math.sin(2 * TAU * t), 0))
    low = lambda m: people._sized(m, 0.7)
    clips = [('idle', 90, ring(aim(people.idle, rest, look=look), 0.012, 12)), ('walk', 28, ring(aim(low(waddle), rest, look=look), 0.05, 3)), ('attack', 32, ring(strike(rest, (-0.35, 0.25, 0.8), (0.1, -0.9, 0.02), look, (-0.7, 0.1, 0), (1.55, 0.0, 0.25), low(attack)), 0.05, 5)), ('hurt', 24, ring(aim(low(hurt), (-0.7, -0.3, 0.1), look=(-0.3, 0.1, 0)), 0.1, 4)), ('jump', 36, ring(aim(jump, (-0.45, -0.3, 0.6), look=(0, 0.2, 0)), 0.1, 4))]
    return {'Clock': clock, 'Face': face, 'Glasses': specs, 'Hands': hands, 'Bells': bells, 'Cap': cap, 'Arms': arms, 'Legs': legs, 'Sword': sword}, one_body(rig, 'R'), clips, None


MODELS = {
    'pencil': monster('pencil', 'Pointy pencil', pencil, 1.2, gloss=0.4),
    'eraser': monster('eraser', 'Eraser bandit', eraser, 0.9, gloss=0.2),
    'notebook': monster('notebook', 'Snappy notebook', notebook, 1.05, gloss=0.15),
    'chalkboard': monster('chalkboard', 'Grumpy chalkboard', chalkboard, 1.05, gloss=0.15),
    'schoolbag': monster('schoolbag', 'Cool school bag', schoolbag, 1.05, gloss=0.35),
    'paperplane': monster('paperplane', 'Paper plane', paperplane, 0.95),
    'gluestick': monster('gluestick', 'Sticky glue', gluestick, 1.15, gloss=0.5),
    'scissors': monster('scissors', 'Snipping scissors', scissors, 1.15, gloss=0.8),
    'setsquare': monster('setsquare', 'Clever set square', setsquare, 1.15, gloss=0.7),
    'painttube': monster('painttube', 'Angry paint tube', painttube, 1.1, gloss=0.6),
    'bellmecha': monster('bellmecha', 'School Bell Mecha', bellmecha, 2.0, 0.9, gloss=0.7),
}
