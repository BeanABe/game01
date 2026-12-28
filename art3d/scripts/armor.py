# Author: Vu Le Minh
"""What upgrades are made of: riveted steel plates, bands, blunt cones, shields, tanks and glowing cores.
Flat things are built around the origin, facing -Y, and put in place with `at` or `Part.turn`."""
from carpentry import *  # noqa: F403
from kit import can, crystal, hoop, loft, star  # noqa: F401

STEEL, STEEL_LIGHT, STEEL_DARK, IRON = '#8a9bb0', '#b9c7d6', '#5e6e82', '#454f5e'
GOLD, GOLD_DARK, WARN, GLOW, GLOW_PALE = '#f2bb3f', '#c98a25', '#ffc93c', '#62dcff', '#d9f8ff'
RED, PINK = '#e5484d', '#ff8fb1'
TAU = 2 * math.pi
HEART = [(0, -1.0), (0.62, -0.38), (0.96, 0.2), (0.84, 0.68), (0.48, 0.84), (0.16, 0.72), (0, 0.48)]


def rivet(p, r=0.022, color=STEEL_LIGHT, bone='root'):
    return blob(p, (r, r, r), color, bone, seg=8, rows=6, outline=0.35)


def plate(w, h, color=STEEL, inner=STEEL_LIGHT, thick=0.05, cut=0.07, studs=True, trim=None, bone='root'):
    """A steel plate with cut corners, a raised middle and a rivet in every corner."""
    a, b, c = w / 2, h / 2, min(cut, w * 0.3, h * 0.3)
    ring = lambda k: [(-a + c + k, -b + k), (a - c - k, -b + k), (a - k, -b + c + k), (a - k, b - c - k), (a - c - k, b - k), (-a + c + k, b - k), (-a + k, b - c - k), (-a + k, -b + c + k)]
    m = min(w, h) * 0.17
    parts = [prism(ring(0), -thick, 0, trim or color, bone, bevel=thick * 0.25), prism(ring(m), -thick * 1.4, -thick * 0.5, inner if not trim else color, bone, bevel=thick * 0.2, outline=0.4)]
    if studs:
        e = m * 0.55 + c * 0.25
        parts += [rivet((x * (a - e), -thick, z * (b - e)), max(0.012, min(0.026, m * 0.3)), bone=bone) for x in (1, -1) for z in (1, -1)]
    return parts


def cone(p, way, r, long, color=STEEL_LIGHT, tip=WARN, bone='root'):
    """A blunt bumper: it looks fierce, but its end is round."""
    p, d = Vector(p), Vector(way).normalized()
    q = lambda t: tuple(p + d * long * t)
    side = tuple(d.orthogonal())
    return [tube([(*q(0), r), (*q(0.55), r * 0.62)], color, bone, 12, side=side, steps=1, round_ends=False, outline=0.8), tube([(*q(0.5), r * 0.64), (*q(0.85), r * 0.36)], tip, bone, 12, side=side, steps=1, outline=0.8)]


def band(y, z, r, wide, color=STEEL, bone='root', x=0.0, studs=0, out=1.12):
    """A flat ring around a barrel that points to -Y."""
    parts = [tube([(x, y + wide / 2, z, r * out), (x, y - wide / 2, z, r * out)], color, bone, 22, steps=1, round_ends=False, outline=0.8)]
    return parts + [rivet((x + r * out * math.cos(a), y, z + r * out * math.sin(a)), r * 0.13, bone=bone) for a in (TAU * (i + 0.5) / studs for i in range(studs))]


def pipe(y0, y1, z, r0, color, r1=None, x=0.0, bone='root', seg=20, outline=1.0):
    """A straight piece of barrel with flat ends."""
    return tube([(x, y0, z, r0), (x, y1, z, r1 or r0)], color, bone, seg, steps=1, round_ends=False, outline=outline)


def heart(size, color, thick=0.05, bone='root', outline=1.0):
    pts = [(x * size, z * size) for x, z in HEART + [(-x, z) for x, z in HEART[-2:0:-1]]]
    return prism(pts, -thick, 0, color, bone, bevel=min(thick * 0.35, size * 0.12), outline=outline)


def shield(size, color='#3f78c4', rim=GOLD, badge=GOLD, bone='root'):
    """A crest with a star."""
    half = [(0, -1.05), (0.42, -0.72), (0.74, -0.2), (0.8, 0.72), (0.4, 0.8), (0, 0.98)]
    out = lambda k: [(x * k * size, z * k * size) for x, z in half + [(-x, z) for x, z in half[-2:0:-1]]]
    return [prism(out(1), -0.05, 0, rim, bone, bevel=0.012), prism(out(0.8), -0.066, -0.03, color, bone, bevel=0.01, outline=0.4), star((0, -0.07, 0.02 * size), size * 0.46, badge, bone, 0.03, outline=0.5)]


def orb(p, r, color=GLOW, pale=GLOW_PALE, bone='root'):
    """A glowing ball."""
    x, y, z = p
    return [blob(p, (r, r, r), color, bone, seg=22, rows=14), blob((x - r * 0.3, y - r * 0.62, z + r * 0.42), (r * 0.42, r * 0.34, r * 0.36), pale, bone, seg=12, rows=8, outline=0)]


def gear(r, wide, color=GOLD, teeth=10, bone='root'):
    """A cog standing up, its axis along X."""
    pts = []
    for i in range(teeth * 4):
        a, k = TAU * i / (teeth * 4), r if i % 4 < 2 else r * 0.78
        pts.append((k * math.cos(a), k * math.sin(a)))
    return [prism(pts, -wide / 2, wide / 2, color, bone, bevel=0.006), can(0, 0, -wide * 0.7, wide * 0.7, r * 0.3, r * 0.3, STEEL_DARK, bone, 0.004, 14, 0.5).turn(math.pi / 2)]


def around(parts_of, n, r, z, start=0.0):
    """n copies in a circle, all looking outward."""
    return [p for i in range(n) for p in at(parts_of(i), 0, -r, z) for p in [p.turn(0, 0, TAU * i / n + start)]]
