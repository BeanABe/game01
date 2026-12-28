# Author: Vu Le Minh
"""People: heads, hair, hats, clothes and shoes to mix, on one skeleton with one set of movements.

Measures come from the drawing of Bean: 1000 pixels of it are one metre.
"""
import math
from dataclasses import dataclass

from kit import Model, Part, _rings, blob, box, fade, hoop, loft, oval, patch, tube

SKIN, SKIN_IN = '#f8ca9c', '#eda878'
HAIR, MOUTH, TONGUE, CHEEK, WHITE = '#2d2624', '#6b332a', '#f08379', '#f6ab8f', '#ffffff'

HEAD, FACE, FP = (0, 0, 0.875), (0.166, 0.15, 0.172), 2.25
NECK, NOD = (0, 0.01, 0.715), -0.1  # heads look up a little, as in the drawing


def face_y(x, z):
    k = 1 - abs(x / FACE[0]) ** FP - abs((z - HEAD[2]) / FACE[2]) ** FP
    return -FACE[1] * max(0.02, k) ** (1 / FP)


BODY = [(0.345, 0.128, 0.1), (0.36, 0.147, 0.115), (0.42, 0.157, 0.125), (0.5, 0.152, 0.123), (0.58, 0.142, 0.115), (0.64, 0.128, 0.102), (0.685, 0.095, 0.08), (0.71, 0.06, 0.055)]
BP = 2.35


def body_at(z):
    for (z0, a0, b0), (z1, a1, b1) in zip(BODY, BODY[1:]):
        if z <= z1:
            t = max(0, (z - z0) / (z1 - z0))
            return a0 + (a1 - a0) * t, b0 + (b1 - b0) * t
    return BODY[-1][1:]


def body_y(x, z):
    a, b = body_at(z)
    return -b * max(0.0, 1 - abs(x / a) ** BP) ** (1 / BP)


SHOULDER, ELBOW, WRIST, PALM = (0.125, 0, 0.632), (0.218, 0, 0.535), (0.298, 0, 0.45), (0.335, 0, 0.412)
HIP, KNEE, ANKLE = (0.074, 0, 0.36), (0.082, 0, 0.21), (0.088, 0.005, 0.085)


def bones():
    out = {
        'root': (None, (0, 0, 0), (0, 0, 0.1)),
        'hips': ('root', (0, 0, 0.36), (0, 0, 0.44)),
        'spine': ('hips', (0, 0, 0.44), (0, 0, 0.7)),
        'head': ('spine', (0, 0, 0.71), (0, 0, 1.05)),
        'neck': ('spine', (0, 0, 0.68), (0, 0, 0.71)),
        'cape': ('spine', (0, 0.1, 0.66), (0, 0.16, 0.2)),
        'eyes': ('head', (0, -0.14, 0.912), (0, -0.14, 0.97)),
        'mouth': ('head', (0, -0.14, 0.822), (0, -0.14, 0.86)),
    }
    for s, k in (('L', 1), ('R', -1)):
        f = lambda p: (p[0] * k, p[1], p[2])
        out[f'armUp{s}'] = ('spine', f(SHOULDER), f(ELBOW))
        out[f'armLow{s}'] = (f'armUp{s}', f(ELBOW), f(WRIST))
        out[f'hand{s}'] = (f'armLow{s}', f(WRIST), f(PALM))
        out[f'grip{s}'] = (f'hand{s}', f(PALM), (PALM[0] * k, 0, PALM[2] + 0.06))
        out[f'legUp{s}'] = ('hips', f(HIP), f(KNEE))
        out[f'legLow{s}'] = (f'legUp{s}', f(KNEE), f(ANKLE))
        out[f'foot{s}'] = (f'legLow{s}', f(ANKLE), (ANKLE[0] * k, -0.1, 0.03))
    return out


mid = lambda p, q, t: tuple(a + (b - a) * t for a, b in zip(p, q))


def star_shape(r, inner=0.5, points=5):
    """The edge of a star, for stickers."""
    def edge(a):
        step = math.pi / points
        t = ((a - math.pi / 2) / step) % 2
        t = t if t <= 1 else 2 - t
        # a straight line from the tip to the notch
        p, q = (r, 0.0), (r * inner * math.cos(step), r * inner * math.sin(step))
        d = t * step
        k = (p[0] * q[1] - p[1] * q[0]) / (math.cos(d) * (q[1] - p[1]) - math.sin(d) * (q[0] - p[0]))
        return k * math.cos(a), k * math.sin(a)
    return edge


# ---- head -----------------------------------------------------------------------------------

def head(skin=SKIN, inner=SKIN_IN):
    parts = [blob(HEAD, FACE, skin, 'head', FP, 32, 18)]
    for k in (1, -1):
        at = (0.166 * k, 0.012, 0.862)
        parts.append(blob(at, (0.03, 0.026, 0.05), skin, 'head').turn(0, 0.12 * k, -0.5 * k, about=at))
        parts.append(blob((0.172 * k, -0.01, 0.862), (0.017, 0.012, 0.03), inner, 'head', outline=0).turn(0, 0.12 * k, -0.5 * k, about=at))
    parts.append(blob((0, face_y(0, 0.848) - 0.002, 0.848), (0.01, 0.009, 0.008), inner, 'head', seg=12, rows=8, outline=0))
    parts.append(loft([(0.64, 0, 0, 0.05, 0.05), (0.7, 0, 0, 0.056, 0.056), (0.77, 0, 0, 0.056, 0.056)], skin, 'neck', outline=0))
    return parts


