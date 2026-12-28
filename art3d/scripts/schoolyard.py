# Author: Vu Le Minh
"""A primary school in Japan: the three-storey building with its big crest, and the wall with green wire mesh around the yard.

Panels follow garden.py: 1.5 m apart, the origin in the middle of the foot, posts halfway between them.
"""
from armor import *  # noqa: F403
from kit import can, hoop

CREAM, CREAM_SIDE, CREAM_LIGHT, FOOT, FOOT_DARK = '#f3dfba', '#e3c79d', '#fbeed3', '#b3a496', '#978a7f'
GREEN, GREEN_DARK, GREEN_LIGHT, MESH = '#5f9a78', '#457a5c', '#85bb98', '#6fa987'
CREST, CREST_CREAM, CREST_INK = '#1f5a48', '#f6ecd2', '#26332e'
FRAME, PANE = '#7f8892', '#a5d4ea'


# ---- small things --------------------------------------------------------------------------------------------

def wire(a, b, r=0.004, color=MESH, bone='root'):
    """A straight wire with three sides."""
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    u = d.orthogonal().normalized()
    v = d.cross(u)
    ring = [u * (r * math.cos(TAU * i / 3)) + v * (r * math.sin(TAU * i / 3)) for i in range(3)]
    part = Part([tuple(p + q) for p in (a, b) for q in ring], [(i, (i + 1) % 3, 3 + (i + 1) % 3, 3 + i) for i in range(3)], color, bone, 0.0)
    part.open = part.bare = False
    return part


def mesh(x0, x1, z0, z1, pitch=0.09, y=0.0, r=0.004, color=MESH, bone='root'):
    """Chain link: wires in both diagonals between two rails."""
    parts, w, h = [], x1 - x0, z1 - z0
    n = math.ceil((w + h) / pitch)
    for i in range(1, n):
        s = i * pitch
        lo, hi = max(0, s - h), min(w, s)
        if hi - lo > 0.01:
            parts += [wire((x0 + lo, y, z0 + s - lo), (x0 + hi, y, z0 + s - hi), r, color, bone), wire((x1 - lo, y, z0 + s - lo), (x1 - hi, y, z0 + s - hi), r, color, bone)]
    return parts


def pole(x, y, z0, z1, r=0.018, color=GREEN, cap=True):
    parts = [can(x, y, z0, z1, r, r, color, bevel=0.004, seg=12)]
    return parts + ([blob((x, y, z1), (r * 1.35, r * 1.35, r), GREEN_LIGHT if color == GREEN else color, seg=12, rows=8, outline=0.7)] if cap else [])


def rail(x0, x1, z, r=0.014, color=GREEN, y=0.0, bone='root'):
    return tube([(x0, y, z, r), (x1, y, z, r)], color, bone, 10, steps=1, round_ends=False)


def crest(r):
    """The school crest, facing -Y: a green disc, a white flower and the sign for north. It is drawn anew, not copied from a school."""
    disc = lambda k, y0, y1, c, line_=0.0: can(0, 0, -y1, -y0, r * k, r * k, c, bevel=0.004, seg=56, outline=line_).turn(math.pi / 2)
    parts = [disc(1.0, -0.06, 0.0, '#c9b98f', 1.0), disc(0.94, -0.066, -0.03, CREST_CREAM), disc(0.87, -0.071, -0.03, CREST)]
    for i in range(5):  # five petals with a notch, as on many school crests in Japan
        a = math.pi / 2 + TAU * i / 5
        c, s = math.cos(a), math.sin(a)
        petal = [(0.2, 0.1), (0.42, 0.27), (0.62, 0.24), (0.81, 0.07), (0.74, 0.0), (0.81, -0.07), (0.62, -0.24), (0.42, -0.27), (0.2, -0.1)]
        pts = [((u * c + v * s) * r, (u * s - v * c) * r) for u, v in petal]
        parts.append(prism(pts, -0.082, -0.05, CREST_CREAM, bevel=0.004, outline=0))
        parts.append(tube([(0.42 * c * r, -0.083, 0.42 * s * r, 0.006 * r / 0.5), (0.66 * c * r, -0.083, 0.66 * s * r, 0.004 * r / 0.5)], CREST, seg=6, steps=1, outline=0))
    parts += [disc(0.44, -0.088, -0.05, CREST), disc(0.385, -0.094, -0.05, CREST_CREAM)]
    k = r * 0.36  # the sign, stroke by stroke
    y0, y1 = -0.106, -0.085
    stroke = lambda *pts: prism([(x * k, z * k) for x, z in pts], y0, y1, CREST_INK, bevel=0.002, outline=0)
    parts += [stroke((-0.27, -0.72), (-0.09, -0.72), (-0.09, 0.74), (-0.27, 0.74)), stroke((-0.76, 0.1), (-0.2, 0.1), (-0.2, 0.28), (-0.76, 0.28)), stroke((-0.84, -0.52), (-0.78, -0.68), (-0.16, -0.36), (-0.16, -0.17))]
    parts += [stroke((0.1, -0.56), (0.28, -0.56), (0.28, 0.74), (0.1, 0.74)), stroke((0.1, -0.72), (0.76, -0.72), (0.76, -0.53), (0.1, -0.53)), stroke((0.62, -0.6), (0.8, -0.6), (0.8, -0.3), (0.65, -0.3)), stroke((0.24, 0.0), (0.3, -0.08), (0.8, 0.26), (0.68, 0.42))]
    return parts


