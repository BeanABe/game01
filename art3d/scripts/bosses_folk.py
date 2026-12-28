# Author: Vu Le Minh
"""Bosses out of folk tales who walk on two legs: Oni, Tengu, Daruma, Tanuki and Kawataro the kappa chief."""
from bosses_parts import *  # noqa: F403


def bow_knot(at, size, color, dark, bone, tails=True, tilt=0.0, deep=0.6):
    """A tied sash: two flat loops, a knot and two ends."""
    x, y, z = at
    parts = []
    for k in (1, -1):
        parts.append(tube([(x + 0.05 * size * k, y, z, 0.1 * size), (x + 0.42 * size * k, y - 0.05 * size, z + 0.1 * size, 0.25 * size), (x + 0.78 * size * k, y - 0.02 * size, z + 0.03 * size, 0.27 * size), (x + 0.95 * size * k, y, z - 0.01 * size, 0.16 * size)], color, bone, 16, 0.42, side=(0, 0, 1), steps=5))
        parts += [tube([(x + a * size * k, y - 0.14 * size, z + b * size, 0.003), (x + c * size * k, y - 0.165 * size, z + d * size, 0.016 * size), (x + e * size * k, y - 0.14 * size, z + f * size, 0.002)], dark, bone, 6, steps=3, outline=0) for a, b, c, d, e, f in ((0.16, 0.03, 0.4, 0.1, 0.62, 0.1), (0.16, -0.02, 0.38, -0.01, 0.55, -0.05))]
        if tails:
            parts.append(tube([(x + 0.04 * size * k, y + 0.02 * size, z - 0.05 * size, 0.08 * size), (x + 0.26 * size * k, y - 0.02 * size, z - 0.45 * size, 0.17 * size), (x + 0.42 * size * k, y, z - 0.9 * size, 0.21 * size)], color, bone, 14, 0.3, side=(1, 0, 0.4 * k), steps=4, round_ends=False))
    parts.append(blob((x, y - 0.06 * size, z), (0.15 * size, 0.13 * size, 0.19 * size), color, bone, 2.4, 20, 12))
    return [p.turn(0, tilt, 0, about=at) for p in parts] if tilt else parts


def nose(front, z, w=0.02, h=0.013, color='#4a3230', bone='head', x=0.0):
    return [patch((x, z), lambda a: (w * math.cos(a) * (1 + 0.3 * math.sin(a)), h * math.sin(a)), front, color, bone, 0.005, 3, 20)]


# ---- the red ogre ------------------------------------------------------------------------------------------------------------

