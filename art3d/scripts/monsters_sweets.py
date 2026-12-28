# Author: Vu Le Minh
"""Visitors of the sweet shop: ten cakes and candies that came alive, and the boss, a strawberry shortcake king."""
import people
from creatures import *  # noqa: F403
from kit import box, can, hoop, prism
from monsters import crown
from monsters_school import drum, small

BROWN = '#4a2a1d'
CREAM, CREAM_SHADE = '#fbf5e6', '#e9dcc3'
SPONGE, SPONGE_DARK = '#f3cf86', '#dba85a'
BERRY, SEED = '#df3f44', '#f7cf6a'


def painted(part, color):
    """Colors by place, after the part has been moved there."""
    part.colors = [color(*part.verts[list(f)].mean(0)) for f in part.faces]
    return part


def twisted(part, x, y, rate):
    """Turns every level a little more, so stripes that ran straight up wind around."""
    def bend(a, b, z):
        c, d = math.cos(rate * z), math.sin(rate * z)
        return x + (a - x) * c - (b - y) * d, y + (a - x) * d + (b - y) * c, z
    return part.bend(bend)


def fleck(point, normal, w, h, color, bone):
    """The smallest mark: one flat diamond."""
    n = Vector(normal).normalized()
    u = Vector((0, 0, 1)).cross(n).normalized()
    v, c = n.cross(u), Vector(point) + n * 0.003
    part = Part([tuple(q) for q in (c - u * w, c - v * h, c + u * w, c + v * h)], [(0, 1, 2, 3)], color, bone, 0.0)
    part.open = True
    return part


# ---- donut --------------------------------------------------------------------------------------------------

def torus(cz, R, r, color, bone='spine', deep=0.87, lift=None, n=72, m=22, outline=1.0):
    """A standing ring. lift(a, b) changes its thickness: a goes round the ring, b round the dough, 0 in front."""
    n, m = kit._less(n), kit._less(m)
    verts = []
    for i in range(n):
        a = TAU * i / n
        for j in range(m):
            b = TAU * j / m
            k = r + (lift(a, (b + math.pi) % TAU - math.pi) if lift else 0)
            verts.append(((R + k * math.sin(b)) * math.cos(a), -k * math.cos(b) * deep, cz + (R + k * math.sin(b)) * math.sin(a)))
    faces = [(i * m + j, i * m + (j + 1) % m, ((i + 1) % n) * m + (j + 1) % m, ((i + 1) % n) * m + j) for i in range(n) for j in range(m)]
    return Part(verts, faces, color, bone, outline)


def donut():
    cz, R, r, deep = 0.565, 0.275, 0.152, 0.87
    dough, pink, pale = '#e3a75c', '#ee6fa3', '#f9a9c8'
    rig = Rig(hip=0.2, leg_x=0.16, ankle=0.06, shoulder=(0.385, 0.45), arm=0.33, neck=0.6, top=1.0, eyes=(-0.14, 0.355))
    over = 0.02

    def front(x, z):
        d = math.hypot(x, z - cz) - R
        return -deep * math.sqrt(max(1e-4, (r + over) ** 2 - d * d))

    def icing(a, b):
        rim = 1.12 + 0.17 * math.sin(9 * a + 0.6) if b > 0 else 1.2 + 0.1 * math.sin(5 * a)
        return over - 0.045 * fade(abs(b), rim - 0.1, rim + 0.12)
    body = [torus(cz, R, r, dough, deep=deep, n=60)]
    ice = [torus(cz, R, r, pink, deep=deep, lift=icing, n=120, m=52)]
    spot = lambda a, b, up=0.0: Vector(((R + (r + over + up) * math.sin(b)) * math.cos(a), -(r + over + up) * math.cos(b) * deep, cz + (R + (r + over + up) * math.sin(b)) * math.sin(a)))
    ice.append(tube([(*spot(math.radians(q), 0.45, -0.002), w) for q, w in ((150, 0.003), (138, 0.012), (124, 0.014), (110, 0.003))], pale, 'spine', 8, steps=3, outline=0))
    rng = random.Random(4)
    tones = ('#ffe27a', '#5cb8e8', '#ffffff', '#63b98a', '#c6386f')
    for i, (q, b) in enumerate([(20, 0.35), (38, -0.2), (55, 0.45), (72, -0.35), (84, 0.4), (100, -0.1), (118, 0.1), (135, -0.4), (150, 0.05), (165, 0.5), (178, -0.25), (195, 0.3), (-15, 0.5), (0, -0.15), (212, -0.3), (-32, -0.25), (-30, 0.62), (208, 0.68), (62, 0.05), (10, 0.75)]):
        a, turn = math.radians(q), rng.uniform(0, math.pi)
        p = spot(a, b, -0.002)
        d = Vector((math.cos(turn), 0, math.sin(turn))) * 0.017
        e0, e1 = p + d, p - d
        y = lambda v: front(v.x, v.z) - 0.003
        ice.append(tube([(e0.x, y(e0), e0.z, 0.0085), (e1.x, y(e1), e1.z, 0.0085)], tones[i % 5], 'spine', 8, steps=1, outline=0.6))
    face = eyes(front, 0.112, 0.352, 0.05, 0.046, BROWN, (0.021, 0.025), lid=(0.01, 0.5), look=(0.008, 0))
    face += frown(front, 0.032, 0.362, 0.17, 0.42, 0.0095, BROWN, lift=0.008, outline=0.2)
    face.append(line([(-0.062, 0.243, 0.0045), (-0.035, 0.27, 0.0065), (0, 0.262, 0.0065), (0.035, 0.27, 0.0065), (0.062, 0.243, 0.0045)], front, BROWN, 'spine', 0.004))
    for x in (-0.042, 0.042):
        face += [fang(x, 0.265, 0.019, 0.04, front, 'spine', 0.005, BROWN), fang(x, 0.263, 0.012, 0.027, front, 'spine', 0.008)]
    horns = [tube([(0.27 * k, 0.0, 0.88, 0.052), (0.325 * k, -0.005, 0.95, 0.042), (0.335 * k, -0.01, 1.01, 0.024), (0.312 * k, -0.01, 1.055, 0.004)], '#f6e6c4', 'spine', 16, steps=4) for k in (1, -1)]
    arms, legs = limbs(rig, dough, 0.045, 0.058, shoe=(0.078, 0.105, 0.058), high=0.24)
    return {'Dough': body, 'Icing': ice, 'Face': face, 'Horns': horns, 'Arms': arms, 'Legs': legs}, one_body(rig), small(WADDLE), None


# ---- croissant crab -------------------------------------------------------------------------------------------