def face(brow=0.0095, cheeks=CHEEK, eye=(0.0225, 0.033), smile=1.0):
    parts = []
    for k in (1, -1):
        parts.append(patch((0.0745 * k, 0.885), oval(*eye), face_y, HAIR, 'eyes', 0.003))
        parts.append(patch((0.0745 * k + 0.007, 0.899), oval(0.0075, 0.009), face_y, WHITE, 'eyes', 0.0055, 3, 14))
        if cheeks:
            parts.append(patch((0.1 * k, 0.825), oval(0.028, 0.02), face_y, cheeks, 'head', 0.0025))
        line = [(x * k, face_y(x * k, z) - 0.002, z, r) for x, z, r in ((0.042, 0.947, brow * 0.63), (0.074, 0.957, brow), (0.108, 0.946, brow * 0.63))]
        parts.append(tube(line, HAIR, 'head', 8, outline=0))

    def mouth(a):  # flat on top, round below
        x, z = math.cos(a), math.sin(a)
        return 0.043 * x * smile, (0.012 * z if z > 0 else 0.038 * z) * smile
    parts.append(patch((0, 0.805), mouth, face_y, MOUTH, 'mouth', 0.003))
    parts.append(patch((0, 0.783), oval(0.024 * smile, 0.0125 * smile), face_y, TONGUE, 'mouth', 0.0055, 3, 18))
    return parts


def glasses(frame='#4a2d25', rx=0.058, rz=0.05, p=3):
    parts, mid_y = [], face_y(0, 0.89)
    for k in (1, -1):
        rim = []
        for i in range(28):
            x, z = oval(rx, rz, p)(2 * math.pi * i / 28)
            x += 0.0735 * k
            rim.append((x, face_y(x * 0.93, 0.885) - 0.014, 0.883 + z, 0.0062))
        parts.append(tube(rim, frame, 'head', 8, steps=0, outline=0.25, closed=True))
        parts.append(tube([(0.13 * k, face_y(0.122, 0.885) - 0.014, 0.9, 0.006), (0.158 * k, -0.06, 0.902, 0.006), (0.168 * k, 0, 0.9, 0.006)], frame, 'head', 8, outline=0.25))
    parts.append(tube([(-0.017, mid_y - 0.013, 0.893, 0.006), (0, mid_y - 0.015, 0.899, 0.006), (0.017, mid_y - 0.013, 0.893, 0.006)], frame, 'head', 8, outline=0.25))
    return parts


# ---- hair -----------------------------------------------------------------------------------

def fringe(color, tips, drop=0.029, top=0.99, wide=0.015):
    """Tufts over the forehead: (x, lean, size)."""
    return [tube([(x * 0.92, face_y(x, 0.975) + 0.03, top + 0.03, wide * 0.8), (x + lean * 0.03, face_y(x, 0.975) - 0.002, top + 0.008, wide * size), (x + lean * 0.12, face_y(x, 0.962) - 0.005, top - drop * size, 0.003)], color, 'head', 10, 0.55, outline=0.5)
            for x, lean, size in tips]


TIPS = ((-0.085, -0.25, 0.9), (-0.045, -0.15, 1.15), (-0.005, -0.1, 1.0), (0.035, 0.1, 1.1), (0.08, 0.3, 0.9))


def scalp(color, grow=(1.05, 1.08, 1.0), line=0.965, nape=0.79):
    """Hair that hugs the head and dives into it where the face begins."""
    def tuck(x, y, z):
        if z < line:
            s = 0.86 + 0.14 * fade(y, -0.045, 0.0)
            x, y = x * s, y * s
        return (x * 0.9, y * 0.9, z) if z < nape else (x, y, z)
    return blob((0, 0.004, 0.885), [a * b for a, b in zip(FACE, grow)], color, 'head', FP, 32, 18).bend(tuck)


def hair_short(color=HAIR, hat=False):
    parts = [scalp(color, (1.05, 1.08, 1.0) if hat else (1.08, 1.11, 1.1))]
    for k in (1, -1):  # sideburns
        parts.append(tube([(0.146 * k, -0.045, 0.99, 0.016), (0.156 * k, -0.045, 0.94, 0.015), (0.156 * k, -0.05, 0.9, 0.004)], color, 'head', 10, 0.6, side=(0, 1, 0), outline=0.5))
    if hat:
        return parts + fringe(color, TIPS)
    parts += fringe(color, ((-0.12, -0.35, 0.9), (-0.08, -0.4, 1.1), (-0.035, -0.45, 1.25), (0.012, -0.3, 1.0), (0.055, 0.35, 1.2), (0.095, 0.4, 1.1), (0.128, 0.3, 0.8)), 0.036, 1.005, 0.024)
    for x, y, dx, dy, r in ((-0.06, -0.03, -0.05, -0.03, 0.036), (0.0, -0.06, -0.03, -0.05, 0.036), (0.06, -0.02, 0.055, -0.02, 0.036), (0.02, 0.05, 0.04, 0.045, 0.036), (-0.05, 0.06, -0.05, 0.05, 0.034)):
        z = 0.885 + FACE[2] * 1.1 * 0.93
        parts.append(tube([(x, y, z - 0.02, r), (x + dx * 0.6, y + dy * 0.6, z + 0.016, r * 0.75), (x + dx * 1.5, y + dy * 1.5, z + 0.022, 0.004)], color, 'head', 10, 0.7, outline=0.6))
    return parts