def oni():
    red, deep, light = '#dd5f58', '#bd4848', '#e87b70'
    hair, line_ = '#4d4c70', '#2c2a48'
    rig = Rig(hip=0.2, leg_x=0.125, ankle=0.055, shoulder=(0.2, 0.475), arm=0.33, neck=0.5, top=1.0, eyes=(-0.25, 0.655))
    flesh = lambda z0, z1: (lambda x, y, z: tones((deep, red, light), 0.15 + 0.75 * (z - z0) / (z1 - z0)))
    belly, rows, rad = lathe([(0.17, 0.12), (0.18, 0.2), (0.24, 0.262), (0.32, 0.27), (0.4, 0.25), (0.47, 0.212), (0.53, 0.15), (0.56, 0.08)], flesh(0.1, 0.55), depth=0.86, seg=60)
    front = front_of(rows)
    body = [belly]
    for a, b in ((-1, 1), (1, 1)):
        body.append(line([(-0.02 * a, 0.36 - 0.017 * b, 0.0035), (0, 0.36, 0.0055), (0.02 * a, 0.36 + 0.017 * b, 0.0035)], front, '#8f3338', 'spine', 0.003, steps=2))
    # shorts with tiger stripes and a torn hem
    cloth, stripe = '#9465a8', '#46407a'
    place = round_about(lambda z: rad(max(0.25, z)) + 0.014 - 0.02 * fade(-z, -0.2, -0.12), 0.86)
    n = 26
    teeth = lambda a: 0.032 * abs(((a / TAU * n) % 1) * 2 - 1)
    pants, hold = [], []

    def torn(x, y, z):
        return x, y, z - teeth(math.atan2(x, -y)) * (1 - fade(z, 0.13, 0.2)) + 0.012
    split = lambda x, y, z: (lambda t, q: {'hips': 1 - t, 'legUpL': t * q, 'legUpR': t * (1 - q)})(0.55 * (1 - fade(z, 0.13, 0.27)), fade(x, -0.06, 0.06))
    pants.append(loft([(0.16, 0, 0, 0.2, 0.17), (0.142, 0, 0, 0.262, 0.225), (0.15, 0, 0, 0.272, 0.234), (0.2, 0, 0, 0.279, 0.24), (0.26, 0, 0, 0.283, 0.243), (0.31, 0, 0, 0.281, 0.242), (0.325, 0, 0, 0.262, 0.225)], cloth, split, seg=250).bend(torn))
    skirt = lambda u, z: Vector((0.283 * math.sin(u / 0.28), -0.243 * math.cos(u / 0.28), z))
    rng = random.Random(3)
    for row, z in enumerate((0.29, 0.243, 0.195)):
        for i in range(9):
            u = -0.88 + 0.196 * i + 0.09 * (row % 2) + rng.uniform(-0.015, 0.015)
            s = rng.uniform(0.85, 1.15)
            pants.append(brush(skirt, [(u - 0.075 * s, z - 0.02, 0.001), (u - 0.025 * s, z - 0.005, 0.0125 * s), (u + 0.03 * s, z + 0.006, 0.013 * s), (u + 0.08 * s, z + 0.018, 0.001)], stripe, split, 0.004, 4, (0, 0, 0.25)))
    pants.append(tube([(0, -0.249, 0.215, 0.002), (0.004, -0.249, 0.185, 0.0045), (0, -0.245, 0.15, 0.002)], '#5b4380', split, 6, steps=2, outline=0))
    cord, cord_dark = '#f6ead2', '#c9b18c'
    ring = [((rad(0.335) + 0.012) * math.sin(TAU * i / 26), -(rad(0.335) + 0.012) * 0.86 * math.cos(TAU * i / 26), 0.33) for i in range(27)]
    pants += twine(ring, 0.0175, cord, cord_dark, 'hips', 16, steps=4)
    by = -(rad(0.33) + 0.012) * 0.86 - 0.02
    for k in (1, -1):
        pants.append(tube([(0, by, 0.325, 0.013), (0.045 * k, by - 0.012, 0.35, 0.015), (0.098 * k, by - 0.006, 0.342, 0.015), (0.104 * k, by, 0.308, 0.015), (0.06 * k, by - 0.006, 0.293, 0.014), (0, by, 0.315, 0.012)], cord, 'bow', 12, steps=6))
        pants.append(tube([(0.006 * k, by - 0.004, 0.318, 0.012), (0.03 * k, by - 0.012, 0.275, 0.014), (0.045 * k, by - 0.006, 0.225, 0.0165)], cord, 'bow', 12, steps=4))
    pants.append(blob((0, by - 0.01, 0.322), (0.024, 0.02, 0.024), cord, 'bow', seg=16, rows=10))
    # the head
    c, r = (0, 0, 0.655), (0.262, 0.222, 0.165)
    F = skin(c, r, 2.35)
    head = [blob(c, r, lambda x, y, z: tones((deep, red, light), 0.55 + z / 0.3), 'head', 2.35, 56, 32)]
    for k in (1, -1):
        e = (0.262 * k, 0.015, 0.63)
        head += [blob(e, (0.052, 0.034, 0.066), red, 'head', seg=22, rows=14).turn(0, 0.15 * k, -0.35 * k, about=e), blob((0.27 * k, -0.014, 0.63), (0.03, 0.016, 0.042), '#c2544f', 'head', seg=18, rows=10, outline=0).turn(0, 0.15 * k, -0.35 * k, about=e)]
    face = dots(F, 0.103, 0.662, 0.0225, 0.0345, color='#33232c')
    face += [line([(0.055 * k, 0.708, 0.0135), (0.095 * k, 0.724, 0.0165), (0.142 * k, 0.741, 0.0125)], F, line_, 'head', 0.006, outline=0.3) for k in (1, -1)]
    face += blush(F, 0.18, 0.608, '#c94a4a', 0.036, 0.036)
    y0 = F(0, 0.64)
    face += [blob((0, y0 - 0.004, 0.638), (0.032, 0.022, 0.019), '#cf504c', 'head', 2.2, 20, 12, 0.35)] + [dab((0.012 * k, y0 - 0.025, 0.636), (0.1 * k, -1, -0.1), (0.0045, 0.0055, 0.003), '#8f3338', 'head', seg=8, rows=6) for k in (1, -1)]
    face.append(line([(-0.066, 0.596, 0.005), (-0.035, 0.587, 0.007), (0, 0.585, 0.0072), (0.035, 0.587, 0.007), (0.066, 0.596, 0.005)], F, '#4a2430', 'head', 0.004))
    for k in (1, -1):
        y = F(0.075, 0.6)
        face.append(tube([(0.074 * k, y + 0.006, 0.587, 0.014), (0.076 * k, y - 0.004, 0.603, 0.012), (0.08 * k, y - 0.001, 0.624, 0.003)], '#fdf4e4', 'head', 14, 0.6, side=(1, 0, 0), steps=3, outline=0.8))
    # a thundercloud of hair
    curls = []
    lump = lambda x, y, z: tones(('#403f60', hair, '#605f84'), 0.55 + z / 0.16)
    hc = (0, 0.05, 0.79)
    curls.append(blob(hc, (0.255, 0.21, 0.16), hair, 'hair', 2.1, 44, 26))
    spots = [(0, 14, 0.1, 1), (33, 6, 0.078, -1), (-33, 6, 0.078, 1), (62, 0, 0.092, 1), (-62, 0, 0.092, -1), (90, -22, 0.095, -1), (-90, -22, 0.095, 1), (18, 48, 0.1, 1), (-20, 48, 0.1, -1), (68, 34, 0.09, 1), (-68, 34, 0.09, -1),
             (118, 8, 0.105, 1), (-118, 8, 0.105, -1), (150, -18, 0.105, -1), (-150, -18, 0.105, 1), (180, 12, 0.13, 1), (142, 44, 0.1, 1), (-142, 44, 0.1, -1), (180, -34, 0.095, -1), (122, -40, 0.075, 1), (-122, -40, 0.075, -1), (0, 86, 0.12, 1)]
    for a, e, w, f in spots:
        n_ = on((0, 0, 0), (1, 1, 1), a, e)
        curls += curl(on(hc, (0.262, 0.212, 0.165), a, e), n_, w * 1.06, lump, line_, 'hair', 0.95, 1.35, f, 0.5 + 0.9 * math.sin(a), 0.05, seg=26)
    horns = []
    for k in (1, -1):
        way = [(0.135 * k, -0.035, 0.85, 0.056), (0.16 * k, -0.045, 0.92, 0.048), (0.19 * k, -0.05, 0.98, 0.03), (0.212 * k, -0.05, 1.035, 0.004)]
        horns.append(tube(way, lambda x, y, z: tones(('#d8bd94', '#f1dfbf', '#fbf0da'), (z - 0.85) / 0.15), 'hair', 20, steps=6))
        for x, z, w in ((0.149, 0.888, 0.0535), (0.167, 0.93, 0.0465), (0.185, 0.968, 0.0365)):
            horns.append(tube([(x * k + (w * math.sin(q)) * 1.0, -0.045 - w * math.cos(q), z + 0.28 * w * math.sin(q) * k * -1 + 0.004 * math.sin(3 * q), 0.0036) for q in (-1.4 + 2.8 * i / 10 for i in range(11))], '#c4a478', 'hair', 6, steps=0, outline=0))
    arms = rig.arms(flesh(0.2, 0.5), ((-0.25, 0.06), (0.1, 0.078), (0.5, 0.074), (0.85, 0.068)))
    for k, s in SIDES:
        arms += fist(rig, k, s, 0.072, red, 1.0)
    legs = rig.leg_tubes(flesh(0.0, 0.25), 0.24, 0.05, 0.09, 0.082, 20)
    for k, s in SIDES:
        x = rig.leg_x * k
        legs.append(blob((x, -0.03, 0.045), (0.1, 0.12, 0.052), red, f'foot{s}', 2.4, 28, 14).bend(on_floor))
        legs += [line([(x + d, 0.058, 0.002), (x + d * 1.06, 0.035, 0.0048), (x + d * 1.06, 0.012, 0.003)], skin((x, -0.03, 0.045), (0.1, 0.12, 0.052), 2.4), '#8f3338', f'foot{s}', 0.002, steps=2) for d in (-0.045, 0.0, 0.045)]
    # a club made of cloud
    x, y, z = rig.along(-1, 1.0)
    smoke_, smoke_line = '#b3a6b9', '#6f6482'
    puff = lambda a, b, h: tones(('#9d90a6', smoke_, '#cfc4d2'), 0.5 + h / 0.16)
    club = [tube([(x, y, z - 0.105, 0.021), (x, y, z + 0.02, 0.024), (x, y, z + 0.12, 0.033), (x, y, z + 0.19, 0.055)], smoke_, 'gripR', 18, steps=4), blob((x, y, z - 0.128), (0.043, 0.026, 0.043), '#8f8aa6', 'gripR', seg=24, rows=14)]
    club += [dab((x, y - 0.025 * m, z - 0.128), (0, -m, 0), (0.016, 0.016, 0.004), '#3b3658', 'gripR', seg=14, rows=6) for m in (1, -1)]
    club += [blob((x + dx, y + dy, z + h), (w, w * 0.92, w), puff, 'gripR', seg=30, rows=18) for dx, dy, h, w in ((0.0, 0.0, 0.225, 0.085), (0.055, 0.0, 0.33, 0.088), (-0.062, 0.0, 0.32, 0.09), (0.0, 0.0, 0.41, 0.1), (0.0, 0.05, 0.33, 0.085), (-0.01, -0.05, 0.33, 0.085))]
    for dx, h, w, f in ((-0.03, 0.27, 0.062, 1), (0.03, 0.4, 0.082, -1)):
        for m in (1, -1):
            club += curl((x + dx * m, y - 0.075 * m, z + h), (0, -m, 0.05), w, puff, smoke_line, 'gripR', 0.6, 1.4, f, 0.8, 0.055, 0.0, seg=24)
    bones = rig.bones()
    bones.update(gripR=('handR', (x, y, z), (x, y, z + 0.1)), hair=('head', (0, 0.03, 0.72), (0, 0.03, 0.95)), bow=('hips', (0, by, 0.32), (0, by, 0.23)))
    grip, look = (-0.6, -0.42, 0.1), (0.05, -0.12, 0)
    base = calm(swapped(BIPED, walk=waddle), 0.7)
    clips = [(n_, f, held(m, R=(grip, look))) for n_, f, m in base + JUMP]
    clips = swapped(clips, attack=strike(grip, (-0.35, 0.1, 0.95), (0.05, -0.95, -0.2), look, (-0.5, -0.1, 0), (1.45, 0.1, 0), people._sized(attack, 0.8)))
    clips = lively(clips, hair=(0.03, 0.03, 0.8), bow=(0.1, 0.1, 0.5))
    return {'Body': body, 'Shorts': pants, 'Head': head, 'Face': face, 'Hair': curls, 'Horns': horns, 'Arms': arms, 'Legs': legs, 'Club': club}, bones, clips, None


# ---- the wind master with the long nose ------------------------------------------------------------------------------------------

