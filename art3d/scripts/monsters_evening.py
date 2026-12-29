# Author: Vu Le Minh
"""Visitors of the evening park: ten things that wake up at dusk in Japanese folk tales, and the boss, the sad blue lantern Ao-Andon."""
import numpy as np
import people
from creatures import *  # noqa: F403
from kit import box, can, hoop, prism, smooth_path
from monsters_rain import blush, geta, painted, straw_hat
from monsters_school import small

INK = '#3a2f45'
WOOD, WOOD_DARK, WOOD_LIGHT = '#b98a5c', '#8a5f3f', '#d9b286'
SMOKE, SMOKE_DARK, SMOKE_LIGHT = '#c9bde6', '#a99acb', '#e8e0f6'


# ---- drawing on any surface ---------------------------------------------------------------------------------------
# A surface is a function (u, v) -> point: u metres to the monster's left along the skin, v metres up.

def mix(a, b, t):
    t = min(1, max(0, t))
    return '#%02x%02x%02x' % tuple(round(int(a[k:k + 2], 16) * (1 - t) + int(b[k:k + 2], 16) * t) for k in (1, 3, 5))


def tones(stops, t, steps=16):
    """A color between several, in small steps, so that the palette stays small."""
    t = round(min(1, max(0, t)) * steps) / steps * (len(stops) - 1)
    i = min(len(stops) - 2, int(t))
    return mix(stops[i], stops[i + 1], t - i)


def around(radius, R=0.3, depth=1.0, y=0.0):
    """The surface of something turned on a lathe; radius(v)."""
    return lambda u, v: Vector((radius(v) * math.sin(u / R), y - radius(v) * depth * math.cos(u / R), v))


def ball(center, radius):
    (cx, cy, cz), (rx, ry, rz) = center, radius

    def place(u, v):
        k = max(-0.999, min(0.999, (v - cz) / rz))
        w = math.sqrt(1 - k * k)
        a = u / (rx * max(w, 0.2))
        return Vector((cx + rx * w * math.sin(a), cy - ry * w * math.cos(a), cz + rz * k))
    return place


def lifted(place, u, v, lift, core):
    e = 0.004
    p = Vector(place(u, v))
    n = (Vector(place(u + e, v)) - Vector(place(u - e, v))).cross(Vector(place(u, v + e)) - Vector(place(u, v - e)))
    n = n.normalized() if n.length > 1e-12 else Vector((0, -1, 0))
    return p + (n if n.dot(p - Vector(core)) > 0 else -n) * lift


def _faced(verts, faces, color, bone, core):
    a, b, c = (Vector(verts[i]) for i in faces[len(faces) // 2][:3])
    if (b - a).cross(c - a).dot(a - Vector(core)) < 0:
        faces = [f[::-1] for f in faces]
    part = Part(verts, faces, color, bone, 0.0)
    part.open = True
    return part


def seal(place, mid, rim, color, bone, lift=0.004, rows=3, core=(0, 0, 0.5)):
    """A flat print; rim holds (u, v) offsets around mid."""
    n, (u0, v0) = len(rim), mid
    verts = [tuple(lifted(place, u0, v0, lift, core))] + [tuple(lifted(place, u0 + u * r / rows, v0 + v * r / rows, lift, core)) for r in range(1, rows + 1) for u, v in rim]
    faces = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
    faces += [(1 + (r - 1) * n + i, 1 + r * n + i, 1 + r * n + (i + 1) % n, 1 + (r - 1) * n + (i + 1) % n) for r in range(1, rows) for i in range(n)]
    return _faced(verts, faces, color, bone, core)


def brush(place, way, color, bone, lift=0.006, steps=6, core=(0, 0, 0.5)):
    """A painted stroke through (u, v, half width)."""
    pts = smooth_path(way, steps)
    verts = []
    for i, (u, v, w) in enumerate(pts):
        d = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]
        l = max(1e-9, math.hypot(d[0], d[1]))
        verts += [tuple(lifted(place, u + s * d[1] / l * w, v - s * d[0] / l * w, lift, core)) for s in (1, -1)]
    return _faced(verts, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(len(pts) - 1)], color, bone, core)


def petals(r, turn=0.0, n=5, notch=0.16, inner=0.42):
    """The outline of an open cherry flower."""
    out = []
    for i in range(n * 8):
        t = i / 8 % 1  # across one petal
        k = inner + (1 - inner) * math.sin(math.pi * t) ** 0.6 - notch * max(0, 1 - abs(t - 0.5) / 0.14)
        a = turn + TAU * i / (n * 8) + math.pi / 2
        out.append((r * k * math.cos(a), r * k * math.sin(a)))
    return out


def flower(place, u, v, r, color, mid, bone, turn=0.0, lift=0.004, core=(0, 0, 0.5)):
    return [seal(place, (u, v), petals(r, turn), color, bone, lift, 3, core), seal(place, (u, v), [(r * 0.2 * math.cos(TAU * i / 8), r * 0.2 * math.sin(TAU * i / 8)) for i in range(8)], mid, bone, lift + 0.002, 1, core)]


def cloudlet(place, u, v, s, color, line_, bone, lift=0.004, core=(0, 0, 0.5), flip=1):
    """The curled cloud of old kimono cloth."""
    rim = []
    for i in range(40):
        a = TAU * i / 40
        k = 1 + 0.13 * abs(math.sin(2.5 * a + 0.4)) + 0.1 * math.sin(a + 1)
        rim.append((flip * s * 1.25 * k * math.cos(a), s * 0.62 * k * math.sin(a)))
    if flip < 0:
        rim.reverse()
    curl = [(flip * s * (0.12 + (0.05 + 0.36 * t) * math.cos(7.6 * t + 0.5)), s * (0.02 + (0.05 + 0.36 * t) * math.sin(7.6 * t + 0.5)), s * 0.055 * (0.5 + 0.7 * math.sin(math.pi * min(1, t + 0.12)))) for t in (i / 12 for i in range(13))]
    tail_ = [(flip * s * x, s * y, s * w) for x, y, w in ((-1.1, -0.18, 0.02), (-0.75, -0.32, 0.055), (-0.35, -0.36, 0.05), (0.0, -0.33, 0.015))]
    return [seal(place, (u, v), rim, color, bone, lift, 4, core)] + [brush(place, [(u + a, v + b, w) for a, b, w in way], line_, bone, lift + 0.003, 3, core) for way in (curl, tail_)]


def shell(fn, nu, nv, thick, color, bone='spine', core=(0, 0), outline=1.0):
    """A cloth between s, t in 0..1 with some thickness; fn(s, t) is its outside."""
    grid = [[Vector(fn(i / nu, j / nv)) for i in range(nu + 1)] for j in range(nv + 1)]
    low = []
    for j in range(nv + 1):
        row = []
        for i in range(nu + 1):
            du = grid[j][min(i + 1, nu)] - grid[j][max(i - 1, 0)]
            dv = grid[min(j + 1, nv)][i] - grid[max(j - 1, 0)][i]
            n = du.cross(dv)
            n = n.normalized() if n.length > 1e-12 else Vector((0, -1, 0))
            p = grid[j][i]
            row.append(p - (n if n.x * (p.x - core[0]) + n.y * (p.y - core[1]) > 0 else -n) * thick)
        low.append(row)
    w, m = nu + 1, (nu + 1) * (nv + 1)
    verts = [tuple(p) for g in (grid, low) for row in g for p in row]
    faces = [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(nv) for i in range(nu)]
    faces += [tuple(m + k for k in reversed(f)) for f in faces]
    rim = [i for i in range(nu)] + [j * w + nu for j in range(nv)] + [nv * w + i for i in range(nu, 0, -1)] + [j * w for j in range(nv, 0, -1)]
    faces += [(a, m + a, m + b, b) for a, b in zip(rim, rim[1:] + rim[:1])]
    return Part(verts, faces, color, bone, outline)


def shut(front, x, z, w, up, r=0.0065, color=INK, bone='eyes', sides=(1, -1), lift=0.004):
    """Closed eyes: up above 0 is a happy arch, below 0 a sleeping one."""
    return [line([((x + w * q) * k, z + up * (1 - q * q) ** 0.8, r * (1.15 - 0.55 * q * q)) for q in (-1, -0.72, -0.38, 0, 0.38, 0.72, 1)], front, color, bone, lift, steps=2) for k in sides]


def dots(front, x, z, w, h, bone='eyes', color=INK, lift=0.004, cx=0.0):
    """Two dark eyes with a light."""
    out = []
    for k in (1, -1):
        out += [patch((cx + x * k, z), oval(w, h), front, color, bone, lift, 4, 26), patch((cx + x * k + w * 0.28, z + h * 0.36), oval(w * 0.34, h * 0.3), front, WHITE, bone, lift * 1.8, 2, 12)]
    return out


def smile(front, w, z, deep, r=0.005, bone='spine', color=INK, lift=0.004, cx=0.0):
    return [line([(cx - w, z, r * 0.6), (cx - w * 0.5, z - deep * 0.8, r), (cx, z - deep, r * 1.1), (cx + w * 0.5, z - deep * 0.8, r), (cx + w, z, r * 0.6)], front, color, bone, lift)]


def chain(names, start='hips', *points):
    """Bones one after another through the points."""
    out, up = {}, start
    for n, a, b in zip(names, points, points[1:]):
        out[n], up = (up, a, b), n
    return out


def stem(way, bones):
    """Which bone holds a tail: way goes along (height, bone index)."""
    def bone(x, y, z):
        for (z0, a), (z1, b) in zip(way, way[1:]):
            if z <= z1:
                t = fade(z, z0, z1)
                return {bones[a]: 1.0} if a == b else {bones[a]: 1 - t, bones[b]: t}
        return {bones[way[-1][1]]: 1.0}
    return bone


def drifting(move, waves=1.0, **sway):
    """Adds the late swing of hanging or burning things: bone=(how much, delay)."""
    def pose(t):
        out = move(t)
        for b, (much, late) in sway.items():
            a = TAU * waves * t - late
            out[b] = {'turn': (0.6 * much * math.cos(a), much * math.sin(a), 0)}
        return out
    return pose


FLOAT = {'root': (None, (0, 0, 0), (0, 0, 0.1))}


# ---- the paper lantern -------------------------------------------------------------------------------------------------

def chochin():
    cz, H, W = 0.55, 0.265, 0.3
    n = 9
    rad = lambda z: W * max(0.05, 1 - abs((z - cz) / (H * 1.12)) ** 2.5) ** (1 / 2.5)
    ribbed = lambda z: rad(z) * (1 - 0.018 * (0.5 + 0.5 * math.cos(TAU * n * (z - cz + H) / (2 * H))) ** 3)
    paper = ('#fff0b4', '#ffdf9c', '#fcc48f', '#f6a894', '#ee949c', '#e78a98')

    def glow(x, y, z):
        d = math.hypot(math.hypot(x, z - cz + 0.02) / 0.3, 0.9 * fade(y, -0.24, 0.05))
        return tones(paper, d * 0.98, 20)
    zs = [cz - H + 2 * H * i / 36 for i in range(37)]
    body = [loft([(z, 0, 0, ribbed(z), ribbed(z)) for z in zs], glow, 'spine', seg=86)]
    place = around(rad)
    for i in range(1, n):
        z = cz - H + 2 * H * i / n
        body.append(hoop((0, 0, z), ribbed(z) + 0.0005, 0.0032, '#dd8a80', 'spine', seg=60, outline=0))
    for u, v, r, a in ((-0.2, 0.67, 0.062, 0.2), (-0.262, 0.52, 0.055, 0.6), (-0.19, 0.4, 0.056, 0.1), (0.25, 0.47, 0.045, 0.5), (0.23, 0.36, 0.034, 0.0), (0.21, 0.71, 0.05, 0.9), (0.5, 0.6, 0.065, 0.3), (0.62, 0.42, 0.05, 0.7), (-0.5, 0.62, 0.05, 0.4), (-0.66, 0.44, 0.066, 0.0), (0.85, 0.58, 0.06, 0.2), (-0.9, 0.66, 0.045, 0.8)):
        body += flower(place, u, v, r, '#dd6f86', '#f8c6b6', 'spine', a)
    front = lambda x, z: -math.sqrt(max(1e-4, rad(z) ** 2 - x * x))
    face = shut(front, 0.098, 0.575, 0.042, 0.03, 0.0075)
    face += blush(front, 0.148, 0.51, '#f08f86', 0.036, 0.025, 'spine')
    face += grin(front, -0.042, 0.042, lambda u: 0.531, lambda u: 0.531 - 0.052 * (1 - abs(u) ** 2.4) ** 0.6, '#8e3340', ('#f07f74', 0.02), 'spine', 0.004, 0.0065, INK)
    dark, darker = '#5a4f63', '#443b4f'
    cap = [can(0, 0, cz + H - 0.03, cz + H + 0.035, 0.155, 0.145, dark, 'spine', 0.012, 36), can(0, 0, cz + H + 0.012, cz + H + 0.02, 0.153, 0.151, darker, 'spine', 0.002, 36, 0), hoop((0, 0, cz + H - 0.022), 0.155, 0.012, darker, 'spine', seg=36, outline=0.7)]
    cap += [tube([(-0.085, 0, cz + H + 0.02, 0.0125), (-0.085, 0, cz + H + 0.09, 0.0125), (-0.055, 0, cz + H + 0.15, 0.0125), (0, 0, cz + H + 0.172, 0.0125), (0.055, 0, cz + H + 0.15, 0.0125), (0.085, 0, cz + H + 0.09, 0.0125), (0.085, 0, cz + H + 0.02, 0.0125)], darker, 'spine', 12, side=(0, 1, 0), steps=5)]
    cap += [can(0, 0, cz - H - 0.03, cz - H + 0.03, 0.095, 0.115, '#7b5a53', 'spine', 0.01, 32), hoop((0, 0, cz - H + 0.012), 0.112, 0.009, '#8f6b60', 'spine', seg=32, outline=0.5)]
    z = cz - H - 0.03
    tassel = [tube([(0, 0, z + 0.01, 0.006), (0, 0, z - 0.035, 0.006)], '#a83f3b', 'tail1', 8, steps=1), blob((0, 0, z - 0.05), (0.03, 0.03, 0.025), '#cf5a4c', 'tail1', seg=16, rows=10)]
    tassel += [loft([(z - 0.17, 0, 0, 0.052, 0.052), (z - 0.166, 0, 0, 0.058, 0.058), (z - 0.12, 0, 0, 0.045, 0.045), (z - 0.075, 0, 0, 0.024, 0.024), (z - 0.068, 0, 0, 0.01, 0.01)], '#cf5a4c', lambda x, y, h: {'tail1': fade(h, z - 0.15, z - 0.09), 'tail2': 1 - fade(h, z - 0.15, z - 0.09)}, seg=36).bend(lambda x, y, h: (lambda k: (x * k, y * k, h + 0.008 * math.sin(5 * math.atan2(y, x))))(1 - 0.12 * abs(math.sin(5 * math.atan2(y, x)))))]
    bones = {**FLOAT, 'hips': ('root', (0, 0, cz), (0, 0, cz + 0.1)), 'spine': ('hips', (0, 0, cz + 0.1), (0, 0, cz + 0.3)), 'eyes': ('spine', (0, -0.28, 0.585), (0, -0.28, 0.645)), **chain(('tail1', 'tail2'), 'spine', (0, 0, z), (0, 0, z - 0.09), (0, 0, z - 0.17))}
    clips = [('idle', 90, hover(0.03, 0.035)), ('walk', 45, plus(hover(0.05, 0.04, 0.2), hips=lambda t: (0, 0.12 * math.sin(TAU * t), 0))), ('attack', 30, swoop(0.04)), ('hurt', 24, reel(0.04))]
    return {'Lantern': body, 'Face': face, 'Cap': cap, 'Tassel': tassel}, bones, clips, None


