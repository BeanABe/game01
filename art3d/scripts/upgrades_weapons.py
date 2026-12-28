# Author: Vu Le Minh
"""Upgrades of everything Bean, Be, Dad and Mom hold. The plain weapon is the first level.

The kids' weapons go up to `-4` (the game has three upgrades), those of the parents to `-3`.
Every one keeps the grip at the origin, points to -Y and has up at +Z, so it fits the same hands.
"""
import weapons as w
from armor import *  # noqa: F403
from kit import Part
from weapons import handle, ring, shine, thing, trigger


def knob(p, r, color=GOLD):
    return blob(p, (r, r, r), color, seg=12, rows=8, outline=0.6)


def fin(x, y, z, long, high, color, k=1):
    """A swept fin on the side of a barrel, pointing out to side k."""
    return prism([(0, -long / 2), (0, long / 2), (high * 0.8, long * 0.62), (high, long * 0.3)], -0.006, 0.006, color, bevel=0.004, outline=0.8).turn(math.pi / 2).bend(lambda a, b, c: (x + a * k, y + b, z + c))


def scope(y, z, color, lens=GLOW):
    return [pipe(y + 0.05, y - 0.05, z, 0.019, color), pipe(y - 0.045, y - 0.065, z, 0.025, color), blob((0, y - 0.066, z), (0.02, 0.008, 0.02), lens, seg=12, rows=6, outline=0), box((0, y, z - 0.024), (0.014, 0.04, 0.025), IRON, bevel=0.003, outline=0.5)]


# ---- water blaster -----------------------------------------------------------------------------------

def blaster(level):
    blue, sky, trim = {2: ('#2f7bc8', '#8fe0fb', '#ffab2e'), 3: ('#2b5fae', '#7fd8fa', '#f2572f'), 4: ('#27467f', '#6ef0ff', GOLD)}[level]
    parts = [handle(trim), *trigger(blue, trim), tube([(0, 0.1, 0.085, 0.045), (0, 0, 0.09, 0.056), (0, -0.12, 0.09, 0.052)], blue, seg=18, steps=4), blob((0, 0.14, 0.11), (0.046, 0.046, 0.052), '#f4f1e6')]
    if level == 2:  # a longer barrel, a big tank and fins
        parts += [pipe(-0.1, -0.29, 0.092, 0.036, blue), pipe(-0.27, -0.33, 0.092, 0.036, trim, 0.05), blob((0, -0.333, 0.092), (0.036, 0.012, 0.036), '#7d4014', outline=0), tube([(0, 0.08, 0.195, 0.058), (0, -0.11, 0.195, 0.058)], sky, seg=20, steps=4), ring(0.03, 0.195, 0.06, 0.011, trim), ring(-0.06, 0.195, 0.06, 0.011, trim)]
        parts += [fin(0.045 * k, 0.03, 0.09, 0.11, 0.06, trim, k) for k in (1, -1)] + [pipe(-0.09, -0.25, 0.038, 0.024, trim)]
    if level == 3:  # two barrels, two tanks and a sight
        for k in (1, -1):
            parts += [pipe(-0.08, -0.32, 0.09, 0.03, STEEL_LIGHT, x=0.036 * k), pipe(-0.3, -0.36, 0.09, 0.031, trim, 0.043, x=0.036 * k), blob((0.036 * k, -0.362, 0.09), (0.03, 0.01, 0.03), '#5f1d10', outline=0), tube([(0.05 * k, 0.09, 0.185, 0.045), (0.05 * k, -0.1, 0.185, 0.045)], sky, seg=18, steps=4), shine([(0.066 * k, 0.05, 0.221), (0.066 * k, -0.05, 0.221)])]
            parts += [ring_at(0.05 * k, y, 0.185, 0.046, 0.01, trim) for y in (0.04, -0.05)] + [fin(0.05 * k, 0.05, 0.09, 0.1, 0.055, trim, k)]
        parts += [box((0, -0.2, 0.09), (0.15, 0.035, 0.085), IRON, bevel=0.012)] + scope(-0.02, 0.255, IRON) + [pipe(-0.08, -0.22, 0.034, 0.027, trim)]
    if level == 4:  # four barrels in a ring and a round tank that glows
        for i in range(4):
            a = TAU * i / 4 + TAU / 8
            x, z = 0.04 * math.cos(a), 0.095 + 0.04 * math.sin(a)
            parts += [pipe(-0.08, -0.37, z, 0.025, STEEL_LIGHT, x=x), pipe(-0.36, -0.395, z, 0.029, GOLD, x=x), blob((x, -0.396, z), (0.02, 0.008, 0.02), GLOW, outline=0)]
        parts += [p for y in (-0.12, -0.24, -0.34) for p in band(y, 0.095, 0.07, 0.028, IRON if y != -0.24 else GOLD, studs=0, out=1.05)]
        parts += [can(0, 0.0, 0.14, 0.175, 0.055, 0.065, IRON, seg=20, bevel=0.008), *orb((0, 0.0, 0.235), 0.08), hoop((0, 0, 0.235), 0.083, 0.011, GOLD, seg=28), hoop((0, 0, 0.235), 0.083, 0.011, GOLD, axis='x', seg=28), knob((0, 0, 0.322), 0.017)]
        parts += [p for k in (1, -1) for p in at(plate(0.13, 0.075, blue, trim=GOLD, thick=0.014, cut=0.02), 0.052 * k, 0.03, 0.09, 90 * k)] + [fin(0.05 * k, 0.1, 0.12, 0.12, 0.1, GOLD, k) for k in (1, -1)] + [pipe(-0.09, -0.24, 0.015, 0.026, IRON)]
    return parts


def ring_at(x, y, z, r, wide, color):
    return hoop((x, y, z), r, wide, color, axis='y', outline=0.8, seg=20)


# ---- marble shooter ------------------------------------------------------------------------------------

MARBLES = ('#f26a6a', '#6cc95b', '#62b4ea', '#ffd34a', '#b48be0')


def marbles_in(cx, cy, cz, r, n=8, size=0.022, seed=0.0):
    return [blob((cx + r * math.cos(a), cy + r * math.sin(a), cz + 0.01 * (i % 2)), (size,) * 3, MARBLES[i % 5], seg=12, rows=8, outline=0.5) for i, a in enumerate(TAU * j / n + seed for j in range(n))]


