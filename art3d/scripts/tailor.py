# Author: Vu Le Minh
"""Clothes that open at the front, wrap around or hang down: coats, vests, robes, aprons, capes, fur.

A Cut is the shape of a garment as (height, half width, half depth). Angles go around the body in
degrees: 0 is the front, 90 the left side, 180 the back.
"""
import math

from kit import DETAIL, Part, _power, fade, smooth_path, tube
from people import BODY, BP, ELBOW, SHOULDER, SIDES, WRIST, _arm_bone, body_y, mid, waist, with_legs


def spot(rx, ry, deg, p=BP):
    a = math.radians(deg)
    return rx * _power(math.sin(a), p), -ry * _power(math.cos(a), p)


def cloth(share=0.5):
    """Weights for something that hangs from the shoulders to the legs."""
    legs = with_legs(share)
    return lambda x, y, z: waist(x, y, z) if z > 0.4 else legs(x, y, z)


class Cut:
    def __init__(self, *below, top=BODY[2:], p=BP):
        """`below` are the rows under the waist; above it the garment follows the body."""
        self.rows, self.p = sorted(below) + list(top), p

    def at(self, z):
        rows = self.rows
        for (z0, a0, b0), (z1, a1, b1) in zip(rows, rows[1:]):
            if z <= z1:
                t = max(0, (z - z0) / (z1 - z0))
                return a0 + (a1 - a0) * t, b0 + (b1 - b0) * t
        return rows[-1][1:]

    def y(self, x, z):
        a, b = self.at(z)
        return -b * max(0.02, 1 - abs(x / a) ** self.p) ** (1 / self.p)

    def wrap(self, low, high, start, end, color, bone=None, lift=0.008, thick=0.01, seg=36, rows=12, outline=1.0):
        """Cloth between two heights and two angles (numbers, or functions of the height)."""
        f = lambda v, z: v(z) if callable(v) else v
        rows = max(1, round(rows * DETAIL))
        lines = []
        for i in range(rows + 1):
            z = low + (high - low) * i / rows
            a, b = self.at(z)
            lines.append((z, a + lift, b + lift, f(start, z), f(end, z)))
        return sheet(lines, color, bone or cloth(), thick, seg, outline, self.p)


def sheet(lines, color, bone, thick=0.01, seg=36, outline=1.0, p=BP):
    """A curved plate through level lines: (height, half width, half depth, first angle, last angle)."""
    n = max(1, round(seg * DETAIL))
    verts = []
    for inside in (0, thick):
        for z, a, b, s, e in lines:
            verts += [(*spot(a - inside, b - inside, s + (e - s) * i / n, p), z) for i in range(n + 1)]
    m, half = len(lines), len(lines) * (n + 1)
    at = lambda r, i: r * (n + 1) + i
    faces = []
    for r in range(m - 1):
        for i in range(n):
            q = (at(r, i), at(r, i + 1), at(r + 1, i + 1), at(r + 1, i))
            faces += [q, tuple(half + v for v in reversed(q))]
    edge = [at(0, i) for i in range(n + 1)] + [at(r, n) for r in range(1, m)] + [at(m - 1, i) for i in range(n - 1, -1, -1)] + [at(r, 0) for r in range(m - 2, 0, -1)]
    faces += [(b, a, half + a, half + b) for a, b in zip(edge, edge[1:] + edge[:1])]
    return Part(verts, faces, color, bone, outline)


def flap(points, color, bone='spine', lift=0.006, thick=0.008, front=body_y, outline=0.7):
    """A flat piece with corners (x, z) lying on the chest, such as the wing of a collar."""
    n = len(points)
    verts = [(x, front(x, z) - lift - t, z) for t in (thick, 0) for x, z in points]
    faces = [tuple(range(n)), tuple(reversed(range(n, 2 * n)))] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)]
    return Part(verts, faces, color, bone, outline)


def both(make):
    """The same thing on the left (k = 1) and on the right (k = -1)."""
    return [make(1), make(-1)]


def fur(points, color, bone, closed=True, bump=0.16, outline=0.8, seg=12):
    """A puffy edge along (x, y, z, radius) points."""
    path = smooth_path(points + points[:1] if closed else points, 4)
    path = path[:-1] if closed else path
    path[:, 3] *= [1 + bump * math.cos(i * math.pi) for i in range(len(path))]
    return tube([tuple(p) for p in path], color, bone, seg, side=(0, 0, 1), steps=0, closed=closed, outline=outline)


