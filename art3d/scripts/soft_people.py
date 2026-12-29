# Author: Vu Le Minh
"""People of the second generation ("ver02"): the same body, bones and movements as in people.py, with
real fingers, soft hair in locks, drawn eyes and sewn clothes. Everything is made with soft.py.

Lengths are for Bean. What belongs to the head is made where people.py has it and then put on the neck.
"""
import math
import os
import time

import numpy as np

from mathutils import Matrix

import people
from kit import turned
from people import ANKLE, ELBOW, HIP, KNEE, NECK, NOD, PALM, SHOULDER, WRIST, mid
from soft import (Figure, Form, Skin, bump, curve, cut, egg, fade, flat_line, flat_shape, join, keep, length, loft, mirrored, rope, sculpt, sheet, skin_of, slits,
                  smax, spin, swell, wash)

SKIN, SKIN_RED, SKIN_DEEP, BLUSH = '#fbcb9f', '#f3a27c', '#e58f68', '#f59a80'
HAIR, HAIR_LIGHT, HAIR_DARK, WHITE = '#33282a', '#6a5350', '#1e1618', '#ffffff'
HEAD_SIZE = 1.13

# ---- helpers -----------------------------------------------------------------------------------------


def on_head(*skins):
    """From the place where heads are made to their place on the neck."""
    turn, neck = spin(NOD), np.array(NECK)
    for s in flat(skins):
        s.pts = (s.pts - neck) @ turn.T * HEAD_SIZE + neck
        s.normal = s.normal @ turn.T
    return flat(skins)


def flat(things):
    return [x for t in things for x in (flat(t()) if callable(t) else flat(t) if isinstance(t, (list, tuple)) else [t])]


def both(*skins):
    """The left side, and the same thing for the right."""
    out = flat(skins)
    side = lambda b: b[:-1] + {'L': 'R', 'R': 'L'}[b[-1]] if b[-1] in 'LR' else b
    return out + [Skin(s.pts * (-1, 1, 1), s.faces[:, ::-1], s.normal * (-1, 1, 1), s.color, {side(b): w for b, w in s.bones.items()}, s.outline, s.look, s.shade) for s in out]


def front_of(form, start=-0.32, axis=1, way=1):
    """The place where a line from the front first meets a shape: f(x, z) gives y. axis 2, way -1: from above, f(x, y) gives z."""
    def y(a, b):
        a, b = np.broadcast_arrays(np.atleast_1d(np.asarray(a, float)), np.atleast_1d(np.asarray(b, float)))
        t = np.full(len(a), float(start))
        at = lambda: np.stack([a, t, b], 1) if axis == 1 else np.stack([a, b, t], 1)
        for _ in range(60):
            t = t + way * np.clip(form(at()), -0.02, 0.04) * 0.8
        return t
    return y


def turned_round(p, cx=0.0, cy=0.0):
    """The way round an upright axis: 0 in front, positive to the left of the figure."""
    return np.arctan2(p[:, 0] - cx, cy - p[:, 1])


# ---- head ----------------------------------------------------------------------------------------------

def _head_form(grown=0.0):
    """`grown` 0 is a child with round cheeks, 1 a grown-up with a jaw."""
    if grown:
        g = grown
        skull = egg((0, 0, 0.88), (0.164, 0.148, 0.17), 2.2)
        jaw = mirrored(egg((0.066 + 0.012 * g, -0.045, 0.808), (0.078, 0.08, 0.074)))
        chin = egg((0, -0.062, 0.752), (0.05 + 0.022 * g, 0.058, 0.044), 2.2)
        return join(0.05, skull, jaw, chin)
    skull = egg((0, 0, 0.88), (0.164, 0.148, 0.17), 2.15)
    cheeks = mirrored(egg((0.075, -0.062, 0.812), (0.074, 0.074, 0.062)))
    chin = egg((0, -0.07, 0.758), (0.052, 0.05, 0.04))
    return join(0.06, skull, cheeks, chin)


stitch = lambda d, at: bump(d, at, 0.0017)  # the dent of a seam
FACE = _head_form()
face_y = front_of(FACE)
EYE_X, EYE_Z = 0.0725, 0.87


def use_face(grown):
    """Everything that lies on the face follows the head that was chosen last."""
    global FACE, face_y
    FACE = _head_form(grown)
    face_y = front_of(FACE)


def disc(center, radius, paint, bone, lift, p=2.0, front=None, seg=48, rings=8, look='eye', wobble=None):
    (cx, cz), (rx, rz), front = center, radius, front or face_y

    def at(u, v):
        a = 2 * math.pi * u
        c, s = np.cos(a), np.sin(a)
        k = (np.abs(c) ** p + np.abs(s) ** p) ** (-1 / p) * np.maximum(v, 1e-3)
        x, z = cx + rx * c * k, cz + rz * s * k
        return np.stack([x, front(x, z) - lift, z], 1)
    return sheet(at, seg, rings, paint, bone, look, wrap=True)


def between(low, high, half, paint, bone, lift, center=0.0, front=None, nu=40, nv=8, look='eye'):
    """A sticker between two curves z(x), from -half to half."""
    front = front or face_y

    def at(u, v):
        x = half * np.sin((u - 0.5) * math.pi)
        z = low(x) + (high(x) - low(x)) * v
        return np.stack([center + x, front(center + x, z) - lift, z], 1)
    return sheet(at, nu, nv, paint, bone, look)


def head(ears=True, size=1.0, blush=0.75):
    """The head with a round nose and ears, softly rouged."""
    nose = egg((0, float(face_y(0, 0.838)[0]) - 0.001, 0.838), (0.0135 * size, 0.0125 * size, 0.0105 * size))
    if size > 1:  # a grown-up nose has a bridge
        nose = join(0.012, nose, rope([(0, float(face_y(0, 0.838)[0]) - 0.0035, 0.842, 0.0105), (0, float(face_y(0, 0.862)[0]) + 0.002, 0.866, 0.0072), (0, float(face_y(0, 0.885)[0]) + 0.006, 0.888, 0.005)]))
    ear_turn = spin(0, 0.14, -0.5)
    spot = np.array((0.176, 0.01, 0.855))
    shell = egg(spot, (0.0175, 0.039, 0.052), 2.1, rot=ear_turn)
    local = lambda x, y, z: tuple(spot + ear_turn @ np.array((x, y, z)))
    bowl = egg(local(0.017, 0.0, 0.002), (0.013, 0.023, 0.035), rot=ear_turn)
    ridge = rope([(*local(0.006, 0.006, 0.022), 0.0035), (*local(0.008, -0.009, 0.012), 0.005), (*local(0.008, -0.004, -0.006), 0.0045), (*local(0.007, -0.013, -0.018), 0.003)])
    ear = join(0.005, cut(0.012, shell, bowl), ridge)
    form = join(0.012, FACE, nose, mirrored(ear)) if ears else join(0.012, FACE, nose)
    ax = lambda p: np.abs(p[:, 0])
    near = lambda x, z, rx, rz: (lambda p: np.exp(-(((ax(p) - x) / rx) ** 2 + ((p[:, 2] - z) / rz) ** 2)) * fade(-p[:, 1], 0.0, 0.05))
    paint = wash(SKIN, (lambda p: blush * near(0.1, 0.806, 0.036, 0.026)(p), BLUSH), (lambda p: 0.42 * near(0, 0.838, 0.014, 0.012)(p), SKIN_RED),
                 (lambda p: 0.75 * fade(-bowl(p), -0.008, 0.006) if ears else 0 * ax(p), SKIN_RED), (lambda p: 0.3 * fade(ax(p), 0.175, 0.2), SKIN_RED))
    return [sculpt(form, 0.0036, paint, 'head', look='skin', folds=0.8)]


def neck():
    return [sculpt(rope([(0, 0.004, 0.6, 0.05), (0, 0.004, 0.7, 0.052), (0, 0.004, 0.78, 0.054)]), 0.006, wash(SKIN, (lambda p: 0.5 * fade(p[:, 2], 0.66, 0.71), SKIN_DEEP)), 'neck', 0, 'skin')]


def eyes(size=1.0, lashes=0):
    """`lashes` is how many long ones there are on the outside."""
    out = []
    w, h = 0.0285 * size, 0.0335 * size
    for k in (1, -1):
        cx, ix = EYE_X * k, (EYE_X - 0.0025) * k
        up = lambda p: (p[:, 2] - EYE_Z) / h
        out.append(disc((cx, EYE_Z), (w, h), wash('#fffdfa', (lambda p: 0.8 * fade(up(p), 0.25, 1.0), '#c9bfd3')), 'eyes', 0.0014, 2.2))
        out.append(disc((ix, EYE_Z - 0.0005), (0.0205 * size, 0.0285 * size), wash('#3a2019', (lambda p: 0.95 * fade(-up(p), 0.0, 0.75), '#a5673d'), (lambda p: 0.35 * fade(-up(p), 0.45, 0.85), '#d99a5e')), 'eyes', 0.0026))
        out.append(disc((ix, EYE_Z + 0.001), (0.0125 * size, 0.0185 * size), '#150b0b', 'eyes', 0.0034, seg=36, rings=5))
        out.append(disc((ix - 0.0062 * size, EYE_Z + 0.0125 * size), (0.0066 * size, 0.0078 * size), WHITE, 'eyes', 0.0044, seg=24, rings=4))
        out.append(disc((ix + 0.0075 * size, EYE_Z - 0.0115 * size), (0.003 * size, 0.0034 * size), '#ffeedd', 'eyes', 0.0044, seg=18, rings=3))

        def lash(u, v):  # thick above, thin at both ends, a little longer on the outside
            a = math.radians(-2) + math.radians(172) * u
            thick = 0.0066 * size * np.sin(np.clip(u, 0, 1) * math.pi) ** 0.7 + 0.0006 + 0.0022 * size * bump(u, 0.13, 0.1)
            r = 1 + (v - 0.3) * thick / h
            x, z = cx + k * w * np.cos(a) * r * 1.01, EYE_Z + h * np.sin(a) * r * 1.01
            return np.stack([x, face_y(x, z) - 0.0052, z], 1)
        out.append(sheet(lash, 40, 4, '#2a1a18', 'eyes', 'eye'))
        for i in range(lashes):
            a = math.radians((8, 27, 46)[i])
            way = a - 0.32

            def flick(u, v, a=a, way=way, i=i):
                r = u * (0.0135, 0.0125, 0.009)[i] * size
                side = (v - 0.5) * 0.0042 * size * (1 - u) ** 0.8
                x = cx + k * (w * np.cos(a) * 1.02 + r * np.cos(way + 0.5 * u) - side * np.sin(way))
                z = EYE_Z + h * np.sin(a) * 1.02 + r * np.sin(way + 0.5 * u) + side * np.cos(way)
                return np.stack([x, face_y(x, z) - 0.0054, z], 1)
            out.append(sheet(flick, 8, 2, '#2a1a18', 'eyes', 'eye'))
    return out