# ---- a pair of sandals ----------------------------------------------------------------------------------------------------

def smoke(x, y, z, high, bones, r=0.05, k=1, colors=(SMOKE, SMOKE_LIGHT)):
    """A wisp that curls up from (x, y, z)."""
    w = lambda q: (x + k * q[0] * high, y + q[3] * high, z + q[1] * high, q[2] * r)
    way = [w(q) for q in ((0.0, -0.04, 0.55, 0), (-0.09, 0.12, 1.05, 0), (-0.06, 0.3, 1.0, 0), (0.09, 0.45, 0.78, 0), (0.13, 0.6, 0.62, 0), (0.03, 0.76, 0.42, 0), (0.0, 0.88, 0.25, 0), (0.05, 1.0, 0.03, 0))]
    hold = stem(((z + 0.15 * high, 0), (z + 0.4 * high, 1), (z + 0.6 * high, 1), (z + 0.85 * high, 2), (z + 2 * high, 2)), bones)
    parts = [tube(way, colors[0], hold, 16, 0.72, side=(1, 0, 0), steps=6)]
    parts.append(tube([(a + 0.1 * r * k, b - c * 0.66, h, c * 0.26) for a, b, h, c in way[1:6]], colors[1], hold, 8, 0.5, side=(1, 0, 0), steps=4, outline=0))
    return parts


def getas():
    bodies, faces, straps, wisps = [], [], [], []
    bones = {**FLOAT, 'hips': ('root', (0, 0, 0), (0, 0, 0.1))}
    for k, s in SIDES:
        b, x0 = f'block{s}', 0.172 * k
        c, r = (x0, 0, 0.185), (0.158, 0.2, 0.118)
        front = skin(c, r, 3.0)
        top = lambda x, y: c[2] + r[2] * max(0.02, 1 - abs((x - c[0]) / r[0]) ** 3 - abs(y / r[1]) ** 3) ** (1 / 3)
        bodies.append(blob(c, r, lambda x, y, z: tones(('#c69467', '#dfb184', '#ecc79b'), (z + 0.125) / 0.2), b, 3.0, 40, 26))
        for a in (0.62, 0.35):
            bodies.append(line([(x0 - 0.13, 0.185 - 0.1 * a, 0.0012), (x0, 0.176 - 0.13 * a, 0.0022), (x0 + 0.13, 0.185 - 0.1 * a, 0.0012)], front, '#c9986a', b, 0.001))
        for m in (1, -1):
            for q in (-0.105, 0.1):
                bodies.append(box((x0 + m * 0.087, q, 0.045), (0.085, 0.09, 0.09), '#c4925f', b, 0.012))
        for m in (1, -1):
            pts = [(0.004, -0.188, 0.027), (0.022, -0.13, 0.034), (0.07, -0.06, 0.04), (0.118, 0.02, 0.036), (0.14, 0.08, 0.026)]
            way = []
            for q, y, w in pts:
                way.append((x0 + m * q, y, top(x0 + m * min(q, 0.135), max(-0.172, y)) + (0.012 if y > -0.15 else -0.012), w))
            straps.append(tube(way, '#c14f56', b, 14, 0.5, side=(m * 0.75, 0.65, 0), steps=6))
            for q, y in ((0.05, -0.088), (0.098, -0.02), (0.13, 0.05)):
                p = Vector((x0 + m * q, y, top(x0 + m * q, y) + 0.034))
                straps += [dab(p + Vector((0.011 * math.cos(TAU * i / 5 + 0.3), 0.011 * math.sin(TAU * i / 5 + 0.3), -0.002)), (0.35 * m, -0.25, 1), (0.0078, 0.0078, 0.005), '#f3c1b4', b, seg=8, rows=6) for i in range(5)] + [dab(p, (0.35 * m, -0.25, 1), (0.005, 0.005, 0.006), '#e2a04a', b, seg=8, rows=6)]
        straps.append(tube([(x0, -0.18, 0.282, 0.016), (x0, -0.204, 0.258, 0.017), (x0, -0.207, 0.238, 0.011)], '#a83f48', b, 12, 0.7, steps=3))
        shift = lambda parts: [p.move(x0) for p in parts]
        flat_ = skin((0, c[1], c[2]), r, 3.0)
        faces += shift(shut(flat_, 0.068, 0.186, 0.026, 0.017 if k < 0 else -0.015, 0.0052, bone=f'eyes{s}') + blush(flat_, 0.1, 0.15, '#f0a07f', 0.023, 0.016, b) + smile(flat_, 0.023, 0.168, 0.015, 0.0046, b))
        names = (b, f'wisp{s}', f'curl{s}')
        wisps += smoke(x0 + 0.005, 0.03, 0.285, 0.36 if k > 0 else 0.42, names, 0.05, k)
        bones.update({b: ('hips', (x0, 0, 0), (x0, 0, 0.2)), f'eyes{s}': (b, (x0, -0.2, 0.186), (x0, -0.2, 0.24)), f'wisp{s}': (b, (x0, 0.03, 0.34), (x0, 0.03, 0.47)), f'curl{s}': (f'wisp{s}', (x0, 0.03, 0.49), (x0, 0.03, 0.63))})

    def clack(step=0.0, hop=0.0, wind=0.0, hit=0.0, daze=0.0):
        """One sandal after the other."""
        def pose(t):
            a, out = TAU * t, {}
            w, h = pulse(t, 0, 0.3, 0.38, 0.5), pulse(t, 0.38, 0.5, 0.62, 1)
            k_, shake = pulse(t, 0, 0.15, 0.4, 1), math.sin(6 * math.pi * t) * (1 - t)
            out['hips'] = {'move': (0, 0.09 * wind * w - 0.3 * hit * h + 0.1 * daze * k_, 0.08 * hit * h), 'turn': (-0.25 * wind * w + 0.35 * hit * h - 0.2 * daze * k_, 0.1 * daze * shake, 0)}
            for m, s in SIDES:
                lift = max(0, math.sin(a) * m)
                idle_ = 0.02 * max(0, math.sin(2 * a + (m < 0) * math.pi))
                out[f'block{s}'] = {'move': (0, -0.05 * step * math.cos(a) * m, step * lift * hop + idle_ * (not step) * (1 - daze)), 'turn': (-0.35 * step * lift, 0.1 * step * lift * m, 0.12 * step * math.cos(a) * m + 0.15 * daze * shake * m)}
                out[f'eyes{s}'] = {'size': 1 + 0.4 * daze * k_}
                out[f'wisp{s}'] = {'turn': (-0.3 * step + 0.08 * math.cos(a - 1), 0.14 * math.sin(a + m), 0)}
                out[f'curl{s}'] = {'turn': (-0.25 * step, 0.3 * math.sin(a + m - 1.1), 0)}
            return out
        return pose
    clips = [('idle', 60, clack()), ('walk', 22, clack(1, 0.13)), ('attack', 30, clack(0, 0, 1, 1)), ('hurt', 24, clack(daze=1))]
    return {'Sandals': bodies, 'Straps': straps, 'Faces': faces, 'Smoke': wisps}, bones, clips, None


# ---- the wall that walks ----------------------------------------------------------------------------------------------------

def leaf(way, color, bone, wide=(1, 0, 0), flat_=0.3):
    return tube(way, color, bone, 10, flat_, side=wide, steps=3)


def nurikabe():
    stone = ('#8d8d98', '#a3a2ad', '#b6b4bc', '#c6c3c8')
    moss, moss_dark, moss_light = '#8f9b4a', '#6f7d3a', '#b3b966'
    rng = random.Random(4)
    rig = Rig(hip=0.17, leg_x=0.17, ankle=0.08, neck=0.6, top=0.95, eyes=(-0.24, 0.54))
    body = [blob((0, 0, 0.49), (0.315, 0.175, 0.345), '#6c6b77', 'spine', 6, 40, 20)]
    D = 0.215

    def brick(x0, x1, z0, z1, tone=None, d=D):
        """A stone that goes right through the wall."""
        t = rng.randrange(3) if tone is None else tone
        c, r = ((x0 + x1) / 2, 0, (z0 + z1) / 2), ((x1 - x0) / 2 - 0.004, d, (z1 - z0) / 2 - 0.004)
        body.append(blob(c, r, lambda x, y, z: tones((stone[t], stone[min(3, t + 1)]), 0.5 + z / r[2] * 0.6, 5), 'spine', 5.5, 34, 18))
        return c, r
    placed = [brick(-0.345, -0.125, 0.14, 0.33), brick(-0.125, 0.105, 0.14, 0.33), brick(0.105, 0.345, 0.14, 0.33)]
    placed += [brick(-0.36, -0.215, 0.33, 0.49), brick(-0.36, -0.215, 0.49, 0.66)]
    placed += [brick(0.215, 0.36, 0.33, 0.52), brick(0.215, 0.36, 0.52, 0.66)]
    fc, fr = brick(-0.215, 0.215, 0.33, 0.66, 2, 0.235)
    placed += [brick(-0.34, -0.1, 0.66, 0.83), brick(-0.1, 0.13, 0.66, 0.85), brick(0.13, 0.34, 0.66, 0.83)]
    front = skin(fc, fr, 5.5)
    face = dots(front, 0.115, 0.53, 0.028, 0.038) + smile(front, 0.036, 0.485, 0.02, 0.0062)
    for x, z, w in ((-0.17, 0.4, 0.02), (0.15, 0.62, 0.017), (0.06, 0.38, 0.012)):
        body.append(patch((x, z), oval(w, w * 0.55), front, '#a8a6b0', 'spine', 0.002, 2, 14))
    green = [blob((0, 0, 0.845), (0.35, 0.225, 0.06), moss, 'spine', 4.2, 44, 14)]
    for i in range(34):  # bumps on top
        x, y = rng.uniform(-0.31, 0.31), rng.uniform(-0.19, 0.19)
        green.append(blob((x, y, 0.89 + 0.012 * rng.random()), (0.045, 0.04, 0.022), (moss, moss_light, moss)[i % 3], 'spine', 2, 12, 8, 0.45))
    rim = []
    for i in range(30):
        u = i / 30 * 4
        side, t = int(u), u - int(u)
        rim.append({0: (-0.34 + 0.68 * t, -0.222, 0, -1), 1: (0.352, -0.21 + 0.42 * t, 1, 0), 2: (0.34 - 0.68 * t, 0.222, 0, 1), 3: (-0.352, 0.21 - 0.42 * t, -1, 0)}[side])
    for i, (x, y, nx, ny) in enumerate(rim):  # leaves that hang over the edge
        middle = ny < 0 and abs(x) < 0.2
        long = (0.075 if middle else 0.15 + 0.13 * rng.random() * (abs(x) / 0.35)) * rng.uniform(0.85, 1.15)
        for j, z in enumerate((0.0, 0.42, 0.78)[: 1 if middle else 3]):
            w = 0.05 * (1 - 0.35 * z)
            q = 0.018 * math.sin(i * 2.1 + j)
            green.append(leaf([(x + q, y + 0.0, 0.875 - long * z, w * 0.5), (x + nx * 0.028 + q, y + ny * 0.028, 0.835 - long * z, w), (x + nx * 0.03, y + ny * 0.03, 0.78 - long * z, w * 0.62), (x + nx * 0.022, y + ny * 0.022, 0.745 - long * z, 0.004)], (moss, moss_light, moss_dark)[(i + j) % 3], 'spine', (abs(ny), abs(nx), 0)))
    for x, y, z, w in ((-0.29, -1, 0.3, 0.035), (-0.27, -1, 0.42, 0.03), (0.24, -1, 0.3, 0.036), (0.3, -1, 0.255, 0.024), (0.05, -1, 0.17, 0.026), (0.2, 1, 0.4, 0.04), (-0.15, 1, 0.25, 0.036), (0.0, 1, 0.55, 0.03)):
        for dx, dz, q in ((0, 0, 1), (0.9, 0.35, 0.65), (-0.7, -0.5, 0.6), (0.3, -0.8, 0.45)):
            green.append(dab((x + dx * w, y * (D - 0.004 - 0.004 * (abs(x) > 0.27)), z + dz * w), (0, y, 0.15), (w * q, w * q * 0.7, 0.009), (moss, moss_light)[q < 0.7], 'spine', seg=12, rows=6))
    sprigs = []
    for k, x in ((1, 0.21), (-1, -0.21)):
        s = 'L' if k > 0 else 'R'
        sprigs.append(tube([(x, 0, 0.88, 0.009), (x + 0.01 * k, 0, 0.93, 0.008), (x + 0.012 * k, 0, 0.955, 0.007)], moss_dark, f'sprig{s}', 8, steps=2))
        for dx, dz, l in ((1, 0.5, 0.12), (-1, 0.75, 0.115), (0.12, 1.25, 0.075)):
            d = Vector((dx, 0, dz)).normalized()
            p = Vector((x + 0.012 * k, 0, 0.945))
            sprigs.append(tube([(*(p + d * l * q), w) for q, w in ((0, 0.008), (0.3, 0.026), (0.6, 0.029), (0.88, 0.014), (1, 0.003))], (moss, moss_light, moss)[int(abs(dx * 2)) % 3], f'sprig{s}', 12, 0.35, side=(-d.z, 0, d.x), steps=4))
    legs = []
    for k, s in SIDES:
        x = rig.leg_x * k
        legs += [tube([(x, 0, 0.24, 0.08), (x, 0, 0.09, 0.085)], '#84838f', rig.leg_bone(s), 16, steps=2), blob((x, -0.035, 0.072), (0.128, 0.165, 0.078), lambda a, b, z: tones((stone[0], stone[2]), 0.5 + z / 0.1, 5), f'foot{s}', 2.4, 30, 16).bend(on_floor)]
        legs.append(dab((x - 0.03, -0.11, 0.137), (0, -0.5, 1), (0.035, 0.02, 0.004), stone[3], f'foot{s}', seg=12, rows=6))
    bones = one_body(rig, **{f'sprig{s}': ('spine', (0.21 * k, 0, 0.88), (0.21 * k, 0, 0.97)) for k, s in SIDES})
    grow = lambda m: drifting(m, 1, sprigL=(0.16, 0.3), sprigR=(0.16, 1.2))
    fall = plus(people._sized(attack, 0.7), spine=lambda t: (0.45 * pulse(t, 0.38, 0.5, 0.65, 1) - 0.12 * pulse(t, 0, 0.3, 0.38, 0.5), 0, 0))
    clips = [(n_, f, grow(m)) for n_, f, m in swapped(small(WADDLE), attack=fall)]
    return {'Stones': body, 'Moss': green, 'Face': face, 'Sprigs': sprigs, 'Feet': legs}, bones, clips, None


