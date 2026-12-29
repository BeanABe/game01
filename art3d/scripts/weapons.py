# Author: Vu Le Minh
"""Toys the kids hold. The origin is the grip, a weapon points to -Y and up is +Z,
so it fits the bones gripL and gripR of every person without turning it."""
import math

import kit
from kit import Model, Part, blob, hoop, prism, tube

BLUE, BLUE_LIGHT, ORANGE, YELLOW, RED = '#3f92dc', '#8fdcf8', '#f58a35', '#fbcb3c', '#ec4a4a'
MINT, PINK, WOOD, WOOD_DARK, GREEN = '#86ddcb', '#f5a3c5', '#dba465', '#a9713d', '#58b04c'


def handle(color, z=0.06):
    return tube([(0, 0.0, z, 0.03), (0, 0.012, 0, 0.03), (0, 0.022, -0.05, 0.034)], color, flat=0.75, side=(0, 1, 0), steps=3)


def trigger(guard, color):
    return [hoop((0, -0.045, 0.028), (0.028, 0.026), 0.0075, guard, axis='x', outline=0.8), tube([(0, -0.036, 0.05, 0.007), (0, -0.045, 0.03, 0.007), (0, -0.04, 0.016, 0.005)], color, outline=0.6)]


def shine(points, r=0.006):
    return tube([(*p, r) for p in points], '#ffffff', flat=0.5, seg=8, outline=0)


def grooves(ys, z, wide, color):
    """Small bars across the underside of a fore-grip."""
    return [tube([(-wide, y, z, 0.0045), (0, y, z - wide * 0.8, 0.0045), (wide, y, z, 0.0045)], color, seg=8, outline=0) for y in ys]


def ring(y, z, r, w, color):
    return tube([(r * math.cos(a), y, z + r * math.sin(a), w) for a in (2 * math.pi * i / 24 for i in range(24))], color, side=(0, 1, 0), steps=0, closed=True, seg=8, outline=0.8)


def blaster():
    return [
        handle(ORANGE),
        tube([(0, 0.09, 0.085, 0.045), (0, 0, 0.088, 0.05), (0, -0.12, 0.088, 0.044), (0, -0.2, 0.088, 0.034)], BLUE, seg=18, steps=4),
        tube([(0, -0.2, 0.088, 0.028), (0, -0.25, 0.088, 0.026)], ORANGE, steps=2, round_ends=False),
        tube([(0, -0.245, 0.088, 0.034), (0, -0.265, 0.088, 0.034)], ORANGE, steps=2, round_ends=False),
        tube([(0, 0.07, 0.175, 0.05), (0, -0.09, 0.175, 0.05)], BLUE_LIGHT, seg=20, steps=4),
        ring(0.0, 0.175, 0.052, 0.011, ORANGE),
        tube([(0, -0.09, 0.042, 0.027), (0, -0.17, 0.05, 0.025)], ORANGE, steps=3),
        blob((0, 0.13, 0.115), (0.042, 0.042, 0.046), '#f4f1e6'),
        *trigger(BLUE, ORANGE), *grooves((-0.1, -0.125, -0.15), 0.04, 0.024, '#d06a1c'),
        shine([(0.03, 0.045, 0.21), (0.031, -0.02, 0.212)]), shine([(-0.03, 0.045, 0.21), (-0.031, -0.02, 0.212)]), shine([(0.03, -0.06, 0.212), (0.03, -0.075, 0.211)]),
        *[tube([(x, 0.06, 0.09, 0.013), (x, -0.02, 0.09, 0.013)], ORANGE, flat=0.6, side=(0, 0, 1), seg=10, outline=0.6) for x in (0.05, -0.05)],
        *[tube([(x, -0.07, 0.1, 0.005), (x, -0.15, 0.1, 0.005)], BLUE_LIGHT, flat=0.9, seg=8, outline=0) for x in (0.046, -0.046)],
        blob((0, -0.263, 0.088), (0.02, 0.036, 0.02), '#7d4014', outline=0),
    ]


