# Author: Vu Le Minh
"""Bosses from the kitchen, and the mountain on every postcard: Takoyaki, Tokkuri, Fuji, Ramen, Taiyaki and Onigiri."""
from bosses_parts import *  # noqa: F403

NAVY = '#2b2850'


# ---- the octopus ball ---------------------------------------------------------------------------------------------------

def takoyaki():
    c, r = (0, 0, 0.52), (0.44, 0.42, 0.395)
    front, place = skin(c, r), ball(c, r)
    dough = lambda x, y, z: tones(('#d48f42', '#ecb35c', '#f8cc7c', '#fbd890'), 0.5 + 0.62 * z / r[2] + 0.06 * math.sin(9 * x + 4 * y) - 0.12 * fade(abs(x), 0.25, 0.44))
    body = [blob(c, r, dough, 'hips', 2.0, 80, 44)]
    for u, v, w, h, s, tone in ((-0.27, 0.25, 0.07, 0.045, 1, '#e09c42'), (0.3, 0.26, 0.08, 0.05, 2, '#e09c42'), (0.62, 0.42, 0.1, 0.09, 3, '#dd9a42'), (0.78, 0.3, 0.09, 0.06, 4, '#cf8436'), (-0.68, 0.36, 0.1, 0.08, 5, '#dd9a42'), (1.1, 0.34, 0.11, 0.07, 6, '#e09c42'), (1.35, 0.5, 0.08, 0.06, 7, '#dd9a42'), (-1.1, 0.42, 0.11, 0.08, 8, '#e09c42'), (0.05, 0.19, 0.08, 0.03, 9, '#d98f3c')):
        body.append(island(place, u, v, w, h, tone, 'hips', s, 0.25, 0.003))
    # sauce, mayonnaise, seaweed
    sauce = '#7c3527'
    top = lambda a, e: on(c, r, math.degrees(a), e)
    coat_ = [mantle(top, tongues(8, 5, 25, 3, 1, 0.33, 0.55, True), 90, lambda x, y, z: tones(('#6a2b22', sauce, '#8c4030'), (z - 0.5) / 0.4), 'head', 0.02, 170, 9, c)]
    grow = [v + 0.02 for v in r]
    for a, e, w, h in ((-62, 12, 0.02, 0.035), (-52, 17, 0.012, 0.02), (8, 21, 0.03, 0.014), (30, 24, 0.018, 0.01), (60, 10, 0.013, 0.03), (120, 18, 0.03, 0.016), (175, 22, 0.03, 0.015), (-130, 14, 0.02, 0.03), (-30, 22, 0.012, 0.008), (66, 22, 0.012, 0.018)):
        coat_.append(dab_on(c, grow, a, e, (w, h, 0.004), '#d9a394', 'head', seg=14, rows=6))
    lid = lambda x, y, up=0.0: (x, y, c[2] + grow[2] * math.sqrt(max(0.02, 1 - (x / grow[0]) ** 2 - (y / grow[1]) ** 2)) + up)
    zig = [(-0.345, -0.05), (-0.31, -0.2), (-0.21, -0.17), (-0.17, 0.13), (-0.1, 0.12), (-0.06, -0.27), (0.02, -0.28), (0.06, 0.12), (0.12, 0.17), (0.17, -0.21), (0.25, -0.22), (0.27, 0.05), (0.34, 0.0)]
    fine = smooth_path([(x, y, 0) for x, y in zig], 9)[:, :2]
    ends = lambda i: min(1, 0.45 + 0.12 * min(i, len(fine) - 1 - i))
    coat_.append(tube([(*lid(x, y, 0.004), 0.029 * ends(i)) for i, (x, y) in enumerate(fine)], '#f8e8cd', 'head', 16, 0.75, side=(0, 0, 1), steps=0))
    coat_.append(tube([(*lid(x - 0.007, y, 0.0245), 0.0055) for x, y in fine[7:-7]], '#fffaf0', 'head', 6, steps=0, outline=0))
    rng = random.Random(6)
    for i in range(62):
        a, q = rng.uniform(0, TAU), 0.36 * math.sqrt(rng.random())
        p = Vector(lid(q * math.cos(a), q * math.sin(a), 0.008 + 0.022 * rng.random()))
        w = rng.uniform(0.009, 0.017)
        coat_.append(box((0, 0, 0), (w * 2, w * 1.7, 0.012), ('#4c6b3c', '#3d5a35', '#5f7d49')[i % 3], 'head', 0.004, 0.5).turn(rng.uniform(1.2, 1.9) - 1.57 + 0.9 * math.sin(a) * q / 0.4, -0.9 * math.cos(a) * q / -0.4, rng.uniform(0, 3)).move(*p))
    a, b = Vector((0.21, 0.0, 0.8)), Vector((0.38, 0.02, 1.07))
    way = lambda t, w: (*(a + (b - a) * t), w)
    pick = [tube([way(0, 0.017), way(0.8, 0.0165)], '#e8c18c', 'pick', 14, steps=1), tube([way(0.8, 0.0135), way(0.9, 0.0135)], '#8a5a38', 'pick', 12, steps=1, outline=0.6), tube([way(0.84, 0.0165), way(0.87, 0.0165)], '#e8c18c', 'pick', 12, steps=1, outline=0.6), blob(b, (0.029, 0.029, 0.029), '#f0cf9f', 'pick', seg=16, rows=10)]
    face = dots(front, 0.152, 0.53, 0.037, 0.054, color=NAVY) + blush(front, 0.262, 0.44, '#f19a78', 0.061, 0.06, 'hips')
    face += smirk(front, 0.062, 0.487, 0.1, 0.0085, bone='hips', color=NAVY)
    # arms of an octopus
    pink, sucker = '#e2807a', '#fbdcc0'
    arms, bones = [], {'root': (None, (0, 0, 0), (0, 0, 0.1)), 'hips': ('root', (0, 0, 0), (0, 0, 0.4)), 'head': ('hips', (0, 0, 0.6), (0, 0, 0.9)), 'pick': ('head', tuple(a), tuple(b)), 'eyes': ('hips', (0, -0.4, 0.53), (0, -0.4, 0.59))}
    sway = {}
    for i, (deg, bend) in enumerate(((21, 17), (-21, -17), (78, -10), (-78, 10), (152, -17), (-152, 17))):
        at_ = lambda d, q, z: Vector((q * math.sin(math.radians(d)), -q * math.cos(math.radians(d)), z))
        way = [(0.26, 0.0, 0.255, 0.07), (0.335, 0.05, 0.205, 0.1), (0.375, 0.25, 0.14, 0.1), (0.4, 0.65, 0.083, 0.078), (0.425, 1.1, 0.058, 0.05), (0.45, 1.5, 0.07, 0.025)]
        pts = [(*at_(deg + bend * f, q, z), w) for q, f, z, w in way]
        name = f'arm{i}'
        hold = lambda x, y, z, n=name: (lambda t: {n: 1 - t, f'{n}tip': t})(fade(math.hypot(x, y), 0.4, 0.52))
        arms.append(tube(pts, lambda x, y, z: tones(('#c9625f', pink, '#eb958a'), z / 0.24), hold, 26, steps=8, side=(0, 0, 1)))
        for t, w in ((2.05, 0.031), (2.95, 0.026), (3.85, 0.017)):
            j = int(t)
            q = Vector(pts[j][:3]).lerp(Vector(pts[j + 1][:3]), t - j)
            r_ = pts[j][3] + (pts[j + 1][3] - pts[j][3]) * (t - j)
            out = Vector((q.x, q.y, 0)).normalized()
            n = (out * 0.8 + Vector((0, -0.55 if abs(deg) < 100 else 0.55, 0.28))).normalized()
            p = q + n * r_ * 0.98
            arms += [dab(p, n, (w, w, 0.007), sucker, hold, seg=16, rows=6), dab(p + n * 0.004, n, (w * 0.45, w * 0.45, 0.006), pink, hold, seg=12, rows=6)]
        d = at_(deg, 1, 0)
        bones[name] = ('hips', tuple(at_(deg, 0.26, 0.24)), tuple(Vector(pts[3][:3])))
        bones[f'{name}tip'] = (name, tuple(Vector(pts[3][:3])), tuple(Vector(pts[5][:3])))
        sway[name] = d

    def wriggle(move, much=1.0, pace=1, fold_=0.0):
        """The arms wave one after the other."""
        def pose(t):
            out = move(t)
            for i, (n, d) in enumerate(sway.items()):
                a_, b_ = (much * 0.13 * math.sin(TAU * pace * t + i * 2.1 - q) for q in (0, 1))
                out[n] = {'turn': (d.y * a_, -d.x * a_, 0)}
                out[f'{n}tip'] = {'turn': (d.y * (b_ * 2 + 0.1), -d.x * (b_ * 2 + 0.1), 0)}
            return out
        return pose
    moves = dict(idle=(0.7, 1), walk=(1.8, 1), attack=(1.8, 2), hurt=(2.2, 3), jump=(2.2, 1))
    clips = [(n, f, wriggle(m, *moves[n])) for n, f, m in BLOB + BLOB_JUMP] + [('roll', 20, tumble(0.52, ('pick', *sway), sink=0.1))]
    return {'Ball': body, 'Face': face, 'Sauce': coat_, 'Pick': pick, 'Arms': arms}, bones, clips, None