def marble(level):
    yellow, red = {2: ('#ffc02e', '#e0423f'), 3: ('#f59a2a', '#b8323d'), 4: ('#4a5264', '#d6383f')}[level]
    parts = [handle(red), *trigger(yellow, red), tube([(0, 0.09, 0.09, 0.052), (0, 0.02, 0.094, 0.064), (0, -0.08, 0.092, 0.058)], yellow, seg=18, steps=4), pipe(0.08, 0.135, 0.09, 0.046, red, 0.034)]
    if level == 2:  # an open funnel full of marbles
        parts += [pipe(-0.06, -0.27, 0.09, 0.044, yellow, 0.04), pipe(-0.26, -0.31, 0.09, 0.052, red), blob((0, -0.312, 0.09), (0.034, 0.012, 0.034), '#5c171b', outline=0)]
        parts += [can(0, 0, 0.14, 0.17, 0.035, 0.035, red, seg=16), can(0, 0, 0.165, 0.225, 0.035, 0.078, yellow, seg=24, bevel=0.006), hoop((0, 0, 0.226), 0.077, 0.009, red)] + marbles_in(0, 0, 0.23, 0.045, 7) + [blob((0, 0, 0.245), (0.024,) * 3, '#ffd34a', seg=12, rows=8, outline=0.5)]
    if level == 3:  # a drum below and two barrels
        parts += [pipe(-0.06, -0.31, 0.09, 0.032, STEEL_LIGHT, x=0.036 * k) for k in (1, -1)] + [pipe(-0.3, -0.35, 0.09, 0.041, red, x=0.036 * k) for k in (1, -1)] + [blob((0.036 * k, -0.352, 0.09), (0.027, 0.01, 0.027), '#4a1216', outline=0) for k in (1, -1)]
        parts += [box((0, -0.19, 0.09), (0.155, 0.04, 0.09), IRON, bevel=0.012), pipe(-0.075, -0.17, 0.0, 0.078, red), pipe(-0.165, -0.178, 0.0, 0.062, '#ffe9b8'), pipe(-0.176, -0.19, 0, 0.018, IRON)]
        parts += [blob((0.042 * math.cos(a), -0.186, 0.042 * math.sin(a)), (0.017, 0.012, 0.017), MARBLES[i % 5], seg=10, rows=8, outline=0.4) for i, a in enumerate(TAU * j / 6 for j in range(6))]
        parts += scope(0.0, 0.18, IRON, '#ffd34a') + [fin(0.055 * k, 0.05, 0.1, 0.1, 0.05, red, k) for k in (1, -1)]
    if level == 4:  # six barrels that turn, with a drum on each side
        for i in range(6):
            a = TAU * i / 6
            parts.append(pipe(-0.08, -0.38, 0.095 + 0.048 * math.sin(a), 0.021, STEEL_LIGHT, x=0.048 * math.cos(a)))
        parts += [p for y, c in ((-0.13, IRON), (-0.25, GOLD), (-0.36, red)) for p in band(y, 0.095, 0.07, 0.032, c, out=1.08)] + [blob((0.048 * math.cos(TAU * i / 6), -0.383, 0.095 + 0.048 * math.sin(TAU * i / 6)), (0.014, 0.006, 0.014), '#23272f', outline=0) for i in range(6)]
        for k in (1, -1):
            drum = [can(0, 0, 0, 0.05, 0.072, 0.072, red, seg=24, bevel=0.008), can(0, 0, 0.045, 0.058, 0.056, 0.056, '#ffe9b8', seg=22, bevel=0.003, outline=0.4), can(0, 0, 0.05, 0.075, 0.018, 0.016, GOLD, seg=12, bevel=0.004)] + [p.move(0, 0, 0) for p in marbles_in(0, 0, 0.058, 0.038, 6, 0.014)]
            parts += [p.turn(0, math.pi / 2 * k).move(0.056 * k, 0.0, 0.1) for p in drum]
        parts += [star((0, 0, 0), 0.05, GOLD, depth=0.02).turn(-0.35).move(0, 0.03, 0.185), pipe(-0.08, -0.2, 0.0, 0.028, red)]
    return parts


# ---- bubble gun ---------------------------------------------------------------------------------------------

