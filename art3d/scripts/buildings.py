# Author: Vu Le Minh
"""The house, the school and the ice-cream kiosk. They face -Y; the origin is on the ground in the middle."""
from carpentry import *  # noqa: F403
from kit import can, hoop, loft

CREAM, CREAM_SIDE, FOOT = '#f7e9cb', '#e9d3a9', '#a89f94'
BLUE, BLUE_DARK, BLUES = '#5b7b9b', '#354a62', ('#5f80a2', '#587796', '#6787a9')


def roof(a, u, v, thick=0.06, board=TIMBER):
    n = Vector(u).cross(Vector(v)).normalized()
    top = Vector(a) + n * (thick - 0.004)
    return [slab(a, u, v, thick, board), slab(top, u, v, 0.012, BLUE_DARK, bevel=0.003, outline=0), tiles(top + n * 0.01, u, v, BLUES, BLUE_DARK)]


def ridge(a, b, r=0.085):
    a, b = Vector(a), Vector(b)
    n = max(2, round((b - a).length / 0.34))
    parts = [tube([(*a, r), (*b, r)], BLUE, seg=16, steps=1, round_ends=False)]
    for i in range(n + 1):
        p, d = a + (b - a) * i / n, (b - a).normalized() * 0.022
        parts.append(tube([(*(p - d), r * 1.17), (*(p + d), r * 1.17)], BLUES[2], seg=16, steps=1, round_ends=False, outline=0.6))
    return parts


def star_sign():
    """A golden star that stands on a ridge."""
    z, verts, faces, tones = 0.5, [(0, -0.1, 0.5), (0, 0.1, 0.5)], [], []
    for side in (-0.045, 0.045):
        for i in range(10):
            a, r = math.pi / 2 + math.pi * i / 5, 0.32 if i % 2 == 0 else 0.165
            verts.append((r * math.cos(a), side, z + r * math.sin(a)))
    for i in range(10):
        a, b = 2 + i, 2 + (i + 1) % 10
        faces += [(0, a, b), (1, b + 10, a + 10), (a, a + 10, b + 10, b)]
        tones += [('#ffe175', '#ffc62e')[i % 2]] * 2 + ['#e8a52a']
    gold = Part(verts, faces, '#ffe175')
    gold.colors = tones
    return [gold,
            beam((0, 0, 0.02), (0, 0, 0.36), 0.05, 0.05, '#d99a26'), beam((-0.14, 0, 0.03), (0.14, 0, 0.03), 0.07, 0.05, '#e8ae35')]