def tengu():
    red, deep = '#d8605a', '#b94a48'
    dark, violet, violet_dark, white, rose = '#4d4263', '#7e5a94', '#5e4175', '#f8ecd9', '#c47f94'
    ink = '#33303f'
    rig = Rig(hip=0.24, leg_x=0.115, ankle=0.12, shoulder=(0.165, 0.505), arm=0.3, neck=0.55, top=1.0, eyes=(-0.23, 0.715))
    # baggy trousers
    legs, both = [], lambda x, y, z: (lambda t, q: {'hips': 1 - t, 'legUpL': t * q * 0.6, 'legLowL': t * q * 0.4, 'legUpR': t * (1 - q) * 0.6, 'legLowR': t * (1 - q) * 0.4})(1 - fade(z, 0.14, 0.31), fade(x, -0.05, 0.05))
    for k, s in SIDES:
        x = 0.108 * k
        hold = lambda a, b, h, s=s: (lambda t: {'hips': 1 - t, f'legUp{s}': t * 0.6, f'legLow{s}': t * 0.4})(1 - fade(h, 0.14, 0.31))
        legs.append(loft([(0.115, x, 0, 0.06, 0.07), (0.125, x, 0, 0.088, 0.1), (0.15, x * 1.06, 0, 0.128, 0.142), (0.21, x * 1.05, 0, 0.138, 0.155), (0.27, x * 0.95, 0, 0.13, 0.148), (0.33, x * 0.75, 0, 0.11, 0.125), (0.37, x * 0.6, 0, 0.09, 0.1)], lambda a, b, h: tones(('#3f3652', dark, '#5a4d72'), h / 0.35), hold, seg=40))
        f = lambda z: (lambda t: -(0.105 + 0.05 * math.sin(math.pi * t)))(fade(z, 0.1, 0.38))
        for d in (-0.055, 0.0, 0.055):
            legs.append(tube([(x * 1.05 + d * 1.0, -0.153 * math.sqrt(max(0.2, 1 - (d / 0.135) ** 2)) + 0.002, z, w) for z, w in ((0.17, 0.0015), (0.225, 0.004), (0.285, 0.0015))], '#372f49', hold, 6, steps=2, outline=0))
        legs += [tube([(rig.leg_x * k, 0, 0.16, 0.052), (rig.leg_x * k, 0, 0.085, 0.052)], red, f'legLow{s}', 18, steps=1), blob((rig.leg_x * k, -0.03, 0.092), (0.066, 0.092, 0.034), red, f'foot{s}', 2.3, 24, 12)]
        legs += [line([(rig.leg_x * k + d, 0.108, 0.002), (rig.leg_x * k + d, 0.09, 0.004), (rig.leg_x * k + d, 0.074, 0.002)], skin((rig.leg_x * k, -0.03, 0.092), (0.066, 0.092, 0.034), 2.3), deep, f'foot{s}', 0.002, steps=2) for d in (-0.022, 0.018)]
        g = [box((rig.leg_x * k, -0.02, 0.052), (0.19, 0.22, 0.026), '#dcb27c', f'foot{s}', 0.008)] + [box((rig.leg_x * k, -0.02 + e, 0.021), (0.15, 0.04, 0.042), '#c0905c', f'foot{s}', 0.007) for e in (-0.055, 0.055)]
        g += [tube([(rig.leg_x * k, -0.105, 0.098, 0.011), (rig.leg_x * k + 0.045 * m, -0.055, 0.128, 0.0145), (rig.leg_x * k + 0.078 * m, 0.012, 0.075, 0.012)], '#5a4a86', f'foot{s}', 10, 0.8, steps=4) for m in (1, -1)]
        legs += g
    # jacket, waistcoat, sash
    trunk, rows, rad = lathe([(0.3, 0.1), (0.305, 0.17), (0.33, 0.185), (0.42, 0.186), (0.5, 0.172), (0.56, 0.13), (0.6, 0.07)], dark, depth=0.84, seg=48)
    front, skin_ = front_of(rows), round_about(rad, 0.84)
    gown = [trunk]
    for x0, x1, tone in ((0.075, -0.03, '#6a4f80'), (-0.075, 0.045, white)):
        gown.append(line([(x0, 0.585, 0.013), ((x0 + x1) / 2 * 1.05, 0.52, 0.014), (x1, 0.43, 0.013)], front, tone, 'spine', 0.004, outline=0.4))
    vest = shell_vest(skin_, violet, violet_dark, rad)
    gown += vest
    gown += [mantle(skin_, lambda a: 0.345, 0.42, rose, 'spine', 0.024, 56, 4, (0, 0, 0.38), end=0.405)]
    gown += bow_knot((0, front(0, 0.375) - 0.045, 0.375), 0.085, rose, '#a05c74', 'sash')
    for k in (1, -1):
        p = skin_(0.62 * k, 0.485)
        q = p + Vector((0.3 * k, -1, 0)).normalized() * 0.038
        rng = random.Random(5)
        gown.append(blob(q, (0.036, 0.034, 0.036), '#f3e4cf', 'spine', seg=18, rows=12, outline=0.7))
        for i in range(26):
            d = Vector((rng.uniform(-1, 1), rng.uniform(-1, 0.4), rng.uniform(-1, 1))).normalized()
            gown.append(blob(q + d * 0.032, (0.0155,) * 3, ('#fbf1e0', '#f3e4cf')[i % 2], 'spine', seg=10, rows=8, outline=0.8))
    # wide sleeves
    sleeve, arms = [], []
    for k, s in SIDES:
        way = [(*rig.along(k, t, (0, 0, dz)), w) for t, w, dz in ((-0.2, 0.05, 0), (0.05, 0.068, 0), (0.35, 0.085, -0.01), (0.62, 0.108, -0.03), (0.78, 0.118, -0.042))]
        sleeve.append(tube(way, lambda x, y, z: tones(('#3f3652', dark, '#5a4d72'), (z - 0.2) / 0.3), rig.arm_bone(k, s), 26, 0.8, side=(0.7 * k, 0, 0.7), steps=5, round_ends=False))
        sleeve.append(tube([(*rig.along(k, 0.765, (0, 0, -0.041)), 0.1225), (*rig.along(k, 0.835, (0, 0, -0.045)), 0.1235)], white, f'armLow{s}', 26, 0.8, side=(0.7 * k, 0, 0.7), steps=1, round_ends=False))
        sleeve.append(tube([(*rig.along(k, 0.83, (0, 0, -0.045)), 0.108), (*rig.along(k, 0.845, (0, 0, -0.045)), 0.108)], '#342c45', f'armLow{s}', 26, 0.8, side=(0.7 * k, 0, 0.7), steps=1, round_ends=False, outline=0))
        arms += [tube([(*rig.along(k, 0.7), 0.04), (*rig.along(k, 0.98), 0.042)], red, f'armLow{s}', 14, steps=1)] + fist(rig, k, s, 0.055, red, 1.03)
    # the head
    c, r = (0, 0, 0.715), (0.215, 0.195, 0.165)
    F = skin(c, r, 2.2)
    head = [blob(c, r, lambda x, y, z: tones((deep, red, '#e57a6f'), 0.55 + z / 0.3), 'head', 2.2, 50, 30)]
    for k in (1, -1):
        head += [tube([(0.19 * k, 0.03, 0.72, 0.056), (0.245 * k, 0.055, 0.745, 0.046), (0.3 * k, 0.08, 0.8, 0.004)], red, 'head', 16, 0.4, side=(0, 0.2, 1), steps=4), tube([(0.2 * k, 0.012, 0.72, 0.034), (0.243 * k, 0.034, 0.745, 0.027), (0.28 * k, 0.058, 0.777, 0.003)], deep, 'head', 12, 0.3, side=(0, 0.2, 1), steps=4, outline=0)]
    face = dots(F, 0.079, 0.71, 0.0195, 0.031, color='#2f2230') + blush(F, 0.136, 0.664, '#ec8a68', 0.03, 0.03)
    y0 = F(0, 0.69)
    face.append(tube([(0, y0 + 0.04, 0.705, 0.034), (0, y0 - 0.02, 0.69, 0.042), (0, y0 - 0.1, 0.668, 0.041), (0, y0 - 0.17, 0.668, 0.041), (0, y0 - 0.225, 0.69, 0.037)], lambda x, y, z: tones((red, '#e36c62'), fade(-y, 0.2, 0.42)), 'nose', 24, steps=6))
    tuft = lambda way, bone='head', tone=white, k=0.45: tube(way, tone, bone, 12, k, side=(1, 0, 0), steps=4)
    for k in (1, -1):  # brows of feathers
        for i, (x0, z0, x1, z1, x2, z2, w) in enumerate(((0.03, 0.742, 0.085, 0.768, 0.128, 0.776, 0.021), (0.07, 0.757, 0.12, 0.785, 0.158, 0.802, 0.022), (0.105, 0.766, 0.15, 0.785, 0.182, 0.788, 0.02), (0.09, 0.765, 0.14, 0.762, 0.17, 0.757, 0.016))):
            y = lambda a, b: F(min(a, 0.19), b) - 0.008
            face.append(tube([(x0 * k, y(x0, z0), z0, w * 0.6), (x1 * k, y(x1, z1), z1, w), (x2 * k, y(x2, z2), z2, 0.003)], white, 'head', 12, 0.55, side=(0, 0, 1), steps=4, outline=0.8))
    # a white mane of a beard
    beard = [blob((0, -0.02, 0.605), (0.188, 0.165, 0.078), white, 'head', 2.2, 40, 18, 0.6)]
    rng = random.Random(7)
    for row, (z, reach, long, w, count) in enumerate(((0.665, 0.185, 0.1, 0.04, 22), (0.625, 0.185, 0.095, 0.045, 22), (0.6, 0.155, 0.085, 0.046, 18))):
        for i in range(count):
            a = TAU * (i + 0.5 * (row % 2)) / count
            if row == 0 and abs((a + math.pi) % TAU - math.pi) < 0.72:
                continue
            q = 1 + 0.12 * math.sin(i * 2.7 + row)
            d = Vector((math.sin(a), -math.cos(a), 0))
            p = Vector((d.x * reach, d.y * reach * 0.86, z))
            flare = 0.8 * (1 - fade(z, 0.6, 0.67)) * 0 + (0.55 if row == 0 else 0.28 if row == 1 else 0.05)
            beard.append(tube([(*(p - d * 0.02), w * 0.8), (*(p + d * (0.012 + 0.25 * flare * long) + Vector((0, 0, -long * 0.42 * q))), w), (*(p + d * (flare * long) + Vector((0, 0, -long * q))), 0.004)], (white, '#efe0c8')[(i + row) % 3 == 0], 'beard' if row else 'head', 10, 0.55, side=(d.y, -d.x, 0), steps=4, outline=0.8))
    # black hair and the little hermit's cap
    hat = [mantle(lambda a, e: on(c, r, math.degrees(a), e), lambda a: 50 - 78 * fade(abs((a + math.pi) % TAU - math.pi), 1.15, 1.75), 90, ink, 'head', 0.022, 84, 8, c)]
    hx = [(math.cos(a), math.sin(a)) for a in (TAU * (i + 0.5) / 6 for i in range(6))]
    rim = lambda w, z: [(w * p[0] + (w * q[0] - w * p[0]) * t, w * p[1] + (w * q[1] - w * p[1]) * t, z) for p, q in zip(hx, hx[1:] + hx[:1]) for t in (0, 0.5)]
    for z0, z1, w0, w1, tip, tone in ((0.86, 0.945, 0.135, 0.112, 0.945, ink), (0.945, 0.947, 0.114, 0.112, 1.0, '#45414f')):
        rings = [rim(w0 * 0.97, z0), rim(w0, z0 + 0.004), rim(w1, z1), rim(w1 * 0.55, z1 + (tip - z1) * 0.5)]
        hat.append(Part(*kit._rings(rings, (0, 0, z0), (0, 0, tip)), tone, 'head').move(0, 0.01, 0))
    cord = '#7d5a9c'
    hat += [tube([(*(Vector((0.147 * math.sin(a), 0.01 - 0.147 * math.cos(a), 0.872))), 0.0105) for a in (TAU * i / 40 for i in range(40))], cord, 'head', 10, steps=0, closed=True, side=(0, 0, 1))]
    for y, m, big in ((-0.145, 1, 1.0), (0.165, -1, 1.5)):
        for k in (1, -1):
            hat.append(tube([(0, y, 0.872, 0.008), (0.03 * k * big, y - 0.012 * m, 0.872 + 0.022 * big, 0.0095), (0.056 * k * big, y - 0.008 * m, 0.872 + 0.008 * big, 0.0095), (0.035 * k * big, y - 0.01 * m, 0.872 - 0.014 * big, 0.009), (0, y, 0.868, 0.008)], cord, 'head', 10, steps=5))
            hat.append(tube([(0, y, 0.87, 0.008), (0.018 * k * big, y - 0.012 * m, 0.872 - 0.035 * big, 0.0095), (0.026 * k * big, y - 0.006 * m, 0.872 - (0.045 if m > 0 else 0.085) * big, 0.01)], cord, 'head', 10, steps=3))
        hat.append(blob((0, y - 0.008 * m, 0.872), (0.018, 0.015, 0.018), cord, 'head', seg=14, rows=10))
    # wings
    wings, bones = [], rig.bones()
    feather = lambda i: ('#3a3845', '#454352', '#33313d')[i % 3]
    for k, s in SIDES:
        root = Vector((0.07 * k, 0.17, 0.5))
        bones[f'wing{s}'] = ('spine', tuple(root), (0.22 * k, 0.2, 0.5))
        bones[f'wingtip{s}'] = (f'wing{s}', (0.22 * k, 0.2, 0.5), (0.36 * k, 0.2, 0.26))
        hold = lambda x, y, z, s=s: (lambda t: {f'wing{s}': 1 - t, f'wingtip{s}': t})(fade(abs(x), 0.2, 0.31))
        at_ = lambda t, d=0.0, k=k: Vector(((0.07 + 0.27 * t) * k, 0.185 + d, 0.5 + 0.075 * math.sin(math.pi * min(1, t * 1.15)) - 0.05 * t))
        wings.append(tube([(*at_(t), w) for t, w in ((0, 0.035), (0.3, 0.05), (0.65, 0.05), (1.0, 0.03))], '#3a3845', hold, 16, 0.6, side=(0, 0, 1), steps=4))
        for row, (count, l0, l1, w, d) in enumerate(((8, 0.2, 0.36, 0.05, 0.0), (8, 0.13, 0.22, 0.045, 0.022), (7, 0.075, 0.12, 0.04, 0.042))):
            for i in range(count):
                t = (i + 0.4) / count
                lean = -0.1 + 0.62 * t
                l = l0 + (l1 - l0) * math.sin(math.pi / 2 * min(1, 1.35 * t)) * (1 - 0.25 * fade(t, 0.8, 1))
                e = Vector((math.sin(lean) * k, 0, -math.cos(lean)))
                for m in ((1, -1) if row else (1,)):  # the short ones on both faces
                    a = at_(t, d * m)
                    wings.append(tube([(*a, w * 0.6), (*(a + e * l * 0.5), w), (*(a + e * l * 0.85), w * 0.75), (*(a + e * l), w * 0.12)], feather(i + row), hold, 12, 0.22, side=(-e.z * 1.0, 0, e.x), steps=4, outline=0.8))
    # a fan of one big leaf
    x, y, z = rig.along(-1, 1.03)
    green, vein, wood = '#7f9a66', '#c9d08e', '#c99a63'
    fan = [tube([(x, y, z - 0.1, 0.0135), (x, y, z + 0.12, 0.0135)], wood, 'gripR', 10, steps=1)]
    hub = (0.0, 0.115)
    rimz = []
    for deg, l in ((-128, 0.115), (-88 - 0, 0.0), (-60, 0.165), (-20, 0.21), (20, 0.21), (60, 0.165), (128, 0.115)):
        if l == 0:
            continue
    lobes = [(-112, 0.13), (-62, 0.185), (-20, 0.215), (22, 0.215), (64, 0.185), (113, 0.13)]
    for (a, l), (b, m) in zip(lobes, lobes[1:] + [None and 0 or (180, 0.03)]):
        rimz.append((a, l))
        if b == 180:
            break
        rimz += [(a + (b - a) * 0.22, l * 0.9), (a + (b - a) * 0.5, min(l, m) * 0.6), (a + (b - a) * 0.78, m * 0.9)]
    rimz = [(-165, 0.03), (-135, 0.085)] + rimz + [(135, 0.085), (165, 0.03)]
    pts = [(hub[0] + l * math.sin(math.radians(a)), hub[1] + l * math.cos(math.radians(a))) for a, l in rimz][::-1]
    fan.append(slab(pts, hub, -0.011, 0.011, lambda a, b, h: tones(('#6b8656', green, '#8fa974'), math.hypot(a, h - hub[1]) / 0.2), 'gripR', 0.5, soft=0.01).move(x, y, z))
    for a, l in lobes:
        for m in (1, -1):
            fan.append(tube([(x + q * l * math.sin(math.radians(a)), y - 0.0135 * m - 0.002 * m * (q < 0.4), z + hub[1] + q * l * math.cos(math.radians(a)), w) for q, w in ((0.02, 0.0045), (0.5, 0.0038), (0.88, 0.001))], vein, 'gripR', 6, steps=2, outline=0))
    bones.update(gripR=('handR', (x, y, z), (x, y, z + 0.1)), nose=('head', (0, y0, 0.69), (0, y0 - 0.22, 0.68)), beard=('head', (0, -0.1, 0.63), (0, -0.14, 0.5)), sash=('spine', (0, -0.2, 0.375), (0, -0.2, 0.3)))
    grip, look = (-0.5, -0.5, 0.05), (0.05, -0.2, 0)

    def flap(move, much=0.12, pace=1, spread=0.0, wind=None):
        def pose(t):
            out, a = move(t), TAU * pace * t
            w = spread + much * math.sin(a) + (wind(t) if wind else 0)
            for k, s in SIDES:
                out[f'wing{s}'] = {'turn': (0, -w * 1.1 * k, 0.35 * w * k)}
                out[f'wingtip{s}'] = {'turn': (0, (-0.7 * spread - 0.9 * much * math.sin(a - 0.7)) * k, 0)}
            return out
        return pose
    base = [(n_, f, held(m, R=(grip, look))) for n_, f, m in calm(BIPED, 0.62) + JUMP]
    base = swapped(base, attack=strike(grip, (-0.75, 0.15, 0.7), (0.45, -0.85, 0.05), look, (-0.3, -0.9, 0), (0.9, 0.7, 0), people._sized(attack, 0.7)))
    how = dict(idle=(0.05, 1, 0.0), walk=(0.12, 1, 0.1), attack=(0.1, 1, 0.1, lambda t: 1.1 * pulse(t, 0.05, 0.35, 0.45, 0.8)), hurt=(0.25, 3, 0.3), jump=(0.45, 3, 0.7))
    clips = lively([(n_, f, flap(m, *how[n_])) for n_, f, m in base], beard=(0.05, 0.06, 0.7), nose=(0.03, 0.02, 0.4), sash=(0.1, 0.08, 0.6))
    return {'Trousers': legs, 'Jacket': gown, 'Sleeves': sleeve, 'Hands': arms, 'Head': head, 'Face': face, 'Beard': beard, 'Hat': hat, 'Wings': wings, 'Fan': fan}, bones, clips, None


