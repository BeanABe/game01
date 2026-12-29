# Author: Vu Le Minh
"""Everything the family and the teachers hold, finely made ("ver02"). Runs inside Blender:
blender --background --python art3d/scripts/weapons_ver02.py -- [name ...]

Grip at the origin, pointing to -Y, up is +Z, exactly like the first ones. The plain toys are sculpted new after
the drawings; the upgrades take their build from the first models (melt.py) and get new grips, panel lines,
wrapped tape, grained wood and water in their tanks.
"""
import math
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import bpy
import numpy as np

import kit
import melt
import soft
import upgrades_weapons
import weapons
import weapons_school
from melt import Clay, Creature, both_of, crumbs, frame, hue_gap, laid, noise, remembering, rough, warmer
from soft import Figure, Form, Skin, cut, egg, fade, flat_line, flat_shape, ink, join, keep, length, loft, rope, sculpt, skin_of, swell

Clay.cells = 900  # toys are small, but one looks at them from close by
FINE = 0.00125
MOULDS = {**weapons.MODELS, **weapons_school.MODELS, **upgrades_weapons.MODELS}
TAU = 2 * math.pi


# ---- shapes along a barrel ------------------------------------------------------------------------------------

def along(rows, p=2.6, k=0.006, steps=6):
    """A body from slices (y, centre z, half width, half height)."""
    f = loft([(y, 0, z, a, b) for y, z, a, b in sorted(rows)], p, k, steps)
    turn = lambda v: v[[0, 2, 1]]
    return Form(lambda at: f(at[:, (0, 2, 1)]), turn(f.lo), turn(f.hi))


def pipe(y0, y1, z, r, r1=None, x=0.0, k=0.003):
    """A straight round piece with flat ends."""
    a, b = min(y0, y1), max(y0, y1)
    ra, rb = (r, r1 or r) if y0 < y1 else (r1 or r, r)
    c = np.array((x, z))

    def fn(p):
        t = np.clip((p[:, 1] - a) / (b - a), 0, 1)
        d = np.sqrt(((p[:, (0, 2)] - c) ** 2).sum(1)) - (ra + (rb - ra) * t)
        return soft.smax(d, np.maximum(a - p[:, 1], p[:, 1] - b), k)
    r = max(ra, rb)
    return Form(fn, (x - r, a, z - r), (x + r, b, z + r))


def capsule(a, b, r, axes=(1, 2)):
    """A stadium drawn on the side wall."""
    line = flat_line([a, b], axes, 0)
    return lambda p: line(p) - r


def engrave(form, *lines, deep=0.0016, wide=0.0015, axes=(1, 2), steps=5):
    """Thin lines pressed in from the side (or from above with axes=(0, 1))."""
    made = [flat_line(l, axes, steps) for l in lines]
    near = lambda p: np.min([m(p) for m in made], 0)
    return _pressed(form, near, deep, wide)


def _pressed(form, near, deep, wide):
    out = swell(form, lambda p: -deep * np.exp(-(near(p) / wide) ** 2), 0.004)
    out.pressed = [*getattr(form, 'pressed', []), near]
    return out


def line_off(form, more=1.0):
    """The drawn line of a body, but none along what is pressed into it, where it would fray."""
    spots = getattr(form, 'pressed', [])
    return lambda p: more * np.prod([fade(np.abs(f(p)), 0.0045, 0.009) for f in spots], 0) if spots else np.full(len(p), more)


def framed(form, outline, deep=0.0016, wide=0.0016):
    """A groove around something that sits on the side."""
    return _pressed(form, outline, deep, wide)


def badge(form, outline, low=-0.002, high=0.003, k=0.0016):
    """A flat thing on both sides of a body, in the shape of `outline`."""
    return keep(k, skin_of(form, low, high), outline)


def angle(p, z=0.0):
    return np.arctan2(p[:, 2] - z, p[:, 0])


def around(p, z=0.0):
    return np.hypot(p[:, 0], p[:, 2] - z)


# ---- paint and grain --------------------------------------------------------------------------------------------

def glossy(p, n, c, much=0.6):
    """Long lights on polished things, as in the drawings: a stripe on either side with a small gap."""
    side = np.abs(n[:, 0])
    s = side * 0.46 + n[:, 2] * 0.888
    gap = 1 - fade(np.abs(((p[:, 1] + 0.02) / 0.105) % 1 - 0.5), 0.40, 0.42) * (1 - fade(np.abs(((p[:, 1] + 0.02) / 0.105) % 1 - 0.5), 0.455, 0.475))
    s = fade(s, 0.955, 0.992) * gap * much
    c = c * (0.93 + 0.1 * fade(n[:, 2], -0.8, 0.7))[:, None]
    return c + (1 - c) * (s * np.array((1.0, 0.97, 0.9))[:, None]).T


def paint(code, *more, much=0.6, blot=0.05):
    """One colour of plastic; `more` are functions (points, directions, colours) that come before the lights."""
    def fn(p, n):
        c = np.broadcast_to(ink(code), (len(p), 3)).copy()
        for f in more:
            c = f(p, n, c)
        c = warmer(c, blot * (noise(p / 0.05, 3) * 2 - 1) + 0.05 * n[:, 2])
        return glossy(p, n, c, much) if much else c
    return fn


def tinted(share, code):
    return lambda p, n, c: laid(c, code, share(p))


def year_rings(flow=(0, 1, 0), wide=0.013, long=0.3, seed=0, thin=0.17):
    """1 on the lines of the wood."""
    u, v, w = frame(flow)

    def fn(p):
        q = np.stack([p @ u / wide / 2.4, p @ v / wide / 2.4, p @ w / long], 1)
        m = noise(q, seed) * 5 + 0.12 * noise(p / 0.012, seed + 2)
        return 1 - fade(np.abs((m % 1) - 0.5), 0.02, thin)
    return fn


def wooden(flow=(0, 1, 0), dark='#9a5f2c', deep=0.0005, seed=0, wide=0.013, long=0.3, much=0.35, share=0.55, look='rubber', **more):
    """Settings of varnished wood."""
    lines = year_rings(flow, wide, long, seed)

    def tint(p, n, c):
        c = warmer(c, 0.3 * (noise(np.stack([p @ a / b for a, b in zip(frame(flow), (0.03, 0.03, 0.3))], 1), seed + 8) - 0.5))
        c = laid(c, dark, share * lines(p))
        return glossy(p, n, c, much)
    return dict(look=look, by=lambda p: -deep * lines(p), tint=tint, tone=0.6, edge=0.2, **more)


def brushed(flow=(0, 1, 0), much=0.55, **more):
    """Settings of steel and gold."""
    def tint(p, n, c):
        q = np.stack([p @ a / b for a, b in zip(frame(flow), (0.004, 0.004, 0.09))], 1)
        c = warmer(c, 0.12 * (noise(q, 4) - 0.5))
        band = 0.5 + 0.5 * n[:, 2]  # the sky above, a dark horizon, light from the ground
        c = c * (0.8 + 0.34 * fade(band, 0.45, 0.85) + 0.12 * (1 - fade(band, 0.05, 0.4)))[:, None]
        return glossy(p, n, c, much)
    return {**dict(look='metal', tint=tint, tone=0.3, edge=0.45, folds=0.8), **more}


def plastic(much=0.6, **more):
    return {**dict(look='glaze', tint=lambda p, n, c: glossy(p, n, c, much), tone=0.45, edge=0.22, k=0.006), **more}


def shining(more_light='#ffffff', **more):
    """Settings of things that glow."""
    def tint(p, n, c):
        return laid(c, more_light, 0.45 * fade(n[:, 2] * 0.6 - n[:, 1] * 0.7, 0.35, 0.95))
    return {**dict(look='glow', tint=tint, tone=0.2, folds=0.3, shade=0.35), **more}


def water(top='#d3f3fd', deep='#4fb4ec', level=0.58, seed=0):
    """Settings of a clear tank that is partly full: the water line, light from below and bubbles."""
    def of(clays):
        lo, hi = np.min([c.lo for c in clays], 0), np.max([c.hi for c in clays], 0)
        return water_in(lo, hi, top, deep, level, seed)
    of.needs_clays = True
    return dict(look='jelly', tint=of, tone=0.0, folds=0.5, k=0.004)


def water_in(lo, hi, top='#d3f3fd', deep='#4fb4ec', level=0.58, seed=0):
    zw, tall = lo[2] + (hi[2] - lo[2]) * level, hi[2] - lo[2]
    rnd = np.random.default_rng(seed + 3)
    drops = [(rnd.uniform(lo[1], hi[1]), rnd.uniform(lo[2] + 0.1 * tall, zw - 0.12 * tall), rnd.uniform(0.0022, 0.0055)) for _ in range(11)]

    def tint(p, n, c):
        c = np.broadcast_to(ink(top), (len(p), 3)).copy()
        z = p[:, 2] - zw + 0.0018 * np.sin(p[:, 1] * 70)
        t = np.clip(-z / max(zw - lo[2], 1e-6), 0, 1)
        wet = ink('#8fdcfa') * (1 - t)[:, None] + ink(deep) * t[:, None]
        c = np.where((z < 0)[:, None], wet, c)
        c = laid(c, '#ffffff', 0.85 * (1 - fade(np.abs(z), 0.0008, 0.0022)))
        c = laid(c, '#3b9bd8', 0.35 * (1 - fade(np.abs(z + 0.004), 0.0005, 0.0025)))
        for y, h, r in drops:
            d = np.hypot(p[:, 1] - y, p[:, 2] - h) - r
            c = laid(c, '#e8fbff', 0.75 * (1 - fade(np.abs(d), 0.0004, 0.0013)))
            c = laid(c, '#ffffff', 0.9 * (1 - fade(np.hypot(p[:, 1] - y - r * 0.35, p[:, 2] - h - r * 0.35), r * 0.12, r * 0.4)))
        return glossy(p, n, c, 0.9)
    return tint


def swirl(seed=0):
    """Glass marbles with a ribbon of a paler colour inside."""
    def tint(p, n, c):
        m = noise(p / 0.016, seed) * 3 + (p @ np.array((40.0, 60.0, 80.0)))
        c = laid(c, '#ffffff', 0.4 * (1 - fade(np.abs((m % 1) - 0.5), 0.05, 0.2)))
        up = n @ (np.array((0.0, -0.5, 0.86)))
        side = n @ (np.array((0.5, -0.3, 0.8)) / 0.99) if (n[:, 0] > 0).mean() > 0.4 else up
        return laid(c, '#ffffff', 0.85 * fade(np.maximum(up, side), 0.955, 0.985))
    return dict(look='glaze', tint=tint, tone=0.2, folds=0.5, h=0.0011)


# ---- things many toys share ---------------------------------------------------------------------------------------

def sideways(p):
    """How far down the grip a point is, and how far before or behind its middle."""
    t = np.clip((0.06 - p[:, 2]) / 0.12, 0, 1)
    return t, p[:, 1] - (-0.002 + 0.026 * t ** 1.3)


GRIP_PANEL = [(-0.0135, 0.034), (0.013, 0.036), (0.0225, 0.01), (0.029, -0.022), (0.034, -0.046), (0.0075, -0.049), (0.0, -0.022), (-0.008, 0.006)]


def grip_form():
    """A handle with room for three fingers, and its guard."""
    stick = rope([(0, 0.0, 0.082, 0.034), (0, 0.003, 0.05, 0.0305), (0, 0.0085, 0.015, 0.0275), (0, 0.015, -0.02, 0.029), (0, 0.0215, -0.047, 0.0325), (0, 0.0235, -0.062, 0.034)], 6, 0.74, (0, 1, 0))
    front = lambda p: 0.0016 * np.cos((p[:, 2] - 0.012) * TAU / 0.026) * fade(-sideways(p)[1], 0.008, 0.024) * fade(p[:, 2], -0.045, -0.03) * fade(-p[:, 2], -0.03, -0.018)
    stick = keep(0.006, swell(stick, front), lambda p: -0.0645 - p[:, 2])
    return join(0.009, stick, guard_form())


def guard_form():
    guard = rope([(0, -0.012, 0.0015, 0.0062), (0, -0.034, -0.0035, 0.0056), (0, -0.058, 0.002, 0.0056), (0, -0.0735, 0.0205, 0.0056), (0, -0.077, 0.045, 0.0062), (0, -0.078, 0.066, 0.0075)], 6, 1.0)
    return Form(lambda p: guard(p * np.array((0.72, 1, 1))), guard.lo - (0.003, 0, 0), guard.hi + (0.003, 0, 0))


def grip_panel(form):
    """The soft plate on both sides of the handle: grooves and a screw."""
    out = flat_shape(soft.curve(GRIP_PANEL, 4, True)[:-1], (1, 2))
    ribs = lambda p: 0.0009 * np.sin((p[:, 2] + 0.5 * p[:, 1]) * TAU / 0.0088) * (1 - fade(out(p), -0.006, -0.0035)) * (1 - fade(-p[:, 2], -0.02, -0.012))
    return out, keep(0.0016, swell(skin_of(form, -0.003, 0.0028), ribs), out)


def screws(form, *places, r=0.0052, color='#c3cbd6', high=0.0016):
    """Little steel screws on both sides: (y, z)."""
    made = []
    for i, (y, z) in enumerate(places):
        a = 0.6 + i
        head = badge(form, lambda p, y=y, z=z: np.hypot(p[:, 1] - y, p[:, 2] - z) - r, -0.002, high, 0.0012)
        made.append(engrave(head, [(y - r * math.cos(a), z - r * math.sin(a)), (y + r * math.cos(a), z + r * math.sin(a))], deep=0.0016, wide=0.0009, steps=0))
    return sculpt(join(0, *made), 0.0009, paint(color, much=0.3), 'root', 0.25, 'metal', share=0.4)