def bubble(level):
    mint, pink, soap = {2: ('#74d8c6', '#f58fbb', '#b99af0'), 3: ('#6fb8f0', '#ff86c0', '#a9f0ff'), 4: ('#a583ee', GOLD, '#ffc4ec')}[level]
    parts = [handle(pink), *trigger(mint, pink), tube([(0, 0.09, 0.1, 0.044), (0, 0.01, 0.105, 0.066), (0, -0.09, 0.105, 0.064)], mint, seg=20, steps=4), blob((0, 0.125, 0.105), (0.03,) * 3, pink, seg=14, rows=8)]
    jar = lambda x, z, c: [can(x, 0.0, z, z + 0.09, 0.036, 0.036, c, seg=18, bevel=0.014), can(x, 0, z + 0.082, z + 0.108, 0.026, 0.024, pink, seg=16, bevel=0.005), shine([(x + 0.016, -0.031, z + 0.025), (x + 0.016, -0.031, z + 0.065)], 0.005)]
    if level == 2:  # a wide trumpet
        parts += [tube([(0, -0.08, 0.105, 0.058), (0, -0.17, 0.105, 0.066), (0, -0.23, 0.105, 0.098)], mint, seg=26, steps=5, round_ends=False), ring(-0.235, 0.105, 0.097, 0.02, pink), blob((0, -0.24, 0.105), (0.088, 0.045, 0.088), soap, outline=0), shine([(-0.045, -0.272, 0.14), (-0.02, -0.28, 0.155)], 0.008)] + jar(0, 0.16, soap)
    if level == 3:  # three rings blow at once
        parts += [pipe(-0.08, -0.17, 0.105, 0.062, pink, 0.07)]
        for i in range(3):
            a = TAU * i / 3 + TAU / 4
            x, z = 0.075 * math.cos(a), 0.105 + 0.075 * math.sin(a)
            parts += [tube([(x * 0.4, -0.15, 0.105 + (z - 0.105) * 0.4, 0.034), (x, -0.215, z, 0.05)], mint, seg=16, steps=2, round_ends=False), hoop((x, -0.232, z), 0.056, 0.014, pink, axis='y', seg=24), blob((x, -0.236, z), (0.05, 0.03, 0.05), soap, seg=18, rows=10, outline=0), blob((x - 0.018, -0.262, z + 0.02), (0.01, 0.006, 0.012), '#ffffff', seg=8, rows=6, outline=0)]
        parts += [p for k in (1, -1) for p in jar(0.058 * k, 0.14, soap)]
    if level == 4:  # a golden flower with a pearl and wings
        petals = []
        for i in range(8):
            a = TAU * i / 8
            c, s = math.cos(a), math.sin(a)
            petals.append(tube([(0.04 * c, -0.14, 0.105 + 0.04 * s, 0.03), (0.085 * c, -0.2, 0.105 + 0.085 * s, 0.046), (0.15 * c, -0.235, 0.105 + 0.15 * s, 0.03), (0.168 * c, -0.225, 0.105 + 0.168 * s, 0.006)], (mint, '#c9b0ff')[i % 2], seg=12, flat=0.35, side=(-s, 0, c), steps=4))
        parts += petals + [ring(-0.2, 0.105, 0.066, 0.02, GOLD), blob((0, -0.215, 0.105), (0.06, 0.055, 0.06), soap, outline=0.5), shine([(-0.03, -0.258, 0.128), (-0.01, -0.268, 0.138)], 0.007)] + [p for k in (1, -1) for p in jar(0.062 * k, 0.13, soap)] + jar(0, 0.165, '#8fe8ff')
        for k in (1, -1):
            parts += [tube([(0.055 * k, 0.03, 0.1 - 0.015 * i, 0.012), ((0.09 + 0.02 * (2 - i)) * k, 0.07, 0.13 - 0.03 * i, 0.026), ((0.13 + 0.03 * (2 - i)) * k, 0.13, 0.17 - 0.045 * i, 0.005)], '#fff7fb', seg=10, flat=0.35, side=(0, 0, 1), steps=4, outline=0.8) for i in range(3)]
        parts.append(star((0, 0, 0), 0.04, GOLD, depth=0.018).move(0, 0.0, 0.305))
    return parts


# ---- bow --------------------------------------------------------------------------------------------------------

BOW_TIP = {2: (0.12, 0.325), 3: (0.13, 0.33), 4: (0.15, 0.385)}


def bow(level):
    limb, grip = {2: ('#b06b35', '#e8553a'), 3: (IRON, '#3f8fe0'), 4: (GOLD, '#d6383f')}[level]
    y, z = BOW_TIP[level]
    half = {2: [(-0.03, z + 0.03, 0.009), (y + 0.005, z - 0.005, 0.014), (0.085, 0.25, 0.018), (0.02, 0.15, 0.023)], 3: [(y, z - 0.01, 0.014), (0.07, 0.255, 0.024), (-0.005, 0.15, 0.029)], 4: [(0.02, z + 0.07, 0.006), (y + 0.012, z + 0.01, 0.015), (0.115, 0.3, 0.021), (0.02, 0.17, 0.028)]}[level]
    if level == 2:
        half[0] = (0.07, z + 0.035, 0.009)
    way = [(0, a, b, r) for a, b, r in half] + [(0, 0, 0.04, 0.027), (0, 0, -0.04, 0.027)] + [(0, a, -b, r) for a, b, r in half[::-1]]
    parts = [tube(way, limb, seg=12, flat=0.8 if level == 3 else 1, side=(0, 1, 0)), pipe(0.0, 0.0001, 0, 0.001, limb)][:1] + [tube([(0, 0, 0.06, 0.033), (0, 0, -0.06, 0.033)], grip, steps=2, round_ends=False)]
    parts += [hoop((0, 0, s), 0.033, 0.008, GOLD if level != 4 else IRON) for s in (0.064, -0.064)]
    if level == 2:  # wrapped with leather and tipped with steel
        parts += [tube([(0, 0.018 + 0.03 * i, k * (0.13 + 0.035 * i), 0.029), (0, 0.026 + 0.03 * i, k * (0.145 + 0.035 * i), 0.028)], '#e8553a', steps=1, round_ends=False) for k in (1, -1) for i in range(2)] + [knob((0, 0.07, k * (z + 0.038)), 0.017, STEEL_LIGHT) for k in (1, -1)]
        parts += cone((0, -0.02, 0.08), (0, -1, 0.3), 0.017, 0.055) + cone((0, -0.02, -0.08), (0, -1, -0.3), 0.017, 0.055)
    if level == 3:  # wheels at both ends, steel plates and a sight
        for k in (1, -1):
            parts += [can(0, 0, -0.012, 0.012, 0.042, 0.042, STEEL_LIGHT, seg=22, bevel=0.004).turn(0, math.pi / 2).move(0, y, k * z), can(0, 0, -0.017, 0.017, 0.016, 0.016, GOLD, seg=12, bevel=0.003).turn(0, math.pi / 2).move(0, y, k * z)]
            parts += [box((0, 0, 0), (0.05, 0.014, 0.1), STEEL, bevel=0.008).turn(-0.62 * k).move(0, 0.008, k * 0.2), rivet((0.02, 0.01, k * 0.19), 0.007), rivet((-0.02, 0.01, k * 0.19), 0.007)]
            parts += cone((0, -0.024, 0.085 * k), (0, -1, 0.25 * k), 0.02, 0.07)
        parts += [beam((0, -0.02, 0.05), (0.05, -0.05, 0.06), 0.012, 0.012, IRON), hoop((0.062, -0.052, 0.06), 0.02, 0.005, GOLD, axis='y'), blob((0.062, -0.052, 0.06), (0.006,) * 3, RED, seg=8, rows=6, outline=0), tube([(0, -0.03, -0.1, 0.012), (0, -0.16, -0.1, 0.012)], STEEL_LIGHT, seg=10, steps=1), knob((0, -0.17, -0.1), 0.02, IRON)]
    if level == 4:  # golden wings around a blue crystal
        for k in (1, -1):
            for i in range(3):
                parts.append(tube([(0, 0.0, k * (0.075 + 0.02 * i), 0.012), (0, -0.075 - 0.01 * i, k * (0.115 + 0.045 * i), 0.026), (0, -0.115 + 0.02 * i, k * (0.19 + 0.06 * i), 0.004)], '#fff6e4' if i % 2 else '#ffe08a', seg=10, flat=0.35, side=(0, 0, 1), steps=4, outline=0.8))
            parts += [crystal((0, 0.055, k * 0.23), (0, -0.02, k * 0.31), 0.02, GLOW), hoop((0, 0.075, k * 0.255), 0.026, 0.007, '#d6383f')]
        parts += [crystal((0, -0.02, 0), (0, -0.115, 0), 0.026, GLOW), hoop((0, -0.032, 0), 0.03, 0.008, GOLD_DARK, axis='y')]
    return parts