def hair_long(color=HAIR, hat=False, low=0.715, hood=False, tips=None):
    """Straight hair to the shoulders with a fringe."""
    parts = [scalp(color, (1.05, 1.08, 1.0) if hat else (1.08, 1.11, 1.09), nape=0)]
    back = loft([(low, 0, 0.03, 0.15, 0.115), (low + 0.012, 0, 0.03, 0.186, 0.145), (0.8, 0, 0.02, 0.187, 0.155), (0.9, 0, 0.01, 0.178, 0.158), (0.95, 0, 0.006, 0.163, 0.146), (0.985, 0, 0.004, 0.13, 0.12)], color, 'head', 2.3, 36)
    if not hood:
        parts.append(back.bend(lambda x, y, z: (x, max(y, -0.012 - 0.03 * fade(z, 0.86, 0.96)), z)))
    for k in (1, -1):  # locks in front of the ears
        parts.append(tube([(0.128 * k, -0.06, 0.975, 0.018), (0.15 * k, -0.062, 0.93, 0.022), ((0.142 if hood else 0.16) * k, -0.058, 0.83, 0.024), ((0.128 if hood else 0.154) * k, -0.06, 0.755 if not hood else 0.79, 0.006)], color, 'head', 12, 0.6, side=(0, 1, 0.0), outline=0.8))
    wide = 0.021 if hat else 0.026
    parts += fringe(color, tips or ((-0.12, -0.05, 1.1), (-0.085, 0.05, 1.15), (-0.05, 0.05, 1.0), (-0.012, 0.0, 1.2), (0.025, 0.05, 1.05), (0.06, -0.05, 1.2), (0.095, 0.0, 1.05), (0.125, 0.1, 1.1)), 0.036 if hat else 0.045, 0.99 if hat else 1.003, wide)
    return parts


def hair_clip(color='#f0708f'):
    return [tube([(0.09, face_y(0.09, 0.985) - 0.03, 1.0, 0.008), (0.135, face_y(0.13, 0.97) - 0.03, 0.965, 0.008)], color, 'head', 8, steps=2, outline=0.7)]


# ---- hats and hoods ---------------------------------------------------------------------------

def brim(rx, ry, base, color, reach=0.098):
    """A curved plate in front of a hat."""
    nu, nv = 16, 4
    top, low = [], []
    for v in range(nv + 1):
        for u in range(nu + 1):
            a = math.radians(-74 + 148 * u / nu)
            out = reach * math.cos(a * 0.98) ** 0.55 * v / nv
            x = (rx + 0.003 + out * 0.35) * math.sin(a)
            y = 0.004 - (ry + 0.003) * math.cos(a) - out
            z = base + 0.007 - 0.022 * (x / rx) ** 2 - 0.004 * v / nv - (0.008 * (v / nv) ** 3)
            top.append((x, y, z + 0.007))
            low.append((x, y, z - 0.007))
    n = len(top)
    at = lambda u, v: v * (nu + 1) + u
    faces = []
    for v in range(nv):
        for u in range(nu):
            q = (at(u, v), at(u + 1, v), at(u + 1, v + 1), at(u, v + 1))
            faces += [q, tuple(n + i for i in reversed(q))]
    edge = [at(u, 0) for u in range(nu + 1)] + [at(nu, v) for v in range(1, nv + 1)] + [at(u, nv) for u in range(nu - 1, -1, -1)] + [at(0, v) for v in range(nv - 1, 0, -1)]
    faces += [(a, n + a, n + b, b) for a, b in zip(edge, edge[1:] + edge[:1])]
    return Part(top + low, faces, color, 'head')


def cap(front, dark, star=None):
    base, tall = 0.972, 0.142
    rx, ry = 0.173, 0.168  # just over the hair
    parts = []

    def shade(x, y, z):  # the white front panel ends exactly on a seam between two columns
        return front if abs(math.atan2(x, 0.004 - y)) < math.radians(60) else dark
    rows, seg = 10, 36
    rings = []
    for r in range(rows):
        a = math.pi / 2 * r / rows
        w, h = math.cos(a) ** 0.8, math.sin(a)
        rings.append([(rx * w * math.cos(t), 0.004 + ry * w * math.sin(t), base + tall * h) for t in (2 * math.pi * i / seg for i in range(seg))])
    inner = [[(x * 0.9, y * 0.9, z + 0.004) for x, y, z in rings[0]]]
    parts.append(Part(*_rings(inner + rings, (0, 0, base + 0.02), (0, 0.004, base + tall)), shade, 'head'))
    parts.append(blob((0, 0.004, base + tall + 0.002), (0.022, 0.022, 0.013), dark, 'head', seg=14, rows=8))

    if star:
        spot = lambda x, z: 0.004 - ry * math.sqrt(max(0.01, 1 - (x / rx) ** 2 - ((z - base) / tall) ** 2)) - 0.006
        parts.append(patch((0, base + 0.075), star_shape(0.034), spot, star, 'head', 0.003, 4, 40))
    parts.append(brim(rx, ry, base, dark))
    for part in parts:  # lower at the back of the head than over the brow
        part.turn(-0.075, about=(0, 0, base))
    return parts