def trigger(color):
    f = rope([(0, -0.031, 0.062, 0.008), (0, -0.0385, 0.045, 0.0072), (0, -0.0415, 0.03, 0.0064), (0, -0.0475, 0.0175, 0.0052)], 6)
    f = swell(f, lambda p: -0.0014 * np.exp(-(p[:, 0] / 0.0028) ** 2) * fade(-p[:, 1], 0.036, 0.042), 0.002)
    return sculpt(f, 0.001, paint(color), 'root', 0.7, 'glaze')


def grip(body, panel, melted=None, pull=None):
    """Handle, plates, screws and trigger. `melted` is a body the handle flows into; then the skins include it."""
    form = grip_form()
    whole = join(0.012, melted, form) if melted else form
    whole.pressed = getattr(melted, 'pressed', [])
    out, plate = grip_panel(form)
    whole = framed(whole, out)
    return [sculpt(whole, FINE, paint(body), 'root', line_off(whole), 'glaze', share=0.3), sculpt(plate, 0.001, paint(panel, much=0.35), 'root', 0.0, 'rubber', share=0.4),
            screws(form, (0.0185, -0.0555)), trigger(pull or panel)]


def wrapped(y0, y1, r, step=0.02, r1=None, z=0.0, flat=1.0, over=0.0016, slant=0.35, cross=False):
    """Tape wound around a handle: every turn lies over the last one. flat < 1 makes it narrow along x."""
    base = pipe(y0, y1, z, r + over * 0.5, (r1 or r) + over * 0.5, k=0.0035)
    if flat != 1.0:
        round_ = base
        base = Form(lambda p: round_(p * np.array((1 / flat, 1, 1))) * (flat + (1 - flat) * 0.4), round_.lo * (flat, 1, 1), round_.hi * (flat, 1, 1))

    def turn(p):
        a = angle(p, z) / TAU
        t = (p[:, 1] / step + a + slant * 0.25 * np.sin(TAU * a)) % 1
        d = over * (t - 0.5) - over * 0.9 * np.exp(-(np.minimum(t, 1 - t) / 0.055) ** 2)
        if cross:  # a second band the other way round, now and then on top
            t2 = (p[:, 1] / (step * 1.9) - a) % 1
            d = np.maximum(d, over * 1.3 * (1 - fade(np.abs(t2 - 0.5), 0.17, 0.2)) - over * 0.4)
        return d
    return swell(base, turn, 0.004), turn


def tape(y0, y1, r, color, step=0.02, line='#33405e', **more):
    """Skin of wound tape, darker in its seams."""
    look = more.pop('look', 'rubber')
    form, turn = wrapped(y0, y1, r, step, **more)
    over = more.get('over', 0.0016)

    def seams(p, n, c):
        c = laid(c, line, 0.5 * (1 - fade(turn(p) / over, -1.0, -0.35)))
        weave = 0.5 + 0.5 * np.sin(p[:, 1] * 2300) * np.sin(angle(p) * 60)
        return warmer(c, 0.12 * (weave - 0.5) + 0.25 * np.clip(turn(p) / over, -0.5, 0.5))
    return sculpt(form, 0.0011, paint(color, seams, much=0.25), 'root', 0.9, look, share=0.36)


def leaf(root, way, long, wide, normal, bend=0.3, code=('#62bb4c', '#b4e08a', '#37852f'), thick=0.0032, stalk=0.34, seed=0):
    """A lobed leaf with veins, standing on a stalk. It is drawn flat and then bent along its way."""
    root, way, normal = (np.array(v, float) for v in (root, way, normal))
    way /= np.linalg.norm(way)
    normal -= way * (normal @ way)
    normal /= np.linalg.norm(normal)
    side, rnd = np.cross(way, normal), np.random.default_rng(seed)
    blade = 1 - stalk
    rounds = [(stalk + blade * 0.84, 0.0, blade * 0.17 * long)] + [(stalk + blade * s, far * wide * k * rnd.uniform(0.92, 1.08), r * wide) for s, far, r in ((0.13, 0.2, 0.15), (0.38, 0.35, 0.2), (0.67, 0.31, 0.2)) for k in (1, -1)]
    core = flat_line([(long * stalk, 0, 0.1 * wide), (long * (stalk + 0.42 * blade), 0, 0.24 * wide), (long * (stalk + 0.8 * blade), 0, 0.16 * wide)], (0, 1), 4)
    mid = flat_line([(0, 0), (long * 0.95, 0)], (0, 1), 0)
    side_veins = [flat_line([(long * (s - 0.13 * blade), 0), (long * s, u * 0.62), (long * (s + 0.05 * blade), u * 1.15)], (0, 1), 4) for s, u, _ in rounds[1:]]

    def flat(p):
        q = p - root
        a, u = q @ way, q @ side
        h = q @ normal - bend * a * np.abs(a) / long - 0.22 * np.sqrt(u * u + 0.0002) - 0.0035 * np.sin(a * 95 + np.sign(u)) * fade(np.abs(u), 0.006, 0.03)
        return np.stack([a, u, h], 1)

    def veins(q):
        return np.minimum(mid(q) - 0.0016 * (1 - q[:, 0] / long), np.min([v(q) for v in side_veins], 0))

    def fn(p):
        q = flat(p)
        d = core(q)
        for s, u, r in rounds:
            d = soft.smin(d, np.hypot(q[:, 0] - s * long, q[:, 1] - u) - r, 0.007)
        t = thick * (0.45 + 0.55 * fade(-d, 0, 0.012)) + 0.0013 * np.exp(-(np.maximum(veins(q), 0) / 0.0016) ** 2)
        plate = soft.smax(d, np.abs(q[:, 2]) - t, 0.003)
        r = 0.0062 - 0.004 * np.clip(q[:, 0] / long, 0, 1)
        stem = np.sqrt((q[:, 1] * 0.8) ** 2 + (q[:, 2] + 0.0015) ** 2) - r
        return soft.smin(plate, np.maximum(stem, np.maximum(-q[:, 0], q[:, 0] - 0.93 * long)), 0.004) * 0.85
    ends = np.array([root + way * long * a + side * wide * 0.62 * u + normal * (bend * long * a * a + 0.25 * wide * abs(u)) for a in (0, 0.5, 1) for u in (-1, 0, 1)])

    def color(p, n):
        q = flat(p)
        s = q[:, 0] / long
        c = np.broadcast_to(ink(code[0]), (len(p), 3)).copy()
        c = laid(c, code[2], 0.6 * (1 - fade(s, stalk, stalk + 0.4)))
        c = laid(warmer(c, 0.22 * (noise(p / 0.018, 7) - 0.5)), code[1], 0.3 * fade(s, 0.65, 1.0))
        c = laid(c, code[1], 0.85 * (1 - fade(veins(q), 0.0003, 0.002)))
        return laid(c, '#c4e79a', 1 - fade(s, stalk * 0.75, stalk * 1.15))
    return sculpt(Form(fn, ends.min(0) - 0.012, ends.max(0) + 0.012), 0.0013, color, 'root', 0.9, 'rubber', share=0.36, folds=0.6)


def greens(n, top, long, wide, spread=0.75, seed=0, **how):
    """A bunch of radish leaves around +Y."""
    rnd, out = np.random.default_rng(seed), []
    for i in range(n):
        a = TAU * i / n + 0.3 + rnd.uniform(-0.15, 0.15)
        lean = spread * (0.75 + 0.5 * (i % 2)) if n > 3 else spread
        c, s = math.cos(a), math.sin(a)
        l = long * rnd.uniform(0.85, 1.1)
        out.append(leaf((0.008 * c, top, 0.008 * s), (lean * c, 1, lean * s), l, wide * rnd.uniform(0.9, 1.1), (c, -lean, s), seed=seed + i, **how))
    neck = rope([(0, top - 0.02, 0, 0.022), (0, top + 0.012, 0, 0.014)], 0)
    return out + [sculpt(neck, 0.0015, paint('#8fce6a', much=0.2), 'root', 0.8, 'rubber')]


def calyx(at, r, n=6, code='#4ea843', stem=0.038, seed=0, drop=0.35, tilt=(0.3, 0.12)):
    """The green star on a tomato with its bent stem; `drop` is how far the tips hang over the round."""
    at, rnd = np.array(at, float), np.random.default_rng(seed)
    arms, mids = [], []
    for i in range(n):
        a = TAU * i / n + rnd.uniform(-0.12, 0.12)
        c, s, l = math.cos(a), math.sin(a), r * rnd.uniform(0.92, 1.12)
        curl = rnd.uniform(0.0, 0.14) * r
        pts = [(0.05, 0.004, 0.1), (0.35, 0.008, 0.19), (0.68, -drop * 0.42 * r + 0.006, 0.145), (1.0, -drop * r + curl, 0.012)]
        line = [(*(at + (l * t * c, l * t * s, z)), w * r) for t, z, w in pts]
        arms.append(rope(line, 6, 0.3, (-s, c, 0)))
        mids.append(rope([(x, y, z + 0.0035, 0.0006) for x, y, z, _ in line], 5))
    x, y = tilt
    stalk = rope([(*at, 0.011), (*(at + (x * stem * 0.3, y * stem * 0.3, stem * 0.45)), 0.0066), (*(at + (x * stem, y * stem, stem)), 0.0072), (*(at + (x * stem * 1.5, y * stem * 1.5, stem * 1.16)), 0.0082)], 6)
    ribs = lambda p: 0.0011 * np.cos(5 * np.arctan2(p[:, 1] - at[1] - y * (p[:, 2] - at[2]), p[:, 0] - at[0] - x * (p[:, 2] - at[2])))
    vein = join(0, *mids)
    star = swell(join(0.006, *arms), lambda p: -0.0013 * np.exp(-(np.maximum(vein(p), 0) / 0.0016) ** 2), 0.003)
    whole = join(0.007, star, swell(stalk, lambda p: ribs(p) * fade(p[:, 2] - at[2], 0.012, 0.02), 0.002))

    def color(p, n_):
        far = np.hypot(p[:, 0] - at[0], p[:, 1] - at[1]) / r
        c = np.broadcast_to(ink(code), (len(p), 3)).copy()
        c = warmer(c, 0.45 * (1 - far) * 0.5 + 0.35 * (noise(p / 0.014, 6) - 0.5))
        c = laid(c, '#b9de7f', 0.75 * fade(p[:, 2] - at[2], stem * 1.12, stem * 1.26))
        return c
    return sculpt(whole, 0.0012, color, 'root', 0.9, 'cloth', share=0.36)


# ---- casting the first models ------------------------------------------------------------------------------------------

LIGHTS = ('#d9f8ff', '#fffbd6', '#ffe9a8', '#ffe0e8')  # small pale balls on glowing ones; those get painted lights
MUZZLES = ('#7d4014', '#5f1d10', '#7a2226', '#5c171b', '#4a1216', '#23272f', '#3b5d7a')


def _marked(kind, colors):
    part = kit.blob((0, 0, 0), (0.001,) * 3, '#ffffff', seg=4, rows=3)
    part.kind, part.said = kind, colors
    return part