# ---- bat ------------------------------------------------------------------------------------------------------------

def bat(level):
    tape = {2: '#e8553a', 3: '#3d4454', 4: '#7a2f8f'}[level]
    parts = [pipe(0.05, -0.1, 0, 0.0225, tape), blob((0, 0.065, 0), (0.034, 0.02, 0.034), {2: w.WOOD_DARK, 3: IRON, 4: GOLD}[level])] + [hoop((0, y, 0), 0.0228, 0.003, '#ffffff' if level == 2 else GOLD_DARK, axis='y', outline=0) for y in (0.03, 0.005, -0.02, -0.045, -0.07)]
    body = lambda c, k: tube([(0, -0.08, 0, 0.018), (0, -0.17, 0, 0.027 * k), (0, -0.3, 0, 0.047 * k), (0, -0.45, 0, 0.053 * k), (0, -0.5, 0, 0.047 * k)], c, seg=20)
    if level == 2:  # steel bands with studs
        parts += [body(w.WOOD, 1.08)] + [p for y, r in ((-0.27, 0.046), (-0.36, 0.0535), (-0.45, 0.0575)) for p in band(y, 0, r, 0.032, STEEL, studs=8, out=1.06)]
    if level == 3:  # a steel club with rubber bumpers
        parts += [body(STEEL, 1.22), *band(-0.21, 0, 0.042, 0.03, GOLD, out=1.1), *band(-0.5, 0, 0.062, 0.03, IRON, out=1.06)]
        for j, y in enumerate((-0.29, -0.365, -0.44)):
            for i in range(5):
                a = TAU * i / 5 + 0.6 * j
                c, s = math.cos(a), math.sin(a)
                parts += cone((0.05 * c, y, 0.05 * s), (c, -0.1, s), 0.018, 0.052)
    if level == 4:  # a storm bat: glowing rings, golden crown, bolts
        parts += [body('#5b3fa8', 1.3), *band(-0.19, 0, 0.04, 0.034, GOLD, studs=6), *band(-0.29, 0, 0.058, 0.02, GLOW, out=1.07), *band(-0.37, 0, 0.067, 0.02, GLOW, out=1.06), *band(-0.46, 0, 0.069, 0.05, GOLD, studs=8, out=1.06)]
        for i in range(6):
            a = TAU * i / 6
            c, s = math.cos(a), math.sin(a)
            parts += cone((0.052 * c, -0.49, 0.052 * s), (0.55 * c, -1, 0.55 * s), 0.02, 0.075, GOLD, GLOW)
        bolt = [(0.0, 0.05), (0.032, 0.05), (0.014, 0.012), (0.034, 0.012), (-0.012, -0.06), (0.0, -0.01), (-0.022, -0.01)]
        parts += [prism(bolt[::-1], -0.07, 0.07, WARN, bevel=0.003, outline=0.8).turn(math.pi / 2).turn(0, math.pi / 2 * k).move(0, -0.33, 0) for k in (0, 1)] + orb((0, -0.545, 0), 0.034)
    return parts


# ---- radish -----------------------------------------------------------------------------------------------------------

def radish(level):
    white, neck, leaf = {2: ('#fdf8e8', '#b8dc84', '#4fa84a'), 3: ('#e58bb8', '#8e3f86', '#3f9a56'), 4: ('#ffe9a0', '#f2bb3f', '#5bc46a')}[level]
    k = {2: 1.1, 3: 1.16, 4: 1.24}[level]
    skin = lambda x, y, z: neck if y > -0.115 else white
    parts = [tube([(0, -0.05, 0, 0.045), (0, -0.1, 0, 0.078 * k), (0, -0.21, 0, 0.09 * k), (0, -0.35, 0, 0.072 * k), (0, -0.46, 0, 0.036 * k), (0, -0.54, 0.02, 0.008)], skin, seg=22), tube([(0, 0.03, 0, 0.023), (0, -0.05, 0, 0.03)], leaf, steps=2)]
    for i in range(4 + level):  # a bigger head of leaves with every level
        a = TAU * i / (4 + level) + 0.3
        dx, dz, up = math.cos(a), math.sin(a), 0.75 + 0.25 * (i % 2)
        parts.append(tube([(0, 0.02, 0, 0.012), (0.034 * dx, 0.085, 0.034 * dz, 0.032), (0.085 * dx, 0.155 * up + 0.01, 0.085 * dz, 0.036), (0.13 * dx, 0.19 * up, 0.13 * dz, 0.008)], leaf, flat=0.4, side=(-dz, 0, dx)))
    if level == 2:  # a belt of steel
        parts += band(-0.2, 0, 0.099, 0.045, STEEL, studs=10, out=1.04) + band(-0.33, 0, 0.083, 0.03, STEEL, studs=8, out=1.04)
    if level == 3:  # a helmet with bumpers
        parts += [tube([(0, -0.4, 0, 0.069), (0, -0.46, 0.002, 0.05), (0, -0.53, 0.016, 0.024), (0, -0.58, 0.03, 0.006)], STEEL, seg=18, steps=3), *band(-0.395, 0, 0.066, 0.03, GOLD, out=1.1), *band(-0.15, 0, 0.099, 0.03, STEEL_DARK, studs=8, out=1.04)]
        for j, y in enumerate((-0.22, -0.31)):
            for i in range(6):
                a = TAU * i / 6 + 0.5 * j
                c, s = math.cos(a), math.sin(a)
                r = (0.096, 0.086)[j]
                parts += cone((r * c, y, r * s), (c, -0.1, s), 0.02, 0.055)
    if level == 4:  # the king of radishes
        parts += [*band(-0.13, 0, 0.1, 0.04, RED, out=1.05), hoop((0, -0.11, 0), 0.107, 0.012, GOLD, axis='y'), hoop((0, -0.15, 0), 0.114, 0.012, GOLD, axis='y')]
        for i in range(6):
            a = TAU * i / 6
            c, s = math.cos(a), math.sin(a)
            parts += [crystal((0.095 * c, -0.25, 0.095 * s), (0.15 * c, -0.29, 0.15 * s), 0.024, (GLOW, PINK)[i % 2]), tube([(0.085 * c, -0.11, 0.085 * s, 0.018), (0.115 * c, -0.065, 0.115 * s, 0.012), (0.125 * c, -0.03, 0.125 * s, 0.004)], GOLD, seg=10, steps=2, outline=0.8), knob((0.126 * c, -0.024, 0.126 * s), 0.013, RED)]
        parts += [tube([(0, -0.44, 0, 0.056), (0, -0.5, 0.008, 0.036), (0, -0.6, 0.032, 0.005)], GOLD, seg=16, steps=3), *orb((0, -0.61, 0.034), 0.022)]
    return parts