# ---- the bottle -------------------------------------------------------------------------------------------------------------

def tokkuri():
    clay, blue = '#f4e3cb', '#6b82ad'
    rig = Rig(hip=0.12, leg_x=0.115, ankle=0.045, neck=0.6, top=0.95, eyes=(-0.33, 0.52))
    inner = lambda x, y, z: '#7c7f95' if z > 0.8 and math.hypot(x, y) < 0.118 else tones(('#dcc3a0', clay, '#f8ebd7'), 0.25 + 0.75 * fade(z, 0.08, 0.3) - 0.35 * fade(abs(x), 0.2, 0.34) * (z < 0.7))
    body, rows, rad = lathe([(0.082, 0.12), (0.09, 0.21), (0.14, 0.285), (0.24, 0.335), (0.34, 0.345), (0.46, 0.32), (0.58, 0.262), (0.68, 0.193), (0.76, 0.142), (0.84, 0.122), (0.9, 0.132), (0.95, 0.156), (0.975, 0.16), (0.982, 0.146), (0.965, 0.122), (0.9, 0.103), (0.82, 0.1), (0.81, 0.03)], inner, seg=88, steps=6)
    pot, front, skin_ = [body], front_of(rows), round_about(rad)
    for a in (0.55, 0.8):
        pot.append(tube([(rad(z) * math.sin(-a), -rad(z) * math.cos(-a), z, w) for z, w in ((0.62, 0.002), (0.66, 0.008), (0.7, 0.002))], '#fffaf0', 'spine', 6, steps=3, outline=0))
    # waves all around
    R, n, core = 0.135, 8, (0, 0, 0.35)
    step = TAU / n
    waves = [(step * (i + 0.5 * (j % 2)) + 0.0, 0.205 - j * R * 0.55) for j in range(2) for i in range(n)]
    pot += seigaiha(skin_, waves, R, 'spine', blue, '#ece4d6', (0.78, 0.45), 0.075, core, 0.09, wide=1 / 0.335, wrap=TAU)
    for a, k in ((-0.98, 1), (0.98, -1), (math.pi - 0.75, 1), (math.pi + 0.75, -1)):  # breakers and spray
        u = lambda x: a + k * x / 0.335
        pot.append(_curl_wave(skin_, [(u(-0.11), 0.2, 0.045), (u(-0.12), 0.31, 0.036), (u(-0.065), 0.402, 0.031), (u(0.022), 0.4, 0.03), (u(0.058), 0.345, 0.024), (u(0.022), 0.308, 0.016), (u(-0.006), 0.322, 0.006)], blue, core))
        for x, z, q in ((0.118, 0.39, 0.0135), (0.155, 0.35, 0.0145)):
            pot.append(seal(skin_, (u(x), z), [(q / 0.335 * math.cos(TAU * i / 14), q * math.sin(TAU * i / 14)) for i in range(14)], blue, 'spine', 0.004, 1, core))
    face = shut(front, 0.127, 0.503, 0.052, 0.04, 0.0095, NAVY)
    face += blush(front, 0.208, 0.448, '#f3a189', 0.052, 0.045, 'spine')
    face += smirk(front, 0.049, 0.482, 0.08, 0.0072, color=NAVY)
    red, dark = '#d1554f', '#9c3438'
    cz, cr = 0.748, 0.162
    ring = [(cr * math.sin(TAU * i / 24), -cr * math.cos(TAU * i / 24), cz) for i in range(25)]
    cord = twine(ring, 0.027, red, dark, 'spine', 14, steps=5)
    kx, ky = 0.118, -0.135
    cord.append(blob((kx, ky, cz), (0.034, 0.03, 0.034), red, 'spine', seg=18, rows=12))
    cord += twine([(kx, ky, cz), (kx + 0.05, ky - 0.03, cz + 0.06), (kx + 0.13, ky - 0.03, cz + 0.085), (kx + 0.155, ky - 0.02, cz + 0.045), (kx + 0.1, ky - 0.02, cz + 0.0), (kx, ky, cz - 0.005)], 0.018, red, dark, 'bow', 6)
    cord += twine([(kx, ky, cz), (kx - 0.04, ky - 0.03, cz - 0.03), (kx - 0.035, ky - 0.04, cz - 0.085), (kx + 0.005, ky - 0.04, cz - 0.09), (kx + 0.02, ky - 0.03, cz - 0.04), (kx + 0.005, ky, cz)], 0.0175, red, dark, 'bow', 5)
    for x, y, z in ((0.225, -0.21, 0.565), (0.292, -0.16, 0.59)):
        cord += twine([(kx, ky - 0.01, cz - 0.005), ((kx + x) / 2 + 0.012, (ky + y) / 2 - 0.02, (cz + z) / 2 + 0.018), (x, y - 0.01, z)], 0.0135, red, dark, 'cord', 5)
        cord += tassel(x, y - 0.01, z + 0.015, 0.13, 0.036, red, dark, 'cord')
    feet = [_banded(k, s, rig, clay, blue) for k, s in SIDES]
    bones = one_body(rig, bow=('spine', (kx, ky, cz), (kx + 0.1, ky, cz + 0.05)), cord=('spine', (kx, ky, cz), (0.26, -0.19, 0.58)))
    clips = lively(STEADY, bow=(0.05, 0.08, 0.4), cord=(0.12, 0.14, 0.9))
    return {'Bottle': pot, 'Face': face, 'Cord': cord, 'Feet': feet}, bones, clips, None