class Toy(Creature):
    """The mould of a toy. Its grip, trigger and painted lights are left out: they are made new."""

    def __init__(self, name, rules=(), skip=None, detail=2.0, apart=0.1):
        r = MOULDS[name].recipe
        self.recipe = {**r, 'size': 1.0, 'glass': False}
        self.rules, self.levels, self.bones, self.clips, self.hip = [*rules, *USUAL], 1, {}, [], None
        self.lumps, self.flat, self.bare, self.guard, self.panel = [], [], {}, None, None
        usual, kit.DETAIL = kit.DETAIL, detail
        fake = {'handle': lambda color, z=0.06: _marked('grip', (color,)), 'trigger': lambda a, b: [_marked('trigger', (a, b))], 'shine': lambda *a, **k: _marked('shine', ()), 'grooves': lambda *a, **k: []}
        kept = [(m, k, getattr(m, k)) for m in (weapons, upgrades_weapons, weapons_school) for k in fake if hasattr(m, k)]
        for m, k, _ in kept:
            setattr(m, k, fake[k])
        try:
            with remembering():
                pieces = {k: f() for k, f in r['pieces'].items()}
        finally:
            kit.DETAIL = usual
            for m, k, f in kept:
                setattr(m, k, f)
        solid, self.parts, self.drills = [], [], []
        for piece, parts in pieces.items():
            for i, part in enumerate(parts):
                kind = getattr(part, 'kind', None)
                if kind:
                    if kind == 'grip':
                        self.panel = part.said[0]
                    elif kind == 'trigger':
                        self.guard, self.pull = part.said
                    continue
                melt.weld(part)
                clay = Clay(part, piece)
                clay.names, clay.shares = ['root'], np.ones((len(clay.verts), 1))  # toys have no skeleton
                if any(hue_gap(clay.mean, ink(c)) < 0.02 for c in MUZZLES):  # a dark ball stood for the hole
                    mid = (clay.lo + clay.hi) / 2
                    self.drills.append((mid[0], float(clay.hi[1]), mid[2], 0.48 * (clay.hi - clay.lo)[0], '#%02x%02x%02x' % tuple(int(255 * v ** (1 / 2.2)) for v in clay.mean)))
                    continue
                if skip and skip(clay) or name != 'laser-lamp-2' and part.outline == 0 and any(hue_gap(clay.mean, ink(c)) < 0.02 for c in LIGHTS):
                    continue
                self.parts.append(clay)
                if part.sticker or part.open or clay.thick < 0.0021 or part.outline < 0.2 and clay.thick < 0.004:
                    self.flat.append(clay)
                else:
                    solid.append(clay)
        groups = []
        for clay in solid:
            how = self.settings(clay)
            clay.fine = 0 if clay.thick > 0.008 else 1
            for g in groups:
                o = g[0]
                if o.piece == clay.piece and o.hard == clay.hard and o.fine == clay.fine and self.settings(o) is how and (hue_gap(o.mean, clay.mean) < apart or how and how.get('all')):
                    g.append(clay)
                    break
            else:
                groups.append([clay])
        self.groups = groups

    def settings(self, clay):
        """Like Creature.settings; the first word of a rule may also be a question about the part."""
        for test, colors, how in self.rules:
            if (test is None or test(clay)) and (colors is None or any(hue_gap(clay.mean, ink(c)) < 0.09 for c in colors)):
                return how
        return PLASTIC

    def body(self, code):
        """The largest surface of a colour, to put things on."""
        near = [l for l in self.lumps if min(hue_gap(c.mean, ink(code)) for c in l.clays) < 0.05]
        return max(near, key=lambda l: float(np.prod(l.form.hi - l.form.lo))).form

    def build(self):
        out = {}
        for g in self.groups:
            how = {k: v for k, v in self.settings(g[0]).items() if k != 'all'}
            if getattr(how.get('tint'), 'needs_clays', False):
                how['tint'] = how['tint'](g)
            thin = min(c.thick for c in g)
            how.setdefault('h', float(np.clip(thin / 5, 0.0009, 0.0015)))
            if g[0].hard:
                how['k'] = min(how.get('k', 0.002), 0.002)
            else:
                how.setdefault('k', 0.005)
            lump = melt.Lump(g, **how)
            lump.piece = g[0].piece
            self.lumps.append(lump)
            for x, y, z, r, code in self.drills:
                if ((lump.form.lo < (x, y + 0.004, z)) & (lump.form.hi > (x, y - 0.02, z))).all():
                    lump.form = cut(0.0015, lump.form, pipe(y + 0.018, y - 0.06, z, r, x=x))
                    lump.tint = _drilled(lump.tint, x, z, r, y, code)
            out.setdefault(lump.piece, []).append(lump.skin())
        for clay in self.flat:
            s = self.sheet(clay, 0 if clay.hard else 1, 'drawn', 0.4)
            out.setdefault(clay.piece, []).append(s)
        self.skins = out
        first = out.setdefault(next(iter(self.recipe['pieces'])), [])
        if self.panel:
            first += grip(self.guard, self.panel, pull=self.pull)
        elif self.guard:
            first += [sculpt(guard_form(), FINE, paint(self.guard), 'root', 0.9, 'glaze'), trigger(self.pull)]
        return out


PLASTIC = plastic()
STEELS, GOLDS, GLOWS = ('#8a9bb0', '#b9c7d6', '#5e6e82', '#454f5e', '#d3dce6', '#9aa7b5', '#c3cbd6'), ('#f2bb3f', '#c98a25', '#d9a93f', '#b98a2b'), ('#62dcff', '#7deef6', '#d9f8ff')
WOODS = ('#dba465', '#a9713d', '#dba263', '#b06b35')
USUAL = [(None, WOODS, wooden()), (None, GLOWS, shining()), (None, STEELS, brushed()), (None, GOLDS, brushed(much=0.7))]


def _drilled(tint, x, z, r, y, code):
    def fn(p, n, c):
        c = tint(p, n, c) if tint else c
        d = np.hypot(p[:, 0] - x, p[:, 2] - z)
        return laid(c, code, (1 - fade(d, r - 0.001, r + 0.0004)) * fade(p[:, 1] - y, -0.012, 0.002) * (1 - fade(p[:, 1] - y, 0.02, 0.025)))
    return fn


def toy(name, more=None, **how):
    """Cast; `more` makes further skins for the first piece out of the finished toy."""
    c = Toy(name, **how)
    out = c.build()
    if more:
        out[next(iter(c.recipe['pieces']))] += more(c)
    return out


# ---- the plain toys, sculpted after the drawings -----------------------------------------------------------------------------

def hole(form, y, z, r, deep=0.02, x=0.0):
    return cut(0.002, form, pipe(y + deep, y - 0.03, z, r, x=x))


def dark_hole(y, z, r, code, x=0.0):
    """Paint for the inside of a muzzle."""
    return tinted(lambda p: (1 - fade(np.hypot(p[:, 0] - x, p[:, 2] - z), r - 0.0012, r + 0.0004)) * (1 - fade(-p[:, 1], -y - 0.002, -y - 0.0005)), code)


def fore_grip(y0, y1, z, wide, high, color, n=4):
    """The ribbed piece under the barrel."""
    f = along([(y0, z + 0.003, wide * 0.93, high * 0.9), (y0 + 0.02, z, wide, high), (y1 - 0.02, z, wide, high), (y1, z + 0.002, wide * 0.9, high * 0.88)], 3.4, 0.009)
    ys = np.linspace(y0 + 0.02, y1 - 0.02, n)
    f = engrave(f, *[[(y + 0.003, z + high * 0.32), (y - 0.002, z - high * 1.1)] for y in ys], deep=0.0036, wide=0.0026, steps=0)
    return sculpt(f, FINE, paint(color), 'root', 0.9, 'glaze', share=0.3)


def blaster():
    BLUE, SKY, ORANGE = '#3f97e0', '#a9e2fa', '#f7892f'
    z = 0.09
    body = along([(-0.2, z + 0.002, 0.033, 0.035), (-0.17, z + 0.001, 0.0385, 0.041), (-0.1, z, 0.041, 0.0445), (-0.02, z - 0.001, 0.044, 0.048), (0.05, z - 0.002, 0.0435, 0.047), (0.1, z - 0.002, 0.037, 0.039)], 2.9, 0.014)
    step = lambda p: 0.0026 * fade(-p[:, 1] + 0.35 * (p[:, 2] - z), 0.052, 0.0545) * fade(-p[:, 1], 0.0, 0.01)
    body = swell(body, step, 0.004)
    pad = capsule((0.045, z + 0.001), (-0.022, z + 0.003), 0.0145)
    slot = capsule((-0.09, z + 0.016), (-0.165, z + 0.0175), 0.0052)
    body = framed(framed(body, pad), slot, 0.0012, 0.0012)
    body = engrave(body, *[[(y, z + 0.022), (y + 0.006, z), (y + 0.003, z - 0.016)] for y in (0.068, 0.0765, 0.085)], deep=0.0024, wide=0.0016)
    body = engrave(body, [(-0.075, z - 0.03), (-0.13, z - 0.027), (-0.19, z - 0.022)], [(0.09, z - 0.031), (0.03, z - 0.033), (-0.02, z - 0.034), (-0.052, z - 0.018)], deep=0.0013)
    out = grip(BLUE, ORANGE, body)
    out += [sculpt(badge(body, pad, -0.002, 0.0048, 0.003), FINE, paint(ORANGE), 'root', 0.0, 'glaze'), sculpt(badge(body, slot, -0.002, 0.0016), 0.001, paint('#c5ecfc', much=0.2), 'root', 0.3, 'glaze')]
    out.append(screws(body, (-0.068, z + 0.026), (-0.062, z - 0.024), (0.032, z - 0.026)))
    nose = join(0.0016, pipe(-0.19, -0.222, z, 0.0305), pipe(-0.2, -0.243, z, 0.0235), pipe(-0.236, -0.264, z, 0.0285, 0.0265))
    nose = swell(hole(nose, -0.264, z, 0.0135), lambda p: -0.0012 * np.exp(-((p[:, 1] + 0.206) / 0.0018) ** 2), 0.002)
    out.append(sculpt(nose, FINE, paint(ORANGE, dark_hole(-0.264, z, 0.0135, '#6b3110')), 'root', 0.9, 'glaze', share=0.35))
    sight = along([(-0.178, z + 0.045, 0.0085, 0.013), (-0.166, z + 0.05, 0.0085, 0.017), (-0.135, z + 0.043, 0.0095, 0.012)], 3.5, 0.004)
    out += [sculpt(sight, FINE, paint(ORANGE), 'root', 0.8, 'glaze'), fore_grip(-0.183, -0.092, z - 0.047, 0.0275, 0.0215, ORANGE)]
    # the tank with its strap, and the hose that brings the water down
    tz = z + 0.102
    tank = rope([(0, 0.062, tz, 0.051), (0, -0.085, tz, 0.051)], 0)
    out.append(sculpt(tank, 0.0015, lambda p, n: water_in(np.array((-0.05, -0.13, tz - 0.051)), np.array((0.05, 0.11, tz + 0.051)), level=0.62)(p, n, None), 'root', 1.0, 'jelly', folds=0.6))
    strap = join(0.006, keep(0.002, skin_of(tank, -0.001, 0.0062), lambda p: np.abs(p[:, 1] + 0.006 - 0.12 * (p[:, 2] - tz)) - 0.0125), along([(-0.026, z + 0.053, 0.019, 0.0145), (0.002, z + 0.053, 0.019, 0.0145)], 4, 0.004))
    strap = engrave(strap, *[[(-0.006 + d - 0.0066, tz - 0.055), (-0.006 + d + 0.0066, tz + 0.055)] for d in (0.0085, -0.0085)], deep=0.0009, wide=0.0009, steps=0)
    out.append(sculpt(strap, FINE, paint(ORANGE), 'root', 0.9, 'glaze', share=0.34))
    for y, h, r in ((0.103, tz, 0.0265), (0.093, z - 0.002, 0.027)):
        cap = join(0.002, pipe(y, y + 0.022, h, r, r * 0.95), pipe(y + 0.01, y + 0.029, h, r * 0.68))
        cap = swell(cap, lambda p, h=h, y=y: 0.0011 * np.cos(angle(p, h) * 14) * (1 - fade(p[:, 1], y + 0.019, y + 0.022)) * fade(around(p, h), 0.012, 0.02), 0.002)
        out.append(sculpt(cap, FINE, paint(ORANGE), 'root', 0.9, 'glaze', share=0.34))
    hose = rope([(0, 0.122, tz, 0.0112), (0, 0.16, tz - 0.004, 0.0112), (0, 0.182, tz - 0.035, 0.0112), (0, 0.18, z + 0.034, 0.0112), (0, 0.155, z + 0.003, 0.0112), (0, 0.112, z - 0.002, 0.0112)], 8)
    out.append(sculpt(hose, FINE, paint('#8fd6f7', lambda p, n, c: laid(c, '#e9fbff', 0.6 * fade(n[:, 2] - 0.4 * np.abs(n[:, 0]), 0.7, 0.9))), 'root', 0.9, 'jelly'))
    return {'Blaster': out}


def marble():
    YELLOW, RED, DEEP = '#ffcb38', '#ec4b4b', '#6e1a20'
    z = 0.092
    rear = along([(0.09, z - 0.001, 0.042, 0.043), (0.06, z, 0.0495, 0.05), (-0.01, z + 0.002, 0.052, 0.053), (-0.056, z + 0.002, 0.049, 0.05)], 2.5, 0.013)
    front = along([(-0.05, z + 0.001, 0.0405, 0.043), (-0.12, z + 0.001, 0.0385, 0.0405), (-0.188, z, 0.036, 0.038)], 2.7, 0.006)
    seam = pipe(-0.05, -0.064, z + 0.002, 0.0475, k=0.004)
    window = capsule((0.034, z + 0.004), (-0.026, z + 0.007), 0.0195)
    slot = capsule((-0.088, z + 0.008), (-0.158, z + 0.0075), 0.0072)
    rim = badge(rear, lambda p: np.abs(window(p) - 0.0035) - 0.0032, -0.003, 0.0034, 0.0024)
    body = join(0.003, cut(0.002, rear, keep(0, egg((0, 0, z), (0.09, 0.09, 0.09), 8), window, lambda p: 0.03 - np.abs(p[:, 0]))), front, seam, rim)
    body = engrave(framed(body, slot, 0.0014, 0.0014), [(-0.072, z - 0.026), (-0.13, z - 0.024), (-0.18, z - 0.021)], [(0.075, z + 0.03), (0.02, z + 0.034), (-0.044, z + 0.034)], deep=0.0011)
    out = grip(YELLOW, RED, body)
    out.append(sculpt(badge(front, slot, -0.002, 0.0026), 0.001, paint(RED), 'root', 0.0, 'glaze'))
    out.append(sculpt(keep(0.001, egg((0, 0, z), (0.034, 0.08, 0.04), 8), lambda p: window(p) - 0.001), 0.0014, paint('#4c93dd', much=0), 'root', 0, 'glaze'))
    for k in (1, -1):
        for y, h, c, s in ((0.031, z + 0.0035, '#f0524f', 1), (-0.022, z + 0.0065, '#5fc552', 2)):
            out.append(sculpt(egg((0.0415 * k, y, h), (0.0178,) * 3), 0.0011, lambda p, n, c=c, s=s: swirl(s)['tint'](p, n, np.broadcast_to(ink(c), (len(p), 3)).copy()), 'root', 0.5, 'glaze'))
    out.append(screws(rear, (0.066, z + 0.018), (0.062, z - 0.022), (-0.036, z - 0.028)))
    nose = join(0.0014, pipe(-0.184, -0.196, z, 0.04), pipe(-0.19, -0.236, z, 0.0345, 0.033), pipe(-0.226, -0.236, z, 0.0365))
    out.append(sculpt(hole(nose, -0.236, z, 0.0205), FINE, paint(RED, dark_hole(-0.236, z, 0.0205, DEEP)), 'root', 0.9, 'glaze', share=0.35))
    tail = swell(pipe(0.082, 0.116, z - 0.001, 0.0385, 0.034, k=0.007), lambda p: -0.0014 * np.exp(-((p[:, 1] - 0.099) / 0.0016) ** 2), 0.002)
    out.append(sculpt(tail, FINE, paint(RED), 'root', 0.9, 'glaze'))
    rail = along([(0.072, z + 0.048, 0.017, 0.012), (0.05, z + 0.053, 0.019, 0.0165), (-0.02, z + 0.054, 0.019, 0.0165), (-0.047, z + 0.05, 0.017, 0.013)], 3.2, 0.006)
    rail = engrave(rail, *[[(y, z + 0.09), (y, z + 0.03)] for y in (0.045, 0.036, -0.025)], deep=0.0016, wide=0.0013, steps=0)
    sight = keep(0.003, egg((0, -0.158, z + 0.05), (0.009, 0.034, 0.028), 6), lambda p: p[:, 2] - (z + 0.069) + 1.1 * np.maximum(0, p[:, 1] + 0.158), lambda p: -0.183 - p[:, 1] + 0.25 * (p[:, 2] - z - 0.04))
    out += [sculpt(rail, FINE, paint(RED), 'root', 0.9, 'glaze'), sculpt(sight, FINE, paint(RED), 'root', 0.8, 'glaze'), fore_grip(-0.166, -0.078, z - 0.0455, 0.0265, 0.0205, RED)]
    return {'Shooter': out}


