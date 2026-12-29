# Author: Vu Le Minh
"""The police car and the truck that sells sweet potatoes, after their drawings in Origins/NPCs. Runs inside Blender:
blender --background --python art3d/scripts/vehicles_ver02.py -- [police-car stall-9]

Both drive towards -Y. Bodies are distance fields (soft.py), what is made of boards and iron are moulds (stall_kit.py).
The wheels turn: bones `front` and `rear`, movement `drive`."""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.dont_write_bytecode = True

import numpy as np  # noqa: E402

import kit  # noqa: E402
import soft  # noqa: E402
import things_ver02 as things  # noqa: E402
from carpentry import at, thing  # noqa: E402
from kit import beam, blob, box, can, prism, tube  # noqa: E402
from melt import laid, noise, warmer  # noqa: E402
from soft import Form, bump, cut, egg, fade, ink, join, keep, mirrored, rope, skin_of, smax, swell, wash  # noqa: E402
from stall_kit import blossom, crate, curtain, lantern, moved, of, posts, smooth, sweet_potato  # noqa: E402

TITLES = kit.titles()
YZ, XZ = (1, 2), (0, 2)


# ---- tools for bodies --------------------------------------------------------------------------------------------------

def table(fn, points, axes, room, step=0.004):
    """A drawing on a wall, worked out once on a fine grid: much faster than asking every line for every point."""
    q = np.array(points, float)[:, :2]
    lo, hi = q.min(0) - room, q.max(0) + room
    n = np.ceil((hi - lo) / step).astype(int) + 1
    u, v = np.meshgrid(lo[0] + np.arange(n[0]) * step, lo[1] + np.arange(n[1]) * step, indexing='ij')
    at_ = np.zeros((u.size, 3))
    at_[:, axes[0]], at_[:, axes[1]] = u.ravel(), v.ravel()
    grid = fn(at_).reshape(n)

    def look(p):
        w = p[:, axes]
        inside = np.clip(w, lo, hi - step * 1.001)
        g = (inside - lo) / step
        i = g.astype(int)
        f = g - i
        a, b = i[:, 0], i[:, 1]
        x, y = f[:, 0], f[:, 1]
        d = (grid[a, b] * (1 - x) + grid[a + 1, b] * x) * (1 - y) + (grid[a, b + 1] * (1 - x) + grid[a + 1, b + 1] * x) * y
        return d + soft.length(np.column_stack([w - inside, np.zeros(len(w))]))
    return look


def flat_shape(points, axes=XZ, both=False, room=0.12):
    """The inside of a drawing, as a form that knows how large it is; `both`: and its mirror image at -x."""
    look, q = table(soft.flat_shape(points, axes), points, axes, room), np.array(points, float)[:, :2]
    lo, hi = np.full(3, -9.0), np.full(3, 9.0)
    lo[list(axes)], hi[list(axes)] = q.min(0), q.max(0)
    if both:
        lo[0] = -hi[0]
        return Form(lambda p: look(np.column_stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]])), lo, hi)
    return Form(look, lo, hi)


def flat_line(points, axes=XZ, steps=5, closed=False):
    return table(soft.flat_line(points, axes, steps, closed), points, axes, 0.08, 0.003)


def beyond(axis, limit, way=1):
    """Everything on one side of a wall: more than `limit` along an axis (way 1) or less than it (way -1)."""
    lo, hi = np.full(3, -9.0), np.full(3, 9.0)
    (lo if way > 0 else hi)[axis] = limit
    return Form(lambda p: way * (limit - p[:, axis]), lo, hi)


def edge_of(shape, wide):
    return Form(lambda p: np.abs(shape(p)) - wide, shape.lo - wide, shape.hi + wide)


def less(shape, d):
    return Form(lambda p: shape(p) + d, shape.lo + d, shape.hi - d)


def body(profile, half, k=0.09, ends=None):
    """A body from its side view, (y, z) points, and half its width at every height; `ends`: how much narrower along y."""
    side = flat_shape(smooth(profile, 5), YZ, room=0.4)
    pts = np.array(profile, float)
    zs, ws = np.array(half, float).T

    def fn(p):
        w = np.interp(p[:, 2], zs, ws)
        if ends:
            w = w - ends(p[:, 1])
        return smax(side(p), np.abs(p[:, 0]) - w, k)
    return Form(fn, (-ws.max(), *(pts.min(0) - 0.03)), (ws.max(), *(pts.max(0) + 0.03)))


def turned(y, z, rows, x=0.0):
    """A thing turned on a lathe, its axle along x: (x from the middle outwards, radius) points of half its section."""
    shape = flat_shape(rows, XZ)
    rows = np.array(rows, float)
    r = rows[:, 1].max()

    def fn(p):
        q = np.zeros_like(p)
        q[:, 0], q[:, 2] = p[:, 0] - x, np.hypot(p[:, 1] - y, p[:, 2] - z)
        return shape(q)
    return Form(fn, (x + rows[:, 0].min(), y - r, z - r), (x + rows[:, 0].max(), y + r, z + r))


def paintwork(color, much=0.1, light='#ffffff', wood=False):
    """Paint put on with a brush: long soft strokes, lighter where the sky falls on it."""
    base = color if callable(color) else wash(color)

    def paint(p, n):
        c = base(p, n)
        q = p / ((0.035, 0.3, 0.035) if wood else (0.09, 0.16, 0.06))
        c = c * (1 + 2 * much * (noise(q, 5) - 0.5) + much * (noise(p / 0.018, 8) - 0.5))[:, None]
        return np.clip(laid(c, light, 0.22 * fade(n[:, 2], 0.45, 1.0)), 0, 1)
    return paint


def where(form, *rules, lift=(-0.012, 0.004), k=0.002):
    """A layer on a body, only where all the rules are negative."""
    return keep(k, skin_of(form, *lift), *rules)


def line_on(points, wide, axes=YZ, closed=False, steps=4, side=0.35):
    """How deep a groove is, drawn on the sides (YZ) or on the ends (XZ)."""
    far = flat_line(points, axes, steps, closed)
    on = (lambda p: fade(np.abs(p[:, 0]), side, side + 0.05)) if axes == YZ else (lambda p: 1.0)
    return lambda p: np.exp(-(far(p) / wide) ** 2) * on(p)


def both_sides(points):
    return [(-x, z) for x, z in reversed(points)] + list(points)


def bent(p, x):
    """A share that is 1 on both flanks."""
    return fade(np.abs(p[:, 0]), x, x + 0.03)


