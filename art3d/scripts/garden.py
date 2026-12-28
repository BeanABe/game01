# Author: Vu Le Minh
"""Fences and gates, the helpers that guard the yard, and its decorations.

A fence panel is 1.5 m long, runs along X and stands between two posts. The origin of a panel or gate
is the middle of its foot, so panels go 1.5 m apart and posts go halfway between them.
"""
import random

from carpentry import *  # noqa: F403
from carpentry import _rings
from buildings import star_sign
from kit import can, hoop, loft

WOOD, WOOD_LIGHT, WOOD_LINE = '#b27a48', '#cf9a62', '#8a5a35'
PANEL = 1.5


# ---- fence, first level: wood ------------------------------------------------------------------

def pickets(width, n, h=0.6, arch=0.0, y=-0.045, x0=0.0, bone='root'):
    parts = []
    for i in range(n):
        x = x0 + width * ((i + 0.5) / n - 0.5)
        top = h + arch * (1 - ((x) / 0.75) ** 2) + (0.025 if i % 2 else 0)
        w = width / n * 0.36
        parts.append(prism([(x - w, 0.03), (x + w, 0.03), (x + w, top - w), (x, top + w * 0.5), (x - w, top - w)], y - 0.02, y + 0.02, WOOD_LIGHT if i % 3 else '#c58f58', bone, bevel=0.01))
        parts.append(blob((x, y - 0.021, 0.17), (0.011, 0.005, 0.011), WOOD_LINE, bone, seg=8, rows=6, outline=0))
    return parts


def fence_wood():
    return {'Rails': [beam((-0.72, 0, z), (0.72, 0, z), 0.045, 0.07, WOOD) for z in (0.17, 0.42)], 'Pickets': pickets(1.36, 6)}


def snow_strip(a, b, w=0.05, h=0.05, bone='root'):
    """Snow along the top of a rail or a wall."""
    a, b = Vector(a), Vector(b)
    pts = [(*(a + (b - a) * t), w * (1 + 0.18 * math.sin(9 * t + a.x))) for t in (0, 0.2, 0.4, 0.6, 0.8, 1)]
    return tube(pts, SNOW, bone, seg=12, flat=h / w, side=(0, 1, 0), steps=3, outline=0.7)


def post_wood(snow=False):
    out = {'Post': [box((0, 0, 0.34), (0.13, 0.13, 0.68), WOOD), block(0, 0, 0.67, 0.76, (0.18, 0.18), (0.05, 0.05), WOOD_LIGHT)]}
    if snow:
        out['Snow'] = [heap(0, 0, 0.1, 0.1, 0.08, z=0.7)]
    return out


def fence_wood_snow():
    out = fence_wood()
    out['Snow'] = [heap(-0.68 + 1.36 * (i + 0.5) / 6, -0.045, 0.088, 0.05, 0.065, z=0.585 + (0.025 if i % 2 else 0)) for i in range(6)] + [heap(-0.3, -0.12, 0.5, 0.12, 0.09), heap(0.45, -0.1, 0.28, 0.1, 0.07)]
    return out


def gate_bones(width=0.68):
    return {'leafL': ('root', (width, 0, 0), (width, 0, 0.4)), 'leafR': ('root', (-width, 0, 0), (-width, 0, 0.4))}


def gate_open(t):
    k = fade(t, 0, 0.6) * 1.5
    return {'leafL': {'turn': (0, 0, -k)}, 'leafR': {'turn': (0, 0, k)}}


def gate_wood():
    parts = []
    for k, bone in ((1, 'leafL'), (-1, 'leafR')):
        parts += [p for p in pickets(0.66, 4, 0.52, 0.16, x0=0.34 * k, bone=bone)]
        parts += [beam((0.03 * k, 0, z), (0.67 * k, 0, z), 0.04, 0.065, WOOD, bone) for z in (0.17, 0.42)] + [beam((0.06 * k, 0, 0.2), (0.62 * k, 0, 0.4), 0.03, 0.05, WOOD, bone)]
        parts += [box((0.63 * k, -0.075, z), (0.12, 0.012, 0.035), '#4e4a49', bone, bevel=0.004, outline=0.4) for z in (0.17, 0.42)]
        parts.append(blob((0.07 * k, -0.085, 0.36), (0.022, 0.022, 0.022), '#f0bd49', bone, seg=12, rows=8, outline=0.6))
    return {'Leaves': parts}


# ---- fence, second level: stone ------------------------------------------------------------------

def cobbles(w, h, y, turn=0, seed=0, z0=0.0):
    """Round stones that show in a wall."""
    parts, tones = [], ('#a59c90', '#8f877d', '#b5ada2')
    rows = max(1, round(h / 0.15))
    for r in range(rows):
        n = max(1, round(w / 0.24))
        for i in range(n):
            x = w * ((i + 0.5 + 0.25 * (r % 2) - 0.12) / n - 0.5)
            s = 0.085 + 0.02 * math.sin(i * 2.7 + r * 1.9 + seed)
            if abs(x) + s < w / 2:
                parts.append(blob((x, y, z0 + h * (r + 0.5) / rows), (s, 0.012, 0.052 + 0.008 * math.sin(i + r + seed)), tones[(i * 2 + r + seed) % 3], p=2.5, seg=12, rows=8, outline=0.35))
    return at(parts, turn=turn)


def fence_stone(snow=False):
    out = {'Wall': [box((0, 0, 0.26), (1.42, 0.17, 0.52), '#cbc2b5')] + cobbles(1.36, 0.46, -0.085, z0=0.02) + cobbles(1.36, 0.46, -0.085, 180, 1, z0=0.02), 'Top': [box((0, 0, 0.555), (1.42, 0.24, 0.085), WOOD_LIGHT)] + [grain([(-0.68, y, 0.599), (0.68, y, 0.599)], WOOD, 0.004) for y in (-0.04, 0.05)]}
    if snow:
        out['Snow'] = [snow_strip((-0.66, 0, 0.6), (0.66, 0, 0.6), 0.115, 0.055), heap(-0.35, -0.15, 0.36, 0.13, 0.1), heap(0.4, -0.14, 0.26, 0.11, 0.07)]
    return out


def lantern_top(z):
    dark = '#4c4644'
    return [box((0, 0, z + 0.02), (0.17, 0.17, 0.04), dark), block(0, 0, z + 0.04, z + 0.2, (0.11, 0.11), (0.14, 0.14), '#ffe08a', outline=0.6), *[beam((0.06 * a, 0.06 * b, z + 0.03), (0.077 * a, 0.077 * b, z + 0.21), 0.018, 0.018, dark, bevel=0.004, outline=0.4) for a in (1, -1) for b in (1, -1)],
            block(0, 0, z + 0.2, z + 0.3, (0.25, 0.25), (0.05, 0.05), dark), blob((0, 0, z + 0.315), (0.024, 0.024, 0.024), dark, seg=10, rows=8)]


