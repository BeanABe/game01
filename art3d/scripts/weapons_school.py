# Author: Vu Le Minh
"""What the teachers hold: a wooden bat, a toy water rifle, a long ruler and chalk, each in three levels.

Like the other weapons they have the grip at the origin, point to -Y and have up at +Z.
"""
import weapons as w
from armor import *  # noqa: F403
from upgrades_weapons import fin, knob, levels, ring_at, scope
from weapons import shine, thing, trigger

WOOD, GRAIN, PALE = '#dba263', '#b87c43', '#edbd7c'
TAPE, TAPE_LINE = '#d9bd92', '#a98658'
SKY, SKY_DARK, LEMON = '#8cc9ea', '#5fa5cc', '#f8d877'


# ---- the bat -----------------------------------------------------------------------------------------------

def slugger(level=1):
    body = lambda color, k=1.0: tube([(0, 0.07, 0, 0.0195), (0, -0.08, 0, 0.0205), (0, -0.2, 0, 0.0275 * k), (0, -0.36, 0, 0.046 * k), (0, -0.52, 0, 0.0535 * k), (0, -0.6, 0, 0.0525 * k), (0, -0.625, 0, 0.04 * k)], color, seg=22)
    tape = {1: TAPE, 2: '#3f7fc4', 3: '#3b4358'}[level]
    parts = [tube([(0, 0.065, 0, 0.0235), (0, -0.12, 0, 0.025)], tape, steps=2, round_ends=False), blob((0, 0.082, 0), (0.037, 0.02, 0.037), WOOD if level < 3 else GOLD)]
    for i in range(7):  # the tape runs around at a slant
        y = 0.05 - 0.026 * i
        parts.append(tube([(0.0248 * math.cos(a), y - 0.007 * math.sin(a), 0.0248 * math.sin(a), 0.0022) for a in (TAU * j / 16 for j in range(16))], TAPE_LINE if level == 1 else '#ffffff' if level == 2 else GOLD, steps=0, closed=True, side=(0, 1, 0), seg=6, outline=0))
    if level < 3:
        parts.append(body(WOOD))
        for a, far in ((0.9, 0.5), (1.55, 0.55), (2.2, 0.48), (-0.6, 0.5), (3.7, 0.52), (4.7, 0.5)):  # the grain
            r = lambda y: 0.028 + 0.0265 * min(1, max(0, (-y - 0.2) / 0.3))
            parts.append(tube([(r(y) * math.cos(a + d), y, r(y) * math.sin(a + d), 0.0022) for y, d in ((-0.24, 0), (-0.34, 0.12), (-0.44, 0.16), (-far, 0.05))], GRAIN, seg=6, outline=0))
        parts.append(blob((0, -0.627, 0), (0.034, 0.008, 0.034), PALE, seg=18, rows=6, outline=0))
    if level == 1:
        parts += [shine([(0.026, -0.4, 0.042), (0.028, -0.55, 0.0455)], 0.007), shine([(-0.026, -0.4, 0.042), (-0.028, -0.55, 0.0455)], 0.007)]
    if level == 2:  # two steel rings and a gold one
        parts += [p for y, r, c in ((-0.31, 0.0425, STEEL), (-0.44, 0.053, GOLD), (-0.565, 0.0545, STEEL)) for p in band(y, 0, r, 0.034, c, studs=8, out=1.07)]
    if level == 3:  # a comet: dark wood, glowing rings, a star at the end
        parts += [body('#3d5c9e', 1.22), *band(-0.24, 0, 0.041, 0.034, GOLD, studs=6), *band(-0.345, 0, 0.056, 0.02, GLOW, out=1.08), *band(-0.45, 0, 0.0635, 0.02, GLOW, out=1.07), *band(-0.57, 0, 0.066, 0.05, GOLD, studs=8, out=1.06)]
        parts += [star((0, 0, 0), 0.07, '#ffe27a', depth=0.02, points=5, inner=0.55).move(0, -0.66, 0)]
        for i in range(3):
            a = TAU * i / 3 + math.pi / 2
            c, s = math.cos(a), math.sin(a)
            parts.append(tube([(0.05 * c, -0.3, 0.05 * s, 0.012), (0.1 * c, -0.24, 0.1 * s, 0.02), (0.125 * c, -0.14, 0.125 * s, 0.003)], '#ffd35a', seg=10, flat=0.4, side=(-s, 0, c), steps=4, outline=0.8))
    return parts