def bubble():
    MINT, PINK, ROSE = '#86e0cd', '#f8a6c9', '#d1739f'
    z = 0.105
    body = along([(0.098, z - 0.006, 0.028, 0.03), (0.075, z - 0.003, 0.045, 0.047), (0.03, z, 0.059, 0.061), (-0.04, z + 0.001, 0.0645, 0.066), (-0.104, z, 0.0655, 0.067)], 2.15, 0.006)
    ring = lambda p: np.hypot(p[:, 1] + 0.004, p[:, 2] - z - 0.004) - 0.031
    arm = capsule((-0.036, z + 0.006), (-0.083, z + 0.008), 0.0052)
    trim = lambda p: soft.smin(ring(p), arm(p), 0.006)
    body = engrave(framed(body, trim), [(0.082, z - 0.026), (0.03, z - 0.041), (-0.1, z - 0.043)], deep=0.0012)
    out = grip(MINT, PINK, body)
    band_ = cut(0.003, badge(body, trim, -0.003, 0.005, 0.003), keep(0, egg((0, 0, z), (0.2,) * 3), lambda p: ring(p) + 0.0085))
    out.append(sculpt(band_, FINE, paint(PINK), 'root', 0.0, 'glaze'))
    for k in (1, -1):
        def lens(p, n, k=k):
            d = np.hypot(p[:, 1] + 0.004, p[:, 2] - z - 0.004) / 0.023
            c = ink('#a9dcfa') * (1 - d[:, None]) + ink('#6bb6ee') * d[:, None]
            c = laid(np.clip(c, 0, 1), '#ffffff', 0.9 * (1 - fade(np.hypot((p[:, 1] - 0.004) * 1.5, p[:, 2] - z - 0.013), 0.004, 0.0065)))
            return laid(c, '#ffffff', 0.7 * (1 - fade(np.hypot(p[:, 1] + 0.013, p[:, 2] - z + 0.006), 0.0018, 0.003)))
        out.append(sculpt(egg((0.056 * k, -0.004, z + 0.004), (0.015, 0.0235, 0.0235)), 0.001, lens, 'root', 0.5, 'jelly'))
    rings = [(-0.1, -0.142, 0.072, 0.07), (-0.138, -0.163, 0.0605, 0.059), (-0.158, -0.183, 0.0505, 0.049), (-0.176, -0.2, 0.0405, 0.0395)]
    nose = join(0.0012, *[pipe(a, b, z, r, r1, k=0.0065) for a, b, r, r1 in rings])
    nose = hole(nose, -0.2, z, 0.0305, 0.03)
    soap = lambda p: 0.5 + 0.5 * np.sin(p[:, 0] * 150 + 60 * p[:, 2] + 3 * noise(p / 0.012, 2))
    out.append(sculpt(nose, FINE, paint(PINK, tinted(lambda p: 0.35 * (np.floor((p[:, 1] + 0.3) / 0.0205) % 2) * (around(p, z) > 0.031), '#f07fb0'), dark_hole(-0.2, z, 0.0305, ROSE)), 'root', 0.9, 'glaze', share=0.35))
    film = lambda p, n: laid(laid(np.broadcast_to(ink('#c9b2f2'), (len(p), 3)).copy(), '#a8f0e6', soap(p)), '#ffffff', 0.9 * (1 - fade(np.hypot(p[:, 0] + 0.011, p[:, 2] - z - 0.012), 0.004, 0.006)))
    out.append(sculpt(egg((0, -0.186, z), (0.0312, 0.016, 0.0312)), 0.0011, film, 'root', 0, 'jelly'))
    for x, y, h, r in ((0, 0.105, z - 0.006, 0.0235), (0, 0.066, z + 0.052, 0.022)):
        out.append(sculpt(join(0.003, egg((x, y, h), (r,) * 3), pipe(y - 0.03, y - 0.004, h, r * 1.12) if h < z else egg((0, y - 0.004, h - 0.013), (r * 1.2, r * 1.2, 0.007))), FINE, paint(PINK), 'root', 0.9, 'glaze'))
    out.append(screws(body, (0.06, z - 0.012), (-0.086, z - 0.028)))
    return {'Gun': out}


BOW = [(0.128, 0.292, 0.0165), (0.108, 0.266, 0.0175), (0.082, 0.236, 0.0165), (0.045, 0.19, 0.0195), (0.018, 0.14, 0.0225), (0.004, 0.08, 0.0225), (0, 0.03, 0.021)]


def bow():
    line = [(0, y, z, r) for y, z, r in BOW] + [(0, 0, 0, 0.0205)] + [(0, y, -z, r) for y, z, r in BOW[::-1]]
    limb = rope(line, 6, 0.86, (0, 1, 0))
    rings = year_rings((0, 0.25, 1), 0.011, 0.24, 3)
    wood = sculpt(swell(limb, lambda p: -0.0006 * rings(p), 0.002), 0.0014, paint('#d39a5b', lambda p, n, c: laid(warmer(c, 0.4 * (noise(p / (0.03, 0.03, 0.12), 5) - 0.5)), '#93592a', 0.6 * rings(p)), lambda p, n, c: laid(c, '#edc28a', 0.5 * fade(np.abs(p[:, 2]), 0.27, 0.3)), much=0.35), 'root', 1.0, 'rubber', share=0.34)
    band = lambda z, wide, high: keep(0.002, skin_of(limb, -0.001, high), lambda p: np.abs(np.abs(p[:, 2]) - z) - wide)
    leather = keep(0.003, skin_of(limb, -0.001, 0.0042), lambda p: np.abs(p[:, 2]) - 0.056)
    turn = lambda p: ((p[:, 2] / 0.0165 + np.arctan2(p[:, 1] - 0.002, p[:, 0]) / TAU) % 1)
    leather = swell(leather, lambda p: 0.0013 * (turn(p) - 0.6) - 0.0016 * np.exp(-(np.minimum(turn(p), 1 - turn(p)) / 0.07) ** 2), 0.003)
    grip_ = sculpt(leather, 0.0011, paint('#8d5733', lambda p, n, c: laid(warmer(c, 0.25 * (noise(p / 0.006, 2) - 0.5)), '#54301a', 0.6 * (1 - fade(np.minimum(turn(p), 1 - turn(p)), 0.02, 0.12))), much=0.2), 'root', 0.7, 'rubber', share=0.36)
    gold = swell(join(0, band(0.068, 0.012, 0.0075)), lambda p: -0.0016 * np.exp(-((np.abs(p[:, 2]) - 0.068) / 0.002) ** 2), 0.003)
    gold = sculpt(gold, 0.0012, paint('#f0a437', much=0.6), 'root', 0.8, 'glaze')
    cord = lambda p: 0.0017 * np.abs(np.cos((np.abs(p[:, 2]) * 0.79 + 0.61 * p[:, 1]) * math.pi / 0.0052))
    knots = keep(0.0015, swell(skin_of(limb, -0.001, 0.0024), cord, 0.004), lambda p: np.abs(np.abs(p[:, 2]) * 0.79 + 0.61 * p[:, 1] - (0.79 * 0.262 + 0.61 * 0.105)) - 0.0115)
    knots = sculpt(knots, 0.0011, paint('#f0ddb4', much=0.15), 'root', 0.7, 'cloth', share=0.4)
    return {'Bow': [wood, grip_, gold, knots], 'String': [string()]}


def string(tip=(0.115, 0.262), pull=0.02, code='#f3e4c2', r=0.0034):
    """Twisted from two strands, from tip to tip. A piece of its own, so a game can draw it."""
    f = rope([(0, tip[0], tip[1], r), (0, tip[0] + pull, 0, r), (0, tip[0], -tip[1], r)], 0)
    twist = lambda p: 0.0007 * np.sin(p[:, 2] * TAU / 0.011 + 2 * np.arctan2(p[:, 1] - tip[0] - pull * (1 - np.abs(p[:, 2]) / tip[1]), p[:, 0]))
    return sculpt(swell(f, twist, 0.002), 0.0009, paint(code, lambda p, n, c: laid(c, '#b99763', 0.6 * fade(-twist(p), 0.0001, 0.0006)), much=0), 'root', 0.35, 'cloth', share=0.4)


def arrow():
    rings = year_rings((0, 1, 0), 0.006, 0.2, 2)
    shaft = join(0.001, rope([(0, 0.004, 0, 0.0088), (0, -0.3, 0, 0.0084)], 0))
    shaft = cut(0.001, shaft, egg((0, 0.014, 0), (0.0028, 0.014, 0.03), 6))
    out = [sculpt(swell(shaft, lambda p: -0.0003 * rings(p), 0.001), 0.001, paint('#b9824c', lambda p, n, c: laid(c, '#7d4d26', 0.55 * rings(p)), much=0.35), 'root', 0.8, 'rubber', share=0.3)]
    y0 = -0.27  # the sucker: a neck, a bell and its hollow
    bell = lambda more=0.0: along([(-0.336, 0, 0.0375 + more, 0.0375 + more), (-0.33, 0, 0.0365 + more, 0.0365 + more), (-0.316, 0, 0.0265 + more, 0.0265 + more), (-0.299, 0, 0.0165 + more, 0.0165 + more), (-0.285, 0, 0.0125 + more, 0.0125 + more), (y0, 0, 0.0125 + more, 0.0125 + more)], 2, 0.002)
    cup = cut(0.002, bell(0), egg((0, -0.341, 0), (0.0315, 0.026, 0.0315)))
    cup = join(0.002, cup, *[pipe(y, y - 0.006, 0, 0.0148) for y in (-0.271, -0.281)])
    out.append(sculpt(cup, 0.0011, paint('#f7812f', tinted(lambda p: (1 - fade(around(p), 0.026, 0.0325)) * fade(-p[:, 1], 0.322, 0.327), '#b5490f'), much=0.6), 'root', 0.8, 'rubber', share=0.36))
    edge = [(-0.078, 0.005), (-0.058, 0.0265), (-0.003, 0.031), (0.004, 0.02), (-0.002, 0.006), (-0.078, 0.004)]
    vane = flat_shape(edge, (1, 0))
    notches = [flat_line([(y, 0.034), (y - 0.013, 0.012)], (1, 0), 0) for y in (-0.022, -0.043)]
    for turn in (0, TAU / 3, -TAU / 3):
        m = soft.spin(0, turn + math.pi / 2, 0)
        here = lambda p, m=m: p @ m
        flat = lambda p: np.abs(p[:, 2]) - 0.0017 - 0.0004 * np.sin((p[:, 1] - 0.6 * p[:, 0]) * TAU / 0.0042)
        fn = lambda q: soft.smax(soft.smax(vane(q), -np.min([f(q) - 0.0011 for f in notches], 0), 0.001), flat(q), 0.0012)
        feather = Form(lambda p, here=here: fn(here(p)), (-0.034, -0.08, -0.034), (0.034, 0.006, 0.034))
        out.append(sculpt(feather, 0.0009, paint('#fff0cf', lambda p, n, c, here=here: laid(c, '#d9b77c', 0.55 * (0.5 + 0.5 * np.sin((here(p)[:, 1] - 0.6 * here(p)[:, 0]) * TAU / 0.0042)) + 0.0), much=0), 'root', 0.45, 'cloth', share=0.4))
    out.append(sculpt(join(0, *[rope([(0.0098 * math.cos(a), y + 0.003 * a / TAU, 0.0098 * math.sin(a), 0.0014) for a in np.linspace(0, TAU * 3, 40)], 0) for y in (-0.092, 0.0) if y < -0.01]), 0.0008, paint('#e8553a', much=0), 'root', 0.3, 'cloth', share=0.5))
    return {'Arrow': out}


def bat_form(rows):
    return rope([(0, y, 0, r) for y, r in rows], 7)