# ---- the bean washer ----------------------------------------------------------------------------------------------------------

def azuki():
    skin_, shade, robe, robe_dark, mark = '#f0d3ac', '#dcb78c', '#80668c', '#5f4a6d', '#b497b6'
    rows = [(0.03, 0, 0, 0.16, 0.15), (0.05, 0, 0, 0.215, 0.2), (0.12, 0, 0, 0.255, 0.235), (0.22, 0, 0, 0.262, 0.24), (0.34, 0, 0, 0.245, 0.222), (0.46, 0, 0, 0.215, 0.196), (0.57, 0, 0, 0.19, 0.176), (0.66, 0, 0, 0.155, 0.147), (0.73, 0, 0, 0.1, 0.096), (0.755, 0, 0, 0.05, 0.05)]
    rad = lambda z: next((a[3] + (b[3] - a[3]) * (z - a[0]) / (b[0] - a[0]) for a, b in zip(rows, rows[1:]) if z <= b[0]), 0.05)
    front = front_of(rows)
    rig = Rig(hip=0.1, leg_x=0.1, ankle=0.05, shoulder=(0.18, 0.43), arm=0.28, neck=0.5, top=0.9, eyes=(-0.18, 0.585))
    body = [loft(rows, lambda x, y, z: tones((shade, skin_, skin_), z / 0.3), 'spine', seg=50)]
    body += [blob((0.1 * k, -0.06, 0.04), (0.08, 0.1, 0.045), skin_, f'foot{s}', 2.3, 22, 12).bend(on_floor) for k, s in SIDES]
    face = dots(front, 0.085, 0.575, 0.02, 0.029) + blush(front, 0.128, 0.527, '#ef9d83', 0.03, 0.022, 'spine') + smile(front, 0.024, 0.548, 0.015, 0.0052)
    hat = straw_hat(0.67, 0.36, 0.215, 'head', (-0.3, 0.04, 0), 0.03)
    hat += [p.turn(-0.3, 0.04, 0, about=(0, 0, 0.67)).move(0, 0.03, 0) for p in (hoop((0, 0, 0.855), 0.068, 0.017, '#b58c4b', 'head', seg=24), blob((0, 0, 0.868), (0.062, 0.062, 0.024), '#cda25a', 'head', seg=20, rows=8))]
    gown = []
    for k, s in SIDES:  # a jacket that hangs open
        def cloth(q, t, k=k):
            z = 0.485 - 0.3 * t - 0.02 * math.sin(math.pi * q)
            a = k * (0.62 + (math.pi - 0.62) * q)
            R = rad(z) + 0.022 + 0.05 * t ** 1.5 * math.sin(math.pi * min(1, q * 1.5 + 0.1))
            return R * math.sin(a), -R * 0.93 * math.cos(a), z
        gown.append(shell(cloth, 22, 10, 0.02, lambda x, y, z: robe_dark if z < 0.212 else robe, 'spine'))
        place = lambda u, v, k=k: Vector(cloth(u, (0.485 - v) / 0.3))
        core = (0, 0, 0.35)
        ring = lambda m: [(0.075 * m * math.cos(TAU * i / 24), 0.056 * m * math.sin(TAU * i / 24)) for i in range(24)]
        for u, v in ((0.36, 0.325), (0.78, 0.33)):
            gown += [seal(place, (u, v), [(a * (1 + 0.1 * math.sin(5 * TAU * i / 24)), b * (1 + 0.1 * math.sin(5 * TAU * i / 24))) for i, (a, b) in enumerate(ring(0.9))], mark, 'spine', 0.004, 3, core)]
            gown += [brush(place, [(u + 0.055 * t * math.cos(8.5 * t), v + 0.042 * t * math.sin(8.5 * t), 0.0065) for t in (0.08 + 0.92 * i / 12 for i in range(13))], robe_dark, 'spine', 0.007, 2, core)]
    arms = rig.arms(robe, ((-0.12, 0.06), (0.2, 0.068), (0.5, 0.07), (0.78, 0.074)))
    for k, s in SIDES:
        x, y, z = rig.along(k, 0.79)
        arms += [tube([(*rig.along(k, 0.75), 0.077), (*rig.along(k, 0.81), 0.077)], robe_dark, rig.arm_bone(k, s), 20, side=(0, 1, 0), steps=1, round_ends=False, outline=0.7)]
        arms += [blob(rig.along(k, 1.0), (0.052, 0.05, 0.052), skin_, f'hand{s}', seg=22, rows=14)]
    by, bz = -0.335, 0.335
    bowl = [loft([(bz - 0.07, 0, by, 0.075, 0.07), (bz - 0.064, 0, by, 0.09, 0.085), (bz - 0.02, 0, by, 0.128, 0.12), (bz + 0.028, 0, by, 0.147, 0.137), (bz + 0.034, 0, by, 0.143, 0.133), (bz + 0.022, 0, by, 0.12, 0.112)], '#b9804c', 'bowl', seg=44), hoop((0, by, bz + 0.029), (0.147, 0.137), 0.0115, '#cf9a62', 'bowl', seg=40), hoop((0, by, bz - 0.022), (0.128, 0.12), 0.005, '#93603a', 'bowl', seg=40, outline=0)]
    rng = random.Random(9)
    beans, ring = [], [(0, 0)] + [(0.045, TAU * i / 6) for i in range(6)] + [(0.09, TAU * i / 12 + 0.2) for i in range(12)]
    for i, (q, a) in enumerate(ring):
        p = (q * math.cos(a), by + q * 0.92 * math.sin(a), bz + 0.075 - 4.2 * q * q + rng.uniform(-0.004, 0.004))
        beans += [blob(p, (0.028, 0.025, 0.023), ('#8e2b3b', '#7a2233', '#a03a46')[i % 3], 'beans', seg=14, rows=10, outline=0.7), dab((p[0] - 0.008, p[1] - 0.014, p[2] + 0.016), (-0.3, -0.6, 0.8), (0.007, 0.0045, 0.003), '#e7a0a0', 'beans', seg=8, rows=6)]
    knot = [tube([(0.1 * math.sin(a) * 2.6, front(0, 0.19) * math.cos(a) - 0.012, 0.19 + 0.02 * abs(a), 0.01) for a in (-0.9, -0.5, 0, 0.5, 0.9)], '#a9803f', 'spine', 10, steps=3)]
    fy = front(0, 0.19) - 0.022
    for k in (1, -1):
        knot += [tube([(0, fy, 0.19, 0.008), (0.045 * k, fy - 0.012, 0.21, 0.011), (0.066 * k, fy - 0.006, 0.19, 0.011), (0.04 * k, fy - 0.008, 0.178, 0.01), (0, fy, 0.188, 0.008)], '#c59b55', 'spine', 10, steps=3, outline=0.7), tube([(0, fy, 0.188, 0.008), (0.022 * k, fy - 0.004, 0.155, 0.009), (0.032 * k, fy + 0.002, 0.13, 0.009)], '#c59b55', 'spine', 10, steps=2, outline=0.7)]
    knot.append(blob((0, fy - 0.004, 0.19), (0.015, 0.012, 0.015), '#a9803f', 'spine', seg=12, rows=8, outline=0.7))
    bones = one_body(rig, bowl=('spine', (0, by, bz - 0.05), (0, by, bz + 0.05)), beans=('bowl', (0, by, bz + 0.02), (0, by, bz + 0.1)))

    def washing(move, shake=0.0, throw=0.0):
        """He rocks the bowl: shoki shoki shoki."""
        def pose(t):
            out, a = move(t), TAU * t
            w, h = throw * pulse(t, 0, 0.3, 0.38, 0.5), throw * pulse(t, 0.38, 0.5, 0.65, 1)
            q = shake * math.sin(3 * a)
            out['bowl'] = {'move': (0.012 * q, 0.03 * w - 0.05 * h, 0.04 * h + 0.004 * q), 'turn': (-0.2 * w + 0.35 * h, 0.12 * q, 0)}
            out['beans'] = {'move': (0, -0.12 * h, 0.02 * abs(q) + 0.16 * h), 'size': (1, 1 + 0.15 * abs(q) + 0.5 * h, 1)}
            for k, s in SIDES:
                out[f'reach{s}'] = (-0.14 * k + 0.05 * q, -0.98 + 0.05 * w - 0.12 * h, -0.36 + 0.12 * h - 0.05 * w)
            return out
        return pose
    k_ = lambda m: people._sized(m, 0.6)
    clips = [('idle', 90, washing(people.idle, 1)), ('walk', 24, washing(k_(waddle), 0.4)), ('attack', 30, washing(k_(attack), 0, 1)), ('hurt', 24, washing(k_(hurt), 0.8))]
    return {'Body': body, 'Face': face, 'Hat': hat, 'Jacket': gown, 'Arms': arms, 'Bowl': bowl, 'Beans': beans, 'Rope': knot}, bones, clips, None


# ---- the ghost with a moon for a head --------------------------------------------------------------------------------------------

def moonface():
    c, r = (0, 0, 0.75), (0.235, 0.225, 0.235)
    head = [blob(c, r, lambda x, y, z: tones(('#cfc9ea', '#e3dff3', '#f6f3fb', '#fffdf6'), 0.55 + 1.5 * z - 0.9 * x - 0.6 * y - 0.05), 'head', 2.0, 52, 34)]
    for a, e, w in ((38, 22, 0.034), (55, -6, 0.024), (24, -18, 0.018), (150, 20, 0.04), (200, -12, 0.03), (-120, 28, 0.026)):  # seas of the moon
        head.append(dab_on(c, r, a, e, (w * 1.15, w, 0.003), '#d9d3ee', 'head', seg=18, rows=6))
    head += [arc(c, r, [(-52, 18, 0.004), (-46, 36, 0.013), (-34, 48, 0.004)], WHITE, 'head', sink=0.85)]
    names = ('spine', 'tail1', 'tail2', 'tail3')
    way = [(0, 0, 0.6, 0.12), (0, 0, 0.5, 0.165), (0.01, 0, 0.41, 0.17), (0.03, 0.01, 0.31, 0.115), (0.035, 0.02, 0.24, 0.075), (0.0, 0.03, 0.17, 0.058), (-0.05, 0.035, 0.11, 0.042), (-0.045, 0.035, 0.05, 0.022), (-0.005, 0.03, 0.02, 0.004)]
    hold = lambda x, y, z: (lambda a, b, d: {'spine': 1 - a, 'tail1': a * (1 - b), 'tail2': a * b * (1 - d), 'tail3': a * b * d})(1 - fade(z, 0.34, 0.46), 1 - fade(z, 0.2, 0.3), 1 - fade(z, 0.08, 0.16))
    mist = lambda x, y, z: tones((SMOKE_DARK, SMOKE, SMOKE_LIGHT), z / 0.5)
    body = [tube(way, mist, hold, 30, 0.95, side=(1, 0, 0), steps=6)]
    for i in range(11):  # the hem of the cloud
        a = TAU * i / 11 - math.pi / 2
        q = 0.056 + 0.012 * math.sin(2.7 * i)
        body.append(blob((0.02 + 0.135 * math.cos(a), 0.128 * math.sin(a), 0.4 + 0.02 * math.sin(1.9 * i)), (q, q, q * 1.05), lambda a, b, h: tones((SMOKE_DARK, SMOKE, SMOKE_LIGHT), 0.55 + 5 * h), 'spine', seg=18, rows=12, outline=0.7))
    body.append(tube([(0.02, -0.105, 0.29, 0.004), (0.045, -0.07, 0.235, 0.012), (0.01, -0.03, 0.165, 0.01), (-0.035, -0.01, 0.12, 0.003)], SMOKE_LIGHT, hold, 8, 0.5, steps=4, outline=0))
    gold, gold_dark = '#e3a83c', '#b87f28'
    scarf = [tube([(0.205 * math.cos(a), 0.195 * math.sin(a), 0.55 + 0.022 * math.sin(a * 2 + 1), 0.052) for a in (TAU * i / 26 for i in range(26))], gold, 'spine', 16, 0.8, side=(0, 0, 1), steps=0, closed=True), tube([(0.215 * math.cos(a), 0.205 * math.sin(a), 0.505 + 0.02 * math.sin(a + 0.6), 0.04) for a in (TAU * i / 26 for i in range(26))], '#d4972f', 'spine', 14, 0.8, side=(0, 0, 1), steps=0, closed=True)]
    scarf += [arc((0, 0, 0.55), (0.25, 0.24, 0.12), [(a, e, 0.0015), (a + 16, e + 5, 0.004), (a + 34, e + 3, 0.0015)], gold_dark, 'spine', sink=0.2) for a, e in ((-62, 0), (-20, -9), (24, 4), (60, -6), (-140, 0), (150, 6))]
    scarf.append(blob((0.2, -0.02, 0.53), (0.055, 0.055, 0.06), gold_dark, 'spine', 2.3, 18, 12))
    for bone, pts, turn in (('scarf1', [(0.2, -0.01, 0.535), (0.3, 0.02, 0.55), (0.4, 0.05, 0.6), (0.5, 0.07, 0.6)], 0.5), ('scarf2', [(0.21, -0.03, 0.52), (0.28, -0.04, 0.45), (0.34, -0.04, 0.38), (0.4, -0.03, 0.325)], -0.7)):
        out, last = [Vector(p) for p in pts], Vector(pts[-1])
        d = (last - out[-2]).normalized()
        up = Vector((0, 1, 0)).cross(d).normalized()
        scarf.append(tube([(*p, w) for p, w in zip(out, (0.04, 0.052, 0.06, 0.066))], gold, bone, 14, 0.26, side=tuple(up), steps=5, round_ends=False))
        for i in range(5):
            p = last + up * 0.052 * (i - 2) / 2
            scarf.append(tube([(*(p - d * 0.008), 0.0105), (*(p + d * 0.05), 0.0095)], gold, bone, 8, 0.8, steps=1, outline=0.8))
        scarf.append(tube([(*(last - d * 0.03 + up * 0.06 - Vector((0, 0.018, 0))), 0.004), (*(last - d * 0.03 - up * 0.06 - Vector((0, 0.018, 0))), 0.004)], gold_dark, bone, 6, steps=1, outline=0))
    bones = {**FLOAT, 'hips': ('root', (0, 0, 0.42), (0, 0, 0.5)), 'spine': ('hips', (0, 0, 0.45), (0, 0, 0.56)), 'head': ('spine', (0, 0, 0.58), (0, 0, 0.95)), **chain(('tail1', 'tail2', 'tail3'), 'hips', (0.02, 0, 0.4), (0.035, 0.02, 0.25), (-0.04, 0.035, 0.12), (-0.02, 0.03, 0.03)), 'scarf1': ('spine', (0.2, -0.01, 0.535), (0.45, 0.06, 0.6)), 'scarf2': ('spine', (0.21, -0.03, 0.52), (0.38, -0.03, 0.35))}
    wind = lambda m, k=1.0: drifting(m, 2, scarf1=(0.16 * k, 0), scarf2=(0.18 * k, 1.1))
    clips = [('idle', 90, wind(hover(0.06, 0.04))), ('walk', 45, wind(hover(0.08, 0.045, 0.22), 1.5)), ('attack', 30, wind(plus(swoop(0.06), head=lambda t: (0.5 * pulse(t, 0.38, 0.5, 0.65, 1), 0, 0)))), ('hurt', 24, wind(plus(reel(0.06), head=lambda t: (0, 0, 0.6 * math.sin(6 * math.pi * t) * (1 - t)))))]
    return {'Moon': head, 'Mist': body, 'Scarf': scarf}, bones, clips, None