# ---- tomato ------------------------------------------------------------------------------------------------------------

def tomato(level):
    def top(z, r, color=w.GREEN, n=5):
        out = [tube([(0, 0, z - 0.01, 0.011), (0.008, 0, z + 0.035, 0.01)], color, steps=2)]
        for i in range(n):
            a = TAU * i / n
            x, y = math.cos(a), math.sin(a)
            out.append(tube([(0, 0, z, 0.013), (0.42 * r * x, 0.42 * r * y, z + 0.004, 0.015), (0.85 * r * x, 0.85 * r * y, z - 0.02, 0.003)], color, flat=0.4, side=(-y, x, 0), seg=8, outline=0.5))
        return out
    if level == 2:  # a cluster of three
        parts = [tube([(0, 0, 0.1, 0.011), (0.01, 0, 0.14, 0.01)], w.GREEN, steps=2)]
        for i in range(3):
            a = TAU * i / 3 + 0.5
            x, y = 0.056 * math.cos(a), 0.056 * math.sin(a)
            parts += [blob((x, y, 0), (0.066, 0.066, 0.06), (w.RED, '#f26a3a', '#d93640')[i], p=2.2), tube([(x, y, 0.055, 0.008), (x * 0.5, y * 0.5, 0.09, 0.008), (0, 0, 0.105, 0.009)], w.GREEN, seg=8, steps=3, outline=0.6)] + [p.move(x, y, 0) for p in top(0.056, 0.05)[1:]]
        return parts
    if level == 3:  # wrapped in steel, with a fuse
        parts = [blob((0, 0, 0), (0.092, 0.092, 0.084), '#c92f3a', p=2.2), hoop((0, 0, 0), 0.094, 0.013, STEEL, flat=1.6), hoop((0, 0, 0), (0.094, 0.087), 0.011, STEEL, axis='y'), hoop((0, 0, 0), (0.094, 0.087), 0.011, STEEL, axis='x')]
        parts += [rivet((0.1 * math.cos(a), 0.1 * math.sin(a), 0), 0.013, GOLD) for a in (TAU * i / 4 for i in range(4))] + [can(0, 0, 0.075, 0.105, 0.04, 0.034, IRON, seg=16, bevel=0.006), tube([(0, 0, 0.1, 0.009), (0.012, 0, 0.135, 0.009), (0.04, 0, 0.15, 0.008)], '#e6cf9c', seg=8, steps=3, outline=0.7)]
        return parts + [star((0.052, 0, 0.158), 0.036, '#ffb62e', depth=0.02, points=7), blob((0.052, 0, 0.158), (0.013, 0.014, 0.013), '#fff3b0', seg=8, rows=6, outline=0)]
    parts = [blob((0, 0, 0), (0.1, 0.1, 0.088), '#ffb52e', p=2.2)] + top(0.088, 0.1, '#4fae5a', 6)  # a golden one with a ring of stars
    parts += [hoop((0, 0, 0), 0.148, 0.008, GLOW, seg=36).turn(0.28, 0.12), blob((-0.035, -0.08, 0.035), (0.016, 0.01, 0.022), '#fff3c4', seg=10, rows=6, outline=0)]
    for i in range(5):
        a = TAU * i / 5 + 0.3
        parts += [star((0, 0, 0), 0.03, '#fff0a0', depth=0.014).turn(0, 0, a + math.pi / 2).move(0.148 * math.cos(a), 0.148 * math.sin(a), 0).turn(0.28, 0.12)]
    for i in range(6):
        a = TAU * i / 6
        parts += cone((0.088 * math.cos(a), 0.088 * math.sin(a), -0.02), (math.cos(a), math.sin(a), -0.25), 0.017, 0.045, '#f07a2a', RED)
    return parts


# ---- Dad: racket, sword, laser lamp ----------------------------------------------------------------------------------------