def bobble_hat(color='#f7ecd6', band='#efe0c2'):
    """A knitted hat with a pompom."""
    rows = [(0.962, 0.15), (0.966, 0.176), (0.985, 0.183), (1.02, 0.183), (1.028, 0.172), (1.075, 0.162), (1.11, 0.135), (1.135, 0.095), (1.148, 0.04)]

    def rib(x, y, z):
        a = math.atan2(y, x)
        k = 1 + 0.012 * math.cos(18 * a) * (1 - fade(z, 1.08, 1.14))
        return x * k, y * k, z
    hat = loft([(z, 0, 0.004, r, r * 0.97) for z, r in rows], lambda x, y, z: band if z < 1.024 else color, 'head', 2, 104).bend(rib)
    puff = [blob((0.02 * math.cos(a), 0.004 + 0.02 * math.sin(a), 1.172 + 0.008 * (i % 2)), (0.03, 0.03, 0.03), color, 'head', seg=14, rows=8, outline=0.7) for i, a in enumerate(math.pi / 3 * j for j in range(6))]
    parts = [hat] + puff + [blob((0, 0.004, 1.187), (0.032, 0.032, 0.028), color, 'head', seg=14, rows=8, outline=0.7)]
    return [p.turn(-0.06, about=(0, 0, 0.97)) for p in parts]


def hood_up(color, lining):
    """A hood over the head; the face looks out through a round rim."""
    shell = blob((0, 0.02, 0.89), (0.205, 0.19, 0.212), color, 'head', 2.2, 36, 20)
    parts = [shell.bend(lambda x, y, z: (x, max(y, -0.07), z))]
    ring = lambda rx, rz, y, w: [(rx * math.cos(a), y, 0.892 + rz * math.sin(a), w) for a in (2 * math.pi * i / 32 for i in range(32))]
    parts.append(tube(ring(0.172, 0.176, -0.082, 0.024), color, 'head', 12, steps=0, closed=True, side=(0, 1, 0)))
    parts.append(tube(ring(0.158, 0.162, -0.094, 0.015), lining, 'head', 10, steps=0, closed=True, side=(0, 1, 0), outline=0.2))
    return parts


def hood_down(color):
    ring = []
    for deg, r in ((20, 0.03), (45, 0.043), (80, 0.047), (120, 0.053), (150, 0.06), (180, 0.064)):
        a = math.radians(deg)
        ring.append((0.122 * math.sin(a), 0.01 - 0.108 * math.cos(a), 0.655 + 0.052 * fade(deg, 10, 110), r))
    left = [(-x, y, z, r) for x, y, z, r in reversed(ring[:-1])]
    return [tube(ring + left, color, 'spine', 16, 0.85, side=(0, 0, 1), steps=5), blob((0, 0.13, 0.665), (0.105, 0.05, 0.06), color, 'spine', 2.3)]


# ---- clothes ------------------------------------------------------------------------------------

waist = lambda x, y, z: {'hips': 1 - fade(z, 0.4, 0.52), 'spine': fade(z, 0.4, 0.52)}


def shirt(color, hem=None):
    parts = [loft([(z, 0, 0, a, b) for z, a, b in BODY], color, waist, BP, 36)]
    if hem:
        parts.append(loft([(0.332, 0, 0, 0.125, 0.1), (0.334, 0, 0, 0.15, 0.118), (0.352, 0, 0, 0.158, 0.125), (0.374, 0, 0, 0.157, 0.124), (0.378, 0, 0, 0.14, 0.11)], hem, 'hips', BP, 36))
    return parts


def on_chest(points, color, bone='spine', flat=1.0, outline=0.0, lift=0.002, seg=8):
    """A line drawn on the front of the shirt: (x, z, width)."""
    return tube([(x, body_y(x, z) - lift, z, r) for x, z, r in points], color, bone, seg, flat, outline=outline)


def zipper(color, top=0.645):
    return [on_chest([(0, 0.375 + (top - 0.375) * i / 4, 0.0045) for i in range(5)], color, waist)]


def pockets(color):
    return [on_chest([(x * k, z, 0.0035) for x, z in ((0.062, 0.47), (0.085, 0.43), (0.1, 0.4))], color, waist, lift=0.001, seg=6) for k in (1, -1)]


def belly_pocket(color):
    line = ((-0.095, 0.4, 0.0035), (-0.082, 0.43, 0.0035), (-0.06, 0.462, 0.0035), (0, 0.464, 0.0035), (0.06, 0.462, 0.0035), (0.082, 0.43, 0.0035), (0.095, 0.4, 0.0035))
    return [on_chest(line, color, waist, lift=0.001, seg=6)]


def strings(color, z=0.62):
    return [on_chest([(x * k, h, 0.0055) for x, h in ((0.035, z), (0.04, z - 0.03), (0.038, z - 0.065))], color, outline=0.5, lift=0.006) for k in (1, -1)]


def undershirt(color='#efe0c4'):
    return [blob((0, -0.052, 0.677), (0.056, 0.042, 0.034), color, 'spine', outline=0)]


def collar(color, r=0.013):
    return [hoop((0, -0.008, 0.694), (0.074, 0.068), r, color, 'spine', outline=0.6)]


def with_legs(share, top=0.34, low=0.12, knee=0.0):
    """Long cloth hangs from the hips and follows the legs near its edge; `knee` is how much of that follows the lower leg."""
    def bone(x, y, z):
        t, left = share * (1 - fade(z, low, top)), fade(x, -0.08, 0.08)
        k = knee * (1 - fade(z, 0.12, 0.26))
        return {'hips': 1 - t, 'legUpL': t * left * (1 - k), 'legUpR': t * (1 - left) * (1 - k), 'legLowL': t * left * k, 'legLowR': t * (1 - left) * k}
    return bone