def tyre(y, z, r, w, x, color='#3d3a40', blocks=26):
    """One wheel's rubber on the +x side; x is the middle of its width."""
    h = w / 2
    ring = turned(y, z, smooth([(-h, r * 0.62), (-h * 0.98, r * 0.86), (-h * 0.72, r * 0.99), (h * 0.72, r * 0.99), (h * 0.98, r * 0.86), (h, r * 0.72), (h * 0.7, r * 0.6)], 4), x)
    tread = lambda p: -0.006 * fade(np.hypot(p[:, 1] - y, p[:, 2] - z), r * 0.9, r * 0.95) * (np.maximum(bump(np.cos(np.arctan2(p[:, 2] - z, p[:, 1] - y) * blocks), 1.0, 0.25), np.maximum(bump(np.abs(p[:, 0] - x), h * 0.33, 0.007), 0)))
    rim = lambda p: 0.002 * np.cos(np.hypot(p[:, 1] - y, p[:, 2] - z) / 0.012) * fade(p[:, 0] - x, h * 0.6, h * 0.8) * bump(np.hypot(p[:, 1] - y, p[:, 2] - z), r * 0.78, r * 0.1)
    return swell(ring, lambda p: tread(p) + rim(p)), color


def wheels(axles, r, w, x, bones, cap):
    """Both wheels of each axle: rubber and a cap made by cap(y, z, x of its outer side)."""
    out = []
    for y, bone in zip(axles, bones):
        ring, color = tyre(y, r, r, w, x)
        out.append(sculpt(mirrored(ring), 0.009, paintwork(color, 0.14, '#8a8690'), bone, 0.9, 'cloth', share=0.35))
        out += [sculpt(mirrored(f), h, paint, bone, line, look) for f, h, paint, line, look in cap(y, r, x + w / 2)]
    return out


def lamp(form, seat, rim, glass, r, bone='root'):
    """A round lamp: `seat` is where it sits, on the front."""
    x, y, z = seat
    ring = rope([(x + r * math.cos(a), y, z + r * math.sin(a), 0.022) for a in np.linspace(0, 2 * math.pi, 17)[:-1]], 3, closed=True)
    glow = lambda p: 1 - np.hypot(p[:, 0] - x, p[:, 2] - z) / r
    bulb = egg((x, y + 0.012, z), (r * 0.97, 0.05, r * 0.97))
    return [sculpt(ring, 0.006, paintwork(rim), bone, 0.8), sculpt(bulb, 0.007, wash('#f7d99a', (lambda p: fade(glow(p), 0.05, 0.7), '#fff3cf'), (lambda p: fade(glow(p), 0.55, 0.95), '#fffbe9')), bone, 0.4, 'glow', shade=0.3)]


ROLL = lambda t: {b: {'turn': (2 * math.pi * t, 0, 0)} for b in ('front', 'rear')}


def sculpt(*args, **more):
    """Waits until its piece is really wanted."""
    return lambda: soft.sculpt(*args, **more)


def sized(pieces, k):
    out = {}
    for piece, makes in pieces.items():
        if soft.wanted(piece):
            out[piece] = [m() for m in makes]
            for s in out[piece]:
                s.pts = s.pts * k
    return out


# ---- the police car -------------------------------------------------------------------------------------------------------------

WHITE, BLACK, GLASS, SILVER = '#eee7dc', '#38383f', '#8fb2c4', '#c3c1c0'
BELT = 0.735  # black below, white above


def police_car():
    """Its underside; the rest is made of fields in `police_body`."""
    return {'Chassis': of('dark', box((0, 0, 0.27), (1.3, 3.1, 0.2), '#2c2b30', bevel=0.03, outline=0), [tube([(-0.7, y, 0.31, 0.05), (0.7, y, 0.31, 0.05)], '#2c2b30', bone=b, seg=14, steps=1, outline=0) for y, b in ((-0.98, 'front'), (0.98, 'rear'))])}