def marble():
    parts = [
        handle(RED),
        tube([(0, 0.08, 0.09, 0.05), (0, 0.02, 0.094, 0.06), (0, -0.07, 0.092, 0.055), (0, -0.19, 0.09, 0.04)], YELLOW, seg=18, steps=4),
        tube([(0, -0.19, 0.09, 0.046), (0, -0.24, 0.09, 0.046)], RED, steps=2, round_ends=False),
        tube([(0, 0.09, 0.09, 0.042), (0, 0.125, 0.09, 0.036)], RED, steps=2),
        tube([(0, -0.08, 0.036, 0.026), (0, -0.16, 0.042, 0.025)], RED, steps=3),
        tube([(0, 0.05, 0.155, 0.018), (0, -0.05, 0.152, 0.018)], RED, steps=2),
        blob((0, -0.21, 0.145), (0.012, 0.018, 0.02), RED),
        *trigger(YELLOW, RED), *grooves((-0.095, -0.118, -0.141), 0.036, 0.024, '#b52f33'), ring(-0.075, 0.092, 0.054, 0.007, '#e0a01f'),
        blob((0, -0.238, 0.09), (0.028, 0.03, 0.028), '#7a2226', outline=0),
        *[tube([(x, -0.11, 0.105, 0.007), (x, -0.165, 0.103, 0.007)], RED, flat=0.8, seg=8, outline=0) for x in (0.049, -0.049)],
        *[tube([(x, 0.055, 0.1, 0.031), (x, -0.052, 0.1, 0.031)], '#3f78c4', flat=0.35, side=(0, 0, 1), seg=16, outline=0.6) for x in (0.054, -0.054)],
    ]
    for x in (0.058, -0.058):
        parts += [blob((x, 0.025, 0.1), (0.02, 0.022, 0.022), '#f26a6a', seg=14, rows=8, outline=0.5), blob((x, -0.025, 0.1), (0.02, 0.022, 0.022), '#6cc95b', seg=14, rows=8, outline=0.5)]
    return parts


def bubble():
    return [
        handle(PINK),
        tube([(0, 0.08, 0.1, 0.042), (0, 0.01, 0.105, 0.062), (0, -0.09, 0.105, 0.068), (0, -0.16, 0.105, 0.07)], MINT, seg=20, steps=4),
        ring(-0.18, 0.105, 0.07, 0.02, PINK),
        blob((0, -0.19, 0.105), (0.064, 0.047, 0.064), '#c5a5ea', outline=0), shine([(-0.03, -0.226, 0.13), (-0.012, -0.229, 0.142)]), *trigger(MINT, PINK),
        *[tube([(x, -0.03, 0.115, 0.007), (x, -0.11, 0.115, 0.007)], PINK, flat=0.5, seg=8, outline=0) for x in (0.067, -0.067)],
        blob((0, 0.115, 0.105), (0.026, 0.026, 0.026), PINK, seg=14, rows=8),
        blob((0, 0.035, 0.18), (0.026, 0.026, 0.024), PINK, seg=14, rows=8),
        blob((0.062, 0.0, 0.11), (0.014, 0.034, 0.034), '#8fd3f7', outline=0.6), hoop((0.066, 0.0, 0.11), 0.034, 0.009, PINK, axis='x', outline=0.6), hoop((-0.066, 0.0, 0.11), 0.034, 0.009, PINK, axis='x', outline=0.6), blob((-0.062, 0.0, 0.11), (0.014, 0.034, 0.034), '#8fd3f7', outline=0.6),
    ]


def bow():
    limb = [(0, 0.115, 0.27, 0.011), (0, 0.075, 0.235, 0.016), (0, 0.02, 0.15, 0.021), (0, 0, 0.04, 0.024), (0, 0, -0.04, 0.024), (0, 0.02, -0.15, 0.021), (0, 0.075, -0.235, 0.016), (0, 0.115, -0.27, 0.011)]
    return [
        tube(limb, WOOD, seg=12), tube([(0, 0, 0.05, 0.029), (0, 0, -0.05, 0.029)], WOOD_DARK, steps=2, round_ends=False),
        tube([(0, 0.012, 0.1, 0.026), (0, 0.009, 0.082, 0.026)], ORANGE, steps=2, round_ends=False), tube([(0, 0.012, -0.1, 0.026), (0, 0.009, -0.082, 0.026)], ORANGE, steps=2, round_ends=False),
    ]


def bow_string(pull=0.02, tip=(0.115, 0.262)):
    """From tip to tip, drawn back by `pull`. It is a piece of its own, so a game can move its middle."""
    return [tube([(0, tip[0], tip[1], 0.0045), (0, tip[0] + pull, 0, 0.0045), (0, tip[0], -tip[1], 0.0045)], '#fff6e0', steps=0, seg=6, side=(1, 0, 0), outline=0.25)]