def coat_skirt(color, low=0.225, wide=0.198):
    """The long lower half of a coat."""
    return [loft([(low, 0, 0, wide * 0.85, wide * 0.66), (low + 0.012, 0, 0, wide, wide * 0.79), (0.32, 0, 0, 0.17, 0.136), (0.42, 0, 0, 0.159, 0.127), (0.45, 0, 0, 0.13, 0.1)], color, with_legs(0.7), BP, 36)]


def pleated_skirt(color, low=0.255):
    def pleat(x, y, z):
        k = 1 + 0.045 * math.cos(16 * math.atan2(y, x)) * (1 - fade(z, 0.27, 0.33))
        return x * k, y * k, z
    return [loft([(low, 0, 0, 0.17, 0.14), (low + 0.008, 0, 0, 0.196, 0.165), (0.325, 0, 0, 0.152, 0.121), (0.4, 0, 0, 0.13, 0.1)], color, 'hips', 2.3, 92).bend(pleat)]


def cape(color, low=0.17):
    folds = lambda x, y, z: (x, y + 0.018 * math.cos(x * 42) * (1 - fade(z, 0.3, 0.6)), z)
    sway = lambda x, y, z: {'cape': 1 - fade(z, 0.5, 0.68), 'spine': fade(z, 0.5, 0.68)}
    sheet = loft([(low, 0, 0.2, 0.2, 0.01), (low + 0.01, 0, 0.2, 0.215, 0.016), (0.32, 0, 0.185, 0.2, 0.016), (0.5, 0, 0.155, 0.165, 0.018), (0.64, 0, 0.12, 0.135, 0.022), (0.685, 0, 0.07, 0.115, 0.02)], color, sway, 3, 60)
    knot = tube([(-0.115, 0.06, 0.685, 0.024), (-0.085, -0.075, 0.672, 0.02), (0, -0.108, 0.655, 0.018), (0.085, -0.075, 0.672, 0.02), (0.115, 0.06, 0.685, 0.024)], color, 'spine', 12, 0.7, side=(0, 0, 1))
    return [sheet.bend(folds), knot]


def backpack(color, pocket):
    parts = []
    for k in (1, -1):
        strap = [(0.075 * k, 0.09, 0.66, 0.021), (0.082 * k, 0.03, 0.693, 0.021), (0.09 * k, -0.055, 0.668, 0.021)]
        strap += [(x * k, body_y(x * k, z) - 0.007, z, 0.022) for x, z in ((0.095, 0.61), (0.103, 0.55), (0.118, 0.49))]
        strap += [(0.152 * k, -0.01, 0.452, 0.019), (0.135 * k, 0.09, 0.44, 0.018)]
        parts.append(tube(strap, color, 'spine', 12, 0.32, outline=0.7))
    parts.append(blob((0, 0.16, 0.545), (0.122, 0.075, 0.14), color, 'spine', 3, 28, 14))
    parts.append(blob((0, 0.225, 0.49), (0.085, 0.03, 0.062), pocket, 'spine', 3, 20, 10))
    parts.append(tube([(-0.03, 0.15, 0.682, 0.008), (0, 0.15, 0.708, 0.008), (0.03, 0.15, 0.682, 0.008)], pocket, 'spine', 8, outline=0.6))
    return parts


SIDES = ((1, 'L'), (-1, 'R'))


def _arm_bone(k, s):
    def bone(x, y, z):
        t = fade(((x * k - ELBOW[0]) + (ELBOW[2] - z)) / math.sqrt(2), -0.035, 0.035)
        return {f'armUp{s}': 1 - t, f'armLow{s}': t}
    return bone


def sleeves(color, cuff=None, stripe=None):
    parts = []
    for k, s in SIDES:
        f = lambda p, r: (p[0] * k, p[1], p[2], r)
        parts.append(tube([f(mid(SHOULDER, ELBOW, -0.2), 0.05), f(SHOULDER, 0.058), f(mid(SHOULDER, ELBOW, 0.5), 0.057), f(ELBOW, 0.054), f(mid(ELBOW, WRIST, 0.55), 0.054), f(mid(ELBOW, WRIST, 0.92), 0.045)], color, _arm_bone(k, s), 18, side=(0, 1, 0)))
        if cuff:
            parts.append(tube([f(mid(ELBOW, WRIST, 0.86), 0.047), f(mid(ELBOW, WRIST, 1.12), 0.046)], cuff, f'armLow{s}', 18, side=(0, 1, 0), steps=2, round_ends=False))
        if stripe:
            line = [((p[0] + 0.0405) * k, 0, p[2] + 0.0405, 0.011) for p in (mid(SHOULDER, ELBOW, 0.15), mid(SHOULDER, ELBOW, 0.6), ELBOW, mid(ELBOW, WRIST, 0.6))]
            parts.append(tube(line, stripe, _arm_bone(k, s), 8, 0.4, side=(0, 1, 0), outline=0))
    return parts


def short_sleeves(color, trim=None):
    parts = []
    for k, s in SIDES:
        f = lambda t, r: (*[c * (k if i == 0 else 1) for i, c in enumerate(mid(SHOULDER, ELBOW, t))], r)
        parts.append(tube([f(-0.2, 0.05), f(0, 0.058), f(0.4, 0.06), f(0.78, 0.062)], color, f'armUp{s}', 18, side=(0, 1, 0), round_ends=False))
        if trim:
            parts.append(tube([f(0.7, 0.064), f(0.84, 0.064)], trim, f'armUp{s}', 18, side=(0, 1, 0), steps=2, round_ends=False, outline=0.8))
    return parts