def _curl_wave(place, way, color, core):
    scaled = lambda u, v: place(u / 0.335, v)
    return brush(scaled, [(u * 0.335, v, w) for u, v, w in way], color, 'spine', 0.0045, 8, core)


def _banded(k, s, rig, clay, blue):
    x = rig.leg_x * k
    r = lambda z: 0.078 - 0.02 * (1 - fade(z, 0, 0.09))
    zs = [0.004 + 0.13 * i / 26 for i in range(27)]
    rows = [(0, x, -0.01, 0.04, 0.045)] + [(z, x, -0.01 * (1 - z / 0.14), r(z), r(z) * 1.05) for z in zs]
    return loft(rows, lambda a, b, z: blue if 0.022 < z < 0.036 or 0.056 < z < 0.07 else clay, f'legLow{s}', seg=30)


# ---- the mountain ------------------------------------------------------------------------------------------------------------

def fuji():
    blue, pale, snow, cloud, line_ = '#6b77a8', '#959fc4', '#fbf0de', '#d0c1dc', '#6d6190'
    rig = Rig(hip=0.15, leg_x=0.17, ankle=0.05, shoulder=(0.4, 0.24), arm=0.12, neck=0.55, top=0.95, eyes=(-0.3, 0.57), arm_y=-0.07)
    D = 0.86
    rock_ = lambda x, y, z: tones(('#59659a', blue, '#7682b2'), 0.1 + 0.9 * fade(z, 0.1, 0.6) - 0.3 * fade(abs(x), 0.2, 0.42))
    shape = [(0.085, 0.3), (0.09, 0.375), (0.13, 0.428), (0.2, 0.455), (0.3, 0.465), (0.4, 0.44), (0.54, 0.372), (0.7, 0.284), (0.83, 0.211), (0.92, 0.163), (0.96, 0.128), (0.965, 0.085), (0.952, 0.045), (0.945, 0.01)]
    peak = lambda x, y, z: (x, y, z + 0.021 * math.cos(3 * math.atan2(y, x) + 2.2) * fade(z, 0.88, 0.95) * fade(math.hypot(x, y), 0.02, 0.1))
    hill, rows, rad = lathe(shape, rock_, depth=D, seg=84, steps=5)
    body = [hill.bend(peak)]
    front, skin_ = front_of(rows), round_about(rad, D)
    for a, z, l, w in ((-0.95, 0.66, 0.2, 0.03), (-1.15, 0.6, 0.12, 0.022), (0.85, 0.67, 0.22, 0.034), (1.05, 0.63, 0.13, 0.024), (2.4, 0.66, 0.2, 0.035), (2.75, 0.64, 0.12, 0.02), (-2.5, 0.67, 0.2, 0.032), (3.3, 0.68, 0.16, 0.026), (0.62, 0.68, 0.1, 0.015)):  # where the snow has run down
        body.append(brush(lambda u, v: skin_(u / 0.35, v), [(a * 0.35, z + 0.04, w * 0.9), (a * 0.35 * 1.02, z - l * 0.35, w * 0.95), (a * 0.35 * 1.05, z - l, 0.001)], pale, 'spine', 0.004, 4, (0, 0, 0.4)))
    path = smooth_path([(z, r_) for z, r_ in shape], 6)
    path = path[int(np.argmin(abs(path[:, 0] - 0.6))):]
    spot = lambda a, u: (lambda z, r_: Vector(peak(r_ * math.sin(a), -r_ * D * math.cos(a), z)))(*(float(np.interp(u, np.arange(len(path)), path[:, k])) for k in (0, 1)))
    along = lambda z: float(np.interp(z, path[:30, 0], np.arange(30)))
    lobes = tongues(9, 0.665, 0.75, 8, 0.62, 0.33, 0.7)
    cap = [mantle(spot, lambda a: along(lobes(a)), len(path) - 1.0, lambda x, y, z: tones(('#ead8c0', snow, '#fffaf0'), 0.25 + (z - 0.66) / 0.25), 'spine', 0.016, 170, 16, (0, 0, 0.4))]
    body += [seal(skin_, (0, 0.46), [(0.55 * math.cos(TAU * i / 40), 0.085 * math.sin(TAU * i / 40)) for i in range(40)], '#7d88b6', 'spine', 0.0025, 5, (0, 0, 0.4))]
    face = []
    for k in (1, -1):
        x, z = 0.128 * k, 0.548
        face += [patch((x + 0.008 * (k > 0) * 1, z), oval(0.034, 0.05), front, '#fdf3e2', 'eyes', 0.004, 5, 34), patch((x - 0.007, z), oval(0.031, 0.05), front, NAVY, 'eyes', 0.007, 5, 34), patch((x + 0.008, z + 0.022), oval(0.0105, 0.014), front, '#fdf3e2', 'eyes', 0.01, 2, 16)]
        face.append(line([(0.066 * k, 0.594, 0.007), (0.112 * k, 0.613, 0.0115), (0.165 * k, 0.642, 0.0075)], front, NAVY, 'spine', 0.012, outline=0))
    face += [line([(-0.045, 0.503, 0.006), (-0.025, 0.488, 0.0072), (0, 0.482, 0.0075), (0.025, 0.488, 0.0072), (0.045, 0.503, 0.006)], front, NAVY, 'spine', 0.005)] + blush(front, 0.2, 0.482, '#ecb0a0', 0.045, 0.037, 'spine')
    # a belt of cloud
    puff = lambda x, y, z: tones(('#b3a2c9', cloud, '#e3d6ea'), 0.6 + (z - 0.29) / 0.14)
    lump = lambda x, y, z: tones(('#b3a2c9', cloud, '#e3d6ea'), 0.6 + z / 0.14)
    way = []
    for i in range(72):
        a = TAU * i / 72
        z = 0.283 - 0.032 * math.cos(3 * a) + 0.02 * math.cos(2 * a)
        q = rad(z) + 0.006
        way.append((q * math.sin(a), -q * D * math.cos(a), z, 0.07 + 0.013 * math.cos(3 * a) + 0.007 * math.cos(9 * a)))
    belt = [tube(way, puff, 'cloud', 26, 0.72, side=(0, 0, 1), steps=0, closed=True)]
    for a, z, w, f, d in ((0.0, 0.315, 0.108, 1, (0, -1, 0.1)), (1.28, 0.355, 0.082, -1, (0.55, -1, 0.1)), (-1.25, 0.345, 0.1, -1, (-0.55, -1, 0.1)), (math.pi, 0.32, 0.105, 1, (0, 1, 0.1)), (1.9, 0.345, 0.08, 1, (0.55, 1, 0.1)), (-1.9, 0.345, 0.08, -1, (-0.55, 1, 0.1))):
        p = skin_(a, z)
        belt += curl(p + Vector((p.x, p.y, 0)).normalized() * 0.045, d, w, lump, line_, 'cloud', 0.62, 1.2, f, 2.9 if f > 0 else 0.3, 0.05, seg=36)
    arms = []
    for k, s in SIDES:
        arms.append(tube([(*rig.along(k, t), w) for t, w in ((-0.3, 0.06), (0.3, 0.07), (0.7, 0.078))], blue, f'armUp{s}', 18, steps=3, side=(0, 1, 0)))
        arms.append(blob(rig.along(k, 0.75), (0.094, 0.088, 0.09), lambda x, y, z: tones(('#59659a', blue, '#7682b2'), 0.5 + z / 0.12), f'armUp{s}', 2.1, 28, 18))
    bones = one_body(rig, cloud=('spine', (0, 0, 0.29), (0, 0, 0.4)))

    def drift(move, much=1.0):
        def pose(t):
            out, a = move(t), TAU * t
            out['cloud'] = {'turn': (0.03 * much * math.sin(a), 0.04 * much * math.cos(a), 0.07 * much * math.sin(a)), 'move': (0, 0, 0.012 * much * math.sin(a))}
            return out
        return pose
    clips = [(n_, f, drift(m, 1 if n_ == 'idle' else 1.8)) for n_, f, m in STEADY]
    return {'Mountain': body, 'Snow': cap, 'Face': face, 'Cloud': belt, 'Arms': arms, 'Feet': stubs(rig, snow, (0.1, 0.115, 0.055), 0.075)}, bones, clips, None