# ---- the one-eyed umbrella ----------------------------------------------------------------------------------------------------------

def karakasa():
    plum, plum_dark, plum_light, mark = '#7d64a0', '#574478', '#9880b8', '#cbb2d4'
    n, z0, z1, R = 14, 0.36, 0.9, 0.365
    wide = lambda z: 0.055 + (R - 0.055) * max(0.0, (z1 - z) / (z1 - z0)) ** 0.88
    dip = lambda a, z: 1 - 0.07 * abs(math.sin(n / 2 * a)) * fade(-z, -z1, -z0)
    hem = lambda a, z: z + 0.075 * abs(math.sin(n / 2 * a)) ** 0.8 * (1 - fade(z, z0, z0 + 0.12))

    def pleat(x, y, z):
        a = math.atan2(y, x)
        return x * dip(a, z), y * dip(a, z), hem(a, z)
    zs = [z0 + (z1 - z0) * (i / 15) ** 1.25 for i in range(16)]
    inside = lambda x, y, z: plum_dark if math.hypot(x, y) < wide(z) * 0.955 else tones((plum, plum_light), (z - z0) / 0.6, 8)
    paper = [loft([(z0 + 0.09, 0, 0, 0.09, 0.09), (z0 + 0.035, 0, 0, 0.25, 0.25), (z0 + 0.005, 0, 0, R * 0.945, R * 0.945)] + [(z, 0, 0, wide(z), wide(z)) for z in zs], inside, 'spine', seg=200).bend(pleat)]
    for i in range(n):
        a = TAU * i / n
        paper.append(tube([(wide(z) * math.cos(a) * 1.003, wide(z) * math.sin(a) * 1.003, z, 0.0058) for z in (z0 - 0.004, 0.5, 0.66, 0.88)], plum_dark, 'spine', 7, steps=3, outline=0.25))
        paper.append(blob((wide(z0) * math.cos(a) * 1.005, wide(z0) * math.sin(a) * 1.005, z0 - 0.004), (0.011, 0.011, 0.013), '#4a3a66', 'spine', seg=8, rows=6, outline=0.6))
    surf = lambda u, v: Vector((wide(v) * math.sin(u / 0.25), -wide(v) * math.cos(u / 0.25), v))
    for u, v, s, f in ((-0.215, 0.545, 0.06, 1), (0.205, 0.53, 0.058, -1), (-0.17, 0.465, 0.05, -1), (0.42, 0.56, 0.06, 1), (-0.5, 0.52, 0.066, 1), (0.66, 0.49, 0.06, -1), (0.785, 0.6, 0.045, 1), (-0.72, 0.6, 0.05, -1)):
        paper += cloudlet(surf, u, v, s, mark, plum, 'spine', 0.008, flip=f)
    top = [can(0, 0, z1 - 0.035, z1 + 0.012, 0.085, 0.072, '#9a7450', 'spine', 0.012, 28), hoop((0, 0, z1 - 0.018), 0.083, 0.01, '#7d5b3c', 'spine', seg=28, outline=0.6), can(0, 0, z1 + 0.005, z1 + 0.075, 0.034, 0.038, '#a9825a', 'spine', 0.012, 20), dab((0, 0, z1 + 0.074), (0, 0, 1), (0.024, 0.024, 0.004), '#c39f73', 'spine', seg=16, rows=6)]
    tilt = lambda x, z: -math.sqrt(max(1e-4, wide(z) ** 2 - x * x)) - 0.004
    ez = 0.655
    face = [patch((0, ez), oval(0.106, 0.072, 1.75), tilt, INK, 'eyes', 0.006, 6, 44), patch((0, ez), oval(0.096, 0.063, 1.75), tilt, '#fbf6ec', 'eyes', 0.009, 6, 44), patch((0.004, ez + 0.002), oval(0.04, 0.044), tilt, '#3b3350', 'eyes', 0.012, 4, 30), patch((0.018, ez + 0.018), oval(0.013, 0.014), tilt, WHITE, 'eyes', 0.015, 2, 14)]
    y = tilt(0, 0.57)
    face += [tube([(0, y + 0.03, 0.592, 0.036), (0, y - 0.018, 0.575, 0.044), (0.004, y - 0.056, 0.52, 0.052), (0.01, y - 0.082, 0.45, 0.054), (0.013, y - 0.09, 0.405, 0.042)], '#e98a98', 'tongue', 18, 0.42, steps=5), tube([(0.001, y - 0.044, 0.572, 0.004), (0.005, y - 0.08, 0.515, 0.0055), (0.01, y - 0.106, 0.45, 0.003)], '#c4596f', 'tongue', 6, steps=3, outline=0)]
    skin_ = '#f0d6b4'
    leg = [tube([(0, 0.0, 0.5, 0.05), (0, 0.0, 0.34, 0.052), (0.012, 0.015, 0.22, 0.045), (0, 0.01, 0.12, 0.036)], skin_, lambda x, y_, z: {'hips': fade(z, 0.15, 0.25), 'footL': 1 - fade(z, 0.15, 0.25)}, 18, steps=4), blob((0, -0.03, 0.105), (0.05, 0.092, 0.038), skin_, 'footL', 2.3, 22, 12)]
    shoe = geta(0.0, 'footL', -0.025, 1.35)
    for p in shoe:
        p.colors = [{'#a8764a': '#c8483f', '#6f4a30': '#a5683f', '#5a3a2a': '#8e2f33'}.get(q, q) for q in p.colors]
    leg += shoe
    bones = {**FLOAT, 'hips': ('root', (0, 0, 0.0), (0, 0, 0.2)), 'spine': ('hips', (0, 0, 0.34), (0, 0, 0.9)), 'eyes': ('spine', (0, -0.18, ez), (0, -0.18, ez + 0.06)), 'tongue': ('spine', (0, y, 0.58), (0, y - 0.07, 0.45)), 'footL': ('hips', (0, 0.01, 0.19), (0, 0.0, 0.06))}

    def spook(move, much, open_=0.0):
        def pose(t):
            out, s = move(t), math.sin(TAU * t)
            k = 0.05 * math.sin(2 * TAU * t) + open_ * pulse(t, 0.3, 0.5, 0.65, 1)
            out['spine'] = {'turn': (0.4 * much * math.cos(TAU * t) - 0.1, much * s, 0), 'size': (1 + 0.6 * k, 1 - 0.7 * k, 1 + 0.6 * k)}
            out['tongue'] = {'turn': (0.2 * math.sin(TAU * t - 1) - 0.5 * open_ * pulse(t, 0.3, 0.5, 0.65, 1), 0.28 * math.sin(TAU * t - 0.6), 0)}
            return out
        return pose
    clips = [('idle', 60, spook(blob_idle, 0.05)), ('walk', 24, spook(blob_hop, 0.1)), ('attack', 30, spook(blob_attack, 0.05, 0.3)), ('hurt', 24, spook(blob_hurt, 0.12))]
    return {'Paper': paper, 'Knob': top, 'Face': face, 'Leg': leg}, bones, clips, None


# ---- the will-o'-the-wisp -----------------------------------------------------------------------------------------------------------------

def hinotama():
    mint, deep, pale = '#8fd0b4', '#5fae93', '#dcf6dc'
    c, r = (0, 0, 0.36), (0.265, 0.255, 0.25)
    names = ('hips', 'tail1', 'tail2', 'tail3')
    hold = stem(((0.5, 0), (0.62, 1), (0.72, 1), (0.84, 2), (0.9, 2), (1.02, 3), (9, 3)), names)
    shade = lambda x, y, z: tones((deep, mint, mint, '#a5dcc0'), (z - 0.06) / 0.62)
    # ball and flame are one skin
    way = [(0.0, 0, 0.36), (0, 0, 0.5), (-0.015, 0, 0.61), (-0.045, 0, 0.7), (0.0, 0, 0.8), (0.055, 0, 0.88), (0.04, 0, 0.96), (0.0, 0, 1.03), (0.0, 0, 1.09), (0.03, 0, 1.15)]
    wide_ = (0.265, 0.224, 0.132, 0.105, 0.088, 0.074, 0.055, 0.037, 0.021, 0.003)
    rows = [(z, 0, 0, r[0] * w, r[1] * w) for z, w in ((0.1, 0.05), (0.104, 0.18), (0.118, 0.32), (0.142, 0.5), (0.178, 0.68), (0.222, 0.84), (0.27, 0.94), (0.315, 0.985))]
    path = smooth_path([(*p, w) for p, w in zip(way, wide_)], 6)
    rows += [(z, x, y, w, w * (0.97 if z < 0.5 else 0.9)) for x, y, z, w in path]
    body = [loft(rows, shade, hold, seg=64)]
    front = front_of(rows)
    place = lambda u, v: Vector((u, front(u, v), v)) if abs(u) < 0.25 else Vector((math.copysign(0.25, u), 0, v))
    core = (0, 0, 0.36)
    for stroke in ([(-0.05, 0.62, 0.002), (-0.03, 0.555, 0.016), (-0.085, 0.51, 0.022), (-0.15, 0.475, 0.018), (-0.168, 0.43, 0.002)], [(0.13, 0.5, 0.002), (0.165, 0.455, 0.016), (0.2, 0.42, 0.014), (0.215, 0.385, 0.002)], [(0.15, 0.245, 0.002), (0.1, 0.215, 0.012), (0.045, 0.205, 0.0135), (0.012, 0.23, 0.011), (0.034, 0.258, 0.009), (0.06, 0.244, 0.0065), (0.048, 0.232, 0.002)], [(-0.03, 0.76, 0.001), (0.01, 0.82, 0.012), (0.035, 0.88, 0.012), (0.02, 0.95, 0.001)]):
        body.append(brush(place, stroke, pale, hold if stroke[0][1] > 0.6 else 'hips', 0.005, 6, core))
    face = shut(front, 0.095, 0.345, 0.037, -0.02, 0.0068) + blush(front, 0.152, 0.305, '#ee9d95', 0.037, 0.026, 'hips')
    bits = []
    for x, z, h, b, k in ((-0.215, 0.62, 0.17, 'bitR', 1), (0.225, 0.56, 0.15, 'bitL', -1)):
        way_ = [(x, 0.02, z - h * 0.35, 0.006), (x - 0.012 * k, 0.02, z - h * 0.12, h * 0.16), (x + 0.004 * k, 0.02, z + h * 0.15, h * 0.17), (x + 0.024 * k, 0.02, z + h * 0.42, h * 0.09), (x + 0.018 * k, 0.02, z + h * 0.62, 0.003)]
        bits += [tube(way_, mint, b, 14, steps=5), tube([(x - 0.004 * k, 0.02 - h * 0.155, z - h * 0.06, 0.002), (x + 0.004 * k, 0.02 - h * 0.165, z + h * 0.14, 0.008), (x + 0.018 * k, 0.02 - h * 0.1, z + h * 0.36, 0.002)], pale, b, 8, 0.6, steps=3, outline=0)]
    bones = {**FLOAT, 'hips': ('root', (0, 0, 0.34), (0, 0, 0.5)), 'eyes': ('hips', (0, -0.24, 0.345), (0, -0.24, 0.4)), **chain(('tail1', 'tail2', 'tail3'), 'hips', (0, 0, 0.55), (0, 0, 0.77), (0.04, 0, 0.93), (0, 0, 1.1)), 'bitL': ('root', (0.22, 0.02, 0.5), (0.22, 0.02, 0.62)), 'bitR': ('root', (-0.21, 0.02, 0.56), (-0.21, 0.02, 0.7))}

    def burning(move, back=0.0):
        def pose(t):
            out, a = move(t), 2 * TAU * t
            for i, much in ((1, 0.1), (2, 0.2), (3, 0.3)):
                k = 0.08 * math.sin(a - i)
                out[f'tail{i}'] = {'turn': (-back * (0.16 + 0.08 * i), much * math.sin(a - 0.95 * i), 0), 'size': (1 - k * 0.5, 1 + k, 1 - k * 0.5)}
            up = late = out['hips'].get('move', (0, 0, 0))
            for s, q in (('L', 0.0), ('R', 2.6)):
                k = 0.16 * math.sin(a + q)
                out[f'bit{s}'] = {'move': (late[0], late[1] + 0.12 * back, up[2] + 0.025 * math.sin(a / 2 + q)), 'turn': (-0.4 * back, 0.2 * math.sin(a + q), 0), 'size': (1 - 0.5 * k, 1 + k, 1 - 0.5 * k)}
            return out
        return pose
    clips = [('idle', 60, burning(hover(0.05, 0.035))), ('walk', 40, burning(hover(0.07, 0.04, 0.15), 1.0)), ('attack', 30, burning(swoop(0.05), 0.6)), ('hurt', 24, burning(reel(0.05), -0.4))]
    return {'Flame': body, 'Face': face, 'Sparks': bits}, bones, clips, None


# ---- the fox made of fire ----------------------------------------------------------------------------------------------------------------