# ---- the water rifle -------------------------------------------------------------------------------------------

def squirter(level=1):
    body, dark, trim = {1: (SKY, SKY_DARK, LEMON), 2: ('#5fb0e6', '#3b7fb8', '#ffc23d'), 3: ('#3b66b0', '#26406f', GOLD)}[level]
    grey = '#c3cbd6'
    parts = [tube([(0, 0.0, 0.07, 0.026), (0, 0.02, 0.01, 0.027), (0, 0.045, -0.055, 0.031)], body, flat=0.75, side=(0, 1, 0), steps=3)]
    parts += [blob((0.021 * k, 0.026, -0.005), (0.006, 0.017, 0.036), trim, p=3, seg=14, rows=10, outline=0.5).turn(0.36, about=(0, 0.026, -0.005)) for k in (1, -1)]
    parts += trigger(body, '#f0953a')
    parts += [tube([(0, 0.07, 0.092, 0.043), (0, -0.05, 0.094, 0.046), (0, -0.24, 0.094, 0.044)], body, seg=20, steps=4, round_ends=False), tube([(0, 0.05, 0.092, 0.038), (0, 0.14, 0.078, 0.031), (0, 0.25, 0.06, 0.042), (0, 0.29, 0.055, 0.047)], body, flat=0.7, side=(1, 0, 0), seg=18, steps=4, round_ends=False), tube([(0, 0.285, 0.0555, 0.05), (0, 0.315, 0.052, 0.049)], trim, flat=0.7, side=(1, 0, 0), seg=18, steps=2, round_ends=False)]
    parts += [pipe(-0.235, -0.27, 0.094, 0.036, dark), pipe(-0.27, -0.29, 0.094, 0.028, body)]
    parts += [tube([(0, -0.12, 0.044, 0.027), (0, -0.235, 0.046, 0.027)], trim, seg=16, steps=2)] + [tube([(-0.026, y, 0.038, 0.0035), (0, y, 0.0185, 0.0035), (0.026, y, 0.038, 0.0035)], '#d6a63c', seg=6, outline=0) for y in (-0.14, -0.165, -0.19, -0.215)]
    for k in (1, -1):  # yellow plates on the sides
        parts += [tube([(0.043 * k, 0.045, 0.094, 0.0115), (0.0445 * k, -0.045, 0.095, 0.0115)], trim, flat=0.5, side=(0, 0, 1), seg=12, outline=0.6), blob((0.0445 * k, -0.1, 0.095), (0.008, 0.024, 0.0135), trim, seg=14, rows=8, outline=0.6)]
    if level == 1:  # one long grey barrel
        parts += [pipe(-0.28, -0.53, 0.094, 0.0145, grey), tube([(0, -0.52, 0.094, 0.026), (0, -0.565, 0.094, 0.021), (0, -0.59, 0.094, 0.013)], body, seg=16, steps=2, round_ends=False), blob((0, -0.59, 0.094), (0.0095, 0.004, 0.0095), '#3b5d7a', seg=12, rows=6, outline=0)]
    if level == 2:  # two barrels and a bottle of water below
        parts += [q for k in (1, -1) for q in (pipe(-0.28, -0.55, 0.094, 0.0145, grey, x=0.021 * k), pipe(-0.53, -0.595, 0.094, 0.023, trim, 0.017, x=0.021 * k))] + [box((0, -0.42, 0.094), (0.09, 0.03, 0.045), dark, bevel=0.008)]
        parts += [tube([(0.06 * k, 0.03, 0.05, 0.03), (0.06 * k, -0.11, 0.05, 0.03)], '#8fe4fb', seg=16, steps=3) for k in (1, -1)] + [ring_at(0.06 * k, y, 0.05, 0.031, 0.007, trim) for k in (1, -1) for y in (0.0, -0.08)]
    if level == 3:  # three barrels, a glowing tank and fins
        for i in range(3):
            a = TAU * i / 3 + math.pi / 2
            x, z = 0.03 * math.cos(a), 0.094 + 0.03 * math.sin(a)
            parts += [pipe(-0.27, -0.58, z, 0.0165, STEEL_LIGHT, x=x), pipe(-0.56, -0.62, z, 0.023, GOLD, 0.019, x=x), blob((x, -0.62, z), (0.014, 0.006, 0.014), GLOW, seg=12, rows=6, outline=0)]
        parts += band(-0.36, 0.094, 0.05, 0.03, IRON, out=1.06) + band(-0.49, 0.094, 0.05, 0.03, GOLD, studs=6, out=1.06)
        parts += [fin(0.042 * k, 0.03, 0.1, 0.13, 0.085, GOLD, k) for k in (1, -1)] + [tube([(0.062 * k, 0.03, 0.05, 0.034), (0.062 * k, -0.13, 0.05, 0.034)], GLOW, seg=16, steps=3) for k in (1, -1)] + [ring_at(0.062 * k, y, 0.05, 0.036, 0.008, GOLD) for k in (1, -1) for y in (0.0, -0.1)]
    glass = {1: '#c5ecfa', 2: '#9be6fb', 3: '#ff7a8f'}[level]  # the sight
    parts += [pipe(0.045, -0.085, 0.178, 0.0195, '#bfe6f7' if level < 3 else IRON), pipe(0.075, 0.035, 0.178, 0.027, trim), pipe(-0.08, -0.125, 0.178, 0.028, trim), blob((0, -0.126, 0.178), (0.021, 0.006, 0.021), glass, seg=16, rows=6, outline=0), blob((0, 0.076, 0.178), (0.02, 0.005, 0.02), glass, seg=16, rows=6, outline=0)]
    parts += [box((0, y, 0.147), (0.02, 0.02, 0.05), dark, bevel=0.004, outline=0.6) for y in (0.02, -0.065)] + [hoop((0, y, 0.178), 0.0205, 0.005, dark, axis='y', outline=0.5) for y in (0.02, -0.065)]
    return parts