def clock(r):
    parts = [can(0, 0, 0, 0.05, r, r, '#8a5f43', bevel=0.01, seg=40).turn(math.pi / 2), can(0, 0, 0.03, 0.062, r * 0.86, r * 0.86, '#fffdf6', bevel=0.004, seg=40, outline=0).turn(math.pi / 2)]
    for i in range(12):
        a, big = TAU * i / 12, i % 3 == 0
        c, s = math.sin(a), math.cos(a)
        parts.append(beam((c * r * (0.62 if big else 0.7), -0.066, s * r * (0.62 if big else 0.7)), (c * r * 0.78, -0.066, s * r * 0.78), r * (0.07 if big else 0.04), 0.01, '#4a3d38', outline=0))
    for hour, long, w in ((10 / 12 + 1 / 72, 0.42, 0.095), (1 / 6, 0.62, 0.065)):  # ten past ten
        a = TAU * hour
        parts.append(beam((-0.1 * r * math.sin(a), -0.074, -0.1 * r * math.cos(a)), (long * r * math.sin(a), -0.074, long * r * math.cos(a)), w * r, 0.012, '#3a302d', outline=0))
    return parts + [blob((0, -0.078, 0), (r * 0.08, 0.01, r * 0.08), '#d5524a', seg=12, rows=6, outline=0)]


# ---- the building --------------------------------------------------------------------------------------------------

def school_window(w, h, panes=4, frame=FRAME):
    """A row of sliding windows with a row of small panes above."""
    parts = window(w, h, frame=frame, panes=panes, rows=1, glass=PANE, sill=False, line=0.03)
    return parts + [box((0, -0.018, h * 0.2), (w, 0.05, 0.024), frame, bevel=0.005, outline=0.5), box((0, -0.045, -h / 2 - 0.028), (w + 0.12, 0.11, 0.035), CREAM_LIGHT, bevel=0.007, outline=0.7)]