def shell_vest(skin_, color, dark, rad):
    """An open waistcoat: two fronts and a back that hang loose."""
    from monsters_evening import shell
    parts = []

    def side(k):
        def fn(q, t):
            a = k * (0.36 + 0.95 * q + 0.1 * t)
            z = 0.565 - 0.2 * t
            r = rad(max(0.31, min(z, 0.55))) + 0.018 + 0.03 * t
            return r * math.sin(a), -r * 0.86 * math.cos(a), z + 0.03 * q * (1 - t)
        return fn

    def back(q, t):
        a = 1.2 + (TAU - 2.4) * q
        z = 0.595 - 0.265 * t
        r = rad(max(0.31, min(z, 0.55))) + 0.02 + 0.035 * t
        return r * math.sin(a), -r * 0.86 * math.cos(a), z
    for k in (1, -1):
        parts.append(shell(side(k), 12, 6, 0.014, color, 'spine'))
        for q in (0.35, 0.68):
            parts.append(tube([(*(Vector(side(k)(q, t)) * 1.0 + Vector((math.sin(k), -math.cos(k), 0)) * 0.004), w) for t, w in ((0.35, 0.001), (0.65, 0.0035), (0.95, 0.002))], dark, 'spine', 6, steps=2, outline=0))
    parts.append(shell(back, 30, 6, 0.014, color, 'spine'))
    for k in (1, -1):
        parts.append(tube([(0.075 * k, 0.09, 0.615, 0.03), (0.125 * k, 0.03, 0.592, 0.034), (0.125 * k, -0.05, 0.572, 0.03), (0.075 * k, -0.115, 0.55, 0.02)], color, 'spine', 14, 0.5, side=(1, 0, 0), steps=4, outline=0.8))
    return parts