def bare_arms(skin=SKIN):
    out = []
    for k, s in SIDES:
        f = lambda p, r: (p[0] * k, p[1], p[2], r)
        out.append(tube([f(mid(SHOULDER, ELBOW, 0.4), 0.04), f(ELBOW, 0.039), f(WRIST, 0.034)], skin, _arm_bone(k, s), 16, side=(0, 1, 0)))
    return out


def hands(skin=SKIN):
    out = []
    for k, s in SIDES:
        at = (PALM[0] * k, 0, PALM[2])
        out.append(blob(at, (0.041, 0.047, 0.053), skin, f'hand{s}', 2.3, 18, 12).turn(0, -0.75 * k, 0, about=at))
        out.append(tube([(0.312 * k, -0.03, 0.428, 0.016), (0.318 * k, -0.057, 0.412, 0.017), (0.34 * k, -0.067, 0.394, 0.014)], skin, f'hand{s}', 10, outline=0.8))
    return out


def _leg_bone(s):
    def bone(x, y, z):
        t, up = fade(-z, -0.25, -0.17), fade(-z, -0.39, -0.33)
        return {'hips': 1 - up, f'legUp{s}': up * (1 - t), f'legLow{s}': up * t}
    return bone


def seat(color):
    return [blob((0, 0, 0.35), (0.128, 0.1, 0.055), color, 'hips', 2.4)]


def trousers(color, cuff=None, slim=1.0, low=0.108):
    parts = seat(color)
    for k, s in SIDES:
        rows = ((0.068, 0, 0.37, 0.074), (HIP[0], 0, HIP[2], 0.074), (0.08, 0, 0.27, 0.069 * slim), (KNEE[0], 0, KNEE[2], 0.064 * slim), (0.086, 0.002, 0.15, 0.061 * slim), (0.087, 0.004, low, 0.063 * slim))
        parts.append(tube([(x * k, y, z, r) for x, y, z, r in rows], color, _leg_bone(s), 20, round_ends=False))
        if cuff:
            parts.append(tube([(0.087 * k, 0.004, low + 0.03, 0.067), (0.087 * k, 0.004, low - 0.008, 0.067)], cuff, f'legLow{s}', 20, steps=2, round_ends=False))
    return parts


def shorts(color, low=0.225, trim=None):
    parts = seat(color)
    for k, s in SIDES:
        rows = ((0.068, 0, 0.37, 0.074), (0.074, 0, 0.35, 0.078), (0.08, 0, 0.28, 0.077), (0.082, 0, low, 0.079))
        parts.append(tube([(x * k, y, z, r) for x, y, z, r in rows], color, lambda x, y, z, s=s: {'hips': 1 - fade(-z, -0.39, -0.33), f'legUp{s}': fade(-z, -0.39, -0.33)}, 20, round_ends=False))
        if trim:
            parts.append(tube([(0.082 * k, 0, low + 0.02, 0.0805), (0.082 * k, 0, low - 0.004, 0.0805)], trim, f'legUp{s}', 20, steps=2, round_ends=False, outline=0.8))
    return parts


def bare_legs(skin=SKIN):
    return [tube([(HIP[0] * k, 0, 0.3, 0.05), (KNEE[0] * k, 0, KNEE[2], 0.046), (0.086 * k, 0.004, 0.08, 0.04)], skin, _leg_bone(s), 16) for k, s in SIDES]


def socks(color, stripe=None, high=0.165):
    out = []
    for k, s in SIDES:
        out.append(tube([(0.086 * k, 0.003, high, 0.051), (0.087 * k, 0.004, 0.07, 0.048)], color, f'legLow{s}', 16, steps=2, round_ends=False))
        if stripe:
            out.append(tube([(0.086 * k, 0.003, high - 0.012, 0.0525), (0.086 * k, 0.003, high - 0.028, 0.0525)], stripe, f'legLow{s}', 16, steps=2, round_ends=False, outline=0.3))
    return out


def shoes(color, top=None, sole=WHITE, laces=WHITE):
    parts = []
    for k, s in SIDES:
        foot, own = f'foot{s}', []

        def toe(x, y, z):  # a wide round toe, low at the front
            t = fade(-y, -0.05, 0.13)
            return 0.088 * k + (x - 0.088 * k) * (0.86 + 0.24 * t), y, z * (1 - 0.32 * t) if z > 0.024 else z
        own.append(blob((0.088 * k, -0.035, 0.058), (0.057, 0.105, 0.058), lambda x, y, z: sole if z < 0.024 else color, foot, 2.7, 30, 16).bend(toe))
        own.append(tube([(0.088 * k, 0.012, 0.075, 0.05), (0.088 * k, 0.008, 0.112, 0.05)], top or color, foot, 18, steps=2, round_ends=False))
        if laces:
            for y, z in ((-0.035, 0.112), (-0.066, 0.1)):
                own.append(tube([(0.088 * k - 0.032, y, z - 0.012, 0.0075), (0.088 * k, y - 0.004, z + 0.002, 0.0085), (0.088 * k + 0.032, y, z - 0.012, 0.0075)], laces, foot, 8, outline=0.45))
        parts += [p.turn(0, 0, 0.16 * k, about=(0.088 * k, 0, 0)) for p in own]
    return parts


def boots(color, rim=None, high=0.17):
    parts = shoes(color, sole=color, laces=None)
    for k, s in SIDES:
        parts.append(tube([(0.087 * k, 0.006, 0.07, 0.056), (0.086 * k, 0.004, high, 0.063)], color, f'legLow{s}', 20, steps=2, round_ends=False))
        parts.append(tube([(0.086 * k, 0.004, high - 0.014, 0.067), (0.086 * k, 0.004, high + 0.004, 0.067)], rim or color, f'legLow{s}', 20, steps=2, round_ends=False))
    return parts


