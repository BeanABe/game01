# Author: Vu Le Minh
"""Upgrades of the house, the fence and the four helpers. Every level has a shape of its own.

The names follow the game: the first level is the plain model (`house`, `cannon` ...), then come
`house-2` and `house-3`. A helper grows in one of two directions from its second level on, for
example `cannon-2-huge` and `cannon-3-huge` or `cannon-2-sneezy` and `cannon-3-sneezy`. All of them
keep the bones and the movements of the first level, so a game can swap one for the other.
"""
import garden
from armor import *  # noqa: F403
from buildings import house, star_sign
from garden import CANNON_BONES, GATE, TOWER_BONES, cannon_fire, look_around, tower_fire

ROOF = {k: (Vector((k * 1.48 - 0.05, -k * 2.45, 3.024)), Vector((0, k * 4.9, 0)), Vector((-k * 1.48, 0, 1.386))) for k in (1, -1)}


# ---- the house ---------------------------------------------------------------------------------------

def roof_plate(k, s0, s1, t0, t1, color=STEEL, trim=None):
    """A plate on the big roof; s runs along the eave and t up the slope, both from 0 to 1."""
    a, u, v = ROOF[k]
    n = u.cross(v).normalized()
    corner = a + u * s0 + v * t0 + n * 0.12
    wide, high, un, vn = u * (s1 - s0), v * (t1 - t0), u.normalized(), v.normalized()
    parts = [slab(corner, wide, high, 0.06, trim or color, bevel=0.018), slab(corner + un * 0.1 + vn * 0.1 + n * 0.05, wide - un * 0.2, high - vn * 0.2, 0.03, STEEL_LIGHT if not trim else color, bevel=0.01, outline=0.4)]
    return parts + [rivet(corner + un * (0.055 + i * (wide.length - 0.11)) + vn * (0.055 + j * (high.length - 0.11)) + n * 0.062, 0.028) for i in (0, 1) for j in (0, 1)]


def corner_guard(x, y, z0, z1, k, m, color=STEEL_DARK):
    """An angle iron around a corner of the walls; k and m say which one."""
    parts = [box((x + 0.02 * k, y + 0.02 * m, (z0 + z1) / 2), (0.2, 0.2, z1 - z0), color, bevel=0.02)]
    n = max(2, round((z1 - z0) / 0.5))
    for i in range(n):
        z = z0 + (z1 - z0) * (i + 0.5) / n
        parts += [rivet((x + 0.02 * k, y + 0.12 * m, z), 0.024), rivet((x + 0.12 * k, y + 0.02 * m, z), 0.024)]
    return parts


def house_2(snow=False):
    out = house(snow, bare=True, snow_from=0.56)
    y0, armor = -2.1, []
    armor += at(plate(0.72, 0.52), 0.6, y0 - 0.02, 0.56) + at(plate(0.3, 0.86), -0.93, y0 - 0.02, 0.7) + at(plate(0.62, 0.44), -1.5, -1.62, 0.5)
    armor += at(plate(0.32, 0.9), 0.74, y0 - 0.02, 2.66) + at(plate(0.3, 0.9), -0.9, y0 - 0.02, 2.66)
    for y in (-0.92, 1.12):
        armor += at(plate(0.72, 1.0), -1.86, y, 0.85, -90)
    for y in (0.22, 1.72):
        armor += at(plate(0.4, 0.62), 1.07, y, 2.82, 90)
    armor += at(plate(0.6, 0.9), -0.68, 2.12, 1.0, 180) + at(plate(0.4, 0.9), 0.84, 2.12, 2.66, 180)
    for y in (-1.04, 0.76):  # a low barricade along the veranda
        armor += at(plate(1.5, 0.52, trim=STEEL_DARK), 1.8, y, 0.62, 90)
    guards = [p for x, k in ((-1.15, -1), (1.05, 1)) for y, m in ((-2.1, -1), (2.1, 1)) for p in corner_guard(x, y, 0.2, 3.2, k, m)]
    door = [box((-0.3, y0 - 0.09, z), (0.9, 0.04, 0.1), STEEL_DARK, bevel=0.012) for z in (0.56, 1.42)] + [rivet((-0.3 + dx, y0 - 0.115, z), 0.02) for z in (0.56, 1.42) for dx in (-0.37, -0.13, 0.13, 0.37)]
    roof_ = [p for k in (1, -1) for s in ((0.06, 0.44), (0.56, 0.94)) for p in roof_plate(k, *s, 0.1, 0.52)]
    roof_ += [beam((-0.05, y, 4.42), (-0.05 + k * 1.49, y, 3.03), 0.07, 0.19, STEEL, outline=0.9) for y in (-2.49, 2.49) for k in (1, -1)]
    roof_ += [rivet((-0.05 + k * 1.45 * t, y * 1.018, 4.42 - 1.39 * t), 0.026) for y in (-2.49, 2.49) for k in (1, -1) for t in (0.12, 0.37, 0.62, 0.87)]
    return {**out, 'Armor': armor, 'Corner guards': guards, 'Door bands': door, 'Roof armor': roof_, 'Crest': at(shield(0.3), -0.1, y0 - 0.36, 2.42)}