# ---- the wishing doll -----------------------------------------------------------------------------------------------------------------

def daruma():
    red, gold, cream, ink = '#cf4b44', '#e3ab48', '#f8e6ca', '#46383f'
    rig = Rig(hip=0.11, leg_x=0.155, ankle=0.03, shoulder=(0.42, 0.43), arm=0.12, neck=0.6, top=0.95, eyes=(-0.4, 0.665), arm_y=-0.1)
    body, rows, rad = lathe([(0.045, 0.2), (0.055, 0.29), (0.1, 0.375), (0.2, 0.452), (0.32, 0.482), (0.45, 0.48), (0.58, 0.452), (0.7, 0.4), (0.8, 0.335), (0.88, 0.255), (0.94, 0.16), (0.965, 0.07), (0.97, 0.01)], lambda x, y, z: tones(('#a93a38', red, '#db5d52'), 0.12 + 0.88 * fade(z, 0.05, 0.75) - 0.25 * fade(abs(x), 0.35, 0.48)), depth=0.92, seg=84)
    front = front_of(rows)
    P = at_front(front)
    core = (0, 0, 0.45)
    doll = [body]
    # the face lies in a frame
    rim = []
    for i in range(72):
        a = TAU * i / 72
        ca, sa = math.cos(a), math.sin(a)
        x = 0.352 * math.copysign(abs(ca) ** 0.72, ca)
        z = 0.178 * math.copysign(abs(sa) ** 0.72, sa)
        rim.append((x * (1 - 0.23 * (z / 0.178 + 1) / 2 * 1.0) + 0.0, z + 0.012 * (1 - (x / 0.35) ** 2) * (z < 0)))
    mid = (0, 0.672)
    doll.append(seal(P, mid, [(x * 1.03, z * 1.045) for x, z in rim], '#8f3035', 'spine', 0.003, 8, core))
    doll.append(seal(P, mid, rim, cream, 'spine', 0.007, 8, core))
    face = []
    for k in (1, -1):
        f = lambda way, tone, lift, bone='head': brush(P, [(x * k, z, w) for x, z, w in way], tone, bone, lift, 7, core)
        face += [seal(P, (0.222 * k, 0.612), [(0.07 * math.cos(TAU * i / 24), 0.052 * math.sin(TAU * i / 24)) for i in range(24)], '#f3a88c', 'spine', 0.009, 2, core)]
        # brows like flames
        face += [f([(0.076, 0.7, 0.001), (0.092, 0.735, 0.017), (0.135, 0.755, 0.029), (0.19, 0.772, 0.032), (0.225, 0.8, 0.024), (0.205, 0.833, 0.001)], ink, 0.0135), f([(0.1, 0.735, 0.012), (0.108, 0.77, 0.013), (0.112, 0.797, 0.001)], ink, 0.0125), f([(0.215, 0.78, 0.02), (0.242, 0.815, 0.016), (0.235, 0.845, 0.001)], ink, 0.0125)]
        # moustache on both cheeks
        face += [f([(0.128, 0.565, 0.001), (0.17, 0.549, 0.015), (0.225, 0.543, 0.026), (0.272, 0.563, 0.031), (0.293, 0.607, 0.026), (0.272, 0.64, 0.015), (0.244, 0.633, 0.001)], ink, 0.0135)]
        x, z = 0.142 * k, 0.664
        d = outward(front, x, z)
        p = Vector((x, front(x, z), z))
        q = p + Vector((0.004 * k, 0, 0))
        face += [dab(p + d * 0.004, d, (0.0665, 0.0665, 0.012), '#8a5a44', 'eyes', seg=36, rows=10), dab(p + d * 0.0075, d, (0.0605, 0.0605, 0.0125), '#e6bd7e', 'eyes', seg=36, rows=10), dab(q + d * 0.0165 - Vector((0.004 * k, 0, 0)), d, (0.0505, 0.0505, 0.0095), '#33272f', 'eyes', seg=30, rows=10), dab(q + d * 0.0245 + Vector((-0.015, 0, 0.02)), d, (0.011, 0.011, 0.004), '#fff4e2', 'eyes', seg=12, rows=6)]
    face.append(line([(-0.05, 0.594, 0.0055), (-0.025, 0.596, 0.0078), (0.025, 0.596, 0.0078), (0.05, 0.594, 0.0055)], front, '#3a2b33', 'spine', 0.012))
    # gold on the robe
    around_ = lambda u, z: Vector((rad(z) * math.sin(u), -rad(z) * 0.92 * math.cos(u), z))
    G = lambda way, lift=0.004: brush(lambda u, v: around_(u / 0.45, v), [(u * 0.45, z, w) for u, z, w in way], gold, 'spine', lift, 7, core)
    for mid_ in (0.0, math.pi):
        doll.append(G([(mid_, 0.455, 0.001), (mid_, 0.375, 0.028), (mid_, 0.27, 0.035), (mid_, 0.165, 0.024), (mid_, 0.095, 0.001)]))
        for k in (1, -1):
            for a, w in ((0.36, 0.029), (0.7, 0.027)):
                doll.append(G([(mid_ + k * a * 0.84, 0.45, 0.001), (mid_ + k * a * 1.05, 0.39, w * 0.8), (mid_ + k * a * 1.17, 0.29, w), (mid_ + k * a * 1.08, 0.18, w * 0.75), (mid_ + k * a * 0.86, 0.105, 0.001)]))
    for k in (1, -1):
        for z, l in ((0.74, 1.0), (0.655, 1.05)):
            doll.append(G([(k * (1.02 if z > 0.7 else 1.05), z + 0.035, 0.001), (k * 1.25, z + 0.03, 0.017), (k * 1.5, z - 0.005, 0.021), (k * (1.5 + 0.28 * l), z - 0.07, 0.001)]))
            doll.append(G([(math.pi - k * 0.85, z + 0.035, 0.001), (math.pi - k * 1.02, z + 0.02, 0.016), (math.pi - k * 1.18, z - 0.015, 0.018), (math.pi - k * 1.3, z - 0.07, 0.001)]))
    arms, feet = [], []
    for k, s in SIDES:
        c = Vector(rig.along(k, 0.9))
        arms += [blob(c, (0.07, 0.07, 0.078), '#fbeedc', f'armUp{s}', 2.1, 28, 18), tube([(c.x - 0.02 * k, c.y - 0.055, c.z - 0.055, 0.002), (c.x - 0.012 * k, c.y - 0.066, c.z - 0.028, 0.0055), (c.x - 0.018 * k, c.y - 0.068, c.z - 0.006, 0.002)], '#6a4a48', f'armUp{s}', 6, steps=3, outline=0)]
        x = rig.leg_x * k
        feet.append(blob((x, -0.04, 0.035), (0.092, 0.125, 0.05), '#544249', f'foot{s}', 2.3, 28, 14).bend(on_floor))
    bones = one_body(rig)
    clips = calm(WADDLE, 0.6) + JUMP + [('roll', 20, about_hip(tumble(0.5, ('legUpL', 'legUpR', 'armUpL', 'armUpR'), sink=0.02), 0.11))]

    def rock(t):
        """Daruma never fall over: they rock and come back."""
        out = people.idle(t)
        out['hips'] = {'turn': (0, 0.05 * math.sin(TAU * t), 0), 'move': (0.02 * math.sin(TAU * t), 0, 0)}
        return out
    clips = swapped(clips, idle=rock)
    return {'Doll': doll, 'Face': face, 'Hands': arms, 'Feet': feet}, bones, clips, None