def arrow():
    """Its tail is at the origin; the tip is a soft sucker."""
    return [
        tube([(0, 0, 0, 0.0085), (0, -0.3, 0, 0.0085)], WOOD_DARK, steps=2, seg=8, outline=0.6),
        tube([(0, -0.29, 0, 0.012), (0, -0.33, 0, 0.034)], ORANGE, steps=3, round_ends=False),
        tube([(0, 0.0, 0, 0.026), (0, -0.05, 0, 0.026)], '#fff3dc', flat=0.2, steps=2, outline=0.6), tube([(0, 0.0, 0, 0.026), (0, -0.05, 0, 0.026)], '#fff3dc', flat=0.2, side=(0, 0, 1), steps=2, outline=0.6),
    ]


def bat():
    return [
        tube([(0, 0.05, 0, 0.018), (0, -0.05, 0, 0.018), (0, -0.16, 0, 0.026), (0, -0.3, 0, 0.044), (0, -0.44, 0, 0.049), (0, -0.48, 0, 0.044)], WOOD, seg=18),
        tube([(0, 0.05, 0, 0.022), (0, -0.09, 0, 0.022)], '#6d9fd6', steps=2, round_ends=False),
        blob((0, 0.065, 0), (0.032, 0.02, 0.032), WOOD),
        *[hoop((0, y, 0), 0.0215, 0.003, '#4a76ad', axis='y', outline=0) for y in (0.03, 0.005, -0.02, -0.045, -0.07)],
        shine([(0.022, -0.3, 0.034), (0.024, -0.43, 0.036)], 0.007), shine([(-0.022, -0.3, 0.034), (-0.024, -0.43, 0.036)], 0.007),
    ]


def radish():
    def white(x, y, z):
        return '#cfe6a4' if y > -0.1 else '#fdf8e8'
    parts = [tube([(0, -0.05, 0, 0.045), (0, -0.1, 0, 0.078), (0, -0.2, 0, 0.088), (0, -0.33, 0, 0.07), (0, -0.43, 0, 0.034), (0, -0.5, 0, 0.008)], white, seg=20)]
    parts.append(tube([(0, 0.03, 0, 0.022), (0, -0.05, 0, 0.026)], '#7cc65e', steps=2))
    for y, a, r in ((-0.14, 0.4, 0.084), (-0.2, 2.6, 0.088), (-0.25, 0.9, 0.085), (-0.3, 3.0, 0.077), (-0.17, 4.4, 0.087), (-0.34, 5.2, 0.068)):
        parts.append(tube([(r * math.cos(a + d), y, r * math.sin(a + d), 0.0032) for d in (-0.25, 0, 0.25)], '#cbbf9a', seg=6, outline=0))
    for a, up in ((0, 0.9), (1.57, 0.7), (3.14, 0.9), (4.71, 0.7)):
        dx, dz = math.cos(a), math.sin(a)
        parts.append(tube([(0, 0.02, 0, 0.012), (0.03 * dx, 0.08, 0.03 * dz, 0.03), (0.07 * dx, 0.14 * up + 0.01, 0.07 * dz, 0.034), (0.105 * dx, 0.17 * up, 0.105 * dz, 0.012)], GREEN, flat=0.4, side=(-dz, 0, dx)))
    return parts


def tomato():
    parts = [blob((0, 0, 0), (0.078, 0.078, 0.068), RED, p=2.2), tube([(0, 0, 0.06, 0.01), (0.008, 0, 0.1, 0.009)], GREEN, steps=2)]
    for i in range(5):
        a = 2 * math.pi * i / 5
        x, y = math.cos(a), math.sin(a)
        parts.append(tube([(0, 0, 0.068, 0.012), (0.03 * x, 0.03 * y, 0.07, 0.013), (0.062 * x, 0.062 * y, 0.05, 0.003)], GREEN, flat=0.4, side=(-y, x, 0), seg=8, outline=0.5))
    return parts