def bat():
    lines = year_rings((0, 1, 0), 0.014, 0.34, 5)
    body = bat_form([(0.05, 0.018), (-0.05, 0.018), (-0.16, 0.026), (-0.3, 0.044), (-0.42, 0.0495), (-0.462, 0.0485)])
    body = join(0.012, body, egg((0, 0.067, 0), (0.033, 0.0175, 0.033), 2.3), pipe(0.065, 0.03, 0, 0.018))
    wood = lambda p, n, c: laid(warmer(c, 0.45 * (noise(p / (0.03, 0.2, 0.03), 5) - 0.5)), '#a8662e', 0.5 * lines(p))
    stamp = capsule((-0.3, 0.0), (-0.37, 0.0), 0.019)
    star = flat_shape([((0.0145 if i % 2 == 0 else 0.0062) * math.cos(TAU * i / 10 + math.pi / 2) - 0.335, (0.0145 if i % 2 == 0 else 0.0062) * math.sin(TAU * i / 10 + math.pi / 2)) for i in range(10)], (1, 2))
    logo = [sculpt(badge(body, out, -0.001, 0.0007, 0.0004), 0.0008, paint(code, much=0.3), 'root', 0, 'rubber', folds=0, share=0.4) for out, code in ((lambda p: np.abs(stamp(p)) - 0.0011, '#8a4a20'), (star, '#e0533c'))]
    return {'Bat': [sculpt(swell(body, lambda p: -0.0003 * lines(p), 0.002), 0.0015, paint('#dfa765', wood, much=0.5), 'root', 1.0, 'rubber', share=0.34), *logo, tape(0.046, -0.098, 0.021, '#5f92cf', 0.024, '#2f5488', cross=True),
                    sculpt(join(0, pipe(-0.094, -0.103, 0, 0.0245), pipe(0.049, 0.041, 0, 0.0235)), 0.0012, paint('#3f6fae', much=0.3), 'root', 0.6, 'rubber')]}


RADISH = [(-0.045, 0, 0.04), (-0.07, 0, 0.066), (-0.115, 0, 0.0825), (-0.19, 0, 0.0885), (-0.28, 0, 0.08), (-0.36, 0.0, 0.06), (-0.425, 0.004, 0.034), (-0.47, 0.012, 0.0135), (-0.515, 0.03, 0.0035)]


def root(k=1.0, long=1.0, rows=RADISH, body='#fdf8ea', neck='#a9d67a', scar='#c4b48a', seed=4):
    """The body of a radish: green at its shoulders, with small scars and hair roots."""
    line = [(0, -0.045 + (y + 0.045) * long, z, r * k) for y, z, r in rows]
    rnd = np.random.default_rng(seed)
    marks = []
    for i in range(22):
        y, a, half = rnd.uniform(-0.38, -0.09) * long, rnd.uniform(0, TAU), rnd.uniform(0.1, 0.3)
        marks.append((y, a, half, rnd.uniform(-0.004, 0.004)))

    def scars(p):
        a, out = angle(p), np.zeros(len(p))
        for y, m, half, slope in marks:
            d = (a - m + math.pi) % TAU - math.pi
            out = np.maximum(out, np.exp(-((p[:, 1] - y - slope * d / half - 0.004 * (d / half) ** 2) / 0.0014) ** 2) * (1 - fade(np.abs(d), half * 0.6, half)))
        return out
    form = swell(rope(line, 7), lambda p: 0.0022 * (noise(p / (0.06, 0.035, 0.06), seed) - 0.5) - 0.0016 * scars(p), 0.004)
    hairs = [rope([(0, y * long, z, 0.002), (dx * 0.5, y * long - 0.012, z + dz * 0.5, 0.0014), (dx, y * long - 0.03, z + dz, 0.0005)], 4) for y, z, dx, dz in ((-0.45, 0.008, 0.02, -0.012), (-0.47, 0.013, -0.018, -0.004), (-0.435, 0.003, -0.026, 0.02))]

    def color(p, n):
        c = np.broadcast_to(ink(body), (len(p), 3)).copy()
        y = p[:, 1] / long + 0.02 * (noise(p / 0.025, seed + 1) - 0.5)
        c = laid(c, neck, 0.95 * fade(y, -0.2, -0.085))
        c = laid(c, '#e8dcb8', 0.55 * fade(-y, 0.36, 0.47))
        c = laid(c, scar, 0.75 * scars(p))
        return glossy(p, n, warmer(c, 0.12 * (noise(p / 0.03, 8) - 0.5)), 0.5)
    return sculpt(join(0.004, form, *hairs), 0.0015, color, 'root', 1.0, 'rubber', share=0.3)


def radish():
    return {'Radish': [root(), *greens(4, -0.04, 0.215, 0.105, 0.55, 2)]}


def fruit(at, r, code, shade, ribs=5, seed=0, h=0.0015):
    """A ripe tomato with soft ribs, a dimple at the top and freckles of light."""
    at = np.array(at, float)

    def by(p):
        q = p - at
        a, top = np.arctan2(q[:, 1], q[:, 0]), fade(q[:, 2] / r[2], -0.2, 0.9)
        near = np.hypot(q[:, 0], q[:, 1])
        return 0.0036 * (np.cos(a * ribs / 2 + seed) ** 2 - 0.5) * top * fade(near, 0.004, 0.03) - 0.011 * np.exp(-(near / (0.32 * r[0])) ** 2) * (q[:, 2] > 0)

    def color(p, n):
        q = (p - at) / np.array(r)
        c = np.broadcast_to(ink(code), (len(p), 3)).copy()
        c = laid(c, shade, 0.55 * fade(-q[:, 2], 0.1, 1.0))
        c = laid(c, '#ff9a4a', 0.35 * np.exp(-(np.hypot(q[:, 0], q[:, 1]) / 0.42) ** 2) * (q[:, 2] > 0))
        d, who = melt.spots(p / 0.012, seed + 3)
        c = laid(c, '#ffd9a8', 0.35 * (1 - fade(d, 0.07, 0.12)) * (who > 0.4))
        c = laid(c, '#ffb3a0', 0.4 * fade(q @ np.array((0.0, 0.0, 1.0)) - 0.25 * np.abs(q[:, 0]), 0.35, 0.95) * fade(np.hypot(q[:, 0], q[:, 1]), 0.35, 0.6))
        return c
    return sculpt(swell(egg(at, r, 2.15, 2.25), by, 0.006), h, color, 'root', 1.0, 'glaze', share=0.3)


def tomato():
    return {'Tomato': [fruit((0, 0, 0), (0.079, 0.079, 0.07), '#ee3b34', '#b8202c'), calyx((0, 0, 0.0615), 0.062, 6, drop=0.24)]}


# ---- what is cast and then worked on -----------------------------------------------------------------------------------------------

def seams(*lines, deep=0.0013, wide=0.0014):
    """A grain that presses panel lines into the sides."""
    made = [flat_line(l, (1, 2), 5) for l in lines]
    return lambda p: -deep * np.exp(-(np.min([m(p) for m in made], 0) / wide) ** 2)


def color_of(code):
    return lambda clay: hue_gap(clay.mean, ink(code)) < 0.03


def hose(points, r=0.0105, code='#8fd6f7'):
    return sculpt(rope([(*q, r) for q in points], 8), FINE, paint(code, lambda p, n, c: laid(c, '#e9fbff', 0.6 * fade(n[:, 2] - 0.4 * np.abs(n[:, 0]), 0.7, 0.9))), 'root', 0.9, 'jelly')


def cap(y, z, r, code, x=0.0, long=0.022):
    """A ribbed screw cap at the rear."""
    c = join(0.002, pipe(y, y + long, z, r, r * 0.95, x), pipe(y + long * 0.5, y + long * 1.3, z, r * 0.68, x=x))
    ribs = lambda p: 0.0011 * np.cos(np.arctan2(p[:, 2] - z, p[:, 0] - x) * 14) * (1 - fade(p[:, 1], y + long * 0.86, y + long)) * fade(np.hypot(p[:, 0] - x, p[:, 2] - z), r * 0.45, r * 0.75)
    return sculpt(swell(c, ribs, 0.002), FINE, paint(code), 'root', 0.9, 'glaze', share=0.34)


def pad(form, a, b, r, code, high=0.0042, much=0.6):
    return sculpt(badge(form, capsule(a, b, r), -0.002, high, 0.0028), FINE, paint(code, much=much), 'root', 0.4, 'glaze')


def galaxy(code='#2c2a6b', star='#fff3b8', seed=0):
    """Night sky with little stars."""
    def tint(p, n, c):
        c = laid(c, code, 0.75 * fade(noise(p / (0.05, 0.09, 0.05), seed) + 0.3 * noise(p / 0.02, seed + 1), 0.4, 0.95))
        c = laid(c, '#d58af0', 0.35 * fade(noise(p / (0.04, 0.08, 0.04), seed + 5), 0.62, 0.9))
        d, who = melt.spots(p / 0.021, seed + 9)
        c = laid(c, star, 0.95 * (1 - fade(d, 0.05 + 0.07 * who, 0.1 + 0.08 * who)) * (who > 0.35))
        return glossy(p, n, c, 0.55)
    return plastic(tint=tint, share=0.75)


def beams(z, code='#ffffff', x=0.0, ring=0.0105, core=0.03):
    """A lens: a bright heart and fine rings around it."""
    def tint(p, n, c):
        d = np.hypot(p[:, 0] - x, p[:, 2] - z)
        c = warmer(c, 0.3 * np.cos(d * TAU / ring) * fade(d, core * 0.8, core * 1.3))
        return laid(c, code, 0.95 * (1 - fade(d, core * 0.35, core * 1.25)))
    return shining(tint=tint)


def wound_up(step, z=None, deep=0.0014, line='#33261f', tilt=0.0):
    """Settings of cord or leather wound around something upright."""
    def turn(p):
        return (p[:, 2] / step + np.arctan2(p[:, 1] - tilt, p[:, 0]) / TAU) % 1
    edge = lambda p: np.minimum(turn(p), 1 - turn(p))
    return dict(look='rubber', by=lambda p: deep * (turn(p) - 0.6) - deep * 1.2 * np.exp(-(edge(p) / 0.07) ** 2), tint=lambda p, n, c: laid(warmer(c, 0.3 * (noise(p / 0.006, 2) - 0.5)), line, 0.55 * (1 - fade(edge(p), 0.02, 0.13))), tone=0.5, h=0.0011)


def stood(skin, at=(0, 0, 0)):
    """Something made along a barrel, set up along a staff."""
    m = np.array(((1, 0, 0), (0, 0, 1), (0, -1, 0)), float)
    skin.pts, skin.normal = skin.pts @ m + np.array(at), skin.normal @ m
    return skin


def written(text, at, size, side, code='#5d3a1c'):
    """Numbers on a side wall; `side` is 1 or -1 for +X or -X."""
    curve = bpy.data.curves.new('text', 'FONT')
    curve.body, curve.size, curve.align_x, curve.align_y, curve.resolution_u, curve.offset = text, size, 'CENTER', 'CENTER', 4, 0.0007
    obj = bpy.data.objects.new('text', curve)
    bpy.context.scene.collection.objects.link(obj)
    mesh = obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    mesh.calc_loop_triangles()
    flat = np.array([v.co for v in mesh.vertices])
    tris = np.array([t.vertices for t in mesh.loop_triangles])
    bpy.data.objects.remove(obj)
    pts = np.stack([np.full(len(flat), 0.0), side * flat[:, 0], flat[:, 1]], 1) + np.array(at)
    return Skin(pts, tris, np.tile((float(side), 0, 0), (len(pts), 1)), np.tile(ink(code), (len(pts), 1)), {}, 0.0, 'drawn', 0.2)


def blasters(name, n):
    blue, sky, trim = {2: ('#2f7bc8', '#8fe0fb', '#ffab2e'), 3: ('#2b5fae', '#7fd8fa', '#f2572f'), 4: ('#27467f', '#6ef0ff', '#f2bb3f')}[n]
    lines = [[(-0.045, 0.142), (-0.05, 0.1), (-0.066, 0.085), (-0.066, 0.03)], [(0.09, 0.063), (0.02, 0.058), (-0.05, 0.06)], *[[(y, 0.112), (y + 0.005, 0.09), (y + 0.003, 0.075)] for y in (0.066, 0.0745, 0.083)]]
    big = lambda c: (c.hi - c.lo).min() > 0.07
    tz = {2: 0.195, 3: 0.185, 4: 0.235}[n]

    def more(c):
        form = c.body(blue)
        out = [screws(form, (-0.06, 0.112), (0.036, 0.066), (-0.034, 0.068))]
        if n == 2:
            out += [cap(0.128, tz, 0.028, trim), cap(0.092, 0.085, 0.028, trim), hose([(0, 0.145, tz), (0, 0.182, tz - 0.004), (0, 0.205, tz - 0.04), (0, 0.202, 0.125), (0, 0.175, 0.09), (0, 0.112, 0.085)])]
        if n == 3:
            out += [cap(0.092, 0.085, 0.03, trim)] + [q for k in (1, -1) for q in (cap(0.124, tz, 0.024, trim, 0.05 * k), hose([(0.05 * k, 0.14, tz), (0.05 * k, 0.17, tz - 0.004), (0.045 * k, 0.186, tz - 0.035), (0.028 * k, 0.178, 0.11), (0.013 * k, 0.15, 0.09), (0.01 * k, 0.112, 0.085)], 0.0085))]
        if n == 4:
            out += [cap(0.095, 0.085, 0.032, trim, long=0.03)]
        return out
    return toy(name, more, skip=color_of('#f4f1e6'), rules=[(lambda c: n == 4 and big(c), ('#62dcff',), water('#dffaff', '#28a9ee', 0.72, 2)), (lambda c: n < 4, (sky,), water()), (None, (blue,), plastic(by=seams(*lines)))])