# ---- the raccoon dog ---------------------------------------------------------------------------------------------------------------------

def tanuki():
    fur, cream, dark, deep = '#b98a6c', '#f3d6b3', '#5f4849', '#a0745a'
    rig = Rig(hip=0.13, leg_x=0.14, ankle=0.035, shoulder=(0.25, 0.345), arm=0.2, neck=0.42, top=0.95, eyes=(-0.27, 0.605), arm_y=-0.13)
    coat_ = lambda x, y, z: tones((deep, fur, '#c69a7b'), 0.5 + z / 0.45)
    bc, br = (0, 0, 0.25), (0.355, 0.3, 0.225)
    front = skin(bc, br, 2.2)
    body = [blob(bc, br, coat_, 'spine', 2.2, 56, 32)]
    body += tufts(bc, br, [(a, e, 0.9) for a, e in ((82, -14), (-82, -14), (74, -38), (-74, -38))], fur, 'spine', 0.06, 0.05, 1.15, 0.5)
    P = at_front(front)
    rim = []
    for i in range(64):
        a = TAU * i / 64
        w = 1 + 0.035 * abs(math.sin(8 * a)) * (math.sin(a) < 0.55)
        rim.append((0.215 * w * math.cos(a), 0.195 * w * math.sin(a)))
    body.append(seal(P, (0, 0.235), rim, cream, 'spine', 0.006, 6, bc))
    # head
    c, r = (0, 0, 0.635), (0.315, 0.262, 0.205)
    F = skin(c, r, 2.15)
    H = at_front(F)
    pale = lambda x, y, z: cream if z < -0.055 - 0.05 * fade(y, -0.05, 0.12) and y < 0.1 else tones((deep, fur, '#c69a7b'), 0.5 + z / 0.4)
    head = [blob(c, r, pale, 'head', 2.15, 84, 50)]
    for k in (1, -1):  # cheeks end in points
        for x, z, dx, dz, w, tone in ((0.28, 0.66, 0.07, -0.012, 0.075, fur), (0.275, 0.59, 0.105, -0.012, 0.08, cream), (0.24, 0.525, 0.09, -0.035, 0.07, cream)):
            head.append(tube([((x - 0.06) * k, -0.05, z, w), (x * k, -0.055, z - 0.01, w * 0.9), ((x + dx) * k, -0.05, z + dz, 0.004)], tone, 'head', 14, 0.62, side=(0, 0, 1), steps=4))
            head.append(tube([((x - 0.06) * k, 0.06, z + 0.01, w), (x * k, 0.075, z, w * 0.9), ((x + dx * 0.95) * k, 0.07, z + dz, 0.004)], fur, 'head', 14, 0.62, side=(0, 0, 1), steps=4))
    for i in range(7):  # a bib of fur under the chin
        x = -0.21 + 0.07 * i
        y = -0.215 * math.sqrt(max(0.1, 1 - (x / 0.3) ** 2))
        head.append(tube([(x * 0.95, y + 0.02, 0.505, 0.052), (x, y - 0.02, 0.472, 0.05), (x * 1.04, y - 0.026, 0.418 - 0.01 * (i % 2), 0.005)], cream, 'head', 12, 0.55, steps=4, outline=0.8))
    for i in range(13):
        a = math.radians(105 + 150 * i / 12)
        x, y = 0.285 * math.sin(a), -0.235 * math.cos(a)
        head.append(tube([(x * 0.92, y * 0.92, 0.51, 0.045), (x * 1.05, y * 1.05, 0.47, 0.042), (x * 1.1, y * 1.1, 0.42 - 0.01 * (i % 2), 0.004)], fur, 'head', 12, 0.55, side=(math.cos(a), math.sin(a), 0), steps=4, outline=0.8))
    for k in (1, -1):
        e = (0.225 * k, 0.015, 0.8)
        head += [blob(e, (0.085, 0.045, 0.095), dark, 'head', seg=30, rows=18).turn(0, 0.35 * k, 0, about=e), dab((0.213 * k, -0.034, 0.785), (0, -1, 0.05), (0.047, 0.062, 0.012), cream, 'head', seg=20, rows=8).turn(0, 0.35 * k, 0, about=e)]
    face = []
    for k in (1, -1):
        mask = [(0.118 * k, 0.0)] and [(0.105, 0.028), (0.085, 0.066), (0.035, 0.083), (-0.02, 0.079), (-0.075, 0.053), (-0.1, 0.0), (-0.09, -0.035), (-0.05, -0.05), (0.0, -0.068), (0.05, -0.078), (0.1, -0.06), (0.128, -0.03), (0.12, -0.012), (0.145, 0.002), (0.128, 0.012)]
        soft = smooth_path([(a, b, 0) for a, b in mask + mask[:1]], 4)[:-1, :2]
        face.append(seal(H, (0.142 * k, 0.612), [((a if a < 0.06 else 0.06 + (a - 0.06) * 0.7) * k, b) for a, b in soft][:: 1 if k > 0 else -1], dark, 'head', 0.007, 4, c))
        face.append(patch((0.115 * k, 0.727), oval(0.042, 0.022), F, cream, 'head', 0.006))
        x, z = 0.112 * k, 0.607
        d = outward(F, x, z)
        p = Vector((x, F(x, z), z))
        face += [dab(p + d * 0.006, d, (0.0465, 0.0465, 0.01), '#e3bd86', 'eyes', seg=30, rows=10), dab(p + d * 0.0145, d, (0.0395, 0.0395, 0.0075), '#3a2b30', 'eyes', seg=26, rows=10), dab(p + d * 0.0205 + Vector((-0.012, 0, 0.015)), d, (0.0095, 0.0095, 0.003), '#fff4e2', 'eyes', seg=12, rows=6)]
    mz = 0.555
    y0 = F(0, mz)
    face.append(blob((0, y0 + 0.012, mz - 0.005), (0.074, 0.048, 0.052), cream, 'head', 2.0, 30, 18, 0.0))
    M = skin((0, y0 + 0.012, mz - 0.005), (0.074, 0.048, 0.052))
    face.append(blob((0, y0 - 0.036, mz + 0.017), (0.023, 0.014, 0.0145), '#3a2b30', 'head', 2.3, 18, 10, 0.5))
    face += [line([(0, mz + 0.004, 0.0035), (0, mz - 0.014, 0.0042)], M, '#3a2b30', 'head', 0.003, steps=1), line([(-0.026, mz - 0.03, 0.003), (-0.012, mz - 0.017, 0.0046), (0, mz - 0.013, 0.0046), (0.012, mz - 0.017, 0.0046), (0.026, mz - 0.03, 0.003)], M, '#3a2b30', 'head', 0.003)]
    # the leaf with which it plays its tricks
    scarlet, vein = '#dd5a43', '#f3a45f'
    tips = [(180, 0.13), (131, 0.105), (80, 0.135), (33, 0.115), (-33, 0.115), (-80, 0.135), (-131, 0.105)]
    rimz = []
    for (a, l), (b, m) in zip(tips, tips[1:] + [(-180, 0.13)]):
        g = b - a
        rimz += [(a, l), (a + g * 0.13, l * 0.8), (a + g * 0.22, l * 0.8), (a + g * 0.3, l * 0.62), (a + g * 0.5, 0.062 if a != 33 else 0.045), (b - g * 0.3, m * 0.62), (b - g * 0.22, m * 0.8), (b - g * 0.13, m * 0.8)]
    pts = [(l * math.sin(math.radians(a)), l * math.cos(math.radians(a))) for a, l in rimz]
    leaf_ = [slab(pts, (0, 0), -0.009, 0.009, lambda a, b, h: tones(('#e8714f', scarlet, '#c9473a'), math.hypot(a, h) / 0.13), 'leaf', 0.4, soft=0.004)]
    leaf_ += [tube([(q * l * math.sin(math.radians(a)), -0.0125, q * l * math.cos(math.radians(a)), w) for q, w in ((0.0, 0.004), (0.5, 0.0032), (0.85, 0.001))], vein, 'leaf', 6, steps=2, outline=0) for a, l in tips]
    leaf_.append(tube([(0, 0, 0.0, 0.0085), (0.012, 0.0, 0.055, 0.0085), (0.03, 0.0, 0.1, 0.0085), (0.062, 0.0, 0.125, 0.011)], '#b8463a', 'leaf', 10, steps=5))
    for p in leaf_:
        p.turn(-0.95, 0, 0).turn(0, 0.12, 0).move(0.012, -0.115, 0.845)
    arms = []
    for k, s in SIDES:
        reach = [(0.255 * k, -0.17, 0.345, 0.06), (0.225 * k, -0.245, 0.318, 0.069), (0.175 * k, -0.305, 0.292, 0.069), (0.135 * k, -0.325, 0.28, 0.057)]
        arms.append(tube(reach, dark, f'armUp{s}', 24, steps=5, side=(0, 0, 1)))
    feet = []
    for k, s in SIDES:
        x = rig.leg_x * k
        feet.append(blob((x, -0.09, 0.038), (0.088, 0.115, 0.05), dark, f'foot{s}', 2.3, 28, 14).bend(on_floor))
        feet += [line([(x + d, 0.05, 0.002), (x + d, 0.032, 0.0042), (x + d, 0.014, 0.002)], skin((x, -0.09, 0.038), (0.088, 0.115, 0.05), 2.3), '#3c2c30', f'foot{s}', 0.002, steps=2) for d in (-0.025, 0.025)]
    way = [(0.03, 0.2, 0.12, 0.075), (0.08, 0.34, 0.13, 0.125), (0.13, 0.435, 0.225, 0.162), (0.15, 0.45, 0.35, 0.16), (0.14, 0.42, 0.46, 0.115), (0.13, 0.4, 0.525, 0.045)]
    fine = smooth_path(way, 8)

    sway = lambda x, y, z: (lambda t: {'tail1': 1 - t, 'tail2': t})(fade(z, 0.2, 0.36))
    tail = [tube(way, '#cda182', sway, 40, steps=8, side=(1, 0, 0))]
    n = len(fine) - 1
    for a, b in ((0.2, 0.35), (0.52, 0.68), (0.88, 1.0)):
        tail.append(tube([(x, y, z, r * 1.015 + 0.002) for x, y, z, r in fine[round(a * n):round(b * n) + 1]], dark, sway, 40, steps=0, side=(1, 0, 0), round_ends=b == 1.0, outline=0.4))
    bones = one_body(rig, eyes=('head', (0, -0.26, 0.607), (0, -0.26, 0.667)), tail1=('spine', (0.03, 0.22, 0.13), (0.13, 0.43, 0.24)), tail2=('tail1', (0.13, 0.43, 0.24), (0.14, 0.42, 0.5)), leaf=('head', (0.01, -0.09, 0.84), (0.01, -0.09, 0.95)))
    for k, s in SIDES:
        bones[f'armUp{s}'] = ('spine', (0.27 * k, -0.15, 0.35), (0.19 * k, -0.28, 0.3))
        for b in ('armLow', 'hand'):
            bones.pop(f'{b}{s}')

    def drum(t):
        """Pats its belly like a drum."""
        out = people.idle(t)
        for k, s in SIDES:
            beat = max(0, math.sin(2 * TAU * t + (0 if k > 0 else math.pi)))
            out[f'armUp{s}'] = {'turn': (0.35 * beat, 0, -0.35 * beat * k)}
        out['spine'] = {'size': flat(0.012 * math.sin(4 * TAU * t))}
        return out

    def paws_(move, much=0.45):
        def pose(t):
            out = move(t)
            for s in 'LR':
                a = out.get(f'armUp{s}', {}).get('turn', (0, 0, 0))
                out[f'armUp{s}'] = {'turn': (a[0] * much, 0, 0)}
            return out
        return pose
    clips = lively(swapped([(n_, f, paws_(m)) for n_, f, m in STEADY], idle=drum), tail1=(0.05, 0.14, 0.4), tail2=(0.05, 0.16, 1.2), leaf=(0.1, 0.12, 0.7))
    clips.append(('roll', 20, about_hip(tumble(0.42, ('tail1', 'leaf', 'legUpL', 'legUpR'), sink=0.02), 0.13)))
    return {'Body': body, 'Head': head, 'Face': face, 'Leaf': leaf_, 'Arms': arms, 'Feet': feet, 'Tail': tail}, bones, clips, None