def kitsunebi():
    fire, deep, amber, cream = '#f07a3c', '#c9502c', '#fbb060', '#fde7b8'
    # it sits curled up, its tail around its feet
    rows = [(0.02, 0, 0.02, 0.2, 0.19), (0.04, 0, 0.02, 0.255, 0.235), (0.1, 0, 0.02, 0.28, 0.255), (0.18, 0, 0.02, 0.262, 0.235), (0.28, 0, 0.02, 0.215, 0.195), (0.38, 0, 0.02, 0.165, 0.15), (0.46, 0, 0.02, 0.12, 0.11)]
    glow = lambda x, y, z: tones((deep, fire, fire, amber), 0.15 + z * 1.7)
    body = [loft(rows, glow, 'spine', seg=46)]
    fb = front_of(rows)
    body += [patch((0.0, 0.31), lambda a: (0.095 * math.cos(a) * (1 + 0.12 * math.sin(3 * a)), 0.115 * math.sin(a) * (1 + 0.1 * math.sin(5 * a))), fb, cream, 'spine', 0.004, 5, 36)]
    c, r = (0, -0.02, 0.585), (0.205, 0.175, 0.16)
    puffy = lambda x, y, z: (x * (1 + 0.16 * fade(-z, -0.6, -0.5)), y, z)
    base = skin(c, r, 2.1)
    front = lambda x, z: base(x / (1 + 0.16 * fade(-z, -0.6, -0.5)), z)
    head = [blob(c, r, lambda x, y, z: tones((fire, fire, '#f5924a'), 0.5 + z * 3), 'head', 2.1, 60, 36).bend(puffy)]
    for k in (1, -1):  # tufts of the cheeks
        for x, z, l, up in ((0.2, 0.55, 0.095, 0.35), (0.205, 0.5, 0.085, -0.1), (0.17, 0.465, 0.06, -0.5)):
            head.append(tube([(x * k * 0.8, 0.0, z, 0.05), (x * k * 1.02, 0.005, z + 0.01, 0.036), ((x + l * 0.75) * k, 0.02, z + l * up * 0.5, 0.017), ((x + l) * k, 0.028, z + l * up, 0.002)], (fire, amber, fire)[z > 0.52], 'head', 12, 0.7, side=(0, 0, 1), steps=4))
    mask = [strip([(k * x, z) for x, z in ((0.012, 0.585), (0.05, 0.6), (0.1, 0.622), (0.14, 0.632), (0.168, 0.618))][::k], [(k * x, z) for x, z in ((0.012, 0.47), (0.05, 0.462), (0.1, 0.47), (0.14, 0.482), (0.172, 0.505))][::k], front, cream, 'head', 0.007, 6) for k in (1, -1)]
    snout_c, snout_r = (0, front(0, 0.51) + 0.008, 0.508), (0.056, 0.06, 0.036)
    nose = skin(snout_c, snout_r)
    face = mask + [blob(snout_c, snout_r, cream, 'head', seg=24, rows=14, outline=0.0), blob((0, snout_c[1] - 0.056, 0.525), (0.019, 0.014, 0.013), '#6b3a2c', 'head', seg=16, rows=10, outline=0.4)]
    face += [line([(-0.026, 0.494, 0.003), (-0.012, 0.487, 0.0044), (0, 0.494, 0.0042), (0.012, 0.487, 0.0044), (0.026, 0.494, 0.003)], nose, '#7a3b2a', 'head', 0.002)]
    face += [line([(0.062 * k, 0.558, 0.0045), (0.1 * k, 0.575, 0.0095), (0.146 * k, 0.6, 0.003)], front, '#8c3526', 'eyes', 0.009, steps=6) for k in (1, -1)]
    face += [tube([(0, front(0, 0.69) - 0.004, 0.71, 0.002), (0, front(0, 0.665) - 0.006, 0.665, 0.013), (0, front(0, 0.61) - 0.005, 0.61, 0.002)], cream, 'head', 10, 0.35, side=(1, 0, 0), steps=4, outline=0)]
    ears = []
    for k, s in SIDES:
        ears += [tube([(0.115 * k, 0.01, 0.665, 0.066), (0.14 * k, 0.012, 0.745, 0.06), (0.152 * k, 0.018, 0.82, 0.038), (0.138 * k, 0.026, 0.885, 0.016), (0.15 * k, 0.034, 0.93, 0.003)], lambda x, y, z: tones((fire, fire, deep), (z - 0.68) / 0.2), f'ear{s}', 18, 0.55, side=(1, 0, 0.0), steps=6)]
        ears += [tube([(0.12 * k, -0.026, 0.69, 0.034), (0.141 * k, -0.026, 0.75, 0.036), (0.15 * k, -0.013, 0.81, 0.02), (0.143 * k, 0.006, 0.86, 0.003)], cream, f'ear{s}', 14, 0.45, side=(1, 0, 0), steps=5, outline=0)]
    back = lambda x, y, z: {'spine': fade(z, 0.05, 0.2) * 0 + (1 - fade(z, 0.2, 0.32)), 'tail1': fade(z, 0.2, 0.32) * (1 - fade(z, 0.52, 0.68)), 'tail2': fade(z, 0.52, 0.68)}
    tail = [tube([(-0.08, 0.17, 0.14, 0.09), (0.12, 0.23, 0.14, 0.12), (0.25, 0.19, 0.24, 0.13), (0.285, 0.17, 0.38, 0.115), (0.25, 0.17, 0.52, 0.085), (0.225, 0.17, 0.62, 0.055), (0.25, 0.17, 0.71, 0.03), (0.265, 0.17, 0.78, 0.004)], lambda x, y, z: tones((deep, fire, '#f5924a', amber), z / 0.75), back, 26, steps=6)]
    tail += [tube([(0.33, 0.14, 0.4, 0.055), (0.375, 0.14, 0.49, 0.038), (0.365, 0.14, 0.57, 0.02), (0.385, 0.14, 0.63, 0.003)], amber, back, 14, steps=5), tube([(0.25, 0.055, 0.27, 0.003), (0.285, 0.054, 0.36, 0.017), (0.255, 0.082, 0.47, 0.016), (0.235, 0.115, 0.56, 0.003)], amber, back, 8, 0.5, steps=5, outline=0)]
    wrap = [tube([(0.24, 0.1, 0.11, 0.085), (0.255, -0.06, 0.105, 0.098), (0.16, -0.2, 0.1, 0.1), (0.02, -0.255, 0.098, 0.09), (-0.1, -0.245, 0.11, 0.066), (-0.17, -0.2, 0.15, 0.035), (-0.19, -0.18, 0.2, 0.004)], lambda x, y, z: fire, 'brush', 26, side=(0, 0, 1), steps=9).bend(on_floor)]
    wrap[0].colors = [tones((fire, '#f5924a', cream, cream), (0.17 - wrap[0].verts[list(f)].mean(0)[0]) / 0.22, 18) for f in wrap[0].faces]
    wrap += [tube([(0.24, -0.135, 0.15, 0.003), (0.15, -0.275, 0.14, 0.015), (0.03, -0.342, 0.12, 0.013), (-0.05, -0.33, 0.11, 0.003)], amber, 'brush', 8, 0.5, side=(0, 0, 1), steps=5, outline=0)]
    bones = {**FLOAT, 'hips': ('root', (0, 0, 0), (0, 0, 0.2)), 'spine': ('hips', (0, 0.02, 0.1), (0, 0.02, 0.4)), 'head': ('spine', (0, 0, 0.44), (0, 0, 0.8)), 'eyes': ('head', (0, -0.18, 0.575), (0, -0.18, 0.635)), 'tail1': ('spine', (0.27, 0.18, 0.25), (0.25, 0.17, 0.55)), 'tail2': ('tail1', (0.25, 0.17, 0.58), (0.26, 0.17, 0.76)), 'brush': ('hips', (0.2, 0.05, 0.05), (0.2, 0.05, 0.2)), **{f'ear{s}': ('head', (0.12 * k, 0.01, 0.69), (0.145 * k, 0.02, 0.88)) for k, s in SIDES}}

    def flicker(move, lash=0.0):
        def pose(t):
            out, a = move(t), 2 * TAU * t
            hit = lash * pulse(t, 0.38, 0.5, 0.65, 1)
            for b, much, late in (('tail1', 0.1, 0), ('tail2', 0.22, 1.0)):
                k = 0.07 * math.sin(a - late)
                out[b] = {'turn': (0.4 * hit, much * math.sin(a - late), 0), 'size': (1 - k, 1 + k, 1 - k)}
            for k, s in SIDES:
                q = 0.07 * math.sin(a + k)
                out[f'ear{s}'] = {'turn': (0.05 * math.sin(a), 0.07 * math.sin(a / 2 + k), 0), 'size': (1, 1 + q, 1)}
            out['brush'] = {'turn': (0, 0, 0.05 * math.sin(a / 2) - 0.35 * hit)}
            return out
        return pose
    clips = [('idle', 60, flicker(blob_idle)), ('walk', 22, flicker(blob_hop)), ('attack', 30, flicker(blob_attack, 1)), ('hurt', 24, flicker(blob_hurt))]
    return {'Body': body, 'Head': head, 'Face': face, 'Ears': ears, 'Tail': tail, 'Brush': wrap}, bones, clips, None


# ---- the log child -------------------------------------------------------------------------------------------------------------------------

def kodama():
    bark, dark, light, cut = '#b98658', '#8a5d3c', '#d3a577', '#e2bd8e'
    lz = 0.13  # it rides on a split log
    log = [prism([(-0.075, 0.018), (0.075, 0.018), (0.088, 0.06), (0.06, lz - 0.012), (-0.06, lz - 0.012), (-0.088, 0.06)], -0.3, 0.3, dark, 'log', 0.014).turn(0, 0, math.pi / 2), box((0, 0, lz - 0.01), (0.585, 0.13, 0.02), bark, 'log', 0.008)]
    log += [beam_ for y in (-0.035, 0.0, 0.032) for beam_ in [tube([(-0.28 + 0.05 * abs(y) * 20, y, lz + 0.001, 0.0032), (0.02, y + 0.004, lz + 0.001, 0.0038), (0.27, y - 0.002, lz + 0.001, 0.002)], dark, 'log', 6, steps=2, outline=0)]]
    log += [dab((0.302 * k, 0, 0.066), (k, 0, 0), (0.062, 0.036, 0.004), cut, 'log', p=2.6, seg=18, rows=6) for k in (1, -1)] + [tube([(-0.2, -0.088, 0.07, 0.003), (0.0, -0.09, 0.062, 0.004), (0.22, -0.088, 0.07, 0.003)], '#6d472e', 'log', 6, steps=2, outline=0)]
    rig = Rig(hip=0.3, leg_x=0.075, ankle=lz + 0.03, shoulder=(0.115, 0.435), arm=0.2, neck=0.46, top=0.9, eyes=(-0.16, 0.6))
    rig.knee = 0.22
    grooves = lambda depth, n: lambda x, y, z: (lambda q: (x * q, y * q, z))(1 - depth * abs(math.sin(n * math.atan2(y, x))) ** 4)
    rows = [(0.475, 0, 0, 0.12, 0.11), (0.49, 0, 0, 0.158, 0.145), (0.53, 0, 0, 0.172, 0.158), (0.62, 0, 0, 0.17, 0.157), (0.71, 0, 0, 0.173, 0.16), (0.735, 0, 0, 0.17, 0.157), (0.742, 0, 0, 0.158, 0.146)]
    head = [loft(rows, lambda x, y, z: tones((bark, '#c6966a', bark), (z - 0.48) / 0.26, 8), 'head', seg=66).bend(grooves(0.035, 9))]
    front = front_of(rows)
    head += [can(0, 0, 0.733, 0.75, 0.157, 0.152, cut, 'head', 0.006, 40, 0.6).bend(lambda x, y, z: (x, y * 0.92, z))] + [hoop((0.004, 0, 0.7495), (q, q * 0.92), 0.0036, bark, 'head', seg=30, outline=0) for q in (0.118, 0.08, 0.043)] + [dab((0.004, 0, 0.7495), (0, 0, 1), (0.012, 0.012, 0.003), bark, 'head', seg=10, rows=6)]
    head += [tube([(0.17 * math.sin(a), -0.157 * math.cos(a), z0, 0.0025), (0.1735 * math.sin(a + 0.02), -0.16 * math.cos(a + 0.02), (z0 + z1) / 2, 0.0045), (0.172 * math.sin(a), -0.159 * math.cos(a), z1, 0.002)], dark, 'head', 6, steps=2, outline=0) for a, z0, z1 in ((-1.1, 0.53, 0.7), (-0.8, 0.62, 0.72), (0.95, 0.6, 0.72), (1.25, 0.52, 0.66), (0.3, 0.66, 0.725), (-0.25, 0.68, 0.725), (2.2, 0.52, 0.7), (2.8, 0.55, 0.72), (3.5, 0.5, 0.66), (4.2, 0.54, 0.72))]
    face = dots(front, 0.07, 0.61, 0.0185, 0.027, lift=0.005) + blush(front, 0.115, 0.562, '#ec9a78', 0.027, 0.02, 'head', 0.004) + smile(front, 0.021, 0.573, 0.013, 0.0048, 'head', lift=0.005)
    for k, s in SIDES:
        n_ = Vector((0.3 * k, -1, 0.05))
        head += [dab((0.245 * k, 0.0, 0.62), n_, (0.082, 0.055, 0.02), bark, f'ear{s}', 1.0, 26, 12).bend(lambda x, y, z, k=k: (x, y, z + 0.5 * (abs(x) - 0.2))), dab((0.243 * k, -0.014, 0.62), n_, (0.055, 0.034, 0.013), '#dba883', f'ear{s}', seg=20, rows=8).bend(lambda x, y, z, k=k: (x, y, z + 0.5 * (abs(x) - 0.2)))]
    twig = [tube([(0.02, 0.01, 0.74, 0.013), (0.022, 0.01, 0.8, 0.0115), (0.035, 0.01, 0.845, 0.01), (0.02, 0.01, 0.885, 0.009)], dark, 'twig', 10, steps=3)]
    twig += [tube([(0.02, 0.008, 0.815, 0.006), (-0.03, 0.0, 0.845, 0.034), (-0.09, -0.006, 0.862, 0.043), (-0.145, -0.01, 0.85, 0.028), (-0.185, -0.012, 0.825, 0.003)], '#7f9a4e', 'twig', 16, 0.28, side=(0, 0.75, 0.6), steps=5), tube([(0.0, -0.014, 0.842, 0.002), (-0.08, -0.034, 0.876, 0.0035), (-0.17, -0.022, 0.838, 0.001)], '#b7c67c', 'twig', 6, steps=3, outline=0)]
    n = 10
    skirt = [loft([(0.275, 0, 0, 0.085, 0.08), (0.27, 0, 0, 0.12, 0.11), (0.33, 0, 0, 0.112, 0.102), (0.42, 0, 0, 0.09, 0.083), (0.475, 0, 0, 0.07, 0.066), (0.49, 0, 0, 0.05, 0.05)], bark, 'spine', seg=80).bend(lambda x, y, z: (lambda a: (x * (1 + 0.05 * math.sin(n * a)), y * (1 + 0.05 * math.sin(n * a)), z + 0.022 * math.sin(n * a) * (1 - fade(z, 0.28, 0.36))))(math.atan2(y, x)))]
    skirt += [tube([(q * 1.045 * math.cos(a), q * 0.92 * 1.045 * math.sin(a), z, 0.0032) for q, z in ((0.117, 0.29), (0.108, 0.36), (0.09, 0.42))], dark, 'spine', 6, steps=2, outline=0) for a in (TAU * (i + 0.75) / n for i in range(n))]
    limbs_ = []
    for k, s in SIDES:
        limbs_ += [tube([(*rig.along(k, 0.05), 0.026), (*rig.along(k, 0.3), 0.026)], dark, f'armUp{s}', 14, side=(0, 1, 0), steps=1, round_ends=False), tube([(*rig.along(k, 0.3), 0.036), (*rig.along(k, 1.05), 0.041)], bark, rig.arm_bone(k, s, 0.02), 16, side=(0, 1, 0), steps=3, round_ends=False)]
        d, p = Vector((k, 0, -1)).normalized(), Vector(rig.along(k, 1.09))
        limbs_ += [dab(p, d, (0.034, 0.034, 0.004), cut, f'hand{s}', seg=16, rows=6), dab(p + d * 0.003, d, (0.015, 0.015, 0.003), bark, f'hand{s}', seg=12, rows=6)]
        x = rig.leg_x * k
        limbs_ += [tube([(x * 0.9, 0, 0.3, 0.033), (x, 0, lz + 0.04, 0.035), (x, 0, lz + 0.006, 0.036)], bark, rig.leg_bone(s), 14, steps=2, round_ends=False), tube([(x - 0.008, -0.0345, 0.265, 0.002), (x, -0.036, 0.2, 0.0034), (x + 0.004, -0.0365, 0.15, 0.002)], dark, rig.leg_bone(s), 6, steps=2, outline=0)]
    bones = {**FLOAT, 'log': ('root', (0, 0, 0.02), (0, 0, 0.15)), **rig.bones(), 'hips': ('log', (0, 0, 0.3), (0, 0, 0.36))}
    bones.update({'twig': ('head', (0.02, 0.01, 0.745), (0.025, 0.01, 0.87)), **{f'ear{s}': ('head', (0.17 * k, 0, 0.61), (0.3 * k, 0, 0.66)) for k, s in SIDES}})

    def riding(t):
        """Stands on its log like on a board and lets it hop."""
        a = TAU * t
        air = max(0, math.sin(a))
        out = people.idle(0)
        out['log'] = {'move': (0, 0, 0.1 * air), 'turn': (-0.16 * math.cos(a) * (air > 0 or math.cos(a) < 0), 0.09 * math.sin(a), 0)}
        out['hips'] = {'move': (0, 0, -0.03 * max(0, -math.sin(a)))}
        out['spine'] = {'turn': (0.12, -0.14 * math.sin(a), 0)}
        for s, k in (('L', 1), ('R', -1)):
            out[f'armUp{s}'] = {'turn': (0, -(0.75 + 0.35 * math.sin(a + k)) * k, 0)}
            q = 0.35 * max(0, -math.sin(a))
            out[f'legUp{s}'], out[f'legLow{s}'] = {'turn': (-q, 0, 0)}, {'turn': (2 * q, 0, 0)}
        return out

    def loose(move):
        def pose(t):
            out, a = move(t), TAU * t
            out['twig'] = {'turn': (0.1 * math.cos(a), 0.18 * math.sin(a - 0.5), 0)}
            for k, s in SIDES:
                out[f'ear{s}'] = {'turn': (0, 0.14 * math.sin(2 * a + k) * k, 0.1 * math.sin(a))}
            return out
        return pose

    def on_log(move, shake=1.0):
        """Whatever the body does, the log goes with it."""
        def pose(t):
            out = move(t)
            m = out.get('hips', {}).get('move', (0, 0, 0))
            out['log'] = {'move': (0, m[1] * 1.6 * shake, 0.25 * shake * pulse(t, 0.38, 0.5, 0.6, 0.8)), 'turn': (-0.25 * shake * pulse(t, 0.3, 0.45, 0.5, 0.75), 0, 0)}
            out['hips'] = {'turn': tuple(v * 0.5 for v in out.get('hips', {}).get('turn', (0, 0, 0)))}
            for s in 'LR':
                out.pop(f'legUp{s}', None), out.pop(f'legLow{s}', None), out.pop(f'foot{s}', None)
            return out
        return pose
    clips = [('idle', 90, loose(people.idle)), ('walk', 24, loose(riding)), ('attack', 30, loose(on_log(attack))), ('hurt', 24, loose(on_log(hurt, 0.4)))]
    return {'Log': log, 'Head': head, 'Face': face, 'Twig': twig, 'Bark': skirt, 'Limbs': limbs_}, bones, clips, None