def house_3(snow=False):
    out = house(snow, bare=True, snow_from=0.86)
    y0, armor = -2.1, []
    lit = lambda w: [box((0, -0.075, 0), (w, 0.03, 0.045), GLOW, bevel=0.008, outline=0.3)]
    heavy = lambda w, h: plate(w, h, STEEL, trim=IRON, thick=0.08)
    armor += at(heavy(0.76, 0.6) + lit(0.4), 0.58, y0 - 0.02, 0.56) + at(heavy(0.36, 1.1), -0.93, y0 - 0.02, 0.8) + at(heavy(0.72, 0.56) + lit(0.36), -1.5, -1.62, 0.52)
    armor += at(heavy(0.4, 1.0), 0.76, y0 - 0.02, 2.68) + at(heavy(0.4, 1.0), -0.9, y0 - 0.02, 2.68)
    for y in (-0.95, 1.15):
        armor += at(heavy(0.8, 1.3) + lit(0.44), -1.86, y, 0.92, -90)
    for y in (0.22, 1.72):
        armor += at(heavy(0.46, 0.74), 1.07, y, 2.82, 90)
    armor += at(heavy(0.7, 1.1) + lit(0.36), -0.68, 2.12, 1.0, 180) + at(heavy(0.46, 1.0), 0.84, 2.12, 2.66, 180) + at(heavy(0.46, 1.0), -0.98, 2.12, 2.66, 180)
    for y in (-1.04, 0.76):
        armor += at(heavy(1.6, 0.78) + lit(1.0), 1.8, y, 0.66, 90)
        for d in (-0.6, 0, 0.6):
            armor += cone((1.86, y + d, 0.38), (1, 0, 0.12), 0.085, 0.27)
    for x in (0.34, 0.82):
        armor += cone((x, y0 - 0.08, 0.36), (0, -1, 0.12), 0.08, 0.26)
    guards = [p for x, k in ((-1.15, -1), (1.05, 1)) for y, m in ((-2.1, -1), (2.1, 1)) for p in corner_guard(x, y, 0.2, 3.2, k, m, IRON) + [box((x + 0.03 * k, y + 0.03 * m, z), (0.28, 0.28, 0.09), GOLD, bevel=0.02) for z in (0.3, 1.7, 3.06)]]
    # a steel door with a wheel, like a bank safe
    door = at(plate(0.88, 1.5, STEEL, thick=0.09, trim=IRON) + [hoop((0, -0.17, 0.02), 0.17, 0.022, GOLD, axis='y', seg=22), can(0, 0, 0.08, 0.2, 0.05, 0.045, GOLD_DARK, seg=14, bevel=0.01).turn(math.pi / 2).move(0, 0, 0.02),
               *[beam((-0.16 * math.cos(a), -0.17, 0.02 - 0.16 * math.sin(a)), (0.16 * math.cos(a), -0.17, 0.02 + 0.16 * math.sin(a)), 0.026, 0.026, GOLD, bevel=0.006, outline=0.6) for a in (0.5, 0.5 + math.pi / 3, 0.5 + 2 * math.pi / 3)],
               *[p for z in (-0.5, 0.52) for p in at(lit(0.46), 0, -0.05, z)]], -0.3, y0 - 0.07, 0.97)
    # battlements instead of the wooden balcony rail
    balcony = [box((-0.1, y0 - 0.35, 2.36), (1.36, 0.1, 0.42), STEEL, bevel=0.025), *[box((-0.1 + d, y0 - 0.35, 2.62), (0.24, 0.12, 0.16), STEEL_DARK, bevel=0.02) for d in (-0.54, -0.18, 0.18, 0.54)], *[box((-0.1 + k * 0.63, y0 - 0.18, 2.36), (0.1, 0.36, 0.42), STEEL, bevel=0.025) for k in (1, -1)]]
    balcony += at(shield(0.36, '#c8414b'), -0.1, y0 - 0.4, 2.42) + [rivet((-0.1 + d, y0 - 0.405, z), 0.022) for d in (-0.6, 0.6) for z in (2.22, 2.5)]
    roof_ = [p for k in (1, -1) for s in ((0.04, 0.33), (0.36, 0.64), (0.67, 0.96)) for t in ((0.04, 0.44), (0.48, 0.86)) for p in roof_plate(k, *s, *t, STEEL, IRON)]
    roof_ += [beam((-0.05, y, 4.43), (-0.05 + k * 1.52, y, 3.01), 0.09, 0.24, IRON, outline=0.9) for y in (-2.5, 2.5) for k in (1, -1)]
    roof_ += [rivet((-0.05 + k * 1.45 * t, y * 1.02, 4.41 - 1.39 * t), 0.03, GOLD) for y in (-2.5, 2.5) for k in (1, -1) for t in (0.12, 0.37, 0.62, 0.87)]
    roof_ += [p for y in (-2.0, 1.1, 2.0) for p in cone((-0.05, y, 4.6), (0, 0, 1), 0.11, 0.32)]
    # the turret with the ball that holds the shield over the yard
    tx, ty = -0.05, -0.55
    turret = [can(tx, ty, 4.1, 4.92, 0.5, 0.42, STEEL, seg=26, bevel=0.03), can(tx, ty, 4.56, 4.66, 0.5, 0.49, GOLD, seg=26, bevel=0.02), can(tx, ty, 4.9, 5.02, 0.56, 0.6, STEEL_DARK, seg=28, bevel=0.03)]
    turret += [p.move(tx, ty, 0) for p in around(lambda i: [box((0, 0, 0), (0.24, 0.12, 0.2), STEEL if i % 2 else STEEL_LIGHT, bevel=0.02)], 8, 0.53, 5.1)]
    turret += [can(tx, ty, 5.0, 5.2, 0.24, 0.16, IRON, seg=20, bevel=0.02)]
    turret += [p.move(tx, ty, 0) for p in around(lambda i: [tube([(0, 0, 0, 0.035), (0, -0.09, 0.14, 0.034), (0, -0.07, 0.32, 0.026), (0, 0.05, 0.42, 0.012)], GOLD, seg=10, steps=3)], 4, 0.22, 5.12, TAU / 8)]
    ball = orb((tx, ty, 5.42), 0.24)
    return {**{k: v for k, v in out.items() if k != 'Balcony'}, 'Balcony': out['Balcony'][:10] + balcony, 'Armor': armor, 'Corner guards': guards, 'Steel door': door, 'Roof armor': roof_, 'Turret': turret, 'Shield ball': ball, 'Star': at(star_sign(), -0.05, -1.62, 4.56)}


# ---- the fence ------------------------------------------------------------------------------------------