def racket(level):
    cy, rx, ry = -0.52, 0.112 if level == 2 else 0.128, 0.146 if level == 2 else 0.16
    frame, wire, trim = ('#2f63b8', GLOW, STEEL_LIGHT) if level == 2 else ('#3a3f55', '#ffe45c', GOLD)
    oval = lambda k: [(rx * k * math.cos(a), cy + ry * k * math.sin(a), 0, 0.0125 if k == 1 else 0.007) for a in (TAU * i / 40 for i in range(40))]
    parts = [tube(oval(1), frame, side=(0, 0, 1), steps=0, closed=True, seg=10), tube(oval(0.89), trim, side=(0, 0, 1), steps=0, closed=True, seg=8, outline=0.5)]
    for i in range(-3, 4):
        x, y = i * rx * 0.24, i * ry * 0.24
        h, v = ry * 0.88 * math.sqrt(1 - (x / rx / 0.89) ** 2), rx * 0.88 * math.sqrt(1 - (y / ry / 0.89) ** 2)
        parts += [tube([(x, cy - h, 0, 0.0034), (x, cy + h, 0, 0.0034)], wire, steps=2, seg=6, outline=0.12), tube([(-v, cy + y, 0, 0.0034), (v, cy + y, 0, 0.0034)], wire, steps=2, seg=6, outline=0.12)]
    y1 = cy + ry
    parts += [tube([(0.055 * k, cy + ry * 0.86, 0, 0.0105), (0.02 * k, y1 + 0.035, 0, 0.0105), (0, y1 + 0.07, 0, 0.011)], frame, seg=10) for k in (1, -1)] + [pipe(y1 + 0.05, -0.09, 0, 0.0105, trim), pipe(y1 + 0.05, y1 + 0.1, 0, 0.018, frame)]
    parts += [tube([(0, -0.11, 0, 0.014), (0, -0.075, 0, 0.0205), (0, 0.08, 0, 0.0205), (0, 0.1, 0, 0.026)], w.DARK, steps=3, round_ends=False)] + [hoop((0, y, 0), 0.0205, 0.0028, wire, axis='y', outline=0) for y in (-0.05, -0.01, 0.03, 0.07)]
    if level == 2:  # its strings carry a current
        parts += [box((0, -0.155, 0), (0.045, 0.06, 0.035), frame, bevel=0.008), blob((0, -0.155, 0.02), (0.01, 0.01, 0.006), RED, seg=8, rows=6, outline=0)] + [knob((rx * math.cos(a), cy + ry * math.sin(a), 0), 0.019, STEEL_LIGHT) for a in (0.0, math.pi, -math.pi / 2)]
    else:  # lightning wings and a crown of bumpers
        for a in (-math.pi / 2 + d for d in (-1.1, -0.55, 0, 0.55, 1.1)):
            parts += cone((rx * math.cos(a), cy + ry * math.sin(a), 0), (math.cos(a), math.sin(a), 0), 0.02, 0.062, GOLD, wire)
        bolt = [(0.0, 0.0), (0.09, 0.055), (0.07, 0.015), (0.16, 0.05), (0.06, -0.04), (0.075, -0.005)]
        for k in (1, -1):
            pts = [(k * x, z) for x, z in bolt][::-k]
            parts.append(prism(pts, -0.008, 0.008, '#ffe45c', bevel=0.003).turn(math.pi / 2).move(0.015 * k, y1 + 0.06, 0))
        parts += orb((0, y1 + 0.075, 0), 0.03, '#ffe45c', '#fffbd6')
    return parts


def blade(long, back, edge, curve, colors, rows=16, start=-0.115, thick=0.007, wave=0.0):
    """A sword blade; `colors` are the edge and the back."""
    verts, faces = [], []
    for i in range(rows + 1):
        t = i / rows
        y, up = start - long * t, curve * t * t
        low = edge * (1 + wave * math.sin(t * 22))
        if t > 0.84:
            low += (back - low) * ((t - 0.84) / 0.16) ** 1.4 * 0.97
        mid = low + (back - low) * 0.45
        verts += [(0, y, up + low), (thick, y, up + mid), (thick * 0.8, y, up + back), (-thick * 0.8, y, up + back), (-thick, y, up + mid)]
    for i in range(rows):
        a = i * 5
        faces += [(a + j, a + (j + 1) % 5, a + 5 + (j + 1) % 5, a + 5 + j) for j in range(5)]
    part = Part(verts, faces + [(4, 3, 2, 1, 0), tuple(rows * 5 + j for j in range(5))], colors[1])
    part.colors = [colors[0] if i < rows * 5 and i % 5 in (0, 4) else colors[1] for i in range(len(part.faces))]
    return part


def katana(level):
    hilt, trim = ('#28407a', GOLD) if level == 2 else ('#7a1f2f', GOLD)
    parts = [tube([(0, -0.08, 0, 0.0215), (0, 0, 0, 0.0205), (0, 0.115, -0.004, 0.0215)], hilt, flat=0.8, side=(0, 0, 1), round_ends=False), tube([(0, 0.1, -0.004, 0.025), (0, 0.13, -0.005, 0.023)], trim, flat=0.8, side=(0, 0, 1), steps=2, round_ends=False)]
    parts += [prism([(0, -0.012), (0.011, 0), (0, 0.012), (-0.011, 0)], -0.0025, 0.0025, '#e8bf57', bevel=0.001, outline=0).turn(0, 0, math.pi / 2).move(0.0172 * k, y, -0.001) for y in (-0.055, -0.02, 0.015, 0.05, 0.085) for k in (1, -1)]
    if level == 2:  # wider, with a blue edge and a star guard
        parts += [blade(0.66, 0.021, -0.028, 0.06, ('#7fd8ff', '#8fa4bb')), pipe(-0.09, -0.13, 0, 0.026, trim), star((0, 0, 0), 0.066, trim, depth=0.016, points=6, inner=0.72).move(0, -0.09, 0), knob((0, 0.14, -0.005), 0.018, '#7fd8ff')]
    else:  # a storm blade between dragon wings
        parts += [blade(0.72, 0.027, -0.036, 0.085, ('#ff8a3c', '#3a4358'), wave=0.09, thick=0.009), blade(0.6, 0.014, -0.012, 0.062, ('#ffe45c', '#ffe45c'), thick=0.0105), pipe(-0.09, -0.15, 0, 0.03, trim), *orb((0, -0.085, 0), 0.034, '#ff8a3c', '#ffe9a8')]
        for k in (1, -1):
            for i in range(3):
                parts.append(tube([(0, -0.085, k * 0.02, 0.014), (0, -0.09 - 0.022 * i, k * (0.07 - 0.008 * i), 0.018), (0, -0.075 - 0.055 * i, k * (0.115 - 0.014 * i), 0.004)], trim if i % 2 == 0 else '#ffd97a', seg=10, flat=0.45, side=(0, 1, 0), steps=3, outline=0.8))
        parts += [knob((0, 0.145, -0.005), 0.024, trim), *[tube([(0, 0.15, -0.01, 0.006), (0.01 * k, 0.17, -0.05, 0.007), (0.02 * k, 0.165, -0.1, 0.01), (0.02 * k, 0.165, -0.12, 0.003)], RED, seg=8, steps=3, outline=0.7) for k in (1, -1)]]
    return parts