def police_body(c):
    soft.ROOM = 0.4  # every form here is asked as a whole, so large groups of points are quicker
    r, ya = 0.31, 0.98
    profile = [(-1.66, 0.22), (-1.7, 0.4), (-1.7, 0.58), (-1.6, 0.86), (-1.36, 0.985), (-1.0, 1.06), (-0.74, 1.09), (-0.56, 1.24), (-0.32, 1.47), (-0.16, 1.57), (0.1, 1.61), (0.38, 1.61), (0.68, 1.57), (0.88, 1.48), (1.06, 1.28), (1.2, 1.12), (1.36, 1.085), (1.56, 1.05), (1.64, 0.92), (1.67, 0.62), (1.7, 0.56), (1.68, 0.3), (1.6, 0.22), (0.6, 0.2), (-0.6, 0.2)]
    half = [(0.2, 0.735), (0.32, 0.79), (0.55, 0.825), (0.78, 0.815), (0.96, 0.785), (1.09, 0.72), (1.2, 0.675), (1.4, 0.59), (1.54, 0.52), (1.62, 0.46)]
    ends = lambda y: 0.17 * fade(np.abs(y), 1.25, 1.85) ** 1.5
    shell = body(profile, half, 0.075, ends)
    wells = mirrored(join(0, *[Form(lambda p, y=y: smax(np.hypot(p[:, 1] - y, p[:, 2] - r) - 0.365, 0.5 - p[:, 0], 0.03), (0.45, y - 0.37, r - 0.37), (0.9, y + 0.37, r + 0.37)) for y in (-ya, ya)]))
    doors = [line_on(l, 0.0075) for l in ([(-0.66, 1.07), (-0.68, 0.9), (-0.655, 0.6), (-0.62, 0.34)], [(0.17, 1.1), (0.175, 0.7), (0.175, 0.32)], [(0.93, 1.1), (0.925, 0.92), (0.86, 0.79), (0.72, 0.68), (0.62, 0.52), (0.58, 0.34)], [(-0.62, 0.325), (0.0, 0.31), (0.58, 0.325)])]
    flap_ = line_on([(1.15, 0.78), (1.32, 0.78), (1.32, 0.94), (1.15, 0.94)], 0.0065, closed=True, steps=0)
    bonnet = lambda p: np.exp(-((np.abs(p[:, 0]) - 0.6 - 0.05 * p[:, 1]) / 0.008) ** 2) * fade(p[:, 2], 0.86, 0.9) * fade(-p[:, 1], 0.72, 0.76)
    boot = lambda p: np.exp(-((np.abs(p[:, 0]) - 0.6) / 0.008) ** 2) * fade(p[:, 2], 0.85, 0.9) * fade(p[:, 1], 1.2, 1.24)
    bumpers = lambda p: 0.02 * fade(-p[:, 2], -0.625, -0.6) * fade(np.abs(p[:, 1]), 1.3, 1.36)
    sill = lambda p: 0.012 * fade(-p[:, 2], -0.31, -0.29) * fade(-np.abs(p[:, 1]), -0.6, -0.55)
    pressed = lambda p: bumpers(p) + sill(p) - 0.009 * np.max([d(p) for d in (*doors, flap_, bonnet, boot)], 0)
    shell = cut(0.012, swell(shell, pressed, 0.03), wells)

    dark_front = flat_shape(both_sides([(0.0, 0.915), (0.2, 0.888), (0.43, 0.87), (0.46, 0.5)][::-1]), XZ)
    dark_back = flat_shape([(-0.47, 0.4), (0.47, 0.4), (0.43, 0.74), (-0.43, 0.74)], XZ)

    def black(p):
        d = p[:, 2] - BELT
        d = np.where(p[:, 1] < -1.4, np.minimum(d, dark_front(p)), d)
        d = np.where(p[:, 1] > 1.4, np.minimum(d, dark_back(p)), d)
        return fade(-d, -0.0025, 0.0025)
    two = wash(WHITE, (black, BLACK))
    out = {'Body': [sculpt(shell, 0.0095, paintwork(two, 0.07), 'root', 1.0, 'rubber', share=0.3, borders=lambda p: two(p, None))]}

    # windows
    flank = lambda p: 0.36 - np.abs(p[:, 0])
    front, back = beyond(1, -0.12, -1), beyond(1, 0.62)
    dark, seal = paintwork('#33343b', 0.08), []
    tone = wash(GLASS, (lambda p: 0.5 * fade(p[:, 2], 1.25, 1.55), '#6f95ab'), (lambda p: 0.3 * fade(noise(p / (0.4, 0.4, 0.16), 3), 0.45, 0.7), '#c4dde6'))
    seats = [flat_shape(smooth(s, 4), YZ) for s in ([(-0.02, 1.09), (0.0, 1.22), (0.05, 1.34), (0.13, 1.36), (0.16, 1.2), (0.15, 1.09)], [(0.55, 1.09), (0.57, 1.22), (0.62, 1.33), (0.7, 1.34), (0.74, 1.2), (0.75, 1.09)])]
    steering = flat_line([(-0.4, 1.23, 0.018), (-0.33, 1.11, 0.018)], YZ, 0)
    rests = flat_shape(smooth([(0.2, 1.06), (0.19, 1.2), (0.24, 1.27), (0.37, 1.27), (0.42, 1.2), (0.41, 1.06)], 4), XZ)
    mirror_in = flat_shape(smooth([(-0.12, 1.36), (0.12, 1.36), (0.13, 1.44), (-0.13, 1.44)], 3), XZ)
    fold = lambda p: np.column_stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]])
    inner_side = lambda p: 0.62 * np.max([fade(-s(p), -0.006, 0.006) for s in (*seats, steering)], 0)
    inner_end = lambda p: 0.55 * np.maximum(fade(-rests(fold(p)), -0.006, 0.006), fade(-mirror_in(p), -0.006, 0.006))
    side_glass, end_glass = wash(tone, (inner_side, '#38505f')), wash(tone, (inner_end, '#38505f'))
    all_side = [(-0.47, 1.075), (-0.43, 1.17), (-0.3, 1.33), (-0.16, 1.46), (-0.05, 1.505), (0.3, 1.515), (0.55, 1.495), (0.7, 1.435), (0.83, 1.24), (0.915, 1.085), (0.5, 1.075), (0.0, 1.07)]
    out['Windows'] = [sculpt(where(shell, flat_shape(smooth(all_side, 2), YZ), flank, lift=(-0.02, 0.0045)), 0.0065, dark, 'root', 0.7, 'rubber')]
    panes = ([(-0.42, 1.095), (-0.395, 1.16), (-0.27, 1.32), (-0.15, 1.43), (-0.05, 1.475), (0.125, 1.483), (0.125, 1.095)], [(0.28, 1.095), (0.28, 1.485), (0.5, 1.47), (0.645, 1.42), (0.665, 1.095)], [(0.715, 1.1), (0.7, 1.35), (0.78, 1.23), (0.865, 1.105)])
    out['Windows'] += [sculpt(where(shell, flat_shape(q, YZ), flank, lift=(-0.008, 0.0125), k=0.004), 0.006, side_glass, 'root', 0.35, 'glaze', borders=lambda p: side_glass(p, None)) for q in panes]
    for rule, low, high in ((front, 1.105, 1.505), (back, 1.13, 1.5)):
        wide = [(0.0, low - 0.012), (0.4, low - 0.008), (0.655, low), (0.62, low + 0.12), (0.535, high - 0.04), (0.49, high), (0.25, high + 0.018), (0.0, high + 0.024)]
        whole = lambda g: flat_shape([(-x * (1 - g / 0.6), z) for x, z in reversed(wide[1:-1])] + [(x * (1 - g / 0.6), z) for x, z in wide], XZ)
        s = whole(0)
        out['Windows'] += [sculpt(where(shell, s, rule, lift=(-0.02, 0.005)), 0.0065, dark, 'root', 0.7, 'rubber'), sculpt(where(shell, less(s, 0.022), rule, lift=(-0.008, 0.0125), k=0.004), 0.006, end_glass, 'root', 0.35, 'glaze', borders=lambda p: end_glass(p, None))]
    on_glass = lambda x, z, up=0.02: (x, float(np.interp(z, (1.09, 1.24, 1.47), (-0.74, -0.56, -0.32))) - up, z)
    out['Wipers'] = [sculpt(join(0.004, rope([(*on_glass(x, 1.1, 0.035), 0.016), (*on_glass(x + 0.02, 1.115, 0.035), 0.013), (*on_glass(x + 0.14, 1.15), 0.011)], 3), rope([(*on_glass(x + 0.03, 1.125), 0.0075), (*on_glass(x + 0.2, 1.162), 0.0095), (*on_glass(x + 0.42, 1.152), 0.0065)], 4)), 0.0042, dark, 'root', 0.6, 'rubber') for x in (-0.44, 0.1)]

    # front and back
    lamp_front = flat_shape(smooth([(0.375, 0.62), (0.4, 0.86), (0.6, 0.86), (0.8, 0.85), (0.86, 0.75), (0.83, 0.63), (0.6, 0.605)], 4), XZ, True)
    orange = lambda p: fade(p[:, 1] + 0.35 * (np.abs(p[:, 0]) - 0.7), -1.513, -1.507)
    bright = wash('#dcdad6', (lambda p: 0.8 * np.exp(-((np.hypot(np.abs(p[:, 0]) - 0.5, p[:, 2] - 0.74)) / 0.07) ** 2), '#ffffff'), (lambda p: 0.35 * fade(noise(p / (0.02, 0.2, 0.2), 3), 0.5, 0.7), '#b9bfc4'), (orange, '#f09a26'), (lambda p: orange(p) * 0.5 * fade(p[:, 2], 0.74, 0.84), '#ffc25a'))
    out['Lamps'] = [sculpt(where(shell, lamp_front, beyond(1, -1.33, -1), lift=(-0.03, 0.017), k=0.006), 0.0065, bright, 'root', 0.7, 'glaze', borders=lambda p: bright(p, None))]
    lamp_back = flat_shape(smooth([(0.43, 0.615), (0.405, 0.9), (0.6, 0.925), (0.86, 0.915), (0.88, 0.76), (0.86, 0.615), (0.64, 0.605)], 4), XZ, True)
    low = lambda p: fade(-p[:, 2], -0.742, -0.738)
    tail = wash('#d62a2a', (lambda p: 0.5 * np.exp(-((p[:, 2] - 0.83) / 0.05) ** 2), '#f4574a'), (low, '#f09a26'), (lambda p: low(p) * fade(-np.abs(p[:, 0]), -0.592, -0.588), '#dcdad6'))
    ribs = lambda p: -0.004 * bump(p[:, 2], 0.74, 0.005) - 0.0012 * (1 + np.cos(p[:, 2] / 0.0036))
    out['Lamps'] += [sculpt(swell(where(shell, lamp_back, beyond(1, 1.42), lift=(-0.03, 0.017), k=0.006), ribs), 0.006, tail, 'root', 0.7, 'glaze', borders=lambda p: tail(p, None))]
    fog = flat_shape([(0.46, 0.33), (0.585, 0.33), (0.585, 0.425), (0.46, 0.425)], XZ, True)
    ahead, behind = beyond(1, -1.3, -1), beyond(1, 1.3)
    out['Lamps'] += [sculpt(where(shell, less(fog, -0.016), ahead, lift=(-0.01, 0.007)), 0.005, '#26262b', 'root', 0.5, 'rubber'), sculpt(where(shell, fog, ahead, lift=(-0.01, 0.013), k=0.004), 0.005, wash('#cfccc8', (lambda p: 0.5 * fade(p[:, 2], 0.37, 0.42), '#ffffff')), 'root', 0.4, 'glaze')]
    mouth = flat_shape(smooth(both_sides([(0.345, 0.3), (0.37, 0.4), (0.33, 0.435)]), 2), XZ)
    grill_ = flat_shape(both_sides([(0.29, 0.6), (0.36, 0.8)]), XZ)
    black_ = wash('#1f1f24')
    out['Grille'] = [sculpt(where(shell, mouth, ahead, lift=(-0.01, 0.0045)), 0.006, black_, 'root', 0.4), sculpt(where(shell, grill_, ahead, lift=(-0.01, 0.0045)), 0.006, black_, 'root', 0.4),
                     sculpt(where(shell, mouth, lambda p: np.minimum(np.minimum(np.abs(p[:, 2] - 0.352), np.abs(p[:, 2] - 0.398)) - 0.007, np.abs(np.abs(p[:, 0]) - 0.17) - 0.009), ahead, lift=(0.0, 0.012)), 0.0045, dark, 'root', 0.3, 'rubber'),
                     sculpt(where(shell, edge_of(grill_, 0.011), ahead, lift=(-0.005, 0.017), k=0.004), 0.0045, wash('#cfcdca'), 'root', 0.6, 'metal'), sculpt(where(shell, grill_, lambda p: np.min([np.abs(p[:, 2] - z) for z in (0.65, 0.7, 0.75)], 0) - 0.0085, ahead, lift=(-0.002, 0.0145), k=0.004), 0.0042, wash('#b9b7b5'), 'root', 0.4, 'metal')]
    out['Grille'].append(sculpt(egg((0, -1.7, 0.703), (0.074, 0.04, 0.042)), 0.0045, wash('#c9c8c7', (lambda p: 0.7 * fade(p[:, 2], 0.7, 0.74), '#ffffff')), 'root', 0.7, 'metal'))
    plate_ = flat_shape(smooth(both_sides([(0.19, 0.62), (0.205, 0.7), (0.19, 0.785)]), 1), XZ)
    out['Plate'] = [sculpt(where(shell, edge_of(less(plate_, -0.02), 0.02), behind, lift=(-0.005, 0.014), k=0.006), 0.0055, dark, 'root', 0.7, 'rubber'), sculpt(where(shell, plate_, behind, lift=(-0.01, 0.007)), 0.006, wash('#2b2b31'), 'root', 0.3)]

    # small things
    handles = []
    for y in (0.03, 0.77):
        x = float(np.interp(0.905, *np.array(half).T))
        handles.append(sculpt(mirrored(rope([(x + 0.008, y - 0.062, 0.9, 0.024), (x + 0.008, y + 0.062, 0.9, 0.024)], 0, 0.7, (0, 1, 0.0001))), 0.005, paintwork(WHITE, 0.05), 'root', 0.7, 'rubber'))
    out['Handles'] = handles
    shellm = join(0.02, egg((0.875, -0.52, 1.09), (0.105, 0.07, 0.095), 2.8), rope([(0.68, -0.5, 1.04, 0.03), (0.8, -0.51, 1.055, 0.028)], 0))
    look_back = lambda p: fade(p[:, 1], -0.463, -0.459) * fade(-(((p[:, 0] - 0.88) / 0.082) ** 2 + ((p[:, 2] - 1.09) / 0.072) ** 2), -1.0, -0.94)
    glass_m = wash('#3a3a41', (look_back, '#a9c4d0'))
    out['Mirrors'] = [sculpt(mirrored(shellm), 0.0055, lambda p, n: glass_m(np.column_stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]]), n), 'root', 0.9, 'rubber')]
    y0 = 0.14
    red = lambda p, n: laid(laid(np.broadcast_to(ink('#cf1f22'), (len(p), 3)).copy(), '#ff7a50', 0.85 * np.exp(-((np.abs(p[:, 0]) - 0.32) / 0.1) ** 2 - ((p[:, 2] - 1.785) / 0.05) ** 2)), '#ff9f92', 0.5 * fade(p[:, 2], 1.83, 1.88))
    grooves = lambda p: -0.004 * np.maximum(bump(np.abs(p[:, 0]), 0.2, 0.006), bump(np.abs(p[:, 0]), 0.44, 0.006))
    light = swell(Form(lambda p: smax(smax(np.abs(p[:, 0]) - (0.545 - 0.35 * np.maximum(p[:, 2] - 1.77, 0)), np.abs(p[:, 1] - y0) - (0.165 - 0.35 * np.maximum(p[:, 2] - 1.77, 0)), 0.05), np.abs(p[:, 2] - 1.785) - 0.092, 0.05), (-0.55, -0.05, 1.68), (0.55, 0.32, 1.89)), grooves)
    out['Light bar'] = [sculpt(cut(0.004, light, egg((0, y0, 1.785), (0.104, 0.6, 0.6), 8)), 0.0065, red, 'root', 0.8, 'glaze', shade=0.5),
                        sculpt(swell(egg((0, y0, 1.785), (0.112, 0.182, 0.106), 7), lambda p: 0.0016 * np.cos(p[:, 2] / 0.0032)), 0.0052, wash('#c3c0be', (lambda p: 0.4 * fade(p[:, 2], 1.8, 1.89), '#ffffff')), 'root', 0.8, 'metal'),
                        sculpt(mirrored(egg((0.33, y0, 1.655), (0.085, 0.13, 0.06), 5)), 0.007, dark, 'root', 0.7, 'rubber')]
    out['Antenna'] = [sculpt(join(0.004, rope([(0.0, 1.4, 1.07, 0.034), (0.0, 1.4, 1.105, 0.03), (0.0, 1.405, 1.15, 0.018)], 2), rope([(0.0, 1.405, 1.14, 0.013), (0.0, 1.425, 1.36, 0.009)], 0), egg((0, 1.426, 1.37), (0.018, 0.018, 0.024))), 0.0045, dark, 'root', 0.7, 'rubber')]

    def cap(y, z, x):
        disc = turned(y, z, smooth([(-0.1, 0.0), (-0.1, 0.2), (-0.012, 0.208), (0.0, 0.198), (-0.01, 0.17), (0.008, 0.12), (0.014, 0.05), (0.014, 0.0)], 3), x)
        holes = join(0, *[egg((x, y + 0.133 * math.cos(a), z + 0.133 * math.sin(a)), (0.09, 0.034, 0.034), 2.6, rot=soft.spin(a)) for a in (math.pi / 3 * i + 0.3 for i in range(6))])
        nuts = lambda p: 0.004 * (np.hypot(p[:, 1] - y, p[:, 2] - z) < 0.2) * np.max([np.exp(-(np.hypot(p[:, 1] - y - 0.052 * math.cos(a), p[:, 2] - z - 0.052 * math.sin(a)) / 0.009) ** 2) for a in (math.pi / 3 * i for i in range(6))], 0)
        hub = lambda p: -0.0025 * bump(np.hypot(p[:, 1] - y, p[:, 2] - z), 0.075, 0.005)
        return [(cut(0.008, swell(disc, lambda p: nuts(p) + hub(p)), holes), 0.0055, wash('#bdbbba', (lambda p: 0.5 * fade(p[:, 2], z, z + 0.2), '#e9e7e4')), 0.7, 'metal'), (turned(y, z, [(-0.13, 0.0), (-0.13, 0.19), (-0.045, 0.19), (-0.045, 0.0)], x), 0.009, wash('#232328'), 0, 'cloth')]
    out['Wheels'] = wheels((-ya, ya), r, 0.2, 0.735, ('front', 'rear'), cap)
    return sized(out, c.k)