def fence_steel():
    out = garden.fence_stone()
    armor = [p for k in (1, -1) for p in at(plate(0.62, 0.42, trim=IRON, thick=0.06), 0.355 * k, -0.085, 0.27)] + at(plate(1.3, 0.4, trim=IRON, thick=0.05), 0, 0.085, 0.27, 180)
    top = [box((0, 0, 0.57), (1.44, 0.28, 0.1), STEEL, bevel=0.025), box((0, 0, 0.63), (1.44, 0.12, 0.05), IRON, bevel=0.012)] + [rivet((x, -0.142, 0.57), 0.02) for x in (-0.6, -0.2, 0.2, 0.6)]
    top += [p for x in (-0.525, -0.175, 0.175, 0.525) for p in cone((x, 0, 0.64), (0, 0, 1), 0.06, 0.2)]
    return {'Wall': out['Wall'], 'Armor': armor, 'Top': top}


def post_steel():
    out = garden.post_stone()
    parts = [p for t in (0, 90, 180, 270) for p in at(at(plate(0.24, 0.5, trim=IRON, thick=0.04), 0, -0.125, 0.34), turn=t)]
    cap = [box((0, 0, 0.71), (0.37, 0.37, 0.09), STEEL, bevel=0.025), box((0, 0, 0.77), (0.25, 0.25, 0.06), GOLD, bevel=0.015), can(0, 0, 0.79, 0.86, 0.075, 0.06, IRON, seg=16)]
    return {'Post': out['Post'][:1], 'Armor': parts, 'Cap': cap, 'Light': orb((0, 0, 0.95), 0.105)}


def gate_steel():
    parts = []
    for k, bone in ((1, 'leafL'), (-1, 'leafR')):
        leaf = [(0.02, 0.04), (0.66, 0.04), (0.66, 0.58), (0.02, 0.72)]
        shape = [(k * x, z) for x, z in leaf][::k]
        inner = [(k * x, z) for x, z in ((0.09, 0.12), (0.59, 0.12), (0.59, 0.51), (0.09, 0.61))][::k]
        parts += [prism(shape, -0.035, 0.035, IRON, bone, bevel=0.015)] + [prism(inner, y - 0.012, y + 0.012, STEEL, bone, bevel=0.008, outline=0.5) for y in (-0.04, 0.04)]
        parts += [box((0.34 * k, y, z), (0.6, 0.025, 0.06), STEEL_LIGHT, bone, bevel=0.008, outline=0.5) for z in (0.2, 0.44) for y in (-0.055, 0.055)]
        parts += [rivet((x * k, -0.07, z), 0.018, bone=bone) for x in (0.1, 0.34, 0.58) for z in (0.2, 0.44)]
        parts += [p for x, z in ((0.14, 0.7), (0.34, 0.655), (0.54, 0.61)) for p in cone((x * k, 0, z - 0.02), (0, 0, 1), 0.045, 0.16, bone=bone)]
        half = [(0, -0.17), (0.075, -0.11), (0.125, -0.02), (0.13, 0.12), (0, 0.16)]
        parts += [prism([(k * x, z + 0.34) for x, z in half][::k], -0.1, -0.05, GOLD, bone, bevel=0.008), prism([(k * x * 0.74, z * 0.74 + 0.34) for x, z in half][::k], -0.114, -0.08, '#3f78c4', bone, bevel=0.006, outline=0.3)]
    return {'Leaves': parts}


# ---- garden lamp: Wide Light and Cozy Light -----------------------------------------------------------------

def lantern(z, size, glass='#ffe08a', pale='#fff7cf', frame='#6d9460', dark='#4d6d45', roof='#a9714a'):
    """The head of the lamp standing on height z."""
    parts = [block(0, 0, 0, 0.09, (0.14, 0.14), (0.28, 0.28), dark), box((0, 0, 0.105), (0.33, 0.33, 0.045), frame)]
    parts += [beam((0.125 * a, 0.125 * b, 0.12), (0.175 * a, 0.175 * b, 0.46), 0.032, 0.032, frame, bevel=0.006) for a in (1, -1) for b in (1, -1)]
    parts += [box((0, 0, 0.47), (0.46, 0.46, 0.05), frame), block(0, 0, 0.495, 0.59, (0.38, 0.38), (0.24, 0.24), roof), block(0, 0, 0.58, 0.66, (0.24, 0.24), (0.1, 0.1), roof)]
    light = [block(0, 0, 0.125, 0.45, (0.25, 0.25), (0.35, 0.35), glass, outline=0), blob((0, 0, 0.28), (0.06, 0.2, 0.11), pale, seg=14, rows=10, outline=0), blob((0, 0, 0.28), (0.2, 0.06, 0.11), pale, seg=14, rows=10, outline=0)]
    for p in parts + light:
        p.verts = p.verts * size
        p.move(0, 0, z)
    return parts, light


def spot(turn, r, z, size=1.0, color=STEEL, light='#ffe98f'):
    """A small floodlight on an arm."""
    parts = [tube([(0, 0, -0.06, 0.022), (0, -0.1, -0.08, 0.022), (0, -0.14, 0.0, 0.022)], IRON, seg=10, steps=3), pipe(-0.06, -0.22, 0.02, 0.06, color, 0.115), blob((0, -0.215, 0.02), (0.098, 0.035, 0.098), light, seg=18, rows=8, outline=0), hoop((0, -0.22, 0.02), 0.108, 0.014, GOLD, axis='y')]
    for p in parts:
        p.verts = p.verts * size
    return [p.turn(0, 0, math.radians(turn)) for p in at(parts, 0, -r, z)]


def lamp_foot(level, metal, trim):
    parts = [block(0, 0, 0, 0.16, (0.52, 0.52), (0.42, 0.42), '#bdb1a2', bevel=0.03), block(0, 0, 0.15, 0.5, (0.32, 0.32), (0.22, 0.22), metal), box((0, 0, 0.5), (0.27, 0.27, 0.05), trim)]
    parts += [box((0, 0, 0.8), (0.13, 0.13, 0.62), STEEL_DARK if level > 2 else '#b27a48'), box((0, 0, 0.8), (0.18, 0.18, 0.08), trim)]
    if level > 2:
        parts += [p for t in (0, 90, 180, 270) for p in at(at(plate(0.3, 0.26, metal, thick=0.035), 0, -0.155, 0.32), turn=t)] + [box((0, 0, 0.09), (0.56, 0.56, 0.07), trim, bevel=0.02)]
    return parts