# ---- the ruler ----------------------------------------------------------------------------------------------------

def ruler(level=1):
    wood, side, mark = {1: ('#f2bf66', '#c98d42', '#6d4520'), 2: ('#cfdae6', '#8ea2b8', '#2f4668'), 3: ('#6fe3f0', '#37b0cf', '#ffffff')}[level]
    long, wide = {1: (0.78, 0.062), 2: (0.84, 0.074), 3: (0.94, 0.088)}[level]
    cy, thick = 0.1 - long / 2, 0.018
    parts = [box((0, cy, 0), (thick, long, wide), wood, bevel=0.003)]
    n = 40 if level < 3 else 36
    for k in (1, -1):
        x = (thick / 2 + 0.0006) * k
        for i in range(1, n):
            y = 0.1 - long * i / n
            deep = wide * (0.42 if i % 5 == 0 else 0.22)
            parts.append(box((x, y, wide / 2 - 0.003 - deep / 2), (0.0016, 0.0042 if i % 5 == 0 else 0.003, deep), mark, bevel=0, outline=0))
        parts.append(box((x, cy, -wide / 2 + 0.006), (0.0016, long * 0.985, 0.005), side, bevel=0, outline=0))
    if level == 1:
        parts.append(hoop((0, 0.075, 0), 0.0105, 0.003, side, axis='x', outline=0))
    if level == 2:  # gold corners and a red grip
        parts += [box((0, y, 0), (thick + 0.012, 0.05, wide + 0.014), GOLD, bevel=0.005) for y in (0.085, 0.085 - long + 0.03)] + [box((0, -0.0, 0), (thick + 0.012, 0.1, wide + 0.008), '#d8464f', bevel=0.008)]
        parts += [rivet(((thick / 2 + 0.006) * k, 0.085 - long + 0.03, 0), 0.01, STEEL_LIGHT, 0.6) for k in (1, -1)]
    if level == 3:  # a half round protractor as a guard, light along the edge
        parts += [box((0, -0.0, 0), (thick + 0.014, 0.12, wide * 0.72), '#7a3fa0', bevel=0.008), box((0, 0.1 - long, 0), (thick + 0.014, 0.05, wide + 0.02), GOLD, bevel=0.006), knob((0, 0.115, 0), 0.03)]
        arc = [(0, -0.085 - 0.12 * math.sin(a), 0.14 * math.cos(a), 0.0135) for a in (math.pi * i / 14 for i in range(15))]
        parts += [tube(arc, GOLD, seg=10, steps=1, outline=0.9), tube([(0, -0.085, 0.14, 0.0135), (0, -0.085, -0.14, 0.0135)], GOLD, seg=10, steps=1, outline=0.9)]
        parts += [tube([(0, -0.085 - 0.108 * math.sin(a), 0.125 * math.cos(a), 0.004), (0, -0.085 - 0.082 * math.sin(a), 0.095 * math.cos(a), 0.004)], '#fff3c4', seg=6, steps=1, outline=0) for a in (math.pi * i / 10 for i in range(1, 10))]
        parts += [star((0, 0, 0), 0.05, '#ffe27a', depth=0.05, points=4, inner=0.42).turn(0, 0, math.pi / 2).move(0, 0.1 - long, 0)]
    return parts