def milk():
    def box(x, y, z):
        return '#7cc4ee' if z < -0.028 else '#fdfdfb'
    heart = [blob((0.012 * k, -0.0535, 0.012), (0.017, 0.005, 0.017), '#f2738c', seg=12, rows=8, outline=0) for k in (1, -1)]
    return [
        blob((0, 0, 0), (0.056, 0.05, 0.07), box, p=7, seg=32, rows=16),
        prism([(-0.048, 0.064), (0.048, 0.064), (0.014, 0.106), (-0.014, 0.106)], -0.052, 0.052, '#a9dbf6', bevel=0.005).turn(0, 0, math.pi / 2),
        prism([(-0.054, 0.1), (0.054, 0.1), (0.054, 0.126), (-0.054, 0.126)], -0.007, 0.007, '#d5eefb', bevel=0.004),
        tube([(0.024, -0.026, 0.07, 0.0085), (0.024, -0.03, 0.145, 0.0085), (0.024, -0.062, 0.168, 0.0085)], PINK, steps=4, seg=10, outline=0.6),
        *heart, blob((0, -0.0535, -0.002), (0.014, 0.005, 0.015), '#f2738c', seg=12, rows=8, outline=0),
    ]


# ---- what Dad and Mom use --------------------------------------------------------------------

STEEL, GREY, DARK, GLOW, GOLD = '#d3dce6', '#9aa7b5', '#3b3f4b', '#7deef6', '#d9a93f'


def racket():
    """The strings lie flat (up is +Z), so raising it shows its face."""
    cy, rx, ry, blue = -0.5, 0.098, 0.13, '#3f7fc4'
    rim = [(rx * math.cos(a), cy + ry * math.sin(a), 0, 0.0095) for a in (2 * math.pi * i / 40 for i in range(40))]
    parts = [tube(rim, lambda x, y, z: blue if y > cy + ry * 0.35 else GREY, side=(0, 0, 1), steps=0, closed=True, seg=10)]
    for i in range(-4, 5):
        x = i * 0.0205
        h = ry * math.sqrt(1 - (x / rx) ** 2)
        parts.append(tube([(x, cy - h, 0, 0.0018), (x, cy + h, 0, 0.0018)], '#fbfbf6', steps=2, seg=6, outline=0.12))
    for i in range(-5, 6):
        y = i * 0.0215
        w = rx * math.sqrt(1 - (y / ry) ** 2)
        parts.append(tube([(-w, cy + y, 0, 0.0018), (w, cy + y, 0, 0.0018)], '#fbfbf6', steps=2, seg=6, outline=0.12))
    parts += [tube([(0.045 * k, cy + ry * 0.9, 0, 0.0085), (0.018 * k, cy + ry + 0.03, 0, 0.0085), (0, cy + ry + 0.062, 0, 0.009)], blue, seg=10) for k in (1, -1)]
    parts += [tube([(0, cy + ry + 0.045, 0, 0.0115), (0, cy + ry + 0.085, 0, 0.0105)], blue, steps=2, round_ends=False), tube([(0, cy + ry + 0.07, 0, 0.0075), (0, -0.09, 0, 0.0075)], GREY, steps=2, seg=10),
              tube([(0, -0.1, 0, 0.012), (0, -0.075, 0, 0.0185), (0, 0.08, 0, 0.0185), (0, 0.1, 0, 0.023)], DARK, steps=3, round_ends=False)]
    return parts + [hoop((0, y, 0), 0.0185, 0.0024, '#555a69', axis='y', outline=0) for y in (-0.05, -0.022, 0.006, 0.034, 0.062)]


def shuttlecock():
    """Flies cork first, toward -Y."""
    parts = [blob((0, -0.028, 0), (0.027, 0.03, 0.027), '#fdfaf0', seg=18), hoop((0, -0.008, 0), 0.0265, 0.005, '#c8463c', axis='y', outline=0.5)]
    for i in range(10):
        a = 2 * math.pi * i / 10
        c, s = math.cos(a), math.sin(a)
        parts.append(tube([(0.022 * c, 0, 0.022 * s, 0.005), (0.036 * c, 0.035, 0.036 * s, 0.009), (0.055 * c, 0.08, 0.055 * s, 0.019), (0.06 * c, 0.095, 0.06 * s, 0.006)], '#fdfdfb' if i % 2 else '#e6ebf2', flat=0.25, side=(-s, 0, c), seg=10, outline=0.6))
    return parts + [hoop((0, 0.03, 0), 0.0345, 0.0028, '#c8463c', axis='y', outline=0.2)]