def croissant():
    gold, light, glow = '#e0994a', '#f3c078', '#f8d69c'
    way = lambda x: (x, -0.32 * x * x, 0.43 - 0.62 * x * x - 0.55 * abs(x) ** 3)
    bands = [((-0.178, 0.198), (0.0, 0.226), (0.178, 0.198)), ((0.13, 0.19), (0.23, 0.187), (0.32, 0.158)), ((0.27, 0.15), (0.35, 0.143), (0.43, 0.115)), ((0.39, 0.105), (0.45, 0.097), (0.515, 0.072)), ((0.48, 0.062), (0.53, 0.05), (0.575, 0.012))]
    body = []
    for i, band in enumerate(bands):
        for k in ((1,) if i == 0 else (1, -1)):
            body.append(tube([(way(x)[0] * k, *way(x)[1:], w) for x, w in band], gold, 'hips', 34, 0.9, side=(0, 0, 1), steps=5, round_ends=False))
            for a, x, w in {0: ((62, -0.09, 0.05), (74, 0.05, 0.036), (50, 0.09, 0.02)), 1: ((62, 0.24, 0.036), (40, 0.215, 0.02)), 2: ((58, 0.35, 0.03),), 3: ((55, 0.455, 0.022),), 4: ()}[i]:
                xs, ws = [q[0] for q in band], [q[1] for q in band]
                r = np_interp((x - xs[0]) / (xs[-1] - xs[0]), [((q - xs[0]) / (xs[-1] - xs[0]), v) for q, v in zip(xs, ws)])
                cx, cy, cz_ = way(x)
                n = Vector((0, -math.cos(math.radians(a)), math.sin(math.radians(a))))
                body.append(dab((cx * k, cy + n.y * r * 0.905, cz_ + n.z * r), n, (w, w * 0.55, 0.005), light if w < 0.035 else glow, 'hips'))
    front = lambda x, z: way(x)[1] - 0.9 * math.sqrt(max(1e-4, (0.226 - 0.85 * x * x) ** 2 - (z - way(x)[2]) ** 2))
    face = eyes(front, 0.105, 0.425, 0.055, 0.045, BROWN, (0.017, 0.028), lid=(0.012, 0.36), look=(0.008, 0), white='#f7dc4a')
    face += frown(front, 0.034, 0.438, 0.172, 0.492, 0.01, BROWN, lift=0.008, bone='hips', outline=0.2)
    face.append(line([(-0.045, 0.328, 0.0045), (-0.01, 0.31, 0.0065), (0.03, 0.312, 0.0065), (0.065, 0.34, 0.0045)], front, BROWN, 'hips', 0.004))
    claws, legs = [], []
    bones = {'root': (None, (0, 0, 0), (0, 0, 0.1)), 'hips': ('root', (0, 0, 0.16), (0, 0, 0.45)), 'eyes': ('hips', (0, -0.2, 0.425), (0, -0.2, 0.48))}
    for k, s in SIDES:
        up, low, tip = f'armUp{s}', f'armLow{s}', f'hand{s}'
        bones.update({up: ('hips', (0.27 * k, -0.04, 0.45), (0.38 * k, -0.07, 0.56)), low: (up, (0.38 * k, -0.07, 0.56), (0.4 * k, -0.09, 0.7)), tip: (low, (0.36 * k, -0.1, 0.76), (0.33 * k, -0.1, 0.94))})
        claws += [tube([(0.27 * k, -0.04, 0.45, 0.04), (0.38 * k, -0.07, 0.54, 0.048)], gold, up, 16, steps=2), blob((0.4 * k, -0.08, 0.63), (0.062, 0.058, 0.066), gold, low, 2.2, 20, 14)]
        claws += [blob((0.4 * k, -0.09, 0.77), (0.088, 0.066, 0.098), gold, low, 2.2, 26, 16)]
        claws += [tube([(0.435 * k, -0.09, 0.8, 0.07), (0.44 * k, -0.095, 0.89, 0.058), (0.395 * k, -0.1, 0.97, 0.034), (0.335 * k, -0.105, 0.995, 0.005)], gold, low, 18, 0.8, side=(1, 0, 0), steps=4)]
        claws += [tube([(0.355 * k, -0.095, 0.8, 0.042), (0.315 * k, -0.1, 0.86, 0.036), (0.312 * k, -0.105, 0.925, 0.005)], gold, tip, 14, 0.85, side=(1, 0, 0), steps=3)]
        claws += [dab((0.455 * k, -0.147, 0.84), (0.3 * k, -1, 0.3), (0.018, 0.035, 0.004), glow, low), dab((0.375 * k, -0.152, 0.76), (0, -1, 0.1), (0.016, 0.012, 0.004), light, low)]
        for i, (x, y) in enumerate(((0.16, -0.13), (0.26, -0.11), (0.35, -0.08))):
            leg = f'crab{s}{i}'
            bones[leg] = ('hips', (x * k, y + 0.04, 0.24), (x * 1.15 * k, y - 0.03, 0.02))
            legs += [tube([(x * k, y + 0.05, 0.26, 0.028), (x * 1.1 * k + 0.02 * k, y - 0.02, 0.17, 0.027)], gold, leg, 12, steps=1), tube([(x * 1.1 * k + 0.022 * k, y - 0.022, 0.155, 0.026), (x * 1.12 * k + 0.018 * k, y - 0.035, 0.07, 0.019), (x * 1.1 * k + 0.004 * k, y - 0.03, 0.006, 0.005)], gold, leg, 12, steps=3)]

    return {'Croissant': body, 'Face': face, 'Claws': claws, 'Legs': legs}, bones, CRAB, None


# ---- cupcake ----------------------------------------------------------------------------------------------------

SOFT_BONES = {'root': (None, (0, 0, 0), (0, 0, 0.1)), 'hips': ('root', (0, 0, 0), (0, 0, 0.35)), 'spine': ('hips', (0, 0, 0.35), (0, 0, 0.6)), 'head': ('spine', (0, 0, 0.62), (0, 0, 0.95))}


def cupcake():
    paper, pleat, pink, mint, rose = '#a86f4a', '#7e4e33', '#fac4d6', '#aee6d3', '#e79ab8'
    n = 26
    wavy = lambda x, y, z: (lambda q: (x * q, y * q, z))(1 + 0.035 * math.cos(n * math.atan2(y, x)) * fade(z, 0.0, 0.05))
    body = [loft([(0.0, 0, 0, 0.225, 0.225), (0.012, 0, 0, 0.245, 0.245), (0.2, 0, 0, 0.29, 0.29), (0.37, 0, 0, 0.325, 0.325), (0.385, 0, 0, 0.3, 0.3)], paper, 'hips', seg=150).bend(wavy)]
    body += [tube([((r + 0.001) * math.cos(a), (r + 0.001) * math.sin(a), z, 0.0055) for r, z in ((0.247 * 0.965, 0.035), (0.29 * 0.965, 0.2), (0.32 * 0.965, 0.345))], pleat, 'hips', 6, steps=1, outline=0) for a in (TAU * (i + 0.5) / n for i in range(n))]
    c1, r1, c2, r2 = (0, 0, 0.475), (0.365, 0.345, 0.135), (0, 0, 0.645), (0.29, 0.275, 0.135)
    lumpy = lambda k, amount, seed: lambda x, y, z: (lambda q: (x * q, y * q, z))(1 + amount * math.sin(k * math.atan2(y, x) + seed + 5 * z))
    soft = lambda x, y, z: {'hips': 1 - fade(z, 0.34, 0.5), 'spine': fade(z, 0.34, 0.5)}
    frosting = [blob(c1, r1, pink, soft, 2.3, 56, 22).bend(lumpy(6, 0.022, 0.5)), blob(c2, r2, mint, 'spine', 2.3, 48, 20).bend(lumpy(5, 0.022, 2))]
    edge = drips(8, 0.5, 0.6, 3)
    frosting += [coat(lambda z: 0.33 - 0.55 * max(0, z - 0.53), 0.64, edge, mint, 'spine', 0.02, seg=88, depth=0.945)]
    frosting += [tube([(0.35 * math.sin(a), -0.33 * math.cos(a), 0.44, 0.038), (0.352 * math.sin(a), -0.333 * math.cos(a), 0.36, 0.032), (0.347 * math.sin(a), -0.33 * math.cos(a), low, 0.034)], pink, soft, 14, steps=4) for a, low in ((-0.82, 0.245), (0.86, 0.265), (2.3, 0.28), (-2.4, 0.25), (3.3, 0.3))]
    top = [tube([(-0.17, -0.09, 0.755, 0.065), (0.02, -0.17, 0.765, 0.075), (0.17, -0.06, 0.78, 0.07), (0.12, 0.13, 0.79, 0.07), (-0.08, 0.13, 0.8, 0.068), (-0.12, -0.0, 0.825, 0.065), (0.0, -0.05, 0.84, 0.05)], pink, 'head', 18, side=(0, 0, 1), steps=6), blob((0, 0, 0.77), (0.18, 0.17, 0.08), pink, 'head', seg=28, rows=12, outline=0)]
    top += [tube([(-0.12, -0.165, 0.79, 0.004), (-0.03, -0.215, 0.795, 0.014), (0.07, -0.2, 0.795, 0.012), (0.13, -0.15, 0.8, 0.004)], mint, 'head', 8, steps=3, outline=0)]
    shine = [arc(c2, r2, [(-58, 6, 0.004), (-54, 26, 0.013), (-44, 42, 0.004)], '#dcf7ee', 'spine', sink=0.8), arc(c1, r1, [(-62, 5, 0.004), (-58, 22, 0.013), (-50, 34, 0.004)], '#fde6ee', 'spine', sink=0.8)]
    cherry = [blob((0.0, -0.02, 0.905), (0.088, 0.085, 0.08), '#d3283f', 'head', 2.1, 28, 18), tube([(0.0, -0.02, 0.975, 0.009), (0.02, -0.02, 1.02, 0.008), (0.065, -0.02, 1.07, 0.009), (0.09, -0.02, 1.085, 0.013)], '#7a6a34', 'head', 8, steps=3), dab((-0.032, -0.088, 0.93), (-0.4, -1, 0.4), (0.013, 0.02, 0.004), '#f59aa5', 'head')]
    fr = skin(c1, r1, 2.3)
    f2 = skin(c2, r2, 2.3)
    front = lambda x, z: min(fr(x, z), f2(x, z)) - 0.012 * fade(z, 0.5, 0.56)
    face = round_eyes(front, [(-0.105, 0.615, -0.28, 0.0), (0.12, 0.632, 0.18, 0.28, 1.05)], 0.07, 0.3, out=0.5)
    wave = [(-0.105 + 0.21 * i / 24, 0.492 + 0.014 * math.sin(i / 24 * 3.2 * math.pi) + 0.012 * (i / 24), 0.006) for i in range(25)]
    face.append(line(wave, front, BROWN, 'spine', 0.004, steps=1))
    face += licking(front, 0.062, 0.484, 1.15)
    bones = {**SOFT_BONES, 'eyes': ('spine', (0, -0.27, 0.62), (0, -0.27, 0.68))}
    wobble = lambda m, much: plus(m, head=lambda t: (0.5 * much * math.sin(TAU * t + 1), much * math.sin(TAU * t), 0), spine=lambda t: (0, 0.5 * much * math.sin(TAU * t - 0.8), 0))
    return {'Cup': body, 'Frosting': frosting + shine, 'Swirl': top, 'Cherry': cherry, 'Face': face}, bones, [(n_, f, wobble(m, {'idle': 0.04}.get(n_, 0.1))) for n_, f, m in BLOB], None