# ---- chalk --------------------------------------------------------------------------------------------------------

def stick(color, x=0.0, z=0.0, y=0.0, long=0.24, r=0.027, paper=None):
    parts = [tube([(x, y + 0.07, z, r), (x, y - long + 0.07, z, r * 0.9)], color, seg=18, steps=2, round_ends=False), blob((x, y - long + 0.07, z), (r * 0.78, 0.008, r * 0.78), '#ffffff', seg=16, rows=6, outline=0)]
    if paper:
        parts.append(tube([(x, y + 0.055, z, r * 1.14), (x, y - 0.045, z, r * 1.12)], paper, seg=18, steps=2, round_ends=False))
    return parts


def chalk(level=1):
    if level == 1:
        return stick('#fffdf6', paper='#e2616d') + [hoop((0, y, 0), 0.0312, 0.0025, '#ffffff', axis='y', outline=0) for y in (0.03, -0.02)]
    if level == 2:  # three colours in one holder
        return [q for i, c in enumerate(('#fffdf6', '#ffe06a', '#ff9fc0')) for q in stick(c, 0.026 * math.cos(TAU * i / 3 + 0.5), 0.026 * math.sin(TAU * i / 3 + 0.5), 0, 0.27, 0.024)] + band(0.03, 0, 0.056, 0.03, GOLD, out=1.04) + band(-0.05, 0, 0.056, 0.03, '#3f8f5f', out=1.04)
    parts = [q for i, c in enumerate(('#ff8f8f', '#ffc66a', '#fff08a', '#9be8a4', '#8fd0ff', '#d4a6ff')) for q in stick(c, 0.045 * math.cos(TAU * i / 6), 0.045 * math.sin(TAU * i / 6), 0, 0.27 + 0.02 * (i % 2), 0.023)]
    return parts + stick('#ffffff', 0, 0, -0.02, 0.33, 0.026) + band(0.03, 0, 0.074, 0.034, GOLD, studs=8, out=1.05) + band(-0.07, 0, 0.074, 0.02, GLOW, out=1.05) + [star((0, 0, 0), 0.05, '#ffe27a', depth=0.02, points=5, inner=0.5).move(0, -0.288, 0)]


MODELS = {
    'slugger': thing('slugger', 'Wooden bat of the teacher', Bat=slugger), **levels('slugger', 'Wooden bat of the teacher', 3, Bat=slugger),
    'squirter': thing('squirter', 'Toy water rifle', 0.4, Rifle=squirter), **levels('squirter', 'Toy water rifle', 3, 0.5, Rifle=squirter),
    'ruler': thing('ruler', 'Long wooden ruler', Ruler=ruler), **levels('ruler', 'Long ruler', 3, 0.5, Ruler=ruler),
    'chalk': thing('chalk', 'Stick of chalk', 0.15, Chalk=chalk), **levels('chalk', 'Chalk', 3, 0.3, Chalk=chalk),
}