def schoolhouse():
    w, d, h = 4.1, 2.9, 3.62
    f, foot = -d / 2, 0.3
    side = lambda x, y, z: CREAM_SIDE if abs(x) > w / 2 - 0.01 else CREAM
    walls = [box((0, 0, foot / 2), (w + 0.1, d + 0.1, foot), FOOT), box((0, 0, (h + foot) / 2), (w, d, h - foot), side)]
    pillars = (-w / 2 + 0.11, -0.76, 0.76, w / 2 - 0.11)
    for x in pillars:
        for y, m in ((f, -1), (-f, 1)):
            walls += [box((x, y + 0.03 * m, (h + foot) / 2), (0.24, 0.14, h - foot), CREAM_LIGHT if m < 0 else CREAM), box((x, y + 0.045 * m, foot / 2), (0.3, 0.16, foot), FOOT_DARK)]
    for k in (1, -1):
        for y in (f + 0.09, -f - 0.09):
            walls.append(box((k * (w / 2 + 0.015), y, (h + foot) / 2), (0.08, 0.2, h - foot), CREAM_SIDE, outline=0.7))
        for z in (1.36, 2.46):
            walls.append(box((k * (w / 2 + 0.004), 0, z), (0.02, d - 0.36, 0.022), '#c9a97c', bevel=0.003, outline=0))
    floors, wins = (0.86, 1.93, 3.03), []
    bays = ((-1.36, 0.92), (0, 1.22), (1.36, 0.92))
    for i, z in enumerate(floors):
        for x, wide in bays:
            if x or i:
                wins += at(school_window(wide, 0.62), x, f - 0.01, z)
            wins += at(school_window(wide, 0.62), x, -f + 0.01, z, 180)
        for k in (1, -1):
            for y in (-0.62, 0.62):
                wins += at(school_window(0.52, 0.56, 2), k * (w / 2 + 0.01), y, z, 90 * k)
    top = [box((0, 0, h + 0.1), (w + 0.26, d + 0.26, 0.3), lambda x, y, z: CREAM_SIDE if abs(x) > w / 2 + 0.12 else CREAM_LIGHT, bevel=0.02), box((0, 0, h + 0.245), (w + 0.02, d + 0.02, 0.03), '#d9cdbd', bevel=0.004, outline=0), box((0, 0, h - 0.065), (w + 0.1, d + 0.1, 0.04), '#d9bd90', bevel=0.006, outline=0.4)]
    zt = h + 0.25
    gable = [box((0, f - 0.08, zt + 0.13), (1.12, 0.3, 0.62), CREAM_LIGHT, bevel=0.02), box((0, f - 0.08, zt + 0.46), (1.22, 0.38, 0.07), CREAM, bevel=0.015)] + at(clock(0.29), 0, f - 0.235, zt + 0.12)
    # wire mesh around the roof
    guard, high = [], 0.42
    x0, y0 = w / 2 - 0.02, d / 2 - 0.02
    runs = [((-x0, -y0), (-0.62, -y0), 0), ((0.62, -y0), (x0, -y0), 0), ((x0, -y0), (x0, y0), 90), ((-x0, y0), (x0, y0), 0), ((-x0, -y0), (-x0, y0), 90)]
    for (ax, ay), (bx, by), turn in runs:
        long = math.hypot(bx - ax, by - ay)
        own = mesh(-long / 2, long / 2, zt + 0.05, zt + high - 0.02, 0.1, r=0.0045) + [rail(-long / 2, long / 2, zt + z, 0.013) for z in (0.05, high)]
        n = max(1, round(long / 0.72))
        own += [p for i in range(n + 1) for p in pole(-long / 2 + long * i / n, 0, zt - 0.02, zt + high + 0.03, 0.017)]
        guard += at(own, (ax + bx) / 2, (ay + by) / 2, 0, turn)
    # the hut over the stairs
    hx, hy, hz = -0.95, 0.72, 0.86
    hut = [box((hx, hy, zt + hz / 2), (1.0, 0.86, hz), lambda x, y, z: CREAM_SIDE if x > hx + 0.49 else CREAM, bevel=0.012), box((hx, hy, zt + hz + 0.04), (1.2, 1.06, 0.1), '#aba39c', bevel=0.02), box((hx, hy, zt + hz + 0.095), (1.06, 0.92, 0.03), '#c3bbb2', bevel=0.008, outline=0)]
    hut += at([box((0, -0.01, 0.34), (0.32, 0.04, 0.64), '#a47a57', bevel=0.008), box((0, -0.035, 0.5), (0.17, 0.02, 0.18), PANE, bevel=0.004, outline=0.4), blob((0.11, -0.045, 0.33), (0.017, 0.017, 0.017), '#e8c25c', seg=10, rows=8, outline=0.4), box((0, -0.1, 0.72), (0.46, 0.22, 0.045), '#9d938a', bevel=0.01)], hx + 0.5, hy - 0.08, zt, 90)
    # the porch
    out = f - 0.62
    porch = [box((0, f - 0.36, 0.05), (1.62, 0.92, 0.1), FOOT, bevel=0.015), box((0, f - 0.3, 0.145), (1.42, 0.7, 0.1), '#c7baa9', bevel=0.015)]
    porch += [box((0.52 * k, out + 0.03, 0.68), (0.15, 0.15, 0.98), CREAM_LIGHT, bevel=0.014) for k in (1, -1)] + [box((0.52 * k, out + 0.03, 0.24), (0.2, 0.2, 0.1), FOOT_DARK, bevel=0.01) for k in (1, -1)]
    porch += [box((0, f - 0.33, 1.19), (1.26, 0.74, 0.11), CREAM, bevel=0.014), prism([(-0.64, 1.24), (0.64, 1.24), (0, 1.5)], out - 0.03, out + 0.05, CREAM, bevel=0.012)]
    for k in (1, -1):
        a = (0.8, out - 0.13, 1.19) if k > 0 else (-0.8, f + 0.0, 1.19)
        porch.append(slab(a, (0, (0.75 if k > 0 else -0.75), 0), (-0.8 * k, 0, 0.345), 0.06, '#a9774f', bevel=0.012))
        for i in range(1, 6):  # boards of the roof
            t = i / 6
            porch.append(tube([(k * 0.8 * (1 - t), out - 0.13, 1.255 + 0.345 * t, 0.006), (k * 0.8 * (1 - t), f, 1.255 + 0.345 * t, 0.006)], '#7f5537', seg=6, steps=1, outline=0))
    porch.append(tube([(0, out - 0.14, 1.605, 0.03), (0, f, 1.605, 0.03)], '#8a5d3d', seg=10, steps=1, outline=0.8))
    door = [box((0, f - 0.005, 0.68), (0.94, 0.06, 0.98), '#6b4731', bevel=0.012)]
    for k in (1, -1):
        door += [box((k * 0.225, f - 0.045, 0.67), (0.42, 0.035, 0.92), '#b27d4f', bevel=0.01, outline=0.6), box((k * 0.225, f - 0.066, 0.86), (0.28, 0.02, 0.4), PANE, bevel=0.005, outline=0.3), box((k * 0.225, f - 0.066, 0.42), (0.28, 0.016, 0.26), '#96653d', bevel=0.005, outline=0.3), blob((k * 0.05, f - 0.075, 0.62), (0.014, 0.016, 0.055), '#e8c25c', seg=10, rows=8, outline=0.4)]
    badge = at(crest(0.56), 0, f - 0.1, 2.48)
    return {'Walls': walls, 'Roof': top, 'Windows': wins, 'Clock': gable, 'Roof mesh': guard, 'Hut': hut, 'Porch': porch, 'Door': door, 'Crest': badge}