# ---- the chief of the kappa ------------------------------------------------------------------------------------------------------------------

def kawataro():
    green, deep, light, belly = '#a3b36f', '#83955a', '#b6c383', '#f6e2c4'
    leafy, leaf_dark = '#6b8256', '#52683f'
    violet, violet_dark, print_ = '#8b6cae', '#5f4684', '#d9c3dd'
    rig = Rig(hip=0.2, leg_x=0.135, ankle=0.06, shoulder=(0.17, 0.485), arm=0.36, neck=0.55, top=1.0, eyes=(-0.22, 0.72))
    tone = lambda z0, z1: (lambda x, y, z: tones((deep, green, light), 0.1 + 0.8 * (z - z0) / (z1 - z0)))
    trunk, rows, rad = lathe([(0.12, 0.09), (0.13, 0.17), (0.2, 0.225), (0.3, 0.24), (0.4, 0.222), (0.5, 0.18), (0.56, 0.13), (0.6, 0.07)], tone(0.1, 0.6), depth=0.84, seg=54)
    front, skin_ = front_of(rows), round_about(rad, 0.84)
    body = [trunk, patch((0, 0.33), oval(0.157, 0.198, 2.15), front, belly, 'spine', 0.004, 6, 44)]
    # head
    c, r = (0, 0, 0.7), (0.252, 0.212, 0.165)
    F = skin(c, r, 2.25)
    head = [blob(c, r, lambda x, y, z: tones((deep, green, light), 0.55 + z / 0.3), 'head', 2.25, 50, 30)]
    face = dots(F, 0.124, 0.715, 0.028, 0.0385, color='#2c2a3c') + blush(F, 0.176, 0.655, '#e5a386', 0.035, 0.03)
    y0 = F(0, 0.655)
    lift = lambda x, y, z: (x, y, z + 0.03 * (1 - min(1, abs(x) / 0.1) ** 1.5) * fade(-(y - y0), -0.05, 0.05) - 0.014 * fade(-(y - y0), 0.02, 0.1))
    beak = [blob((0, y0 - 0.028, 0.648), (0.103, 0.085, 0.024), '#f0bd55', 'head', 2.2, 40, 16).bend(lift), blob((0, y0 - 0.022, 0.627), (0.082, 0.07, 0.017), '#dfa443', 'head', 2.2, 34, 12)]
    beak += [dab((0.02 * k, y0 - 0.05, 0.698), (0.15 * k, -0.7, 1), (0.0045, 0.007, 0.003), '#8a5a28', 'head', seg=10, rows=6) for k in (1, -1)]
    # a collar of leaves and the bowl with its water
    crown_ = []
    for row, (count, z0, r0, r1, z1, w) in enumerate(((11, 0.872, 0.13, 0.268, 0.752, 0.068), (11, 0.888, 0.13, 0.262, 0.815, 0.062))):
        for i in range(count):
            a = TAU * (i + 0.5 * row) / count
            d = Vector((math.sin(a), -math.cos(a) * 0.86, 0))
            n_ = Vector((math.cos(a), math.sin(a), 0))
            stop = 1 + 0.05 * math.sin(i * 2.6)
            low = z1 + 0.02 * (abs(math.sin(a)) < 0.45) * (1 - row)
            crown_.append(tube([(*(d * r0 + Vector((0, 0, z0))), w * 0.6), (*(d * (r0 + (r1 - r0) * 0.55) + Vector((0, 0, z0 - (z0 - low) * 0.22))), w), (*(d * (r0 + (r1 - r0) * 0.9) + Vector((0, 0, z0 - (z0 - low) * 0.62))), w * 0.72), (*(d * r1 * stop + Vector((0, 0, low))), 0.004)], (leafy, '#758c5e', '#627a4e')[(i + row) % 3], 'head', 14, 0.25, side=tuple(n_), steps=5))
            crown_.append(tube([(*(d * (r0 + (r1 - r0) * q) * 1.0 + Vector((0, 0, z0 - (z0 - low) * h + 0.0165)) + d * 0.006), v) for q, h, v in ((0.35, 0.1, 0.002), (0.65, 0.33, 0.0042), (0.92, 0.7, 0.0015))], leaf_dark, 'head', 6, steps=2, outline=0))
    dz = 0.93
    bowl = [loft([(0.87, 0, 0, 0.12, 0.105), (0.885, 0, 0, 0.17, 0.148), (dz - 0.01, 0, 0, 0.2, 0.172), (dz + 0.004, 0, 0, 0.2, 0.172), (dz + 0.004, 0, 0, 0.175, 0.15), (dz - 0.012, 0, 0, 0.17, 0.145)], '#94a565', 'head', seg=52), hoop((0, 0, dz), (0.193, 0.166), 0.0165, '#a7b777', 'head', seg=52)]
    water = [can(0, 0, dz - 0.02, dz + 0.004, 1, 1, '#8fc6e2', 'splash', 0.002, 48, 0).bend(lambda x, y, z: (x * 0.176, y * 0.151, z))]
    for q, w, tone_ in ((0.72, 0.0032, '#d6eef7'), (0.4, 0.0032, '#d6eef7')):
        for a0, a1 in ((0.3, 2.4), (2.9, 5.2)):
            water.append(tube([(0.176 * q * math.cos(a), 0.151 * q * math.sin(a), dz + 0.0045, w * (0.4 + 0.6 * math.sin(math.pi * i / 14))) for i, a in enumerate(a0 + (a1 - a0) * i / 14 for i in range(15))], tone_, 'splash', 6, steps=0, outline=0))
    # the shell
    sc, sr = (0, 0.135, 0.36), (0.255, 0.155, 0.255)
    shell_ = [blob(sc, sr, leaf_dark, 'spine', 2.1, 50, 28), blob((0, 0.11, 0.36), (0.268, 0.055, 0.268), '#7f9462', 'spine', 2.1, 50, 14)]
    plate = lambda a, e, w, h: [dab_on(sc, sr, a, e, (w, h, 0.02), '#5f7750', 'spine', 0.0, outline=0.4, p=2.7, seg=20, rows=10), dab_on(sc, sr, a, e, (w * 0.8, h * 0.8, 0.0215), '#6f885c', 'spine', 0.002, p=2.7, seg=18, rows=8)]
    for a, e, w, h in ((180, 0, 0.088, 0.073), (180, 40, 0.08, 0.066), (180, -40, 0.08, 0.066), (143, 20, 0.075, 0.07), (-143, 20, 0.075, 0.07), (143, -20, 0.075, 0.07), (-143, -20, 0.075, 0.07), (180, 72, 0.075, 0.045), (180, -72, 0.075, 0.045), (118, 42, 0.05, 0.06), (-118, 42, 0.05, 0.06), (118, -42, 0.05, 0.06), (-118, -42, 0.05, 0.06), (114, 0, 0.05, 0.066), (-114, 0, 0.05, 0.066)):
        shell_ += plate(a, e, w, h)
    # the sash goes around everything
    band = lambda a, z: (lambda p, q: q if a % TAU > 1.45 and a % TAU < TAU - 1.45 else p)(skin_(a, z), _outer(sc, sr, skin_, a, z))
    belt = [mantle(band, lambda a: 0.27, 0.4, violet, 'spine', 0.02, 90, 5, (0, 0.06, 0.33), end=0.375)]
    over = lambda u, v: (lambda p: p + Vector((math.sin(u), -math.cos(u), 0)) * 0.0215)(Vector(band(u, v)))
    n = 15
    belt += seigaiha(over, [(TAU / n * (i + 0.5 * (j % 2)), 0.33 - j * 0.028) for j in range(3) for i in range(n)], 0.05, 'spine', None, print_, (0.9, 0.5), 0.07, (0, 0.05, 0.33), 0.275, 0.003, 1 / 0.24, TAU)
    kx = 0.075
    ky = front(kx, 0.33) - 0.045
    knot = [blob((kx, ky, 0.342), (0.043, 0.03, 0.045), violet, 'sash', 2.3, 24, 14), tube([(kx - 0.015, ky - 0.03, 0.365, 0.002), (kx, ky - 0.032, 0.345, 0.0045), (kx - 0.005, ky - 0.028, 0.318, 0.002)], violet_dark, 'sash', 6, steps=3, outline=0)]
    for dx, dz_, w in ((-0.085, -0.17, 0.052), (0.085, -0.195, 0.055)):
        way = [(kx + dx * 0.1, ky + 0.004, 0.325, 0.03), (kx + dx * 0.55, ky - 0.012, 0.325 + dz_ * 0.45, w * 0.85), (kx + dx, ky - 0.002, 0.325 + dz_, w)]
        knot.append(tube(way, violet, 'sash', 16, 0.24, side=(1, 0, -0.35 * math.copysign(1, dx)), steps=5, round_ends=False))
        end = Vector((kx + dx * 0.88, ky - 0.0215, 0.325 + dz_ * 0.82))
        slope = dx * 0.35
        for qx, qz in ((-0.022, -0.012), (0.022, -0.012), (0.0, 0.016)):
            for q in (0.022, 0.012):
                knot.append(tube([(end.x + qx + q * math.cos(a), end.y - 0.001, end.z + qz + q * math.sin(a) + slope * qx, 0.0022) for a in (math.pi * i / 8 for i in range(9))], print_, 'sash', 6, steps=0, outline=0))
    # arms and legs with webbed hands and feet
    arms = rig.arms(tone(0.2, 0.5), ((-0.2, 0.06), (0.15, 0.072), (0.5, 0.068), (0.85, 0.056), (0.96, 0.05)))
    legs = rig.leg_tubes(tone(0.0, 0.26), 0.25, 0.07, 0.1, 0.07, 20)
    for k, s in SIDES:
        x, y, z = rig.along(k, 1.0)
        d = Vector((k, 0, -1)).normalized()
        side = Vector((k, 0, 1)).normalized()
        arms.append(blob((x, y, z), (0.052, 0.04, 0.052), green, f'hand{s}', seg=20, rows=12, outline=0.7))
        for q in (-0.75, 0, 0.75):
            e = (d + side * q * 0.75).normalized()
            p = Vector((x, y, z))
            arms.append(tube([(*p, 0.034), (*(p + e * 0.055), 0.0285), (*(p + e * 0.1), 0.006)], green, f'hand{s}', 12, 0.65, side=tuple(side), steps=3))
        fx = rig.leg_x * k
        legs.append(blob((fx, -0.03, 0.038), (0.082, 0.1, 0.042), green, f'foot{s}', 2.2, 24, 12).bend(on_floor))
        for q in (-1, 0, 1):
            legs.append(tube([(fx + q * 0.03, -0.055, 0.03, 0.036), (fx + q * 0.066, -0.125 + 0.018 * abs(q), 0.024, 0.029), (fx + q * 0.085, -0.17 + 0.03 * abs(q), 0.014, 0.006)], green, f'foot{s}', 12, 0.7, side=(1, 0, 0), steps=3).bend(on_floor))
    bones = one_body(rig, eyes=('head', (0, -0.21, 0.715), (0, -0.21, 0.775)), splash=('head', (0, 0, dz), (0, 0, dz + 0.1)), sash=('spine', (kx, ky, 0.345), (kx, ky, 0.2)))

    def sumo(t):
        """Kappa love wrestling: one leg goes up and comes down with a bang."""
        out = people._sized(waddle, 0.75)(t)
        return out

    def slosh(move, much=1.0):
        def pose(t):
            out, a = move(t), TAU * t
            out['splash'] = {'turn': (0.05 * much * math.sin(2 * a), 0.06 * much * math.cos(2 * a), 0.3 * math.sin(a))}
            return out
        return pose
    base = swapped(calm(BIPED, 0.62) + JUMP, walk=sumo)
    clips = lively([(n_, f, slosh(m, 0.4 if n_ == 'idle' else 1)) for n_, f, m in base], sash=(0.1, 0.09, 0.6))
    return {'Body': body, 'Head': head, 'Face': face, 'Beak': beak, 'Leaves': crown_, 'Bowl': bowl, 'Water': water, 'Shell': shell_, 'Sash': belt + knot, 'Arms': arms, 'Legs': legs}, bones, clips, None