# ---- lollipop -----------------------------------------------------------------------------------------------------

def candy_disc(R, deep, bone='spine', rings=15, each_=5, turns=1.25):
    """A flat round candy with a swirl of colors on both sides, standing up around the origin."""
    tones = ('#ee6480', '#f8d75c', '#58b9dc', '#ee6480', '#f8d75c', '#7cc983')
    n = 12 * each_
    dome = lambda r: deep * (1 - (r / R) ** 3.2) ** 0.45

    def disc(side):
        verts, faces, colors = [(0, side * dome(0), 0)], [], []
        for j in range(1, rings + 1):
            r = R * j / rings * (0.999 if j == rings else 1)
            for i in range(n):
                a = TAU * i / n - TAU * turns * (1 - j / rings) ** 1.1 * 0.42
                verts.append((r * math.cos(a), side * max(0.02, dome(r)) if j < rings else 0.0, r * math.sin(a)))
        at_ = lambda j, i: 1 + (j - 1) * n + i % n
        for i in range(n):
            c = tones[(i // each_) % 6]
            faces.append((0, at_(1, i), at_(1, i + 1)))
            colors.append(c)
            for j in range(1, rings):
                faces.append((at_(j, i), at_(j + 1, i), at_(j + 1, i + 1), at_(j, i + 1)))
                colors.append(c)
        return verts, faces, colors
    va, fa, ca = disc(-1)
    vb, fb, cb = disc(1)
    rim = len(va) - n
    shift = {i: (i if i >= rim else i + len(va)) for i in range(len(vb))}
    whole = Part(va + vb, fa + [tuple(shift[i] for i in reversed(f)) for f in fb], tones[0], bone)
    whole.colors = ca + cb
    used = sorted({i for f in whole.faces for i in f})
    new = {v: i for i, v in enumerate(used)}
    whole.verts, whole.faces = whole.verts[used], [tuple(new[i] for i in f) for f in whole.faces]
    return whole


def lollipop():
    cz, R, deep = 0.7, 0.29, 0.085
    dome = lambda r: deep * (1 - (r / R) ** 3.2) ** 0.45
    parts = [candy_disc(R, deep).move(0, 0, cz)]
    front = lambda x, z: -dome(min(R * 0.98, math.hypot(x, z - cz)))
    groove = [(0.215 * math.cos(TAU * i / 48), cz + 0.215 * math.sin(TAU * i / 48), 0.0045) for i in range(48)]
    parts.append(line(groove, front, '#a83f5e', 'spine', 0.0, closed=True))
    parts += [line([(-0.23, cz + 0.08, 0.003), (-0.205, cz + 0.145, 0.011), (-0.15, cz + 0.2, 0.011), (-0.09, cz + 0.232, 0.003)], front, WHITE, 'spine', -0.003)]
    stick = [can(0, 0, 0.0, cz - R + 0.04, 0.026, 0.026, '#fbf6ea', 'hips', 0.008, seg=18)]
    face = []
    for k in (1, -1):
        face += [patch((0.095 * k, 0.725), oval(0.05, 0.052), front, '#fff3dd', 'eyes', 0.003, 5, 28), spiral(0.095 * k, 0.725, 0.043, front, '#4f3145', 'eyes', 0.0052, 2.2, 0.007, k)]
        face.append(line([(0.055 * k, 0.812, 0.004), (0.09 * k, 0.828, 0.0065), (0.125 * k, 0.812, 0.004)], front, '#4f3145', 'spine', 0.004))
    face += grin(front, -0.08, 0.085, lambda u: 0.634 - 0.008 * u * u + 0.004 * u, lambda u: 0.634 - 0.09 * (1 - abs(u) ** 2.3) ** 0.6, '#8b2d45', ('#f2808f', 0.03), rim=0.009, color='#4f3145')
    face += [fang(0.05, 0.633, 0.014, 0.027, front, 'spine', 0.008)]
    rig = Rig(hip=0.0, shoulder=(0.235, 0.53), arm=0.17, neck=0.7, top=0.98, legs=False, eyes=(-0.08, 0.725))
    arms = rig.arms('#ee8296', ((-0.15, 0.022), (0.3, 0.021), (0.98, 0.02)))
    for k, s in SIDES:
        arms += fingers(k, s, rig, '#ee8296', 0.017, 0.028, 2)
    bones = one_body(rig, spine=('hips', (0, 0, 0.44), (0, 0, 0.7)))
    dizzy = lambda m, much, beat=1: plus(m, spine=lambda t: (0.3 * much * math.cos(beat * TAU * t), much * math.sin(beat * TAU * t), 0), armUpL=lambda t: (0, -0.5 + 0.4 * math.sin(2 * TAU * t), 0), armUpR=lambda t: (0, 0.5 + 0.4 * math.sin(2 * TAU * t), 0))
    tip = lambda m, much: plus(m, hips=lambda t: (0, much * math.sin(TAU * t), 0))

    def whirl(t):
        """Turns once around its stick and hits with its edge."""
        out = blob_attack(t)
        out['hips']['turn'] = (out['hips']['turn'][0], 0, TAU * fade(t, 0.25, 0.75))
        return out
    still = lambda m: people._sized(m, 0.9)
    clips = [('idle', 60, tip(dizzy(blob_idle, 0.07), 0.06)), ('walk', 24, tip(dizzy(still(blob_hop), 0.1), 0.1)), ('attack', 30, dizzy(whirl, 0.03)), ('hurt', 24, dizzy(blob_hurt, 0.12, 2))]
    return {'Candy': parts, 'Stick': stick, 'Face': face, 'Arms': arms}, bones, clips, None


# ---- cookie ---------------------------------------------------------------------------------------------------------

def cookie():
    dough, dark, chip, chip_light = '#d99c55', '#b0713a', '#5d3525', '#7c4b35'
    rig = Rig(hip=0.2, leg_x=0.15, ankle=0.06, shoulder=(0.35, 0.51), arm=0.34, neck=0.6, top=1.0, eyes=(-0.16, 0.665))
    cz, R, deep, p = 0.59, 0.4, 0.155, 2.0
    edge = lambda a: 1 + 0.018 * math.sin(7 * a) + 0.013 * math.sin(11 * a + 1)

    def shape(r):
        return deep * (1 - (r / R) ** 3.4) ** 0.5 if r < R else 0.0
    front = lambda x, z: -max(0.012, shape(math.hypot(x, z - cz) / edge(math.atan2(z - cz, x))))
    rows = [(-shape(R * k), R * k) for k in (0.02, 0.35, 0.65, 0.85, 0.95, 0.99)] + [(shape(R * k), R * k) for k in (0.99, 0.95, 0.85, 0.65, 0.35, 0.02)]
    body = [drum(0, cz, rows, dough, seg=78).bend(lambda x, y, z: (x * edge(math.atan2(z - cz, x)), y, cz + (z - cz) * edge(math.atan2(z - cz, x))))]
    for x, z, w, h, turn in ((-0.13, 0.9, 0.05, 0.04, 0.3), (0.16, 0.86, 0.055, 0.045, -0.5), (0.03, 0.845, 0.026, 0.021, 0), (-0.27, 0.8, 0.03, 0.027, 0), (0.28, 0.68, 0.02, 0.03, 0.3), (-0.25, 0.42, 0.05, 0.045, 0.5), (0.24, 0.44, 0.05, 0.05, 0.4), (-0.11, 0.33, 0.026, 0.024, 0), (0.09, 0.3, 0.052, 0.038, -0.2), (-0.335, 0.58, 0.024, 0.032, 0), (0.33, 0.55, 0.018, 0.02, 0)):
        n = outward(front, x, z)
        bit = [dab((x, front(x, z), z), n, (w, h, 0.022), chip, 'spine', outline=0.8, p=3.2, seg=18, rows=10)]
        bit += [dab(Vector((x - w * 0.25, front(x, z), z + h * 0.35)) + n * 0.019, n, (w * 0.4, h * 0.25, 0.004), chip_light, 'spine', seg=10, rows=6)]
        body += [q.bend(lambda a, b, c, x=x, z=z, t=turn: (x + (a - x) * math.cos(t) - (c - z) * math.sin(t), b, z + (a - x) * math.sin(t) + (c - z) * math.cos(t))) for q in bit]
    for x, z in ((-0.2, 0.63), (0.2, 0.56), (-0.05, 0.76), (0.1, 0.73), (-0.16, 0.5), (0.13, 0.38), (-0.02, 0.4), (0.22, 0.77), (-0.3, 0.7), (0.0, 0.945)):
        body.append(line([(x - 0.02, z, 0.002), (x, z + 0.008, 0.005), (x + 0.02, z + 0.002, 0.002)], front, dark, 'spine', 0.0, steps=2))
    for a, e, w in ((160, 10, 0.045), (200, 35, 0.05), (180, -30, 0.05), (145, 40, 0.035), (215, -10, 0.035)):
        q, r = math.radians(e), 0.25
        x, z = r * math.sin(math.radians(a - 180) * 1.6), cz + 0.24 * math.sin(q * 1.6)
        body.append(dab((x, -front(x, z), z), (0, 1, 0), (w, w * 0.85, 0.02), chip, 'spine', outline=0.8, p=3.2, seg=16, rows=8))
    face = eyes(front, 0.115, 0.66, 0.057, 0.055, BROWN, (0.028, 0.031), lid=(0.016, 0.5), look=(0.01, 0))
    face += frown(front, 0.03, 0.678, 0.19, 0.76, 0.019, chip, lift=0.012, outline=0.3)
    face += [dab((0, front(0, 0.595) - 0.008, 0.595), (0, -1, 0), (0.042, 0.033, 0.028), chip, 'spine', outline=0.9), dab((-0.012, front(0, 0.6) - 0.034, 0.607), (0, -1, 0.3), (0.012, 0.007, 0.004), '#a97a63', 'spine')]
    face.append(line([(-0.08, 0.488, 0.0045), (-0.04, 0.517, 0.0075), (0.04, 0.517, 0.0075), (0.08, 0.488, 0.0045)], front, BROWN, 'spine', 0.004))
    arms, legs = limbs(rig, dough, 0.04, 0.05, shoe=(0.074, 0.1, 0.055), high=0.24)
    for k, s in SIDES:
        arms += [dab(rig.along(k, t, (0, -0.038, 0.004)), (0, -1, 0), (0.008, 0.006, 0.004), dark, f'arm{"Up" if t < 0.5 else "Low"}{s}', seg=8, rows=6) for t in (0.25, 0.42, 0.65, 0.78)]
    x, y, z = rig.along(-1, 1.06)
    steel = '#aab2bc'
    spoon = [tube([(x, y, z - 0.12, 0.016), (x, y, z, 0.013), (x, y, z + 0.14, 0.011), (x, y, z + 0.19, 0.016)], steel, 'gripR', 12, side=(1, 0, 0), steps=3), dab((x, y, z + 0.255), (0, -1, 0), (0.05, 0.078, 0.02), steel, 'gripR', outline=1, seg=26, rows=12), dab((x, y - 0.014, z + 0.255), (0, -1, 0), (0.036, 0.06, 0.008), '#8d97a3', 'gripR', seg=24, rows=8), dab((x - 0.014, y - 0.0215, z + 0.28), (0, -1, 0), (0.008, 0.022, 0.003), '#dfe5ea', 'gripR', seg=10, rows=6)]
    rest, look = (-0.45, -0.4, 0.2), (0.05, 0.2, 0)
    clips = each(lambda m: aim(m, right=rest, look=look), small(WADDLE))
    clips = swapped(clips, attack=strike(rest, (-0.3, 0.2, 0.8), (0.1, -0.9, 0.0), look, (-0.8, 0.1, 0), (1.5, 0.1, 0.2), people._sized(attack, 0.6)))
    return {'Cookie': body, 'Face': face, 'Spoon': spoon, 'Arms': arms, 'Legs': legs}, one_body(rig, 'R'), clips, None


# ---- macarons ---------------------------------------------------------------------------------------------------------

def macaron(z0, high, r, color, light, dark, filling, bone, mid=0.5):
    """Two shells with frilly feet and cream between them, at share `mid` of the height. Gives the parts and the front."""
    at_ = lambda z: z0 + high * (z * 2 * mid if z < 0.5 else 1 - (1 - z) * 2 * (1 - mid))
    q = lambda *rows: [(at_(z), 0, 0, r * k, r * k * 0.94) for z, k in rows]
    top = q((0.57, 0.9), (0.6, 0.985), (0.7, 1.0), (0.82, 0.955), (0.92, 0.8), (0.98, 0.55), (1.0, 0.25))
    low = q((0.0, 0.3), (0.02, 0.6), (0.08, 0.83), (0.18, 0.965), (0.3, 1.0), (0.4, 0.985), (0.43, 0.9))
    parts = [loft(rows, color, bone, seg=48) for rows in (top, low)]
    parts.append(loft(q((0.4, 0.85), (0.44, 0.96), (0.56, 0.96), (0.6, 0.85)), filling, bone, seg=40))
    for z in (0.61, 0.39):
        n = 40
        bump = lambda i: r * (1.012 + 0.016 * math.sin(9 * TAU * i / n + z))
        parts.append(tube([(bump(i) * math.cos(TAU * i / n), 0.94 * bump(i) * math.sin(TAU * i / n), at_(z) + 0.004 * math.sin(7 * TAU * i / n), 0.0125) for i in range(n)], color, bone, 8, side=(0, 0, 1), steps=0, closed=True, outline=0.7))
        for i in range(11):
            a = TAU * (i + 0.3 * math.sin(3 * i)) / 11
            w = 0.06 + 0.02 * math.sin(5 * i)
            parts.append(tube([(r * 1.008 * math.cos(b), r * 0.948 * math.sin(b), at_(z + (0.06 if z > 0.5 else -0.06)), k) for b, k in ((a - w, 0.0015), (a, 0.004), (a + w, 0.0015))], dark, bone, 6, side=(0, 0, 1), steps=2, outline=0))
    parts.append(tube([(r * k * math.sin(a), -r * 0.94 * k * math.cos(a), at_(z), w) for a, z, k, w in ((-0.95, 0.8, 0.96, 0.003), (-0.8, 0.86, 0.905, 0.011), (-0.55, 0.88, 0.875, 0.011), (-0.35, 0.88, 0.875, 0.003))], light, bone, 8, steps=3, outline=0))
    return parts, front_of(top)


def macarons():
    rig = Rig(hip=0.12, leg_x=0.11, ankle=0.055, shoulder=(0.26, 0.53), arm=0.25, neck=0.72, top=1.0, eyes=(-0.27, 0.652))
    pink, _ = macaron(0.115, 0.29, 0.295, '#f490a8', '#fcc6d3', '#cf6480', '#fdf0dc', 'hips')
    yellow, front = macaron(0.385, 0.345, 0.297, '#f7d978', '#fdf0bb', '#cfa647', '#fffaf0', 'spine', 0.38)
    mint, _ = macaron(0.715, 0.285, 0.262, '#8fdcbf', '#cdf3e4', '#5eb393', '#f7f3cf', 'head')
    face = eyes(front, 0.105, 0.652, 0.05, 0.042, BROWN, (0.02, 0.023), lid=(0.006, 0.12), look=(-0.004, -0.006), rim=0.009)
    face.append(line([(-0.045, 0.604, 0.004), (-0.012, 0.591, 0.0062), (0.02, 0.592, 0.0062), (0.05, 0.612, 0.004)], front, BROWN, 'spine', 0.004))
    arms, legs = limbs(rig, '#9adcc0', 0.03, 0.036, None, foot='#f490a8', shoe=(0.055, 0.08, 0.045), high=0.15)
    for p in arms:
        p.colors = [('#f3dc84' if c[2] > 0.5 else '#cfe0a0' if c[2] > 0.455 else '#9adcc0') for c in (p.verts[list(f)].mean(0) for f in p.faces)]
    for p in legs:
        p.colors = ['#f490a8'] * len(p.colors)
    for k, s in SIDES:
        arms += fist(rig, k, s, 0.042, '#8fdcbf', 1.02)
    bones = one_body(rig, spine=('hips', (0, 0, 0.4), (0, 0, 0.7)), head=('spine', (0, 0, 0.7), (0, 0, 1.0)))
    totter = lambda m, much: plus(m, spine=lambda t: (0, much * math.sin(TAU * t), 0), head=lambda t: (0, 1.4 * much * math.sin(TAU * t - 0.9), 0))
    return {'Pink': pink, 'Yellow': yellow, 'Mint': mint, 'Face': face, 'Arms': arms, 'Legs': legs}, bones, [(n, f, totter(m, {'idle': 0.03, 'walk': 0.08}.get(n, 0.05))) for n, f, m in small(WADDLE)], None


# ---- gummy bear ----------------------------------------------------------------------------------------------------------

def gummybear():
    jelly, light, pale, dark = '#f58a1f', '#fba94a', '#ffd9a3', '#c65f12'
    rig = Rig(hip=0.22, leg_x=0.125, ankle=0.075, shoulder=(0.17, 0.47), arm=0.31, neck=0.55, top=0.98, eyes=(-0.19, 0.735))
    c, r = (0, 0, 0.71), (0.235, 0.195, 0.205)
    front = skin(c, r, 2.3)
    b, rb = (0, 0, 0.36), (0.215, 0.18, 0.215)
    body = [blob(b, rb, jelly, 'spine', 2.3, 34, 20), dab_on(b, rb, 0, -4, (0.135, 0.13, 0.03), light, 'spine', -0.012, seg=28, rows=10), arc(b, (rb[0], rb[1] * 1.12, rb[2]), [(-26, 14, 0.003), (-24, 24, 0.013), (-12, 31, 0.003)], pale, 'spine', sink=0.7)]
    head = [blob(c, r, jelly, 'head', 2.3, 36, 22), arc(c, r, [(-52, 20, 0.004), (-46, 36, 0.017), (-34, 47, 0.016), (-18, 52, 0.004)], pale, 'head', sink=0.85), dab_on(c, r, 38, 42, (0.018, 0.011, 0.004), pale, 'head')]
    for k in (1, -1):
        head += [blob((0.185 * k, 0.0, 0.885), (0.078, 0.055, 0.078), jelly, 'head', seg=24, rows=14), dab((0.187 * k, -0.045, 0.885), (0.1 * k, -1, 0), (0.046, 0.046, 0.014), dark, 'head', seg=20, rows=8), dab((0.15 * k, -0.047, 0.927), (0.1 * k, -1, 0.6), (0.013, 0.008, 0.004), pale, 'head')]
    muzzle, rm = (0, -0.155, 0.655), (0.1, 0.065, 0.075)
    head += [blob(muzzle, rm, light, 'head', seg=26, rows=14, outline=0.4)]
    fm = skin(muzzle, rm)
    face = [patch((0.098 * k, 0.735), oval(0.03, 0.033), front, '#5a2410', 'eyes', 0.005, 4, 24) for k in (1, -1)] + [patch((0.098 * k + 0.008, 0.747), oval(0.009, 0.01), front, WHITE, 'eyes', 0.009, 2, 10) for k in (1, -1)]
    face += frown(front, 0.04, 0.762, 0.155, 0.808, 0.012, '#7a3312', lift=0.005, outline=0.2)
    face += [dab((0, fm(0, 0.69) - 0.006, 0.692), (0, -1, 0.3), (0.032, 0.022, 0.017), '#7a3312', 'head', outline=0.6), line([(0, 0.676, 0.004), (0, 0.65, 0.0045)], fm, '#7a3312', 'head'), line([(-0.045, 0.612, 0.004), (-0.022, 0.638, 0.0062), (0.0, 0.645, 0.0062), (0.022, 0.638, 0.0062), (0.045, 0.612, 0.004)], fm, '#7a3312', 'head', 0.003)]
    arms = rig.arms(jelly, ((-0.1, 0.075), (0.3, 0.078), (0.65, 0.077), (0.92, 0.076)))
    legs = []
    for k, s in SIDES:
        x, y, z = rig.along(k, 1.0)
        arms += [blob((x, y, z), (0.082, 0.08, 0.083), jelly, f'hand{s}', 2.2, 24, 16), dab((x + 0.01 * k, y - 0.074, z + 0.035), (0, -1, 0.5), (0.018, 0.012, 0.004), pale, f'hand{s}')]
        a, q = rig.along(k, 0.1, (-0.015, -0.068, 0.045)), rig.along(k, 0.4, (-0.01, -0.07, 0.045))
        arms.append(tube([(*a, 0.004), (*[(u + v) / 2 for u, v in zip(a, q)], 0.01), (*q, 0.004)], pale, rig.arm_bone(k, s), 8, steps=2, outline=0))
        x = 0.125 * k
        legs += [tube([(x * 0.9, 0, 0.27, 0.098), (x, 0, 0.16, 0.093), (x, 0, 0.09, 0.085)], jelly, rig.leg_bone(s), 22, steps=3), blob((x, -0.045, 0.065), (0.092, 0.115, 0.075), jelly, f'foot{s}', 2.2, 26, 14).bend(on_floor)]
        legs += [dab((x, -0.142, 0.075), (0, -1, 0.35), (0.05, 0.042, 0.02), light, f'foot{s}'), tube([(x - 0.05, -0.078, 0.2, 0.004), (x - 0.052, -0.076, 0.165, 0.01), (x - 0.045, -0.076, 0.13, 0.004)], pale, rig.leg_bone(s), 8, steps=2, outline=0)]
    puffed = aim(people.idle, (0.12, -0.5, -0.42), (-0.12, -0.5, -0.42))
    jiggle = lambda m, much, beat=2: (lambda t: {**m(t), 'spine': {**m(t).get('spine', {}), 'size': flat(much * math.sin(beat * TAU * t))}})
    clips = [(n, f, jiggle(m, {'idle': 0.015}.get(n, 0.035))) for n, f, m in swapped(BIPED, idle=puffed)]
    return {'Body': body, 'Head': head, 'Face': face, 'Arms': arms, 'Legs': legs}, rig.bones(), clips, rig.hip


# ---- waffle -----------------------------------------------------------------------------------------------------------------

def waffle():
    light, base, deep = '#eab868', '#cf924a', '#b97a38'
    syrup, gleam = '#c9751f', '#f0ad54'
    rig = Rig(hip=0.2, leg_x=0.185, ankle=0.075, shoulder=(0.37, 0.52), arm=0.4, neck=0.6, top=1.0, eyes=(-0.11, 0.665))
    W, z0, z1 = 0.37, 0.19, 0.93
    page = [(-W, z0), (W, z0), (W, z1), (-W, z1)]
    body = [prism(page, -0.035, 0.085, base, 'spine', 0.035)]
    cols = [-W + 0.035 + (2 * W - 0.07) * i / 4 for i in range(5)]
    lines_ = [z0 + 0.035 + (z1 - z0 - 0.07) * i / 4 for i in range(5)]
    grid = [box((x, -0.05, (z0 + z1) / 2), (0.05, 0.075, z1 - z0 - 0.02), light, 'spine', 0.012, outline=0.75) for x in cols]
    grid += [box((0, -0.051, z), (2 * W - 0.02, 0.075, 0.05), light, 'spine', 0.012, outline=0.75) for z in lines_]
    floor_ = wall(-0.035)
    for i in range(4):
        for j in range(4):
            x0, x1, a, b = cols[i] + 0.025, cols[i + 1] - 0.025, lines_[j] + 0.025, lines_[j + 1] - 0.025
            grid.append(decal([(x0, b - 0.028), (x1, b - 0.028), (x1, b), (x0, b)], floor_, deep, 'spine', 0.002, 2, 2))
            grid.append(decal([(x0, a), (x0 + 0.022, a), (x0 + 0.022, b), (x0, b)], floor_, deep, 'spine', 0.0025, 2, 2))
    front = wall(-0.09)
    topping = [box((0.02, 0.01, 0.985), (0.2, 0.17, 0.085), '#fdeb9a', 'spine', 0.02).turn(0.12, -0.06, 0.45, about=(0.02, 0.01, 0.98)), dab((-0.01, -0.1, 1.0), (-0.45, -1, 0.1), (0.03, 0.012, 0.004), WHITE, 'spine')]
    pool = [blob((0.03, 0.015, 0.935), (0.23, 0.13, 0.03), syrup, 'spine', 2.4, 34, 10)]
    for x, low, w in ((-0.15, 0.85, 0.028), (-0.075, 0.875, 0.026), (0.0, 0.84, 0.027), (0.07, 0.73, 0.03), (0.145, 0.83, 0.027), (0.215, 0.865, 0.026)):
        pool += [tube([(x, -0.05, 0.943, w), (x, -0.09, 0.928, w), (x, -0.094, (0.928 + low) / 2, w * 0.85), (x, -0.094, low, w)], syrup, 'spine', 14, 0.75, side=(1, 0, 0), steps=3)]
    pool += [tube([(0.063, -0.121, 0.79, 0.003), (0.062, -0.121, 0.83, 0.007), (0.063, -0.121, 0.88, 0.003)], gleam, 'spine', 6, steps=2, outline=0), tube([(-0.155, -0.119, 0.875, 0.002), (-0.156, -0.119, 0.905, 0.006)], gleam, 'spine', 6, steps=1, outline=0)]
    face = eyes(front, 0.125, 0.655, 0.06, 0.055, BROWN, (0.026, 0.029), lid=(0.012, 0.4), look=(0.01, 0.0))
    face += frown(front, 0.035, 0.672, 0.2, 0.74, 0.0115, BROWN, lift=0.01, outline=0.3)
    face += moustache(front, 0, 0.525, 0.21, 0.092, '#5f3524', curl=0.0)
    face += [line([(0.04 * k, 0.535, 0.002), (0.1 * k, 0.545, 0.0045), (0.15 * k, 0.522, 0.002)], wall(-0.13), '#8a5540', 'spine', 0.0) for k in (1, -1)]
    arms = rig.arms(light, ((-0.08, 0.06), (0.25, 0.062), (0.5, 0.058), (0.75, 0.066), (0.95, 0.055)))
    legs = rig.leg_tubes(light, 0.2, 0.08, 0.07, 0.068)
    for k, s in SIDES:
        arms += fist(rig, k, s, 0.08, light, 1.1)
        for t in (0.15, 0.32, 0.6, 0.76):
            w = 0.062 if t < 0.5 else 0.064
            arms.append(tube([(*rig.along(k, t - 0.012), w), (*rig.along(k, t + 0.012), w)], deep, f'arm{"Up" if t < 0.5 else "Low"}{s}', 18, steps=1, round_ends=False, outline=0))
        for off in (0.03, -0.03):
            for t0, t1 in ((0.03, 0.42), (0.55, 0.85)):
                arms.append(tube([(*rig.along(k, t, (off * 0.7, -0.053, off * 0.7)), 0.006) for t in (t0, t1)], deep, f'arm{"Up" if t0 < 0.5 else "Low"}{s}', 6, steps=1, outline=0))
        x = 0.185 * k
        legs += [blob((x, -0.03, 0.05), (0.09, 0.11, 0.065), light, f'foot{s}', 2.4, 24, 12).bend(on_floor), tube([(x - 0.066, -0.02, 0.135, 0.006), (x, -0.07, 0.135, 0.006), (x + 0.066, -0.02, 0.135, 0.006)], deep, f'legLow{s}', 6, side=(0, 0, 1), steps=3, outline=0), tube([(x, -0.07, 0.18, 0.006), (x, -0.072, 0.115, 0.006)], deep, f'legLow{s}', 6, steps=1, outline=0)]
        legs += [tube([(x + d, -0.138, 0.055, 0.0035), (x + d, -0.142, 0.028, 0.0035)], deep, f'foot{s}', 6, steps=1, outline=0) for d in (-0.03, 0.03)]
    strong = lambda m: aim(m, (-0.42, -0.2, 0.42), (0.42, -0.2, 0.42))
    clips = each(strong, small(WADDLE), ('idle', 'walk'))
    return {'Waffle': body, 'Grid': grid, 'Butter': topping, 'Syrup': pool, 'Face': face, 'Arms': arms, 'Legs': legs}, one_body(rig), clips, None


# ---- pudding --------------------------------------------------------------------------------------------------------------------

def pudding():
    custard, light, caramel, shine = '#f8dc7c', '#fdf0b9', '#8f4423', '#d08a55'
    rig = Rig(hip=0.18, leg_x=0.17, ankle=0.06, shoulder=(0.375, 0.5), arm=0.3, neck=0.6, top=1.0, eyes=(-0.38, 0.6))
    rows = [(0.15, 0, 0, 0.36, 0.33), (0.165, 0, 0, 0.415, 0.385), (0.22, 0, 0, 0.445, 0.415), (0.32, 0, 0, 0.438, 0.41), (0.6, 0, 0, 0.392, 0.367), (0.9, 0, 0, 0.332, 0.31), (0.95, 0, 0, 0.3, 0.28), (0.96, 0, 0, 0.2, 0.18)]
    front = front_of(rows)
    side = lambda z: 0.392 - 0.2 * (z - 0.6)
    body = [loft(rows, custard, 'spine', seg=64), coat(side, 0.985, drips(9, 0.72, 0.86, 5, 1.0), caramel, 'spine', 0.022, 0.05, 150, 0.935)]
    body += [tube([(side(z) * 1.06 * math.sin(a), -side(z) * 0.99 * math.cos(a), z, w) for a, z, w in ((-1.0, 0.86, 0.004), (-0.85, 0.9, 0.012), (-0.6, 0.915, 0.012), (-0.4, 0.915, 0.004))], shine, 'spine', 8, steps=3, outline=0)]
    body += [tube([(0.1, -0.17, 0.988, 0.003), (0.0, -0.2, 0.988, 0.007), (-0.12, -0.16, 0.988, 0.003)], shine, 'spine', 6, steps=3, outline=0)]
    body += [line([(-0.355, 0.3, 0.003), (-0.35, 0.36, 0.013), (-0.335, 0.45, 0.013), (-0.32, 0.52, 0.003)], front, light, 'spine', 0.0)]
    body += [line([(x, z + 0.05, 0.002), (x + 0.004, z, 0.008), (x + 0.02, z - 0.012, 0.004)], front, '#e2b850', 'spine', 0.0) for x, z in ((0.25, 0.36), (0.33, 0.42))]
    face = round_eyes(front, [(-0.15, 0.575, -0.35, -0.02), (0.16, 0.625, 0.3, 0.25, 1.05)], 0.085, 0.24, out=0.32)
    wave = [(-0.09 + 0.2 * i / 24, 0.435 + 0.016 * math.sin(i / 24 * 2.6 * math.pi + 0.4) + 0.03 * (i / 24) ** 2, 0.0062) for i in range(25)]
    face.append(line(wave, front, BROWN, 'spine', 0.004, steps=1))
    face += licking(front, 0.068, 0.425, 1.3)
    face += [patch((x, z), oval(0.045, 0.026), front, '#f6ab8c', 'spine', 0.003) for x, z in ((-0.225, 0.47), (0.24, 0.51))]
    arms, legs = limbs(rig, custard, 0.034, 0.045, 'open', shoe=(0.068, 0.105, 0.052), high=0.2)
    jiggle = lambda m, much, beat=2: (lambda t: {**m(t), 'spine': {'turn': tuple(a + b for a, b in zip(m(t).get('spine', {}).get('turn', (0, 0, 0)), (0, 0.6 * much * math.sin(beat * TAU * t + 1), 0))), 'size': flat(much * math.sin(beat * TAU * t))}})
    clips = each(lambda m: raised(m, 1.15, 0.3), small(WADDLE), ('idle', 'walk', 'hurt'))
    return {'Pudding': body, 'Face': face, 'Arms': arms, 'Legs': legs}, one_body(rig), [(n, f, jiggle(m, {'idle': 0.03}.get(n, 0.07))) for n, f, m in clips], None


# ---- cotton candy ----------------------------------------------------------------------------------------------------------------

def cottoncandy():
    ramp = ('#a5d3ee', '#b5d2ee', '#c8d0ec', '#dccbe8', '#eec7e0', '#f8c5da', '#fbcbdc')

    def tone(x, y, z):
        t = (z - 0.38) / 0.36 + 0.35 * math.sin(4.0 * x + 1.2) - 0.25 * y
        return ramp[min(6, max(0, int(t * 6)))]
    ink = '#5d3a55'
    puffs = [((0, 0, 0.6), (0.255, 0.22, 0.21)), ((-0.2, 0, 0.52), (0.135, 0.15, 0.12)), ((0.2, 0, 0.51), (0.14, 0.15, 0.12)), ((-0.225, 0.02, 0.655), (0.12, 0.14, 0.115)), ((0.225, 0.02, 0.65), (0.125, 0.14, 0.12)), ((-0.15, 0.0, 0.79), (0.125, 0.14, 0.105)), ((0.15, 0.0, 0.79), (0.125, 0.14, 0.105)), ((0, 0.0, 0.42), (0.16, 0.15, 0.09)), ((0.0, 0.0, 0.86), (0.135, 0.13, 0.09)), ((0, 0.15, 0.68), (0.2, 0.12, 0.16)), ((0.0, 0.14, 0.5), (0.19, 0.12, 0.13)), ((-0.11, -0.06, 0.425), (0.1, 0.11, 0.075)), ((0.11, -0.06, 0.42), (0.1, 0.11, 0.075))]
    fluff = [painted(blob(c, r, WHITE, 'spine', 2.0, 30, 22), tone) for c, r in puffs]
    fluff += [tube([(0.0, 0, 0.9, 0.075), (0.02, 0, 0.955, 0.055), (0.0, -0.005, 1.0, 0.032), (-0.045, -0.01, 1.02, 0.005)], ramp[6], 'spine', 16, steps=4)]
    front = skin(*puffs[0])
    fluff += [arc(c, r, way, WHITE, 'spine', sink=0.85) for c, r, way in ((puffs[5][0], puffs[5][1], [(-50, 10, 0.003), (-42, 30, 0.012), (-26, 42, 0.003)]), (puffs[3][0], puffs[3][1], [(-55, -5, 0.003), (-50, 15, 0.011), (-38, 28, 0.003)]))]
    fluff += [dab_on(c, r, a, e, (0.007, 0.007, 0.004), WHITE, 'spine', seg=8, rows=6) for c, r, a, e in ((*puffs[6], 20, 20), (*puffs[6], 35, 0), (*puffs[4], 40, 30), (*puffs[5], -10, 35), (*puffs[2], 30, 15))]
    face = [patch((-0.08, 0.645), oval(0.025, 0.036), front, ink, 'eyes', 0.005, 4, 24), patch((-0.072, 0.66), oval(0.009, 0.011), front, WHITE, 'eyes', 0.009, 2, 12), patch((-0.086, 0.628), oval(0.006, 0.006), front, '#c49bb9', 'eyes', 0.009, 2, 10)]
    face += [line([(0.055, 0.66, 0.004), (0.088, 0.645, 0.0075), (0.12, 0.642, 0.004)], front, ink, 'spine', 0.004), line([(0.06, 0.628, 0.004), (0.088, 0.64, 0.0065), (0.12, 0.642, 0.004)], front, ink, 'spine', 0.004)]
    face += [line([(-0.115, 0.71, 0.003), (-0.085, 0.724, 0.0065), (-0.05, 0.712, 0.003)], front, ink, 'spine', 0.004), line([(0.05, 0.704, 0.003), (0.085, 0.712, 0.006), (0.115, 0.7, 0.003)], front, ink, 'spine', 0.004)]
    face += grin(front, -0.045, 0.05, lambda u: 0.585 + 0.007 * u * u, lambda u: 0.585 - 0.066 * (1 - abs(u) ** 2.2) ** 0.65, '#8b3450', ('#f28fa0', 0.024), rim=0.008, color=ink) + [fang(0.012, 0.588, 0.013, 0.024, front, 'spine', 0.008)]
    face += [patch((x, 0.592), oval(0.027, 0.016), front, '#f79cb0', 'spine', 0.004) for x in (-0.125, 0.13)]
    k = lambda z: 0.012 + 0.098 * (z - 0.02) / 0.36
    rows = [(0.02 + 0.36 * i / 12, 0, 0, k(0.02 + 0.36 * i / 12), k(0.02 + 0.36 * i / 12)) for i in range(13)]
    stripes = ('#fdf7f0', '#f7b9cd', '#fdf7f0', '#a6dcd5')
    cone = [twisted(loft([(0.005, 0, 0, 0.004, 0.004)] + rows, lambda x, y, z: stripes[int((math.atan2(y, x) / TAU + 1.001) * 4) % 4], 'hips', seg=44), 0, 0, 13)]
    rig = Rig(hip=0.2, shoulder=(0.27, 0.55), arm=0.22, neck=0.7, top=1.0, legs=False, eyes=(-0.21, 0.645))
    arms = rig.arms('#f6bcd3', ((-0.2, 0.032), (0.3, 0.029), (0.98, 0.027)))
    for m, s in SIDES:
        arms += fingers(m, s, rig, '#f6bcd3', 0.017, 0.026, 3)
    puff = lambda m, base: (lambda t: {**m(t), 'spine': {'size': flat(0.025 * math.sin(2 * TAU * t)), 'turn': (0, 0.03 * math.sin(TAU * t), 0)}})
    wave_ = lambda m: raised(m, 1.5, 0.3, 'R')
    clips = [('idle', 90, puff(wave_(hover(0.1, 0.045, 0, 0.2)), 0)), ('walk', 45, puff(hover(0.12, 0.05, 0.22, 0.25), 0)), ('attack', 30, puff(swoop(0.1), 0)), ('hurt', 24, puff(reel(0.1), 0))]
    return {'Fluff': fluff, 'Face': face, 'Cone': cone, 'Arms': arms}, one_body(rig), clips, None


# ---- the boss: Strawberry Shortcake King --------------------------------------------------------------------------------------------

def strawberry(at_, r, bone='spine', leaves=False, seeds=14, turn=(0, 0, 0)):
    """A berry that stands on its wide end; turned about its foot."""
    h = r * 2.15
    shape = [(0.0, 0.55), (0.06, 0.82), (0.2, 0.99), (0.36, 1.0), (0.58, 0.82), (0.8, 0.5), (0.94, 0.22), (1.0, 0.05)]
    if leaves:  # the big one points down into the crown
        shape = [(0.0, 0.1), (0.12, 0.45), (0.35, 0.82), (0.58, 1.0), (0.76, 0.98), (0.9, 0.75), (0.97, 0.45), (1.0, 0.15)]
    out = [loft([(h * z, 0, 0, r * k, r * k) for z, k in shape], BERRY, bone, seg=28 if leaves else 18)]
    side = lambda z: np_interp(z / h, shape) * r
    for i in range(seeds):
        z = h * (0.16 + 0.66 * ((i * 0.618) % 1))
        a = TAU * i * 0.382
        q = side(z)
        up = (side(z - 0.01 * h) - side(z + 0.01 * h)) / (0.02 * h)
        out.append(fleck((q * math.cos(a), q * math.sin(a), z), (math.cos(a), math.sin(a), up), r * 0.06, r * 0.11, SEED, bone))
    out.append(dab((-side(h * 0.62) * 0.6, -side(h * 0.62) * 0.8, h * 0.62), (-0.6, -0.8, 0.4), (r * 0.12, r * 0.2, r * 0.05), '#f79a96', bone, seg=12, rows=6))
    if leaves:
        for i in range(6):
            a = TAU * i / 6 + 0.3
            u = Vector((math.cos(a), math.sin(a), 0))
            way = [(u * r * 0.1, 1.0, 0.1), (u * r * 0.5, 1.06, 0.26), (u * r * 0.95, 1.02, 0.2), (u * r * 1.25, 1.12, 0.02)]
            out.append(tube([(p.x, p.y, h * z, r * w) for p, z, w in way], ('#6db04b', '#549a3c')[i % 2], bone, 12, 0.3, side=(-u.y, u.x, 0), steps=3, outline=0.8))
        out.append(tube([(0, 0, h, r * 0.1), (r * 0.08, 0, h * 1.13, r * 0.09), (r * 0.3, 0, h * 1.22, r * 0.12)], '#549a3c', bone, 10, steps=3, outline=0.9))
    return [p.turn(*turn).move(*at_) for p in out]


def np_interp(t, shape):
    for (a, p), (b, q) in zip(shape, shape[1:]):
        if t <= b:
            return p + (q - p) * max(0, t - a) / (b - a)
    return shape[-1][1]


def facing(part, face):
    """Whether a face looks to the front (-Y)."""
    a, b, c = (Vector(part.verts[i]) for i in face[:3])
    return (b - a).cross(c - a).y < 0


def tier(z0, z1, r, bone, slices, seed, low, face=0.0):
    """One storey: sponge, a layer of cream with sliced berries, and icing that runs down."""
    h = z1 - z0
    side = lambda z: r
    parts = [loft([(z0, 0, 0, r - 0.012, r - 0.012)] + [(z0 + h * k, 0, 0, r, r) for k in (0.03, 0.2, 0.55, 0.8, 0.97)] + [(z1, 0, 0, r - 0.012, r - 0.012)], SPONGE, bone, seg=72), can(0, 0, z0 + h * 0.3, z0 + h * 0.55, r + 0.004, r + 0.004, CREAM, bone, 0.004, seg=72, outline=0.35)]
    front = lambda x, z: -math.sqrt(max(1e-4, (r + 0.005) ** 2 - x * x))
    for i in range(slices):
        a = TAU * i / slices - math.pi / 2
        if abs((a + math.pi / 2 + math.pi) % TAU - math.pi) < face:
            continue
        w = r * 0.155 if face else r * 0.15
        cut = []
        for k, c, lift in ((1.0, '#d23c45', 0.0), (0.8, '#f28a8c', 0.004), (0.45, '#fbc9c3', 0.007)):
            pts = curve(-w * k, w * k, lambda u: z0 + h * 0.335 + h * 0.17 * k * math.sqrt(max(0, 1 - u * u)) + h * 0.012)
            cut.append(strip(pts, [(x, z0 + h * 0.335 + h * 0.012 * (1 - k)) for x, _ in pts], front, c, bone, lift + 0.002, 3))
        for p in cut:
            p.faces = [f if facing(p, f) else f[::-1] for f in p.faces]
            p.sticker, p.open = False, True
            parts.append(p.turn(0, 0, a + math.pi / 2))
    rng = random.Random(seed)
    for _ in range(int(14 + r * 60)):
        a, z = rng.uniform(0, TAU), z0 + h * rng.choice((rng.uniform(0.05, 0.26), rng.uniform(0.6, 0.72)))
        if abs((a + math.pi / 2 + math.pi) % TAU - math.pi) < face:
            continue
        w = rng.uniform(0.004, 0.008)
        parts.append(fleck((r * math.cos(a), r * math.sin(a), z), (math.cos(a), math.sin(a), 0), w, w * 0.8, SPONGE_DARK, bone))
    parts.append(coat(side, z1 + 0.018, low, CREAM, bone, 0.022, 0.04, 130))
    return parts


def cakeking():
    rig = Rig(hip=0.0, shoulder=(0.225, 0.47), arm=0.3, neck=0.6, top=1.0, legs=False, eyes=(-0.235, 0.485))
    r1, r2, r3 = 0.31, 0.24, 0.17
    A, B, C = 'hips', 'spine', 'head'
    # the face looks out between two tongues of icing
    brow = drips(9, 0.475, 0.555, 8, 1.2)
    low2 = lambda a: 0.545 if abs((a + math.pi / 2 + math.pi) % TAU - math.pi) < 0.62 else brow(a)
    cake = tier(0.0, 0.29, r1, A, 10, 1, drips(10, 0.18, 0.24, 2, 1.1)) + tier(0.29, 0.585, r2, B, 10, 5, low2, 0.75) + tier(0.585, 0.755, r3, C, 9, 9, drips(9, 0.67, 0.72, 4, 1.1))
    cream = []
    n = 22
    for i in range(n):  # the plaited edge around its foot
        a = TAU * i / n
        u, v = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
        c = u * (r1 + 0.025)
        p, q = c - v * 0.042 + u * 0.004, c + v * 0.042 - u * 0.004
        cream.append(tube([(p.x, p.y, 0.014, 0.012), (*(c + u * 0.008).to_2d(), 0.03, 0.034), (q.x, q.y, 0.032, 0.013)], CREAM, A, 10, steps=3).bend(on_floor))
        s0, s1 = c - v * 0.02 + u * 0.034, c + v * 0.026 + u * 0.026
        cream.append(tube([(s0.x, s0.y, 0.045, 0.0015), (*((s0 + s1) / 2 + u * 0.005).to_2d(), 0.036, 0.003), (s1.x, s1.y, 0.03, 0.0015)], CREAM_SHADE, A, 6, steps=2, outline=0))
    berries = []
    for z, r, count, bone, size, skip in ((0.305, 0.277, 14, A, 0.036, 0), (0.6, 0.205, 12, B, 0.032, 0)):
        for i in range(count):
            a = TAU * (i + 0.5 * (bone == A)) / count - math.pi / 2
            x, y = r * math.cos(a), r * math.sin(a)
            if i % 2 == (bone == A):
                berries += strawberry((x, y, z - 0.004), size, bone, seeds=9)
            else:
                cream.append(swirl((x, y, z), size * 1.25, size * 2.0, CREAM, bone, 1.6, size * 0.62, 10))
    for i in range(11):
        a = TAU * i / 11 - math.pi / 2
        u, v = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
        c = u * 0.142
        p, q = c - v * 0.034, c + v * 0.034
        cream.append(tube([(p.x, p.y, 0.782, 0.014), (c.x * 1.05, c.y * 1.05, 0.792, 0.03), (q.x, q.y, 0.79, 0.013)], CREAM, C, 12, steps=3))
    top = crown(0.785, 0.128, 0.105, 7, '#f3bd3e', '#c98a28', C, ('#f7cf5c', '#f7cf5c'), 0.22)
    top = [p for i, p in enumerate(top) if i == 0 or i % 2 == 1]
    for p in top[1:]:  # smaller balls than a slime wears
        mid = p.verts.mean(0)
        p.verts = mid + (p.verts - mid) * 0.62 - (0, 0, 0.008)
    big = strawberry((0.0, 0, 0.785), 0.1, C, True, 34, (0, 0.14, 0))
    front = lambda x, z: -math.sqrt(max(1e-4, (r2 + 0.006) ** 2 - x * x))
    face = eyes(front, 0.095, 0.487, 0.042, 0.038, BROWN, (0.019, 0.021), lid=(0.006, 0.22), look=(0.004, -0.004), rim=0.007)
    face += [tube([(x * k, front(x, z) - 0.012, z, w) for x, z, w in ((0.03, 0.507, 0.013), (0.062, 0.534, 0.018), (0.108, 0.55, 0.018), (0.152, 0.532, 0.008))], CREAM, B, 12, side=(0, 1, 0), steps=4, outline=0.9) for k in (1, -1)]
    face += [dab((0, front(0, 0.455) - 0.022, 0.452), (0, -1, 0.1), (0.046, 0.037, 0.038), '#e23c43', B, outline=0.9, seg=26, rows=14), dab((-0.014, front(0, 0.455) - 0.056, 0.467), (-0.2, -1, 0.5), (0.012, 0.008, 0.004), '#fbb1ae', B)]
    face += [patch((0.148 * k, 0.447), oval(0.026, 0.014), front, '#f59a8c', B, 0.004) for k in (1, -1)]
    whisk = lambda x, z: front(x, z) - 0.012
    half = [(0.0, 0.415, 0.02), (0.035, 0.42, 0.03), (0.08, 0.4, 0.031), (0.125, 0.385, 0.022), (0.163, 0.395, 0.0145), (0.177, 0.422, 0.011), (0.163, 0.443, 0.009), (0.146, 0.432, 0.006)]
    face += [tube([(x * k, whisk(x, z), z, w) for x, z, w in half], CREAM, B, 14, side=(0, 1, 0), steps=5, outline=0.9) for k in (1, -1)]
    face += [line([(x0 * k, z0, 0.001), ((x0 + x1) / 2 * k, (z0 + z1) / 2 + 0.004, 0.0028), (x1 * k, z1, 0.001)], lambda x, z: whisk(x, z) - w_, CREAM_SHADE, B, 0.0) for k in (1, -1) for x0, z0, x1, z1, w_ in ((0.03, 0.426, 0.075, 0.42, 0.028), (0.045, 0.4, 0.11, 0.388, 0.025))]
    face += grin(front, -0.05, 0.054, lambda u: 0.39, lambda u: 0.39 - 0.052 * (1 - abs(u) ** 2.4) ** 0.6, '#6b1f28', ('#ef6f74', 0.02), B, 0.004, 0.006) + [fang(0.026, 0.379, 0.01, 0.018, front, B, 0.008)]
    arms = rig.arms(SPONGE, ((-0.15, 0.04), (0.3, 0.042), (0.55, 0.043), (0.72, 0.044)))
    for k, s in SIDES:
        n = 14
        cuff = [tube([(*rig.along(k, 0.66), 0.046), (*rig.along(k, 0.78), 0.05), (*rig.along(k, 0.92), 0.036)], CREAM, f'armLow{s}', 20, steps=3, round_ends=False)]
        cuff += [blob(Vector(rig.along(k, 0.68)) + 0.042 * (Vector((0.707, 0, 0.707 * k)) * math.cos(q) + Vector((0, 1, 0)) * math.sin(q)), (0.018, 0.018, 0.018), CREAM, f'armLow{s}', seg=10, rows=8) for q in (TAU * i / 7 for i in range(7))]
        arms += cuff
    arms += fist(rig, -1, 'R', 0.052, CREAM, 1.08) + fingers(1, 'L', rig, CREAM, 0.021, 0.052, 4)
    x, y, z = rig.along(-1, 1.08)
    red, white, gold = '#dd4148', '#fdf8ee', '#efb73d'
    band = lambda a, b, c: (red, white)[int((math.atan2(b - y, a - x) / TAU + 1.001) * 4) % 2]
    foot, head_ = z - 0.4, z + 0.26
    staff = [twisted(loft([(foot + (head_ - foot) * i / 36, x, y, 0.0185, 0.0185) for i in range(37)], band, 'gripR', seg=20), x, y, 22), blob((x, y, foot), (0.0185, 0.0185, 0.012), white, 'gripR', seg=14, rows=8)]
    staff += [hoop((x, y, head_ + 0.004), 0.026, 0.0125, gold, 'gripR', seg=20), painted(blob((x, y, head_ + 0.072), (0.063, 0.063, 0.063), red, 'gripR', 2, 40, 16), lambda a, b, c: (red, white)[int((math.atan2(b - y, a - x) / TAU + 1.001) * 8) % 2]), hoop((x, y, head_ + 0.072), 0.065, 0.0105, gold, 'gripR', seg=30)]
    staff += [swirl((x, y, head_ + 0.125), 0.045, 0.075, CREAM, 'gripR', 2.0, 0.024, 14)]
    bones = one_body(rig, 'R', spine=('hips', (0, 0, 0.3), (0, 0, 0.58)), head=('spine', (0, 0, 0.6), (0, 0, 0.95)))
    rest, look = (-0.6, -0.55, -0.02), (0.02, -0.04, 0)
    royal = lambda m: raised(aim(m, rest, look=look), 1.35, 0.55, 'L')
    sway_ = lambda m, much: plus(m, spine=lambda t: (0, much * math.sin(TAU * t), 0), head=lambda t: (0, 1.3 * much * math.sin(TAU * t - 0.8), 0))
    clips = [('idle', 90, sway_(royal(blob_idle), 0.015)), ('walk', 28, sway_(royal(people._sized(blob_hop, 0.7)), 0.04)), ('attack', 32, strike(rest, (-0.45, 0.2, 0.7), (0.05, -0.95, 0.15), look, (-0.6, 0.0, 0), (1.35, 0, 0.15), blob_attack)), ('hurt', 24, sway_(aim(blob_hurt, (-0.8, -0.4, 0.1), look=(-0.2, -0.3, 0)), 0.06)), ('jump', 36, aim(blob_jump, (-0.6, -0.4, 0.3), look=(0, -0.1, 0)))]
    return {'Cake': cake, 'Cream': cream, 'Berries': berries, 'Face': face, 'Crown': top, 'Strawberry': big, 'Arms': arms, 'Staff': staff}, bones, clips, None


MODELS = {
    'donut': monster('donut', 'Horned donut', donut, 1.0, gloss=0.45),
    'croissant': monster('croissant', 'Croissant crab', croissant, 0.95, gloss=0.35),
    'cupcake': monster('cupcake', 'Dizzy cupcake', cupcake, 0.95, gloss=0.4),
    'lollipop': monster('lollipop', 'Twirly lollipop', lollipop, 1.2, gloss=0.9),
    'cookie': monster('cookie', 'Tough cookie', cookie, 1.0, gloss=0.1),
    'macaron': monster('macaron', 'Macaron tower', macarons, 1.15, gloss=0.3),
    'gummybear': monster('gummybear', 'Gummy bear', gummybear, 1.05, gloss=1),
    'waffle': monster('waffle', 'Strong waffle', waffle, 1.15, gloss=0.25),
    'pudding': monster('pudding', 'Wobbly pudding', pudding, 0.8, gloss=0.65),
    'cottoncandy': monster('cottoncandy', 'Cotton candy cloud', cottoncandy, 1.1),
    'cakeking': monster('cakeking', 'Strawberry Shortcake King', cakeking, 2.1, 0.8, gloss=0.35),
}