def laser_lamp(level):
    grey, teal, glow = ('#4f6f9a', '#33496b', GLOW) if level == 2 else ('#454b5c', '#2d3240', '#ff5a7a')
    parts = [handle(teal, 0.07), *trigger(teal, glow), blob((0, 0.022, -0.06), (0.036, 0.034, 0.016), IRON, p=3), tube([(0, 0.11, 0.1, 0.046), (0, 0.08, 0.1, 0.058), (0, -0.1, 0.1, 0.058)], grey, seg=22, steps=3, round_ends=False), pipe(0.1, 0.13, 0.1, 0.038, glow)]
    parts += [p for y in (0.05, 0.015, -0.02, -0.055) for p in band(y, 0.1, 0.058, 0.014, teal, out=1.14)]  # cooling ribs
    if level == 2:  # three lenses
        parts += [pipe(-0.09, -0.15, 0.1, 0.06, teal, 0.085), pipe(-0.145, -0.17, 0.1, 0.088, STEEL_LIGHT)]
        for i in range(3):
            a = TAU * i / 3 + TAU / 4
            x, z = 0.045 * math.cos(a), 0.1 + 0.045 * math.sin(a)
            parts += [pipe(-0.16, -0.235, z, 0.036, teal, 0.042, x=x), hoop((x, -0.236, z), 0.039, 0.008, STEEL_LIGHT, axis='y'), blob((x, -0.236, z), (0.034, 0.014, 0.034), glow, outline=0), blob((x, -0.245, z), (0.018, 0.009, 0.018), GLOW_PALE, seg=12, rows=8, outline=0)]
        parts += scope(0.0, 0.195, IRON, '#ff5a7a')
    else:  # a dish with four prongs around a burning core
        parts += [pipe(-0.09, -0.14, 0.1, 0.062, teal, 0.075), tube([(0, -0.13, 0.1, 0.07), (0, -0.17, 0.1, 0.108), (0, -0.2, 0.1, 0.122)], grey, seg=28, steps=3, round_ends=False), ring(-0.202, 0.1, 0.12, 0.014, GOLD), blob((0, -0.2, 0.1), (0.108, 0.03, 0.108), '#5a1f38', seg=26, rows=10, outline=0)]
        for i in range(4):
            a = TAU * i / 4 + TAU / 8
            c, s = math.cos(a), math.sin(a)
            parts.append(tube([(0.115 * c, -0.19, 0.1 + 0.115 * s, 0.014), (0.12 * c, -0.27, 0.1 + 0.12 * s, 0.013), (0.055 * c, -0.325, 0.1 + 0.055 * s, 0.005)], GOLD, seg=10, steps=4))
        parts += orb((0, -0.265, 0.1), 0.05, glow, '#ffe0e8') + [tube([(0.062 * k, 0.06, 0.12, 0.012), (0.075 * k, -0.05, 0.13, 0.012), (0.08 * k, -0.15, 0.13, 0.012)], glow, seg=10, steps=3, outline=0.6) for k in (1, -1)]
        parts += [fin(0.05 * k, 0.09, 0.12, 0.11, 0.07, GOLD, k) for k in (1, -1)]
    return parts


# ---- Mom: pan, fire staff, ice staff --------------------------------------------------------------------------------------------

def pan(level):
    iron, inside, edge = ('#3f4654', '#6a7180', STEEL_LIGHT) if level == 2 else ('#8a3440', '#ffcf5a', GOLD)
    r = 0.165 if level == 2 else 0.19
    cy = -0.19 - r
    parts = [loft([(-0.016, 0, cy, r * 0.76, r * 0.76), (-0.01, 0, cy, r * 0.8, r * 0.8), (0.05, 0, cy, r, r), (0.056, 0, cy, r, r), (0.055, 0, cy, r * 0.93, r * 0.93), (0.008, 0, cy, r * 0.77, r * 0.77), (0.0065, 0, cy, r * 0.7, r * 0.7), (0.006, 0, cy, r * 0.3, r * 0.3)], lambda x, y, z: inside if math.hypot(x, y - cy) < r * 0.75 and z > 0 else iron, seg=44)]
    parts += [hoop((0, cy, 0.053), r * 0.97, 0.0095, edge, outline=0.8, seg=36), tube([(0, cy + r * 0.92, 0.042, 0.034), (0, cy + r + 0.035, 0.04, 0.021), (0, -0.1, 0.03, 0.016), (0, -0.05, 0.012, 0.0195), (0, 0.085, 0, 0.0235)], iron if level == 2 else GOLD_DARK, flat=0.65, seg=14)]
    n = 8 if level == 2 else 12
    for i in range(n):  # bumpers around the rim
        a = TAU * (i + 0.5) / n + math.pi / 2
        if abs(((a - math.pi / 2 + math.pi) % TAU) - math.pi) > 0.3:
            c, s = math.cos(a), math.sin(a)
            parts += [rivet((r * 1.02 * c, cy + r * 1.02 * s, 0.03), 0.017, STEEL_LIGHT)] if level == 2 else cone((r * 0.97 * c, cy + r * 0.97 * s, 0.03), (c, s, 0.1), 0.023, 0.06, GOLD, RED)
    if level == 2:
        parts += [tube([(0.1 * math.cos(a), cy + 0.1 * math.sin(a), 0.009, 0.004) for a in (0.5, 0.8, 1.1, 1.4)], '#aab2c0', seg=6, outline=0), *[p.move(0, -0.13, 0.0) for p in [box((0, 0, 0.034), (0.07, 0.05, 0.02), STEEL, bevel=0.006)]]]
    else:
        parts += [star((0, 0, 0), 0.085, '#ff7a3c', depth=0.012, points=8, inner=0.6).turn(-math.pi / 2).move(0, cy, 0.012), star((0, 0, 0), 0.045, '#fff2b0', depth=0.012, points=8, inner=0.6).turn(-math.pi / 2).move(0, cy, 0.018), *[tube([(0.02 * k, -0.13, 0.03, 0.01), (0.06 * k, -0.14, 0.045, 0.02), (0.12 * k, -0.11, 0.06, 0.005)], '#fff0c0', seg=10, flat=0.4, side=(0, 1, 0), steps=3, outline=0.8) for k in (1, -1)]]
    return parts