# ---- the truck with sweet potatoes ------------------------------------------------------------------------------------------------------

GREEN, OLD_CREAM, BARK_, WINE, IRON_ = '#8d9d7c', '#e3d3b4', '#96683f', '#91424a', '#56464a'


def basket(r=0.27, high=0.26):
    rows = [(0, 0, 0, r * 0.72, r * 0.72), (high * 0.5, 0, 0, r * 0.93, r * 0.93), (high, 0, 0, r, r)]
    out = of('straw', kit.loft(rows, '#d8b276', seg=40), [p for p in kit_ring(r, high)])
    return out


def kit_ring(r, high):
    n = 26
    return [blob((r * math.cos(a), r * math.sin(a), high), (0.034, 0.05, 0.034), '#e2c088', seg=12, rows=8, outline=0.6).turn(0, 0, 0) for a in (2 * math.pi * i / n for i in range(n))]


def oven():
    """An iron oven like half a barrel; its mouth looks to +x."""
    w, d, h = 0.62, 0.86, 0.34  # along x, along y, up to where the arch begins
    arch = [(-d / 2, 0.0), (d / 2, 0.0), (d / 2, h)] + [(d / 2 * math.cos(a), h + 0.27 * math.sin(a)) for a in np.linspace(0, math.pi, 17)[1:-1]] + [(-d / 2, h)]
    turn = lambda parts: [p.turn(rz=math.pi / 2) for p in parts]  # drawn as seen from +x
    out = turn(of('steel', prism(arch, -w / 2, w / 2, IRON_, bevel=0.02)))
    grow = lambda q, k: [((x) * k, z * k if z > 0.02 else z) for x, z in q]
    bands = [prism(grow(arch, 1.035), y - 0.022, y + 0.022, '#4b3c40', bevel=0.008) for y in (-w / 2 + 0.03, w / 2 - 0.03)]
    out += turn(of('steel', bands, box((0, 0, h), (d + 0.035, w + 0.02, 0.05), '#4b3c40', bevel=0.01), box((0, 0, 0.03), (d + 0.05, w + 0.04, 0.06), '#4b3c40', bevel=0.012)))
    m = [(0.24 * math.cos(a), 0.17 + 0.23 * math.sin(a)) for a in np.linspace(0, math.pi, 15)]
    door = [(0.24, 0.08), *m, (-0.24, 0.08)]
    hole = [(x * 0.74, 0.115 + (z - 0.08) * 0.74) for x, z in door]
    out += turn(of('steel', prism(door, -w / 2 - 0.04, -w / 2 + 0.02, '#6b585c', bevel=0.012)))
    out += turn(of('ember', prism(hole, -w / 2 - 0.047, -w / 2 - 0.02, '#3a1d18', bevel=0.004, outline=0)))
    out += turn(of('ember', [blob((x, -w / 2 - 0.045, z), (0.052, 0.03, 0.045), '#ff9a3c', seg=16, outline=0.3) for x, z in ((-0.12, 0.15), (-0.02, 0.155), (0.09, 0.15), (-0.06, 0.21), (0.045, 0.21))]))
    out += turn(of('steel', [blob((x, y * (w / 2 + 0.004), z), (0.014, 0.012, 0.014), '#7a666a', seg=10, rows=8, outline=0.3) for y in (-1, 1) for x, z in ((-0.38, 0.09), (0.38, 0.09), (-0.38, 0.27), (0.38, 0.27), (-0.38, 0.36), (0.38, 0.36))]))
    pipe = of('steel', can(0, 0, 0.58, 0.7, 0.15, 0.13, IRON_, bevel=0.012), can(0, 0, 0.68, 1.88, 0.098, 0.098, IRON_), can(0, 0, 0.98, 1.05, 0.118, 0.118, '#4b3c40', bevel=0.012), can(0, 0, 1.56, 1.62, 0.118, 0.118, '#4b3c40', bevel=0.012), can(0, 0, 1.86, 1.94, 0.16, 0.16, IRON_, bevel=0.014), can(0, 0, 1.93, 2.06, 0.15, 0.02, IRON_, bevel=0.01))
    return out + at(pipe, 0.0, 0.17)