def katana():
    """The cutting edge looks down (-Z); the tip bends up."""
    rows = 14
    verts, faces = [], []
    for i in range(rows + 1):
        t = i / rows
        y, up = -0.115 - 0.6 * t, 0.05 * t * t
        back, edge = 0.0165, -0.0195
        if t > 0.86:  # the point
            edge += (back - edge) * ((t - 0.86) / 0.14) ** 1.4 * 0.97
        mid = edge + (back - edge) * 0.45
        verts += [(0, y, up + edge), (0.0062, y, up + mid), (0.005, y, up + back), (-0.005, y, up + back), (-0.0062, y, up + mid)]
    for i in range(rows):
        a = i * 5
        faces += [(a + j, a + (j + 1) % 5, a + 5 + (j + 1) % 5, a + 5 + j) for j in range(5)]
    faces += [(4, 3, 2, 1, 0), tuple(rows * 5 + j for j in range(5))]

    def steel(x, y, z):
        up = 0.05 * ((-0.115 - y) / 0.6) ** 2
        return '#f4f8fc' if z - up < -0.0075 else '#b4c1cf'
    parts = [Part(verts, faces, steel), tube([(0, -0.09, 0, 0.021), (0, -0.125, 0, 0.021)], GOLD, flat=0.55, side=(0, 0, 1), steps=2, round_ends=False),
             tube([(0, -0.081, 0, 0.05), (0, -0.092, 0, 0.05)], GOLD, flat=0.86, side=(0, 0, 1), steps=1, seg=28, round_ends=False), hoop((0, -0.0865, 0), (0.043, 0.05), 0.0055, '#b98a2b', axis='y', outline=0.6),
             tube([(0, -0.082, 0, 0.0205), (0, 0, 0, 0.0195), (0, 0.105, -0.004, 0.0205)], '#2f3342', flat=0.8, side=(0, 0, 1), round_ends=False), tube([(0, 0.095, -0.004, 0.0225), (0, 0.118, -0.005, 0.0215)], GOLD, flat=0.8, side=(0, 0, 1), steps=2, round_ends=False)]
    for y in (-0.055, -0.024, 0.007, 0.038, 0.069):  # gold diamonds along the grip
        for k in (1, -1):
            parts.append(prism([(0, -0.012), (0.011, 0), (0, 0.012), (-0.011, 0)], -0.0025, 0.0025, '#e8bf57', bevel=0.001, outline=0).turn(0, 0, math.pi / 2).move(0.0162 * k, y, -0.001))
    return parts


def laser_lamp():
    grey, teal = '#5f7d88', '#40606c'
    parts = [handle(teal, 0.07), *trigger(teal, GLOW), blob((0, 0.022, -0.06), (0.036, 0.034, 0.016), '#304c57', p=3),
             tube([(0, 0.1, 0.1, 0.044), (0, 0.075, 0.1, 0.053), (0, -0.09, 0.1, 0.053)], grey, seg=22, steps=3, round_ends=False), tube([(0, 0.098, 0.1, 0.036), (0, 0.118, 0.1, 0.032)], teal, seg=18, steps=2),
             tube([(0, -0.085, 0.1, 0.046), (0, -0.12, 0.1, 0.046)], GLOW, seg=20, steps=2, round_ends=False, outline=0.6),
             tube([(0, -0.11, 0.1, 0.056), (0, -0.15, 0.1, 0.07), (0, -0.215, 0.1, 0.072)], teal, seg=24, steps=3, round_ends=False), ring(-0.214, 0.1, 0.064, 0.012, grey),
             blob((0, -0.212, 0.1), (0.059, 0.018, 0.059), GLOW, outline=0), blob((0, -0.222, 0.1), (0.034, 0.013, 0.034), '#f2ffff', outline=0),
             tube([(0, 0.05, 0.158, 0.012), (0, -0.04, 0.158, 0.012)], teal, steps=2, seg=10), blob((0, 0.005, 0.168), (0.011, 0.018, 0.01), GLOW, seg=12, rows=8, outline=0.6)]
    for k in (1, -1):
        parts.append(tube([(0.049 * k, 0.062, 0.102, 0.018), (0.049 * k, -0.06, 0.102, 0.018)], teal, flat=0.55, side=(0, 0, 1), steps=2, outline=0.5))
        parts.append(tube([(0.056 * k, 0.055, 0.102, 0.0115), (0.056 * k, -0.053, 0.102, 0.0115)], GLOW, flat=0.55, side=(0, 0, 1), steps=2, outline=0))
    for i in range(8):  # grips around the head of the lamp
        a = 2 * math.pi * (i + 0.5) / 8
        parts.append(tube([(0.07 * math.cos(a), -0.155, 0.1 + 0.07 * math.sin(a), 0.006), (0.0715 * math.cos(a), -0.195, 0.1 + 0.0715 * math.sin(a), 0.006)], grey, seg=8, steps=2, outline=0.4))
    return parts