# ---- the wall around the yard ------------------------------------------------------------------------------------------

LOW = 0.3  # height of the wall


def low_wall(x0=-0.72, x1=0.72, wall_=CREAM):
    w, x = x1 - x0, (x0 + x1) / 2
    return [box((x, 0, 0.05), (w, 0.2, 0.1), FOOT, bevel=0.012), box((x, 0, 0.17), (w, 0.15, 0.2), wall_, bevel=0.008), box((x, 0, LOW - 0.01), (w, 0.21, 0.055), CREAM_LIGHT, bevel=0.014)]


def panel(level):
    wall_ = low_wall() + [box((0, 0, 0.165), (0.13, 0.185, 0.2), CREAM_LIGHT, bevel=0.01, outline=0.7)]
    top = 0.76
    if level < 2:
        net = mesh(-0.72, 0.72, LOW + 0.04, top, 0.088) + [rail(-0.74, 0.74, z) for z in (LOW + 0.045, top)] + pole(0, 0, LOW, top + 0.02, 0.0155, cap=False)
        out = {'Wall': wall_, 'Mesh': net}
        if level == 1:  # little flags of the sports day
            flags = [tube([(-0.72, -0.03, top + 0.0, 0.004), (0, -0.05, top - 0.07, 0.004), (0.72, -0.03, top + 0.0, 0.004)], '#f7f2e6', seg=6, steps=5, outline=0)]
            for i, c in enumerate(('#e5605a', '#f7c84a', '#5fa8dc', '#fdfaf0', '#7cbb6a', '#f08db0')):
                x = -0.6 + 0.24 * i
                z = top - 0.07 * (1 - (x / 0.72) ** 2)
                flags.append(prism([(x - 0.07, z), (x, z - 0.13), (x + 0.07, z)], -0.062, -0.05, c, bevel=0.004, outline=0.7))
            out['Flags'] = flags
        return out
    armor_ = [p for k in (1, -1) for p in at(plate(0.56, 0.24, trim=IRON, thick=0.04, cut=0.05), 0.36 * k, -0.075, 0.165)] + at(plate(1.3, 0.24, trim=IRON, thick=0.035, cut=0.05), 0, 0.075, 0.165, 180)
    net = mesh(-0.72, 0.72, LOW + 0.04, top, 0.088, color='#8fd6ea', r=0.005) + [rail(-0.74, 0.74, LOW + 0.045, 0.02, STEEL), rail(-0.74, 0.74, top, 0.026, STEEL), rail(-0.74, 0.74, (LOW + top) / 2, 0.016, STEEL)] + [p for x in (-0.36, 0.0, 0.36) for p in cone((x, 0, top), (0, 0, 1), 0.045, 0.14, STEEL_LIGHT, GOLD)]
    badge = at(shield(0.13, CREST, GOLD, CREST_CREAM), 0, -0.02, (LOW + top) / 2)
    return {'Wall': wall_, 'Armor': armor_, 'Mesh': net, 'Shield': badge}