def lamp_wide(level):
    head, light = lantern(1.05, 1.15 if level == 2 else 1.25, frame=STEEL, dark=STEEL_DARK, roof=GOLD_DARK)
    out = {'Post': lamp_foot(level, STEEL, GOLD), 'Lantern': head, 'Light': light}
    if level == 2:
        out['Spots'] = [p for t in (45, -45, 135, -135) for p in spot(t, 0.05, 0.98, 0.95)]
        out['Lantern'] += [can(0, 0, 1.8, 1.85, 0.05, 0.045, IRON, seg=14)] + orb((0, 0, 1.9), 0.065, '#ffe98f', '#fffbe0')
    else:  # a little lighthouse
        out['Spots'] = [p for t in (0, 90, 180, -90) for p in spot(t, 0.07, 0.96, 1.1)]
        out['Lantern'] += [can(0, 0, 1.86, 1.93, 0.27, 0.3, IRON, seg=22), *[can(0.21 * math.cos(a), 0.21 * math.sin(a), 1.92, 2.17, 0.016, 0.016, GOLD, seg=8, bevel=0.004, outline=0.6) for a in (TAU * i / 6 for i in range(6))], can(0, 0, 2.15, 2.2, 0.27, 0.27, STEEL, seg=22), can(0, 0, 2.19, 2.36, 0.25, 0.05, GOLD_DARK, seg=22, bevel=0.02), blob((0, 0, 2.38), (0.05, 0.05, 0.05), GOLD, seg=14, rows=8)]
        out['Light'] += [can(0, 0, 1.92, 2.16, 0.17, 0.17, '#ffe98f', seg=20, outline=0), can(0, 0, 1.95, 2.13, 0.175, 0.175, '#fffbe0', seg=20, bevel=0.03, outline=0)]
        out['Beams'] = [p for k in (0, 180) for p in at([pipe(-0.16, -0.32, 2.04, 0.07, STEEL, 0.12), blob((0, -0.315, 2.04), (0.1, 0.03, 0.1), '#fffbe0', seg=18, rows=8, outline=0), hoop((0, -0.32, 2.04), 0.112, 0.015, GOLD, axis='y')], turn=k + 45)]
    return out


def lamp_cozy(level):
    rose, deep, pale = '#e58aa5', '#b9577a', '#ffd9e4'
    head, light = lantern(1.05, 1.05 if level == 2 else 1.2, '#ffb3c8', '#fff0f4', rose, deep, '#d9647f')
    out = {'Post': lamp_foot(level, rose, GOLD), 'Lantern': head, 'Light': light}
    top = 1.05 + 0.66 * (1.05 if level == 2 else 1.2)
    out['Hearts'] = at([heart(0.13 if level == 2 else 0.17, '#f2476a', 0.08).move(0, 0.04, 0)], 0, 0, top + 0.12) + at([heart(0.075, '#f2476a', 0.03)], 0, -0.1, 0.8)
    vine = [tube([(0.108 * math.cos(q), 0.108 * math.sin(q), 0.52 + 0.5 * q / 11, 0.013) for q in (11 * i / 26 for i in range(27))], '#5f9e45', seg=8, steps=1, outline=0.6)]
    vine += [blob((0.12 * math.cos(q), 0.12 * math.sin(q), 0.52 + 0.5 * q / 11), (0.034, 0.034, 0.03), (pale, '#ff8fb1')[i % 2], seg=10, rows=8, outline=0.6) for i, q in enumerate((1.5, 3.6, 5.2, 7.4, 9.4))]
    out['Roses'] = vine
    if level == 3:  # two small lanterns on golden arms and a pair of wings
        for k in (1, -1):
            out['Lantern'] += [tube([(0.05 * k, 0, 0.98, 0.024), (0.24 * k, 0, 0.94, 0.022), (0.42 * k, 0, 1.06, 0.02), (0.4 * k, 0, 1.2, 0.018), (0.34 * k, 0, 1.18, 0.016)], GOLD, seg=10, steps=4)]
            a, b = lantern(0.66, 0.6, '#ffb3c8', '#fff0f4', rose, deep, '#d9647f')
            out['Lantern'] += at(a, 0.42 * k, 0, 0)
            out['Light'] += at(b, 0.42 * k, 0, 0)
            for i, (far, up) in enumerate(((0.34, 0.3), (0.32, 0.17), (0.26, 0.05))):
                out['Hearts'].append(tube([(0.05 * k, 0.1, top - 0.02 - 0.06 * i, 0.03), ((0.05 + far * 0.55) * k, 0.12, top + up * 0.55, 0.062), ((0.05 + far) * k, 0.13, top + up, 0.012)], '#fff6f8', seg=12, flat=0.4, side=(0, 0, 1), steps=4))
    return out


# ---- sprinkler: Big Splash and Ice Water -----------------------------------------------------------------------

def jets(n, z, reach, r, tube_color, mouth, dark, start=0.0, up=0.0, bone='head'):
    parts = []
    for i in range(n):
        a = TAU * i / n + start
        c, s = math.cos(a), math.sin(a)
        f = lambda d, w: (d * c, d * s, z + up * d, w)
        parts += [tube([f(0.06, r), f(reach, r)], tube_color, bone, 14, steps=1, round_ends=False), tube([f(reach - 0.02, r * 1.45), f(reach + 0.09, r * 1.6)], mouth, bone, 16, steps=1, round_ends=False), tube([f(reach + 0.08, r), f(reach + 0.099, r)], dark, bone, 12, steps=1, round_ends=False, outline=0)]
    return parts


def feet(metal, shoe, spread=0.36, r=0.042):
    parts = []
    for i in range(4):
        a = TAU * i / 4 + TAU / 8
        c, s = math.cos(a), math.sin(a)
        parts += [tube([(0.1 * c, 0.1 * s, 0.42, r), (spread * c, spread * s, 0.07, r)], metal, seg=14, steps=1), can((spread + 0.02) * c, (spread + 0.02) * s, 0, 0.11, 0.09, 0.066, shoe, seg=16, bevel=0.015), tube([(0.17 * c, 0.17 * s, 0.34, r * 1.35), (0.24 * c, 0.24 * s, 0.24, r * 1.3)], shoe, seg=14, steps=1)]
    return parts