def brows(color=HAIR, high=0.945, thick=0.0078):
    line = [(0.04, high - 0.0045, thick * 0.55), (0.056, high + 0.0035, thick * 0.95), (0.075, high + 0.006, thick), (0.094, high + 0.001, thick * 0.75), (0.109, high - 0.0085, thick * 0.22)]
    form = rope([(x, float(face_y(x, z)[0]) - 0.001, z, r) for x, z, r in line], flat=0.55, side=(0.2, 0, 1))
    return both(sculpt(form, 0.0022, wash(color, (lambda p: 0.4 * fade(p[:, 2], high, high + 0.012), HAIR_LIGHT)), 'head', 0, 'hair', folds=0))


def grown_eyes(white, iris, lashes=0):
    """Smaller eyes that look straight ahead, under a drawn lid."""
    out, (w, h), (iw, ih) = [], white, iris
    for k in (1, -1):
        cx = EYE_X * k
        up = lambda p: (p[:, 2] - EYE_Z) / h
        out.append(disc((cx, EYE_Z), (w, h), wash('#fffdfa', (lambda p: 0.8 * fade(up(p), 0.2, 1.0), '#c9bfd3')), 'eyes', 0.0014, 2.15))
        out.append(disc((cx, EYE_Z), (iw, ih), wash('#38201a', (lambda p: 0.9 * fade(-up(p), 0.0, 0.75), '#8f5a38')), 'eyes', 0.0026))
        out.append(disc((cx, EYE_Z + 0.0005), (iw * 0.58, ih * 0.6), '#150b0b', 'eyes', 0.0034, seg=30, rings=4))
        out.append(disc((cx - 0.3 * iw, EYE_Z + 0.42 * ih), (0.3 * iw, 0.3 * ih), WHITE, 'eyes', 0.0044, seg=20, rings=3))

        def lid(u, v):
            a = math.radians(-6) + math.radians(184) * u
            thick = 0.0056 * np.sin(np.clip(u, 0, 1) * math.pi) ** 0.6 + 0.0008 + 0.002 * bump(u, 0.1, 0.1)
            r = 1 + (v - 0.3) * thick / h
            x, z = cx + k * w * np.cos(a) * r * 1.02, EYE_Z + h * np.sin(a) * r * 1.02
            return np.stack([x, face_y(x, z) - 0.0052, z], 1)
        out.append(sheet(lid, 40, 4, '#2a1a18', 'eyes', 'eye'))

        def under(u, v):  # a soft line below
            a = math.radians(-28) - math.radians(124) * u
            x = cx + k * w * np.cos(a) * (1.05 + 0.05 * v)
            z = EYE_Z + h * np.sin(a) * (1.05 + 0.09 * v * np.sin(u * math.pi))
            return np.stack([x, face_y(x, z) - 0.0012, z], 1)
        out.append(sheet(under, 24, 2, '#b8724f', 'eyes', 'skin'))
        for i in range(lashes):
            a = math.radians((6, 26, 46)[i])

            def flick(u, v, a=a, i=i):
                r, side = u * (0.0115, 0.01, 0.007)[i], (v - 0.5) * 0.0038 * (1 - u) ** 0.8
                way = a - 0.3 + 0.5 * u
                x = cx + k * (w * np.cos(a) * 1.02 + r * np.cos(way) - side * np.sin(way))
                z = EYE_Z + h * np.sin(a) * 1.02 + r * np.sin(way) + side * np.cos(way)
                return np.stack([x, face_y(x, z) - 0.0054, z], 1)
            out.append(sheet(flick, 8, 2, '#2a1a18', 'eyes', 'eye'))
    return out


def smile(wide=0.05, z=0.787, up=0.0125, thick=0.0044):
    """A closed mouth."""
    line = lambda x: z + up * (np.abs(x) / wide) ** 2.1
    body = lambda x: thick * np.maximum(0, 1 - np.abs(x / wide) ** 3) ** 0.7 + 0.0006
    lip = between(lambda x: line(x * 0.5) - 0.0155, lambda x: line(x * 0.5) - 0.0118, 0.016, '#dd8c66', 'mouth', 0.0012, look='skin')
    ends = both(disc((wide + 0.001, z + up), (0.0042, 0.0036), '#9b5038', 'mouth', 0.0022, seg=16, rings=3))
    return [between(lambda x: line(x) - body(x) / 2, lambda x: line(x) + body(x) / 2, wide, '#6b332a', 'mouth', 0.0026), lip, *ends]


def grin(wide=0.049, z=0.807, tall=0.034):
    """A broad smile that shows the teeth."""
    high = lambda x: z + 0.0085 * (x / wide) ** 2 - 0.002
    low = lambda x: high(x) - tall * np.maximum(0, 1 - np.abs(x / wide) ** 2.4) ** 0.75
    out = [between(low, high, wide, '#6e2a28', 'mouth', 0.0014)]
    inner = wide * 0.94
    out.append(between(lambda x: low(x / 0.95) + 0.0034, lambda x: high(x) - 0.0022, inner, wash('#fffdf8', (lambda p: 0.4 * fade(p[:, 2], z - 0.008, z + 0.004), '#d8cfd6'), (lambda p: 0.35 * fade(-p[:, 2], -z + tall * 0.6, -z + tall), '#e6b9b4')), 'mouth', 0.003))

    def rim(u, v):
        a = u * 2
        x = np.where(a < 1, wide * np.sin((a - 0.5) * math.pi), wide * np.sin((1.5 - a) * math.pi))
        zz = np.where(a < 1, high(x), low(x)) + np.where(a < 1, 1, -1) * (v - 0.45) * 0.0036
        x = x * (1 + (v - 0.45) * 0.05)
        return np.stack([x, face_y(x, zz) - 0.0038, zz], 1)
    out.append(sheet(rim, 72, 3, '#5a2422', 'mouth', 'eye', wrap=True))
    out += both(disc((wide + 0.004, z + 0.0085), (0.0035, 0.006), '#e08c6a', 'mouth', 0.0014, seg=16, rings=3, look='skin'))
    return out


def mouth(wide=0.0445, z=0.8115, tall=0.043):
    """An open smile with the upper teeth and the tongue."""
    high = lambda x: z + 0.0045 * (x / wide) ** 2 - 0.001
    low = lambda x: high(x) - tall * np.maximum(0, 1 - np.abs(x / wide) ** 2.3) ** 0.72
    out = [between(low, high, wide, wash('#7c2f2b', (lambda p: fade(p[:, 2], z - 0.03, z - 0.004), '#4c1a1c')), 'mouth', 0.0014)]
    inner = wide * 0.86
    out.append(between(lambda x: np.maximum(low(x) + 0.0015, high(x) - 0.0135 + 0.002 * (x / inner) ** 2), lambda x: high(x) - 0.0012, inner, wash('#fffdf8', (lambda p: 0.5 * fade(p[:, 2], z - 0.008, z + 0.004), '#d8cfd6')), 'mouth', 0.0032))
    half = wide * 0.66
    tip = lambda x: z - tall + 0.021 - 0.011 * (x / half) ** 2 - 0.0022 * bump(x, 0, 0.004)
    out.append(between(lambda x: low(x) + 0.0016, lambda x: np.maximum(low(x) + 0.0016, tip(x)), half, wash('#ee7f7c', (lambda p: 0.6 * fade(p[:, 2], z - tall + 0.008, z - tall + 0.02), '#f9a49b')), 'mouth', 0.0026))

    def rim(u, v):
        a = u * 2
        x = np.where(a < 1, wide * np.sin((a - 0.5) * math.pi), wide * np.sin((1.5 - a) * math.pi))
        edge = np.where(a < 1, high(x), low(x))
        zz = edge + np.where(a < 1, 1, -1) * (v - 0.45) * 0.0036
        x = x * (1 + (v - 0.45) * 0.05)
        return np.stack([x, face_y(x, zz) - 0.0038, zz], 1)
    out.append(sheet(rim, 72, 3, '#5a2422', 'mouth', 'eye', wrap=True))
    return out


def glasses(frame='#4a2b22', light='#80533f', rx=0.0585, rz=0.0475, box=3.2, thick=1.0):
    """Horn-rimmed glasses, heavier above than below, with hinges and arms behind the ears."""
    out, z0 = [], EYE_Z + 0.0015
    plane = lambda x, z: face_y(np.abs(x) * 0.9, np.full_like(x, EYE_Z)) - 0.0145 + 0.0 * z

    def outline(a, grow=0.0):
        c, s = np.cos(a), np.sin(a)
        k = (np.abs(c) ** box + np.abs(s) ** box) ** (-1 / box)
        x, z = (rx + grow) * c * k, (rz + grow) * s * k
        return EYE_X + 0.0012 + x * (1 + 0.08 * z / rz), z0 + z + 0.003 * (x / rx) * (z > 0)
    a = np.linspace(0, 2 * math.pi, 48, endpoint=False)
    x, z = outline(a)
    r = (0.0046 + 0.0017 * np.sin(a).clip(0) ** 0.7) * thick
    rim = rope(np.stack([x, plane(x, z), z, r], 1), steps=2, closed=True)
    corner = float(EYE_X + rx)
    hinge = rope([(corner - 0.002, float(plane(np.array([corner]), 0)[0]), z0 + 0.026, 0.0062), (corner + 0.0085, float(plane(np.array([corner]), 0)[0]) + 0.012, z0 + 0.028, 0.0056)])
    arm = rope([(corner + 0.0085, float(plane(np.array([corner]), 0)[0]) + 0.012, z0 + 0.028, 0.0052), (0.1595, -0.062, z0 + 0.0275, 0.0046), (0.171, -0.012, z0 + 0.026, 0.0044), (0.1735, 0.034, z0 + 0.018, 0.0044)], flat=0.6, side=(0, 0, 1))
    y0 = float(plane(np.array([0.014]), 0)[0])
    bridge = rope([(-0.0165, y0, z0 + 0.019, 0.0056), (-0.007, y0 - 0.003, z0 + 0.0255, 0.0052), (0.007, y0 - 0.003, z0 + 0.0255, 0.0052), (0.0165, y0, z0 + 0.019, 0.0056)])
    form = join(0.004, mirrored(join(0.004, rim, hinge, arm)), bridge)
    out.append(sculpt(form, 0.0021, wash(frame, (lambda p: 0.55 * fade(p[:, 2], z0 + 0.03, z0 + 0.055), light)), 'head', 0.45, 'shiny', folds=0.3))
    studs = [egg((corner - 0.0005, float(plane(np.array([corner]), 0)[0]) - 0.0058, z0 + 0.0265), (0.0028, 0.0016, 0.0018))]
    out += both(sculpt(studs[0], 0.0009, '#e9d6b0', 'head', 0, 'shiny', folds=0))
    lenses = []
    for k in (1, -1):
        def at(u, v):
            x, z = outline(2 * math.pi * u)
            x, z = EYE_X + (x - EYE_X) * v, z0 + (z - z0) * v
            return np.stack([x * k, plane(x, z), z], 1)
        lenses.append(sheet(at, 40, 4, WHITE, 'head', 'lens', wrap=True))
    return out, lenses


# ---- hair ------------------------------------------------------------------------------------------------

HAIR_AT, HAIR_R = np.array((0, 0.006, 0.885)), np.array((0.171, 0.16, 0.176))