def house(snow=False, star=False, bare=False, snow_from=0.0):
    """bare: without the things that stand along the front wall, to make room for armor.
    snow_from: how far up the big roof the snow begins (0 at the eave, 1 at the ridge)."""
    x0, x1, y0, y1, eave, top, mx = -1.15, 1.05, -2.1, 2.1, 3.35, 4.38, -0.05
    walls = [box((mx, 0, 0.11), (2.26, 4.26, 0.22), FOOT), prism([(x0, 0.2), (x1, 0.2), (x1, eave), (mx, top), (x0, eave)], y0, y1, lambda x, y, z: CREAM if x0 + 0.01 < x < x1 - 0.01 else CREAM_SIDE)]
    walls += [box((-1.5, 0, 0.11), (0.76, 3.3, 0.22), FOOT), box((-1.5, 0, 0.98), (0.7, 3.2, 1.58), two_tone(CREAM, CREAM_SIDE, 0.35))]
    trim = [box((mx, y, 1.98), (2.26, 0.05, 0.09), TIMBER, outline=0.7) for y in (y0 - 0.015, y1 + 0.015)] + [box((x, 0, 1.98), (0.05, 4.24, 0.09), TIMBER, outline=0.7) for x in (x0 - 0.015, x1 + 0.015)]
    trim += [box((mx, y0 - 0.015, eave + 0.02), (2.2, 0.05, 0.08), TIMBER, outline=0.7), box((mx, y0 - 0.02, eave + 0.45), (0.07, 0.05, 0.8), TIMBER, outline=0.7)]

    # roofs: the big one, the one on the low wing, the one over the veranda
    out, run = 0.38, x1 - mx
    rise = (top - eave) / run
    low = eave - out * rise + 0.03
    v = lambda k: (-k * (run + out), 0, (run + out) * rise)
    big = [(k * (run + out) + mx, -k * 2.45, low) for k in (1, -1)]
    tops = roof(big[0], (0, 4.9, 0), v(1)) + roof(big[1], (0, -4.9, 0), v(-1))
    tops += ridge((mx, -2.52, top + 0.12), (mx, 2.52, top + 0.12))
    for y in (-2.45, 2.45):  # boards along the gable
        tops += [beam((mx, y, top - 0.02), (mx + k * (run + out - 0.02), y, low - 0.02), 0.05, 0.13, TIMBER, outline=0.8) for k in (1, -1)]
    wing, side = ((-2.1, 1.8, 1.72), (0, -3.6, 0), (0.95, 0, 0.55)), ((1.98, -2.3, 1.74), (0, 4.3, 0), (-0.93, 0, 0.55))
    tops += roof(*wing) + roof(*side)

    # front
    front = at([box((0, 0, 0), (0.86, 0.06, 1.5), TIMBER_DARK), *[box((k * 0.2, -0.03, 0), (0.38, 0.05, 1.42), PALE_WOOD, outline=0.6) for k in (1, -1)],
                *[box((k * 0.2 + d, -0.06, 0.05), (0.03, 0.02, 1.2), TIMBER, bevel=0.004, outline=0) for k in (1, -1) for d in (-0.1, 0, 0.1)],
                *[box((k * 0.2, -0.06, z), (0.36, 0.025, 0.05), TIMBER, bevel=0.005, outline=0) for k in (1, -1) for z in (-0.4, 0.62)],
                box((0.05, -0.07, -0.02), (0.03, 0.03, 0.16), '#4c3426', bevel=0.006, outline=0)], -0.3, y0 - 0.01, 0.97)
    front += [slab((-0.88, y0 - 0.48, 1.72), (1.16, 0, 0), (0, 0.5, 0.13), 0.06, TIMBER), slab((-0.84, y0 - 0.44, 1.76), (1.08, 0, 0), (0, 0.44, 0.115), 0.035, PALE_WOOD, outline=0.4)]
    front += [beam((-0.3 + k * 0.45, y0, 1.45), (-0.3 + k * 0.45, y0 - 0.36, 1.72), 0.045, 0.045, TIMBER, outline=0.6) for k in (1, -1)]
    front += [box((-0.3, y0 - 0.3, 0.06), (1.05, 0.55, 0.12), '#c3bbb0'), box((-0.3, y0 - 0.16, 0.14), (0.9, 0.26, 0.12), '#d1cabf')]
    front += at(window(0.42, 0.56), 0.62, y0 - 0.01, 1.2) + at(window(0.36, 0.5), -1.5, -1.61, 1.12)
    front += [beam((-0.9, y0, 1.5), (-0.9, y0 - 0.14, 1.5), 0.025, 0.025, '#4a4643', outline=0.5), block(-0.9, y0 - 0.13, 1.27, 1.41, (0.08, 0.08), (0.12, 0.12), '#ffe39a'), block(-0.9, y0 - 0.13, 1.4, 1.48, (0.17, 0.17), (0.04, 0.04), '#4a4643')]
    front += [] if bare else at([box((0, 0, 0.21), (0.46, 0.24, 0.38), '#eceff0'), can(0, 0, 0, 0.012, 0.145, 0.145, '#c9d0d3', bevel=0.004, outline=0.5).turn(math.pi / 2).move(-0.06, -0.12, 0.22), *[beam((-0.06 - 0.12 * math.cos(a), -0.138, 0.22 - 0.12 * math.sin(a)), (-0.06 + 0.12 * math.cos(a), -0.138, 0.22 + 0.12 * math.sin(a)), 0.012, 0.012, '#7f898e', outline=0) for a in (0, 1.05, 2.1)],
                 *[box((0.17, -0.125, z), (0.07, 0.01, 0.015), '#9aa4a8', bevel=0.003, outline=0) for z in (0.12, 0.17, 0.22, 0.27, 0.32)]], 0.72, y0 - 0.2, 0.0)
    front += [] if bare else at(pot_plant(1.15), -0.98, y0 - 0.2, 0.0)

    # balcony
    deck = y0 - 0.17
    balcony = at(window(0.86, 0.86, curtain='#f3c9a8', sill=False), mx - 0.05, y0 - 0.01, 2.68) + [box((mx - 0.05, deck, 2.17), (1.24, 0.36, 0.07), TIMBER)]
    rail = [(mx - 0.05 - 0.58, y0), (mx - 0.05 - 0.58, y0 - 0.32), (mx - 0.05 + 0.58, y0 - 0.32), (mx - 0.05 + 0.58, y0)]
    for (xa, ya), (xb, yb) in zip(rail, rail[1:]):
        balcony.append(beam((xa, ya, 2.53), (xb, yb, 2.53), 0.055, 0.05, PALE_WOOD))
        n = 9 if ya == yb else 3
        balcony += [beam((xa + (xb - xa) * i / n, ya + (yb - ya) * i / n, 2.2), (xa + (xb - xa) * i / n, ya + (yb - ya) * i / n, 2.52), 0.032, 0.032, TIMBER, bevel=0.006, outline=0.7) for i in range(n + 1)]
    shade = ((mx - 0.7, y0 - 0.32, 3.17), (1.3, 0, 0), (0, 0.34, 0.12))
    balcony += roof(*shade, 0.04)

    # veranda, on the left side of the house
    ver = [box((1.42, -0.15, 0.29), (0.78, 3.7, 0.07), PALE_WOOD)] + [grain([(x, -1.98, 0.328), (x, 1.68, 0.328)], TIMBER) for x in (1.2, 1.35, 1.5, 1.65)]
    ver += [beam((1.74, y, 0), (1.74, y, 1.88), 0.095, 0.095, TIMBER) for y in (-1.93, -0.15, 1.63)] + [beam((1.74, -2.1, 1.8), (1.74, 1.8, 1.8), 0.08, 0.1, TIMBER)]
    ver += [box((1.74, y, 0.13), (0.1, 0.1, 0.26), TIMBER_DARK) for y in (-1.05, 0.75)]
    ver += at(window(1.5, 1.35, panes=4, glass='#bcdbe4', sill=False), x1 + 0.01, -0.15, 1.04, 90)
    ver += at(window(0.72, 0.56), x1 + 0.01, -1.05, 2.82, 90) + at(window(0.72, 0.56), x1 + 0.01, 1.0, 2.82, 90)
    ver += at([box((0, 0, 0), (0.42, 0.06, 0.66), TIMBER), *[box((0, -0.035, -0.26 + 0.075 * i), (0.36, 0.02, 0.04), PALE_WOOD, bevel=0.006, outline=0) for i in range(8)]], x1 + 0.02, -0.35, 2.82, 90)
    # back and right side
    back = at(window(0.6, 0.56), 0.4, y1 + 0.01, 2.75, 180) + at(window(0.6, 0.56), -0.55, y1 + 0.01, 2.75, 180) + at(window(0.8, 0.5), 0.3, y1 + 0.01, 1.2, 180)
    back += at(window(0.6, 0.5), x0 - 0.01, -0.8, 2.85, -90) + at(window(0.6, 0.5), x0 - 0.01, 0.8, 2.85, -90) + at(window(0.7, 0.5), -1.86, 0.2, 1.12, -90)
    out_ = {'Walls': walls, 'Beams': trim, 'Roof': tops, 'Front': front, 'Balcony': balcony, 'Veranda': ver, 'Back': back}
    if star:
        out_['Star'] = at(star_sign(), mx, -0.9, top + 0.18)
    if snow:
        lift = lambda q, d=0.075: (tuple(Vector(q[0]) + Vector(q[1]).cross(Vector(q[2])).normalized() * d - Vector(q[2]).normalized() * 0.05), q[1], q[2])
        upper = lambda q: (Vector(q[0]) + Vector(q[2]) * snow_from, q[1], Vector(q[2]) * (1 - snow_from))
        s = [pillow(*lift(upper((big[0], (0, 4.9, 0), v(1)))), 0.13, seed=1), pillow(*lift(upper((big[1], (0, -4.9, 0), v(-1)))), 0.13, seed=2), pillow(*lift(wing), 0.12, seed=3), pillow(*lift(side), 0.12, seed=4), pillow(*lift(shade, 0.05), 0.08, wave=0.03, seed=5)]
        s += [tube([(mx, -2.5, top + 0.21, 0.08), (mx, -1.2, top + 0.24, 0.1), (mx, 0.4, top + 0.22, 0.085), (mx, 2.5, top + 0.22, 0.09)], SNOW, seg=16, flat=0.75, outline=0.8), pillow((-0.88, y0 - 0.48, 1.785), (1.16, 0, 0), (0, 0.5, 0.13), 0.07, wave=0.03), *([] if bare else [pillow((0.5, y0 - 0.31, 0.4), (0.44, 0, 0), (0, 0.22, 0), 0.05, wave=0.01)]),
              heap(0.95, -2.35, 0.42, 0.22, 0.13), heap(-1.55, -1.85, 0.5, 0.24, 0.16), heap(1.95, 1.2, 0.22, 0.7, 0.14), heap(-2.0, 0.6, 0.24, 0.9, 0.15)]
        out_['Snow'] = s
    return out_


