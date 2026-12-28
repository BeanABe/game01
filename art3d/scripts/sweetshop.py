# Author: Vu Le Minh
"""The sweet shop: sponge walls with cream and berries, a chocolate door and a roof of running icing.
It faces -Y; the origin is on the ground in the middle."""
import random

from carpentry import *  # noqa: F403
from carpentry import _rings
from creatures import TAU, swirl
from kit import can, hoop, loft
from monsters_sweets import candy_disc, painted, strawberry, torus

SPONGE, SPONGE_SIDE, BISCUIT, BISCUIT_DARK = '#fae2ab', '#f5d698', '#dc9c58', '#b9763a'
CHOCO, CHOCO_LIGHT, ICING, ICING_LIGHT, CREAM = '#74422e', '#935a3d', '#f58ab0', '#fbb6cd', '#fff8ea'
RED, MINT = '#e4475a', '#8fdcc6'
GUMS = ('#ef5d73', '#ffd257', '#63c27f', '#5bb5e6', '#b48be0', '#ff9b4a')
SPRINKLES = ('#ffe27a', '#5cb8e8', '#ffffff', '#6fcb93', '#d23f78')


def cane(points, r, colors=(RED, '#fffaf2'), seg=16, winds=9.0, stripes=2, steps=14):
    """A candy cane: the stripes wind around as the stick goes on."""
    path = kit.smooth_path([(*p, 0) for p in points], steps)[:, :3]
    rings, gone, u = [], 0.0, Vector((1, 0, 0))
    for i, p in enumerate(path):
        t = Vector(path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        gone += float(np.linalg.norm(p - path[i - 1])) if i else 0
        u = (u - t * u.dot(t)).normalized()
        v = t.cross(u)
        rings.append((Vector(p), t, u.copy(), v, winds * gone))
    loop = lambda c, u, v, k, w: [tuple(c + u * k * math.cos(TAU * j / seg + w) + v * k * math.sin(TAU * j / seg + w)) for j in range(seg)]
    loops = [loop(c, u, v, r, w) for c, t, u, v, w in rings]
    for end, way, put in ((rings[0], -1, 0), (rings[-1], 1, None)):  # round ends
        c, t, u, v, w = end
        for k, far in ((0.86, 0.5), (0.5, 0.86)):
            ring = loop(c + t * r * far * way, u, v, r * k, w)
            loops.insert(0, ring) if put == 0 else loops.append(ring)
    part = Part(*_rings(loops, tuple(rings[0][0] - rings[0][1] * r), tuple(rings[-1][0] + rings[-1][1] * r)), colors[0])
    part.colors = [colors[(i % seg) * 2 * stripes // seg % 2] for i in range(len(part.faces))]
    return part


def gum(x, y, z, r, color):
    """A gumdrop."""
    return loft([(z, x, y, r * 0.96, r * 0.96), (z + r * 0.35, x, y, r, r), (z + r * 0.85, x, y, r * 0.8, r * 0.8), (z + r * 1.2, x, y, r * 0.42, r * 0.42), (z + r * 1.28, x, y, r * 0.1, r * 0.1)], color, seg=18, outline=0.8)


def piping(points, r=0.055):
    """Blobs of cream in a row."""
    return [blob(p, (r * 1.12, r, r), CREAM, seg=10, rows=8, outline=0.7) for p in points]


def slice_of_berry(w):
    half = lambda k: [(w * k * math.cos(a), w * 1.15 * k * math.sin(a)) for a in (math.pi * i / 6 for i in range(7))]
    return [prism(half(k), -y, 0.0, c, bevel=0.006, outline=o) for k, y, c, o in ((1, 0.02, '#de3f4c', 0.5), (0.68, 0.03, '#f9a3a0', 0))]


def macaron(color, r=0.085):
    return [can(0, 0, 0, r * 0.5, r * 0.95, r, color, bevel=r * 0.22, seg=18, outline=0.6), can(0, 0, r * 0.45, r * 0.75, r * 0.88, r * 0.88, CREAM, bevel=0.004, seg=18, outline=0.3), can(0, 0, r * 0.7, r * 1.25, r, r * 0.8, color, bevel=r * 0.25, seg=18, outline=0.6)]


def cupcake(cream, r=0.085):
    return [can(0, 0, 0, r * 1.1, r * 0.7, r, '#a8683f', bevel=0.006, seg=16, outline=0.6), swirl((0, 0, r * 1.05), r * 1.5, r * 1.5, cream, 'root', 1.6, r * 0.5, 10, 0.6), blob((0, 0, r * 2.5), (r * 0.3,) * 3, RED, seg=12, rows=8, outline=0.5)]


def show_window(goods):
    """An open shop window: goods stand on the sill and on a shelf."""
    w, h = 0.84, 0.82
    parts = [box((0, 0.01, 0), (w, 0.04, h), '#a35a6b', bevel=0.005, outline=0), box((0, -0.07, 0.06), (w - 0.06, 0.16, 0.035), CREAM, outline=0.5)]
    parts += [box((k * w / 2, -0.07, 0), (0.08, 0.2, h + 0.08), CREAM, bevel=0.025, outline=0.8) for k in (1, -1)] + [box((0, -0.07, h / 2), (w + 0.08, 0.2, 0.08), CREAM, bevel=0.025, outline=0.8), box((0, -0.13, -h / 2 - 0.02), (w + 0.22, 0.34, 0.09), CREAM, bevel=0.03, outline=0.8)]
    for i, one in enumerate(goods):
        x = (i % 3 - 1) * 0.25
        parts += at(one, x, -0.09, 0.08 if i < 3 else -h / 2 + 0.03)
    return parts


def sweet_shop():
    rng = random.Random(7)
    w, d, base, eave, top = 1.75, 1.7, 0.24, 2.3, 3.55
    f = -d
    walls = [box((0, 0, base / 2), (2 * w + 0.14, 2 * d + 0.14, base), BISCUIT, bevel=0.03)]
    for i in range(16):  # wafer lines on the foundation
        x = -w + 2 * w * (i + 0.5) / 16
        walls += [box((x, k * (d + 0.07), base / 2), (0.022, 0.012, base * 0.8), BISCUIT_DARK, bevel=0.003, outline=0) for k in (1, -1)] + [box((k * (w + 0.07), x * d / w, base / 2), (0.012, 0.022, base * 0.8), BISCUIT_DARK, bevel=0.003, outline=0) for k in (1, -1)]
    walls.append(prism([(-w, base - 0.02), (w, base - 0.02), (w, eave), (0, top), (-w, eave)], f, d, lambda x, y, z: SPONGE if abs(x) < w - 0.01 else SPONGE_SIDE, bevel=0.03))
    belt = [box((0, 0, 2.13), (2 * w + 0.05, 2 * d + 0.05, 0.24), CREAM, bevel=0.02, outline=0.6)]
    for turn, reach, n in ((0, d, 8), (180, d, 8), (90, w, 8), (-90, w, 8)):
        for i in range(n):
            belt += at(at(slice_of_berry(0.105), (i - (n - 1) / 2) * 0.42, -reach - 0.026, 2.06), turn=turn)
    crumbs = [blob((rng.uniform(-w, w) * 0.95, f - 0.001, rng.uniform(0.35, 1.9)), (0.022, 0.006, 0.016), '#e2b565', seg=8, rows=6, outline=0) for _ in range(26)]

    # roof: a slab of biscuit under running icing
    run, over, rise = w + 0.34, 0.34, (top - eave) / w
    low, thick = top - run * rise + 0.03, 0.17
    roof_, up = [], lambda k: (-k * run, 0, run * rise)
    long = 2 * d + 2 * over
    for k in (1, -1):
        a, u = (k * run, -k * long / 2, low), (0, k * long, 0)
        n = Vector(u).cross(Vector(up(k))).normalized()
        roof_ += [slab(a, u, up(k), 0.1, BISCUIT, bevel=0.02), pillow(Vector(a) + n * 0.09 - Vector(up(k)).normalized() * 0.05, u, up(k), thick, ICING, 0.19, 2.0 * k, 0.2, 1.0, 0.09)]
        roof_[-1].colors = [ICING_LIGHT if c == SNOW_SHADE else c for c in roof_[-1].colors]
        for i in range(46):  # hundreds and thousands
            s, t, turn = rng.uniform(0.05, 0.95), rng.uniform(0.1, 0.93), rng.uniform(0, math.pi)
            c = Vector(a) + Vector(u) * s + Vector(up(k)) * t + n * (0.09 + thick * 1.04)
            e = (Vector(u).normalized() * math.cos(turn) + Vector(up(k)).normalized() * math.sin(turn)) * 0.06
            roof_.append(tube([(*(c - e), 0.028), (*(c + e), 0.028)], SPRINKLES[i % 5], seg=8, steps=1, outline=0.5))
    for y in (-1, 1):  # icing that hangs over the gables
        y0, rings = y * (long / 2 - 0.01), []
        for i in range(65):
            x = -run - 0.04 + (2 * run + 0.08) * i / 64
            z = top + 0.27 - abs(x) * rise - 0.05 * math.exp(-(x / 0.12) ** 2)
            foot = z - 0.27 - 0.13 * (0.5 + 0.5 * math.sin(x * 9.2 + y)) ** 1.5 - 0.09 * (0.5 + 0.5 * math.sin(x * 5.1 + 2 * y))
            rings.append([(x, y0 + dy, zz) for dy, zz in ((-0.05, z), (0.05, z), (0.075, z - 0.03), (0.07, foot + 0.05), (0.03, foot), (-0.03, foot), (-0.07, foot + 0.05), (-0.075, z - 0.03))])
        middle = lambda ring: tuple(sum(p[k] for p in ring) / 8 for k in range(3))
        roof_.append(Part(*_rings(rings, middle(rings[0]), middle(rings[-1])), ICING))
    roof_.append(tube([(0, -long / 2 + 0.05, top + 0.13, 0.13), (0, long / 2 - 0.05, top + 0.13, 0.13)], ICING, seg=16, steps=1, outline=0.8))
    ridge_ = []
    for i in range(7):
        y = -long / 2 + 0.2 + (long - 0.4) * i / 6
        z = top + 0.2
        if i == 0:
            ridge_ += [swirl((0, y + 0.02, z - 0.02), 0.44, 0.26, CREAM, 'root', 1.6, 0.13, 16)] + strawberry((0, y + 0.02, z + 0.16), 0.23, 'root', True, 26)
        else:
            ridge_ += [swirl((0, y, z), 0.27, 0.27, CREAM, 'root', 1.7, 0.085, 12)] + ([blob((0, y, z + 0.29), (0.07, 0.07, 0.066), RED, seg=14, rows=10, outline=0.8)] if i % 2 == 0 else [])

    # chimney: a rolled wafer with a puff of cotton candy
    cx, cy = 1.05, 0.75
    roll = [can(cx, cy, 2.6, 3.72, 0.2, 0.2, BISCUIT, bevel=0.02, seg=24), can(cx, cy, 3.68, 3.735, 0.135, 0.135, CHOCO, bevel=0.005, seg=20, outline=0)]
    roll.append(tube([(cx + 0.202 * math.cos(q), cy + 0.202 * math.sin(q), 2.75 + 0.9 * q / 22, 0.012) for q in (22 * i / 60 for i in range(61))], BISCUIT_DARK, seg=6, steps=1, outline=0))
    sky = lambda x, y, z: '#%02x%02x%02x' % tuple(round(a + (b - a) * (round(fade(z, 3.75, 4.5) * 7) / 7)) for a, b in zip((172, 212, 244), (253, 196, 222)))
    puff = [painted(blob((cx + x, cy + y, z), (r, r, r * 0.88), CREAM, seg=22, rows=14), sky) for x, y, z, r in ((0, 0, 3.98, 0.27), (0.2, -0.05, 4.1, 0.22), (-0.2, 0.04, 4.14, 0.23), (0.04, -0.14, 4.24, 0.24), (0.1, 0.1, 4.34, 0.22), (-0.04, 0, 4.48, 0.16))]

    # the front
    arch = lambda r, z: [(-r, base)] + [(-r * math.cos(a), z + r * math.sin(a)) for a in (math.pi * i / 14 for i in range(15))] + [(r, base)]
    door = [prism(arch(0.4, 1.28)[::-1], f - 0.05, f + 0.05, CHOCO, bevel=0.012)]
    door += [box((k * 0.17, f - 0.06, z), (0.28, 0.05, 0.27), CHOCO_LIGHT, bevel=0.02, outline=0.5) for k in (1, -1) for z in (0.45, 0.78, 1.11)]
    heart = [(0, -0.13), (0.075, -0.05), (0.12, 0.025), (0.105, 0.085), (0.06, 0.105), (0.02, 0.09), (0, 0.06)]
    door += [prism([(k * x, z) for x, z in (heart + [(-x, z) for x, z in heart[-2:0:-1]])], -y, 0.0, c, bevel=0.008, outline=o).move(0, f - 0.05, 1.43) for k, y, c, o in ((1.0, 0.03, '#ffe9a8', 0.5),)]
    door += [gum(0, 0, 0, 0.045, '#63c27f').turn(math.pi / 2).move(0.24, f - 0.08, 0.95)]
    door += piping([(x, f - 0.05, z) for x, z in [(k * 0.47, base + 0.06 + 0.105 * i) for k in (1, -1) for i in range(10)] + [(-0.47 * math.cos(a), 1.28 + 0.47 * math.sin(a)) for a in (math.pi * (i + 0.5) / 14 for i in range(14))]])
    door += [box((0, f - 0.3, 0.07), (1.2, 0.6, 0.14), BISCUIT, bevel=0.03), box((0, f - 0.18, 0.18), (1.0, 0.34, 0.12), '#e9b06e', bevel=0.03)] + [blob((x, f - 0.48, 0.142), (0.018, 0.018, 0.006), BISCUIT_DARK, seg=8, rows=6, outline=0) for x in (-0.45, -0.27, -0.09, 0.09, 0.27, 0.45)]
    little = lambda c: at([torus(0, 0.06, 0.036, '#e3a75c', 'root', n=22, m=10, outline=0.5), torus(0, 0.06, 0.037, c, 'root', n=22, m=10, outline=0).move(0, -0.01, 0)], 0, 0, 0.1)
    pop = lambda: [candy_disc(0.085, 0.025, 'root', 5, 2).move(0, 0, 0.2), can(0, 0, 0, 0.13, 0.009, 0.009, '#ffffff', bevel=0.002, seg=8, outline=0.4)]
    shop = at(show_window([macaron(MINT), cupcake('#fbc0d4'), little('#f27fae'), little('#8a5236'), macaron('#f7a3bb') + at(macaron('#f9dd86', 0.075), 0, 0, 0.11), cupcake('#bfeadf')]), -1.08, f - 0.02, 1.02)
    shop += at(show_window([pop(), macaron('#c9a6ec') + at(macaron('#f7a3bb', 0.075), 0, 0, 0.11), pop(), cupcake('#fff3d6'), little('#f27fae'), macaron('#f9dd86')]), 1.08, f - 0.02, 1.02)
    awning, n = [], 14
    for k in (1, -1):  # one striped cloth over each window
        for i in range(6):
            step = 1.14 / 6
            x, c = k * 1.08 - 0.57 + i * step, ICING if i % 2 else CREAM
            awning += [slab((x, f - 0.44, 1.5), (step, 0, 0), (0, 0.45, 0.28), 0.03, c, bevel=0.006, outline=0.5), blob((x + step / 2, f - 0.437, 1.495), (step / 2, 0.024, 0.085), c, p=2.4, seg=14, rows=8, outline=0.6)]
    ring = at([torus(0, 0.25, 0.105, '#e3a75c', 'root', n=44, m=16), torus(0, 0.25, 0.112, ICING, 'root', n=64, m=22, lift=lambda a, b: -0.03 * fade(abs(b), 1.1 + 0.2 * math.sin(7 * a), 1.45 + 0.2 * math.sin(7 * a))).move(0, -0.012, 0),
               can(0, 0, -0.02, 0.02, 0.2, 0.2, '#bfe6f5', bevel=0.004, seg=24, outline=0).turn(math.pi / 2), box((0, -0.03, 0), (0.03, 0.03, 0.36), CREAM, outline=0.3), box((0, -0.03, 0), (0.36, 0.03, 0.03), CREAM, outline=0.3)], 0, f - 0.05, 2.72)
    for i in range(14):
        a, turn = TAU * i / 14, rng.uniform(0, math.pi)
        c = Vector((0.25 * math.cos(a) * (1 + 0.12 * (-1) ** i), f - 0.163, 2.72 + 0.25 * math.sin(a) * (1 + 0.12 * (-1) ** i)))
        e = Vector((math.cos(turn), 0, math.sin(turn))) * 0.02
        ring.append(tube([(*(c - e), 0.011), (*(c + e), 0.011)], SPRINKLES[i % 5], seg=8, steps=1, outline=0.3))
    # candy canes stand in front of the corners and end well below the icing
    canes = [cane([(k * x, f - y, z) for x, y, z in ((1.86, 0.34, 0.02), (1.86, 0.34, 0.6), (1.86, 0.34, 1.02), (1.86, 0.4, 1.23), (1.86, 0.55, 1.31), (1.86, 0.7, 1.23), (1.86, 0.74, 1.08))], 0.08, winds=8.0) for k in (1, -1)]

    # sides and back
    rest = []
    for turn, reach in ((90, w), (-90, w)):
        for y in (-0.85, 0.85):
            rest += at(at(window(0.62, 0.72, frame=CREAM, line=0.06, curtain=ICING_LIGHT), y, -reach - 0.02, 1.15), turn=turn)
    rest += at(at(window(0.72, 0.66, frame=CREAM, line=0.06), -0.85, f - 0.02, 1.2) + [box((0.75, f - 0.02, 0.86), (0.72, 0.06, 1.26), CHOCO_LIGHT), *[box((0.75 + k * 0.16, f - 0.06, z), (0.26, 0.04, 0.32), CHOCO, bevel=0.015, outline=0.4) for k in (1, -1) for z in (0.48, 0.86, 1.24)], box((0.75, f - 0.2, 0.08), (0.9, 0.4, 0.16), BISCUIT)], turn=180)
    gums = []
    for i in range(9):  # gumdrops along the foot of the walls
        s = -1.6 + 0.4 * i
        gums += [gum(k * (w + 0.17), s, 0, 0.115, GUMS[(i + (k > 0) * 2) % 6]) for k in (1, -1)]
        if abs(s) > 0.75:
            gums.append(gum(s * 0.97, f - 0.17, 0, 0.1, GUMS[(i * 2 + 1) % 6]))
        if not -1.3 < s < -0.2:
            gums.append(gum(s, d + 0.17, 0, 0.115, GUMS[(i + 4) % 6]))

    # the sign: a lollipop beside the shop, clear of the roof
    sx, sy, sz = 2.95, f - 0.1, 1.22
    sign = [candy_disc(0.42, 0.13, 'root', 13, 4).move(sx, sy, sz), can(sx, sy, 0, sz - 0.36, 0.045, 0.045, '#fffaf0', seg=14), gum(sx, sy, 0, 0.2, '#f7a3bb')]
    knot = sz - 0.47
    sign += [tube([(sx + k * 0.03, sy - 0.03, knot, 0.02), (sx + k * 0.17, sy - 0.05, knot + 0.08, 0.065), (sx + k * 0.2, sy - 0.05, knot - 0.04, 0.05), (sx + k * 0.04, sy - 0.03, knot - 0.01, 0.02)], RED, seg=12, flat=0.5, side=(0, 0, 1), outline=0.8) for k in (1, -1)] + [blob((sx, sy - 0.06, knot), (0.05, 0.04, 0.05), '#c9344a', seg=12, rows=8, outline=0.7)]
    return {'Walls': walls + crumbs, 'Cream': belt, 'Roof': roof_, 'Ridge': ridge_, 'Chimney': roll, 'Cotton candy': puff, 'Door': door, 'Windows': shop, 'Awnings': awning, 'Donut window': ring, 'Candy canes': canes, 'Sides': rest, 'Gumdrops': gums, 'Lollipop': sign}


MODELS = {'sweet-shop': thing('buildings', 'sweet-shop', 'Sweet shop', sweet_shop, 0.013, gloss=0.35)}