def on_scalp(round_, down, lift=0.0):
    """A point of the hair: `round_` from the front to the left, `down` from the crown; both are angles."""
    way = np.array((math.sin(down) * math.sin(round_), -math.sin(down) * math.cos(round_), math.cos(down)))
    return HAIR_AT + way * (HAIR_R + lift)


def lock(start, end, thick, lift=(0.0, 0.006, 0.0), flat_=0.55, tip=0.0015):
    """One lock of hair combed over the head from one angle to another; it ends in a tip."""
    (r0, d0), (r1, d1) = start, end
    pts, sides = [], []
    for t, w, l in ((0, 0.6, lift[0]), (0.25, 1.0, lift[1]), (0.5, 0.86, lift[1]), (0.75, 0.48, (lift[1] + lift[2]) / 2), (1, 0, lift[2])):
        a = r0 + (r1 - r0) * t ** 1.25
        p = on_scalp(a, d0 + (d1 - d0) * t, l)
        pts.append((*p, max(tip, thick * w)))
        sides.append((math.cos(a), math.sin(a), 0))
    sides = curve(sides, 6)[:-1]
    return rope(pts, 6, flat_, sides)


def _hairline(p):
    """How far below the edge of the hair a point is."""
    a = np.abs(turned_round(p, *HAIR_AT[:2]))
    edge = np.interp(a, (0, 0.75, 1.0, 1.18, 1.45, 1.8, 2.3, 3.15), (1.0, 0.992, 0.965, 0.9, 0.905, 0.835, 0.79, 0.785))
    return edge - p[:, 2]


def _hair_paint(p, n):
    up = (p[:, 2] - 0.8) / 0.25
    a = turned_round(p, *HAIR_AT[:2])
    band = bump(p[:, 2], 0.985 + 0.012 * np.sin(a * 9), 0.024) * (0.55 + 0.45 * np.sin(a * 23 + 2 * np.sin(a * 5)))
    return wash(HAIR, (lambda q: 0.62 * np.clip(band, 0, 1) * fade(n[:, 2], -0.1, 0.5), HAIR_LIGHT), (lambda q: 0.5 * fade(-up, -0.35, 0.1), HAIR_DARK))(p, n)


TUFTS = ((-1.25, 0.86, 0.082), (-1.7, 0.6, 0.085), (1.2, 0.68, 0.092), (1.75, 0.95, 0.075), (0.75, 0.44, 0.08))


def hair(hat=False, seed=4, tufts=TUFTS, part=0.42, calm=1.0):
    """Short boy's hair in soft locks. Under a hat only the fringe, the temples and the neck show."""
    rnd = np.random.default_rng(seed)
    j = lambda s: float(rnd.uniform(-s, s))
    base = keep(0.012, egg(HAIR_AT, HAIR_R * (0.985 if hat else 1.0), 2.1), _hairline)
    locks = []
    low = lambda a: float(np.interp(abs(a), (0, 0.7, 0.95, 1.12, 1.4, 1.75, 2.2, 3.15), (1.17, 1.17, 1.3, 1.6, 1.5, 1.9, 2.13, 2.17)))
    for i in range(26):  # the lowest row makes the edge
        a = -math.pi + (i + 0.5) * 2 * math.pi / 26
        front = abs(a) < 0.95
        sweep = (-0.2 if a < part else 0.17) if front else 0.05 * (1 if a > 0 else -1)
        long = 0.07 * (i % 2) + j(0.03) if front else j(0.05)
        locks.append(lock((a, 0.72 if front else 0.98), (a + sweep + j(0.04), low(a) + long), 0.0225, (0, 0.0 if hat else 0.007, 0.005 if front else 0.002)))
    for k in (1, -1):  # in front of the ears
        locks.append(lock((1.1 * k, 1.05), (1.2 * k, 1.66), 0.016, (0, 0.002, 0.0)))
    if not hat:
        for i in range(19):
            a = -math.pi + (i + 0.2) * 2 * math.pi / 19
            locks.append(lock((a, 0.42), (a + (-0.26 if a < part else 0.22) + j(0.08), low(a) - 0.25 + j(0.07)), 0.0315, (0.004, 0.012 * calm, 0.017 * calm)))
        for i in range(11):
            a = -math.pi + (i + 0.6) * 2 * math.pi / 11
            locks.append(lock((a - 0.35, 0.08), (a + 0.25 + j(0.1), 0.95 + j(0.08)), 0.037, (0.008 * calm, 0.017 * calm, 0.025 * calm)))
        for a, d, out in tufts:  # tufts that never lie down
            p0, p1, p2, p3 = on_scalp(a * 0.7, d * 0.35, 0.012), on_scalp(a * 0.9, d * 0.75, 0.028), on_scalp(a, d * 1.05, 0.05), on_scalp(a * 1.04, d * 1.2, out)
            locks.append(rope([(*p0, 0.03), (*p1, 0.031), (*p2, 0.02), (*p3, 0.001)], 6, 0.5, (math.cos(a), math.sin(a), 0)))
    form = join(0.0035 if hat else 0.006, base, *locks)
    return [sculpt(form, 0.0029, _hair_paint, 'head', 0.7, 'hair', folds=1.0, share=0.34)]


def long_hair(hat=False, hood=False, low=0.712, seed=3, part=0.42, fringe=1.0):
    """Straight hair to the shoulders, in locks that turn in at the tips, with a fringe combed to one side."""
    rnd = np.random.default_rng(seed)
    j = lambda s: float(rnd.uniform(-s, s))
    base = keep(0.012, egg(HAIR_AT, HAIR_R * (0.985 if hat else 1.015), 2.1), lambda p: _hairline(p) - 0.004)

    def side(a, z, out=0.0):
        """A point of the curtain, `a` round from the front, at a height below the ears."""
        rx = float(np.interp(z, (0.7, 0.735, 0.79, 0.86, 0.92), (0.176, 0.189, 0.19, 0.182, 0.175))) + out
        ry = float(np.interp(z, (0.7, 0.735, 0.79, 0.86, 0.92), (0.146, 0.158, 0.163, 0.162, 0.162))) + out
        return np.array((rx * math.sin(a), 0.008 - ry * math.cos(a), z))

    def strand(a, thick, end, start=0.55, out=0.0, turn_in=0.012, sway=0.0):
        pts, sides = [], []
        for d in (start, (start + 1.35) / 2, 1.35):
            pts.append((*on_scalp(a, d, 0.004 + out), thick * (0.75 if d == start else 1)))
        for t in (0.35, 0.65, 0.88, 1.0):
            z = 0.9 + (end - 0.9) * t
            pts.append((*side(a + sway * t * t, z, out + 0.004 * math.sin(t * 3) - turn_in * t ** 5), thick * (1.05, 1.0, 0.66, 0.05)[(0.35, 0.65, 0.88, 1.0).index(t)]))
        sides = curve([(math.cos(a), math.sin(a), 0)] * len(pts), 5)[:-1]
        return rope(pts, 5, 0.5, sides)
    locks = []
    if not hood:
        curtain = loft([(low + 0.022, 0, 0.012, 0.166, 0.14), (0.76, 0, 0.01, 0.18, 0.153), (0.83, 0, 0.008, 0.179, 0.156), (0.9, 0, 0.006, 0.17, 0.155), (0.96, 0, 0.006, 0.15, 0.14)], 2.1, 0.02)
        inside = loft([(low - 0.05, 0, -0.004, 0.15, 0.124), (0.76, 0, -0.004, 0.152, 0.128), (0.84, 0, -0.01, 0.14, 0.12)], 2.1, 0.02)
        back = keep(0.02, cut(0.01, curtain, inside), lambda p: -(p[:, 1] + 0.012 + 0.03 * fade(p[:, 2], 0.86, 0.96)))
        base = join(0.012, base, back)
        n = 19
        for i in range(n):
            a = 1.5 + (2 * math.pi - 3.0) * (i + 0.5) / n
            locks.append(strand(a + j(0.03), 0.0285 + j(0.003), low + 0.012 * (i % 2) + j(0.006), 0.7 if hat else 0.5, 0.0, sway=j(0.08)))
        if not hat:
            for i in range(14):
                a = 1.35 + (2 * math.pi - 2.7) * (i + 0.5) / 14
                locks.append(strand(a + j(0.05), 0.027, low + 0.075 + 0.03 * (i % 2) + j(0.015), 0.16, 0.007, 0.004, sway=j(0.1)))
    for k in (1, -1):  # in front of the ears
        for a, t, end, out in ((1.13, 0.0225, low + 0.006, 0.0), (1.33, 0.024, low + 0.02, -0.004)):
            if hood:
                out, end = out - 0.026, 0.775
            locks.append(strand(a * k, t, end, 0.75, out, 0.006, sway=-0.06 * k))
    sweep = lambda a: (-0.24 if a < part else 0.2)
    for row, (n, start, thick, lift, up) in enumerate(((11, 0.72, 0.0265, 0.004, 0.0), (8, 0.3, 0.033, 0.0115, 0.12)) if not hat else ((11, 0.72, 0.0255, 0.001, 0.0),)):
        for i in range(n):
            a = -1.12 + 2.24 * (i + 0.5) / n
            end = float(np.interp(abs(a), (0, 0.5, 0.9, 1.15), (1.32, 1.34, 1.43, 1.62))) * fringe - up - (0.1 if (i + row) % 2 else 0.0) - 0.2 * float(bump(a, part, 0.15)) + j(0.025)
            locks.append(lock((part + (a - part) * (0.45 if row else 0.8), start), (a + sweep(a) * 0.8, end), thick, (0, lift, 0.006 + 0.004 * row)))
    if not hat:
        for i in range(9):  # combed from the crown
            a = -math.pi + (i + 0.5) * 2 * math.pi / 9
            locks.append(lock((a - 0.1, 0.03), (a + 0.05 + j(0.05), 1.05 + j(0.1)), 0.045, (0.002, 0.009, 0.009)))
    form = join(0.0045, base, *locks)
    return [sculpt(form, 0.0029, _hair_paint, 'head', 0.7, 'hair', folds=1.0, share=0.34)]


def hair_clip(color='#f0708f', light='#ffb1c4'):
    """Two little clips on the left of the fringe."""
    out = []
    for a, d, turn_ in ((0.78, 0.98, -0.6), (0.9, 1.13, -0.75)):
        c = on_scalp(a, d, 0.0205)
        n = np.array((math.sin(d) * math.sin(a), -math.sin(d) * math.cos(a), math.cos(d)))
        u = np.cross((0, 0, 1.0), n)
        u /= np.linalg.norm(u)
        v = np.cross(n, u)
        w = u * math.cos(turn_) + v * math.sin(turn_)
        t = np.cross(n, w)
        loop = rope([(*(c + w * x + t * y - n * 6 * x * x), 0.0036) for x, y in ((-0.026, 0.003), (-0.01, 0.0075), (0.012, 0.0088), (0.0235, 0.005), (0.0235, -0.005), (0.012, -0.0088), (-0.01, -0.0075), (-0.026, -0.003))], 4, closed=True)
        out.append(sculpt(loop, 0.0016, wash(color, (lambda p: 0.5 * fade(p[:, 2], c[2] - 0.005, c[2] + 0.012), light)), 'head', 0.5, 'shiny'))
    return out