def fur_ring(center, rx, ry, r, color, bone, count=10, **more):
    x, y, z = center
    return fur([(x + rx * math.cos(a), y + ry * math.sin(a), z, r) for a in (2 * math.pi * i / count for i in range(count))], color, bone, **more)


def fur_cuffs(color, at=0.98, r=0.03):
    out = []
    for k, s in SIDES:
        x, y, z = mid(ELBOW, WRIST, at)
        ring = []
        for i in range(8):
            a = 2 * math.pi * i / 8
            u = 0.036 * math.cos(a) / math.sqrt(2)
            ring.append(((x + u) * k, y + 0.036 * math.sin(a), z + u, r))
        out.append(fur(ring, color, f'armLow{s}'))
    return out


def wide_sleeves(color, inside, end=0.95, wide=0.09, trim=None, drop=0.02):
    """Sleeves that open toward the hand, as on a robe."""
    parts = []
    for k, s in SIDES:
        def f(p, r, low=0.0):
            return (p[0] - low) * k, p[1], p[2] - low, r
        tip = mid(ELBOW, WRIST, end)
        parts.append(tube([f(mid(SHOULDER, ELBOW, -0.2), 0.05), f(SHOULDER, 0.06), f(mid(SHOULDER, ELBOW, 0.5), 0.062), f(ELBOW, 0.066 + (wide - 0.066) * 0.4, drop * 0.5), f(tip, wide, drop)],
                          color, _arm_bone(k, s), 20, side=(0, 1, 0), round_ends=False))
        a, b, c = (mid(ELBOW, WRIST, end + d) for d in (-0.14, 0.03, 0.06))
        if trim:
            parts.append(tube([f(a, wide * 0.99 + 0.002, drop), f(b, wide + 0.004, drop)], trim, f'armLow{s}', 20, side=(0, 1, 0), steps=2, round_ends=False))
        parts.append(tube([f(b, wide * 0.84, drop), f(c, wide * 0.84, drop)], inside, f'armLow{s}', 20, side=(0, 1, 0), steps=1, round_ends=False, outline=0))
    return parts


def rolled_sleeves(color, fold):
    """Long sleeves pushed up to the elbow."""
    parts = []
    for k, s in SIDES:
        f = lambda p, r: (p[0] * k, p[1], p[2], r)
        parts.append(tube([f(mid(SHOULDER, ELBOW, -0.2), 0.05), f(SHOULDER, 0.058), f(mid(SHOULDER, ELBOW, 0.5), 0.06), f(mid(SHOULDER, ELBOW, 0.95), 0.06)], color, _arm_bone(k, s), 18, side=(0, 1, 0), round_ends=False))
        parts.append(tube([f(mid(SHOULDER, ELBOW, 0.84), 0.066), f(mid(SHOULDER, ELBOW, 1.12), 0.064)], fold, f'armUp{s}', 18, side=(0, 1, 0), steps=2, round_ends=False))
    return parts


def bow_knot(center, color, bone, size=1.0, tails=0.09, back=1):
    """A bow with two loops and two ends. back = 1 at the back of the body, -1 at the front."""
    x, y, z = center
    s, d = size, back
    parts = []
    for k in (1, -1):
        parts.append(tube([(x, y, z, 0.012 * s), (x + 0.035 * k * s, y + 0.012 * d, z + 0.018 * s, 0.021 * s), (x + 0.066 * k * s, y + 0.008 * d, z + 0.006 * s, 0.019 * s)], color, bone, 10, 0.5, side=(0, 0, 1), outline=0.7))
        parts.append(tube([(x, y, z, 0.011 * s), (x + 0.022 * k * s, y + 0.012 * d, z - tails * 0.5, 0.014 * s), (x + 0.034 * k * s, y + 0.008 * d, z - tails, 0.017 * s)], color, bone, 10, 0.35, outline=0.7, round_ends=False))
    parts.append(tube([(x, y + 0.008 * d, z + 0.012 * s, 0.015 * s), (x, y + 0.008 * d, z - 0.012 * s, 0.015 * s)], color, bone, 10, 0.8, steps=2, outline=0.7))
    return parts


def fade_out(z, low, high):
    return 1 - fade(z, low, high)