def pan():
    """Its inside looks up (+Z), as on a stove."""
    iron, inside, edge = '#454a55', '#5d636f', '#363a44'
    cy, r = -0.33, 0.145
    parts = [kit.loft([(-0.012, 0, cy, r * 0.76, r * 0.76), (-0.008, 0, cy, r * 0.8, r * 0.8), (0.038, 0, cy, r, r), (0.043, 0, cy, r, r), (0.042, 0, cy, r * 0.93, r * 0.93), (0.006, 0, cy, r * 0.77, r * 0.77), (0.0045, 0, cy, r * 0.7, r * 0.7), (0.004, 0, cy, r * 0.3, r * 0.3)],
                      lambda x, y, z: inside if math.hypot(x, y - cy) < r * 0.75 and z > 0 else iron, seg=44)]
    parts.append(hoop((0, cy, 0.041), r * 0.965, 0.0062, edge, outline=0.7, seg=36))
    parts += [tube([(0, cy + r * 0.92, 0.032, 0.03), (0, cy + r + 0.035, 0.034, 0.017), (0, -0.1, 0.03, 0.013), (0, -0.05, 0.012, 0.017), (0, 0.075, 0, 0.021)], iron, flat=0.62, seg=14), hoop((0, 0.074, 0.0), 0.0085, 0.0035, '#8b919d', outline=0.3, seg=12)]
    return parts + [tube([(0.075 * math.cos(a), cy + 0.075 * math.sin(a), 0.0065, 0.0032) for a in (0.5, 0.8, 1.1, 1.4)], '#8b919d', seg=6, outline=0)]


def fire_staff():
    """A crooked branch. It stands up along +Z; the ground is about 0.62 below the hand."""
    bark, dark = '#8a5a35', '#6b4226'
    parts = [tube([(0.012, 0, -0.62, 0.019), (-0.004, 0.004, -0.4, 0.0185), (0.008, 0, -0.18, 0.02), (0, 0, 0, 0.0195), (-0.006, 0.003, 0.2, 0.022), (0.006, 0, 0.36, 0.025), (0, 0, 0.44, 0.033)], bark, seg=14)]
    for k, h in ((1, 0.585), (-1, 0.6)):
        parts.append(tube([(0, 0, 0.42, 0.024), (0.042 * k, 0, 0.475, 0.022), (0.072 * k, 0, 0.53, 0.018), (0.06 * k, 0, h, 0.009)], bark, seg=12))
    parts.append(tube([(0, 0, 0.42, 0.022), (0, 0.04, 0.475, 0.019), (0, 0.062, 0.525, 0.012)], bark, seg=12))
    for a0, z0, z1 in ((0.3, -0.55, -0.32), (2.4, -0.3, -0.09), (4.2, 0.06, 0.24), (1.2, 0.2, 0.38), (5.4, -0.45, -0.2)):  # lines in the bark
        parts.append(tube([(0.0195 * math.cos(a0 + 1.3 * t), 0.0195 * math.sin(a0 + 1.3 * t), z0 + (z1 - z0) * t, 0.004) for t in (0, 0.35, 0.7, 1)], dark, seg=6, outline=0))
    return parts


def flame():
    """Pale at its heart, orange at the tips. A piece of its own, so a game can make it flicker."""
    def heat(x, y, z):
        far = z + 0.5 * math.hypot(x, y)
        return '#fff3b0' if far < 0.545 else '#ffd34a' if far < 0.61 else '#ff9d2e' if far < 0.69 else '#f26a26'
    parts = [tube([(0, 0, 0.5, 0.034), (0, 0, 0.55, 0.056), (0.008, 0, 0.61, 0.05), (-0.012, 0, 0.68, 0.028), (0.01, 0, 0.765, 0.003)], heat, seg=18, steps=8)]
    for a, lean, top, r in ((0.2, 0.05, 0.695, 0.03), (2.2, 0.055, 0.67, 0.028), (3.6, 0.052, 0.71, 0.03), (5.1, 0.05, 0.665, 0.028)):
        c, s = math.cos(a), math.sin(a)
        parts.append(tube([(0.02 * c, 0.02 * s, 0.53, r * 0.8), (0.036 * c, 0.036 * s, 0.58, r), (lean * c, lean * s, 0.635, r * 0.6), (lean * 0.95 * c, lean * 0.95 * s, top, 0.003)], heat, seg=12, steps=8))
    return parts + [tube([(x, y, z, 0.004), (x, y, z + 0.018, 0.009), (x + 0.004, y, z + 0.045, 0.002)], '#ff9d2e', seg=8, outline=0.6) for x, y, z in ((0.075, 0, 0.7), (-0.07, 0.01, 0.735))]