def post_stone(snow=False, lantern=False):
    out = {'Post': [box((0, 0, 0.34), (0.25, 0.25, 0.68), '#d6cec2')] + [p for t in (0, 90, 180, 270) for p in cobbles(0.25, 0.6, -0.127, t, t // 90, z0=0.03)], 'Cap': [box((0, 0, 0.7), (0.33, 0.33, 0.07), WOOD_LIGHT), block(0, 0, 0.73, 0.79, (0.27, 0.27), (0.13, 0.13), '#dcae78')]}
    if lantern:
        out['Lantern'] = lantern_top(0.785)
    if snow:
        out['Snow'] = [heap(0, 0, 0.13, 0.13, 0.09, z=1.04)] if lantern else [heap(0, 0, 0.18, 0.18, 0.12, z=0.735)]
    return out


def gate_blue():
    parts, blue, dark = [], '#4a7fb5', '#32587f'
    for k, bone in ((1, 'leafL'), (-1, 'leafR')):
        for i in range(4):
            x = k * (0.09 + 0.16 * i)
            top = 0.5 + 0.17 * (1 - (x / 0.75) ** 2)
            parts.append(box((x, 0, (top + 0.04) / 2), (0.15, 0.05, top - 0.04), blue if i % 2 else '#5389bf', bone, bevel=0.012))
        parts += [box((0.33 * k, s * 0.032, z), (0.62, 0.02, 0.05), dark, bone, bevel=0.005, outline=0.5) for z in (0.14, 0.44) for s in (1, -1)]
        parts.append(blob((0.06 * k, -0.05, 0.33), (0.025, 0.025, 0.025), '#f0bd49', bone, seg=12, rows=8, outline=0.6))
    return {'Leaves': parts}


def flower_box(snow=False):
    parts = [box((0, 0, 0.09), (0.62, 0.2, 0.17), WOOD), box((0, -0.1, 0.14), (0.66, 0.03, 0.05), WOOD_LIGHT), box((0, 0, 0.175), (0.56, 0.15, 0.02), '#5b4032', bevel=0.004, outline=0)]
    flowers = []
    for i, c in enumerate(('#ef5a5a', '#ffd34a', '#f58fb4', '#fffaf2', '#ef5a5a', '#ffd34a', '#f58fb4')):
        x, y, z = -0.24 + 0.08 * i, 0.035 * (-1) ** i, 0.31 + 0.03 * math.sin(i * 2)
        flowers += ball((x, y, 0.21), (0.062, 0.062, 0.055), '#5f9e45' if i % 2 else '#77b255', snow, seed=i, seg=12, rows=8, outline=0.7)
        flowers += [tube([(x, y, 0.2, 0.007), (x, y - 0.01, z, 0.007)], '#5f9e45', seg=6, steps=1, outline=0)] + [blob((x + 0.026 * math.cos(a), y - 0.02, z + 0.026 * math.sin(a)), (0.02, 0.012, 0.02), c, seg=10, rows=6, outline=0.45) for a in (2 * math.pi * j / 5 + 0.3 for j in range(5))]
        flowers.append(blob((x, y - 0.03, z), (0.014, 0.01, 0.014), '#e79a2c' if c != '#ffd34a' else '#b86a24', seg=8, rows=6, outline=0))
    return {'Box': parts, 'Flowers': flowers}


def mailbox(snow=False):
    red = '#e14b45'
    body = [prism([(-0.13, 0.62), (0.13, 0.62), *[(0.13 * math.cos(a), 0.75 + 0.13 * math.sin(a)) for a in (math.pi * i / 10 for i in range(11))]], -0.2, 0.2, red, bevel=0.012), box((0, 0, 0.61), (0.29, 0.43, 0.03), '#b93430')]
    face = [prism([(-0.105, 0.645), (0.105, 0.645), *[(0.105 * math.cos(a), 0.75 + 0.105 * math.sin(a)) for a in (math.pi * i / 10 for i in range(11))]], -0.215, -0.2, '#eef1f4', bevel=0.006, outline=0.5), box((0, -0.222, 0.8), (0.12, 0.012, 0.022), '#4e4a49', bevel=0.003, outline=0), box((0, -0.225, 0.7), (0.05, 0.02, 0.03), '#8e979f', bevel=0.005, outline=0.4)]
    flag = [beam((0.145, 0.05, 0.7), (0.145, 0.05, 0.98), 0.018, 0.018, '#f3f3f3', outline=0.7), box((0.145, 0.0, 0.95), (0.016, 0.13, 0.08), '#ffce45', bevel=0.005, outline=0.7)]
    out = {'Post': [box((0, 0, 0.3), (0.09, 0.09, 0.6), WOOD)], 'Box': body + face, 'Flag': flag}
    if snow:
        out['Snow'] = [blob((0, 0, 0.84), (0.115, 0.2, 0.075), SNOW, p=2.6, outline=0.8), heap(0, 0, 0.2, 0.17, 0.09)]
    return out


def bush(snow=False):
    parts = []
    for i, (x, y, z, r, c) in enumerate(((-0.24, 0, 0.17, 0.2, '#5f9e45'), (0.24, 0.02, 0.17, 0.2, '#5f9e45'), (0, 0.1, 0.3, 0.24, '#6cab4f'), (0, -0.13, 0.17, 0.2, '#79b958'))):
        parts += ball((x, y, z), (r, r, r * 0.92), c, snow, 0.2, i, seg=20, rows=12)
    if not snow:
        parts += [blob((x, y, z), (0.028, 0.028, 0.028), '#f58fb4', seg=10, rows=8, outline=0.5) for x, y, z in ((-0.3, -0.16, 0.24), (0.08, -0.31, 0.24), (0.3, -0.14, 0.27), (-0.08, -0.13, 0.45))]
    return {'Bush': parts}


# ---- helpers --------------------------------------------------------------------------------------

def lamp():
    green, copper, dark = '#6d9460', '#a9714a', '#4d6d45'
    foot = [block(0, 0, 0, 0.14, (0.44, 0.44), (0.34, 0.34), '#bdb1a2', bevel=0.03), block(0, 0, 0.13, 0.46, (0.25, 0.25), (0.18, 0.18), green), box((0, 0, 0.46), (0.22, 0.22, 0.04), dark), box((0, 0, 0.75), (0.1, 0.1, 0.6), WOOD)]
    foot += [grain([(0.02, -0.052, 0.5), (0.015, -0.052, 0.8)], WOOD_LINE), grain([(-0.02, -0.052, 0.72), (-0.02, -0.052, 1.0)], WOOD_LINE)]
    top = [block(0, 0, 1.03, 1.12, (0.14, 0.14), (0.28, 0.28), dark), box((0, 0, 1.135), (0.33, 0.33, 0.045), green)]
    glass = [block(0, 0, 1.155, 1.48, (0.25, 0.25), (0.35, 0.35), '#ffe08a', outline=0), blob((0, 0, 1.31), (0.06, 0.2, 0.11), '#fff7cf', seg=14, rows=10, outline=0), blob((0, 0, 1.31), (0.2, 0.06, 0.11), '#fff7cf', seg=14, rows=10, outline=0)]
    top += [beam((0.125 * a, 0.125 * b, 1.15), (0.175 * a, 0.175 * b, 1.49), 0.032, 0.032, green, bevel=0.006) for a in (1, -1) for b in (1, -1)]
    top += [box((0, 0, 1.5), (0.46, 0.46, 0.05), green), block(0, 0, 1.525, 1.62, (0.38, 0.38), (0.24, 0.24), copper), block(0, 0, 1.61, 1.69, (0.24, 0.24), (0.1, 0.1), '#b97f56'), can(0, 0, 1.68, 1.715, 0.045, 0.04, dark, seg=14, bevel=0.008), blob((0, 0, 1.75), (0.05, 0.05, 0.05), copper, seg=16, rows=10)]
    return {'Post': foot, 'Lantern': top, 'Light': glass}


def sprinkler():
    blue, sky, orange, green, steel = '#3f8fcb', '#5fabe0', '#ee9a3a', '#5f9a54', '#a7b0b8'
    legs = []
    for i in range(3):
        a = 2 * math.pi * i / 3 - math.pi / 2
        c, s = math.cos(a), math.sin(a)
        legs += [tube([(0.09 * c, 0.09 * s, 0.4, 0.036), (0.33 * c, 0.33 * s, 0.07, 0.036)], steel, seg=14, steps=1), can(0.345 * c, 0.345 * s, 0, 0.1, 0.075, 0.055, green, seg=16, bevel=0.015), tube([(0.1 * c, 0.1 * s, 0.4, 0.056), (0.17 * c, 0.17 * s, 0.3, 0.05)], green, seg=14, steps=1)]
        b = a + 2 * math.pi / 3
        legs.append(tube([(0.25 * c, 0.25 * s, 0.18, 0.017), (0.25 * math.cos(b), 0.25 * math.sin(b), 0.18, 0.017)], steel, seg=8, steps=1))
    body = [can(0, 0, 0.36, 0.44, 0.17, 0.16, green, seg=26, bevel=0.02), can(0, 0, 0.43, 0.62, 0.1, 0.1, blue, seg=24), can(0, 0, 0.6, 0.65, 0.115, 0.115, sky, seg=24), can(0, 0, 0.64, 0.7, 0.062, 0.062, orange, seg=18)]
    gauge = [can(0, 0, 0, 0.05, 0.095, 0.095, steel, seg=26).turn(math.pi / 2).move(0, -0.13, 0.5), can(0, 0, 0, 0.012, 0.076, 0.076, '#fdfdfb', seg=26, bevel=0.003, outline=0).turn(math.pi / 2).move(0, -0.176, 0.5), beam((-0.012, -0.192, 0.488), (0.035, -0.192, 0.54), 0.011, 0.008, '#d9483f', outline=0), blob((0, -0.19, 0.5), (0.014, 0.008, 0.014), '#4e4a49', seg=10, rows=6, outline=0)]
    gauge += [blob((0.058 * math.cos(a), -0.189, 0.5 + 0.058 * math.sin(a)), (0.007, 0.004, 0.007), '#4e4a49', seg=6, rows=6, outline=0) for a in (-0.6, 0.2, 1.05, 1.57, 2.1, 2.95, 3.75)]
    head = [can(0, 0, 0.69, 0.75, 0.085, 0.085, blue, 'head', seg=22), can(0, 0, 0.74, 0.88, 0.1, 0.095, orange, 'head', seg=22, bevel=0.02), can(0, 0, 0.87, 0.93, 0.06, 0.06, blue, 'head', seg=18)]
    for i in range(4):
        a = math.pi / 2 * i + math.pi / 4
        c, s = math.cos(a), math.sin(a)
        f = lambda r, w: (r * c, r * s, 0.81, w)
        head += [tube([f(0.07, 0.036), f(0.24, 0.036)], sky, 'head', 14, steps=1, round_ends=False), tube([f(0.22, 0.052), f(0.32, 0.055)], orange, 'head', 16, steps=1, round_ends=False), tube([f(0.31, 0.034), f(0.329, 0.034)], '#7c3f17', 'head', 12, steps=1, round_ends=False, outline=0)]
    return {'Legs': legs, 'Body': body, 'Gauge': gauge, 'Head': head}


def tower():
    wood, light, line, iron = '#a87040', '#c78f58', '#7d5030', '#7f8894'
    top = 0.92
    stand = []
    for a in (1, -1):
        for b in (1, -1):
            stand += [beam((0.36 * a, 0.36 * b, 0), (0.27 * a, 0.27 * b, top - 0.05), 0.12, 0.12, wood, bevel=0.025), blob((0.3 * a, 0.3 * b, top + 0.065), (0.025, 0.025, 0.012), iron, seg=10, rows=6, outline=0.4)]
        stand += [beam((0.34 * a, -0.3, 0.3), (0.34 * a, 0.3, 0.3), 0.045, 0.06, wood), beam((-0.3, 0.33 * a, 0.36), (0.3, 0.33 * a, 0.36), 0.045, 0.06, wood)]
    stand += [box((-0.315 + 0.21 * i, 0, top + 0.015), (0.205, 0.84, 0.09), light if i % 2 else '#bd8650') for i in range(4)] + [grain([(-0.3 + 0.21 * i, -0.3, top + 0.062), (-0.3 + 0.21 * i, 0.1, top + 0.062)], line, 0.004) for i in range(4)]
    ladder = [beam((x, -0.62, 0), (x, -0.42, top + 0.06), 0.05, 0.05, light) for x in (-0.13, 0.13)] + [beam((-0.13, -0.62 + 0.2 * t, (top + 0.06) * t), (0.13, -0.62 + 0.2 * t, (top + 0.06) * t), 0.035, 0.035, light) for t in (0.15, 0.32, 0.49, 0.66, 0.83)]
    z = top + 0.06
    turn = [can(0, 0, z, z + 0.07, 0.21, 0.19, iron, 'turn', seg=28), *[box((0.075 * k, 0.02, z + 0.18), (0.055, 0.2, 0.26), wood, 'turn') for k in (1, -1)], tube([(-0.12, 0.02, z + 0.25, 0.03), (0.12, 0.02, z + 0.25, 0.03)], iron, 'turn', 14, steps=1, round_ends=False)]
    h = z + 0.27
    aim = [box((0, 0.05, h), (0.09, 0.88, 0.1), light, 'aim', bevel=0.015), box((0, -0.33, h), (0.2, 0.13, 0.15), iron, 'aim', bevel=0.02)]
    aim += [tube([(0, -0.36, h, 0.036), (0.2 * k, -0.35, h + 0.015, 0.034), (0.4 * k, -0.2, h + 0.03, 0.026), (0.5 * k, -0.04, h + 0.06, 0.02)], wood, 'aim', 12) for k in (1, -1)] + [blob((0.5 * k, -0.04, h + 0.06), (0.032, 0.032, 0.036), line, 'aim', seg=10, rows=8) for k in (1, -1)]
    aim += [box((0, 0.44, h + 0.03), (0.11, 0.07, 0.17), wood, 'aim', bevel=0.012)]
    string = [tube([(0.5, -0.04, h + 0.065, 0.007), (0.02, 0.33, h + 0.075, 0.007), (-0.02, 0.33, h + 0.075, 0.007), (-0.5, -0.04, h + 0.065, 0.007)], '#f3e6cb', lambda x, y, z: {'string': fade(-abs(x), -0.45, -0.05), 'aim': 1 - fade(-abs(x), -0.45, -0.05)}, 6, steps=0, side=(0, 0, 1), outline=0.4)]
    a = h + 0.078
    arrow = [tube([(0, 0.34, a, 0.016), (0, -0.56, a, 0.016)], wood, 'arrow', 10, steps=1), tube([(0, -0.54, a, 0.025), (0, -0.6, a, 0.05), (0, -0.7, a, 0.1), (0, -0.735, a, 0.108)], '#ee6a45', 'arrow', 22, steps=2, round_ends=False), tube([(0, -0.735, a, 0.082), (0, -0.745, a, 0.082)], '#a63c25', 'arrow', 20, steps=1, round_ends=False, outline=0)]
    arrow += [slab((0, 0.18, a), (0, 0.17, 0), (0.07 * c, 0, 0.07 * s), 0.012, '#fff4df', 'arrow', bevel=0.004, outline=0.6) for c, s in ((1, 0.5), (-1, 0.5), (0, 1.0))]
    return {'Stand': stand, 'Ladder': ladder, 'Turntable': turn, 'Crossbow': aim, 'String': string, 'Arrow': arrow}


TOWER_BONES = {'turn': ('root', (0, 0, 0.98), (0, 0, 1.2)), 'aim': ('turn', (0, 0.02, 1.23), (0, 0.02, 1.43)), 'string': ('aim', (0, 0.33, 1.31), (0, 0.33, 1.41)), 'arrow': ('aim', (0, 0.33, 1.33), (0, 0.33, 1.43))}


def tower_fire(t):
    go = min(1, t / 0.12)
    back = fade(t, 0.55, 0.95)
    gone = 1.0 if t < 0.12 else 0.001 if t < 0.5 else fade(t, 0.5, 0.6) or 0.001
    slide = go * (1 - back)
    return {'aim': {'turn': (0.1 * math.sin(math.pi * min(1, t / 0.4)), 0, 0)}, 'string': {'move': (0, -0.37 * slide, 0)}, 'arrow': {'move': (0, -0.6 * go if t < 0.5 else -0.37 * (1 - back), 0), 'size': (gone,) * 3}}


def look_around(bone, wide=0.35):
    return lambda t: {bone: {'turn': (0, 0, wide * math.sin(2 * math.pi * t))}}


def cannon():
    blue, light, gold, wood, stone = '#4f86bd', '#6d9fd2', '#f0b840', '#a56c3f', '#bdb0a0'
    foot = [can(0, 0, 0, 0.2, 0.44, 0.4, stone, seg=30, bevel=0.03)]
    for i in range(12):
        a = 2 * math.pi * (i + 0.5) / 12
        foot.append(beam((0.438 * math.cos(a), 0.438 * math.sin(a), 0.02), (0.405 * math.cos(a), 0.405 * math.sin(a), 0.185), 0.012, 0.012, '#8c8071', bevel=0.003, outline=0))
    for i in range(6):
        a = 2 * math.pi * i / 6 + math.pi / 6
        foot += at([block(0, 0, 0, 0.27, (0.16, 0.13), (0.14, 0.1), wood, bevel=0.02).turn(0.0).move(0, -0.45, 0)], turn=math.degrees(a) + 90)
    turn = [can(0, 0, 0.19, 0.31, 0.37, 0.35, '#8b939d', 'turn', seg=34, bevel=0.025)]
    for k in (1, -1):
        cheek = [(-0.19, 0.3), (0.19, 0.3), (0.13, 0.56), (0.07, 0.68), (-0.07, 0.68), (-0.13, 0.56)]
        turn += [prism(cheek, -0.045, 0.045, wood, 'turn', bevel=0.02).turn(0, 0, math.pi / 2).move(0.27 * k, 0.03, 0), can(0, 0, 0, 0.05, 0.055, 0.05, '#8b939d', 'turn', seg=18).turn(0, math.pi / 2 * k).move(0.31 * k, 0.03, 0.56)]
    # the barrel lies along Y and is then raised
    b = lambda pts, c, **m: tube([(0, y, 0, r) for y, r in pts], c, 'barrel', 28, side=(1, 0, 0), **m)
    barrel = [b([(0.42, 0.06), (0.37, 0.16), (0.27, 0.225), (0.1, 0.235), (-0.15, 0.2), (-0.42, 0.175)], blue, steps=5, round_ends=False), b([(-0.4, 0.2), (-0.44, 0.235), (-0.53, 0.235)], light, steps=2, round_ends=False), b([(-0.5, 0.165), (-0.556, 0.165)], '#2c3a50', steps=1, round_ends=False, outline=0),
              b([(0.16, 0.253), (0.24, 0.253)], gold, steps=1, round_ends=False), b([(-0.17, 0.222), (-0.25, 0.216)], gold, steps=1, round_ends=False), blob((0, 0.42, 0), (0.09, 0.07, 0.09), light, 'barrel', seg=18, rows=10)]
    for y, r in ((0.2, 0.255), (-0.21, 0.221)):
        barrel += [blob((r * math.cos(a), y, r * math.sin(a)), (0.022, 0.022, 0.022), '#ffdf87', 'barrel', seg=8, rows=6, outline=0.4) for a in (2 * math.pi * (i + 0.5) / 10 for i in range(10))]
    barrel += [tube([(0, 0.3, 0.2, 0.02), (0, 0.33, 0.28, 0.018), (0.02, 0.38, 0.33, 0.016)], '#c9ab7a', 'barrel', 10), blob((0.025, 0.4, 0.36), (0.042, 0.042, 0.042), '#ffd766', 'barrel', seg=14, rows=10)]
    for p in barrel:
        p.turn(-0.42).move(0, 0.03, 0.58)
    return {'Foot': foot, 'Turntable': turn, 'Barrel': barrel}


CANNON_BONES = {'turn': ('root', (0, 0, 0.2), (0, 0, 0.4)), 'barrel': ('turn', (0, 0.03, 0.58), (0, 0.03, 0.88))}


def cannon_fire(t):
    kick = fade(t, 0, 0.12) * (1 - fade(t, 0.2, 0.8))
    puff = math.sin(math.pi * min(1, t / 0.3))
    return {'barrel': {'move': (0, 0.13 * kick, -0.05 * kick), 'turn': (-0.12 * kick, 0, 0), 'size': (1 + 0.1 * puff, 1 + 0.1 * puff, 1 - 0.08 * puff)}}


# ---- decorations -----------------------------------------------------------------------------------

def rock(x, y, r, h, i, snow=False):
    tone = (STONE, STONE_DARK, STONE_LIGHT, '#979ca2')[i % 4]
    parts = ball((x, y, h * 0.35), (r, r * (0.8 + 0.1 * math.sin(i)), h), tone, snow, 0.15, i, p=2.7, seg=16, rows=10)
    turn = math.atan2(y, x) + math.pi / 2
    for p in parts:
        p.turn(0, 0, turn, about=(x, y, 0)).bend(lambda a, b, c: (a, b, max(c, 0)))
    return parts


def koi(bone, x, y, turn, spots):
    """A carp just under the surface; its tail wags by itself."""
    def skin(px, py, pz):
        return spots if math.sin(px * 40 + 1.2) + math.cos(py * 23 + 0.5) > 0.55 else '#fffaf4'
    tail = lambda px, py, pz: {bone: 1 - fade(py, 0.02, 0.16), f'{bone}Tail': fade(py, 0.02, 0.16)}
    parts = [tube([(0, -0.17, 0.0, 0.028), (0, -0.1, 0, 0.056), (0, 0.0, 0, 0.06), (0, 0.12, 0, 0.034), (0, 0.19, 0, 0.016)], skin, tail, 16, 0.62, steps=8, outline=0.6)]
    parts += [tube([(0, 0.18, 0, 0.014), (0.03 * k, 0.24, 0, 0.026), (0.055 * k, 0.3, 0, 0.004)], '#fff3e6', tail, 8, 0.3, outline=0.5) for k in (1, -1)]
    parts += [tube([(0.04 * k, -0.07, 0, 0.012), (0.085 * k, -0.045, 0, 0.022), (0.11 * k, -0.015, 0, 0.004)], '#fff3e6', bone, 8, 0.3, outline=0.5) for k in (1, -1)]
    parts += [blob((0.035 * k, -0.15, 0.02), (0.008, 0.008, 0.008), '#2d2624', bone, seg=6, rows=6, outline=0) for k in (1, -1)]
    return [p.turn(0, 0, turn).move(x, y, 0.1) for p in parts]


KOI = (('koi1', -0.3, 0.02, 1.9, '#f0713c'), ('koi2', 0.26, -0.22, -1.2, '#ee5f3a'))


def pond_bones():
    out = {}
    for name, x, y, a, _ in KOI:
        out[name] = ('root', (x, y, 0.1), (x, y, 0.2))
        tail = (x - math.sin(a) * 0.08, y + math.cos(a) * 0.08)
        out[f'{name}Tail'] = (name, (*tail, 0.1), (*tail, 0.2))
    return out


def koi_swim(t):
    """Both carp go once around the pond."""
    out, a = {}, 2 * math.pi * t
    for name, x, y, _, _ in KOI:
        c, s = math.cos(-a), math.sin(-a)
        nx, ny = x * c - y * s, x * s + y * c
        out[name] = {'move': (nx - x, ny - y, 0), 'turn': (0, 0, -a + 0.12 * math.sin(6 * a))}
        out[f'{name}Tail'] = {'turn': (0, 0, 0.5 * math.sin(8 * a))}
    return out


def pond(snow=False):
    rx, ry = 1.05, 0.78
    disc = lambda k, z0, z1, c: loft([(z0, 0, 0, rx * k, ry * k), (z1, 0, 0, rx * k, ry * k)], c, seg=60, outline=0)
    water = [disc(1.0, 0.0, 0.05, '#4fa9cf'), disc(0.86, 0.02, 0.06, '#67c0e0')]
    rings = [((-0.45, 0.35), 0.2), ((0.05, 0.1), 0.17), ((0.5, 0.15), 0.12), ((-0.55, -0.25), 0.15), ((0.1, -0.5), 0.16)]
    water += [tube([(x - w, y, 0.064, 0.003), (x - w * 0.3, y + 0.025, 0.064, 0.007), (x + w * 0.4, y - 0.01, 0.064, 0.006), (x + w, y + 0.012, 0.064, 0.002)], '#d8f3fb', seg=6, steps=3, flat=0.4, outline=0) for (x, y), w in rings]
    stones, n = [], 15
    for i in range(n):
        a = 2 * math.pi * i / n + 0.1
        r = 0.205 + 0.03 * math.sin(i * 2.4)
        stones += rock((rx + 0.09) * math.cos(a), (ry + 0.09) * math.sin(a), r, 0.17 + 0.05 * math.sin(i * 1.7 + 1), i, snow)
    out = {'Water': water, 'Stones': stones, 'Carp': [p for name, x, y, a, c in KOI for p in koi(name, x, y, a, c)]}
    if snow:
        jag = lambda k: [((rx * (k + 0.07 * math.sin(i * 2.6) + 0.05 * math.cos(i * 4.1)) * math.cos(a)), ry * (k + 0.07 * math.sin(i * 2.6) + 0.05 * math.cos(i * 4.1)) * math.sin(a)) for i, a in enumerate(2 * math.pi * j / 22 for j in range(22))]
        inner, outer = jag(0.72), [(rx * math.cos(2 * math.pi * j / 22), ry * math.sin(2 * math.pi * j / 22)) for j in range(22)]
        verts = [(x, y, z) for z in (0.095, 0.05) for loop in (outer, inner) for x, y in loop]
        m = 22
        faces = [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)] + [(m + i, m + (i + 1) % m, 3 * m + (i + 1) % m, 3 * m + i) for i in range(m)]
        ice = Part(verts, faces, lambda x, y, z: '#d9f2fb' if z > 0.09 else '#a7dcef', outline=0)
        ice.open = True
        out['Ice'] = [ice]
        green, pale = '#a9b05c', '#c7cc7d'
        out['Bamboo'] = [tube([(0.78, 0.72, 0, 0.05), (0.78, 0.72, 0.68, 0.05)], green, seg=16, steps=1), *[hoop((0.78, 0.72, z), 0.052, 0.008, pale, outline=0.4) for z in (0.25, 0.5)], tube([(0.95, 0.88, 0.62, 0.042), (0.46, 0.42, 0.47, 0.042)], pale, seg=16, steps=1, round_ends=False), tube([(0.47, 0.43, 0.474, 0.028), (0.452, 0.413, 0.467, 0.028)], '#6f7638', seg=12, steps=1, round_ends=False, outline=0),
                         tube([(0.455, 0.415, 0.455, 0.02), (0.4, 0.365, 0.36, 0.02), (0.38, 0.345, 0.08, 0.026)], '#c9eefa', seg=10, outline=0.4), hoop((0.38, 0.345, 0.068), (0.11, 0.09), 0.006, '#ffffff', outline=0), hoop((0.38, 0.345, 0.068), (0.18, 0.14), 0.005, '#ffffff', outline=0), heap(0.78, 0.72, 0.07, 0.07, 0.07, z=0.7)]
    else:
        pad = Part(*_pad(0.5, 0.36, 0.17), '#5fa84a', outline=0.7)
        lotus = [tube([(0.55, 0.42, 0.09, 0.012), (0.55 + 0.05 * math.cos(a), 0.42 + 0.05 * math.sin(a), 0.13, 0.026), (0.55 + 0.062 * math.cos(a) * k, 0.42 + 0.062 * math.sin(a) * k, 0.13 + 0.07 * (2 - k), 0.003)], c, seg=8, flat=0.45, side=(-math.sin(a), math.cos(a), 0), outline=0.5)
                 for k, c, off in ((1.4, '#f7a6c4', 0), (0.7, '#fbd0de', 0.4)) for a in (2 * math.pi * i / 7 + off for i in range(7))]
        out['Lily'] = [pad] + lotus + [blob((0.55, 0.42, 0.14), (0.022, 0.022, 0.025), '#ffd34a', seg=10, rows=8, outline=0)]
        moss = [p for x, y, r in ((-0.98, 0.62, 0.12), (0.93, 0.68, 0.12), (1.12, -0.42, 0.12), (-0.85, -0.7, 0.13)) for p in (blob((x, y, 0.17), (r, r * 0.8, 0.09), '#76b04f', seg=16, rows=10, outline=0.8), blob((x + r * 0.7, y - 0.03, 0.13), (r * 0.7, r * 0.6, 0.075), '#8cc463', seg=14, rows=8, outline=0.8))]
        out['Plants'] = moss + tuft(-1.2, 0.68, 1.5) + tuft(1.08, 0.88, 1.6) + tuft(0.98, -0.72, 1.3) + tuft(-0.6, -1.02, 1.0)
    return out


def _pad(x, y, r, z=0.072):
    """A round leaf with a notch."""
    ring = [(x + r * math.cos(a), y + r * 0.92 * math.sin(a)) for a in (0.25 + (2 * math.pi - 0.5) * i / 22 for i in range(23))] + [(x + 0.02, y)]
    n = len(ring)
    verts = [(x, y, z + 0.01)] + [(*p, z + 0.014) for p in ring] + [(*p, z - 0.01) for p in ring]
    faces = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [(1 + (i + 1) % n, 1 + i, 1 + n + i, 1 + n + (i + 1) % n) for i in range(n)] + [tuple(1 + n + i for i in reversed(range(n)))]
    return verts, faces


def sakura(snow=False):
    bark, dark = '#8a5f4a', '#6b4739'
    lean = lambda x, y, z: (lambda t: {'crown': t, 'root': 1 - t})(fade(z, 0.4, 1.7))
    trunk = [tube([(0, 0, 0.0, 0.25), (0.01, 0, 0.18, 0.17), (-0.03, 0, 0.6, 0.135), (0.02, 0, 1.0, 0.14), (0.0, 0, 1.25, 0.1)], bark, lean, 18, steps=8)]
    for a, r in ((0.3, 0.42), (1.5, 0.36), (2.6, 0.44), (3.8, 0.38), (4.7, 0.42), (5.6, 0.4)):
        trunk.append(tube([(0.1 * math.cos(a), 0.1 * math.sin(a), 0.17, 0.09), (0.24 * math.cos(a), 0.24 * math.sin(a), 0.06, 0.07), (r * math.cos(a), r * math.sin(a), 0.005, 0.02)], bark, seg=12))
    for x, y, z in ((-0.62, -0.05, 1.62), (0.64, -0.08, 1.6), (-0.25, -0.3, 1.85), (0.3, 0.28, 1.9), (0.02, 0.02, 2.1), (-0.3, 0.42, 1.6), (0.35, -0.38, 1.55)):
        trunk.append(tube([(0.01, 0, 0.95, 0.1), (x * 0.45, y * 0.45, 1.2 + (z - 1.6) * 0.3, 0.075), (x, y, z, 0.035)], bark, lean, 12))
    trunk += [tube([(0.13 * math.cos(a) * w, -0.135 * w + 0.01, z0, 0.006), (0.1 * math.cos(a + 0.3) * w, -0.138 * w + 0.005, (z0 + z1) / 2, 0.009), (0.1 * math.cos(a), -0.128, z1, 0.004)], dark, lean, 6, outline=0) for a, z0, z1, w in ((1.2, 0.3, 0.75, 1.0), (1.9, 0.45, 0.95, 1.0))]
    pinks = ('#f69fb8', '#f9b0c4', '#f7a7be')
    crowns = [(-0.78, -0.05, 1.72, 0.46), (0.8, -0.02, 1.72, 0.47), (-0.42, -0.5, 1.78, 0.46), (0.42, -0.52, 1.75, 0.46), (0.0, -0.3, 2.12, 0.52), (-0.5, 0.42, 1.82, 0.47), (0.5, 0.45, 1.84, 0.48), (0, 0.6, 1.8, 0.42), (-0.5, -0.02, 2.22, 0.46), (0.52, 0.0, 2.22, 0.46), (0.02, 0.18, 2.52, 0.5)]
    leaves, flowers = [], []
    for i, (x, y, z, r) in enumerate(crowns):
        c = pinks[i % 3]

        def bumpy(px, py, pz, x=x, y=y, z=z, i=i):
            a, b = math.atan2(py - y, px - x), (pz - z) / 0.4
            k = 1 + 0.085 * abs(math.sin(3.5 * a + i)) * math.cos(3 * b + i) + 0.05 * abs(math.sin(5 * a + 2 * i + 4 * b))
            return x + (px - x) * k, y + (py - y) * k, z + (pz - z) * k
        top = {} if snow else {'cap_color': '#ffd0dc', 'thick': 0.02, 'line': 0}  # without snow: a patch of light
        for p in ball((x, y, z), (r, r, r * 0.84), c, True, 0.22 if snow else 0.42, i, seg=34, rows=22, **top):
            p.bone = 'crown'
            leaves.append(p.bend(bumpy))
        for j in range(3):  # single flowers that stand out
            a, b = -math.pi / 2 + (j - 1) * 0.75 + 0.3 * math.sin(i * 3 + j), -0.25 + 0.3 * math.sin(i * 2.1 + j * 2)
            n = (math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b))
            fx, fy, fz = x + n[0] * r * 1.01, y + n[1] * r * 1.01, z + n[2] * r * 0.85
            side = Vector((-math.sin(a), math.cos(a), 0))
            up = Vector(n).cross(side)
            for q in range(5):
                g = side * math.cos(q * 1.2566) + up * math.sin(q * 1.2566)
                flowers.append(blob((fx + g.x * 0.03, fy + g.y * 0.03, fz + g.z * 0.03), (0.024, 0.024, 0.024), '#fff0f3' if (i + j) % 2 else '#f48daa', 'crown', seg=8, rows=6, outline=0.3))
            flowers.append(blob((fx + n[0] * 0.022, fy + n[1] * 0.022, fz + n[2] * 0.022), (0.013, 0.013, 0.013), '#ffd34a', 'crown', seg=6, rows=6, outline=0))
    out = {'Trunk': trunk, 'Blossom': leaves, 'Flowers': flowers}
    fallen = [blob((r * math.cos(a), r * math.sin(a), 0.012), (0.035, 0.022, 0.009), '#fbc3d1', seg=8, rows=6, outline=0.3).turn(0, 0, a * 3, about=(r * math.cos(a), r * math.sin(a), 0)) for a, r in ((0.2, 0.7), (1.1, 0.95), (2.2, 0.62), (3.0, 1.0), (3.9, 0.7), (4.6, 0.95), (5.2, 0.62), (5.8, 1.05))]
    if snow:
        out['Snow'] = [heap(0.1, 0.05, 0.62, 0.55, 0.05), heap(-0.45, -0.3, 0.25, 0.18, 0.08), heap(0.5, 0.25, 0.28, 0.2, 0.09)] + fallen
    else:
        out['Ground'] = fallen + [p for x, y in ((-0.5, -0.25), (0.48, -0.3), (0.5, 0.3), (-0.42, 0.4)) for p in tuft(x, y)]
    return out


def sway(t):
    s, c = math.sin(2 * math.pi * t), math.cos(2 * math.pi * t)
    return {'crown': {'turn': (0.012 * c, 0.03 * s, 0)}}


def curved_roof(z, wide, high, thick, color, curl=0.07, top=0.16, snow=False):
    """A square roof with a hollow slope and corners that turn up."""
    n = 40
    def ring(w, zz, lift):
        out = []
        for i in range(n):
            t = i / n * 4
            side, u = int(t), (t % 1) * 2 - 1
            x, y = ((u, -1), (1, u), (-u, 1), (-1, -u))[side]
            out.append((x * w / 2, y * w / 2, zz + lift * abs(u) ** 3))
        return out
    rows = []
    for i in range(7):
        t = i / 6
        rows.append(ring(wide + (top - wide) * t, z + thick + high * t ** 1.55, curl * (1 - t) ** 2))
    loops = [ring(wide * 0.93, z, curl * 0.9), ring(wide, z + 0.01, curl)] + rows
    parts = [Part(*_rings(loops, (0, 0, z + 0.01), (0, 0, z + thick + high)), color)]
    if snow:
        up = [ring((wide + (top - wide) * t) * (0.97 if i else 0.99), z + thick + high * t ** 1.55 + (0.055 if i else 0.0), curl * (1 - t) ** 2) for i, t in enumerate((0.02, 0.06, 0.2, 0.4, 0.6, 0.8, 1.0))]
        up = [[(x, y, h + (0.012 * math.sin(i * 1.1) if j == 0 else 0)) for i, (x, y, h) in enumerate(loop)] for j, loop in enumerate(up)]
        parts.append(Part(*_rings(up, (0, 0, z + thick), (0, 0, z + thick + high + 0.05)), SNOW, outline=0.8))
    return parts


def stone_lantern(snow=False):
    a, b, c = STONE, STONE_LIGHT, STONE_DARK
    foot = [block(0, 0, 0, 0.14, (0.62, 0.62), (0.6, 0.6), a, bevel=0.02), block(0, 0, 0.13, 0.25, (0.46, 0.46), (0.42, 0.42), b, bevel=0.02), can(0, 0, 0.24, 0.31, 0.17, 0.15, a, seg=26, bevel=0.02), can(0, 0, 0.3, 0.72, 0.115, 0.105, b, seg=24), can(0, 0, 0.47, 0.53, 0.135, 0.135, a, seg=24, bevel=0.02), can(0, 0, 0.7, 0.77, 0.13, 0.15, a, seg=24, bevel=0.015),
            block(0, 0, 0.76, 0.86, (0.28, 0.28), (0.46, 0.46), a, bevel=0.015), box((0, 0, 0.885), (0.5, 0.5, 0.07), b)]
    lit = [box((0, 0, 1.06), (0.31, 0.31, 0.3), a)]
    for t in (0, 90, 180, 270):
        lit += at([box((0, -0.156, 1.06), (0.2, 0.012, 0.2), '#ffd978', bevel=0.003, outline=0.4), box((0, -0.164, 1.06), (0.018, 0.012, 0.2), '#8c6a45', bevel=0.003, outline=0), box((0, -0.164, 1.06), (0.2, 0.012, 0.018), '#8c6a45', bevel=0.003, outline=0)], turn=t)
    roof_ = curved_roof(1.2, 0.72, 0.2, 0.05, a, snow=snow)
    knob = [block(0, 0, 1.44, 1.51, (0.17, 0.17), (0.15, 0.15), b)] + ball((0, 0, 1.57), (0.085, 0.085, 0.085), a, snow, 0.1, seg=18, rows=12) + ([] if snow else [tube([(0, 0, 1.63, 0.035), (0, 0, 1.7, 0.005)], a, seg=12, steps=1)])
    out = {'Foot': foot, 'Light': lit, 'Roof': roof_, 'Top': knob}
    if snow:
        out['Snow'] = [heap(0.2, 0.2, 0.42, 0.36, 0.07), heap(-0.32, -0.2, 0.26, 0.22, 0.1), snow_strip((-0.2, -0.26, 0.14), (0.24, -0.26, 0.14), 0.04, 0.03), heap(0, 0, 0.23, 0.23, 0.035, z=0.92)]
    return out


def fox(bib='#e0453f', snow=False):
    """A stone fox on its pedestal, looking to -Y."""
    a, b, c = '#b9bdc3', '#d3d6da', '#6f757c'
    z = 0.26
    parts = [block(0, 0, 0, 0.12, (0.4, 0.44), (0.38, 0.42), STONE, bevel=0.02), block(0, 0, 0.11, z, (0.32, 0.36), (0.3, 0.34), STONE_LIGHT, bevel=0.02)]
    parts += [loft([(z, 0, 0.03, 0.1, 0.12), (z + 0.08, 0, 0.03, 0.105, 0.12), (z + 0.2, 0, 0.0, 0.08, 0.085), (z + 0.3, 0, -0.02, 0.055, 0.06)], a, seg=22), blob((0, -0.045, z + 0.38), (0.095, 0.085, 0.08), a, seg=20, rows=12), tube([(0, -0.09, z + 0.36, 0.05), (0, -0.16, z + 0.345, 0.018)], b, seg=14, steps=2), blob((0, -0.175, z + 0.35), (0.013, 0.012, 0.011), c, seg=8, rows=6, outline=0)]
    for k in (1, -1):
        parts += [tube([(0.055 * k, -0.03, z + 0.43, 0.036), (0.07 * k, -0.025, z + 0.55, 0.004)], a, seg=10, steps=2, flat=0.5), tube([(0.06 * k, -0.045, z + 0.44, 0.017), (0.069 * k, -0.04, z + 0.52, 0.003)], '#e9b9b4', seg=8, steps=2, flat=0.4, outline=0),
                  tube([(0.055 * k, -0.07, z + 0.2, 0.034), (0.055 * k, -0.1, z + 0.02, 0.032)], a, seg=12, steps=2), blob((0.055 * k, -0.125, z + 0.02), (0.036, 0.045, 0.024), b, seg=12, rows=8), blob((0.1 * k, 0.05, z + 0.07), (0.05, 0.085, 0.075), a, seg=14, rows=10, outline=0.8),
                  tube([(0.02 * k, -0.118, z + 0.39, 0.004), (0.042 * k, -0.12, z + 0.398, 0.0055), (0.065 * k, -0.1, z + 0.39, 0.003)], c, seg=6, outline=0)]
    parts += [tube([(0, 0.12, z + 0.04, 0.03), (0.03, 0.22, z + 0.14, 0.062), (0.02, 0.22, z + 0.3, 0.07), (0, 0.17, z + 0.45, 0.005)], lambda x, y, zz: b if zz > z + 0.33 else a, seg=16)]
    parts += [hoop((0, -0.02, z + 0.285), (0.072, 0.072), 0.017, bib, outline=0.7), prism([(-0.065, z + 0.28), (0, z + 0.14), (0.065, z + 0.28)], -0.115, -0.092, bib, bevel=0.01)]
    if snow:
        parts += [heap(0, -0.03, 0.06, 0.06, 0.035, z=z + 0.45), heap(0.02, 0.2, 0.055, 0.05, 0.05, z=z + 0.38), heap(0.02, -0.02, 0.17, 0.19, 0.03, z=z - 0.005)]
    return parts


def torii(snow=False, wide=1.5, high=1.75):
    red, dark = '#e2503d', '#4a4549'
    parts = []
    for k in (1, -1):
        x = wide / 2 * 0.86 * k
        lean = -0.05 * k
        parts += [can(x, 0, 0, 0.12, 0.13, 0.12, STONE, seg=22, bevel=0.02), tube([(x, 0, 0.1, 0.083), (x + lean * 0.2, 0, 0.34, 0.083)], dark, seg=18, steps=1, round_ends=False), tube([(x + lean * 0.2, 0, 0.32, 0.073), (x + lean, 0, high - 0.16, 0.066)], red, seg=18, steps=1, round_ends=False)]
    parts += [box((0, 0, high - 0.44), (wide * 1.08, 0.075, 0.12), red), *[box((wide / 2 * 0.8 * k + 0.0, 0, high - 0.44), (0.2, 0.11, 0.06), '#c43f30', outline=0.6) for k in (1, -1)], box((0, 0, high - 0.29), (0.1, 0.08, 0.24), red), box((0, -0.05, high - 0.3), (0.2, 0.03, 0.26), '#d9a93f'), box((0, -0.068, high - 0.3), (0.14, 0.012, 0.2), dark, bevel=0.004, outline=0)]
    arc = lambda x: 0.13 * (abs(x) / (wide * 0.68)) ** 2.2
    def beam_(z0, z1, half, depth, color):
        n = 12
        xs = [half * (2 * i / n - 1) for i in range(n + 1)]
        return prism([(x, z0 + arc(x)) for x in xs] + [(x * 1.02, z1 + arc(x)) for x in reversed(xs)], -depth, depth, color, bevel=0.012)
    parts += [beam_(high - 0.18, high - 0.08, wide * 0.63, 0.075, red), beam_(high - 0.08, high + 0.05, wide * 0.68, 0.105, dark)]
    if snow:
        parts.append(tube([(x, 0, high + 0.06 + arc(x), 0.1 * (1 + 0.1 * math.sin(6 * x))) for x in [wide * 0.66 * (2 * i / 10 - 1) for i in range(11)]], SNOW, seg=14, flat=0.6, side=(0, 1, 0), steps=2, outline=0.8))
        parts += [heap(wide / 2 * 0.86 * k, 0, 0.2, 0.19, 0.11) for k in (1, -1)]
    return parts


def shrine(snow=False):
    wood, light, dark, line, cloth = ('#c9503f', '#d96a55', '#4d5058', '#8f3529', '#f3ead8') if snow else ('#a8703f', '#c18a55', '#7a4e2e', '#7a4e2e', '#c9975f')
    y = 0.35  # the hall stands behind the gate
    base = [box((0, y, 0.36), (1.5, 1.3, 0.08), light)] + [beam((0.66 * a, y + 0.56 * b, 0), (0.66 * a, y + 0.56 * b, 0.34), 0.09, 0.09, wood) for a in (-1, 0, 1) for b in (-1, 1)] + [grain([(-0.72, y - 0.6 + 0.2 * i, 0.403), (0.72, y - 0.6 + 0.2 * i, 0.403)], line, 0.004) for i in range(7)]
    if snow:
        base.append(box((0, y, 0.09), (1.75, 1.5, 0.18), STONE))
    hall = [box((0, y + 0.14, 0.78), (0.98, 0.76, 0.78), cloth), *[box((0.49 * a, y + 0.14 + 0.38 * b, 0.78), (0.09, 0.09, 0.8), wood) for a in (1, -1) for b in (1, -1)], box((0, y + 0.14, 1.14), (1.06, 0.84, 0.07), wood), box((0, y - 0.25, 0.75), (0.5, 0.04, 0.66), dark), *[box((0.125 * k, y - 0.275, 0.75), (0.21, 0.02, 0.58), light, outline=0.5) for k in (1, -1)]]
    hall += [box((0.125 * k, y - 0.288, z), (0.19, 0.012, 0.02), line, bevel=0.003, outline=0) for k in (1, -1) for z in (0.58, 0.72, 0.86)] + [grain([(sx, y - 0.1 + 0.12 * i, 0.44), (sx, y - 0.1 + 0.12 * i, 1.1)], line, 0.004) for sx in (0.494, -0.494) for i in range(5)]
    steps = [box((0, y - 0.72 - 0.14 * i, 0.3 - 0.09 * i), (0.66, 0.17, 0.07), light) for i in range(3)] + [beam((0.35 * k, y - 1.08, 0.03), (0.35 * k, y - 0.62, 0.36), 0.05, 0.1, wood) for k in (1, -1)]
    rail = []
    for k in (1, -1):
        rail += [beam((0.7 * k, y - 0.6, z), (0.7 * k, y + 0.6, z), 0.035, 0.04, wood) for z in (0.52, 0.64)] + [beam((0.7 * k, y - 0.6, z), (0.36 * k, y - 0.6, z), 0.035, 0.04, wood) for z in (0.52, 0.64)]
        rail += [q for px, py in ((0.7 * k, y - 0.6), (0.7 * k, y), (0.7 * k, y + 0.6), (0.36 * k, y - 0.6)) for q in (box((px, py, 0.55), (0.06, 0.06, 0.32), wood), blob((px, py, 0.74), (0.036, 0.036, 0.045), dark, seg=12, rows=8, outline=0.7))]
    # the roof: a hollow curve in Y-Z, pushed along X
    prof = [(0.92, 0.0), (0.72, 0.07), (0.5, 0.2), (0.28, 0.4), (0.1, 0.58), (0, 0.63)]
    top = [(p, q + 0.09) for p, q in prof] + [(-p, q + 0.09) for p, q in reversed(prof[:-1])]
    low = [(-p, q) for p, q in prof] + [(p, q) for p, q in reversed(prof[:-1])]
    tone = '#565a63' if snow else '#c08a52'
    outline_ = low + top  # counter-clockwise
    roof_ = [prism(outline_, -0.86, 0.86, tone, bevel=0.012).turn(0, 0, math.pi / 2).move(0, y + 0.05, 1.13)]
    zz = 1.13 + 0.63 + 0.1
    roof_ += [beam((-0.88, y + 0.05, zz + 0.02), (0.88, y + 0.05, zz + 0.02), 0.13, 0.12, dark), beam((-0.92, y + 0.05, zz + 0.1), (0.92, y + 0.05, zz + 0.1), 0.18, 0.045, tone)]
    for x in (-0.5, 0, 0.5):
        roof_.append(tube([(x - 0.0, y + 0.05 - 0.13, zz + 0.05, 0.035), (x, y + 0.05 + 0.13, zz + 0.05, 0.035)], dark, seg=12, steps=1))
    if not snow:  # rows of shingles
        for s in (1, -1):
            for i in range(1, 7):
                t = i / 7
                k = min(len(prof) - 2, int(t * (len(prof) - 1)))
                f = t * (len(prof) - 1) - k
                p, q = prof[k][0] + (prof[k + 1][0] - prof[k][0]) * f, prof[k][1] + (prof[k + 1][1] - prof[k][1]) * f
                roof_.append(tube([(-0.85, y + 0.05 + s * p, 1.13 + q + 0.093, 0.006), (0.85, y + 0.05 + s * p, 1.13 + q + 0.093, 0.006)], '#946437', seg=6, steps=1, outline=0))
    for k in (1, -1):  # gable boards
        roof_ += [beam((0.875 * k, y + 0.05 + s * a[0], 1.17 + a[1]), (0.875 * k, y + 0.05 + s * b[0], 1.17 + b[1]), 0.04, 0.1, wood, bevel=0.01, outline=0.7) for s in (1, -1) for a, b in zip(prof, prof[1:])]
        roof_.append(blob((0.89 * k, y + 0.05, 1.66), (0.02, 0.06, 0.07), '#e7bf5b', seg=12, rows=8, outline=0.6))
    roof_.append(prism([(-0.36, 1.16), (0.36, 1.16), (0, 1.66)], -0.46, 0.46, cloth, bevel=0.01, outline=0.6).turn(0, 0, math.pi / 2).move(0, y + 0.1, 0))
    rope = [blob((0, y - 0.62, 1.13), (0.06, 0.06, 0.06), '#e7bf5b', seg=16, rows=10)] + [tube([(0.0 + 0.012 * math.sin(i * 2.2), y - 0.62 + 0.012 * math.cos(i * 2.2), 1.08 - 0.045 * i, 0.021) for i in range(12)], lambda x, yy, z: '#f6efe0' if math.sin(z * 70) > 0 else '#dd5145', seg=10, steps=2), blob((0, y - 0.62, 0.55), (0.04, 0.04, 0.05), '#f6efe0', seg=12, rows=8)]
    out = {'Base': base, 'Hall': hall, 'Steps': steps, 'Railing': rail, 'Roof': roof_, 'Bell': rope, 'Gate': at(torii(snow), -0.1, -1.25), 'Fox': at(fox(snow=snow), 0.95, -0.98)}
    if snow:
        cover = []
        for s in (1, -1):
            for (p0, q0), (p1, q1), seed in ((prof[0], prof[2], 1), (prof[2], prof[4], 2)):
                a = (-0.84 * s, y + 0.05 - s * p0, 1.13 + q0 + 0.085)
                cover.append(pillow(a, (1.68 * s, 0, 0), (0, s * (p0 - p1) * 1.12, (q1 - q0) * 1.12), 0.1, seed=seed + s, wave=0.05 if seed == 1 else 0.0, outline=0.8))
        cover += [tube([(-0.88, y + 0.05, zz + 0.14, 0.085), (0, y + 0.05, zz + 0.15, 0.1), (0.88, y + 0.05, zz + 0.14, 0.085)], SNOW, seg=14, flat=0.7, side=(0, 1, 0), outline=0.8), heap(0.95, y + 0.3, 0.3, 0.55, 0.13), heap(-0.95, y + 0.2, 0.28, 0.5, 0.11), heap(0.95, -0.98, 0.34, 0.34, 0.08)]
        out['Snow'] = cover
    return out


def bone_sign():
    parts = [tube([(-0.12, 0, 0, 0.032), (0.12, 0, 0, 0.032)], '#fffdf6', seg=12, steps=1, flat=0.7, side=(0, 0, 1))]
    return parts + [blob((0.125 * a, 0, 0.034 * b), (0.044, 0.03, 0.044), '#fffdf6', seg=14, rows=10) for a in (1, -1) for b in (1, -1)]


def kennel(snow=False):
    wall, side, red, dark = '#dba055', '#c98d48', '#e25048', '#4a3023'
    w, d, h, top = 0.44, 0.52, 0.55, 0.92
    body = [box((0, 0, 0.04), (2 * w + 0.06, 2 * d + 0.06, 0.08), '#9a6a3c'), prism([(-w, 0.07), (w, 0.07), (w, h), (0, top), (-w, h)], -d, d, lambda x, y, z: side if abs(x) > w - 0.01 else wall)]
    body += [grain([(s * (w + 0.002), -d + 0.02, z), (s * (w + 0.002), d - 0.02, z)], '#a97239', 0.004) for s in (1, -1) for z in (0.22, 0.38)]
    arch = [(-0.21, 0.08), (0.21, 0.08), *[(0.21 * math.cos(a), 0.4 + 0.19 * math.sin(a)) for a in (math.pi * i / 10 for i in range(11))]]
    door = [prism([(x * 1.16, 0.07 + (z - 0.08) * 1.07) for x, z in arch], -d - 0.02, -d + 0.02, '#f0c07c', bevel=0.01, outline=0.7), prism(arch, -d - 0.028, -d + 0.02, dark, bevel=0.005, outline=0)]
    door += [p.turn(0, -0.45).move(0, -d - 0.05, 0.735) for p in bone_sign()]
    slope = (top - h) / w
    out = 0.13
    a = lambda k: (k * (w + out), -k * (d + 0.13), h - out * slope + 0.02)
    v = lambda k: (-k * (w + out), 0, (w + out) * slope)
    roof_ = [slab(a(k), (0, k * 2 * (d + 0.13), 0), v(k), 0.075, red, bevel=0.02) for k in (1, -1)] + [tube([(0, -d - 0.15, top + 0.085, 0.045), (0, d + 0.15, top + 0.085, 0.045)], '#c33d38', seg=14, steps=1, round_ends=False)]
    bowl = [can(0.0, 0, 0, 0.09, 0.13, 0.105, '#5b9bd5', seg=22, bevel=0.015), can(0, 0, 0.07, 0.095, 0.085, 0.085, '#a8703f', seg=20, bevel=0.008, outline=0)] + [blob((0.04 * math.cos(i * 2.1), 0.04 * math.sin(i * 2.1), 0.1), (0.028, 0.028, 0.022), '#8a5730', seg=8, rows=6, outline=0.3) for i in range(4)]
    res = {'Walls': body, 'Door': door, 'Roof': roof_, 'Bowl': at(bowl, 0.42, -d - 0.28)}
    if snow:
        up = lambda k: tuple(Vector(a(k)) + Vector((k * slope, 0, 1)).normalized() * 0.072 - Vector(v(k)).normalized() * 0.03)
        res['Snow'] = [pillow(up(k), (0, k * 2 * (d + 0.13), 0), v(k), 0.1, seed=k, wave=0.05) for k in (1, -1)] + [heap(-0.5, -0.25, 0.3, 0.42, 0.13), heap(0.52, 0.2, 0.22, 0.4, 0.1), tube([(0, -d - 0.12, top + 0.13, 0.06), (0, 0, top + 0.145, 0.07), (0, d + 0.12, top + 0.13, 0.06)], SNOW, seg=14, flat=0.75, outline=0.8)]
    return res


def rocket(snow=False):
    white, red, blue = '#f3f5fa', '#e6504a', '#4b86c0'
    round_ = lambda rows: [tuple(p) for p in kit.smooth_path(rows, 4)]
    body = [loft(round_([(0.36, 0, 0, 0.2, 0.2), (0.42, 0, 0, 0.225, 0.225), (0.7, 0, 0, 0.285, 0.285), (1.0, 0, 0, 0.3, 0.3), (1.3, 0, 0, 0.275, 0.275), (1.5, 0, 0, 0.225, 0.225)]), white, seg=36), loft([(0.62, 0, 0, 0.26, 0.26), (0.625, 0, 0, 0.283, 0.283), (0.69, 0, 0, 0.294, 0.294), (0.695, 0, 0, 0.26, 0.26)], blue, seg=36, outline=0.6)]
    nose = [loft([(1.48, 0, 0, 0.2, 0.2)] + round_([(1.485, 0, 0, 0.234, 0.234), (1.62, 0, 0, 0.185, 0.185), (1.76, 0, 0, 0.11, 0.11), (1.87, 0, 0, 0.038, 0.038), (1.9, 0, 0, 0.012, 0.012)]), red, seg=36), blob((0, 0, 1.92), (0.035, 0.035, 0.035), '#ffd34a', seg=14, rows=10)]
    port = [can(0, 0, 0, 0.05, 0.135, 0.125, blue, seg=30).turn(math.pi / 2).move(0, -0.268, 1.12), can(0, 0, 0, 0.03, 0.098, 0.095, '#8fdcf8', seg=28, bevel=0.01, outline=0).turn(math.pi / 2).move(0, -0.298, 1.12), tube([(-0.05, -0.332, 1.13, 0.009), (-0.03, -0.332, 1.165, 0.011), (0.0, -0.332, 1.18, 0.008)], '#ffffff', seg=6, flat=0.5, outline=0)]
    port += [blob((0.115 * math.cos(b), -0.32, 1.12 + 0.115 * math.sin(b)), (0.011, 0.008, 0.011), '#d6e6f5', seg=8, rows=6, outline=0) for b in (2 * math.pi * i / 8 for i in range(8))]
    fins, tips = [], []
    for i in range(4):
        fins += at([prism([(0.2, 0.42), (0.37, 0.16), (0.44, 0.0), (0.5, 0.0), (0.49, 0.28), (0.4, 0.56), (0.25, 0.78)], -0.03, 0.03, red, bevel=0.014)], turn=45 + 90 * i)
        tips += at([heap(0.44, 0, 0.055, 0.05, 0.06, z=0.4).turn(0, 0.0)], turn=45 + 90 * i)
    jet = [can(0, 0, 0.2, 0.38, 0.17, 0.12, '#737e8c', seg=26, bevel=0.015), can(0, 0, 0.192, 0.21, 0.13, 0.13, '#3f4650', seg=24, bevel=0.004, outline=0)]
    out = {'Body': body, 'Nose': nose, 'Window': port, 'Fins': fins, 'Engine': jet}
    if snow:
        cap = []
        drip = lambda x, y, z: (x, y, z - (0.05 * (1 + math.sin(5 * math.atan2(y, x)))) if z < 1.6 else z)
        cap.append(loft([(1.55, 0, 0, 0.2, 0.2), (1.56, 0, 0, 0.232, 0.232), (1.62, 0, 0, 0.21, 0.21), (1.76, 0, 0, 0.137, 0.137), (1.88, 0, 0, 0.07, 0.07), (1.93, 0, 0, 0.05, 0.05), (1.965, 0, 0, 0.02, 0.02)], SNOW, seg=44, outline=0.8).bend(drip))
        out['Snow'] = cap + tips + [heap(0.1, 0.1, 0.5, 0.45, 0.07), heap(-0.42, -0.3, 0.26, 0.2, 0.1)]
    return out


def stepping_stones(snow=False):
    """1.5 m of garden path along Y."""
    places = ((-0.06, -0.5, 0.25, '#cfc6b8'), (0.09, 0.0, 0.23, '#c2b8a9'), (-0.05, 0.5, 0.26, '#cbc1b2'))
    out = {'Stones': [blob((x, y, 0), (r, r * 0.72, 0.035), c, p=2.4, seg=20, rows=8, outline=0.7).bend(lambda a, b, h: (a, b, max(h, 0))) for x, y, r, c in places]}
    if snow:
        out['Snow'] = [heap(x + 0.07 * k, y + 0.05, r * 0.66, r * 0.42, 0.06) for k, (x, y, r, _) in zip((1, -1, 1), places)]
    return out


def path_slab(seed):
    """One big flat stone of the road (see road.py): an uneven outline, a sloping rim and a top with facets."""
    rnd, n = random.Random(seed), 9
    rim = []
    for i in range(n):
        a = (i + rnd.uniform(-0.22, 0.22)) / n * 2 * math.pi
        k = (abs(math.cos(a)) ** 2.6 + abs(math.sin(a)) ** 2.6) ** (-1 / 2.6) * rnd.uniform(0.92, 1.05)
        rim.append((0.355 * math.cos(a) * k, 0.235 * math.sin(a) * k))
    ring = lambda k, z, wob=0.0: [(x * k, y * k, z + rnd.uniform(-wob, wob)) for x, y in rim]
    verts = ring(1.0, -0.03) + ring(1.0, 0.042) + ring(0.87, 0.07, 0.005) + ring(0.5, 0.078, 0.012) + [(0, 0, 0.078)]
    faces = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(3) for i in range(n)] + [(3 * n + i, 3 * n + (i + 1) % n, 4 * n) for i in range(n)]
    tones = ('#8b939a', '#949ca2', '#9da4a9', '#90989e')
    return {'Slab': [Part(verts, faces, lambda x, y, z: tones[int(abs(x * 37 + y * 53 + seed) * 7) % 4], outline=0.8)]}