def marbles(name, n):
    yellow, red = {2: ('#ffc02e', '#e0423f'), 3: ('#f59a2a', '#b8323d'), 4: ('#4a5264', '#d6383f')}[n]
    lines = [[(-0.04, 0.16), (-0.042, 0.02)], [(0.08, 0.063), (0.02, 0.055), (-0.035, 0.057)], [(0.08, 0.124), (0.02, 0.13), (-0.035, 0.128)]]

    def more(c):
        form = c.body(yellow)
        out = [screws(form, (0.062, 0.112), (0.055, 0.072), (-0.028, 0.068))]
        if n < 4:
            out.append(pad(form, (0.036, 0.094), (-0.016, 0.096), 0.0115, red))
        return out
    return toy(name, more, rules=[(lambda c: (c.hi - c.lo).max() < 0.05, upgrades_weapons.MARBLES, swirl(3)), (None, (yellow,), plastic(by=seams(*lines)))])


def bubbles(name, n):
    mint, pink, soap = {2: ('#74d8c6', '#f58fbb', '#b99af0'), 3: ('#6fb8f0', '#ff86c0', '#a9f0ff'), 4: ('#a583ee', '#f2bb3f', '#ffc4ec')}[n]
    film = lambda p, k, c: laid(laid(c, '#a8f0e6', 0.8 * fade(np.sin(p[:, 0] * 95 + 50 * p[:, 2] + 4 * noise(p / 0.02, 2)), -0.3, 0.9)), '#ffb8e6', 0.6 * fade(np.sin(p[:, 0] * -60 + 90 * p[:, 2] + 4 * noise(p / 0.02, 4)), 0.1, 1))
    bright = lambda p, k, c: laid(film(p, k, c), '#ffffff', 0.9 * fade(k @ np.array((-0.36, -0.78, 0.52)), 0.965, 0.985))
    lines = [[(0.085, 0.078), (0.03, 0.066), (-0.085, 0.066)], [(-0.052, 0.18), (-0.054, 0.03)]]

    def more(c):
        form = c.body(mint)
        if n == 4:  # its wings sit where the others have a window
            return [screws(form, (0.062, 0.088), (-0.04, 0.076))]
        ring = lambda p: np.hypot(p[:, 1] - 0.012, p[:, 2] - 0.108) - 0.027
        rim = cut(0.003, badge(form, ring, -0.003, 0.0048, 0.003), keep(0, egg((0, 0, 0.1), (0.2,) * 3), lambda p: ring(p) + 0.008))
        glass = [egg((0.0575 * k, 0.012, 0.108), (0.013, 0.02, 0.02)) for k in (1, -1)]
        look = lambda p, k: laid(laid(np.broadcast_to(ink('#8cc9f5'), (len(p), 3)).copy(), '#5aa6e6', fade(np.hypot(p[:, 1] - 0.012, p[:, 2] - 0.108), 0.006, 0.02)), '#ffffff', 0.9 * (1 - fade(np.hypot((p[:, 1] - 0.018) * 1.4, p[:, 2] - 0.116), 0.0035, 0.0058)))
        return [sculpt(rim, FINE, paint(pink), 'root', 0.4, 'glaze'), sculpt(join(0, *glass), 0.001, look, 'root', 0.4, 'jelly'), screws(form, (0.062, 0.088), (-0.04, 0.076))]
    return toy(name, more, rules=[(lambda c: c.hard, (soap, '#8fe8ff'), water('#fff4fd', {2: '#a27fe6', 3: '#5fc8ee', 4: '#f08fcf'}[n], 0.66, 1)), (None, (soap,), dict(look='jelly', tint=bright, tone=0.0, folds=0.4)), (None, (mint,), plastic(by=seams(*lines)))])


def bows(name, n):
    tip = upgrades_weapons.BOW_TIP[n]
    limb = {2: '#b06b35', 3: '#454f5e', 4: '#f2bb3f'}[n]
    leather = {2: '#e8553a', 3: '#3f8fe0', 4: '#d6383f'}[n]
    carved = lambda p: -0.0013 * np.exp(-((np.abs(p[:, 0]) - 0.0) / 0.0022) ** 2) * fade(np.abs(p[:, 2]), 0.075, 0.09)
    rules = [(None, (leather,), wound_up(0.0165))]
    rules.append((None, (limb,), wooden((0, 0.2, 1), '#6d3b19', wide=0.011, long=0.25) if n == 2 else brushed((0, 0, 1), by=carved, much=0.6)))
    out = toy(name, skip=lambda c: c.piece == 'String', rules=rules)
    out['String'] = [string(tip, 0.02, {2: '#f3e4c2', 3: '#e9f1fb', 4: '#fff0b8'}[n], 0.0036)]
    return out


def bats(name, n):
    code, line = {2: ('#e8553a', '#8d2618'), 3: ('#4a5266', '#1f2430'), 4: ('#8a3aa0', '#43154f')}[n]
    held = lambda c: c.hi[1] < 0.054 and c.lo[1] > -0.105 and c.hi[0] < 0.03
    more = lambda c: [tape(0.047, -0.1, 0.0222, code, 0.024, line, cross=True)]
    return toy(name, more, skip=held, rules=[(None, ('#5b3fa8',), galaxy()), (None, ('#dba465',), wooden(seed=5, deep=0.0003)), (None, ('#ffc93c',), shining('#fff6c8'))])


def radishes(name, n):
    white, neck, leaf_ = {2: ('#fdf8ea', '#a9d67a', None), 3: ('#eb9cc4', '#8e3f86', ('#3f9a56', '#9fdca0', '#245f38')), 4: ('#ffe9a0', '#f2b43a', ('#5bc46a', '#c6f0a6', '#2f8a45'))}[n]
    k = {2: 1.1, 3: 1.16, 4: 1.24}[n]
    rows = [(-0.045, 0, 0.042), (-0.068, 0, 0.066 * k), (-0.11, 0, 0.081 * k), (-0.21, 0, 0.09 * k), (-0.35, 0, 0.072 * k), (-0.46, 0.002, 0.036 * k), (-0.51, 0.012, 0.016), (-0.548, 0.022, 0.0035)]
    own = lambda c: c.hi[1] > 0.02 and c.lo[1] > -0.06 or c.lo[1] < -0.5 and c.hi[1] > -0.1
    more = lambda c: [root(rows=rows, body=white, neck=neck, scar={2: '#c4b48a', 3: '#a34f83', 4: '#d9a640'}[n], seed=n + 3), *greens(3 + n, -0.04, 0.225 + 0.02 * n, 0.115, 0.62, n, **({'code': leaf_} if leaf_ else {}))]
    return toy(name, more, skip=lambda c: own(c) and hue_gap(c.mean, ink('#f2bb3f')) > 0.03)


def tomatoes(name, n):
    if n == 2:
        out = []
        for i, (code, dark) in enumerate((('#ee3b34', '#b8202c'), ('#f7743a', '#c8411f'), ('#dc3340', '#9c1a30'))):
            a = TAU * i / 3 + 0.5
            x, y = 0.056 * math.cos(a), 0.056 * math.sin(a)
            out += [fruit((x, y, 0), (0.066, 0.066, 0.06), code, dark, seed=i), calyx((x, y, 0.0525), 0.046, 6, seed=i, drop=0.3, stem=0.012)]
        twig = [rope([(0.056 * math.cos(a), 0.056 * math.sin(a), 0.052, 0.006), (0.035 * math.cos(a), 0.035 * math.sin(a), 0.085, 0.0062), (0, 0, 0.105, 0.008)], 6) for a in (TAU * i / 3 + 0.5 for i in range(3))]
        twig.append(rope([(0, 0, 0.1, 0.0085), (0.004, 0, 0.122, 0.0075), (0.016, 0.003, 0.148, 0.0095)], 6))
        wood = join(0.006, *twig, egg((0, 0, 0.104), (0.0115, 0.0115, 0.009)))
        return {'Tomato': out + [sculpt(swell(wood, lambda p: 0.0007 * np.cos(6 * np.arctan2(p[:, 1], p[:, 0])), 0.002), 0.0012, paint('#5aa544', lambda p, m, c: laid(c, '#c4e58b', 0.8 * fade(p[:, 2], 0.147, 0.154)), much=0), 'root', 0.9, 'rubber')]}
    if n == 3:
        cord = lambda p: 0.0013 * np.sin(p[:, 2] * TAU / 0.009 + p[:, 0] * TAU / 0.011 + 2 * p[:, 1] / 0.005)
        return toy(name, lambda c: [fruit((0, 0, 0), (0.092, 0.092, 0.084), '#d9323b', '#8f1626', seed=1)], skip=color_of('#c92f3a'), rules=[(None, ('#e6cf9c',), dict(look='cloth', by=cord, h=0.0011)), (None, ('#ffb62e', '#fff3b0'), shining('#fff8d0'))])
    ripe = lambda c: hue_gap(c.mean, ink('#ffb52e')) < 0.03 or hue_gap(c.mean, ink('#4fae5a')) < 0.03 or hue_gap(c.mean, ink('#fff3c4')) < 0.02
    return toy(name, lambda c: [fruit((0, 0, 0), (0.1, 0.1, 0.088), '#ffbd35', '#e07a1c', seed=2), calyx((0, 0, 0.078), 0.082, 7, '#4fae5a', seed=4, drop=0.24)], skip=ripe, rules=[(None, ('#fff0a0',), shining('#ffffff'))])


def milk(name, n):
    """A carton with a splash of milk on it, a cap of folds and a bent straw."""
    splash = lambda p: -0.024 + 0.006 * np.sin(p[:, 0] * 95 + p[:, 1] * 70) + 0.004 * np.sin(p[:, 0] * 180 - p[:, 1] * 150 + 1)
    drops = [(0.03, 0.002, 0.005), (-0.034, -0.004, 0.0035), (-0.028, 0.012, 0.0024), (0.036, -0.012, 0.0028)]

    def side(p, m, c):
        c = laid(np.broadcast_to(ink('#fdfdfb'), (len(p), 3)).copy(), '#74c0ee', 1 - fade(p[:, 2] - splash(p), -0.0006, 0.0006))
        c = laid(c, '#3f94d2', 0.8 * (1 - fade(np.abs(p[:, 2] - splash(p) + 0.0016), 0.0004, 0.0014)))
        c = laid(c, '#4aa0da', 0.45 * (1 - fade(np.abs(p[:, 2] + 0.058), 0.002, 0.003)))
        wide = np.where(np.abs(p[:, 0]) > 0.052, p[:, 1], p[:, 0])
        for x, z, r in drops:
            c = laid(c, '#74c0ee', 1 - fade(np.hypot(wide - x, p[:, 2] - z), r - 0.0005, r + 0.0005))
        return laid(c, '#ffffff', 0.35 * fade(np.abs(p[:, 0]), 0.046, 0.05) * (np.abs(p[:, 0]) < 0.0535))

    def stripes(p, m, c):
        way = np.where(p[:, 2] > 0.146, 0.146 + (0.026 + p[:, 1]) * -1 * 0.9, p[:, 2])
        t = (way / 0.021 + np.arctan2(p[:, 1] + 0.027, p[:, 0] - 0.024) / TAU) % 1
        return glossy(p, m, laid(np.broadcast_to(ink('#fff6fa'), (len(p), 3)).copy(), '#f0709f', fade(np.abs(t - 0.5), 0.23, 0.27)), 0.4)
    bellows = lambda p: 0.0011 * np.cos(p[:, 2] * TAU / 0.0056) * fade(p[:, 2], 0.112, 0.116) * (1 - fade(p[:, 2], 0.139, 0.143))
    folds_ = seams([(-0.05, 0.064), (0.0, 0.1), (0.05, 0.064)], deep=0.0012)
    heart = lambda c: hue_gap(c.mean, ink('#f2738c')) < 0.02
    shape = flat_shape([(16 * math.sin(t) ** 3 * 0.00115, 0.0065 + (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) * 0.00115) for t in np.linspace(0, TAU, 40)[:-1]], (0, 2))
    more = lambda c: [sculpt(keep(0.0012, egg((0, -0.0475, 0.006), (0.04, 0.0055, 0.04), 6), shape), 0.0009, paint('#f2607f', lambda p, m, q: laid(q, '#ffffff', 0.85 * (1 - fade(np.hypot((p[:, 0] + 0.0085) * 1.3, p[:, 2] - 0.0135), 0.0022, 0.004))), much=0), 'root', 0.35, 'glaze'),
                      sculpt(egg((0.024, -0.026, 0.0745), (0.0125, 0.0125, 0.0035)), 0.001, paint('#cfeaf8', much=0.2), 'root', 0.4, 'glaze')]
    return toy(name, more, skip=heart, rules=[(lambda c: c.hi[2] < 0.08, None, plastic(look='rubber', tint=side, tone=0.15, h=0.0011, share=0.97)), (lambda c: c.hi[2] > 0.15, None, plastic(tint=stripes, by=bellows, h=0.001, share=0.8)), (lambda c: c.hi[2] < 0.11, None, plastic(look='rubber', by=folds_, much=0.3)), (None, None, plastic(look='rubber', by=lambda p: -0.0008 * np.exp(-((p[:, 2] - 0.119) / 0.0014) ** 2) - 0.0008 * np.exp(-((p[:, 2] - 0.107) / 0.0014) ** 2), much=0.3))])