def knitted(p, cy, rows, cols, deep):
    """Plaits of a knitted hat: rows of little hearts that point down."""
    a = turned_round(p, 0, cy) * cols / (2 * math.pi)
    side = np.abs(a - np.round(a)) * 2
    return deep * (np.abs(np.cos((p[:, 2] / rows + 0.45 * side) * math.pi)) ** 0.6 - 0.6) - deep * 1.6 * np.exp(-(side / 0.16) ** 2)


def bobble_hat(color='#fbf0dc', shade='#d8c3a0', puff='#fffaf0'):
    """A knitted hat with a broad turned-up edge and a pompom."""
    cy, base = 0.005, 0.978
    dome = keep(0.01, egg((0, cy, base + 0.012), (0.186, 0.184, 0.158), 2.0, 2.2), lambda p: base + 0.02 - p[:, 2])
    dome = swell(cut(0.003, dome, egg((0, cy, base - 0.01), (0.172, 0.17, 0.15))), lambda p: knitted(p, cy, 0.0125, 40, 0.0016) * fade(p[:, 2], base + 0.05, base + 0.06) * fade(-p[:, 2], -base - 0.158, -base - 0.13) + 0.004 * np.maximum(0, np.cos(6 * turned_round(p, 0, cy))) ** 3 * fade(-p[:, 2], -base - 0.16, -base - 0.1))
    ring = [(0.1805 * math.cos(a), cy + 0.1785 * math.sin(a), base + 0.026, 0.0275) for a in np.linspace(0, 2 * math.pi, 28, endpoint=False)]
    edge = rope(ring, 2, 0.42, (0, 0, 1), True)
    edge = swell(edge, lambda p: 0.0021 * np.cos(44 * turned_round(p, 0, cy)))
    rnd = np.random.default_rng(5)
    top, tufts = np.array((0, cy + 0.004, base + 0.186)), []
    for i in range(90):  # threads of the pompom
        z = 1 - 2 * (i + 0.5) / 90
        a, r = math.pi * (3 - math.sqrt(5)) * i, math.sqrt(1 - z * z)
        way = np.array((r * math.cos(a), r * math.sin(a), z)) + rnd.uniform(-0.12, 0.12, 3)
        tufts.append(egg(top + way * rnd.uniform(0.036, 0.042), (0.0125, 0.0125, 0.0125)))
    ball = join(0.004, egg(top, (0.036, 0.036, 0.034)), *tufts)
    furrow = lambda p: 0.75 * fade(-np.cos(44 * turned_round(p, 0, cy)), -0.1, 0.9)
    skins = [sculpt(dome, 0.0033, wash(color, (lambda p: 0.5 * fade(-knitted(p, cy, 0.0125, 40, 1.0), 0.2, 1.0) * fade(p[:, 2], base + 0.05, base + 0.06), shade)), 'head', crisp=False, share=0.4),
             sculpt(edge, 0.0031, wash(color, (furrow, shade)), 'head', 0.9, crisp=False, share=0.5), sculpt(ball, 0.0029, wash(puff, (lambda p: 0.45 * fade(-(length(p - top) - 0.036), -0.012, 0.0), shade)), 'head', 0.8)]
    return lean(skins, -0.06, base)


# ---- hats ------------------------------------------------------------------------------------------------------

def cap(front='#fbfaf8', dark='#3c3f4d', trim='#565a6b', sign=None):
    """A trucker cap: sewn panels, eyelets, a button, a curved brim, and a strap over the gap at the back."""
    base, rx, ry, tall, cy = 0.994, 0.181, 0.178, 0.143, 0.005
    dome = egg((0, cy, base), (rx, ry, tall), 2.0, 2.35)
    body = keep(0.004, dome, lambda p: base - p[:, 2])
    hollow = egg((0, cy, base), (rx - 0.009, ry - 0.009, tall - 0.009), 2.0, 2.35)
    body = cut(0.003, body, keep(0, hollow, lambda p: base - 0.01 - p[:, 2]))
    line = lambda deg: (lambda p: np.abs(p[:, 0]) * math.cos(math.radians(deg)) + (p[:, 1] - cy) * math.sin(math.radians(deg)))  # below 0 is nearer to the front
    edge = line(57)
    white = keep(0.005, swell(body, lambda p: -0.0011 * stitch(edge(p), -0.0085) - 0.0009 * stitch(p[:, 2], base + 0.012)), edge)
    gap = egg((0, 0.18, base - 0.004), (0.052, 0.06, 0.055))

    def seams(p):
        back = fade(p[:, 1] - cy, 0, 0.03)
        return -0.0026 * stitch(line(118)(p), 0) * back - 0.0009 * (stitch(line(118)(p), 0.0062) + stitch(line(118)(p), -0.0062)) * back - 0.0026 * stitch(p[:, 0], 0) * fade(p[:, 1], 0.03, 0.06) * fade(p[:, 2], 1.02, 1.05) - 0.0011 * stitch(edge(p), 0.0085)
    sides = keep(0.005, cut(0.006, swell(body, seams), gap), lambda p: -edge(p))
    skins = [sculpt(white, 0.0034, wash(front, (lambda p: 0.18 * fade(-p[:, 2], -base - 0.03, -base), '#c9c2d4')), 'head', look='cloth'), sculpt(sides, 0.0034, dark, 'head', look='cloth')]
    hem = rope([(0.0525 * math.cos(a), 0.0, base + 0.0555 * math.sin(a), 0.0035) for a in np.linspace(0.0, math.pi, 14)], 2)
    back_y = front_of(dome, 0.4, way=-1)
    ring = [(0.0525 * math.cos(a), 0, base - 0.002 + 0.0525 * math.sin(a)) for a in np.linspace(0.05, math.pi - 0.05, 14)]
    hem = rope([(x, float(back_y(x, z)[0]) - 0.002, z, 0.0038) for x, _, z in ring], 2)
    strap_y = lambda x: cy + ry * math.sqrt(1 - (x / rx) ** 2)
    strap = rope([(x, strap_y(x) - 0.002, base + 0.0095, 0.0085) for x in np.linspace(-0.07, 0.07, 9)], 2, 0.32, (0, 0, 1))
    skins += [sculpt(hem, 0.0021, trim, 'head', 0.5), sculpt(strap, 0.0021, trim, 'head', 0.7), sculpt(egg((0.012, strap_y(0) + 0.0015, base + 0.0095), (0.011, 0.003, 0.0105), 4), 0.0014, '#d7dae2', 'head', 0.4, 'shiny')]
    skins.append(sculpt(egg((0, cy, base + tall + 0.0015), (0.0205, 0.0205, 0.0115), 2, 2.4), 0.0022, dark, 'head', look='cloth'))
    holes, rings = [], []
    for deg in (88, 150):
        a = math.radians(deg)
        way = np.array((math.sin(a) * 0.68, -math.cos(a) * 0.68, 0.73))
        p = np.array((0, cy, base)) + way * 0.1
        for _ in range(40):
            p = p - way * float(dome(p[None])[0]) * 0.8
        u = np.cross(way, (0, 0, 1.0))
        u /= np.linalg.norm(u)
        n = np.array([float(dome((p + e)[None])[0] - dome((p - e)[None])[0]) for e in np.eye(3) * 1e-3])
        n /= np.linalg.norm(n)
        u = np.cross(n, (0, 0, 1.0))
        u /= np.linalg.norm(u)
        v = np.cross(n, u)
        rings.append(rope([(*(p + n * 0.0006 + (u * math.cos(t) + v * math.sin(t)) * 0.0062), 0.0021) for t in np.linspace(0, 2 * math.pi, 12, endpoint=False)], 2, closed=True))
        holes.append(egg(p, (0.0052, 0.0052, 0.0022), rot=np.stack([u, v, n], 1)))
    skins += both(*[sculpt(r, 0.0012, trim, 'head', 0) for r in rings], *[sculpt(h, 0.0016, '#17171f', 'head', 0) for h in holes])
    skins.append(visor(base, dark, trim))
    if sign:  # a star on the front
        skins.append(sculpt(badge(dome, star(0, base + 0.072, 0.03), -0.003, 0.0042, 0.003), 0.0019, sign, 'head', 0.4))
    return lean(skins, -0.055, base)


def lean(skins, angle, base):
    """Hats sit lower at the back."""
    turn, about = spin(angle), np.array((0, 0, base))
    for s in skins:
        s.pts, s.normal = (s.pts - about) @ turn.T + about, s.normal @ turn.T
    return skins


def visor(base, dark, trim, deep=0.178):
    """The curved brim of a cap."""
    def plan(p):  # the edge seen from above, below 0 inside
        x, y = np.abs(p[:, 0]) / 0.166 + 1e-9, np.abs(p[:, 1] + 0.105) / deep + 1e-9
        f = (x ** 2.35 + y ** 2.35) ** (1 / 2.35)
        return (f - 1) / np.sqrt(((x / f) ** 1.35 / 0.166) ** 2 + ((y / f) ** 1.35 / deep) ** 2)

    def height(p):  # arched from side to side, dipping towards the front
        out = np.clip(-0.1 - p[:, 1], 0, 0.2)
        return base + 0.0125 - 0.95 * p[:, 0] ** 2 - 0.02 * out - 0.5 * out ** 2

    def plate(p):
        d = np.abs(p[:, 2] - height(p)) * 0.94 - 0.0052
        lines = sum(stitch(plan(p), at) for at in (-0.011, -0.021, -0.031))
        d = d + 0.0009 * lines * fade(p[:, 2] - height(p), -0.001, 0.002)
        return smax(smax(d, plan(p), 0.007), p[:, 1] + 0.055, 0.004)
    brim = Form(plate, (-0.17, -0.285, base - 0.06), (0.17, -0.05, base + 0.02))
    roll = Form(lambda p: np.sqrt(np.maximum(plan(p) + 0.001, -0.004) ** 2 + (p[:, 2] - height(p)) ** 2) - 0.0062, brim.lo - 0.006, brim.hi + 0.006)
    brim = join(0.004, brim, keep(0.003, roll, lambda p: p[:, 1] + 0.055))
    return sculpt(brim, 0.0031, wash(dark, (lambda p: 0.35 * fade(-p[:, 1], 0.2, 0.28), trim)), 'head', look='cloth')


# ---- arms and hands -------------------------------------------------------------------------------------------

ALONG, INTO, FRONT = np.array((1, 0, -1)) / math.sqrt(2), np.array((-1, 0, -1)) / math.sqrt(2), np.array((0, -1.0, 0))  # of the left hand
hand_at = lambda a, f, n: np.array(WRIST) + ALONG * a + FRONT * f + INTO * n
arm_way = lambda p: ((np.abs(p[:, 0]) - SHOULDER[0]) - (p[:, 2] - SHOULDER[2])) / math.sqrt(2)  # metres from the shoulder
ARM_ELBOW, ARM_WRIST = 0.1345, 0.251
FINGERS = {'index': 0.0305, 'middle': 0.0102, 'ring': -0.0102, 'little': -0.0292}
FAN = {'index': 0.3, 'middle': 0.09, 'ring': -0.12, 'little': -0.34}  # built apart, or they would grow together; the movements close them