def fire_staff(level):
    bark = '#7a4a30' if level == 2 else '#4a2f3a'
    parts = [tube([(0.012, 0, -0.62, 0.02), (-0.004, 0.004, -0.4, 0.02), (0.008, 0, -0.18, 0.021), (0, 0, 0, 0.0205), (-0.006, 0.003, 0.2, 0.024), (0, 0, 0.42, 0.03)], bark, seg=14)]
    metal = STEEL if level == 2 else GOLD
    parts += [hoop((0, 0, z), 0.024, 0.009, metal) for z in (-0.5, -0.12, 0.12, 0.36)] + [tube([(0.026 * math.cos(q), 0.026 * math.sin(q), 0.14 + 0.2 * q / 14, 0.006) for q in (14 * i / 30 for i in range(31))], RED if level == 2 else '#ff8a3c', seg=6, steps=1, outline=0.4)]
    n = 4 if level == 2 else 5
    for i in range(n):  # a cage of claws around the flame
        a = TAU * i / n + 0.4
        c, s = math.cos(a), math.sin(a)
        far = 0.085 if level == 2 else 0.105
        parts.append(tube([(0.015 * c, 0.015 * s, 0.4, 0.018), (far * 0.85 * c, far * 0.85 * s, 0.46, 0.018), (far * 1.1 * c, far * 1.1 * s, 0.55, 0.014), (far * 0.8 * c, far * 0.8 * s, 0.64 + 0.04 * (level - 2), 0.004)], metal, seg=10, steps=4))
    parts += [tube([(0, 0, -0.6, 0.026), (0, 0, -0.67, 0.006)], metal, seg=12, steps=2)]
    if level == 3:  # the wings of a phoenix
        for k in (1, -1):
            for i, (far, up) in enumerate(((0.27, 0.72), (0.27, 0.6), (0.23, 0.49), (0.17, 0.4))):
                parts.append(tube([(0.03 * k, 0.01, 0.36 - 0.02 * i, 0.012), (far * 0.55 * k, 0.03, 0.36 + (up - 0.36) * 0.45, 0.03), (far * k, 0.03, up, 0.004)], ('#ff6a2c', '#ff9a35', '#ffc24a', '#ffe28a')[i], seg=12, flat=0.35, side=(0, 0, 1), steps=5, outline=0.8))
        parts += [crystal((0, -0.02, 0.36), (0, -0.075, 0.36), 0.024, '#ff5a4a')]
    return parts


def big_flame(level):
    k = 1.25 if level == 2 else 1.6
    parts = w.flame()
    for p in parts:
        p.verts = (p.verts - (0, 0, 0.5)) * (k * 0.85, k * 0.85, k) + (0, 0, 0.485)
    return parts


def ice_staff(level):
    pale, clear, deep, frost = '#d3f1fd', '#93d5f5', '#4fa4dc', '#f4fcff'
    twist = lambda x, y, z: clear if math.sin(z * 26 + math.atan2(y, x) * 2) > 0 else pale
    parts = [tube([(0, 0, -0.55, 0.0165), (0, 0, 0, 0.0165), (0, 0, 0.32, 0.019)], twist, seg=12, steps=26, round_ends=False), crystal((0, 0, -0.52), (0, 0, -0.66), 0.03, deep), tube([(0, 0, 0.3, 0.017), (0, 0, 0.55, 0.012)], clear, seg=10, steps=1)] + [hoop((0, 0, z), 0.021, 0.0085, frost if level == 2 else GOLD) for z in (-0.5, -0.1, 0.1, 0.32)]
    cz, big = 0.56, 0.15 if level == 2 else 0.18
    for i in range(6):  # arms of a snowflake
        a = math.pi / 2 + TAU * i / 6
        c, s = math.cos(a), math.sin(a)
        parts.append(crystal((0.02 * c, 0, cz + 0.02 * s), (big * c, 0, cz + big * s), 0.022, (pale, clear)[i % 2]))
        for d in (0.6, -0.6):
            root = Vector((big * 0.52 * c, 0, cz + big * 0.52 * s))
            parts.append(crystal(root, root + Vector((math.cos(a + d), 0, math.sin(a + d))) * big * 0.42, 0.0125, frost, outline=0.8))
        if level == 3:
            b = a + TAU / 12
            parts.append(crystal((0.02 * math.cos(b), 0.012, cz + 0.02 * math.sin(b)), (big * 0.66 * math.cos(b), 0.012, cz + big * 0.66 * math.sin(b)), 0.022, deep))
    parts += [crystal((0, 0.05, cz), (0, -0.05, cz), 0.036, GLOW)] if level == 2 else orb((0, -0.01, cz), 0.05)
    for i in range(4 if level == 2 else 6):
        a = TAU * i / (4 if level == 2 else 6) + 0.4
        parts.append(crystal((0.01 * math.cos(a), 0.01 * math.sin(a), 0.3), (0.06 * math.cos(a), 0.06 * math.sin(a), 0.41), 0.018, clear if i % 2 else pale, outline=0.8))
    if level == 3:  # wings of ice
        parts += [crystal((0.03 * k, 0.01, 0.33 - 0.035 * i), ((0.24 - 0.05 * i) * k, 0.03, 0.44 - 0.085 * i), 0.024 - 0.003 * i, (pale, clear, deep)[i]) for k in (1, -1) for i in range(3)]
    return parts


# ---- the list ----------------------------------------------------------------------------------------------------------------------

def levels(name, title, top, gloss=0.4, **pieces):
    return {f'{name}-{n}': thing(f'{name}-{n}', f'{title}, level {n}', gloss, **{k: (lambda f=f, n=n: f(n)) for k, f in pieces.items()}) for n in range(2, top + 1)}


MODELS = {
    **levels('blaster', 'Water blaster', 4, Blaster=blaster), **levels('marble', 'Marble shooter', 4, Shooter=marble), **levels('bubble', 'Bubble gun', 4, 0.5, Gun=bubble),
    **levels('bow', 'Bow', 4, Bow=bow, String=lambda n: w.bow_string(0.02, BOW_TIP[n])), **levels('bat', 'Baseball bat', 4, Bat=bat), **levels('radish', 'Giant radish', 4, 0.35, Radish=radish), **levels('tomato', 'Tomato', 4, 0.6, Tomato=tomato),
    **levels('racket', 'Badminton racket', 3, Racket=racket), **levels('katana', 'Samurai sword', 3, 0.6, Katana=katana), **levels('laser-lamp', 'Laser lamp', 3, 0.5, Lamp=laser_lamp),
    **levels('pan', 'Frying pan', 3, 0.5, Pan=pan), **levels('fire-staff', 'Fire staff', 3, 0.3, Staff=fire_staff, Flame=big_flame), **levels('ice-staff', 'Ice staff', 3, 0.7, Staff=ice_staff),
}