# ---- the food cart --------------------------------------------------------------------------------------------------------------------------

def little_lantern(x, y, z, r, bone, mark='#ec8a5a'):
    """A paper lantern that hangs from (x, y, z)."""
    h = r * 1.05
    c = z - 0.03 - h
    rad = lambda v: r * max(0.05, 1 - abs((v - c) / (h * 1.15)) ** 2.6) ** (1 / 2.6)
    parts = [loft([(c - h + 2 * h * i / 10, x, y, rad(c - h + 2 * h * i / 10), rad(c - h + 2 * h * i / 10)) for i in range(11)], lambda a, b, v: tones(('#ffe9a8', '#ffd98a', '#f9b970'), math.hypot(a - x, v - c) / r), bone, seg=26)]
    parts += [hoop((x, y, c + h * q), rad(c + h * q) + 0.0005, 0.0022, '#e0a058', bone, seg=22, outline=0) for q in (-0.55, -0.2, 0.2, 0.55)]
    parts += [can(x, y, c + d - 0.009, c + d + 0.009, r * 0.62, r * 0.62, '#6a4a3a', bone, 0.004, 18) for d in (h, -h)]
    parts.append(tube([(x, y, c + h, 0.004), (x, y, z, 0.004)], '#6a4a3a', bone, 6, steps=1))
    place = lambda u, v: Vector((x + u, y - math.sqrt(max(1e-5, rad(v) ** 2 - u * u)), v))
    return parts + flower(place, 0, c, r * 0.46, mark, '#ffe9a8', bone, 0.0, 0.003, (x, y, c))


def yatai():
    pine, dark, light, cream = '#cf9f6b', '#8f623f', '#e6bf8d', '#f3e4cf'
    lilac, lilac_dark = '#cdb6cf', '#a98fb4'
    body = [box((0, 0, 0.3), (0.5, 0.42, 0.24), pine, 'spine', 0.016), box((0, -0.02, 0.435), (0.56, 0.5, 0.03), dark, 'spine', 0.01), box((0, 0, 0.185), (0.55, 0.47, 0.035), dark, 'spine', 0.01)]
    fy = -0.212
    front = wall(fy)
    for z in (0.245, 0.36):
        body.append(tube([(-0.235, fy, z, 0.0018), (0, fy, z + 0.002, 0.0024), (0.235, fy, z, 0.0018)], '#b88654', 'spine', 6, steps=1, outline=0))
    face = dots(front, 0.092, 0.325, 0.021, 0.031) + blush(front, 0.158, 0.282, '#ee9a80', 0.031, 0.022, 'spine') + grin(front, -0.026, 0.026, lambda u: 0.295, lambda u: 0.295 - 0.032 * (1 - abs(u) ** 2.4) ** 0.6, '#8e3340', ('#ef8a7d', 0.012), 'spine', 0.004, 0.005, INK)
    posts = [box((0.235 * k, 0.185 * m, 0.6), (0.036, 0.036, 0.34), pine, 'spine', 0.008) for k in (1, -1) for m in (1, -1)]
    posts += [box((0, 0.186, 0.6), (0.46, 0.012, 0.32), '#7a5a68', 'spine', 0.004), box((0, 0.175, 0.56), (0.012, 0.014, 0.24), dark, 'spine', 0.003, 0.4), box((0, 0.13, 0.485), (0.4, 0.09, 0.07), light, 'spine', 0.01)]
    for x, h, q in ((-0.13, 0.05, '#c9655a'), (-0.045, 0.065, '#6f8fb0'), (0.05, 0.05, '#d9a34a'), (0.13, 0.06, '#8aa56a')):  # bowls on the counter
        posts += [loft([(0.45, x, -0.1, 0.018, 0.018), (0.452, x, -0.1, 0.022, 0.022), (0.45 + h * 0.6, x, -0.1, 0.037, 0.037), (0.45 + h * 0.62, x, -0.1, 0.034, 0.034), (0.45 + h * 0.5, x, -0.1, 0.028, 0.028)], q, 'spine', seg=20, outline=0.7)]
    drape = []
    for k in (1, -1):  # curtains tied to the sides, front and flanks
        for m in (0, 1):
            pts = [(0.012, 0.755), (0.2, 0.755), (0.205, 0.6), (0.21, 0.51), (0.165, 0.5), (0.155, 0.6), (0.09, 0.675)]
            ring = [(x * k, z) for x, z in pts][::-k]
            if m == 0:
                drape.append(prism(ring, -0.196, -0.176, '#8d72a8', 'spine', 0.006))
                drape += [tube([(x0 * k, -0.199, 0.745, 0.002), (x1 * k, -0.2, 0.64, 0.0035), (0.183 * k, -0.199, 0.56, 0.002)], '#6c5488', 'spine', 6, steps=3, outline=0) for x0, x1 in ((0.07, 0.13), (0.125, 0.165), (0.175, 0.188))]
        drape.append(box((0.236 * k, 0, 0.67), (0.014, 0.34, 0.2), '#8d72a8', 'spine', 0.005))
        drape += [tube([(0.2445 * k, y, 0.755, 0.003), (0.2445 * k, y + 0.01, 0.58, 0.003)], '#6c5488', 'spine', 6, steps=1, outline=0) for y in (-0.1, -0.03, 0.05, 0.12)]
    # a cloth roof that hangs down in scallops
    RX, RY, z0, z1, n = 0.44, 0.37, 0.72, 0.93, 16
    size = lambda t: min(1, 0.05 + 0.95 * t ** 0.8)
    high = lambda t: z0 + (z1 - z0) * (1 - t ** 1.7) + 0.06 * (1 - t) ** 5
    ts = [i / 14 for i in range(15)]

    def scallop(x, y, z):
        a, t = math.atan2(y / RY, x / RX), min(1, math.hypot(x / RX, y / RY))
        w = abs(math.sin(n / 2 * a))
        out = fade(t, 0.8, 1)
        return x * (1 + 0.03 * w * out), y * (1 + 0.03 * w * out), z - (0.012 + 0.055 * w ** 0.7) * out * (1 if t > 0.93 else 0.5)
    lower = [(high(t) - 0.03, 0, 0, RX * size(t) * 0.985, RY * size(t) * 0.985) for t in (0.1, 0.35, 0.6, 0.85, 0.98)]
    roof = [loft(lower + [(high(t), 0, 0, RX * size(t), RY * size(t)) for t in reversed(ts)], lambda x, y, z: tones(('#e3cfc0', cream, cream, '#fbf1e2'), (z - 0.66) / 0.3), 'roof', 2.5, seg=150).bend(scallop)]

    def on_roof(u, v):
        """u: round the roof in radians from the front, v: from the top (0) to the rim (1)."""
        q = size(v)
        c, s = math.sin(u), -math.cos(u)
        pw = lambda w: math.copysign(abs(w) ** (2 / 2.5), w)
        return Vector(scallop(RX * q * pw(c), RY * q * pw(s), high(v)))
    core = (0, 0, 0.6)
    for u, v, s, f in ((-0.5, 0.62, 0.23, 1), (0.52, 0.64, 0.23, -1), (1.55, 0.62, 0.25, 1), (-1.6, 0.64, 0.24, -1), (2.6, 0.62, 0.23, -1), (-2.6, 0.64, 0.23, 1)):
        for way, tone, up in (([(-1.5, -0.35, 0.03), (-0.8, -0.5, 0.2), (0.1, -0.45, 0.24), (0.9, -0.3, 0.15), (1.5, -0.35, 0.03)], lilac, 0.004), ([(-1.0, 0.1, 0.04), (-0.45, -0.1, 0.23), (0.2, -0.12, 0.26), (0.72, 0.1, 0.25), (0.72, 0.55, 0.22), (0.3, 0.72, 0.19), (0.0, 0.5, 0.15), (0.1, 0.28, 0.1), (0.3, 0.32, 0.03)], lilac, 0.0045), ([(-0.9, -0.42, 0.01), (0.0, -0.36, 0.035), (0.8, -0.24, 0.01)], lilac_dark, 0.0075), ([(0.55, 0.0, 0.01), (0.78, 0.35, 0.035), (0.45, 0.68, 0.035), (0.08, 0.48, 0.01)], lilac_dark, 0.0075)):
            roof.append(brush(on_roof, [(u + f * a * s * 1.25, v - b * s * 1.1, w * s) for a, b, w in way], tone, 'roof', up, 5, core))
    wheels, axles = [], []
    R = 0.165
    for s, (x, y) in {'FL': (0.3, -0.15), 'FR': (-0.3, -0.15), 'BL': (0.3, 0.17), 'BR': (-0.3, 0.17)}.items():
        k, b = math.copysign(1, x), f'wheel{s}'
        wheels += [hoop((x, y, R + 0.005), R - 0.018, 0.021, dark, b, 'x', 0.95, seg=36), hoop((x + 0.017 * k, y, R + 0.005), R - 0.02, 0.0075, '#b98a5c', b, 'x', seg=36, outline=0)]
        for i in range(8):
            a = TAU * i / 8
            wheels.append(tube([(x, y + 0.03 * math.cos(a), R + 0.005 + 0.03 * math.sin(a), 0.0095), (x, y + (R - 0.025) * math.cos(a), R + 0.005 + (R - 0.025) * math.sin(a), 0.008)], pine, b, 8, steps=1, outline=0.8))
        wheels += [blob((x + 0.008 * k, y, R + 0.005), (0.026, 0.038, 0.038), pine, b, 2.4, 18, 12), dab((x + 0.034 * k, y, R + 0.005), (k, 0, 0), (0.016, 0.016, 0.004), dark, b, seg=12, rows=6)]
    axles += [beam_ for y in (-0.15, 0.17) for beam_ in [tube([(-0.3, y, R + 0.005, 0.013), (0.3, y, R + 0.005, 0.013)], dark, 'spine', 10, steps=1)]]
    axles += [tube([(0.15 * k, 0.2, 0.2, 0.013), (0.15 * k, 0.34, 0.215, 0.013), (0.15 * k, 0.42, 0.26, 0.013)], pine, 'spine', 10, steps=2) for k in (1, -1)] + [tube([(-0.17, 0.42, 0.26, 0.013), (0.17, 0.42, 0.26, 0.013)], pine, 'spine', 10, steps=1)]
    lamps = []
    for k, s in SIDES:
        axles.append(tube([(0.235 * k, -0.19, 0.69, 0.009), (0.272 * k, -0.245, 0.692, 0.009)], dark, 'spine', 8, steps=1))
        lamps += little_lantern(0.272 * k, -0.245, 0.69, 0.062, f'lamp{s}')
    bones = {**FLOAT, 'hips': ('root', (0, 0, 0.0), (0, 0, 0.17)), 'spine': ('hips', (0, 0, 0.17), (0, 0, 0.5)), 'roof': ('spine', (0, 0, 0.75), (0, 0, 1.0)), 'eyes': ('spine', (0, fy, 0.325), (0, fy, 0.385)), **{f'lamp{s}': ('spine', (0.272 * k, -0.245, 0.69), (0.272 * k, -0.245, 0.55)) for k, s in SIDES},
             **{f'wheel{s}': ('hips', (x, y, R + 0.005), (x, y, R + 0.1)) for s, (x, y) in {'FL': (0.3, -0.15), 'FR': (-0.3, -0.15), 'BL': (0.3, 0.17), 'BR': (-0.3, 0.17)}.items()}}

    def cart(roll, wind=0.0, hit=0.0, daze=0.0):
        """Wheels turn, the roof sways a little late."""
        def pose(t):
            a = TAU * t
            w, h = pulse(t, 0, 0.3, 0.38, 0.5), pulse(t, 0.38, 0.5, 0.62, 1)
            q, shake = pulse(t, 0, 0.15, 0.4, 1), math.sin(6 * math.pi * t) * (1 - t)
            y = 0.14 * wind * w - 0.32 * hit * h + 0.1 * daze * q
            bump = 0.012 * abs(math.sin(3 * a)) * bool(roll)
            out = {'hips': {'move': (0, y, bump + 0.03 * hit * h), 'turn': (-0.22 * wind * w + 0.05 * hit * h - 0.12 * daze * q, 0.05 * daze * shake, 0)}, 'spine': {'turn': (0.03 * math.sin(3 * a) * bool(roll), 0.05 * math.sin(a) * bool(roll) + 0.08 * daze * shake, 0), 'size': flat(0.02 * math.sin(a) * (not roll))}}
            out['roof'] = {'turn': (0.03 * math.sin(3 * a - 0.8) * bool(roll) + 0.12 * hit * h, 0.05 * math.sin(a - 0.6) + 0.1 * daze * shake, 0), 'size': flat(0.05 * math.sin(2 * a + 1))}
            out['eyes'] = {'size': (1 - 0.85 * q) if daze else people.blink(t, 0.6)}
            for m, s in SIDES:
                out[f'lamp{s}'] = {'turn': (0.3 * math.sin(2 * a + m) * (0.4 + bool(roll)) - 0.7 * hit * h, 0.12 * math.sin(a + m), 0)}
            for s in ('FL', 'FR', 'BL', 'BR'):
                out[f'wheel{s}'] = {'turn': (a * roll + y * 6, 0, 0)}
            return out
        return pose
    clips = [('idle', 90, cart(0)), ('walk', 30, cart(1)), ('attack', 30, cart(0, 1, 1)), ('hurt', 24, cart(0, daze=1))]
    return {'Cart': body, 'Face': face, 'Posts': posts + axles, 'Curtains': drape, 'Roof': roof, 'Wheels': wheels, 'Lanterns': lamps}, bones, clips, None