def _finger(name):
    f = FINGERS[name]
    size = {'index': 1, 'middle': 1.08, 'ring': 1.0, 'little': 0.84}[name]
    r = 0.0108 * (0.92 if name == 'little' else 1)
    ahead = ALONG * math.cos(FAN[name]) + FRONT * math.sin(FAN[name])
    k = hand_at(0.066 - (0.006 if name == 'little' else 0), f, -0.013)
    a, b, c = (ahead * math.cos(t) + INTO * math.sin(t) for t in (0.3, 0.75, 1.15))
    j = k + a * 0.024 * size
    m = j + b * 0.017 * size
    return k, j, m, m + c * 0.009 * size, r


THUMB = [hand_at(0.016, 0.026, -0.006), hand_at(0.036, 0.046, 0.004), hand_at(0.053, 0.0535, 0.0135), hand_at(0.064, 0.054, 0.02)]


def hand(bare=0.0, mitten=None):
    """The left hand, and the arm up to the sleeve: `bare` is how far up it reaches."""
    palm = egg(hand_at(0.038, 0.0, -0.012), (0.036, 0.04, 0.0195), 2.6, 2.6, np.stack([ALONG, FRONT, INTO], 1))
    root = egg(hand_at(0.026, 0.026, -0.004), (0.022, 0.018, 0.017), rot=np.stack([ALONG, FRONT, INTO], 1))
    fingers = {}
    for name in FINGERS:
        k, j, m, e, r = _finger(name)
        fingers[name] = rope([(*(k - ALONG * 0.018), r * 1.05), (*k, r), (*j, r * 0.98), (*m, r * 0.94), (*e, r * 0.86)], 3)
    thumb = rope([(*p, r) for p, r in zip(THUMB, (0.0165, 0.0142, 0.0132, 0.0112))], 3)
    if bare:
        top = np.array(mid(SHOULDER, ELBOW, 1 - bare * 0.5))
        arm = rope([(*top, 0.034), (*mid(SHOULDER, ELBOW, 0.8), 0.0415), (*ELBOW, 0.0395), (*mid(ELBOW, WRIST, 0.35), 0.0405), (*mid(ELBOW, WRIST, 0.8), 0.034), (*hand_at(0.01, 0, -0.004), 0.0315)])
    else:
        arm = rope([(*mid(ELBOW, WRIST, 0.6), 0.033), (*hand_at(-0.005, 0, -0.003), 0.031), (*hand_at(0.012, 0, -0.006), 0.031)])
    form = join(0.018, join(0.012, palm, root, thumb), arm)
    form = join(0.0035, form, *fingers.values()) if not mitten else swell(join(0.032, form, *fingers.values()), 0.004)

    def bone(p):
        w = p - np.array(WRIST)
        a, f, n = w @ ALONG, w @ FRONT, w @ INTO
        near = np.stack([fingers[k](p) for k in FINGERS], 1)
        who = near.argmin(1)
        out, taken = {}, 0
        thumb_ = fade(palm(p) - thumb(p), 0.0, 0.012) * fade(f, 0.034, 0.046) * fade(near.min(1) - thumb(p), -0.002, 0.007)
        for i, name in enumerate(FINGERS):
            k, j, *_ = _finger(name)
            on = (who == i) * fade((p - k) @ ALONG, -0.008, 0.009) * (1 - thumb_)
            far = fade((p - j) @ (ALONG * 0.86 + INTO * 0.5), -0.007, 0.007)
            out[f'{name}L'], out[f'{name}TipL'] = on * (1 - far), on * far
            taken = taken + on
        out['thumbL'] = thumb_
        rest = np.clip(1 - taken - thumb_, 0, 1)
        low = fade(arm_way(p), ARM_WRIST - 0.022, ARM_WRIST + 0.012)
        up = 1 - fade(arm_way(p), ARM_ELBOW - (0.02 if bare else 0.035), ARM_ELBOW + (0.05 if bare else 0.035))
        out['handL'], out['armLowL'], out['armUpL'] = rest * low, rest * (1 - low) * (1 - up), rest * (1 - low) * up
        return out
    tips = np.array([_finger(n)[3] for n in FINGERS] + [THUMB[3]])
    knuckles = np.array([_finger(n)[0] for n in FINGERS])
    spots = lambda pts, r: (lambda p: np.exp(-np.min([((p - q) ** 2).sum(1) for q in pts], 0) / r ** 2))
    paint = wash(SKIN, (lambda p: 0.5 * spots(tips, 0.014)(p), SKIN_RED), (lambda p: 0.28 * spots(knuckles - INTO * 0.012, 0.009)(p), SKIN_RED),
                 (lambda p: 0.35 * bump(arm_way(p), ARM_ELBOW, 0.02) * fade(p[:, 1], 0.0, 0.03) if bare else 0 * p[:, 0], SKIN_RED))
    crook = lambda p: 0.9 - 0.7 * bump(arm_way(p), ARM_ELBOW - 0.004, 0.022) * fade(p[:, 0] + p[:, 2] - SHOULDER[0] - SHOULDER[2], -0.01, 0.03)  # no line where the bent arm folds
    if mitten:
        return sculpt(form, 0.0026, mitten, bone, 0.9, folds=0.35)
    return sculpt(form, 0.0021, paint, bone, crook if bare else 0.9, 'skin', folds=0.75)


def hands(bare=0.0, mitten=None):
    return both(hand(bare, mitten))


# ---- the trunk and the clothes on it ---------------------------------------------------------------------------

def trunk(grow=0.0, low=0.345, top=0.71, chest=0.0):
    rows = [(z, 0, 0, a + grow + chest * float(bump(z, 0.55, 0.1)), b + grow + chest * float(bump(z, 0.55, 0.1))) for z, a, b in people.BODY if low < z < top]
    end = lambda z: (z, 0, 0, *(v + grow for v in people.body_at(z)))
    return loft([end(low), *rows, end(top)], people.BP, 0.012)


def sleeve(radii=(0.052, 0.058, 0.057, 0.054, 0.054, 0.045), ends=(-0.2, 0, 0.5, None, 0.55, 0.92), grow=0.0):
    pts = [mid(SHOULDER, ELBOW, ends[0]), SHOULDER, mid(SHOULDER, ELBOW, ends[2]), ELBOW, mid(ELBOW, WRIST, ends[4]), mid(ELBOW, WRIST, ends[5])]
    return rope([(*p, r + grow) for p, r in zip(pts, radii)])


def in_sleeve(p, reach=0.082):
    """1 near the axis of an arm, 0 away from it."""
    off = ((np.abs(p[:, 0]) - SHOULDER[0]) + (p[:, 2] - SHOULDER[2])) / math.sqrt(2)
    return (1 - fade(np.sqrt(off ** 2 + p[:, 1] ** 2), reach - 0.012, reach)) * fade(np.abs(p[:, 0]), 0.135, 0.155)


def armhole(p, deep=0.0017):
    """The seam where a sleeve is sewn on."""
    return -deep * bump(np.abs(p[:, 0]), 0.129 - 0.35 * np.maximum(0, p[:, 2] - 0.665), 0.003) * fade(p[:, 2], 0.565, 0.585)


def neckband(form, holes, wide, high=0.0042, low=-0.004):
    """A band along the edge of what neck_hole cuts out of a shirt."""
    hole = join(0, *holes)
    return keep(0.0022, skin_of(form, low, high), lambda p: np.abs(hole(p) - (wide - 0.004) / 2) - (wide + 0.004) / 2, lambda p: 0.6 - p[:, 2])


def round_arm(p):
    """The way round the arm."""
    return np.arctan2(p[:, 1], ((np.abs(p[:, 0]) - SHOULDER[0]) + (p[:, 2] - SHOULDER[2])) / math.sqrt(2))


def dressed(body, arm=None, skirt=None, elbow=True):
    """Which bones cloth follows: the back and hips, the arms where the sleeve is nearer, and the legs near the edge of a long coat."""
    def bone(p):
        z = p[:, 2]
        out = {}
        on_arm = 0 * z
        if arm:
            on_arm = fade(body(p) - arm(p * np.where(p[:, :1] < 0, -1, 1) ** np.array((1, 0, 0))), -0.018, 0.034) * fade(arm_way(p), -0.03, 0.045)
            low = fade(arm_way(p), ARM_ELBOW - 0.04, ARM_ELBOW + 0.04) * elbow  # a short sleeve ends above it
            for s, k in (('L', 1), ('R', -1)):
                side = on_arm * (p[:, 0] * k > 0)
                out[f'armUp{s}'], out[f'armLow{s}'] = side * (1 - low), side * low
        rest = 1 - on_arm
        t = fade(z, 0.4, 0.52)
        out['spine'], hips = rest * t, rest * (1 - t)
        if skirt:
            share = skirt * (1 - fade(z, 0.2, 0.36))
            left = fade(p[:, 0], -0.07, 0.07)
            out['legUpL'], out['legUpR'] = hips * share * left, hips * share * (1 - left)
            hips = hips * (1 - share)
        out['hips'] = hips
        return out
    return bone


def pillows(way, seams, puff, round_, pleats):
    """Quilted rows: `way` runs across the seams, `round_` along them."""
    def by(p):
        a = round_(p)
        s = way(p) + 0.0028 * np.sin(3 * a + 1.3) + 0.0018 * np.sin(7 * a)
        i = np.clip(np.searchsorted(seams, s) - 1, 0, len(seams) - 2)
        lo, hi = np.take(seams, i), np.take(seams, i + 1)
        f = np.clip((s - lo) / (hi - lo), 0, 1)
        near = np.minimum(f, 1 - f)
        small = np.cos(a * pleats + 2.2 * np.sin(a * 5 + i * 1.7)) * np.exp(-((near - 0.1) / 0.11) ** 2)
        return puff * (1 - np.abs(2 * f - 1) ** 2.4) ** 0.75 + 0.0013 * small - 0.002 * np.exp(-(near / 0.035) ** 2)
    return by


def ribs(count, round_, deep=0.0007):
    return lambda p: deep * np.cos(count * round_(p))


def ribbed(color, dark, count, round_):
    """The paint of knitted bands."""
    return wash(color, (lambda p: 0.7 * fade(-np.cos(count * round_(p)), 0.1, 0.9), dark))


def bands(color, dark, hem=True, cuffs=True, **size):
    """The knitted bands at the hem and the wrists."""
    out = []
    if hem:
        out.append(sculpt(hem_band(**size), 0.0031, ribbed(color, dark, 74, turned_round), 'hips', 0.9, crisp=False, share=0.6))
    if cuffs:
        out += both(sculpt(cuff(), 0.0026, ribbed(color, dark, 26, round_arm), 'armLowL', 0.9, crisp=False, share=0.6))
    return out