def truck():
    x, y0, y1, z0, z1 = 0.78, -0.4, 1.66, 0.72, 1.06  # the bed
    out = {'Chassis': of('dark', box((0, 0.1, 0.5), (0.9, 3.0, 0.16), '#3d3337', bevel=0.02), box((0.5, 0.2, 0.48), (0.24, 0.5, 0.22), '#4a3d41', bevel=0.02), box((-0.5, 0.2, 0.48), (0.24, 0.5, 0.22), '#4a3d41', bevel=0.02), [tube([(-0.62, y, 0.33, 0.05), (0.62, y, 0.33, 0.05)], '#3d3337', bone=b, seg=14, steps=1, outline=0) for y, b in ((-0.95, 'front'), (0.95, 'rear'))])}
    bed = [box((0, (y0 + y1) / 2, z0), (2 * x, y1 - y0, 0.09), GREEN, bevel=0.014)]
    for k in (1, -1):
        bed += [box((k * x, (y0 + y1) / 2, (z0 + z1) / 2 - 0.02), (0.05, y1 - y0, z1 - z0 + 0.06), GREEN, bevel=0.012), box((k * (x + 0.008), (y0 + y1) / 2, z1), (0.09, y1 - y0 + 0.06, 0.075), GREEN, bevel=0.018), box((k * (x + 0.012), (y0 + y1) / 2, z0 - 0.035), (0.07, y1 - y0 + 0.02, 0.07), GREEN, bevel=0.014), box((k * (x + 0.02), (y0 + y1) / 2, 0.875), (0.035, y1 - y0 - 0.04, 0.03), GREEN, bevel=0.008)]
        bed += [box((k * (x + 0.035), y, 0.985), (0.05, 0.05, 0.12), GREEN, bevel=0.01) for y in (-0.2, 0.2, 0.62, 1.05, 1.45)]
    for y, w in ((y1, 0.05), (y0 + 0.02, 0.04)):
        bed += [box((0, y, (z0 + z1) / 2 - 0.02), (2 * x, w, z1 - z0 + 0.06), GREEN, bevel=0.012), box((0, y, z1), (2 * x + 0.1, 0.09, 0.075), GREEN, bevel=0.018)]
    bed += [box((q, y1 + 0.03, 0.88), (0.06, 0.03, 0.26), GREEN, bevel=0.01) for q in (-0.42, 0, 0.42)] + [box((0, y1 - 0.02, 0.6), (1.2, 0.06, 0.2), GREEN, bevel=0.014)]
    out['Bed'] = of('planks', bed) + of('steel', [box((k * (x - 0.02), y1 + 0.036, 0.9), (0.075, 0.02, 0.3), '#8f8a88', bevel=0.006) for k in (1, -1)], [box((k * (x + 0.036), y1 - 0.03, 0.9), (0.02, 0.075, 0.3), '#8f8a88', bevel=0.006) for k in (1, -1)])
    out['Lamps back'] = []
    for k in (1, -1):
        out['Lamps back'] += of('dark', box((k * 0.6, y1 + 0.02, 0.62), (0.29, 0.07, 0.15), '#5a4a4a', bevel=0.014)) + of('lacquer', box((k * 0.665, y1 + 0.052, 0.62), (0.115, 0.03, 0.105), '#d2432f', bevel=0.01), box((k * 0.54, y1 + 0.052, 0.62), (0.115, 0.03, 0.105), '#f0a53a', bevel=0.01))
    # the wooden roof, its ridge along the truck
    w, eave, ridge_z = 0.74, 2.24, 2.5
    ya, yb = -0.27, 1.5
    post = [box((k * 0.7, y, (0.76 + eave) / 2), (0.1, 0.1, eave - 0.76), BARK_, bevel=0.016) for k in (1, -1) for y in (ya, yb)] + [box((k * 0.7, 0.62, 1.55), (0.08, 0.08, 1.4), BARK_, bevel=0.014) for k in (-1,)]
    post += [beam((k * 0.7, ya - 0.05, eave - 0.04), (k * 0.7, yb + 0.05, eave - 0.04), 0.09, 0.1, BARK_) for k in (1, -1)] + [beam((-0.74, y, eave - 0.02), (0.74, y, eave - 0.02), 0.09, 0.09, BARK_) for y in (ya, yb)] + [box((0, y, (eave + ridge_z) / 2), (0.08, 0.08, ridge_z - eave), BARK_, bevel=0.012) for y in (ya, yb)]
    post += [box((-0.7, 0.62, z), (0.04, 1.7, 0.15), BARK_, bevel=0.012) for z in (1.2, 1.38)]
    out['Posts'] = of('planks', post)
    s = lambda t: ((1 - t) * 0.95, ridge_z - 0.27 * (1 - t))  # t from the eave to the ridge
    far, y_a, y_b = [], -0.46, 1.72
    n = 4
    for k in (1, -1):
        for i in range(n):
            (x0_, q0), (x1_, q1) = s(i / n), s((i + 1) / n + 0.02)
            far.append(prism([(x0_, q0), (x1_, q1), (x1_, q1 + 0.045), (x0_, q0 + 0.045)], y_a + 0.03, y_b - 0.03, ('#9d7047', '#94673f')[i % 2], bevel=0.008) if k > 0 else prism([(-x1_, q1), (-x0_, q0), (-x0_, q0 + 0.045), (-x1_, q1 + 0.045)], y_a + 0.03, y_b - 0.03, ('#9d7047', '#94673f')[i % 2], bevel=0.008))
        for y in np.linspace(y_a + 0.05, y_b - 0.05, 7):
            far.append(tube([(k * 0.99, y, s(0)[1] + 0.055, 0.042), (k * 0.03, y, s(1)[1] + 0.055, 0.042)], '#a87a4c', seg=14, steps=1))
        far.append(tube([(k * 0.96, y_a - 0.05, s(0)[1] - 0.01, 0.05), (k * 0.96, y_b + 0.05, s(0)[1] - 0.01, 0.05)], '#8f623b', seg=16, steps=1))
    far.append(tube([(0, y_a - 0.09, ridge_z + 0.09, 0.07), (0, y_b + 0.09, ridge_z + 0.09, 0.07)], '#8f623b', seg=18, steps=1))
    out['Roof'] = of('planks', far)
    cloth_ = lambda mid: [moved(blossom('#f3b3a6', 0.085, '#d98a7e'), 0, -0.02), moved(sweet_potato(0.2), 0, -0.045), moved(blossom('#f3b3a6', 0.085, '#d98a7e'), 0, -0.02)]
    out['Curtain'] = [p for k in (1, -1) for p in at(curtain(-0.78, 0.78, eave - 0.09, 0.46, [0.62, 1.25, 0.62], WINE, cloth_(k), y=0, pole=None), k * 0.79, 0.62, turn=90 * k)]
    out['Curtain'] += at(curtain(-0.62, 0.62, eave - 0.09, 0.4, [0.62, 1.1, 0.62], WINE, cloth_(0), y=0, pole=None), 0, ya - 0.1) + at(curtain(-0.62, 0.62, eave - 0.09, 0.32, [1, 1, 1], WINE, y=0, pole=None), 0, yb + 0.09, turn=180)
    out['Lantern'] = of('planks', beam((0.72, ya - 0.12, eave + 0.0), (1.04, ya - 0.12, eave + 0.0), 0.055, 0.055, BARK_)) + lantern(1.0, ya - 0.12, eave - 0.02, r=0.155, high=0.4, color='#ffe9ae', marks=blossom('#cf4a3a', 0.1, '#ffe2a8'), cap='#3d332f')
    top = z0 + 0.045
    rnd = np.random.default_rng(4)
    pile = [((-0.1, -0.05, 0.24), 0.2), ((0.1, 0.05, 0.25), -0.4), ((0.0, 0.12, 0.27), 0.9), ((-0.02, -0.02, 0.36), 0.1), ((0.09, -0.1, 0.33), -0.7), ((-0.13, 0.09, 0.32), 0.6)]
    potato = lambda c, a: kit.tube([(-0.17, 0, 0.0, 0.014), (-0.12, 0, 0.0, 0.05), (0.0, 0, 0.015, 0.078), (0.1, 0, 0.0, 0.056), (0.165, 0, -0.01, 0.014)], ('#8a3a55', '#7c3049', '#944560')[int(rnd.integers(3))], seg=20, steps=4, side=(0, 1, 0)).turn(rz=a + math.pi / 2, ry=float(rnd.uniform(-0.35, 0.35))).move(*c)
    out['Potatoes'] = at(basket(), 0.42, 0.12, top + 0.16) + at(of('stone', [potato(c, a) for c, a in pile]), 0.42, 0.12, top + 0.16)
    for p in out['Potatoes']:
        if getattr(p, 'stuff', '') == 'stone':
            p.stuff = 'plain'
    out['Crates'] = at(crate(0.5, 0.5, 0.17), 0.42, 0.12, top) + at(crate(0.44, 0.5, 0.42), -0.42, 0.0, top) + at(crate(0.4, 0.42, 0.34), -0.44, 0.55, top)
    out['Oven'] = at(oven(), 0.36, 1.02, top + 0.02)
    return out