def _outer(sc, sr, skin_, a, z):
    """Where the shell or the body ends at an angle, whichever is further out."""
    d = Vector((math.sin(a), -math.cos(a), 0))
    grow = 1.06
    # distance along d from the middle of the body to the shell
    k = 1 - ((z - sc[2]) / (sr[2] * grow)) ** 2
    A = (d.x / (sr[0] * grow)) ** 2 + (d.y / (sr[1] * grow + 0.012)) ** 2
    B = -2 * d.y * sc[1] / (sr[1] * grow + 0.012) ** 2
    C = (sc[1] / (sr[1] * grow + 0.012)) ** 2 - k
    disc = B * B - 4 * A * C
    far = (-B + math.sqrt(disc)) / (2 * A) if disc > 0 else 0
    p = Vector(skin_(a, z))
    return Vector((d.x * far, d.y * far, z)) if far > math.hypot(p.x, p.y) else p


MODELS = {
    'oni': monster('oni', 'Oni with the thunder club', oni, 2.25, 0.62),
    'tengu': monster('tengu', 'Tengu, master of the wind', tengu, 2.3, 0.52),
    'daruma': monster('daruma', 'Daruma, who never falls over', daruma, 2.05, 0.65),
    'tanuki': monster('tanuki', 'Tanuki with the trick leaf', tanuki, 2.1, 0.62),
    'kawataro': monster('kawataro', 'Kawataro, chief of the kappa', kawataro, 2.25, 0.62),
}