def cuff(radius=0.0475, start=0.82, stop=1.12, count=26):
    a, b = (np.array(mid(ELBOW, WRIST, t)) for t in (start, stop))
    m = (a + b) / 2
    form = rope([(*a, radius * 0.93), (*m, radius * 1.02), (*b, radius * 0.94)], 2)
    form = keep(0.006, form, lambda p: arm_way(p) - (ARM_ELBOW + (ARM_WRIST - ARM_ELBOW) * stop), lambda p: (ARM_ELBOW + (ARM_WRIST - ARM_ELBOW) * start) - arm_way(p))
    return swell(form, ribs(count, round_arm))


def hem_band(low=0.334, high=0.38, grow=0.006, count=74):
    a, b = people.body_at(0.36)
    form = loft([(low, 0, 0, a + grow - 0.004, b + grow - 0.004), ((low + high) / 2, 0, 0, a + grow + 0.002, b + grow + 0.002), (high, 0, 0, a + grow, b + grow)], people.BP, 0.012)
    return swell(form, ribs(count, turned_round))


def strip(form, line, wide, low, high, steps=5, k=0.0025, front=True):
    """A band sewn on the front (or the back) of a shape along a line of (x, z)."""
    way = flat_line([(*q, wide) if len(q) == 2 else q for q in line], steps=steps)
    side = (lambda p: p[:, 1]) if front else (lambda p: -p[:, 1])
    pts = np.array([q[:2] for q in line])
    f = keep(k, skin_of(form, low, high), way, side)
    m = wide + 0.012
    f.lo = np.maximum(f.lo, (pts[:, 0].min() - m, -9, pts[:, 1].min() - m))
    f.hi = np.minimum(f.hi, (pts[:, 0].max() + m, 9, pts[:, 1].max() + m))
    f.lo[1], f.hi[1] = (f.lo[1], min(f.hi[1], 0.01)) if front else (max(f.lo[1], -0.01), f.hi[1])
    return f


def badge(form, points, low, high, k=0.0018, front=True, turn=None):
    """A flat shape, a closed line of (x, z), sewn on the front."""
    pts = np.array(points, float)
    side = (lambda p: p[:, 1]) if front else (lambda p: -p[:, 1])
    f = keep(k, skin_of(form, low, high), flat_shape(pts), side)
    f.lo = np.maximum(f.lo, (pts[:, 0].min() - 0.004, -9, pts[:, 1].min() - 0.004))
    f.hi = np.minimum(f.hi, (pts[:, 0].max() + 0.004, 9, pts[:, 1].max() + 0.004))
    f.lo[1], f.hi[1] = (f.lo[1], min(f.hi[1], 0.01)) if front else (max(f.lo[1], -0.01), f.hi[1])
    return f


def boxy(cx, cz, w, h, r=0.3, turn=0.0, n=40):
    """A rounded rectangle for badge()."""
    out = []
    for a in np.linspace(0, 2 * math.pi, n, endpoint=False):
        c, s = math.cos(a), math.sin(a)
        p = 2 / r if r else 40
        k = (abs(c) ** p + abs(s) ** p) ** (-1 / p)
        x, z = w * c * k, h * s * k
        out.append((cx + x * math.cos(turn) - z * math.sin(turn), cz + x * math.sin(turn) + z * math.cos(turn)))
    return out


def star(cx, cz, r, inner=0.52):
    return [(cx + r * (1 if i % 2 == 0 else inner) * math.cos(math.pi / 2 + i * math.pi / 5), cz + r * (1 if i % 2 == 0 else inner) * math.sin(math.pi / 2 + i * math.pi / 5)) for i in range(10)]


def hood_down(color, lining, spread=1.0, lift=0.0, start=14):
    """A hood lying on the shoulders: a thick roll open at the front (`start` degrees to each side), a bag at the back."""
    ring = []
    for deg, r in ((start, 0.021), (30, 0.034), (52, 0.042), (85, 0.045), (120, 0.049), (150, 0.054), (180, 0.057)):
        a = math.radians(deg)
        ring.append((0.121 * math.sin(a) * spread, 0.008 - 0.108 * math.cos(a) * spread, 0.643 + lift + 0.064 * float(fade(deg, 5, 110)), r))
    left = [(-x, y, z, r) for x, y, z, r in reversed(ring[:-1])]
    roll = rope(ring + left, 5, 0.86, (0, 0, 1))
    bag = egg((0, 0.128 + 0.5 * lift, 0.655 + lift), (0.112, 0.056, 0.072), 2.3)
    well = egg((0, -0.004, 0.735), (0.088, 0.09, 0.062))

    def creases(p):
        a = turned_round(p)
        side = np.abs(a)
        return -0.0055 * np.exp(-((p[:, 2] - (0.668 + 0.016 * np.sin(side * 2.2)) + 0.02 * np.cos(side)) / 0.0065) ** 2) * fade(side, 0.5, 1.0) + 0.002 * np.sin(a * 11 + p[:, 2] * 60) * fade(side, 0.4, 1.2)
    form = swell(cut(0.02, join(0.035, roll, bag), well), creases)
    inside = lambda p: fade(-well(p), -0.012, 0.004)
    seam = lambda p: 0.0
    return [sculpt(form, 0.0042, wash(color, (inside, lining)), 'spine', look='cloth', folds=1.2)]


def undershirt(color='#f1e3c8', trim='#dcc9a5'):
    form = loft([(0.6, 0, 0, 0.095, 0.078), (0.655, 0, 0, 0.09, 0.075), (0.688, 0, 0.0, 0.066, 0.062)], 2.1, 0.008)
    ring = rope([(0.0585 * math.sin(a), -0.0565 * math.cos(a) + 0.002, 0.691 - 0.008 * math.cos(a), 0.0068) for a in np.linspace(0, 2 * math.pi, 16, endpoint=False)], 3, closed=True)
    return [sculpt(form, 0.0045, color, 'spine', 0), sculpt(ring, 0.0026, trim, 'spine', 0.4)]


def neck_hole(tip=0.622, wide=0.05, k=0.008):
    """What to cut out of a coat for the neck, with a V in front."""
    vee = flat_shape([(-wide, 0.75), (wide, 0.75), (0.0, tip)])
    return [egg((0, 0.002, 0.735), (0.078, 0.074, 0.058)), Form(lambda p: smax(vee(p), p[:, 1] + 0.01, 0.004), (-wide, -0.2, tip), (wide, 0, 0.75))]


def zipper(form, bone, low, high, tape='#54786e', teeth='#a9bcb6', lift=0.0):
    """Tape, teeth and a slider with a pull."""
    band = strip(form, [(0, low), (0, high)], 0.0088, -0.003, 0.0022 + lift, 0)
    row = strip(form, [(0, low + 0.004), (0, high)], 0.0031, -0.003, 0.0041 + lift, 0)
    row = swell(row, lambda p: 0.0011 * np.sign(np.cos(p[:, 2] * 2 * math.pi / 0.0085)) * np.abs(np.cos(p[:, 2] * 2 * math.pi / 0.0085)) ** 0.6, 0.003)
    y = float(front_of(form)(0, high - 0.004)[0]) - lift
    slider = egg((0, y - 0.0055, high - 0.004), (0.0074, 0.0052, 0.0105), 3)
    y2 = float(front_of(form)(0, high - 0.03)[0]) - lift
    pull = rope([(0, y - 0.0095, high - 0.01, 0.0036), (0, y2 - 0.0088, high - 0.026, 0.0052), (0, y2 - 0.0085, high - 0.036, 0.0058)], 3, 0.42, (1, 0, 0))
    return [sculpt(band, 0.0026, tape, bone, 0.25), sculpt(row, 0.0016, teeth, bone, 0, 'shiny', folds=0.6), sculpt(slider, 0.0015, '#8fa39d', 'spine', 0.6, 'shiny'), sculpt(pull, 0.0015, '#aebdb8', 'spine', 0.6, 'shiny')]


# ---- legs and feet ----------------------------------------------------------------------------------------------

def on_legs(p):
    z, left = p[:, 2], fade(p[:, 0], -0.012, 0.012)
    knee, up = fade(-z, -0.25, -0.17), fade(-z, -0.39, -0.32)
    out = {'hips': 1 - up}
    for s, side in (('L', left), ('R', 1 - left)):
        out[f'legUp{s}'], out[f'legLow{s}'] = up * (1 - knee) * side, up * knee * side
    return out


def leg_round(p):
    """The way round each leg, 0 in front, positive outwards."""
    return np.arctan2(np.abs(p[:, 0]) - 0.083, 0.002 - p[:, 1])


def trousers(color, seam, low=0.098, cuffs=False, slim=1.0):
    """Long trousers that bag at the knee and bunch up on the shoe."""
    seat = egg((0, 0, 0.352), (0.133, 0.104, 0.052), 2.4)
    leg = rope([(0.066, 0, 0.37, 0.073), (HIP[0], 0, 0.33, 0.0745), (0.079, 0, 0.27, 0.07 * slim), (KNEE[0], -0.002, KNEE[2], 0.0665 * slim), (0.0855, 0.002, 0.15, 0.064 * slim), (0.0875, 0.004, 0.115, 0.0655 * slim), (0.088, 0.004, low - 0.03, 0.062 * slim)], 5)
    leg = keep(0.012, leg, lambda p: low - p[:, 2])
    hole = rope([(0.0878, 0.004, low - 0.04, 0.052 * slim), (0.0875, 0.004, low + 0.03, 0.05 * slim)])
    form = join(0.012, seat, mirrored(cut(0.004, leg, hole)))
    fold = slits([(0.03, 0.302), (0.058, 0.318), (0.092, 0.322)], [(-0.03, 0.298), (-0.062, 0.309), (-0.088, 0.308)], [(0.03, 0.243), (0.07, 0.222), (0.115, 0.236)], [(-0.035, 0.232), (-0.08, 0.21), (-0.125, 0.226)],
                 [(0.104, 0.196), (0.124, 0.204), (0.146, 0.2)], [(-0.034, 0.196), (-0.05, 0.2), (-0.07, 0.19)], depth=0.0085, wide=0.0085, fading=True)
    behind = slits([(0.04, 0.226), (0.08, 0.214), (0.12, 0.228)], [(-0.044, 0.216), (-0.08, 0.206), (-0.122, 0.22)], [(0.05, 0.196), (0.085, 0.19), (0.115, 0.2)], [(0.03, 0.318), (0.065, 0.306), (0.1, 0.316)], [(-0.03, 0.312), (-0.065, 0.302), (-0.1, 0.314)], depth=0.0085, wide=0.0085, fading=True, front=False)
    fly = slits([(0.0, 0.375), (0.004, 0.33), (0.0, 0.306)], [(0.108, 0.375), (0.128, 0.345), (0.142, 0.322)], [(-0.108, 0.375), (-0.128, 0.345), (-0.142, 0.322)], depth=0.0022, wide=0.0024)

    def by(p):
        a, z, s = leg_round(p), p[:, 2], np.sign(p[:, 0])
        bunch = 0.0052 * np.sin(z * 2 * math.pi / 0.031 + 1.5 * np.cos(a + 0.7 * s) + 0.6 * s) * fade(-z, -0.178, -0.125) * fade(z, low + 0.002, low + 0.014)
        side = -0.0017 * bump(np.abs(a), math.pi / 2, 0.05) * fade(-z, -0.36, -0.33)
        edge = -0.0013 * bump(z, low + 0.013, 0.0018)
        return bunch + side + edge + fold(p) + behind(p) + fly(p)
    paint = wash(color, (lambda p: 0.5 * bump(np.abs(leg_round(p)), math.pi / 2, 0.06) + 0.22 * fade(-p[:, 2], -0.2, -0.1), seam))
    out = [sculpt(swell(form, by), 0.0043, paint, on_legs, look='cloth', folds=1.1)]
    if cuffs:  # the edge turned up, with the paler inside showing
        tall = 0.034
        band = rope([(0.0875, 0.004, low - 0.03, 0.0695 * slim), (0.0875, 0.004, low + tall + 0.03, 0.0715 * slim)], 0)
        band = keep(0.005, cut(0.003, band, rope([(0.0878, 0.004, low - 0.04, 0.054 * slim), (0.0875, 0.004, low + 0.018, 0.053 * slim)], 0)), lambda p: low - 0.004 - p[:, 2], lambda p: p[:, 2] - low - tall)
        band = swell(band, lambda p: 0.0022 * np.cos(leg_round(p) * 4 + p[:, 2] * 70) - 0.0014 * bump(p[:, 2], low + tall - 0.007, 0.002) - 0.0018 * bump(np.abs(leg_round(p)), math.pi / 2, 0.05))
        out += both(sculpt(band, 0.0032, wash(cuffs, (lambda p: 0.35 * fade(-p[:, 2], -low - 0.02, -low), color)), 'legLowL', 0.8))
    return out