# ---- the boss: the sad blue lantern ------------------------------------------------------------------------------------------------------------

def bell(x, y, z, r, bone, cord=True):
    parts = [blob((x, y, z), (r, r, r), '#d9b45c', bone, seg=22, rows=14), hoop((x, y, z), r * 1.01, r * 0.1, '#a87f35', bone, seg=24, outline=0), dab((x, y - r * 0.9, z - r * 0.35), (0, -1, -0.4), (r * 0.2, r * 0.2, r * 0.1), '#4a3528', bone, seg=12, rows=6), tube([(x, y - r * 0.9, z - r * 0.45, r * 0.08), (x, y - r * 0.6, z - r * 0.86, r * 0.08)], '#4a3528', bone, 6, steps=1, outline=0), dab((x - r * 0.35, y - r * 0.8, z + r * 0.45), (-0.4, -0.8, 0.5), (r * 0.22, r * 0.13, r * 0.05), '#fbeab2', bone, seg=10, rows=6)]
    return parts


def tassel(x, y, z, long, r, color, dark, bone):
    """Hangs down from (x, y, z)."""
    parts = [blob((x, y, z - r * 0.7), (r * 0.72, r * 0.72, r * 0.62), color, bone, seg=18, rows=10), hoop((x, y, z - r * 1.35), r * 0.5, r * 0.18, dark, bone, seg=18, outline=0.6)]
    top, low = z - r * 1.3, z - long
    parts.append(loft([(low, x, y, r * 0.9, r * 0.9), (low + 0.004, x, y, r, r), ((top + low) / 2, x, y, r * 0.82, r * 0.82), (top, x, y, r * 0.42, r * 0.42)], color, bone, seg=24))
    parts += [tube([(x + r * q * 0.4 * math.sin(a), y - r * 0.44 * math.cos(a), top - 0.004, 0.0015), (x + r * 0.86 * math.sin(a), y - r * 0.86 * math.cos(a), (top + low) / 2, 0.0028), (x + r * 1.0 * math.sin(a), y - r * 1.0 * math.cos(a), low + 0.008, 0.0022)], dark, bone, 6, steps=2, outline=0) for a, q in ((-1.0, 1), (-0.35, 1), (0.3, 1), (0.95, 1))]
    return parts


def rope(way, r, colors, bone, turns=9, closed=False):
    """A cord of two twisted strands."""
    pts = smooth_path([(*p, 0) for p in way], 8)[:, :3]
    n, out = len(pts), []
    tan = np.gradient(pts, axis=0)
    for k, color in enumerate(colors):
        line_ = []
        for i, (p, t) in enumerate(zip(pts, tan)):
            t = Vector(t).normalized()
            u = (Vector((0, 0, 1)) - t * t.z)
            u = (u if u.length > 1e-3 else Vector((1, 0, 0))).normalized()
            v, a = t.cross(u), TAU * turns * i / (n - 1) + math.pi * k
            line_.append((*(Vector(p) + (u * math.cos(a) + v * math.sin(a)) * r * 0.48), r * 0.62))
        out.append(tube(line_, color, bone, 10, steps=0, side=(0, 0, 1), outline=0.8))
    return out