def globe(z, r=0.075):
    """A round lamp on a pole."""
    return [can(0, 0, z - 0.03, z + 0.015, 0.03, 0.045, GREEN_DARK, seg=14, bevel=0.006), blob((0, 0, z + r + 0.005), (r, r, r), '#ffe9a0', seg=20, rows=14, outline=0), hoop((0, 0, z + r + 0.005), r * 1.01, 0.007, GREEN_DARK, seg=22, outline=0.6), can(0, 0, z + 2 * r - 0.012, z + 2 * r + 0.03, 0.05, 0.02, GREEN_DARK, seg=14, bevel=0.006)]


def fence_post(level, lamp=False):
    base = [box((0, 0, 0.055), (0.2, 0.24, 0.11), FOOT_DARK, bevel=0.012), box((0, 0, 0.18), (0.16, 0.19, 0.2), CREAM_LIGHT, bevel=0.01), box((0, 0, LOW), (0.2, 0.245, 0.07), CREAM_LIGHT, bevel=0.016)]
    if level == 2:
        return {'Foot': base, 'Pole': [can(0, 0, LOW, 0.82, 0.042, 0.036, STEEL, seg=16), can(0, 0, 0.54, 0.6, 0.052, 0.052, GOLD, seg=16, bevel=0.01), can(0, 0, 0.8, 0.87, 0.06, 0.05, IRON, seg=16)], 'Light': orb((0, 0, 0.95), 0.09)}
    out = {'Foot': base, 'Pole': pole(0, 0, LOW, 0.8, 0.024, cap=not lamp)}
    if lamp:
        out['Lamp'] = globe(0.82)
    return out


def pillar(level, name_plate=False):
    """The tall pillars on both sides of the gate."""
    parts = [box((0, 0, 0.075), (0.38, 0.38, 0.15), FOOT, bevel=0.016), box((0, 0, 0.5), (0.3, 0.3, 0.78), lambda x, y, z: CREAM_SIDE if abs(x) > 0.149 else CREAM, bevel=0.012), box((0, 0, 0.885), (0.35, 0.35, 0.05), CREAM_SIDE, bevel=0.012), box((0, 0, 0.945), (0.41, 0.41, 0.09), CREAM_LIGHT, bevel=0.018), box((0, 0, 1.01), (0.27, 0.27, 0.06), CREAM_LIGHT, bevel=0.018)]
    out = {'Pillar': parts}
    if name_plate:  # an empty sign: every school can write its own name on it
        out['Sign'] = [box((0, -0.155, 0.52), (0.15, 0.03, 0.46), '#8d8781', bevel=0.008), box((0, -0.171, 0.52), (0.115, 0.012, 0.42), '#a9a39c', bevel=0.012, outline=0.4)]
    else:
        out['Sign'] = at(crest(0.105), 0, -0.15, 0.62)
    if level == 1:
        out['Lamp'] = globe(1.05, 0.095)
    if level == 2:
        out['Armor'] = [p for t in (90, 180, 270) for p in at(at(plate(0.25, 0.6, trim=IRON, thick=0.035), 0, -0.15, 0.5), turn=t)] + [box((0, 0, 0.22), (0.35, 0.35, 0.07), STEEL, bevel=0.014), box((0, 0, 0.945), (0.45, 0.45, 0.06), GOLD, bevel=0.016), can(0, 0, 1.03, 1.1, 0.08, 0.065, IRON, seg=18)]
        out['Light'] = orb((0, 0, 1.2), 0.115)
    return out