def shorts(color, seam, low=0.222, trim=None, wide=1.0, pockets=False):
    seat = egg((0, 0, 0.352), (0.133, 0.104, 0.052), 2.4)
    leg = rope([(0.066, 0, 0.37, 0.073), (0.074, 0, 0.33, 0.0775 * wide), (0.081, 0, 0.27, 0.0785 * wide), (0.085, 0, low - 0.03, 0.082 * wide)], 5)
    leg = swell(leg, lambda p: 0.0034 * np.cos(leg_round(p) * 5 + 1) * fade(-p[:, 2], -0.31, -0.235))
    leg = keep(0.006, leg, lambda p: low - p[:, 2])
    hole = rope([(0.0845, 0, low - 0.04, 0.0665 * wide), (0.083, 0, low + 0.022, 0.058 * wide)])
    body = join(0.012, seat, mirrored(cut(0.004, leg, hole)))
    fold = slits([(0.026, 0.3), (0.055, 0.316), (0.09, 0.322)], [(-0.026, 0.297), (-0.058, 0.309), (-0.092, 0.31)], [(0.05, 0.252), (0.07, 0.268), (0.088, 0.272)], [(-0.09, 0.25), (-0.106, 0.264), (-0.128, 0.266)], depth=0.0065, wide=0.0085, fading=True)
    fly = slits([(0.0, 0.375), (0.004, 0.33), (0.0, 0.3)], [(0.108, 0.375), (0.128, 0.345), (0.146, 0.318)], [(-0.108, 0.375), (-0.128, 0.345), (-0.146, 0.318)], depth=0.002, wide=0.0024)

    def by(p):
        a, z = leg_round(p), p[:, 2]
        return fold(p) + fly(p) - 0.0015 * bump(z, low + 0.017, 0.0018) - 0.0014 * bump(np.abs(a), math.pi / 2, 0.05) * (0 if trim else 1)
    form = swell(body, by)

    def bone(p):
        z, left = p[:, 2], fade(p[:, 0], -0.012, 0.012)
        up = fade(-z, -0.39, -0.32)
        return {'hips': 1 - up, 'legUpL': up * left, 'legUpR': up * (1 - left)}
    out = [sculpt(form, 0.0041, wash(color, (lambda p: 0.3 * fade(-p[:, 2], -0.27, -0.23), seam)), bone, look='cloth', folds=1.1)]
    if trim:
        band = keep(0.002, skin_of(form, -0.002, 0.0016), lambda p: np.abs(p[:, 1] - 0.004) - 0.0125, lambda p: 0.118 - np.abs(p[:, 0]), lambda p: low + 0.003 - p[:, 2], lambda p: p[:, 2] - 0.368)
        out.append(sculpt(band, 0.0026, trim, bone, 0.25))
    if pockets:
        spot = lambda z0, z1, w: (lambda p: smax(np.abs(p[:, 1] - 0.004) - w, np.abs(p[:, 2] - (z0 + z1) / 2) - (z1 - z0) / 2, 0.008))
        out_ = lambda p: 0.118 - np.abs(p[:, 0])
        bag = keep(0.004, skin_of(form, -0.004, 0.0085), spot(0.238, 0.292, 0.029), out_)
        bag = swell(bag, lambda p: -0.0015 * bump(p[:, 1], 0.004, 0.0022))
        flap = keep(0.0035, skin_of(form, -0.004, 0.0128), spot(0.28, 0.304, 0.0325), out_)
        out += [sculpt(bag, 0.0028, seam, bone, 0.6), sculpt(flap, 0.0028, seam, bone, 0.6)]
        x = np.linspace(0.22, 0.13, 400)
        x = float(x[np.argmax(flap(np.stack([x, 0 * x + 0.004, 0 * x + 0.288], 1)) < 0)])
        out += both(sculpt(egg((x, 0.004, 0.288), (0.0026, 0.0048, 0.0048)), 0.0012, '#7a5f38', 'legUpL', 0, 'shiny'))
    return out


def legs(top=0.3):
    """Bare legs with round calves and pink knees."""
    leg = rope([(HIP[0], 0, top, 0.052), (0.08, 0, 0.25, 0.05), (KNEE[0], -0.002, KNEE[2], 0.0465), (0.0835, 0.005, 0.16, 0.0475), (0.086, 0.005, 0.11, 0.0405), (0.087, 0.004, 0.07, 0.038)])
    leg = join(0.02, leg, egg((KNEE[0], -0.032, KNEE[2] + 0.002), (0.024, 0.017, 0.022)))
    paint = wash(SKIN, (lambda p: 0.42 * bump(p[:, 2], KNEE[2], 0.02) * fade(-p[:, 1], 0.015, 0.045), SKIN_RED))
    return both(sculpt(leg, 0.0042, paint, on_legs, 0.9, 'skin'))


def socks(color, bands=(), high=0.165):
    form = rope([(0.086, 0.004, 0.06, 0.0455), (0.0862, 0.004, 0.11, 0.0475), (0.0852, 0.004, high, 0.0525)], 3)

    def by(p):
        a = leg_round(p)
        return 0.0006 * np.cos(30 * a) * fade(p[:, 2], high - 0.024, high - 0.02) + 0.0018 * np.sin(p[:, 2] * 2 * math.pi / 0.022 + np.cos(a)) * fade(-p[:, 2], -0.125, -0.1) - 0.0016 * bump(p[:, 2], high - 0.025, 0.002)
    layers = [((lambda p, a=a, b=b: fade(p[:, 2], a - 0.0008, a + 0.0008) * (1 - fade(p[:, 2], b - 0.0008, b + 0.0008))), c) for a, b, c in bands]
    form = keep(0.006, swell(form, by), lambda p: p[:, 2] - high)
    layers.append(((lambda p: 0.35 * fade(-np.cos(30 * leg_round(p)), 0.1, 0.9) * fade(p[:, 2], high - 0.024, high - 0.02)), '#b9bccb'))
    return both(sculpt(form, 0.0023, wash(color, *layers), 'legLowL', look='cloth', crisp=False, share=0.95))


SOLE = [(0, 0.069), (0.026, 0.063), (0.041, 0.038), (0.044, 0.0), (0.0455, -0.04), (0.054, -0.085), (0.049, -0.122), (0.028, -0.144), (0, -0.149), (-0.028, -0.146), (-0.05, -0.126), (-0.0555, -0.087), (-0.046, -0.04), (-0.042, 0.0), (-0.038, 0.038), (-0.025, 0.062)]


class Shoe:
    """Everything on the left foot. It is made pointing straight ahead, then turned outwards."""
    TURN = 0.16

    def __init__(self, high=0.116, toe=1.0, collar=0.047):
        plan = flat_shape(curve([(0.088 + x * 1.06, y * 1.03) for x, y in SOLE], 4, True)[:-1], (0, 1))
        self.plan = plan
        self.skins = []
        box = egg((0.088, -0.083, 0.036), (0.0525, 0.0655, 0.044 * toe), 2.35)
        heel = egg((0.088, 0.012, 0.05), (0.0445, 0.0575, 0.058), 2.3)
        shaft = rope([(0.088, 0.006, 0.07, collar), (0.088, 0.01, high + 0.03, collar)], 0)
        instep = egg((0.088, -0.038, 0.062), (0.04, 0.05, 0.042), 2.2)
        self.upper = keep(0.008, join(0.035, box, heel, instep, keep(0.012, shaft, lambda p: p[:, 2] - high)), lambda p: 0.016 - p[:, 2])
        self.hole = rope([(0.088, 0.004, high - 0.022, collar - 0.0105), (0.088, 0.008, high + 0.05, collar - 0.007)], 0)
        self.high = high
        self.top = front_of(self.upper, 0.2, 2, -1)

    def add(self, form, h, paint, outline=0.7, look='cloth', folds=1.0):
        self.skins.append(sculpt(form, h, paint, 'footL', outline, look, folds))
        return self

    def slab(self, low, high, grow, paint, by=None, look='cloth', outline=0.8, k=0.006):
        """A layer of the sole."""
        lift = lambda p: 0.012 * fade(-p[:, 1], 0.09, 0.16)  # the toe looks up a little
        half = (high - low) / 2
        def fn(p):
            return smax(self.plan(p) - grow, np.abs(p[:, 2] - lift(p) - (low + high) / 2) - half, k)
        form = Form(fn, (0.088 - 0.063 - grow, -0.157 - grow, low), (0.088 + 0.062 + grow, 0.074 + grow, high + 0.012))
        return self.add(swell(form, by) if by else form, 0.0027, paint, outline, look, folds=0.6)

    def body(self, paint, by=None, look='cloth'):
        form = cut(0.006, self.upper, self.hole) if self.hole else self.upper
        self.whole = swell(form, by) if by else form
        return self.add(self.whole, 0.0028, paint, 0.85, look)

    def layer(self, inside, low, high, paint, look='cloth', outline=0.5, k=0.002, h=0.0021):
        """A piece sewn on: `inside` is below 0 where it lies."""
        return self.add(keep(k, cut(0.004, skin_of(self.upper, low, high), self.hole), *(inside if isinstance(inside, (list, tuple)) else [inside])), h, paint, outline, look, folds=0.8)

    def laces(self, rows, color, half=0.025, r=0.0042):
        for y in rows:
            xs = np.linspace(-half, half, 5)
            z = self.top(0.088 + xs, np.full(5, y))
            self.add(rope([(0.088 + x, y + 0.004 * abs(x) / half, zz + (0.0022 if abs(x) < half * 0.9 else -0.002), r) for x, zz in zip(xs, z)], 4, 0.62, (0, 1, 0)), 0.0017, color, 0.4)
        return self

    def tongue(self, color, tall=0.022, trim=None):
        rot = spin(0.42)
        c = (0.088, -0.034, self.high + 0.002)
        self.add(egg(c, (0.026, 0.0088, tall), 2.6, 2.8, rot), 0.0023, color, 0.7)
        if trim:
            self.add(egg((0.088, -0.0435, self.high + 0.008), (0.0145, 0.003, 0.0085), 4, 4, rot), 0.0015, trim, 0.2)
        return self

    def bow(self, color, y=-0.03):
        z = float(self.top(np.array([0.088]), np.array([y]))[0]) + 0.006
        for k in (1, -1):
            loop = rope([(0.088, y, z, 0.0032), (0.088 + 0.014 * k, y - 0.006, z + 0.009, 0.0034), (0.088 + 0.026 * k, y - 0.006, z + 0.001, 0.0034), (0.088 + 0.014 * k, y - 0.009, z - 0.003, 0.0032), (0.088, y - 0.002, z, 0.003)], 4)
            end = rope([(0.088, y - 0.002, z, 0.003), (0.088 + 0.012 * k, y - 0.017, z - 0.005, 0.003), (0.088 + 0.02 * k, y - 0.027, z - 0.015, 0.0028)], 4)
            self.add(join(0.002, loop, end), 0.0016, color, 0.4)
        return self.add(egg((0.088, y - 0.001, z + 0.001), (0.0052, 0.005, 0.0045)), 0.0015, color, 0.4)

    def done(self):
        turn, about = spin(0, 0, self.TURN), np.array((0.088, 0, 0))
        for s in self.skins:
            s.pts, s.normal = (s.pts - about) @ turn.T + about, s.normal @ turn.T
        return both(self.skins)