def school():
    w, d, h, red, edge, cream = 3.7, 4.3, 2.75, '#ea8470', '#d5524a', '#f6e3b9'
    walls = [box((0, 0, 0.13), (w + 0.08, d + 0.08, 0.26), '#b3a48e'), box((0, 0, 0.25 + (h - 0.25) / 2), (w, d, h - 0.25), lambda x, y, z: '#ecd19c' if abs(x) > w / 2 - 0.01 else cream), box((0, 0, 1.5), (w + 0.03, d + 0.03, 0.06), '#e2c48d', outline=0.5)]
    top = [box((0, 0, h + 0.05), (w + 0.3, d + 0.3, 0.16), edge, bevel=0.03), box((0, 0, h + 0.13), (w + 0.12, d + 0.12, 0.03), red, bevel=0.01, outline=0)]
    glass = lambda: window(0.36, 0.55, frame='#5d4a40', line=0.028, glass='#a5dcf5')
    wins = []
    for z in (0.92, 2.1):
        for x in (-1.45, -0.92, 0.92, 1.45) if z < 1 else (-1.45, -0.92, -0.27, 0.27, 0.92, 1.45):
            wins += at(glass(), x, -d / 2 - 0.01, z)
        for x in (-1.4, -0.7, 0, 0.7, 1.4):
            wins += at(glass(), x, d / 2 + 0.01, z, 180)
        for y in (-1.7, -1.0, -0.33, 0.33, 1.0, 1.7):
            wins += at(glass(), w / 2 + 0.01, y, z, 90) + at(glass(), -w / 2 - 0.01, y, z, -90)
    f = -d / 2
    door = [box((0, f - 0.01, 0.8), (0.98, 0.06, 1.14), '#5a3026')] + [box((k * 0.24, f - 0.045, 0.79), (0.44, 0.04, 1.06), '#8f4a36', outline=0.6) for k in (1, -1)]
    door += [box((k * 0.24, f - 0.07, 1.02), (0.27, 0.02, 0.44), '#a5dcf5', bevel=0.006, outline=0.3) for k in (1, -1)] + [blob((k * 0.07, f - 0.08, 0.72), (0.02, 0.02, 0.05), '#f3c64f', seg=10, rows=8, outline=0.4) for k in (1, -1)]
    door += [box((0, f - 0.24, 1.46), (1.36, 0.52, 0.1), edge), *[beam((k * 0.58, f - 0.42, 0.1), (k * 0.58, f - 0.42, 1.42), 0.08, 0.08, cream) for k in (1, -1)], box((0, f - 0.32, 0.05), (1.5, 0.64, 0.1), '#c9bda8'), box((0, f - 0.2, 0.15), (1.3, 0.4, 0.12), '#d8cdb9')]
    zt = h + 0.14
    tower = [box((0, -0.5, zt + 0.42), (1.05, 1.05, 0.86), lambda x, y, z: '#ecd19c' if abs(x) > 0.52 else cream), box((0, -0.5, zt + 0.05), (1.14, 1.14, 0.1), '#e2c48d'), block(0, -0.5, zt + 0.84, zt + 1.5, (1.42, 1.42), (0.06, 0.06), edge, bevel=0.03), blob((0, -0.5, zt + 1.53), (0.06, 0.06, 0.06), '#f3c64f')]
    for turn, x, y in ((0, 0, -1.035), (90, 0.535, -0.5), (-90, -0.535, -0.5), (180, 0, 0.035)):
        tower += at([can(0, 0, 0, 0.03, 0.27, 0.27, '#5d4a40', bevel=0.008, seg=28).turn(math.pi / 2), can(0, 0, 0.022, 0.042, 0.225, 0.225, '#ffffff', bevel=0.004, seg=28, outline=0).turn(math.pi / 2), beam((0, -0.05, 0), (0, -0.05, 0.16), 0.022, 0.012, '#3b302b', outline=0), beam((0, -0.05, 0), (0.1, -0.05, -0.04), 0.026, 0.012, '#3b302b', outline=0), blob((0, -0.05, 0), (0.024, 0.012, 0.024), '#d5524a', seg=10, rows=6, outline=0),
                     *[blob((0.185 * math.sin(a), -0.044, 0.185 * math.cos(a)), (0.012, 0.006, 0.012), '#3b302b', seg=8, rows=6, outline=0) for a in (math.pi / 2 * i for i in range(4))]], x, y, zt + 0.44, turn)
    return {'Walls': walls, 'Roof': top, 'Windows': wins, 'Door': door, 'Clock tower': tower}