def truck_body(c):
    soft.ROOM = 0.4
    r, ya = 0.335, 0.95
    profile = [(-1.6, 0.5), (-1.645, 0.62), (-1.655, 0.95), (-1.6, 1.2), (-1.5, 1.33), (-1.38, 1.62), (-1.28, 1.86), (-1.14, 1.985), (-0.86, 2.03), (-0.6, 2.0), (-0.47, 1.92), (-0.44, 1.7), (-0.44, 0.52), (-0.55, 0.48), (-1.1, 0.48)]
    half = [(0.45, 0.73), (0.7, 0.785), (1.05, 0.785), (1.3, 0.745), (1.6, 0.675), (1.85, 0.6), (2.03, 0.53)]
    ends = lambda y: 0.13 * fade(-y, 1.2, 1.75) ** 1.4
    shell = body(profile, half, 0.13, ends)
    well = mirrored(Form(lambda p: smax(np.hypot(p[:, 1] + ya, p[:, 2] - r) - 0.385, 0.45 - p[:, 0], 0.03), (0.4, -ya - 0.4, r - 0.4), (0.95, -ya + 0.4, r + 0.4)))
    door = line_on([(-1.24, 1.3), (-1.1, 1.66), (-1.0, 1.84), (-0.85, 1.885), (-0.55, 1.875), (-0.515, 1.7), (-0.515, 0.9), (-0.53, 0.68), (-0.62, 0.6)], 0.0085)
    door2 = line_on([(-1.24, 1.3), (-1.31, 1.12), (-1.33, 0.95), (-1.33, 0.82)], 0.0085)
    belt = lambda p: 0.007 * bump(p[:, 2], 1.27, 0.018) * fade(np.abs(p[:, 0]), 0.5, 0.6)
    gutter = lambda p: 0.013 * bump(p[:, 2], 1.915 + 0.02 * fade(-p[:, 1], 1.0, 1.3), 0.02)
    nose = lambda p: -0.006 * bump(p[:, 2] + 0.25 * np.abs(p[:, 0]) ** 2, 1.19, 0.012) * fade(-p[:, 1], 1.35, 1.45)
    shell = cut(0.012, swell(shell, lambda p: belt(p) + gutter(p) + nose(p) - 0.01 * np.maximum(door(p), door2(p)), 0.03), well)
    worn = wash(GREEN, (lambda p: 0.5 * fade(noise(p / (0.02, 0.09, 0.02), 7), 0.8, 0.9), '#b58a5c'), (lambda p: 0.18 * fade(noise(p / 0.12, 3), 0.55, 0.75), '#a9b795'))
    green, cream = paintwork(worn, 0.12, wood=True), paintwork(OLD_CREAM, 0.08)
    arch = lambda y, x, a0, a1: rope([(x, y + 0.405 * math.cos(a), r + 0.405 * math.sin(a), 0.052) for a in np.linspace(a0, a1, 13)], 3)
    out = {'Cab': [sculpt(join(0.05, shell, mirrored(arch(-ya, 0.76, -0.12, math.pi + 0.12))), 0.0095, green, 'root', 1.0, 'cloth', share=0.3)]}
    rear = swell(arch(ya, 0.8, 0.02, math.pi - 0.02), 0.012)
    hood = Form(lambda p: smax(smax(np.abs(np.hypot(p[:, 1] - ya, p[:, 2] - r) - 0.41) - 0.02, np.abs(p[:, 0] - 0.7) - 0.13, 0.02), r + 0.0 - p[:, 2], 0.01), (0.55, ya - 0.45, r - 0.02), (0.85, ya + 0.45, r + 0.45))
    out['Fenders'] = [sculpt(mirrored(join(0.03, rear, hood)), 0.0085, green, 'root', 0.9)]

    dark, flank = paintwork('#4a4446', 0.08), (lambda p: 0.4 - np.abs(p[:, 0]))
    front = beyond(1, -1.15, -1)
    tone = wash('#8f979c', (lambda p: 0.55 * fade(p[:, 2], 1.45, 1.85), '#6d7880'), (lambda p: 0.35 * fade(noise(p / (0.4, 0.4, 0.2), 6), 0.45, 0.7), '#c9d2d4'))
    seat = flat_shape(smooth([(-0.72, 1.34), (-0.73, 1.52), (-0.7, 1.62), (-0.62, 1.62), (-0.6, 1.34)], 3), YZ)
    side_glass = wash(tone, (lambda p: 0.5 * fade(-seat(p), -0.006, 0.006), '#4d565c'))
    back_window = flat_shape(smooth(both_sides([(0.22, 1.6), (0.22, 1.76)]), 2), XZ)
    wheel_ = flat_line([(0.3 + 0.14 * math.cos(a), 1.4 + 0.05 * math.sin(a), 0.01) for a in np.linspace(0, math.pi, 9)], XZ)
    end_glass = wash(tone, (lambda p: 0.6 * fade(-back_window(p), -0.006, 0.006), '#cfdadd'), (lambda p: 0.6 * fade(-wheel_(p), -0.004, 0.004), '#4d565c'))
    pane = [(-1.13, 1.33), (-1.04, 1.58), (-0.95, 1.76), (-0.84, 1.815), (-0.62, 1.81), (-0.575, 1.75), (-0.57, 1.36), (-0.62, 1.325)]
    s = flat_shape(smooth(pane, 3), YZ)
    out['Windows'] = [sculpt(where(shell, s, flank, lift=(-0.03, 0.013)), 0.0065, dark, 'root', 0.7, 'rubber'), sculpt(where(shell, less(s, 0.026), flank, lift=(-0.008, 0.0165), k=0.004), 0.006, side_glass, 'root', 0.3, 'glaze', borders=lambda p: side_glass(p, None))]
    half_w = [(0.4, 1.345), (0.6, 1.36), (0.66, 1.42), (0.62, 1.62), (0.565, 1.79), (0.49, 1.845), (0.2, 1.865)]
    w = flat_shape(smooth(both_sides(half_w), 3), XZ)
    out['Windows'] += [sculpt(where(shell, w, front, lift=(-0.03, 0.012)), 0.0065, dark, 'root', 0.7, 'rubber'), sculpt(where(shell, less(w, 0.032), front, lift=(-0.008, 0.0155), k=0.004), 0.006, end_glass, 'root', 0.3, 'glaze', borders=lambda p: end_glass(p, None))]
    glass_y = lambda z, up=0.03: float(np.interp(z, (1.2, 1.33, 1.62, 1.86), (-1.6, -1.5, -1.38, -1.28))) - up
    out['Wipers'] = [sculpt(join(0.004, rope([(x, glass_y(1.33, 0.02), 1.32, 0.022), (x + 0.1, glass_y(1.4), 1.4, 0.017)], 0), rope([(x + 0.02, glass_y(1.36), 1.36, 0.014), (x + 0.2, glass_y(1.45), 1.45, 0.016), (x + 0.33, glass_y(1.465), 1.465, 0.011)], 4)), 0.005, cream, 'root', 0.7) for x in (-0.42, 0.08)]

    hit_y = lambda x, z: _front(shell, x, z)
    out['Lamps'] = [q for k in (1, -1) for q in lamp(shell, (k * 0.5, hit_y(0.5, 0.96) - 0.005, 0.96), OLD_CREAM, None, 0.128)]
    out['Badge'] = [sculpt(egg((0, hit_y(0, 1.05), 1.05), (0.052, 0.03, 0.052)), 0.005, cream, 'root', 0.7)]
    ahead = beyond(1, -1.2, -1)
    grill_ = flat_shape(smooth(both_sides([(0.3, 0.665), (0.355, 0.72), (0.33, 0.83), (0.27, 0.885)]), 3), XZ)
    out['Grille'] = [sculpt(where(shell, grill_, ahead, lift=(-0.01, 0.006)), 0.006, wash('#5a4a44'), 'root', 0.4), sculpt(where(shell, edge_of(grill_, 0.018), ahead, lift=(-0.01, 0.032), k=0.012), 0.0055, cream, 'root', 0.7),
                     sculpt(where(shell, grill_, lambda p: np.minimum(np.min([np.abs(p[:, 2] - z) for z in (0.73, 0.78, 0.83)], 0) - 0.0105, np.min([np.abs(p[:, 0] - x) for x in (-0.18, 0, 0.18)], 0) - 0.0095), ahead, lift=(0.0, 0.022), k=0.008), 0.005, cream, 'root', 0.5)]
    bar = rope([(-0.8, -1.3, 0.575, 0.085), (-0.76, -1.56, 0.575, 0.085), (-0.55, -1.69, 0.575, 0.085), (0.0, -1.73, 0.575, 0.085), (0.55, -1.69, 0.575, 0.085), (0.76, -1.56, 0.575, 0.085), (0.8, -1.3, 0.575, 0.085)], 5, 0.62, (0, 0, 1))
    out['Bumper'] = [sculpt(bar, 0.0085, paintwork(wash(OLD_CREAM, (lambda p: 0.5 * fade(noise(p / (0.05, 0.05, 0.02), 7), 0.8, 0.9), '#b58a5c')), 0.1), 'root', 0.9)]
    m = join(0.012, egg((0.94, -1.42, 1.52), (0.085, 0.04, 0.095), 2.3, rot=soft.spin(0, 0, 0.15)), rope([(0.72, -1.4, 1.24, 0.03), (0.77, -1.41, 1.27, 0.02), (0.88, -1.41, 1.36, 0.017), (0.935, -1.41, 1.45, 0.017)], 4))
    silver_ = wash(OLD_CREAM, (lambda p: fade(p[:, 1], -1.392, -1.388) * fade(-np.hypot(p[:, 0] - 0.94, (p[:, 2] - 1.52) * 0.9), -0.072, -0.066), '#b5c3c8'))
    out['Mirrors'] = [sculpt(mirrored(m), 0.0055, lambda p, n: silver_(np.column_stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]]), n), 'root', 0.8)]
    out['Handles'] = [sculpt(mirrored(rope([(0.778, -0.71, 1.14, 0.024), (0.778, -0.58, 1.14, 0.024)], 0)), 0.005, cream, 'root', 0.7)]

    def cap(y, z, x):
        ring = turned(y, z, smooth([(-0.09, 0.0), (-0.09, 0.2), (-0.01, 0.212), (0.004, 0.2), (-0.012, 0.165), (-0.016, 0.115), (0.0, 0.1), (0.026, 0.085), (0.034, 0.05), (0.036, 0.0)], 3), x)
        return [(ring, 0.0055, paintwork(wash(OLD_CREAM, (lambda p: 0.45 * bump(np.hypot(p[:, 1] - y, p[:, 2] - z), 0.115, 0.012), '#a58c6c')), 0.08), 0.7, 'cloth')]
    out['Wheels'] = wheels((-ya, ya), r, 0.21, 0.7, ('front', 'rear'), cap)
    return sized(out, c.k)


def _front(form, x, z):
    """Where a body begins at (x, z), looked at from the front."""
    ys = np.linspace(form.lo[1] - 0.02, form.lo[1] + 0.9, 900)
    d = form(np.column_stack([np.full(900, x), ys, np.full(900, z)]))
    return float(ys[np.argmax(d < 0)])


AXLES = lambda y, r: {'front': ('root', (0, -y, r), (0, -y, r + 0.1)), 'rear': ('root', (0, y, r), (0, y, r + 0.1))}
MODELS = {
    'police-car': thing('vehicles', 'police-car', TITLES['police-car'], police_car, bones=AXLES(0.98, 0.31), clips=[('drive', 30, ROLL)]),
    'stall-9': thing('stalls', 'stall-9', TITLES['stall-9'], truck, bones=AXLES(0.95, 0.335), clips=[('drive', 30, ROLL)]),
}
things.MOULDS.update(MODELS)
things.SIZE.update(stalls=2.0, vehicles=2.0)
things.MORE.update({'police-car': police_body, 'stall-9': truck_body})


def build(name):
    things.build(name.replace('-ver02', ''))


if __name__ == '__main__':
    for name in sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else MODELS:
        build(name)