def sprinkler_splash(level):
    blue, sky, orange = '#2f7fc4', '#62b4ea', '#f08a2c'
    legs = garden.sprinkler()['Legs'] if level == 2 else feet(STEEL, IRON, 0.4, 0.05)
    body = [can(0, 0, 0.36, 0.44, 0.19, 0.18, STEEL_DARK, seg=26, bevel=0.02), can(0, 0, 0.43, 0.64, 0.12, 0.12, blue, seg=24), can(0, 0, 0.62, 0.69, 0.14, 0.13, GOLD, seg=24)]
    head = [can(0, 0, 0.69, 0.75, 0.1, 0.1, blue, 'head', seg=22), can(0, 0, 0.74, 0.92, 0.125, 0.12, orange, 'head', seg=24, bevel=0.02)] + jets(6, 0.83, 0.27, 0.04, sky, orange, '#7c3f17')
    out = {'Legs': legs, 'Body': body}
    for k in ((1, -1) if level == 3 else (1,)):  # water tanks
        body += [can(0.27 * k, 0.05, 0.34, 0.68, 0.1, 0.1, sky, seg=20, bevel=0.045), *[can(0.27 * k, 0.05, z, z + 0.035, 0.106, 0.106, STEEL, seg=20, bevel=0.006, outline=0.6) for z in (0.41, 0.57)], tube([(0.27 * k, 0.05, 0.68, 0.025), (0.25 * k, 0.03, 0.76 - 0.06, 0.025), (0.1 * k, 0, 0.66, 0.025)], IRON, seg=10, steps=3)]
    if level == 2:
        head += [can(0, 0, 0.91, 0.97, 0.075, 0.07, blue, 'head', seg=18), blob((0, 0, 1.0), (0.06, 0.06, 0.07), sky, 'head', seg=16, rows=10)]
    else:  # a second row of jets and a dome full of water
        head += [can(0, 0, 0.91, 1.02, 0.09, 0.09, blue, 'head', seg=22)] + jets(4, 1.05, 0.2, 0.036, sky, GOLD, '#7c3f17', TAU / 8, 0.35) + [can(0, 0, 1.0, 1.1, 0.12, 0.13, STEEL, 'head', seg=22, bevel=0.02), blob((0, 0, 1.13), (0.125, 0.125, 0.14), '#8fd8fa', 'head', seg=22, rows=14), blob((-0.045, -0.09, 1.2), (0.03, 0.025, 0.035), '#ffffff', 'head', seg=10, rows=6, outline=0), can(0, 0, 1.25, 1.29, 0.035, 0.03, GOLD, 'head', seg=12)]
        body += [p for t in (0, 180) for p in at(at(plate(0.24, 0.2, trim=IRON, thick=0.04), 0, -0.13, 0.53), turn=t)]
    out['Head'] = head
    return out


def sprinkler_ice(level):
    deep, ice, pale, frost = '#4c8fd0', '#8fd0f2', '#d8f3fd', '#f4fcff'
    legs = [p for p in feet(ice, deep, 0.36 if level == 2 else 0.4, 0.04 if level == 2 else 0.05)]
    body = [can(0, 0, 0.36, 0.45, 0.19, 0.18, deep, seg=26, bevel=0.02), can(0, 0, 0.43, 0.64, 0.12, 0.12, ice, seg=24), can(0, 0, 0.62, 0.69, 0.15, 0.13, frost, seg=24, bevel=0.03)]
    icicles = [p for p in around(lambda i: [crystal((0, 0, 0), (0, 0, -0.1 - 0.04 * (i % 2)), 0.026, pale)], 10, 0.175, 0.4)]
    head = [can(0, 0, 0.69, 0.75, 0.1, 0.1, deep, 'head', seg=22), can(0, 0, 0.74, 0.92, 0.12, 0.115, ice, 'head', seg=24, bevel=0.02)] + jets(4 if level == 2 else 6, 0.83, 0.25, 0.04, pale, deep, '#23548a')
    n = 5 if level == 2 else 8
    for i in range(n):
        a = TAU * i / n
        c, s = math.cos(a), math.sin(a)
        head.append(crystal((0.05 * c, 0.05 * s, 0.9), ((0.12 + 0.05 * (level - 2)) * c, (0.12 + 0.05 * (level - 2)) * s, 1.06 + 0.06 * (i % 2)), 0.036, (ice, pale)[i % 2], 'head'))
    head.append(crystal((0, 0, 0.9), (0, 0, 1.18 if level == 2 else 1.3), 0.055 if level == 2 else 0.075, pale, 'head'))
    out = {'Legs': legs, 'Body': body, 'Icicles': icicles, 'Head': head}
    if level == 3:  # big snowflakes and blocks of ice
        flake = lambda: [p for i in range(6) for p in [q.turn(0, math.pi / 3 * i, 0) for q in (beam((0, 0, 0), (0, 0, 0.17), 0.03, 0.03, frost, bevel=0.006, outline=0.7), beam((0, 0, 0.09), (0.05, 0, 0.14), 0.022, 0.022, frost, bevel=0.005, outline=0.6), beam((0, 0, 0.09), (-0.05, 0, 0.14), 0.022, 0.022, frost, bevel=0.005, outline=0.6))]]
        out['Snowflakes'] = [p for t in (0, 120, 240) for p in at(at(flake(), 0, -0.2, 0.54), turn=t)]
        out['Icicles'] += [p for i in range(4) for p in [crystal((0.4 * math.cos(a), 0.4 * math.sin(a), 0.02), (0.5 * math.cos(a), 0.5 * math.sin(a), 0.3), 0.06, (ice, pale)[i % 2]) for a in (TAU * i / 4,)]]
    return out


# ---- arrow tower: Double Arrows and Giant Arrow -------------------------------------------------------------------