def path_row():
    """The curved row of stones at the side of the road; the road is on its -X side."""
    rnd, out = random.Random(4), []
    for i in range(11):
        a = (i + 0.5) / 11 * math.pi - math.pi / 2
        high = 0.09 * rnd.uniform(0.92, 1.12) - (0.02 if i in (0, 10) else 0)
        out.append(box((0, 0, high / 2 - 0.015), (0.178 * rnd.uniform(0.95, 1.03), 0.15, high + 0.03), rnd.choice(('#8f979c', '#9aa1a5', '#a4abae', '#959da2')), bevel=0.02, outline=0.8).turn(rz=math.pi / 2 - a).move(-0.71 * math.cos(a), 0.71 * math.sin(a), 0))
    return {'Stones': out}


def ground(size=9.0):
    """A square of lawn on a slice of earth, for showing things together."""
    s = size / 2
    slice_ = lambda z0, z1, k0, k1, c: loft([(z0, 0, 0, s * k0, s * k0), (z1, 0, 0, s * k1, s * k1)], c, p=16, seg=150)
    return {'Earth': [slice_(-0.55, -0.17, 0.985, 1.0, '#a8774c')], 'Lawn': [slice_(-0.2, 0.0, 1.004, 1.0, '#a5d066')]}


def snow_ground():
    g = ground()
    for p in g['Lawn']:
        p.colors = ['#eef5fb'] * len(p.colors)
    return g