def kiosk():
    w, h, pink, mint, rose, white = 3.0, 1.95, '#f6bcd2', '#aee6d8', '#f27a9b', '#fffaf5'
    f = -w / 2
    walls = [box((0, 0, 0.12), (w + 0.08, w + 0.08, 0.24), '#b8788f'), box((0, 0, h / 2 + 0.1), (w, w, h - 0.2), lambda x, y, z: '#eaa3bf' if abs(x) > w / 2 - 0.01 else pink), box((0, 0, h + 0.09), (w + 0.36, w + 0.36, 0.2), '#79cbb8', bevel=0.04), box((0, 0, h + 0.19), (w + 0.16, w + 0.16, 0.04), mint, bevel=0.015, outline=0)]
    awning = []
    for turn in (0, 90):
        own, n = [], 10
        for i in range(n):  # cloth stripes with a round hem
            x, step = -w / 2 - 0.12 + i * (w + 0.24) / n, (w + 0.24) / n
            c = rose if i % 2 else white
            own += [slab((x, f - 0.5, h - 0.47), (step, 0, 0), (0, 0.5, 0.42), 0.03, c, bevel=0.006, outline=0.5), blob((x + step / 2, f - 0.497, h - 0.475), (step / 2, 0.022, 0.085), c, p=2.4, seg=14, rows=8, outline=0.6)]
        awning += at(own, turn=turn)
    hole = lambda wide, tall, color: [box((0, 0, 0), (wide, 0.05, tall), color, bevel=0.01), *[box((k * wide / 2, -0.02, 0), (0.06, 0.08, tall + 0.06), white, outline=0.6) for k in (1, -1)], box((0, -0.02, tall / 2), (wide + 0.06, 0.08, 0.06), white, outline=0.6), box((0, -0.14, -tall / 2 - 0.03), (wide + 0.24, 0.32, 0.07), white)]
    shop = at(hole(1.45, 0.62, '#7d4760'), 0.45, f - 0.01, 0.98) + at(hole(2.1, 0.62, '#b9e4f3'), w / 2 + 0.01, 0, 0.98, 90)
    tub = lambda x, c: [can(x, 0, 0, 0.1, 0.07, 0.085, white, seg=16, bevel=0.01, outline=0.7), blob((x, 0, 0.11), (0.075, 0.075, 0.06), c, seg=14, rows=8, outline=0.7)]
    shop += at(tub(0, '#f7a8bd') + tub(0.24, '#fff3d6') + tub(0.48, '#b98a63'), 0.2, f - 0.16, 0.67)
    shop += at([box((0, 0, 0), (0.62, 0.05, 1.3), '#8fd6c5'), box((0, -0.03, 0.28), (0.4, 0.03, 0.45), '#dff3fa', outline=0.6), blob((0.22, -0.05, -0.08), (0.028, 0.03, 0.028), '#f3c64f', seg=10, rows=8, outline=0.6)], -0.95, f - 0.01, 0.86)
    shop += [box((-0.95, f - 0.16, 0.07), (0.8, 0.32, 0.14), '#d9a3b6')] + at(window(0.9, 0.6, frame=white), -0.6, w / 2 + 0.01, 1.05, 180)
    z = h + 0.2
    ice = [can(0, 0, z, z + 0.06, 0.34, 0.34, '#59b7a2', seg=28), can(0, 0, z + 0.03, z + 0.72, 0.07, 0.31, '#eab065', seg=24, bevel=0.02)]
    for i in range(8):  # the waffle pattern
        a = 2 * math.pi * i / 8
        for s in (1, -1):
            ice.append(tube([((0.075 + 0.24 * t) * math.cos(a + s * t * 1.1), (0.075 + 0.24 * t) * math.sin(a + s * t * 1.1), z + 0.04 + 0.66 * t, 0.009) for t in (0, 0.33, 0.66, 1)], '#b97a37', seg=6, outline=0))
    drip = lambda x, y, c, up, r: [blob((x, y, up), (r, r, r * 0.95), c, seg=24, rows=14)] + [blob((x + r * 0.86 * math.cos(b), y + r * 0.86 * math.sin(b), up - r * 0.38), (r * 0.3, r * 0.3, r * 0.26), c, seg=12, rows=8, outline=0.6) for b in (2 * math.pi * i / 7 for i in range(7))]
    ice += drip(-0.2, -0.04, '#f7a8c0', z + 0.92, 0.27) + drip(0.21, -0.02, '#c39a7b', z + 0.92, 0.27) + drip(0, -0.03, '#fff6e0', z + 1.3, 0.28)
    ice += [blob((0, -0.03, z + 1.62), (0.09, 0.09, 0.085), '#e2443f', seg=16, rows=10), tube([(0, -0.03, z + 1.68, 0.012), (0.03, -0.03, z + 1.78, 0.01), (0.08, -0.03, z + 1.82, 0.009)], '#7a4a2b', seg=8, outline=0.6)]
    return {'Walls': walls, 'Awning': awning, 'Shop': shop, 'Ice cream': ice}


MODELS = {
    'house': thing('buildings', 'house', 'Family house', house, 0.013),
    'house-star': thing('buildings', 'house-star', 'Family house with a golden star', lambda: house(star=True), 0.013),
    'house-snow': thing('buildings', 'house-snow', 'Family house in the snow', lambda: house(True), 0.013),
    'school': thing('buildings', 'school', 'School', school, 0.013),
    'kiosk': thing('buildings', 'kiosk', 'Ice-cream kiosk', kiosk, 0.013),
}