def crossbow(x0, span, size=1.0, limb=STEEL, stock='#c78f58', tip='#ee6a45', z=1.25, long=1.0, steel=True):
    """One bow, its string and its arrow, on the bones of the first tower."""
    s, wood = size, '#a87040'
    aim = [box((x0, 0.05, z), (0.09 * s, 0.88 * long, 0.1 * s), stock, 'aim', bevel=0.015), box((x0, -0.33 * long, z), (0.2 * s, 0.13, 0.15 * s), IRON, 'aim', bevel=0.02), box((x0, 0.44 * long, z + 0.03), (0.12 * s, 0.07, 0.18 * s), IRON, 'aim', bevel=0.012)]
    aim += [tube([(x0, -0.36, z, 0.036 * s), (x0 + 0.4 * span * k, -0.35, z + 0.015, 0.034 * s), (x0 + 0.8 * span * k, -0.2, z + 0.03, 0.027 * s), (x0 + span * k, -0.04, z + 0.06, 0.02 * s)], limb, 'aim', 12) for k in (1, -1)]
    aim += [blob((x0 + span * k, -0.04, z + 0.06), (0.034 * s,) * 3, GOLD, 'aim', seg=10, rows=8) for k in (1, -1)] + ([box((x0 + 0.42 * span * k, -0.35, z + 0.015), (0.05, 0.085 * s, 0.085 * s), GOLD, 'aim', bevel=0.01, outline=0.6) for k in (1, -1)] if steel else [])
    soft = lambda x, y, zz: {'string': 1 - fade(abs(x - x0) / span, 0.1, 0.9), 'aim': fade(abs(x - x0) / span, 0.1, 0.9)}
    string = [tube([(x0 + span * k, y, z + 0.068, 0.007 * s) for k, y in ((1, -0.04), (0.04, 0.33), (-0.04, 0.33), (-1, -0.04))], '#f3e6cb', soft, 6, steps=0, side=(0, 0, 1), outline=0.4)]
    a = z + 0.078 * (0.5 + 0.5 * s)
    f = -0.56 * long
    arrow = [tube([(x0, 0.34, a, 0.016 * s), (x0, f, a, 0.016 * s)], wood, 'arrow', 10, steps=1), tube([(x0, f + 0.02, a, 0.025 * s), (x0, f - 0.04, a, 0.05 * s), (x0, f - 0.14, a, 0.1 * s), (x0, f - 0.175, a, 0.108 * s)], tip, 'arrow', 22, steps=2, round_ends=False), tube([(x0, f - 0.175, a, 0.082 * s), (x0, f - 0.185, a, 0.082 * s)], '#a63c25', 'arrow', 20, steps=1, round_ends=False, outline=0)]
    arrow += [slab((x0, 0.18, a), (0, 0.17, 0), (0.07 * c * s, 0, 0.07 * t * s), 0.012, '#fff4df', 'arrow', bevel=0.004, outline=0.6) for c, t in ((1, 0.5), (-1, 0.5), (0, 1.0))]
    return aim, string, arrow


def tower_stand(level):
    base = garden.tower()
    out = {'Stand': base['Stand'], 'Ladder': base['Ladder']}
    armor = [p for t in (90, -90, 180) for p in at(at(plate(0.54, 0.4), 0, -0.37, 0.62), turn=t)]
    armor += [box((0.335 * a, 0.335 * b, 0.2), (0.17, 0.17, 0.2), STEEL_DARK, bevel=0.02) for a in (1, -1) for b in (1, -1)]
    if level == 3:  # steel all around, with battlements
        armor = [p for t in (90, -90, 180) for p in at(at(plate(0.72, 0.62, trim=IRON, thick=0.07), 0, -0.36, 0.5), turn=t)]
        armor += [box((0.36 * a, 0.36 * b, 0.46), (0.2, 0.2, 0.92), IRON, bevel=0.03) for a in (1, -1) for b in (1, -1)] + [box((0.36 * a, 0.36 * b, z), (0.24, 0.24, 0.07), GOLD, bevel=0.015) for a in (1, -1) for b in (1, -1) for z in (0.12, 0.8)]
        armor += [p for t in (90, -90, 180) for x in (-0.3, 0, 0.3) for p in at(at([box((0, 0, 0), (0.2, 0.09, 0.2), STEEL, bevel=0.02)], x, -0.42, 1.06), turn=t)]
        armor += [p for a in (1, -1) for b in (1, -1) for p in cone((0.4 * a, 0.4 * b, 0.42), (a, b, 0.15), 0.07, 0.2)]
    out['Armor'] = armor
    out['Turntable'] = [can(0, 0, 0.98, 1.06, 0.25, 0.23, IRON, 'turn', seg=28), can(0, 0, 1.05, 1.08, 0.2, 0.2, GOLD, 'turn', seg=28, bevel=0.006, outline=0.5), *[box((0.085 * k, 0.02, 1.16), (0.06, 0.22, 0.28), STEEL_DARK, 'turn', bevel=0.02) for k in (1, -1)]]
    return out


def tower_double(level):
    out = tower_stand(level)
    gap, span = (0.25, 0.31) if level == 2 else (0.27, 0.35)
    aim, string, arrow = [], [], []
    for k in (1, -1):
        for group, parts in zip((aim, string, arrow), crossbow(gap * k, span, 0.85 if level == 2 else 1.0, '#a87040' if level == 2 else STEEL, tip='#ee6a45' if level == 2 else '#3f8fe0')):
            group += parts
    aim += [beam((-gap, y, 1.25), (gap, y, 1.25), 0.07, 0.07, STEEL_DARK, 'aim') for y in (-0.12, 0.2)] + [can(0, 0.02, 1.2, 1.32, 0.07, 0.07, GOLD, 'aim', seg=18)]
    if level == 3:
        aim += [p.move(0, -0.42, 1.36) for p in plate(0.3, 0.32, trim=IRON, bone='aim') + [star((0, -0.075, 0), 0.085, GOLD, 'aim', 0.03, outline=0.6)]]
    return {**out, 'Crossbow': aim, 'String': string, 'Arrow': arrow}