def andon():
    paper = ('#6fb6d6', '#8fcfe8', '#b4e2f2', '#c9ecf7')
    wood, wood_dark, navy, wave = '#6b4a4a', '#4d3540', '#3c3a68', '#7d9fd0'
    plum, teal, cream, lilac = '#74579c', '#4d929c', '#e0d2c4', '#a489bf'
    rows = [(0.1, 0, 0, 0.22, 0.21), (0.11, 0, 0, 0.29, 0.275), (0.16, 0, 0, 0.318, 0.3), (0.28, 0, 0, 0.342, 0.322), (0.42, 0, 0, 0.35, 0.33), (0.56, 0, 0, 0.342, 0.322), (0.7, 0, 0, 0.318, 0.3), (0.765, 0, 0, 0.3, 0.284), (0.81, 0, 0, 0.255, 0.242), (0.85, 0, 0, 0.19, 0.18), (0.872, 0, 0, 0.12, 0.115)]
    front = front_of(rows)

    def rad(z):
        for a, b in zip(rows, rows[1:]):
            if z <= b[0]:
                return a[3] + (b[3] - a[3]) * max(0, (z - a[0]) / (b[0] - a[0]))
        return rows[-1][3]
    D = 0.945
    at_ = lambda a, z, out=0.0: ((rad(z) + out) * math.sin(a), -(rad(z) + out) * D * math.cos(a), z)

    def glow(x, y, z):  # lit from the flame in its belly
        d = math.hypot(x / 0.24, (z - 0.3) / 0.22) + 2.2 * fade(y, -0.2, 0.0)
        near = max(0, 1 - d)
        base = tones(paper, 0.25 + 0.75 * fade(z, 0.1, 0.75) - 0.35 * fade(abs(x), 0.14, 0.32), 10)
        return mix(base, '#9ff7ee', round(near * 10) / 10)
    fine = [(z, 0, 0, rad(z), rad(z) * D) for z in [0.1, 0.11] + [0.13 + 0.7 * i / 30 for i in range(31)] + [0.85, 0.872]]
    body = [loft(fine, glow, 'spine', seg=72)]
    # the lattice
    frame = []
    for z, r_, c in ((0.135, 0.021, wood), (0.265, 0.0115, wood), (0.745, 0.022, wood)):
        frame.append(tube([(*at_(TAU * i / 56, z, 0.006), r_) for i in range(56)], c, 'spine', 10, 0.75, side=(0, 0, 1), steps=0, closed=True))
    gap = 0.62  # the face looks out between the first two bars
    bars = [gap, -gap] + [gap + 0.4 * i for i in range(1, 7)] + [-gap - 0.4 * i for i in range(1, 7)]
    for a in bars[: 2 + 12]:
        if abs(a) < math.pi + 0.05:
            frame.append(tube([(*at_(a * (0.97 if z < 0.3 else 1), z, 0.003), 0.0105) for z in (0.13, 0.28, 0.42, 0.56, 0.7, 0.75)], wood, 'spine', 8, 0.8, steps=3, side=(math.cos(a), math.sin(a), 0)))
            frame.append(tube([(*at_(a, z, 0.003), 0.0105) for z in (0.75, 0.8, 0.842)], wood, 'spine', 8, 0.8, steps=3, side=(math.cos(a), math.sin(a), 0)))
    for z in (0.62, 0.45):
        frame.append(tube([(*at_(gap + (TAU - 2 * gap) * i / 40, z, 0.002), 0.0085) for i in range(41)], wood_dark, 'spine', 8, 0.8, side=(0, 0, 1), steps=1))
    frame.append(tube([(*at_(-gap + 2 * gap * i / 14, 0.44, 0.002), 0.0075) for i in range(15)], wood_dark, 'spine', 8, 0.8, side=(0, 0, 1), steps=1))
    frame.append(hoop((0, 0, 0.835), (0.2, 0.19), 0.0095, wood_dark, 'spine', seg=36))
    # the handle
    frame += [box((0, 0, 0.88), (0.31, 0.25, 0.035), wood, 'spine', 0.01), box((0, 0, 1.0), (0.31, 0.075, 0.04), wood, 'spine', 0.012)]
    frame += [box((0.115 * k, 0, 0.94), (0.036, 0.055, 0.11), wood_dark, 'spine', 0.008) for k in (1, -1)]
    # the face
    ez, ex = 0.565, 0.118
    face = []
    for k in (1, -1):
        sad = lambda w, h, up: under_lid(oval(w, h), up, -0.42 * k)
        face += [patch((ex * k, ez), sad(0.05, 0.06, 0.036), front, '#2f2d55', 'eyes', 0.004, 6, 40), patch((ex * k, ez - 0.034), oval(0.031, 0.021), front, '#5fdbe8', 'eyes', 0.007, 3, 24), patch((ex * k - 0.004, ez - 0.004), oval(0.03, 0.026), front, '#24224a', 'eyes', 0.0055, 3, 24), patch((ex * k + 0.012, ez + 0.012), oval(0.0135, 0.018), front, WHITE, 'eyes', 0.01, 2, 16)]
        face += [line([(0.062 * k, ez + 0.062, 0.003), (ex * k, ez + 0.038, 0.0075), (0.17 * k, ez + 0.008, 0.007), (0.187 * k, ez + 0.006, 0.0025)], front, '#2f2d55', 'eyes', 0.008, steps=5)]
        face += [line([(0.078 * k, ez + 0.112, 0.003), (0.098 * k, ez + 0.112, 0.0085), (0.13 * k, ez + 0.092, 0.003)], front, '#33305c', 'head', 0.005, steps=5)]
        face += [patch((0.15 * k, 0.488), oval(0.052, 0.027), front, '#ef9ec4', 'head', 0.0045, 3, 28)] + [line([((0.15 + d - 0.006) * k, 0.476, 0.002), ((0.15 + d + 0.006) * k, 0.498, 0.0034)], front, '#d1608f', 'head', 0.007, steps=1) for d in (-0.024, 0.0, 0.024)]
    face += [line([(-0.022, 0.487, 0.003), (0, 0.497, 0.0055), (0.022, 0.487, 0.003)], front, '#2f2d55', 'head', 0.005)]
    # the flame on its burner
    flame_ = lambda way, color, lift, bone='flame': brush(lambda u, v: Vector((u, front(u, v), v)), way, color, bone, lift, 7, (0, 0, 0.4))
    fire = [patch((0.0, 0.31), oval(0.115, 0.13), front, '#b3fbef', 'spine', 0.003, 5, 36), flame_([(0.0, 0.225, 0.036), (-0.004, 0.262, 0.07), (0.0, 0.302, 0.062), (0.022, 0.342, 0.036), (0.024, 0.375, 0.02), (0.005, 0.408, 0.001)], '#2fcfe0', 0.006), flame_([(0.004, 0.236, 0.02), (0.004, 0.262, 0.032), (0.012, 0.29, 0.02), (0.024, 0.325, 0.002)], '#c5fff4', 0.009), flame_([(-0.05, 0.3, 0.006), (-0.056, 0.33, 0.012), (-0.046, 0.362, 0.001)], '#2fcfe0', 0.006)]
    fire += [strip([(-0.05, 0.218), (0, 0.222), (0.05, 0.218)], [(-0.044, 0.2), (0, 0.202), (0.044, 0.2)], front, '#3f7f96', 'spine', 0.008), strip([(-0.07, 0.203), (0, 0.206), (0.07, 0.203)], [(-0.066, 0.158), (0, 0.16), (0.066, 0.158)], front, '#2f5f7c', 'spine', 0.0075)] + [line([(x - 0.022, 0.166, 0.0025), (x, 0.186, 0.004), (x + 0.022, 0.166, 0.0025)], front, '#9fc8c4', 'spine', 0.01) for x in (-0.042, 0.0, 0.042)]
    horns = []
    for k, s in SIDES:
        horns += [tube([(0.215 * k, -0.02, 0.77, 0.062), (0.262 * k, -0.025, 0.85, 0.06), (0.272 * k, -0.03, 0.92, 0.036), (0.245 * k, -0.035, 0.985, 0.004)], navy, f'horn{s}', 20, 0.8, side=(1, 0, 0), steps=6)]
        horns += [tube([(x * k, y, z, w) for x, y, z, w in ((0.238, -0.078, 0.795, 0.002), (0.262, -0.079, 0.825, 0.01), (0.25, -0.076, 0.86, 0.009), (0.268, -0.062, 0.9, 0.002))], '#6fb3e6', f'horn{s}', 8, 0.5, side=(1, 0, 0), steps=5, outline=0)]
    # rope, bow, bells and the knot on top
    cord, cord_dark = '#8562ad', '#6a4a92'
    knot = rope([at_(-1.25 + 2.5 * i / 12, 0.46 - 0.028 * math.cos((-1.25 + 2.5 * i / 12) * 1.25), 0.022) for i in range(13)], 0.0165, (cord, cord_dark), 'spine', 9)
    by = front(0, 0.43) - 0.034
    for k in (1, -1):
        knot += rope([(0.0, by, 0.433), (0.045 * k, by - 0.012, 0.463), (0.088 * k, by - 0.006, 0.457), (0.096 * k, by, 0.43), (0.062 * k, by - 0.006, 0.411), (0.0, by, 0.427)], 0.0125, (cord, cord_dark), 'bow', 5)
        knot += [tube([(0.004 * k, by - 0.006, 0.425, 0.008), (0.04 * k, by - 0.012, 0.41, 0.008), (0.062 * k, by - 0.01, 0.392, 0.007)], cord, 'bow', 8, steps=3)] + tassel(0.063 * k, by - 0.01, 0.394, 0.07, 0.02, cord, cord_dark, 'bow')
    knot.append(blob((0, by - 0.012, 0.431), (0.023, 0.018, 0.023), cord, 'bow', seg=16, rows=10))
    for k, s in SIDES:
        x, y, z = at_(0.83 * k, 0.415, 0.05)
        knot += [tube([(x, y + 0.02, z + 0.03, 0.009), (x, y, z - 0.005, 0.009)], '#c99a4e', f'bell{s}', 8, steps=1)] + bell(x, y, z - 0.03, 0.032, f'bell{s}') + tassel(x, y, z - 0.058, 0.12, 0.03, teal, '#35717c', f'bell{s}')
    ky = -0.062
    for x, z, a in ((0, 1.045, 0), (0.042, 1.005, -1.2), (-0.042, 1.005, 1.2)):
        knot.append(hoop((x, ky, z), (0.026, 0.03), 0.0095, cord, 'crest', 'y', seg=18))
    knot += [blob((0, ky - 0.004, 1.005), (0.02, 0.016, 0.02), cord_dark, 'crest', seg=14, rows=10), tube([(0, ky, 0.99, 0.008), (0, ky - 0.075, 0.96, 0.008), (0, ky - 0.135, 0.915, 0.008)], cord, 'crest', 8, steps=2)]
    knot += bell(0, -0.208, 0.892, 0.036, 'crest') + [p.turn(-0.72, about=(0, -0.235, 0.875)) for p in tassel(0, -0.235, 0.875, 0.14, 0.037, cord, cord_dark, 'crest')]
    # a cloak of rags
    rng = random.Random(12)
    rags = []
    lower = lambda z: 0.36 + 0.25 * fade(0.56 - z, 0, 0.56) ** 0.8

    def rag(k, a0, a1, z0, z1, color, tier, art=None):
        s = 'L' if k > 0 else 'R'
        cuts = [rng.uniform(-0.02, 0.024) * (1 if i % 2 else -1) + rng.uniform(-0.012, 0.012) for i in range(11)]

        def fn(q, t):
            u = q * 10
            i = min(9, int(u))
            low = z1 + cuts[i] + (cuts[i + 1] - cuts[i]) * (u - i)
            z = z0 + (low - z0) * t
            a = k * (a0 + (a1 - a0) * q)
            R = lower(z) + 0.014 * tier + 0.022 * t + 0.006 * math.sin(7 * a + tier)
            return R * math.sin(a), -R * 0.92 * math.cos(a), z
        rags.append(shell(fn, 20, 2, 0.012, color, f'cloak{s}'))
        if not art:
            return
        place = lambda u, v: Vector(fn(min(1, max(0, u)), min(1, max(0, v))))
        pale, core, b = '#f0e4d6', (0, 0, (z0 + z1) / 2), f'cloak{s}'
        h = abs(z1 - z0)
        fx = h / (0.45 * (a1 - a0))  # v units into u units
        if art == 'lantern':
            rim = [(0.2 * fx * math.cos(TAU * i / 24), 0.21 * math.sin(TAU * i / 24)) for i in range(24)]
            rags.append(seal(place, (0.5, 0.52), rim, pale, b, 0.004, 3, core))
            rags.extend(brush(place, [(0.5 + fx * x0, 0.52 + y0, 0.012), (0.5 + fx * x1, 0.52 + y1, 0.014), (0.5 + fx * x2, 0.52 + y2, 0.012)], color, b, 0.0065, 3, core) for x0, y0, x1, y1, x2, y2 in ((0, -0.2, 0, 0, 0, 0.2), (-0.09, -0.18, -0.12, 0, -0.09, 0.18), (0.09, -0.18, 0.12, 0, 0.09, 0.18), (-0.19, -0.07, 0, -0.08, 0.19, -0.07), (-0.19, 0.08, 0, 0.09, 0.19, 0.08)))
            rags.extend(brush(place, [(0.5 - fx * w, 0.52 + y, 0.022), (0.5 + fx * w, 0.52 + y, 0.022)], pale, b, 0.004, 1, core) for w, y in ((0.09, -0.25), (0.09, 0.25)))
        elif art == 'waves':
            for i, (u, v) in enumerate(((0.24, 0.62), (0.5, 0.62), (0.76, 0.62), (0.37, 0.8), (0.63, 0.8))):
                for r_ in (0.17, 0.11, 0.05):
                    rags.append(brush(place, [(u + fx * r_ * math.cos(math.pi * j / 8), v - r_ * math.sin(math.pi * j / 8), 0.01) for j in range(9)], '#b8d8d2', b, 0.004 + 0.001 * (i > 2), 1, core))
        elif art == 'flower':
            rags.append(seal(place, (0.5, 0.5), [(fx * x, y) for x, y in petals(0.24)], pale, b, 0.004, 3, core))
            rags.append(seal(place, (0.5, 0.5), [(fx * 0.05 * math.cos(TAU * i / 8), 0.05 * math.sin(TAU * i / 8)) for i in range(8)], color, b, 0.0065, 1, core))
        elif art == 'stitch':
            for q in (1, -1):
                rags.append(brush(place, [(0.62 - 0.1 * fx * 1.2, 0.45 - 0.11 * q, 0.022), (0.62 + 0.1 * fx * 1.2, 0.45 + 0.11 * q, 0.022)], '#f1dfb8', b, 0.006 + 0.002 * q, 1, core))
            rags.extend(brush(place, [(0.03, v, 0.006), (0.5, v + 0.03, 0.008), (0.97, v, 0.006)], mix(color, wood_dark, 0.25), b, 0.0035, 2, core) for v in (0.3, 0.55))
    back = math.pi + 0.06
    plan = [  # from the bottom tier up: edges in radians from the front
        (0.17, 0.035, ((0.62, 1.12, plum, 'lantern'), (1.02, 1.55, cream, 'stitch'), (1.45, 2.0, teal, 'waves'), (1.9, 2.5, plum, 'flower'), (2.4, back, cream, 'stitch'))),
        (0.27, 0.12, ((0.72, 1.2, teal, 'waves'), (1.1, 1.65, lilac, 'stitch'), (1.55, 2.1, cream, None), (2.0, 2.6, teal, 'lantern'), (2.5, back, lilac, 'flower'))),
        (0.36, 0.2, ((0.86, 1.4, cream, 'stitch'), (1.3, 1.85, plum, 'flower'), (1.75, 2.35, teal, 'waves'), (2.25, back, plum, 'lantern'))),
        (0.455, 0.275, ((0.8, 1.28, plum, 'lantern'), (1.2, 1.75, teal, 'waves'), (1.65, 2.25, lilac, None), (2.15, back, cream, 'stitch'))),
    ]
    for tier, (z0, z1, pieces) in enumerate(plan):
        for k in (1, -1):
            row = pieces if k > 0 else pieces[:]
            for i, (a0, a1, color, art) in enumerate(row):
                if k < 0:  # the right side has other cloths in the same places
                    _, _, color, art = row[(i + 1) % len(row)]
                rag(k, a0, a1, z0 + 0.03, z1 - 0.01 * ((i + tier) % 2), color, tier + 0.4 * (i % 2), art)
    for k in (1, -1):  # the collar
        rag(k, 0.8, 1.75, 0.525, 0.4, teal if k < 0 else cream, 3.0, 'flower')
        rag(k, 1.6, back, 0.525, 0.39, cream if k < 0 else teal, 3.3, 'flower' if k > 0 else None)
        rag(k, 0.66, 0.98, 0.49, 0.405, cream if k < 0 else teal, 3.4, None)
    rig = Rig(hip=0.12, leg_x=0.15, ankle=0.05, shoulder=(0.3, 0.375), arm=0.2, neck=0.5, top=1.0, eyes=(-0.31, ez), arm_y=-0.14)
    rig.knee = 0.085
    arms = []
    for k, s in SIDES:
        way = [(*rig.along(k, t), w) for t, w in ((-0.35, 0.062), (0.1, 0.07), (0.45, 0.074), (0.7, 0.07))]
        arms.append(tube(way, lambda x, y, z: '#9db4e6', rig.arm_bone(k, s), 24, steps=5, side=(0, 1, 0)))
        arms.append(tube([(*rig.along(k, 0.22), 0.0745), (*rig.along(k, 0.42), 0.0765)], '#b9c8ee', rig.arm_bone(k, s), 24, steps=1, side=(0, 1, 0), round_ends=False, outline=0))
        c = Vector(rig.along(k, 1.0))
        arms.append(blob(c, (0.074, 0.07, 0.078), '#8fa8e0', f'hand{s}', 2.2, 28, 18))
        d, side = Vector((k, 0, -1)).normalized(), Vector((k, 0, 1)).normalized()
        arms += [tube([(*(c + d * 0.055 + side * q * 0.026 + Vector((0, -0.03, 0))), 0.0022), (*(c + d * 0.0765 + side * q * 0.026 + Vector((0, -0.012, 0))), 0.0042), (*(c + d * 0.078 + side * q * 0.026 + Vector((0, 0.014, 0))), 0.002)], '#4b5590', f'hand{s}', 6, steps=2, outline=0) for q in (-1, 1)]
    feet = []
    for k, s in SIDES:
        x = rig.leg_x * k
        feet += [tube([(x, 0, 0.16, 0.085), (x, 0, 0.05, 0.09)], navy, rig.leg_bone(s), 22, steps=2), blob((x, -0.02, 0.045), (0.105, 0.125, 0.05), navy, f'foot{s}', 2.5, 28, 14).bend(on_floor)]
        toe = skin((x, -0.02, 0.045), (0.105, 0.125, 0.05), 2.5)
        feet += [line([(x + dx - q, z, 0.0028), (x + dx - 0.5 * q, z + 0.75 * q, 0.0042), (x + dx, z + q * 0.95, 0.0045), (x + dx + 0.5 * q, z + 0.75 * q, 0.0042), (x + dx + q, z, 0.0028)], toe, wave, f'foot{s}', 0.004, steps=2) for dx, z, q in ((-0.042, 0.018, 0.034), (0.03, 0.018, 0.04), (-0.006, 0.034, 0.03))]
    bones = one_body(rig, **{f'cloak{s}': ('spine', (0.25 * k, 0.03, 0.5), (0.4 * k, 0.03, 0.2)) for k, s in SIDES}, **{f'horn{s}': ('spine', (0.22 * k, -0.02, 0.78), (0.26 * k, -0.03, 0.93)) for k, s in SIDES}, **{f'bell{s}': ('spine', at_(0.83 * k, 0.44, 0.05), at_(0.83 * k, 0.36, 0.05)) for k, s in SIDES}, bow=('spine', (0, by, 0.42), (0, by, 0.33)), crest=('spine', (0, ky, 0.985), (0, ky - 0.1, 0.9)), flame=('spine', (0, -0.33, 0.21), (0, -0.33, 0.35)))
    # head pieces belong to the spine here; the head bone only carries brows, mouth and cheeks

    def heavy(move, much=1.0, spread=0.0):
        """Cloak, bells and flame follow late."""
        def pose(t):
            out, a = move(t), TAU * t
            hit = spread * pulse(t, 0.3, 0.5, 0.68, 1)
            out['head'] = {}
            for k, s in SIDES:
                out[f'cloak{s}'] = {'turn': (0.05 * much * math.sin(a - 0.6), (-0.07 * much * abs(math.sin(a - 0.5)) - 0.45 * hit) * k, 0)}
                out[f'bell{s}'] = {'turn': (0.14 * much * math.sin(2 * a - 1) - 0.5 * hit, 0.2 * much * math.sin(2 * a + k), 0)}
                out[f'horn{s}'] = {'size': (1, 1 + 0.03 * math.sin(a + 1), 1)}
            out['bow'] = {'turn': (0.08 * much * math.sin(2 * a) - 0.25 * hit, 0.12 * much * math.sin(a - 0.8), 0)}
            out['crest'] = {'turn': (0.06 * much * math.sin(2 * a - 0.5), 0.12 * much * math.sin(a - 1.2), 0)}
            k = 0.1 * math.sin(3 * a)
            out['flame'] = {'turn': (0, 0.1 * math.sin(2 * a), 0), 'size': (1 - 0.5 * k + 0.4 * hit, 1 + k + 0.5 * hit, 1)}
            return out
        return pose

    def shy(move, near=1.0):
        """It holds its hands in front of the flame."""
        def pose(t):
            out, s = move(t), 0.05 * math.sin(TAU * t)
            for k, side in SIDES:
                out[f'reach{side}'] = (-0.62 * k * near, -0.66, -0.12 + s)
            return out
        return pose
    slow = lambda m: people._sized(m, 0.55)
    clips = [('idle', 90, heavy(shy(people.idle), 0.6)), ('walk', 32, heavy(shy(slow(waddle), 0.8), 1.3)), ('attack', 32, heavy(slow(attack), 0.6, 1.0)), ('hurt', 24, heavy(slow(hurt), 1.6)), ('jump', 36, heavy(slow(jump), 1.5, 0.5))]
    return {'Paper': body, 'Frame': frame, 'Face': face, 'Flame': fire, 'Horns': horns, 'Rope': knot, 'Cloak': rags, 'Arms': arms, 'Feet': feet}, bones, clips, None


MODELS = {
    'chochin': monster('chochin', 'Lantern Chochin', chochin, 1.05),
    'getas': monster('getas', 'Clacking sandals', getas, 1.2),
    'nurikabe': monster('nurikabe', 'Nurikabe, the walking wall', nurikabe, 1.25),
    'azuki': monster('azuki', 'Bean washer', azuki, 1.15),
    'moonface': monster('moonface', 'Moon ghost', moonface, 1.1),
    'karakasa': monster('karakasa', 'One-eyed umbrella', karakasa, 1.15),
    'hinotama': monster('hinotama', "Will-o'-the-wisp", hinotama, 0.95),
    'kitsunebi': monster('kitsunebi', 'Fire fox', kitsunebi, 1.0),
    'kodama': monster('kodama', 'Log child', kodama, 1.15),
    'yatai': monster('yatai', 'Food cart', yatai, 1.3),
    'andon': monster('andon', 'Ao-Andon, the blue lantern', andon, 2.3, 0.62),
}