# ---- movement -------------------------------------------------------------------------------

def blink(t, at):
    return 0.12 if abs(t - at) < 0.02 else 1


def idle(t):
    s = math.sin(2 * math.pi * t)
    out = {'spine': {'turn': (0.015 * s, 0, 0)}, 'head': {'turn': (-0.03 * s, 0, 0.05 * math.sin(2 * math.pi * t + 1))}, 'eyes': {'size': blink(t, 0.6)}}
    for a, k in (('L', 1), ('R', -1)):
        out[f'armUp{a}'] = {'turn': (0, (0.32 + 0.04 * s) * k, 0)}
        out[f'armLow{a}'] = {'turn': (-0.25, 0.1 * k, 0)}
    return out


def walk(t):
    a = 2 * math.pi * t
    s, c = math.sin(a), math.cos(a)
    out = {
        'hips': {'move': (0, 0, 0.022 * abs(c) - 0.006), 'turn': (0.05, 0.05 * s, -0.1 * s)},
        'spine': {'turn': (0.04, -0.04 * s, 0.2 * s)},
        'cape': {'turn': (0.3 + 0.08 * math.cos(2 * a), 0, 0.12 * s)},
        'head': {'turn': (-0.05, 0, -0.1 * s)},
    }
    for leg, k in (('L', 1), ('R', -1)):
        swing = s * k            # +1: this foot is in front
        lift = max(0, c * k)     # the foot travels forward while it is up
        out[f'legUp{leg}'] = {'turn': (-0.62 * swing - 0.3 * lift, 0, 0)}
        out[f'legLow{leg}'] = {'turn': (0.95 * lift + 0.1, 0, 0)}
        out[f'foot{leg}'] = {'turn': (0.25 * swing * (swing < 0) - 0.12, 0, 0)}
        out[f'armUp{leg}'] = {'turn': (0.75 * swing, 0.4 * k, 0)}
        out[f'armLow{leg}'] = {'turn': (-0.7, 0, 0)}
    return out


def sit(t):
    s = math.sin(2 * math.pi * t)
    out = {'hips': {'move': (0, 0.05, -0.285), 'turn': (-0.08, 0, 0)}, 'spine': {'turn': (0.1 + 0.02 * s, 0, 0)}, 'cape': {'turn': (0.75, 0, 0)}, 'head': {'turn': (0.02 * s, 0, 0.06 * s)}, 'eyes': {'size': blink(t, 0.4)}, 'mouth': {'size': 0.55}}
    for leg, k in (('L', 1), ('R', -1)):
        out[f'legUp{leg}'] = {'turn': (-1.42, 0, 0.3 * k)}
        out[f'legLow{leg}'] = {'turn': (0.08, 0, 0)}
        out[f'foot{leg}'] = {'turn': (0.12 + 0.06 * s * k, 0, 0)}
    return out


def cheer(t):
    a = 2 * math.pi * t
    up = abs(math.sin(a))
    out = {'hips': {'move': (0, 0, 0.11 * up - 0.02 * (1 - up))}, 'head': {'turn': (-0.12, 0.06 * math.sin(a), 0)}, 'mouth': {'size': 1.25}}
    for s, k in (('L', 1), ('R', -1)):
        out[f'armUp{s}'] = {'turn': (-0.15, -(1.35 + 0.15 * up) * k, 0)}
        out[f'armLow{s}'] = {'turn': (0, -(0.15 + 0.2 * math.sin(2 * a)) * k, 0)}
        out[f'legUp{s}'] = {'turn': (-0.3 * (1 - up), -0.12 * k * up, 0)}
        out[f'legLow{s}'] = {'turn': (0.6 * (1 - up) + 0.25 * up, 0, 0)}
        out[f'foot{s}'] = {'turn': (-0.3 * (1 - up) + 0.3 * up, 0, 0)}
    return out


def wave(t):
    s = math.sin(4 * math.pi * t)
    out = idle(t)
    out['armUpL'] = {'turn': (-0.3, -1.12, 0)}
    out['armLowL'] = {'turn': (0, -0.75 + 0.3 * s, 0)}
    out['head'] = {'turn': (0, 0.07, 0.03 * s)}
    out['mouth'] = {'size': 1.1}
    return out


def _armed(base, reach, look, left=None):
    """A movement with the right hand holding something."""
    def pose(t):
        out = base(t)
        s = math.sin(2 * math.pi * t)
        out['reachR'] = (reach[0], reach[1], reach[2] + 0.02 * s)
        out['gripR'] = {'look': look}
        if left:
            out['reachL'] = left
        return out
    return pose


def swing(t):
    """One wide blow from the right to the left with something long."""
    k = 1 - (1 - min(1, max(0, (t - 0.25) / 0.35))) ** 3
    back = fade(t, 0, 0.22) * (1 - fade(t, 0.75, 1))
    a = back * (-1.3 + 2.5 * k)  # the turn of the arm and the chest
    out = idle(0)
    out['spine'] = {'turn': (0.05 * back, 0, a * 0.4)}
    out['legUpL'], out['legUpR'] = {'turn': (-0.25 * back, 0, 0)}, {'turn': (0.2 * back, 0, 0)}
    out['reachR'] = (0.35 * back + 0.75 * math.sin(a) - 0.25 * (1 - back), -0.75 * math.cos(a) * (0.6 + 0.4 * back), -0.25 - 0.1 * (1 - back))
    out['gripR'] = {'look': (-1.2 * (1 - k * back) * (1 - 0.35 * back), 0, a)}
    return out