# ---- the noodle bowl ---------------------------------------------------------------------------------------------------------

def ramen():
    blue, cream = '#6673a6', '#f8ead2'
    rig = Rig(hip=0.12, leg_x=0.15, ankle=0.045, shoulder=(0.375, 0.385), arm=0.1, neck=0.6, top=0.9, eyes=(-0.38, 0.47))
    glaze = lambda x, y, z: '#e7b45e' if math.hypot(x, y) < 0.4 and z > 0.56 and math.hypot(x, y) < 0.405 else tones(('#525f96', blue, '#707dae'), 0.15 + 0.85 * fade(z, 0.08, 0.5) - 0.25 * fade(abs(x), 0.28, 0.44))
    bowl, rows, rad = lathe([(0.075, 0.12), (0.082, 0.19), (0.12, 0.245), (0.2, 0.308), (0.3, 0.36), (0.42, 0.4), (0.54, 0.425), (0.6, 0.434), (0.655, 0.44), (0.67, 0.43), (0.66, 0.415), (0.6, 0.398), (0.585, 0.02)], glaze, seg=88, steps=5)
    front, skin_ = front_of(rows), round_about(rad)
    dish = [bowl, hoop((0, 0, 0.622), rad(0.622) + 0.001, 0.0095, cream, 'spine', seg=80, outline=0)]
    R, n, core = 0.135, 8, (0, 0, 0.45)
    waves = [(TAU / n * (i + 0.5 * (j % 2)), 0.215 - j * R * 0.62) for j in range(2) for i in range(n)]
    dish += seigaiha(skin_, waves, R, 'spine', None, cream, (0.94, 0.58), 0.075, core, 0.1, wide=1 / 0.33, wrap=TAU)
    face = []
    for k in (1, -1):
        x, z, m = 0.15 * k, 0.492, k
        face += [patch((x, z), oval(0.046, 0.066), front, NAVY, 'eyes', 0.003, 5, 34), patch((x + 0.012 * m, z), oval(0.03, 0.052), front, cream, 'eyes', 0.006, 5, 30), patch((x - 0.002 * m, z - 0.002), oval(0.034, 0.057), front, NAVY, 'eyes', 0.009, 5, 30), patch((x + 0.012 * m, z + 0.028), oval(0.014, 0.018), front, cream, 'eyes', 0.012, 2, 16)]
    face += smirk(front, 0.052, 0.436, 0.08, 0.0075, color=NAVY)
    face += blush(front, 0.232, 0.402, '#ea9d93', 0.05, 0.04, 'spine')
    x, z = 0.268, 0.42  # the slice of fish cake
    d = outward(front, x, z)
    p = Vector((x, front(x, z), z)) + d * 0.012
    u = Vector((0, 0, 1)).cross(d).normalized()
    v = d.cross(u)
    cake = lambda a, b, h: tuple(p + u * a + v * b + d * h)
    rim = [(0.082 * (1 + 0.07 * math.cos(12 * TAU * i / 72)) * math.cos(TAU * i / 72), 0.082 * (1 + 0.07 * math.cos(12 * TAU * i / 72)) * math.sin(TAU * i / 72)) for i in range(72)]
    slab = prism(rim, -0.016, 0.016, '#fdf3e2', 'spine', 0.006)
    face.append(slab.bend(lambda a, h, b: cake(a, b, -h)))
    for q0, turns, w in ((0.044, 1.0, 0.0085), (0.017, 1.0, 0.007)):
        face.append(tube([(*cake(q0 * math.cos(TAU * turns * i / 22), q0 * math.sin(TAU * turns * i / 22), 0.0165), w) for i in range(22)], '#ee9f9c', 'spine', 8, 0.5, side=tuple(u), steps=0, closed=True, outline=0))
    # noodles
    pasta = [blob((0, 0, 0.61), (0.402, 0.402, 0.135), '#e8bc70', 'top', seg=48, rows=18, outline=0.5)]
    rng = random.Random(9)
    tone = ('#fde9b8', '#f7d998', '#fbe2a9', '#f4d08a')
    skeins = (  # bundles from the back to the front: (x, y, height)
        ((-0.36, 0.06, 0.66), (-0.27, 0.24, 0.715), (-0.1, 0.33, 0.74), (0.08, 0.3, 0.7), (0.22, 0.31, 0.735), (0.35, 0.16, 0.67)),
        ((-0.33, 0.17, 0.67), (-0.2, 0.16, 0.76), (-0.04, 0.2, 0.76), (0.12, 0.17, 0.72), (0.26, 0.19, 0.74), (0.37, 0.05, 0.66)),
        ((-0.31, -0.02, 0.69), (-0.2, 0.04, 0.8), (-0.03, 0.06, 0.855), (0.13, 0.03, 0.82), (0.25, 0.01, 0.73), (0.38, -0.04, 0.66)),
        ((-0.12, -0.06, 0.76), (0.02, -0.08, 0.8), (0.14, -0.1, 0.765), (0.24, -0.1, 0.77), (0.33, -0.12, 0.72), (0.39, -0.1, 0.645)),
        ((-0.36, -0.12, 0.65), (-0.22, -0.16, 0.7), (-0.05, -0.18, 0.74), (0.1, -0.21, 0.75), (0.23, -0.23, 0.705), (0.33, -0.2, 0.645)),
        ((-0.33, -0.2, 0.64), (-0.2, -0.29, 0.665), (-0.05, -0.31, 0.68), (0.1, -0.31, 0.7), (0.2, -0.32, 0.675), (0.29, -0.27, 0.64)),
    )
    for i, knots in enumerate(skeins):
        pts = smooth_path([(*p, 0) for p in knots], 5)[:, :3]
        tan = np.gradient(pts, axis=0)
        for m in range(5):
            f = (m - 2) / 2
            way = []
            for j, (p, t) in enumerate(zip(pts, tan)):
                side = Vector((-t[1], t[0], 0)).normalized()
                q = Vector(p) + side * f * 0.066 + Vector((0, 0, -0.034 * f * f + 0.004 * math.sin(j * 0.9 + m)))
                l = math.hypot(q.x, q.y)
                if l > 0.39:
                    q.x, q.y = q.x * 0.39 / l, q.y * 0.39 / l
                way.append((*q, 0.0195))
            pasta.append(tube(way, tone[(i + m) % 4], 'top', 8, steps=0, outline=0.3))
    for m, dx in enumerate((-0.03, 0.0, 0.03)):  # one lock hangs over the edge
        w = (0.021, 0.024, 0.021)[m]
        pasta.append(tube([(0.1 + dx * 0.9, -0.26, 0.74, w * 0.7), (0.03 + dx, -0.36, 0.755, w), (-0.045 + dx, -0.435, 0.72, w), (-0.075 + dx * 0.9, -0.468, 0.655, w), (-0.06 + dx * 0.6, -0.468, 0.605, w), (-0.022 + dx * 0.35, -0.456, 0.583, w * 0.8), (0.01 + dx * 0.2, -0.45, 0.598, w * 0.45)], tone[m], 'lock', 14, steps=6, outline=0.8))
    # what lies on top
    on_top = []
    ep, en = Vector((-0.23, -0.215, 0.775)), Vector((-0.16, -0.9, 0.6)).normalized()
    on_top += [dab(ep, en, (0.135, 0.11, 0.036), '#fdf5e6', 'top', 1.0, 36, 16, p=2.5).turn(0, -0.16, 0, about=tuple(ep)), dab(ep + en * 0.027, en, (0.073, 0.062, 0.016), '#ec9434', 'top', 0, 28, 10), dab(ep + en * 0.036, en, (0.054, 0.045, 0.0105), '#f8b24b', 'top', 0, 24, 8)]
    for a, b, h in ((-0.07, -0.13, 0.862), (-0.01, -0.12, 0.888), (0.055, -0.12, 0.875), (-0.055, -0.19, 0.822), (0.012, -0.185, 0.835), (0.075, -0.185, 0.825), (-0.02, 0.235, 0.83), (-0.075, 0.27, 0.81), (-0.13, 0.27, 0.8), (0.07, 0.24, 0.8)):
        t = Vector((0.1 * math.sin(90 * a), 0.8 if b > 0 else -0.95, 0.62)).normalized()
        q, u_ = Vector((a, b, h)), Vector((1, 0, 0))
        w_ = t.cross(u_)
        on_top.append(tube([(*(q + u_ * 0.0255 * math.cos(TAU * i / 18) + w_ * 0.0225 * math.sin(TAU * i / 18)), 0.0105) for i in range(18)], '#7ba452', 'top', 10, 1.5, side=tuple(t), steps=0, closed=True, outline=0.9))
        on_top.append(dab(q, t, (0.019, 0.017, 0.004), '#4d6a34', 'top', seg=14, rows=6))
    nori = box((0, 0, 0), (0.25, 0.022, 0.24), lambda a, b, c_: '#46574c', 'nori', 0.012)
    on_top.append(nori.turn(-0.12, 0.0, 0).turn(0, -0.32, 0.12).move(-0.19, 0.13, 0.865))
    for i in range(16):
        q, w = Vector((rng.uniform(-0.1, 0.1), 0.0125 * (1 if i % 2 else -1), rng.uniform(-0.095, 0.095))), rng.uniform(0.006, 0.014)
        f = dab(q, (0, 1 if i % 2 else -1, 0), (w * 1.6, w * 0.7, 0.002), ('#5b6d5c', '#38473f')[i % 3 > 0], 'nori', seg=8, rows=6)
        on_top.append(f.turn(-0.12, 0, 0).turn(0, -0.32, 0.12).move(-0.19, 0.13, 0.865))
    for dx, l in ((0.0, 1.0), (0.095, 0.96)):  # chopsticks
        a, b = Vector((0.165 + dx, 0.06, 0.7)), Vector((0.32 + dx * 1.12, 0.085, 1.06 * l))
        stick = lambda t0, t1, w, tone_, e=1.0: tube([(*(a + (b - a) * t0), w), (*(a + (b - a) * t1), w)], tone_, 'sticks', 16, steps=1, outline=e, round_ends=False)
        on_top += [stick(0, 1, 0.027, '#8f4440'), stick(0.7, 0.8, 0.0278, '#f3dcb5', 0.6)]
    hands_ = []
    for k, s in SIDES:
        hands_ += [tube([(*rig.along(k, t), w) for t, w in ((-0.2, 0.035), (0.5, 0.04))], cream, f'armUp{s}', 14, steps=2, side=(0, 1, 0)), blob(rig.along(k, 0.95), (0.068, 0.066, 0.075), cream, f'armUp{s}', 2.1, 26, 16)]
    bones = one_body(rig, top=('spine', (0, 0, 0.6), (0, 0, 0.85)), lock=('spine', (-0.03, -0.44, 0.72), (-0.04, -0.47, 0.57)), nori=('top', (-0.17, 0.12, 0.76), (-0.22, 0.12, 1.0)), sticks=('top', (0.2, 0.06, 0.72), (0.36, 0.08, 1.04)))
    clips = lively(STEADY, top=(0.03, 0.03, 0.5), lock=(0.12, 0.12, 0.9), nori=(0.06, 0.07, 1.0), sticks=(0.05, 0.06, 1.2))
    return {'Bowl': dish, 'Face': face, 'Noodles': pasta, 'Topping': on_top, 'Hands': hands_, 'Feet': stubs(rig, cream, (0.1, 0.12, 0.056), 0.07)}, bones, clips, None