def ice_staff():
    """A clear rod with a six-pointed star. The ground is about 0.62 below the hand."""
    pale, clear, deep = '#c9ecfb', '#9fd9f4', '#6fbde6'
    twist = lambda x, y, z: clear if math.sin(z * 26 + math.atan2(y, x) * 2) > 0 else pale
    parts = [tube([(0, 0, -0.53, 0.0145), (0, 0, 0, 0.0145), (0, 0, 0.3, 0.017)], twist, seg=12, steps=26, round_ends=False),
             tube([(0, 0, -0.62, 0.002), (0, 0, -0.585, 0.02), (0, 0, -0.545, 0.012)], deep, seg=8, steps=2, round_ends=False), hoop((0, 0, -0.535), 0.016, 0.007, pale, outline=0.7),
             hoop((0, 0, 0.3), 0.019, 0.0085, deep, outline=0.7)]
    for i in range(4):
        a = math.pi / 2 * i + 0.4
        parts.append(kit.crystal((0.008 * math.cos(a), 0.008 * math.sin(a), 0.29), (0.042 * math.cos(a), 0.042 * math.sin(a), 0.41 + 0.02 * (i % 2)), 0.016, clear if i % 2 else pale, outline=0.7))
    parts.append(kit.crystal((0, 0, 0.3), (0, 0, 0.47), 0.021, pale, outline=0.7))
    cz, big = 0.535, 0.118
    verts, faces = [(0, -0.034, cz), (0, 0.034, cz)], []
    for i in range(12):
        a, r = math.pi / 2 + math.pi * i / 6, big if i % 2 == 0 else big * 0.52
        verts.append((r * math.cos(a), 0, cz + r * math.sin(a)))
    for i in range(12):
        a, b = 2 + i, 2 + (i + 1) % 12
        faces += [(0, b, a), (1, a, b)]
    kinds = lambda x, y, z: ('#e9f9ff', '#a9def7')[int((math.atan2(z - cz, x) - math.pi / 2) / (math.pi / 6) + 24) % 2]
    return parts + [Part(verts, faces, kinds)]


def thing(name, title, gloss=0.35, **pieces):
    def make():
        model, usual = Model('weapons', name, title, line=0.006), kit.DETAIL
        model.gloss = gloss
        kit.DETAIL = 1.3  # weapons are small but get looked at from close by
        for piece, parts in pieces.items():
            model.add(piece, parts())
        kit.DETAIL = usual
        return model
    make.recipe = {'name': name, 'title': title, 'pieces': pieces}  # for weapons_ver02.py
    return make


MODELS = {
    'blaster': thing('blaster', 'Water blaster', Blaster=blaster),
    'marble': thing('marble', 'Marble shooter', Shooter=marble),
    'bubble': thing('bubble', 'Bubble gun', Gun=bubble),
    'bow': thing('bow', 'Toy bow', Bow=bow, String=bow_string),
    'arrow': thing('arrow', 'Sucker arrow, held at its tail', Arrow=arrow),
    'bat': thing('bat', 'Baseball bat', Bat=bat),
    'radish': thing('radish', 'Giant radish', Radish=radish),
    'tomato': thing('tomato', 'Tomato', Tomato=tomato),
    'milk': thing('milk', 'Milk box', Milk=milk),
    'racket': thing('racket', 'Badminton racket', Racket=racket),
    'shuttlecock': thing('shuttlecock', 'Shuttlecock', Shuttlecock=shuttlecock),
    'katana': thing('katana', 'Samurai sword', Katana=katana),
    'laser-lamp': thing('laser-lamp', 'Laser lamp', Lamp=laser_lamp),
    'pan': thing('pan', 'Frying pan', Pan=pan),
    'fire-staff': thing('fire-staff', 'Fire staff', Staff=fire_staff, Flame=flame),
    'ice-staff': thing('ice-staff', 'Ice staff', Staff=ice_staff),
}