# ---- bones and movements --------------------------------------------------------------------------------------------

def bones():
    out = people.bones()
    for s, k in (('L', 1), ('R', -1)):
        side = lambda p: (float(p[0]) * k, float(p[1]), float(p[2]))
        for name in FINGERS:
            a, b, _, c, _ = _finger(name)
            out[f'{name}{s}'] = (f'hand{s}', side(a), side(b))
            out[f'{name}Tip{s}'] = (f'{name}{s}', side(b), side(c))
        out[f'thumb{s}'] = (f'hand{s}', side(THUMB[1]), side(THUMB[3]))
    return out


#        how far the fingers close: at the knuckle, at the tip, and the thumb
OPEN, EASY, FIST, HOLD = (-0.34, -0.62, -0.25), (0.05, 0.05, 0.0), (1.15, 1.35, 0.55), (0.62, 0.95, 0.3)


def fingers(left, right, base):
    """A movement with the hands of the two sides held in some way."""
    def pose(t):
        out = base(t)
        for s, k, shape in (('L', 1, left), ('R', -1, right)):
            for i, name in enumerate(FINGERS):
                knuckle, tip, _ = shape.get(name, shape['rest']) if isinstance(shape, dict) else shape
                fan = 0 if knuckle < 0 else -0.95 * FAN[name]
                aside = Matrix.Rotation(fan * k, 3, (-0.7071 * k, 0, -0.7071))
                out[f'{name}{s}'] = {'turn': tuple((turned(0, knuckle * k, 0) @ aside).to_euler('XYZ'))}
                out[f'{name}Tip{s}'] = {'turn': (0, tip * k, 0)}
            thumb = (shape['rest'] if isinstance(shape, dict) else shape)[2]
            out[f'thumb{s}'] = {'turn': (0, thumb * k, 0.5 * thumb * k)}
        return out
    return pose


def twist(k, angle, then=(0, 0, 0)):
    """Turns an arm about its own length, on top of another turn: 1.57 shows the palm in front."""
    way = Matrix.Rotation(-angle * k, 3, (0.7071 * k, 0, -0.7071))
    return tuple((turned(*then) @ way).to_euler('XYZ'))


def palm_out(base, sides):
    """A movement in which the raised hands show their palms."""
    def pose(t):
        out = base(t)
        for s in sides:
            k = 1 if s == 'L' else -1
            out[f'armLow{s}'] = {'turn': twist(k, 0.75, out.get(f'armLow{s}', {}).get('turn', (0, 0, 0)))}
            out[f'hand{s}'] = {'turn': twist(k, 0.75, out.get(f'hand{s}', {}).get('turn', (0, 0, 0)))}
        return out
    return pose


def peace(t):
    """Two fingers up beside the face, as in the first drawing of Bean."""
    s = math.sin(2 * math.pi * t)
    out = people.idle(t)
    out['armUpL'] = {'turn': (-0.55, -0.42 + 0.02 * s, 0)}
    out['armLowL'] = {'turn': (0.1, -1.62 + 0.04 * s, 0)}
    out['handL'] = {'turn': (0, 0.1, 0)}
    out['head'] = {'turn': (0, 0.09, 0.08 + 0.02 * s)}
    out['mouth'] = {'size': 1.08}
    return out


VEE = {'index': OPEN, 'middle': OPEN, 'rest': FIST}
HANDS = {'idle': (EASY, EASY), 'walk': (HOLD, HOLD), 'sit': (EASY, EASY), 'cheer': (OPEN, OPEN), 'wave': (OPEN, EASY), 'hold': (EASY, HOLD), 'staff': (EASY, HOLD), 'aim': (HOLD, HOLD), 'shoot': (HOLD, HOLD), 'swing': (EASY, HOLD)}


PALMS = {'wave': 'L', 'cheer': 'LR'}


def person(name, title, pieces, build=people.Build(), clips=None, held=False):
    """`build` is how the body differs from Bean's; with `held` the right hand always holds something."""
    if os.environ.get('ONLY'):  # to look at some pieces quickly
        pieces = {k: v for k, v in pieces.items() if k in os.environ['ONLY'].split(',')}
    model = Figure('characters', name, title)
    from soft import LINE
    model.line = LINE
    model.bones = {}
    for bone, (parent, a, b) in bones().items():
        own = bone if bone in people.bones() else 'handL'
        model.bones[bone] = (parent, build.place(a, {'spine' if bone[:5] == 'armUp' else 'hips' if bone[:5] == 'legUp' else own: 1}), build.place(b, {own: 1}))
    for piece, skins in pieces.items():
        start = time.time()
        model.pieces[piece] = fit(build, flat([skins]))
        if time.time() - start > 15:
            print('SLOW', name, piece, round(time.time() - start), 'seconds')
    size = build.size * build.hip / 0.36
    for n, f, m in clips or people.CLIPS:
        left, right = HANDS[n]
        palms = PALMS.get(n, '')
        if held and n in ('cheer', 'walk'):
            right, palms = HOLD, palms.replace('R', '')
        model.clips.append((n, f, people._sized(fingers(left, right, palm_out(m, palms)), size)))
    model.clips.append(('peace', 90, people._sized(fingers(VEE, EASY, palm_out(peace, 'L')), size)))
    return model


def fit(build, skins):
    """From Bean's measures to those of another body; people.Build has the same rules for one point."""
    b = build
    if (b.size, b.wide, b.hip, b.head, b.face) == (1.0, 1.0, 0.36, HEAD_SIZE, (1.0, 1.0, 1.0)):
        return skins
    marks = ((0, 0), (0.1, 0.1 * b.foot), (0.36, b.hip), (0.715, b.neck))

    def height(z):
        slope = (b.neck - b.hip) / 0.355
        return np.where(z < 0, z * b.foot, np.where(z > 0.715, b.neck + (z - 0.715) * slope, np.interp(z, *zip(*marks))))
    side = lambda p: np.where(p[:, 0] > 0, 1.0, -1.0)
    trunk_ = lambda p: np.stack([p[:, 0] * b.wide, p[:, 1] * b.deep, height(p[:, 2])], 1)

    def head_(p):
        return (p - NECK) / HEAD_SIZE * b.head * b.face + (0, NECK[1] * b.deep, b.neck)

    def arm_(p):
        k, r = side(p), math.sqrt(0.5)
        x, z = p[:, 0] * k - SHOULDER[0], p[:, 2] - SHOULDER[2]
        along, off = (x - z) * r, (x + z) * r
        wrist = (WRIST[0] - SHOULDER[0] + SHOULDER[2] - WRIST[2]) * r
        thick = b.arm_thick + (b.hand - b.arm_thick) * fade(along, wrist - 0.02, wrist + 0.02)
        along = np.where(along < wrist, along * b.arm, wrist * b.arm + (along - wrist) * b.hand)
        off = off * thick
        sx, _, sz = b.trunk(SHOULDER)
        return np.stack([(sx + (along + off) * r) * k, p[:, 1] * thick, sz + (off - along) * r], 1)

    def leg_(p):
        c = 0.082 * side(p)
        k = b.foot + (b.leg_thick - b.foot) * fade(p[:, 2], 0.1, 0.16)
        return np.stack([c * b.wide + (p[:, 0] - c) * k, p[:, 1] * k, height(p[:, 2])], 1)

    def foot_(p):
        c = 0.088 * side(p)
        return np.stack([c * b.wide + (p[:, 0] - c) * b.foot, p[:, 1] * b.foot, p[:, 2] * b.foot], 1)

    def way(bone):
        if bone in ('head', 'eyes', 'mouth'):
            return head_
        if bone[:3] == 'arm' or bone[:4] in ('hand', 'grip', 'ring') or bone[:5] in ('index', 'thumb') or bone[:6] in ('middle', 'little'):
            return arm_
        return leg_ if bone[:3] == 'leg' else foot_ if bone[:4] == 'foot' else trunk_
    for s in skins:
        shares = {}
        for bone, w in s.bones.items():
            shares[way(bone)] = shares.get(way(bone), 0) + w
        total = np.maximum(sum(shares.values()), 1e-9)
        place = lambda p: sum(f(p) * (w / total)[:, None] for f, w in shares.items() if np.max(w) > 0) * b.size
        u = np.cross(s.normal, np.where(np.abs(s.normal[:, 2:]) > 0.7, (1.0, 0, 0), (0, 0, 1.0)))
        u /= np.maximum(length(u), 1e-9)[:, None]
        v, e = np.cross(s.normal, u), 5e-4
        n = np.cross(place(s.pts + e * u) - place(s.pts - e * u), place(s.pts + e * v) - place(s.pts - e * v))
        s.normal = n / np.maximum(length(n), 1e-15)[:, None]
        s.pts = place(s.pts)
    return skins


def boy(name, title, pieces, hat=None, covered=False):
    """Bean: his head, face, glasses and hair, and what he wears."""
    top = {'Head': lambda: on_head(head()), 'Neck': neck, 'Eyes': lambda: on_head(eyes()), 'Brows': lambda: on_head(brows()), 'Mouth': lambda: on_head(mouth()),
           'Glasses': lambda: on_head(glasses()[0]), 'Lenses': lambda: on_head(glasses()[1]), 'Hair': lambda: on_head(hair(covered or hat is not None))}
    if hat:
        top['Hat'] = lambda: on_head(hat())
    return person(name, title, {**top, **pieces})