# ---- the fish cake with red beans ------------------------------------------------------------------------------------------------

def taiyaki():
    gold, line_, deep = '#f0b155', '#c07a33', '#d58f3e'
    rig = Rig(hip=0.14, leg_x=0.125, ankle=0.045, neck=0.5, top=0.85, eyes=(-0.25, 0.53))
    c, r = (-0.01, 0, 0.465), (0.415, 0.265, 0.375)
    P = 2.12
    front = skin(c, r, P)
    crust = lambda x, y, z: tones(('#d68c3a', '#e8a549', gold, '#f7c16c'), 0.52 + 0.55 * z / r[2] - 0.3 * fade(math.hypot(x / r[0], z / r[2]), 0.72, 1.0))
    body = [blob(c, r, crust, 'spine', P, 72, 40)]
    # scales pressed into the crust, on both cheeks; the face stays smooth
    n = 9
    for side in (1, -1):
        for way in (1, -1):
            for i in range(-n, n + 1):
                run = []
                for j in range(41):
                    t = -0.62 + 1.24 * j / 40
                    x, z = (i * 0.098 + t) * 0.707 * 1.0, (t * way - i * 0.098 * way) * 0.707 * 1.32
                    hold = (x / r[0]) ** 2 + (z / r[2]) ** 2 < 0.9
                    bare_ = side > 0 and (x < 0.165 - 0.12 * fade(z, 0.14, 0.3)) and z > -0.155 and not (x > 0.0 and z > 0.16)
                    bare_ = bare_ or x < -0.3
                    if hold and not bare_:
                        X, Z = c[0] + x, c[2] + z
                        run.append((X, (front(X, Z) - 0.001) * side, Z, 0.0062))
                        if j < 40:
                            continue
                    if len(run) > 3:
                        run[0], run[-1] = (*run[0][:3], 0.0025), (*run[-1][:3], 0.0025)
                        body.append(tube(run, line_, 'spine', 6, steps=1, outline=0))
                    run = []
    body.append(tube([(x, front(x, z) - 0.001, z, w) for x, z, w in ((-0.275, 0.68, 0.004), (-0.245, 0.715, 0.013), (-0.2, 0.745, 0.004))], '#fbd994', 'spine', 8, 0.5, side=(0, 0, 1), steps=4, outline=0))
    X0 = -0.1
    face = plain_eyes(front, 0.135, 0.525, 0.0255, 0.043, '#4a2c22', '#8a5230', cx=X0) + [patch((X0 + q, 0.455), oval(0.047, 0.042), front, '#f09a76', 'spine', 0.003) for q in (-0.18, 0.175)]
    face.append(line([(X0 - 0.036, 0.464, 0.006), (X0 - 0.017, 0.471, 0.0085), (X0 + 0.017, 0.471, 0.0085), (X0 + 0.036, 0.464, 0.006)], front, '#4a2c22', 'spine', 0.004))
    lips = []
    for q, z in ((0.0, 0.527), (0.008, 0.45)):
        lips.append(blob((-0.45 + q, -0.02, z), (0.08, 0.085, 0.053), lambda x, y, h: tones(('#e2a04a', '#f3b75e', '#f9ca7c'), 0.5 + h / 0.06), 'mouth', 2.0, 28, 16).turn(0, 0.22 if q else -0.22, 0, about=(-0.45 + q, -0.02, z)))
    # the back has opened: a wavy fin and the beans
    fins = []

    def ruffle(pts, y0, y1, bone, ribs, at_, hub):
        """A fin with a scalloped edge and pressed lines."""
        out = [slab(pts, hub, y0, y1, lambda x, y, z: tones(('#dd9a45', gold, '#f6bf6c'), 0.2 + 2.2 * math.hypot(x - hub[0], z - hub[1])), bone, 0.1)]
        for x, z in ribs:
            for y in (y0 - 0.001, y1 + 0.001):
                a, b = Vector((at_[0], 0, at_[1])), Vector((x, 0, z))
                out.append(tube([(*(a + (b - a) * t + Vector((0, y, 0))), w) for t, w in ((0.42, 0.002), (0.65, 0.0065), (0.9, 0.002))], line_, bone, 6, steps=2, outline=0))
        return out

    def scallop(at_, spokes, notch=0.86):
        """Round lobes on spokes (degrees, length) about a point."""
        pts = []
        for (a, l), (b, m) in zip(spokes, spokes[1:]):
            for i in range(12):
                t = i / 12
                q = (l + (m - l) * t) * (notch + (1 - notch) * math.sin(math.pi * t) ** 0.7)
                w = math.radians(a + (b - a) * t)
                pts.append((at_[0] + q * math.cos(w), at_[1] + q * math.sin(w)))
        return pts
    base = (0.06, 0.53)
    spokes = [(139, 0.36), (113, 0.44), (84, 0.46), (57, 0.43), (30, 0.37), (12, 0.32)]
    lobes = scallop(base, spokes, 0.9)
    fins += ruffle(lobes + [base], -0.045, 0.045, 'spine', [(base[0] + l * math.cos(math.radians(a)), base[1] + l * math.sin(math.radians(a))) for a, l in ((126, 0.42), (98, 0.47), (70, 0.47), (43, 0.42))], base, (0.09, 0.62))
    rng = random.Random(4)
    beans = []
    for i in range(44):
        m = 1 if i % 2 else -1
        a = math.radians(112 - 88 * (i // 2) / 21)
        ring = 1.02 + 0.03 * (i // 2 % 3 - 1)
        x, z = c[0] + 0.03 + r[0] * ring * math.cos(a), c[2] + (r[2] + 0.004) * ring * math.sin(a)
        q = 0.037 * rng.uniform(0.85, 1.15)
        p = Vector((x, m * (0.078 + 0.014 * (i // 2 % 3 - 1)), z))
        beans += [blob(p, (q * 1.12, q, q), ('#7b3f3f', '#8c4a48', '#6b3034')[i % 3], 'spine', seg=16, rows=10, outline=0.6), dab(p + Vector((-0.3 * q, 0.75 * q * m, 0.6 * q)), (-0.3, 0.8 * m, 0.6), (q * 0.22, q * 0.16, 0.003), '#d9aca0', 'spine', seg=8, rows=6)]
    tail_at = (0.33, 0.47)
    for a0, a1, l in ((-6, 66, 0.35), (-62, 6, 0.33)):
        sp = [(a0, l * 0.92), (a0 + (a1 - a0) * 0.36, l), (a0 + (a1 - a0) * 0.7, l * 1.04), (a1, l * 0.9)]
        pts = scallop(tail_at, sp, 0.93) + [tail_at]
        fins += ruffle(pts, -0.055 + 0.0, 0.055, 'tail', [(tail_at[0] + l * math.cos(math.radians(a0 + (a1 - a0) * t)), tail_at[1] + l * math.sin(math.radians(a0 + (a1 - a0) * t))) for t in (0.22, 0.5, 0.78)], tail_at, (tail_at[0] + 0.14 * math.cos(math.radians((a0 + a1) / 2)), tail_at[1] + 0.14 * math.sin(math.radians((a0 + a1) / 2))))
    fins.append(blob((0.36, 0, 0.47), (0.09, 0.075, 0.1), gold, 'tail', seg=22, rows=14))
    at_, sp = (0.14, 0.41), [(-42, 0.2), (-14, 0.225), (14, 0.225), (44, 0.2)]
    pts = scallop(at_, sp, 0.9) + [(at_[0] - 0.02, at_[1] + 0.03), (at_[0] - 0.02, at_[1] - 0.03)]
    fin_ = ruffle(pts, -0.024, 0.024, 'fin', [(at_[0] + 0.2 * math.cos(math.radians(a)), at_[1] + 0.2 * math.sin(math.radians(a))) for a in (-27, 0, 28)], at_, (at_[0] + 0.07, at_[1]))
    fins += [p.turn(0, 0, -0.18, about=(at_[0], 0, 0)).move(0, front(0.13, 0.42) - 0.028, 0) for p in fin_]
    bones = one_body(rig, tail=('spine', (0.3, 0, 0.47), (0.55, 0, 0.47)), fin=('spine', (at_[0], -0.24, 0.42), (at_[0] + 0.2, -0.28, 0.42)), mouth=('spine', (-0.42, 0, 0.5), (-0.52, 0, 0.5)))

    def swim(move, wag=1.0, pace=1):
        def pose(t):
            out, a = move(t), TAU * pace * t
            out['tail'] = {'turn': (0, 0.05 * wag * math.cos(a), 0.3 * wag * math.sin(a))}
            out['fin'] = {'turn': (0, 0.2 * wag * math.sin(2 * a), 0.12 * wag * math.cos(2 * a) - 0.12)}
            q = 0.06 * wag * math.sin(2 * a)
            out['mouth'] = {'size': (1 + q, 1 - q, 1 + q)}
            return out
        return pose
    wags = dict(idle=(0.7, 1), walk=(1.2, 1), attack=(1.6, 2), hurt=(1.8, 3), jump=(1.8, 2))
    clips = [(n_, f, swim(m, *wags[n_])) for n_, f, m in STEADY]
    return {'Fish': body, 'Face': face, 'Lips': lips, 'Fins': fins, 'Beans': beans, 'Feet': stubs(rig, '#eeb05a', (0.07, 0.085, 0.05), 0.062)}, bones, clips, None


# ---- the rice ball ----------------------------------------------------------------------------------------------------------------

def onigiri():
    rice, shade, weed = '#fbeedd', '#ecd5bb', '#3d4a3f'
    rig = Rig(hip=0.13, leg_x=0.15, ankle=0.045, shoulder=(0.35, 0.5), arm=0.23, neck=0.5, top=0.9, eyes=(-0.24, 0.62))
    D = 0.72
    bodyrows = [(0.085, 0.33), (0.092, 0.4), (0.15, 0.445), (0.24, 0.448), (0.36, 0.432), (0.48, 0.395), (0.6, 0.338), (0.7, 0.282), (0.79, 0.222), (0.86, 0.162), (0.9, 0.095), (0.912, 0.01)]
    body, rows, rad = lathe(bodyrows, lambda x, y, z: tones(('#f1dcc2', '#f7e6d1', rice), 0.3 + z * 0.9 - 0.9 * fade(abs(x) / 0.4, 0.45, 0.85) - fade(y, -0.12, 0.05)), depth=D, seg=80, steps=5)
    front, skin_ = front_of(rows), round_about(rad, D)
    mound = [body]
    rng = random.Random(2)
    spots_ = []
    for i in range(2600):  # grains lie close; the face stays smooth
        a, z = rng.uniform(-math.pi, math.pi), rng.uniform(0.44, 0.9)
        p = skin_(a, z)
        if p.y < 0 and abs(p.x) < 0.25 - 0.16 * fade(z, 0.68, 0.78) and 0.4 < z < 0.76:
            continue
        if all((p - q).length > 0.053 for q in spots_):
            spots_.append(p)
    for i, p in enumerate(spots_):
        n_ = Vector((p.x, p.y / D ** 2, 0.16 + 0.5 * fade(p.z, 0.75, 0.9))).normalized()
        g = dab((0, 0, 0), (0, -1, 0), (0.03, 0.042, 0.0105), ('#fdf2e3', '#fbeedd', '#faebd8')[i % 3], 'spine', 0.22, 14, 8).turn(0, rng.uniform(-1.5, 1.5), 0)
        q = Vector((0, -1, 0)).rotation_difference(n_).to_matrix()
        mound.append(g.bend(lambda x, y, z, q=q, p=p: tuple(q @ Vector((x, y, z)) + p)))
    face = plain_eyes(front, 0.137, 0.622, 0.0265, 0.046) + blush(front, 0.208, 0.553, '#f3a58d', 0.05, 0.042, 'spine')
    face.append(line([(-0.037, 0.573, 0.0055), (-0.018, 0.578, 0.0085), (0.018, 0.578, 0.0085), (0.037, 0.573, 0.0055)], front, '#46302e', 'spine', 0.004))
    # seaweed
    leafy = lambda x, y, z: tones(('#363f36', '#434e40', '#4b5645'), 0.2 + z / 0.42)
    wrap = [mantle(skin_, lambda a: 0.094, 0.46, leafy, 'spine', 0.016, 96, 9, (0, 0, 0.3), end=0.452)]
    wrap[0].bend(lambda x, y, z: (x, y, z + (0.006 * math.sin(14 * math.atan2(y, x)) - 0.018 * math.cos(math.atan2(x, -y)) ** 2) * fade(z, 0.4, 0.46)))
    out_ = lambda a, z: skin_(a, z) + Vector((math.sin(a), -math.cos(a), 0)) * 0.0175
    for i in range(330):
        a, z, w = rng.uniform(-math.pi, math.pi), rng.uniform(0.12, 0.425), rng.uniform(0.006, 0.02)
        wrap.append(brush(lambda u, v: out_(u / 0.4, v), [(a * 0.4 - w, z, w * 0.25), (a * 0.4, z + rng.uniform(-0.6, 0.6) * w, w * 0.5), (a * 0.4 + w, z + rng.uniform(-1, 1) * w, w * 0.2)], ('#525d45', '#38433a', '#5c6245', '#303a33', '#6f6e45', '#4a5644')[i % 6], 'spine', 0.0015 + 0.0002 * (i % 6), 1, (0, 0, 0.25)))
    plum = []
    for x, y, z, q, s in ((0, 0, 0.93, (0.13, 0.105, 0.055), 1), (-0.05, -0.02, 0.972, (0.08, 0.08, 0.062), 2), (0.072, -0.01, 0.955, (0.065, 0.07, 0.055), 3), (0.005, 0.03, 1.0, (0.08, 0.065, 0.055), 4)):
        plum.append(blob((x, y, z), q, lambda a, b, h: tones(('#b83238', '#d2433f', '#e0604f'), 0.45 + h / 0.09), 'plum', 2.0, 40, 22).bend(lambda a, b, h, s=s, x=x, y=y, z=z: (lambda k: (x + (a - x) * k, y + (b - y) * k, z + (h - z) * k))(1 + 0.05 * math.sin(4 * math.atan2(b - y, a - x) + s + 18 * (h - z)))))
    for way in (((-0.09, -0.07, 0.955), (-0.05, -0.094, 0.985), (0.01, -0.075, 0.99), (0.035, -0.07, 0.96)), ((0.0, -0.088, 0.93), (0.045, -0.085, 0.95), (0.085, -0.05, 0.965)), ((-0.06, 0.05, 1.0), (0.0, 0.0, 1.017), (0.05, -0.02, 1.0))):
        plum.append(tube([(*q, 0.006 if 0 < i < len(way) - 1 else 0.002) for i, q in enumerate(way)], '#a02a33', 'plum', 6, steps=4, outline=0))
    plum += [dab((-0.045, -0.078, 1.0), (-0.3, -0.7, 0.8), (0.018, 0.009, 0.003), '#f7b9a8', 'plum', seg=10, rows=6), dab((0.062, -0.05, 0.99), (0.2, -0.7, 0.8), (0.012, 0.006, 0.003), '#f7b9a8', 'plum', seg=10, rows=6)]
    arms = []
    for k, s in SIDES:
        arms.append(tube([(*rig.along(k, t, (0, -0.02 * t, 0)), w) for t, w in ((-0.15, 0.04), (0.2, 0.066), (0.55, 0.083), (0.8, 0.08))], lambda x, y, z: tones(('#efd9c0', rice), (z - 0.25) / 0.25), rig.arm_bone(k, s), 24, steps=5, side=(0, 1, 0)))
    bones = one_body(rig, plum=('spine', (0, 0, 0.88), (0, 0, 1.0)))

    def wobble(move, k=1.0):
        def pose(t):
            out = move(t)
            q = 0.06 * k * math.sin(2 * TAU * t + 0.6)
            out['plum'] = {'size': (1 - q * 0.5, 1 + q, 1 - q * 0.5), 'turn': (0.05 * k * math.sin(TAU * t), 0.07 * k * math.cos(TAU * t), 0)}
            return out
        return pose
    clips = [(n_, f, wobble(m, 0.5 if n_ == 'idle' else 1.6)) for n_, f, m in STEADY]
    return {'Rice': mound, 'Face': face, 'Nori': wrap, 'Plum': plum, 'Arms': arms, 'Feet': stubs(rig, rice, (0.08, 0.095, 0.052), 0.068)}, bones, clips, None


MODELS = {
    'takoyaki': monster('takoyaki', 'Takoyaki, the octopus ball', takoyaki, 2.05, 0.62),
    'tokkuri': monster('tokkuri', 'Tokkuri, the merry bottle', tokkuri, 2.25, 0.62),
    'fuji': monster('fuji', 'Fuji, the little mountain', fuji, 2.25, 0.62),
    'ramen': monster('ramen', 'Ramen, the noodle bowl', ramen, 2.1, 0.62),
    'taiyaki': monster('taiyaki', 'Taiyaki, the bean fish', taiyaki, 2.15, 0.65),
    'onigiri': monster('onigiri', 'Onigiri, the rice ball', onigiri, 2.15, 0.62),
}