def tower_giant(level):
    out = tower_stand(level)
    big = 1.45 if level == 2 else 1.8
    aim, string, arrow = crossbow(0, 0.62 if level == 2 else 0.74, big, STEEL if level == 2 else IRON, tip='#ee6a45' if level == 2 else '#d63a45', long=1.12 if level == 2 else 1.2, z=1.27)
    if level == 3:
        aim += [p for k in (1, -1) for p in at(gear(0.13, 0.05, GOLD, bone='aim'), turn=90, x=0.15 * k, y=0.3, z=1.26)]
        aim += [p for k in (1, -1) for x in (0.32, 0.55) for p in cone((x * k, -0.33 + 0.28 * (x - 0.3), 1.29), (0.25 * k, -1, 0.1), 0.045, 0.15, bone='aim')]
        aim += [p.turn(0, 0, 0.42 * k).move(0.33 * k, -0.4, 1.12) for k in (1, -1) for p in plate(0.36, 0.34, trim=IRON, bone='aim')]
        arrow += [tube([(0, y, 1.38, 0.05), (0, y - 0.05, 1.38, 0.05)], GOLD, 'arrow', 16, steps=1, round_ends=False, outline=0.7) for y in (-0.1, -0.3)]
    else:
        aim += [box((0, 0.2, 1.27), (0.2, 0.1, 0.2), STEEL_DARK, 'aim', bevel=0.02)]
    return {**out, 'Crossbow': aim, 'String': string, 'Arrow': arrow}


# ---- smoke cannon: Huge Smoke and Sneezy Smoke ------------------------------------------------------------------------

def cannon_base(level, cheek):
    base = garden.cannon()
    foot = base['Foot']
    turn = [can(0, 0, 0.19, 0.31, 0.39, 0.37, STEEL_DARK, 'turn', seg=34, bevel=0.025)]
    for k in (1, -1):
        side = [(-0.24, 0.29), (0.24, 0.29), (0.17, 0.58), (0.09, 0.72), (-0.09, 0.72), (-0.17, 0.58)]
        turn += [prism(side, -0.05, 0.05, cheek, 'turn', bevel=0.02).turn(0, 0, math.pi / 2).move(0.3 * k, 0.03, 0), can(0, 0, 0, 0.06, 0.075, 0.07, GOLD, 'turn', seg=18).turn(0, math.pi / 2 * k).move(0.34 * k, 0.03, 0.57)]
        turn += [rivet((0.355 * k, 0.03 + dy, z), 0.022, bone='turn') for dy, z in ((-0.16, 0.37), (0.16, 0.37))]
    if level == 3:
        foot = foot[:1] + [can(0, 0, 0.06, 0.13, 0.465, 0.455, IRON, seg=30, bevel=0.015)] + around(lambda i: plate(0.3, 0.24, trim=IRON, thick=0.05), 8, 0.43, 0.13, TAU / 16) + around(lambda i: cone((0, 0, 0), (0, -1, 0.1), 0.06, 0.19), 8, 0.45, 0.13)
        turn += [p for k in (1, -1) for p in at(gear(0.15, 0.05, STEEL_LIGHT, 12, 'turn'), turn=90, x=0.38 * k, y=0.03, z=0.57)]
    return foot, turn


def raised(parts):
    return [p.turn(-0.42).move(0, 0.03, 0.58) for p in parts]


def bore(pts, color, x=0.0, z=0.0, **more):
    return tube([(x, y, z, r) for y, r in pts], color, 'barrel', 28, side=(1, 0, 0), round_ends=False, **more)


def cannon_huge(level):
    foot, turn = cannon_base(level, STEEL if level == 2 else IRON)
    k = 1.14 if level == 2 else 1.28
    blue, light = ('#3d6fa6', '#7fa9d6') if level == 2 else ('#4a5668', '#8494a8')
    barrel = [bore([(0.46, 0.07), (0.4, 0.19 * k), (0.28, 0.25 * k), (0.08, 0.255 * k), (-0.2, 0.23 * k), (-0.46, 0.215 * k)], blue, steps=5), bore([(-0.42, 0.235 * k), (-0.5, 0.285 * k), (-0.62, 0.3 * k)], light, steps=2), bore([(-0.6, 0.235 * k), (-0.655, 0.235 * k)], '#1f2836', steps=1, outline=0)]
    for y, r in ((0.24, 0.262), (-0.02, 0.256), (-0.28, 0.232)):
        barrel += band(y, 0, r * k, 0.08, GOLD if level == 2 else GOLD_DARK, 'barrel', studs=10, out=1.06)
    barrel += [blob((0, 0.5, 0), (0.1, 0.08, 0.1), light, 'barrel', seg=18, rows=10)]
    for s in (1, -1):  # smoke pipes
        barrel += [tube([(0.13 * s, 0.24, 0.2 * k, 0.045), (0.16 * s, 0.32, 0.32 * k, 0.045), (0.17 * s, 0.4, 0.44 * k, 0.05)], STEEL_LIGHT, 'barrel', 14, steps=3, round_ends=False), tube([(0.17 * s, 0.395, 0.43 * k, 0.062), (0.174 * s, 0.42, 0.47 * k, 0.064)], IRON, 'barrel', 14, steps=1, round_ends=False)]
    if level == 3:
        for i in range(8):  # a fierce mouth
            a = TAU * (i + 0.5) / 8
            c, s = math.cos(a), math.sin(a)
            barrel += cone((0.37 * c, -0.57, 0.37 * s), (c, -0.55, s), 0.055, 0.17, bone='barrel')
        barrel += [p.turn(-math.pi / 2).move(0, -0.1, 0.33) for p in plate(0.26, 0.4, trim=IRON, bone='barrel')]
        barrel += [bore([(-0.61, 0.15), (-0.685, 0.15)], '#e8542f', steps=1, outline=0), bore([(-0.61, 0.095), (-0.702, 0.095)], WARN, steps=1, outline=0)]
    return {'Foot': foot, 'Turntable': turn, 'Barrel': raised(barrel)}