def shoot(t):
    kick = max(0, 1 - t / 0.35) * fade(t, 0, 0.04)
    out = idle(0)
    out['reachR'], out['reachL'] = (0.3, -0.72 + 0.12 * kick, -0.3 + 0.04 * kick), (-0.42, -0.86 + 0.1 * kick, -0.24)
    out['gripR'] = {'look': (-0.18 * kick, 0, 0)}
    return out


CLIPS = [
    ('idle', 90, idle), ('walk', 24, walk), ('sit', 90, sit), ('cheer', 32, cheer), ('wave', 60, wave),
    ('hold', 90, _armed(idle, (-0.36, -0.5, -0.2), (-1.2, -0.25, 0))), ('staff', 90, _armed(idle, (-0.42, -0.55, -0.28), (0, 0, 0))),
    ('aim', 90, _armed(idle, (0.3, -0.72, -0.3), (0, 0, 0), (-0.42, -0.86, -0.24))), ('shoot', 15, shoot), ('swing', 24, swing),
]


def grow(point, about, size):
    return tuple(a + (p - a) * size for p, a in zip(point, about))


@dataclass
class Build:
    """How a body differs from Bean's, on whom all clothes are cut. Heights are in metres before `size`."""
    wide: float = 1.0
    deep: float = 1.0
    hip: float = 0.36      # height of the hips
    neck: float = 0.715    # height of the chin
    arm: float = 1.0       # length
    arm_thick: float = 1.0
    leg_thick: float = 1.0
    hand: float = 1.0
    foot: float = 1.0
    head: float = 1.13
    face: tuple = (1.0, 1.0, 1.0)
    size: float = 1.0      # everything at once

    def height(self, z):
        marks = ((0, 0), (0.1, 0.1 * self.foot), (0.36, self.hip), (0.715, self.neck))
        for (a, b), (c, d) in zip(marks, marks[1:]):
            if z <= c or c == 0.715:
                return b + (z - a) * (d - b) / (c - a)

    def trunk(self, p):
        return p[0] * self.wide, p[1] * self.deep, self.height(p[2])

    def on_head(self, p):
        base = (0, NECK[1] * self.deep, self.neck)
        return tuple(b + (v - n) * self.head * f for v, n, b, f in zip(p, NECK, base, self.face))

    def on_arm(self, p):
        k = 1 if p[0] > 0 else -1
        x, y, z = p[0] * k - SHOULDER[0], p[1], p[2] - SHOULDER[2]
        r = math.sqrt(0.5)
        along, off = (x - z) * r, (x + z) * r  # arms hang at 45 degrees
        wrist = (WRIST[0] - SHOULDER[0] + SHOULDER[2] - WRIST[2]) * r
        thick = self.arm_thick + (self.hand - self.arm_thick) * fade(along, wrist - 0.02, wrist + 0.02)
        along = along * self.arm if along < wrist else wrist * self.arm + (along - wrist) * self.hand
        off *= thick
        s = self.trunk(SHOULDER)
        return (s[0] + (along + off) * r) * k, y * thick, s[2] + (off - along) * r

    def on_leg(self, p):
        c = 0.082 if p[0] > 0 else -0.082
        k = self.foot if p[2] < 0.1 else self.foot + (self.leg_thick - self.foot) * fade(p[2], 0.1, 0.16)
        return c * self.wide + (p[0] - c) * k, p[1] * k, self.height(p[2])

    def on_foot(self, p):
        c = 0.088 if p[0] > 0 else -0.088
        return c * self.wide + (p[0] - c) * self.foot, p[1] * self.foot, p[2] * self.foot

    def place(self, p, bones):
        out = [0.0, 0.0, 0.0]
        for bone, share in bones.items():
            way = (self.on_head if bone in ('head', 'eyes', 'mouth') else self.on_arm if bone[:3] == 'arm' or bone[:4] in ('hand', 'grip')
                   else self.on_leg if bone[:3] == 'leg' else self.on_foot if bone[:4] == 'foot' else self.trunk)
            for i, v in enumerate(way(p)):
                out[i] += v * share * self.size
        return tuple(out)


def person(name, title, pieces, build=Build(), clips=None):
    model = Model('characters', name, title)
    model.bones = {}
    for bone, (parent, a, b) in bones().items():
        # a joint belongs to the bone above it, except where a limb begins
        model.bones[bone] = (parent, build.place(a, {'spine' if bone[:5] == 'armUp' else 'hips' if bone[:5] == 'legUp' else bone: 1}), build.place(b, {bone: 1}))
    for piece, parts in pieces.items():
        for part in parts:
            if part.bone in ('head', 'eyes', 'mouth'):
                part.turn(NOD, about=NECK)
            part.bone = part.weights()
            total = [sum(w.values()) or 1 for w in part.bone]
            part.verts = part.verts * 1.0
            part.verts[:] = [build.place(v, {b: s / t for b, s in w.items()}) for v, w, t in zip(part.verts, part.bone, total)]
        model.add(piece, parts)
    model.clips = [(n, f, _sized(m, build.size * build.hip / 0.36)) for n, f, m in clips or CLIPS]
    return model


def _sized(movement, size):
    """The same movement for a taller or smaller body."""
    def pose(t):
        want = movement(t)
        for w in want.values():
            if isinstance(w, dict) and 'move' in w:
                w['move'] = tuple(v * size for v in w['move'])
        return want
    return pose