def rackets(name, n):
    r = 0.0185 if n == 1 else 0.0205
    code, line = {1: ('#3f4656', '#1c2029'), 2: ('#3b4a6e', '#151d33'), 3: ('#34374a', '#c9a24a')}[n]
    held = lambda c: c.lo[1] > -0.125
    end = join(0.003, pipe(0.078, 0.1, 0, r + 0.0015, r + 0.0055, k=0.004))
    collar = pipe(-0.088, -0.108, 0, r * 0.95, r * 0.62, k=0.004)
    more = lambda c: [tape(0.082, -0.088, r, code, 0.021, line), sculpt(end, 0.0012, paint(code, much=0.4), 'root', 0.9, 'rubber'), sculpt(collar, 0.0012, paint({1: '#3f7fc4', 2: '#62dcff', 3: '#ffe45c'}[n], much=0.5), 'root', 0.7, 'glaze')]
    wires = {2: ('#62dcff',), 3: ('#ffe45c',)}.get(n, ())
    return toy(name, more, skip=held, rules=[(None, wires, shining())] + ([(None, ('#9aa7b5',), brushed())] if n == 1 else []))


def shuttlecock(name, n):
    def barbs(p, m, c):
        a = np.arctan2(p[:, 2], p[:, 0]) / TAU * 10
        u = np.abs((a + 0.5) % 1 - 0.5)
        c = laid(c, '#c7cfdc', 0.5 * fade(np.sin((p[:, 1] - 0.045 * u) * TAU / 0.0052), 0.2, 0.9) * fade(p[:, 1], 0.03, 0.045))
        return laid(c, '#d8b98a', 0.85 * (1 - fade(u, 0.018, 0.036)))
    cork = dict(look='rubber', by=crumbs(0.0045, 0.0005, 2, True), tint=lambda p, m, c: glossy(p, m, laid(c, '#d9bd8f', 0.35 * noise(p / 0.004, 3)), 0.5), h=0.001)
    thread = [rope([(q * math.cos(a), y, q * math.sin(a), 0.0016) for a in np.linspace(0, TAU, 41)], 0) for y, q in ((0.03, 0.0372), (0.052, 0.0462))]
    more = lambda c: [sculpt(join(0, *thread), 0.0008, paint('#d2483d', much=0), 'root', 0.2, 'cloth', share=0.5)]
    return toy(name, more, skip=lambda c: color_of('#c8463c')(c) and c.lo[1] > 0, rules=[(lambda c: c.hi[1] < 0.01, ('#fdfaf0',), cork), (lambda c: c.lo[1] > -0.012, None, dict(look='cloth', tint=barbs, tone=0.2, h=0.001, k=0.0008))])


def edge_of(long, back, edge, curve, thick=0.0062, start=-0.105, end=0.86, power=1.4):
    """A sword blade with a ridge on both sides; its cutting edge looks down."""
    def place(p):
        t = np.clip((start - p[:, 1]) / long, 0, 1.02)
        up = curve * t * t
        low = np.where(t > end, edge + (back - edge) * np.clip((t - end) / (1 - end), 0, 1) ** power * 0.98, edge)
        return t, p[:, 2] - up, low

    def fn(p):
        t, z, low = place(p)
        ridge = low + (back - low) * 0.6
        half = np.where(z < ridge, 0.0014 + (thick - 0.0014) * np.clip((z - low) / np.maximum(ridge - low, 1e-4), 0, 1), thick - thick * 0.22 * np.clip((z - ridge) / np.maximum(back - ridge, 1e-4), 0, 1))
        half = half * (1 - 0.35 * fade(t, 0.9, 1.0))
        d = (np.abs(p[:, 0]) - half) * 0.92
        slope = 1 - 0.55 * fade(t, end, 1.0)
        return soft.smax(soft.smax(d, np.maximum((low - z) * slope, z - back), 0.0008), np.maximum(p[:, 1] - start, start - long * 1.0 - p[:, 1]), 0.0008)
    z = sorted((edge, back, back + curve))
    return place, Form(fn, (-thick, start - long, z[0]), (thick, start, z[-1]))


def sword(long, back, edge, curve, thick, edge_code, wave_code, steel, glow=0.0, groove=True):
    place, form = edge_of(long, back, edge, curve, thick)

    def color(p, n):
        t, z, low = place(p)
        high = (z - low) / np.maximum(back - low, 1e-4)
        wave = 0.34 + 0.055 * np.sin(p[:, 1] * 150 + 2.2 * np.sin(p[:, 1] * 47)) + 0.03 * np.sin(p[:, 1] * 390)
        c = np.broadcast_to(ink(steel), (len(p), 3)).copy()
        c = warmer(c, 0.35 * (noise(p / (0.01, 0.05, 0.004), 3) - 0.5) + 0.25 * fade(high, 0.5, 1.0))
        c = laid(c, edge_code, 1 - fade(high - wave, -0.012, 0.03))
        c = laid(c, wave_code, 0.9 * (1 - fade(np.abs(high - wave), 0.012, 0.04)))
        c = laid(c, '#ffffff', (0.15 if glow else 0.7) * (1 - fade(high, 0.03, 0.12)))
        shine = fade(np.sin(p[:, 1] * 23 + z * 60), 0.93, 0.99)
        return laid(c, '#ffffff', 0.4 * shine)
    if groove:
        form = swell(form, lambda p: -0.0012 * np.exp(-((place(p)[1] - (edge + (back - edge) * 0.8)) / 0.0022) ** 2) * (1 - fade(place(p)[0], 0.72, 0.8)), 0.002)
    return sculpt(form, 0.0012, color, 'root', 0.9, 'metal', folds=0, share=0.7)


def hilt(y0, y1, r, cloth, below='#f3e6c4', drop=-0.004):
    """A handle bound crosswise, so that pale diamonds show."""
    base = rope([(0, y0, 0, r), (0, 0, 0, r * 0.955), (0, y1, drop, r)], 6, 0.8, (0, 0, 1))
    base = keep(0.002, base, lambda p: np.maximum(y0 + 0.004 - p[:, 1], p[:, 1] - y1 + 0.004))
    step = 0.031

    def gap(p):  # above 0 where the ray skin shows
        mid = np.abs(((p[:, 1] - y0) / step) % 1 - 0.5)
        return np.minimum(1 - mid / 0.33 - np.abs(p[:, 2]) / (r * 0.62), 0.6)

    def bands(p):
        a = p[:, 1] / step * TAU
        z = p[:, 2] / r * math.pi * 0.8
        s = np.where(np.sin(a / 2) > 0, 1, -1)
        return 0.0006 * np.cos((a + s * z) * 5) * (gap(p) < 0)
    form = swell(base, lambda p: 0.0014 * (1 - fade(gap(p), -0.1, 0.12)) + bands(p), 0.004)
    beads = lambda p: melt.spots(p / 0.0036, 2)[0]

    def color(p, n):
        c = np.broadcast_to(ink(cloth), (len(p), 3)).copy()
        c = warmer(c, 0.3 * np.clip(bands(p) / 0.0006, -1, 1))
        inner = laid(np.broadcast_to(ink(below), (len(p), 3)).copy(), '#c9a96a', 0.5 * fade(beads(p), 0.3, 0.55))
        s = fade(gap(p), -0.02, 0.05)[:, None]
        return c * (1 - s) + inner * s
    return sculpt(form, 0.0011, color, 'root', 0.9, 'cloth', share=0.4)


def katanas(name, n):
    cloth = {1: '#343a52', 2: '#28407a', 3: '#8a2334'}[n]
    drawn = lambda c: c.lo[1] < -0.4 or (c.lo[1] > -0.088 and c.lo[1] < 0.09 and c.hi[2] < 0.024 and c.hi[0] < 0.024 and not (c.lo[1] > 0.09))
    if n == 1:
        steel = [sword(0.61, 0.0165, -0.0195, 0.05, 0.0062, '#f4f9ff', '#ffffff', '#a9b9ca')]
    elif n == 2:
        steel = [sword(0.67, 0.021, -0.028, 0.06, 0.007, '#8fe0ff', '#eafaff', '#8398b4')]
    else:
        steel = [sword(0.73, 0.027, -0.036, 0.085, 0.009, '#ff7a2a', '#ffe070', '#3d465c', glow=1)]
    return toy(name, lambda c: [*steel, hilt(-0.08, {1: 0.104, 2: 0.113, 3: 0.113}[n], {1: 0.0205, 2: 0.0215, 3: 0.0215}[n], cloth)], skip=drawn, rules=[(None, ('#ff8a3c', '#ffe9a8', '#7fd8ff'), shining())])


def lamps(name, n):
    grey, teal, glow = {1: ('#5f7d88', '#40606c', '#7deef6'), 2: ('#4f6f9a', '#33496b', '#62dcff'), 3: ('#454b5c', '#2d3240', '#ff5a7a')}[n]
    front = lambda c: (c.hi - c.lo)[0] > 0.05 and c.lo[1] < -0.2 and (c.hi - c.lo)[1] < 0.07
    lines = [[(0.065, 0.165), (0.063, 0.04)], [(-0.078, 0.165), (-0.076, 0.04)], [(0.06, 0.07), (0.0, 0.066), (-0.075, 0.066)]]
    lens = {1: beams(0.1), 3: beams(0.1, '#ffe6ec', core=0.028)}.get(n, shining())
    more = lambda c: [screws(c.body(grey), (0.052, 0.128), (-0.066, 0.128), (-0.066, 0.076))] if n != 2 else [screws(c.body(grey), (0.07, 0.13), (0.07, 0.075))]
    dots = lambda p, m, c: laid(warmer(c, 0.35 * (1 - fade(np.hypot(p[:, 0], p[:, 2] - 0.1), 0.02, 0.1))), '#ff8aa2', 0.5 * (np.cos(np.arctan2(p[:, 2] - 0.1, p[:, 0]) * 24) > 0.85) * fade(np.hypot(p[:, 0], p[:, 2] - 0.1), 0.05, 0.06))
    return toy(name, more, rules=[(front, (glow,), lens), (None, (glow,), shining()), (None, ('#5a1f38',), plastic(tint=dots)), (None, (grey,), plastic(by=seams(*lines)))])


def pans(name, n):
    cy, r = {1: (-0.33, 0.145), 2: (-0.355, 0.165), 3: (-0.38, 0.19)}[n]
    far = lambda p: np.hypot(p[:, 0], p[:, 1] - cy)

    def iron(p, m, c):
        d = far(p)
        inner = (p[:, 2] > 0.0) * (d < r * 0.76) * (m[:, 2] > 0.5)
        c = warmer(c, inner * (0.10 * np.cos(d * TAU / 0.0085) + 0.35 * fade(np.cos(2 * (np.arctan2(p[:, 1] - cy, p[:, 0]) - 0.8)), 0.55, 1.0) * fade(d, 0.01, 0.05)))
        rim = 0.3 * (1 - fade(np.abs(d - r * 0.94), 0.0, 0.012)) * (m[:, 2] > 0.3)
        return glossy(p, m, warmer(c, rim), 0.35)
    hammered = lambda p: 0.0011 * (noise(p / 0.017, 3) - 0.5) * (far(p) > r * 0.74) * (p[:, 1] < cy + r * 0.9)
    sealed = lambda p: 0.0007 * np.sin(far(p) * TAU / 0.0085) * (far(p) < r * 0.74)
    body = dict(look='metal' if n < 3 else 'glaze', tint=iron, by=lambda p: hammered(p) + sealed(p), tone=0.4, edge=0.4, h=0.0015, k=0.006)
    line = [(0, -0.1, 0.03, 0.013), (0, -0.05, 0.012, 0.017), (0, 0.08, 0, 0.021)] if n == 1 else [(0, -0.1, 0.03, 0.016), (0, -0.05, 0.012, 0.0195), (0, 0.09, 0, 0.0235)]
    core = rope(line, 6, 0.68, (1, 0, 0))
    turn = lambda p: (p[:, 1] / 0.0195 + np.arctan2(p[:, 2] - np.interp(-p[:, 1], (0, 0.05, 0.1), (0.004, 0.012, 0.03)), p[:, 0]) / TAU) % 1
    held = swell(keep(0.003, swell(core, 0.0036), lambda p: np.abs(p[:, 1] + 0.012) - 0.068), lambda p: 0.0018 * (turn(p) - 0.5) - 0.0016 * np.exp(-(np.minimum(turn(p), 1 - turn(p)) / 0.06) ** 2), 0.004)
    code = {1: '#a8683a', 2: '#3f7fc4', 3: '#c8343f'}[n]
    more = lambda c: [sculpt(held, 0.0012, paint(code, lambda p, m, q: laid(q, '#3c1f10', 0.35 * (noise(p / (0.006, 0.05, 0.006), 4) > 0.62)) if n == 1 else q, much=0.35), 'root', 0.9, 'rubber', share=0.36)]
    return toy(name, more, rules=[(None, ('#454a55', '#5d636f', '#3f4654', '#6a7180', '#8a3440'), body), (lambda c: (c.hi - c.lo)[2] < 0.08 and (c.hi - c.lo)[0] > r * 1.5, None, body), (None, ('#ff7a3c', '#fff2b0'), shining('#fff8d8'))])