def cannon_sneezy(level):
    foot, turn = cannon_base(level, '#7d5aa8' if level == 2 else IRON)
    green, light, pepper, jar = '#5fa552', '#8ccb74', '#d9482f', '#f4d9b8'
    barrel = []
    for x in ((0,) if level == 2 else (0.17, -0.17)):
        w = 1.0 if level == 2 else 0.74
        barrel += [bore([(0.42, 0.07), (0.36, 0.17 * w), (0.24, 0.235 * w), (0.02, 0.22 * w), (-0.25, 0.14 * w), (-0.4, 0.14 * w)], green, x, steps=5), bore([(-0.36, 0.15 * w), (-0.46, 0.2 * w), (-0.6, 0.29 * w)], light, x, steps=3), bore([(-0.585, 0.23 * w), (-0.65, 0.23 * w)], '#f3ead0', x, steps=1, outline=0)]
        barrel += [blob((x + 0.13 * w * math.cos(a) * (i > 0), -0.664 - 0.01 * (i == 0), 0.13 * w * math.sin(a) * (i > 0)), (0.034 * w, 0.02, 0.034 * w), '#4a3a2a', 'barrel', seg=10, rows=6, outline=0) for i, a in enumerate([0] + [TAU * j / 6 for j in range(6)])]  # holes like a pepper pot
        barrel += [p for y, r in ((0.16, 0.236), (-0.3, 0.145)) for p in band(y, 0, r * w, 0.06, '#7d5aa8' if level == 2 else GOLD, 'barrel', x, 8 if level == 3 else 0, 1.08)]
        z = 0.2 * w
        top = [can(x, 0.1, z, z + 0.06, 0.1 * w + 0.02, 0.1 * w + 0.02, STEEL_DARK, 'barrel', seg=18), can(x, 0.1, z + 0.05, z + 0.2, 0.09 * w + 0.02, 0.1 * w + 0.02, pepper, 'barrel', seg=20, bevel=0.015), can(x, 0.1, z + 0.19, z + 0.3, 0.1 * w + 0.02, 0.095 * w + 0.02, jar, 'barrel', seg=20, bevel=0.015), can(x, 0.1, z + 0.29, z + 0.36, 0.105 * w + 0.025, 0.08 * w + 0.02, STEEL_LIGHT, 'barrel', seg=20, bevel=0.02)]
        barrel += top + [blob((x + 0.035 * i, 0.1 + 0.02 * (i % 2), z + 0.362), (0.01, 0.01, 0.006), IRON, 'barrel', seg=8, rows=6, outline=0) for i in (-1, 0, 1)]
    if level == 3:
        barrel += [box((0, 0.12, 0), (0.24, 0.3, 0.16), IRON, 'barrel', bevel=0.03), box((0, -0.18, 0), (0.3, 0.08, 0.1), IRON, 'barrel', bevel=0.02)]
        barrel += [tube([(0.17 * k, 0.12, 0.5, 0.024), (0.12 * k, 0.2, 0.56, 0.024), (0, 0.24, 0.55, 0.024)], GOLD, 'barrel', 10, steps=3) for k in (1, -1)]
        barrel += [p.move(0, 0.41, 0.02).turn(0, 0, 0) for p in [can(0, 0, 0, 0.05, 0.1, 0.1, STEEL, 'barrel', seg=22).turn(-math.pi / 2), can(0, 0, 0.04, 0.056, 0.08, 0.08, '#fdfdfb', 'barrel', seg=22, bevel=0.003, outline=0).turn(-math.pi / 2)]]
    return {'Foot': foot, 'Turntable': turn, 'Barrel': raised(barrel)}


# ---- the list ---------------------------------------------------------------------------------------------------------

H = 'helpers'
SPIN = {'bones': {'head': ('root', (0, 0, 0.7), (0, 0, 0.93))}, 'clips': [('spin', 60, lambda t: {'head': {'turn': (0, 0, TAU * t)}})]}
TOWER = {'bones': TOWER_BONES, 'clips': [('idle', 120, look_around('turn')), ('fire', 30, tower_fire)]}
CANNON = {'bones': CANNON_BONES, 'clips': [('idle', 120, look_around('turn')), ('fire', 24, cannon_fire)]}


def grown(name, path, title, build, **more):
    """Levels 2 and 3 of a helper in one direction."""
    return {f'{name}-{n}-{path}': thing(H, f'{name}-{n}-{path}', f'{title}, level {n}', lambda n=n: build(n), 0.009, gloss=0.4, **more) for n in (2, 3)}


MODELS = {
    'house-2': thing('buildings', 'house-2', 'Family house with steel plates', house_2, 0.013, gloss=0.2),
    'house-3': thing('buildings', 'house-3', 'Family house as a fortress', house_3, 0.013, gloss=0.25),
    'house-2-snow': thing('buildings', 'house-2-snow', 'Family house with steel plates in the snow', lambda: house_2(True), 0.013, gloss=0.2),
    'house-3-snow': thing('buildings', 'house-3-snow', 'Family house as a fortress in the snow', lambda: house_3(True), 0.013, gloss=0.25),
    'fence-steel': thing('fence', 'fence-steel', 'Armored wall, one panel', fence_steel, 0.009, gloss=0.35),
    'post-steel': thing('fence', 'post-steel', 'Armored post with a light', post_steel, 0.009, gloss=0.35),
    'gate-steel': thing('fence', 'gate-steel', 'Armored gate with two leaves', gate_steel, 0.009, gloss=0.35, **GATE),
    **grown('lamp', 'wide', 'Wide Light', lamp_wide),
    **grown('lamp', 'cozy', 'Cozy Light', lamp_cozy),
    **grown('sprinkler', 'splash', 'Big Splash', sprinkler_splash, **SPIN),
    **grown('sprinkler', 'ice', 'Ice Water', sprinkler_ice, **SPIN),
    **grown('tower', 'double', 'Double Arrows', tower_double, **TOWER),
    **grown('tower', 'giant', 'Giant Arrow', tower_giant, **TOWER),
    **grown('cannon', 'huge', 'Huge Smoke', cannon_huge, **CANNON),
    **grown('cannon', 'sneezy', 'Sneezy Smoke', cannon_sneezy, **CANNON),
}