# ---- the list ---------------------------------------------------------------------------------------

F, H, D = 'fence', 'helpers', 'decor'
GATE = {'bones': gate_bones(), 'clips': [('open', 30, gate_open)]}


def both(category, name, title, build, **more):
    """The usual thing and the one in the snow."""
    return {name: thing(category, name, title, build, **more), f'{name}-snow': thing(category, f'{name}-snow', f'{title} in the snow', lambda: build(True), **more)}


MODELS = {
    'fence-wood': thing(F, 'fence-wood', 'Wooden fence, one panel', fence_wood, 0.009),
    'fence-wood-snow': thing(F, 'fence-wood-snow', 'Wooden fence in the snow, one panel', fence_wood_snow, 0.009),
    **both(F, 'post-wood', 'Wooden fence post', post_wood, line=0.009),
    'gate-wood': thing(F, 'gate-wood', 'Wooden gate with two leaves', gate_wood, 0.009, **GATE),
    **both(F, 'fence-stone', 'Stone wall, one panel', fence_stone, line=0.009),
    **both(F, 'post-stone', 'Stone post', post_stone, line=0.009),
    **both(F, 'post-lantern', 'Stone post with a lantern', lambda snow=False: post_stone(snow, True), line=0.009),
    'gate-blue': thing(F, 'gate-blue', 'Blue gate with two leaves', gate_blue, 0.009, **GATE),
    **both(F, 'flower-box', 'Flower box', flower_box, line=0.008),
    **both(F, 'mailbox', 'Letter box', mailbox, line=0.008),
    **both(F, 'bush', 'Bush', bush, line=0.009),
    'roof-star': thing(F, 'roof-star', 'Golden star for a roof', lambda: {'Star': star_sign()}, 0.011, gloss=0.6),
    **both(F, 'stepping-stones', 'Garden path', stepping_stones, line=0.008),
    **{f'path-slab-{k}': thing('roads', f'path-slab-{k}', f'Slab of the road, number {k}', lambda k=k: path_slab(k), 0.008) for k in (1, 2, 3)},
    'path-row': thing('roads', 'path-row', 'Curved row of stones beside the road', path_row, 0.008),
    'lamp': thing(H, 'lamp', 'Garden lamp', lamp, 0.009),
    'sprinkler': thing(H, 'sprinkler', 'Sprinkler', sprinkler, 0.008, bones={'head': ('root', (0, 0, 0.7), (0, 0, 0.93))}, clips=[('spin', 60, lambda t: {'head': {'turn': (0, 0, 2 * math.pi * t)}})]),
    'tower': thing(H, 'tower', 'Arrow tower', tower, 0.009, bones=TOWER_BONES, clips=[('idle', 120, look_around('turn')), ('fire', 30, tower_fire)]),
    'cannon': thing(H, 'cannon', 'Smoke cannon', cannon, 0.009, bones=CANNON_BONES, clips=[('idle', 120, look_around('turn')), ('fire', 24, cannon_fire)]),
    **both(D, 'pond', 'Koi pond', pond, line=0.009, bones=pond_bones(), clips=[('swim', 240, koi_swim)]),
    **both(D, 'shrine', 'Fox shrine', shrine, line=0.009),
    **both(D, 'sakura', 'Cherry tree', sakura, line=0.011, bones={'crown': ('root', (0, 0, 0.9), (0, 0, 2.2))}, clips=[('sway', 120, sway)]),
    **both(D, 'stone-lantern', 'Stone lantern', stone_lantern, line=0.009),
    **both(D, 'kennel', 'Dog house', kennel, line=0.009),
    **both(D, 'rocket', 'Rocket', rocket, line=0.009),
    'ground': thing('buildings', 'ground', 'A square of lawn', ground, 0.013, depth=0.0),
    'ground-snow': thing('buildings', 'ground-snow', 'A square of snowy lawn', snow_ground, 0.013, depth=0.0),
}