def heat(k=1.0):
    """The colours of a flame, from its pale heart to its red tips."""
    stops = [(0.5, '#fff8d2'), (0.55, '#ffe978'), (0.61, '#ffc53c'), (0.68, '#ff9128'), (0.76, '#ee5524')]
    keys, inks = [s for s, _ in stops], np.array([ink(c) for _, c in stops])

    def tint(p, n, c):
        far = 0.5 + (p[:, 2] - (0.5 if k == 1 else 0.485)) / k + 0.5 * np.hypot(p[:, 0], p[:, 1]) / (0.85 * k if k > 1 else 1) + 0.022 * (noise(p / (0.02 * k), 3) - 0.5)
        return np.stack([np.interp(far, keys, inks[:, i]) for i in range(3)], 1)
    lick = lambda p: 0.0025 * k * np.sin(3 * np.arctan2(p[:, 1], p[:, 0]) + p[:, 2] * 55 / k)
    return dict(look='glow', tint=tint, by=lick, k=0.016 * k, tone=0, folds=0.25, shade=0.25, h=0.0018, all=True)


def fire_staffs(name, n):
    bark = {1: '#8a5a35', 2: '#7a4a30', 3: '#4a2f3a'}[n]
    lines = year_rings((0, 0, 1), 0.0085, 0.11, 6, 0.24)
    knots = lambda p: 1 - fade(melt.spots(p / 0.055, 4)[0], 0.1, 0.2)
    wood = dict(look='cloth', by=lambda p: -0.0021 * lines(p) + 0.0016 * (noise(p / 0.012, 5) - 0.5) + 0.002 * knots(p), tint=lambda p, m, c: laid(laid(warmer(c, 0.5 * (noise(p / (0.012, 0.012, 0.05), 9) - 0.4)), '#3f2413' if n < 3 else '#24141f', 0.65 * lines(p)), '#d9a06a' if n < 3 else '#8a5a6a', 0.25 * knots(p)), tone=0.6, edge=0.35, k=0.012, h=0.0014)
    hand = tape(0.075, -0.075, 0.0218, {1: '#c98a4a', 2: '#b5342e', 3: '#e0a83c'}[n], 0.0205, '#4a2814', over=0.0022)
    beads = [egg((0.019 + 0.008 * i, -0.012 - 0.003 * i, -0.095 - 0.021 * i), (0.0085 - 0.0008 * i,) * 3) for i in range(3)]
    charm = [sculpt(rope([(0.012, -0.012, -0.066, 0.0022), (0.02, -0.013, -0.095, 0.0022), (0.036, -0.018, -0.14, 0.0022), (0.04, -0.019, -0.158, 0.0022)], 5), 0.0009, paint('#e9d3a0', much=0), 'root', 0.4, 'cloth')]
    charm += [sculpt(b, 0.001, paint(code, much=0.6), 'root', 0.6, 'glaze') for b, code in zip(beads, ('#f0533a', '#ffc53c', '#3fb0a8'))]
    charm.append(leaf((0.04, -0.019, -0.155), (0.25, -0.1, -1), 0.075, 0.034, (0, -1, 0), 0.05, ('#ff8a3c', '#ffd98a', '#c83a22'), 0.0022, 0.12))
    return toy(name, lambda c: [stood(hand), *charm], skip=lambda c: color_of('#6b4226')(c) and c.part.outline == 0, rules=[(lambda c: c.piece == 'Flame', None, heat({1: 1.0, 2: 1.25, 3: 1.6}[n])), (None, (bark,), wood), (None, ('#ff5a4a',), shining()), (lambda c: (c.hi - c.lo)[0] > 0.1, ('#ff6a2c', '#ff9a35', '#ffc24a', '#ffe28a'), dict(look='glow', by=lambda p: 0.0016 * np.sin((p[:, 2] - 1.3 * np.abs(p[:, 0])) * TAU / 0.016), tone=0.3, folds=0.5, shade=0.5, tint=lambda p, m, c: laid(c, '#fff0b0', 0.5 * (1 - fade(np.abs(p[:, 0]), 0.03, 0.16)))))])


def ice_staffs(name, n):
    def frost(p, m, c):
        inner = noise(p / 0.018, 3)
        c = warmer(c, 0.25 * (inner - 0.5))
        c = laid(c, '#ffffff', 0.75 * (1 - fade(np.abs(inner - 0.52), 0.006, 0.03)))  # cracks of light inside
        d, who = melt.spots(p / 0.011, 5)
        c = laid(c, '#ffffff', 0.8 * (1 - fade(d, 0.08, 0.15)) * (who > 0.55))
        return laid(c, '#ffffff', 0.35 * fade(m[:, 2], 0.6, 1.0))
    ice = dict(look='ice', tint=frost, tone=0.2, edge=0.75, folds=0.6)
    hand = tape(0.07, -0.07, {1: 0.0165, 2: 0.0185, 3: 0.0185}[n], '#f3f8ff' if n < 3 else '#dcd2ff', 0.02, '#7fa9d6', over=0.0024, look='cloth')
    ribbon = [sculpt(rope([(0.012 * k, -0.014, -0.066, 0.006), (0.024 * k, -0.02, -0.1, 0.0085), (0.018 * k, -0.018, -0.14, 0.0085), (0.03 * k, -0.02, -0.18, 0.007)], 6, 0.24, (1, 0, 0.2)), 0.001, paint('#7fc4f2' if n < 3 else '#a58af0', much=0.2), 'root', 0.6, 'cloth') for k in (1, -1)]
    knot = sculpt(egg((0, -0.0195, -0.064), (0.0125, 0.0085, 0.0095)), 0.001, paint('#5aa9e6' if n < 3 else '#8a6be0', much=0.4), 'root', 0.7, 'cloth')
    return toy(name, lambda c: [stood(hand), *ribbon, knot], detail=1.6, rules=[(None, ('#c9ecfb', '#9fd9f4', '#6fbde6', '#d3f1fd', '#93d5f5', '#4fa4dc', '#f4fcff', '#b7e1f8', '#c9eaf9'), ice)])


def sluggers(name, n):
    code, line = {1: ('#dcc197', '#8f6f45'), 2: ('#3f7fc4', '#1f4576'), 3: ('#3b4358', '#c9a24a')}[n]
    held = lambda c: c.lo[1] > -0.127 and c.hi[1] < 0.075 and c.hi[0] < 0.03 or c.part.outline == 0 and (color_of('#b87c43')(c) or color_of('#edbd7c')(c))
    lines = year_rings((0, 1, 0), 0.014, 0.4, 9)
    wood = lambda p, m, c: laid(warmer(c, 0.45 * (noise(p / (0.03, 0.2, 0.03), 9) - 0.5)), '#a8662e', 0.5 * lines(p))

    def more(c):
        out = [tape(0.064, -0.12, 0.0236, code, 0.026, line), sculpt(pipe(-0.115, -0.125, 0, 0.0268), 0.0012, paint(line, much=0.3), 'root', 0.6, 'rubber')]
        if n < 3:  # turned from one piece of wood
            body = bat_form([(0.07, 0.0195), (-0.08, 0.0205), (-0.2, 0.0275), (-0.36, 0.046), (-0.52, 0.0535), (-0.585, 0.0535)])
            out.append(sculpt(swell(body, lambda p: -0.0003 * lines(p), 0.002), 0.0015, paint('#dfa765', wood, much=0.5), 'root', 1.0, 'rubber', share=0.34))
        return out
    timber = lambda c: n < 3 and (c.hi - c.lo)[1] > 0.3 and hue_gap(c.mean, ink('#dba263')) < 0.05
    return toy(name, more, skip=lambda c: held(c) or timber(c), rules=[(None, ('#3d5c9e',), galaxy('#1d2c63', seed=3)), (None, ('#dba263', '#edbd7c'), wooden(seed=9, wide=0.015, long=0.4, deep=0.0003)), (None, ('#ffe27a', '#ffd35a'), shining('#fffbe0'))])


def squirters(name, n):
    sky, dark, trim = {1: ('#8cc9ea', '#5fa5cc', '#f8d877'), 2: ('#5fb0e6', '#3b7fb8', '#ffc23d'), 3: ('#3b66b0', '#26406f', '#f2bb3f')}[n]
    lines = [[(0.05, 0.15), (0.048, 0.04)], [(-0.075, 0.15), (-0.073, 0.05)], [(0.045, 0.066), (0.0, 0.064), (-0.23, 0.064)], [(0.13, 0.092), (0.2, 0.09), (0.27, 0.085)], *[[(y, 0.12), (y - 0.004, 0.1)] for y in (-0.15, -0.162, -0.174, -0.186)]]
    glass = lambda c: (c.hi - c.lo)[1] < 0.014 and c.lo[2] > 0.15
    more = lambda c: [screws(c.body(sky), (0.034, 0.122), (-0.06, 0.122), (-0.205, 0.118), (0.115, 0.066))]
    panes = dict(look='jelly', tint=lambda p, m, c: laid(warmer(c, 0.25 * m[:, 2]), '#ffffff', 0.9 * (1 - fade(np.hypot(p[:, 0] + 0.006, p[:, 2] - 0.185), 0.004, 0.007))), tone=0)
    tanks = {2: ('#8fe4fb',), 3: ('#62dcff',)}.get(n, ())
    return toy(name, more, rules=[(glass, None, panes), (lambda c: (c.hi - c.lo)[1] > 0.1 and (c.hi - c.lo)[2] > 0.05, tanks, water()), (None, (sky,), plastic(by=seams(*lines))), (None, (trim,), plastic())])


def rulers(name, n):
    long, wide = {1: (0.78, 0.062), 2: (0.84, 0.074), 3: (0.94, 0.088)}[n]
    count, ink_ = 40 if n < 3 else 36, {1: '#5d3a1c', 2: '#2f4668', 3: '#ffffff'}[n]
    first = {1: 1, 2: 3, 3: 3}[n]

    def more(c):
        out = []
        for k in (1, -1):
            for i in range(first, count // 5):
                out.append(written(str(i), (0.0104 * k, 0.1 - long * i * 5 / count, -wide * 0.17), 0.023 if n < 3 else 0.028, k, ink_))
        return out
    crystal = dict(look='jelly', tint=lambda p, m, c: laid(warmer(c, 0.4 * (noise(p / (0.03, 0.12, 0.03), 4) - 0.5)), '#ffffff', 0.55 * fade(np.sin((p[:, 1] + p[:, 2]) * 34), 0.8, 0.97)), tone=0.2, edge=0.4)
    rules = [(None, ('#f2bf66',), wooden(wide=0.02, long=0.5, seed=4, dark='#b9762f', much=0.3)), (None, ('#6fe3f0',), crystal), (None, ('#7a3fa0', '#d8464f'), dict(look='rubber', by=lambda p: 0.0013 * np.sin((p[:, 1] + 0.4 * np.abs(p[:, 2])) * TAU / 0.0125), tone=0.4, k=0.002)), (None, ('#ffe27a',), shining('#fffbe0'))]
    return toy(name, more, rules=rules, detail=1.3)


def chalks(name, n):
    def dust(p, m, c):
        c = laid(c, '#ffffff', 0.4 * fade(noise(p / 0.009, 3) + 0.5 * noise(p / 0.003, 4), 0.75, 1.15))
        return warmer(c, -0.35 * (1 - fade(noise(p / 0.006, 8), 0.02, 0.2)))
    soft_ = dict(look='cloth', by=rough(0.0007, 0.008, 0, 2), tint=dust, tone=0.4, h=0.0012, edge=0.2)
    paper = dict(look='cloth', tint=lambda p, m, c: warmer(laid(c, '#ffffff', 0.9 * (1 - fade(np.abs(np.abs(p[:, 1] - 0.005) - 0.034), 0.0016, 0.0024))), 0.15 * (noise(p / 0.01, 2) - 0.5)), by=lambda p: -0.0009 * np.exp(-((np.arctan2(p[:, 2], p[:, 0]) - 1.2) / 0.03) ** 2), tone=0.5)
    return toy(name, None, rules=[(None, ('#e2616d',), paper), (lambda c: (c.hi - c.lo)[0] > 0.07, None, brushed(much=0.7) if n > 1 else soft_), (None, ('#ffe27a',), shining('#fffbe0')) if n == 3 else (lambda c: False, None, soft_), (None, None, soft_)])


def build(name):
    start = time.time()
    soft.track(f'{name}-ver02', 'weapons')
    make = MADE.get(name)
    if make:
        pieces = make()
    else:
        base, n = name.rsplit('-', 1) if name[-1].isdigit() else (name, 1)
        pieces = CAST[base](name, int(n)) if base in CAST else toy(name)
    model = Figure('weapons', f'{name}-ver02', MOULDS[name].recipe['title'] + ', ver02')
    model.line, model.pieces = 0.0036, pieces
    low = min(s.pts[:, 2].min() for g in pieces.values() for s in g)
    model.sky = {'far': 0.07, 'ground': float(low) - 0.3}
    model._skeleton, model._weigh = lambda: None, lambda *_: None
    info = model.save()
    print('BUILT', info['name'], 'size', *info['size'], 'triangles', info['triangles'], 'seconds', round(time.time() - start))


CAST = {'blaster': blasters, 'marble': marbles, 'bubble': bubbles, 'bow': bows, 'bat': bats, 'radish': radishes, 'tomato': tomatoes, 'milk': milk, 'racket': rackets, 'shuttlecock': shuttlecock, 'katana': katanas,
        'laser-lamp': lamps, 'pan': pans, 'fire-staff': fire_staffs, 'ice-staff': ice_staffs, 'slugger': sluggers, 'squirter': squirters, 'ruler': rulers, 'chalk': chalks}
MADE = {'blaster': blaster, 'marble': marble, 'bubble': bubble, 'bow': bow, 'arrow': arrow, 'bat': bat, 'radish': radish, 'tomato': tomato}

if __name__ == '__main__':
    for name in sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else MOULDS:
        build(name)