def slide(t):
    return {'leafL': {'move': (1.28 * fade(t, 0, 0.8), 0, 0)}}


def school_gate(level):
    """A gate on wheels that slides to one side."""
    b, bar, light, dark = 'leafL', (GREEN, GREEN, STEEL)[level], (GREEN_LIGHT, GREEN_LIGHT, STEEL_LIGHT)[level], (GREEN_DARK, GREEN_DARK, IRON)[level]
    x, z0, z1 = 0.58, 0.1, 0.72
    parts = [box((0, 0, z), (2 * x, 0.05, t), bar, b, bevel=0.01) for z, t in ((z0, 0.05), (z1, 0.055))] + [box((k * x, 0, (z0 + z1) / 2), (0.055, 0.055, z1 - z0 + 0.05), bar, b, bevel=0.01) for k in (1, -1)]
    parts.append(box((0, 0, 0.42), (2 * x, 0.045, 0.13), light if level else bar, b, bevel=0.01))
    parts += [can(-x + 2 * x * i / 11, 0, z0, z1, 0.0125, 0.0125, bar if level < 2 else light, b, 0.003, 8) for i in range(1, 11)]
    parts += [beam((k * (x - 0.03), 0.05, 0.62), (k * (x - 0.03), 0.2, 0.09), 0.03, 0.03, dark, b, bevel=0.006) for k in (1, -1)] + [beam((-x, 0.2, 0.09), (x, 0.2, 0.09), 0.03, 0.03, dark, b, bevel=0.006)]
    for k in (1, -1):
        for y in (0, 0.2):
            parts += [can(0, 0, -0.016, 0.016, 0.042, 0.042, '#4d5753', b, 0.005, 16).turn(0, math.pi / 2).turn(0, 0, math.pi / 2).move(k * 0.42, y, 0.05), blob((k * 0.42, y - 0.018, 0.05), (0.014, 0.008, 0.014), '#c9cfca', b, seg=8, rows=6, outline=0)]
    for q in (p for p in parts if p.bone == b):
        q.bone = b
    out = {'Rails': [box((0.35, y, 0.008), (2.05, 0.022, 0.016), '#a9aba8', bevel=0.004, outline=0.6) for y in (0, 0.2)], 'Leaf': parts}
    if level:
        out['Crest'] = [p for p in at(crest(0.135 if level == 1 else 0.15), 0, -0.03, 0.42)]
        for p in out['Crest']:
            p.bone = b
    if level == 2:
        out['Leaf'] += [p for i in range(4) for p in cone((-0.42 + 0.28 * i, 0, z1 + 0.01), (0, 0, 1), 0.045, 0.14, STEEL_LIGHT, GOLD, b)] + [rivet((k * q, -0.03, 0.42), 0.017, GOLD, b) for k in (1, -1) for q in (0.3, 0.48)]
    return out


def fence_thing(name, title, build, **more):
    return thing('fence', name, title, build, **more)


GATE = {'bones': {'leafL': ('root', (0, 0, 0.1), (0, 0, 0.5))}, 'clips': [('open', 40, slide)]}
WORDS = ('', ' with flags', ' with steel plates')
LAMPS = ('', ', with a lamp', ', with a light')
MODELS = {'schoolhouse': thing('buildings', 'schoolhouse', 'Primary school with a big crest', schoolhouse, 0.013)}
for i in range(3):
    s = f'-{i + 1}' if i else ''
    MODELS[f'school-fence{s}'] = fence_thing(f'school-fence{s}', f'School wall with wire mesh{WORDS[i]}', lambda i=i: panel(i))
    MODELS[f'school-post{s}'] = fence_thing(f'school-post{s}', f'Post of the school wall{LAMPS[i]}', lambda i=i: fence_post(i, i == 1))
    MODELS[f'school-pillar{s}'] = fence_thing(f'school-pillar{s}', f'Pillar of the school gate with a sign{LAMPS[i]}', lambda i=i: pillar(i, True))
    MODELS[f'school-pillar-crest{s}'] = fence_thing(f'school-pillar-crest{s}', f'Pillar of the school gate with the crest{LAMPS[i]}', lambda i=i: pillar(i))
    MODELS[f'school-gate{s}'] = fence_thing(f'school-gate{s}', f'Sliding school gate{WORDS[i] if i != 1 else " with the crest"}', lambda i=i: school_gate(i), **GATE)
