# Author: Vu Le Minh
"""What the food stalls are put together from: boards, roofs, curtains with pictures, lanterns and everything on a counter.

A wall is made as if it faced -Y, with its outer side at y = 0, and goes to its place with `side`. Metres."""
import math

import bpy
import numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

import things_ver02 as things
from carpentry import at, slab
from kit import Part, beam, blob, box, can, hoop, loft, prism, tube
from melt import both_of, crumbs, frame, laid, noise, rough, spots
from soft import fade, ink
from things_ver02 import STUFFS, flatten, glossy
from weapons_ver02 import year_rings

BAMBOO, STEEL, IRON, CLAY = '#c99a58', '#9aa0a6', '#4b484d', '#7c4630'


# ---- stuffs ----------------------------------------------------------------------------------------------------------

def own_tone(clay, much):
    seed = int(abs(clay.lo.sum() * 1000)) % 97
    k = 1 + much * (((seed * 0.618) % 1) - 0.5)
    return lambda p, c: c * k


def planks(d, clay, share=0.3):
    """Wood in any colour, painted or not; the grain is a deeper tone of the same colour."""
    lines = year_rings(d, 0.011, 0.32, 3)

    def tint(p, n, c):
        q = np.stack([p @ a / b for a, b in zip(frame(d), (0.03, 0.03, 0.28))], 1)
        end = fade(np.abs(n @ (np.asarray(d) / np.linalg.norm(d))), 0.6, 0.85)
        c = c * (1 - share * lines(p) * (1 - end) + 0.22 * (noise(q, 8) - 0.5))[:, None]
        return laid(c, '#fff0d8', 0.07 * fade(n[:, 2], 0.3, 1.0))
    return dict(look='cloth', by=lambda p: -0.0009 * lines(p), tint=tint, tone=0.4, edge=0.3, k=0.0015, folds=0.9), own_tone(clay, 0.16)


def kawara(d, clay):
    def tint(p, n, c):
        c = c * (0.94 + 0.22 * (noise(p / 0.05, 4) - 0.5) + 0.1 * (noise(p / 0.012, 6) - 0.5))[:, None]
        return laid(c, '#a9a6b8', 0.16 * fade(n[:, 2], 0.75, 1.0))
    return dict(look='cloth', by=rough(0.0006, 0.012), tint=tint, tone=0.2, edge=0.35, k=0.0015, all=True), own_tone(clay, 0.2)


def rock(d, clay):
    return STUFFS['stone'](d, clay, moss=False)


def paper(d, clay):
    """A paper lantern with its ribs; the light sits a little under the middle."""
    mid, half = (clay.lo + clay.hi) / 2, (clay.hi - clay.lo) / 2
    warm = clay.mean[2] < 0.3 * clay.mean[0]
    ribs = lambda p: np.cos((p[:, 2] - mid[2]) / half[2] * math.pi * 6)

    def tint(p, n, c):
        t = (p[:, 2] - mid[2]) / half[2]
        c = laid(c, '#ffb14e' if warm else '#fff6cf', (0.85 if warm else 0.7) * np.exp(-((t + 0.25) / 0.5) ** 2) * fade(np.abs(n[:, 1]) + 0.5 * np.abs(n[:, 0]), 0.3, 1.0))
        return c * (1 - 0.16 * fade(ribs(p), 0.55, 1.0))[:, None]
    return dict(look='glow', by=lambda p: 0.0011 * ribs(p), tint=tint, tone=0.2, folds=0.4, shade=0.5, k=0.002), None


def baked(d, clay):
    def tint(p, n, c):
        c = laid(c, '#a8551c', 0.4 * fade(noise(p / 0.05, 2) + 0.4 * noise(p / 0.015, 3), 0.8, 1.2) + 0.2 * fade(-n[:, 2], 0.0, 0.9))
        return laid(c, '#ffe09a', 0.25 * fade(n[:, 2] - 0.5 * n[:, 1], 0.6, 1.3))
    return dict(look='skin', by=rough(0.0009, 0.012), tint=tint, tone=0.6, edge=0.4, k=0.003), None


def rice(d, clay):
    return dict(look='cloth', by=crumbs(0.0062, 0.0014), tint=lambda p, n, c: laid(c, '#ffffff', 0.3 * fade(n[:, 2], 0.2, 1.0)), tone=0.4, k=0.002), None


def straw(d, clay):
    def by(p):
        a = np.arctan2(p[:, 1] - (clay.lo[1] + clay.hi[1]) / 2, p[:, 0] - (clay.lo[0] + clay.hi[0]) / 2) * 16
        return 0.0022 * np.sin(a) * np.sin(p[:, 2] * math.pi / 0.014)
    return dict(look='cloth', by=by, tint=lambda p, n, c: c * (1 + 60 * by(p))[:, None], tone=0.6, edge=0.4, k=0.002), None


def ember(d, clay):
    def tint(p, n, c):
        s = noise(p / 0.018, 4)
        return laid(laid(c, '#ff5a1e', fade(s, 0.35, 0.6)), '#ffd257', fade(s, 0.62, 0.85))
    return dict(look='glow', by=crumbs(0.014, 0.004), tint=tint, tone=0.2, folds=0.6, shade=0.5, k=0.003), None


def plain(d, clay):
    """Paint without shine."""
    return dict(look='cloth', tint=lambda p, n, c: c * (0.97 + 0.12 * (noise(p / 0.05, 4) - 0.5))[:, None], by=rough(0.0004, 0.02), tone=0.5, edge=0.35, k=0.002), None


STUFFS.update(planks=planks, kawara=kawara, rock=rock, paper=paper, baked=baked, rice=rice, straw=straw, ember=ember, plain=plain)


def of(stuff, *parts):
    out = flatten(parts)
    for p in out:
        p.stuff = stuff
    return out


def side(parts, which, w, d):
    """To the front, back, left (-X) or right (+X) of a house of w by d."""
    x, y, turn = {'front': (0, -d / 2, 0), 'back': (0, d / 2, 180), 'left': (-w / 2, 0, -90), 'right': (w / 2, 0, 90)}[which]
    return at(flatten(parts), x, y, 0, turn)


# ---- sheets ----------------------------------------------------------------------------------------------------------

def plate(at_, nu, nv, thick, color, outline=0.7):
    """A bent sheet: at_(s, t) gives its upper side; it is `thick` downwards. s x t looks outwards."""
    top = np.array([[at_(i / nu, j / nv) for i in range(nu + 1)] for j in range(nv + 1)], float)
    du, dv = np.gradient(top, axis=1), np.gradient(top, axis=0)
    n = np.cross(du, dv)
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    k, m = nu + 1, (nu + 1) * (nv + 1)
    verts = np.concatenate([top.reshape(-1, 3), (top - n * thick).reshape(-1, 3)])
    grid = [(j * k + i, j * k + i + 1, (j + 1) * k + i + 1, (j + 1) * k + i) for j in range(nv) for i in range(nu)]
    rim = list(range(k)) + [j * k + nu for j in range(1, nv + 1)] + [nv * k + i for i in range(nu - 1, -1, -1)] + [j * k for j in range(nv - 1, 0, -1)]
    return Part(verts, grid + [tuple(m + i for i in reversed(f)) for f in grid] + [(m + i, m + j, j, i) for i, j in zip(rim, rim[1:] + rim[:1])], color, outline=outline)


def smooth(points, steps=4):
    """A closed curve through the points."""
    p, out = np.array(points, float), []
    for i in range(len(p)):
        a, b, c, d = (p[(i + k) % len(p)] for k in (-1, 0, 1, 2))
        for s in range(steps):
            t = s / steps
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return [tuple(q) for q in out]


def inside(pts, loops):
    odd = np.zeros(len(pts), bool)
    for loop in loops:
        a = np.array(loop, float)
        b = np.roll(a, -1, 0)
        for (x0, y0), (x1, y1) in zip(a, b):
            if y0 != y1:
                odd ^= ((y0 > pts[:, 1]) != (y1 > pts[:, 1])) & (pts[:, 0] < (x1 - x0) * (pts[:, 1] - y0) / (y1 - y0) + x0)
    return odd


def fill(*loops, step=0.03):
    """A flat shape from its outlines (inner ones are holes): (points, faces)."""
    pts, edges = [], []
    for loop in loops:
        k = len(pts)
        pts += [tuple(p) for p in loop]
        edges += [(k + i, k + (i + 1) % len(loop)) for i in range(len(loop))]
    rim = np.array(pts)
    lo, hi = rim.min(0), rim.max(0)
    g = np.stack(np.meshgrid(np.arange(lo[0], hi[0], step), np.arange(lo[1], hi[1], step)), -1).reshape(-1, 2)
    if len(g):
        g = g[inside(g, loops)]
        if len(g):
            g = g[np.sqrt(((g[:, None] - rim[None]) ** 2).sum(2)).min(1) > step * 0.45]
    v, _, f, *_ = delaunay_2d_cdt([Vector(p) for p in pts] + [Vector(p) for p in g.tolist()], edges, [], 0, 1e-6)
    v = np.array([tuple(p) for p in v])
    f = [tuple(t) for t in f]
    keep = inside(np.array([v[list(t)].mean(0) for t in f]), loops)
    f = [t for t, k in zip(f, keep) if k]
    return v, [t if np.cross(v[t[1]] - v[t[0]], v[t[2]] - v[t[0]]) > 0 else t[::-1] for t in f]


def stroke(path, wide):
    """A line of the brush; `wide` is a number or one for each point."""
    p = np.array(path, float)
    w = np.broadcast_to(np.array(wide, float), (len(p),))
    d = np.gradient(p, axis=0)
    d /= np.maximum(np.linalg.norm(d, axis=1), 1e-9)[:, None]
    n = np.stack([-d[:, 1], d[:, 0]], 1) * w[:, None] / 2
    v = np.concatenate([p - n, p + n])
    m = len(p)
    return v, [(i, i + 1, m + i + 1, m + i) for i in range(m - 1)]


def circle(x, z, r, n=18, rz=None):
    return [(x + r * math.cos(2 * math.pi * i / n), z + (rz or r) * math.sin(2 * math.pi * i / n)) for i in range(n)]


def picture(shapes, place, stuff='plain'):
    """Flat shapes [(colour, (points, faces))] on a surface; place(u, v, lift) gives the point in space."""
    out = []
    for i, (color, (v, f)) in enumerate(shapes):
        part = Part([place(x, z, 0.004 + 0.0012 * i) for x, z in v], f, color, outline=0.0)
        part.open, part.stuff = True, stuff
        out.append(part)
    return out


def moved(shapes, x=0.0, z=0.0, k=1.0, turn=0.0):
    c, s = math.cos(turn), math.sin(turn)
    m = np.array(((c, s), (-s, c))) * k
    return [(color, (np.asarray(v) @ m + (x, z), f)) for color, (v, f) in shapes]


# ---- pictures ----------------------------------------------------------------------------------------------------------

def waves(color, size=0.2, thick=0.016, third=True):
    """Two fans of waves and one behind them; `size` is half of the whole width."""
    r = size * 0.62
    fans = [(-size * 0.42, 0.0), (size * 0.42, 0.0)] + ([(0.0, r * 0.62)] if third else [])
    out = []
    for i, (cx, cz) in enumerate(fans):
        for k in (1.0, 0.7, 0.4):
            run = []
            for j in range(37):
                a = math.pi * j / 36
                p = (cx + r * k * math.cos(a), cz + r * k * math.sin(a))
                hidden = any(math.hypot(p[0] - x, p[1] - z) < r * 1.12 and p[1] >= z for x, z in fans[:2 if i == 2 else i])
                if hidden or p[1] < -1e-6:
                    if len(run) > 2:
                        out.append((color, stroke(run, thick)))
                    run = []
                else:
                    run.append(p)
            if len(run) > 2:
                out.append((color, stroke(run, thick)))
    return moved(out, 0, -r * 0.7)


def blossom(color, r=0.08, heart=None):
    out = []
    for i in range(5):
        a = math.radians(72 * i)
        petal = smooth([(0.0, 0.1), (0.3, 0.42), (0.3, 0.82), (0.12, 1.0), (0.0, 0.86), (-0.12, 1.0), (-0.3, 0.82), (-0.3, 0.42)], 3)
        out += moved([(color, fill([(x * r, z * r) for x, z in petal]))], turn=a)
        if heart:
            out += moved([(heart, stroke([(0, 0.12 * r), (0, 0.5 * r)], 0.07 * r))], turn=a)
    return out


def octopus_mark(color, r=0.08):
    out = [(color, fill([(x * r, z * r) for x, z in smooth([(-0.62, 0.05), (-0.7, 0.5), (-0.4, 0.95), (0.0, 1.05), (0.4, 0.95), (0.7, 0.5), (0.62, 0.05), (0.3, -0.25), (-0.3, -0.25)])]))]
    for k in (1, -1):
        for legs in ([(0.45, 0.0), (0.8, -0.2), (1.0, -0.1), (1.05, 0.1)], [(0.3, -0.15), (0.55, -0.55), (0.75, -0.6)], [(0.1, -0.15), (0.2, -0.65), (0.3, -0.8)]):
            q = np.array(legs)
            t = np.linspace(0, len(q) - 1, 9)
            path = np.stack([np.interp(t, range(len(q)), q[:, 0]) * k, np.interp(t, range(len(q)), q[:, 1])], 1) * r
            out.append((color, stroke(path, np.linspace(0.3, 0.16, 9) * r)))
    return out


HEN = [(-0.5, 0.62), (-0.62, 0.5), (-0.78, 0.42), (-0.6, 0.34), (-0.58, 0.05), (-0.55, -0.35), (-0.25, -0.68), (0.2, -0.7), (0.55, -0.4), (0.75, 0.05), (0.98, 0.5), (0.72, 0.62), (0.5, 0.4), (0.3, 0.12), (0.0, 0.08), (-0.14, 0.3), (-0.2, 0.62), (-0.35, 0.72)]


def hen(color, r=0.1):
    body = smooth([(x * r, z * r) for x, z in HEN], 3)
    if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(body, body[1:] + body[:1])) < 0:
        body = body[::-1]
    out = [(color, fill(body))] + [(color, fill(circle(x * r, z * r, 0.13 * r, 10))) for x, z in ((-0.48, 0.76), (-0.34, 0.86), (-0.2, 0.78))]
    return out + [(color, stroke([(x * r, -0.62 * r), (x * r, -0.95 * r), ((x - 0.2) * r, -1.0 * r)], 0.07 * r)) for x in (-0.12, 0.18)]


def skewer_mark(colors, r=0.05, stick=None, turn=0.5, gap=1.7, long=1.6):
    n = len(colors)
    out = [(stick or colors[0], stroke([(-(n / 2) * gap * r - r * (long - 1), 0), ((n / 2) * gap * r + r * long * 0.7, 0)], r * 0.22))]
    return moved(out + [(c, fill(circle((i - (n - 1) / 2) * gap * r, 0, r))) for i, c in enumerate(colors)], turn=-turn)


def rice_ball(r=0.13, white='#fbf6ea', nori='#2f3a55'):
    tri = smooth([(0.0, 1.0), (0.28, 0.86), (0.92, -0.45), (0.8, -0.78), (0.4, -0.85), (-0.4, -0.85), (-0.8, -0.78), (-0.92, -0.45), (-0.28, 0.86)], 3)
    leaf = [(-0.4, -0.9), (0.4, -0.9), (0.42, -0.1), (-0.42, -0.1)]
    return [(white, fill([(x * r, z * r) for x, z in reversed(tri)])), (nori, fill([(x * r, z * r) for x, z in leaf]))]


FISH = [(-1.0, -0.02), (-0.86, 0.26), (-0.5, 0.5), (-0.05, 0.52), (0.35, 0.3), (0.62, 0.12), (0.98, 0.42), (1.02, 0.38), (0.86, 0.0), (1.02, -0.4), (0.96, -0.42), (0.62, -0.14), (0.3, -0.36), (-0.1, -0.52), (-0.55, -0.46), (-0.86, -0.26)]
FINS = [[(-0.35, 0.45), (-0.15, 0.72), (0.2, 0.68), (0.38, 0.3), (0.0, 0.4)], [(-0.45, -0.42), (-0.3, -0.7), (0.0, -0.66), (0.02, -0.42)]]


def ccw(loop):
    return loop if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(loop, loop[1:] + loop[:1])) > 0 else loop[::-1]


def arcs_of(r, wide, rows=((-0.3, 4), (-0.08, 4), (0.14, 3), (0.34, 2))):
    """The scales of a fish."""
    out = []
    for i, (x, n) in enumerate(rows):
        for j in range(n):
            z = (j - (n - 1) / 2) * 0.22
            out.append(([((x + 0.13 * math.cos(a)) * r, (z + 0.12 * math.sin(a)) * r) for a in np.linspace(-1.35, 1.35, 7)], wide))
    return out


def fish_mark(color, ground, r=0.14):
    s = lambda loop: ccw(smooth([(x * r, z * r) for x, z in loop], 3))
    out = [(color, fill(s(FISH)))] + [(color, fill(s(f))) for f in FINS]
    out += [(ground, stroke(path, w)) for path, w in arcs_of(r, 0.045 * r)]
    out += [(ground, stroke([((-0.5 + 0.1 * math.cos(a)) * r, 0.42 * math.sin(a) * r) for a in np.linspace(-1.2, 1.2, 9)], 0.05 * r))]
    return out + [(ground, fill(circle(-0.68 * r, 0.12 * r, 0.075 * r, 10)))]


def sweet_potato(r=0.15):
    skin = smooth([(-0.95, -0.5), (-0.5, -0.62), (0.1, -0.6), (0.7, -0.3), (0.95, 0.15), (0.85, 0.42), (0.45, 0.35), (-0.3, -0.05)], 3)
    flesh = smooth([(-0.98, -0.42), (-0.6, -0.2), (-0.1, 0.12), (0.4, 0.5), (0.72, 0.52), (0.66, 0.22), (0.2, -0.15), (-0.45, -0.42)], 3)
    s = lambda loop: ccw([(x * r, z * r) for x, z in loop])
    steam = [('#f7c983', stroke([((x + 0.08 * math.sin(6 * t)) * r, (0.62 + 0.55 * t) * r) for t in np.linspace(0, 1, 9)], 0.08 * r)) for x in (-0.25, 0.05, 0.35)]
    return [('#7d2f45', fill(s(skin))), ('#f2a93b', fill(s(flesh)))] + steam


def flower_mark(color='#4d74b5', r=0.05, n=6):
    out = [(color, fill(circle(0, 0, 0.18 * r, 8)))]
    for i in range(n):
        out += moved([(color, fill(circle(0, 0.62 * r, 0.22 * r, 10, 0.36 * r)))], turn=2 * math.pi * i / n)
    return out


def snowflake(color='#ffffff', r=0.05):
    out = []
    for i in range(6):
        arm = [stroke([(0, 0), (0, r)], 0.13 * r), stroke([(-0.28 * r, 0.85 * r), (0, 0.55 * r)], 0.11 * r), stroke([(0, 0.55 * r), (0.28 * r, 0.85 * r)], 0.11 * r)]
        out += moved([(color, a) for a in arm], turn=math.pi / 3 * i)
    return out


def written(sign, color, high, fonts=('C:/Windows/Fonts/UDDigiKyokashoN-B.ttc', 'C:/Windows/Fonts/yumindb.ttf', 'C:/Windows/Fonts/msmincho.ttc', 'C:/Windows/Fonts/YuGothB.ttc', 'C:/Windows/Fonts/msgothic.ttc')):
    """A sign of writing as a flat shape."""
    curve = bpy.data.curves.new('sign', 'FONT')
    for f in fonts:
        try:
            curve.font = bpy.data.fonts.load(f)
            break
        except RuntimeError:
            continue
    curve.body, curve.resolution_u = sign, 3
    o = bpy.data.objects.new('sign', curve)
    bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    mesh = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    v = np.array([q.co[:2] for q in mesh.vertices])
    f = [tuple(q.vertices) for q in mesh.polygons]
    bpy.data.objects.remove(o)
    lo, hi = v.min(0), v.max(0)
    v = (v - (lo + hi) / 2) * high / (hi[1] - lo[1])
    f = [t if sum(v[a][0] * v[b][1] - v[b][0] * v[a][1] for a, b in zip(t, t[1:] + t[:1])) > 0 else t[::-1] for t in f]
    return [(color, (v, f))]


# ---- wood --------------------------------------------------------------------------------------------------------------

def boards(x0, x1, z0, z1, color, wide=0.2, thick=0.05, stuff='planks', top=None):
    """Upright boards; `top` tells how high they go at x (under a roof)."""
    n = max(1, round((x1 - x0) / wide))
    out = []
    for i in range(n):
        a, b = x0 + (x1 - x0) * i / n + 0.003, x0 + (x1 - x0) * (i + 1) / n - 0.003
        if top is None:
            pts = [(a, z0), (b, z0), (b, z1), (a, z1)]
        else:
            m = [(0.0, top(0.0))] if a < -0.01 and b > 0.01 else []
            pts = [(a, z0), (b, z0), (b, top(b))] + m + [(a, top(a))]
            if min(top(a), top(b)) < z0 + 0.03:
                continue
        out.append(prism(pts, 0, thick, color, bevel=0.009, outline=0.5))
    zz = (z1, z1) if top is None else (top(x0 + 0.02), top(x1 - 0.02))
    if min(zz) > z0 + 0.03:  # a deeper sheet behind them, so that nobody looks through the gaps
        m = [(0.0, top(0.0) - 0.01)] if top and x0 < -0.01 < 0.01 < x1 else []
        back = [(x0 + 0.004, z0 + 0.004), (x1 - 0.004, z0 + 0.004), (x1 - 0.004, zz[1] - 0.01)] + m + [(x0 + 0.004, zz[0] - 0.01)]
        out.append(prism(back, thick * 0.45, thick * 0.8, deeper(color), bevel=0, outline=0))
    return of(stuff, out)


def deeper(color, k=0.62):
    return '#' + ''.join(f'{int(int(color[i:i + 2], 16) * k):02x}' for i in (1, 3, 5))


def wall(x0, x1, z0, z1, color, stuff='plaster', thick=0.05, top=None):
    n = 1 if top is None else 2
    return boards(x0, x1, z0, z1, color, (x1 - x0) / n, thick, stuff, top) if n == 1 else of(stuff, prism([(x0, z0), (x1, z0), (x1, top(x1)), (0, top(0)), (x0, top(x0))], 0, thick, color, bevel=0.006, outline=0.4))


def rail(x0, x1, z, high, color, proud=0.025, deep=0.09):
    return of('planks', box(((x0 + x1) / 2, deep / 2 - proud, z), (x1 - x0, deep, high), color, bevel=0.014, outline=0.8))


def posts(w, d, high, size, color, foot, foot_size=0.27, foot_high=0.2, stuff='rock', skip=()):
    out = []
    for i, (x, y) in enumerate(((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))):
        out += of('planks', box((x, y, high / 2 + 0.02), (size, size, high - 0.04), color, bevel=0.018))
        if foot and i not in skip:
            out += of(stuff, box((x, y, foot_high / 2), (foot_size, foot_size, foot_high), foot, bevel=0.028))
    return out


def lattice(x, z, w, h, cols, rows, frame_, paper_='#f6e3b6', lit=True, line=0.05, bar=0.022):
    # the paper stands a little in front of the wall, or its boards would hide it
    out = of('lamp' if lit else 'plain', box((x, -0.002, z), (w, 0.03, h), paper_, bevel=0.003, outline=0))
    out += of('planks', [box((x, -0.015, z + k * h / 2), (w + 2 * line, 0.08, line), frame_, bevel=0.01, outline=0.8) for k in (1, -1)])
    out += of('planks', [box((x + k * w / 2, -0.015, z), (line, 0.075, h), frame_, bevel=0.01, outline=0.8) for k in (1, -1)])
    out += of('planks', [box((x + w * (i / cols - 0.5), -0.016, z), (bar, 0.035, h), frame_, bevel=0.005, outline=0.4) for i in range(1, cols)])
    return out + of('planks', [box((x, -0.018, z + h * (i / rows - 0.5)), (w, 0.035, bar), frame_, bevel=0.005, outline=0.4) for i in range(1, rows)])


def bracket(x, y0, y1, z, high, color, wide=0.1):
    """Under a counter: from the wall at y1 forward to y0, z is its upper side."""
    pts = [(y1, z - high), (y1, z), (y0, z), (y0, z - 0.07), (y0 + (y1 - y0) * 0.45, z - 0.1), (y0 + (y1 - y0) * 0.72, z - high * 0.55), (y1 - 0.05, z - high)]
    part = prism(ccw(pts), -wide / 2, wide / 2, color, bevel=0.012)
    v = part.verts.copy()
    part.verts = np.stack([x - v[:, 1], v[:, 0], v[:, 2]], 1)
    return of('planks', part)


# ---- roofs: the ridge runs along x, the middle is at the origin, turn them for a gable at the front ----------------------

class Slope:
    """The front half of a roof, from the eave (t = 0) to the ridge (t = 1). `hollow` bends it like an old temple."""

    def __init__(self, half, eave, ridge, hollow=0.0):
        self.half, self.eave, self.ridge, self.hollow = half, eave, ridge, hollow

    def z(self, y):
        """How high the roof is at the distance y from the middle."""
        t = 1 - abs(y) / self.half
        return self.eave + (self.ridge - self.eave) * ((1 - self.hollow) * t + self.hollow * t * t)

    def at(self, t, up=0.0):
        y = -self.half * (1 - t)
        e = 1e-3
        a, b = np.array((y, self.z(y))), np.array((y + e, self.z(y + e) if y + e < 0 else 2 * self.z(y) - self.z(y - e)))
        d = (b - a) / np.linalg.norm(b - a)
        return a + np.array((-d[1], d[0])) * up


def both(parts):
    """The front half and, turned around, the back half."""
    out = flatten(parts)
    return out + at([Same(p) for p in out], turn=180)


def Same(p):
    q = Part(p.verts.copy(), p.faces, p.colors[0], p.bone, p.outline)
    q.colors, q.stuff, q.open = list(p.colors), getattr(p, 'stuff', None), p.open
    return q


def strip(s, x0, x1, t0, t1, thick, color, up0=0.0, up1=0.0, n=8, nx=1):
    """A bent board on the slope between x0 and x1; up is how far its upper side lies above the slope at both ends."""
    def p(a, b):
        y, z = s.at(t0 + (t1 - t0) * b, up0 + (up1 - up0) * b)
        return x0 + (x1 - x0) * a, y, z
    return plate(p, nx, n, thick, color)


def plank_roof(s, half_x, color, wide=0.3, courses=1, thick=0.06):
    n, rnd, out = max(1, round(2 * half_x / wide)), np.random.default_rng(5), []
    for c in range(courses):
        shift = 0.5 * (c % 2)
        cuts = sorted({-half_x, half_x, *(-half_x + 2 * half_x * (i + shift) / n for i in range(n) if 0 < i + shift < n)})
        for a, b in zip(cuts, cuts[1:]):
            up = rnd.uniform(-0.006, 0.008)
            out.append(strip(s, a + 0.003, b - 0.003, c / courses - (0.03 if c else 0), (c + 1) / courses, thick, color, 0.03 + up + 0.03 * (courses > 1), 0.03 + up, 8))
    return both(of('planks', out))


def tile_roof(s, half_x, color, cols=7, rows=4, r=0.055, edge=1.45):
    """Flat tiles that hang down a little and round ones over their seams; the last ones at both ends are thicker."""
    out = []
    xs = [-half_x + 2 * half_x * i / cols for i in range(cols + 1)]
    for k in range(rows):
        t0, t1 = k / rows, (k + 1) / rows
        for a, b in zip(xs, xs[1:]):
            def pan(u, v, a=a, b=b):
                sag = 0.03 * (1 - (2 * u - 1) ** 2)
                y, z = s.at(t0 + (t1 + 0.03 - t0) * v - 0.1 / rows * (1 - (2 * u - 1) ** 2) * (1 - v), 0.05 * (1 - v) + 0.012 - 0.5 * sag)
                return a + (b - a) * u, y, z
            out.append(plate(pan, 6, 2, 0.036, color, 0.5))
        for i, x in enumerate(xs):
            q = r * (edge if i in (0, cols) else 1)
            a, b = s.at(t0 - 0.03, 0.05), s.at(t1 + 0.02, 0.035)
            out.append(tube([(x, a[0], a[1], q * 1.1), (x, *(a * 0.86 + b * 0.14), q * 1.1), (x, *(a * 0.84 + b * 0.16), q), (x, b[0], b[1], q * 0.94)], color, seg=16, steps=0, round_ends=False, outline=0.7))
    return both(of('kawara', out))


def shingle_roof(s, half_x, color, rows=3, wide=0.42, seed=2):
    rnd, out = np.random.default_rng(seed), []
    for k in range(rows):
        x = -half_x
        while x < half_x - 0.01:
            b = min(half_x, x + wide * rnd.uniform(0.7, 1.25))
            b = half_x if half_x - b < 0.16 else b
            up = rnd.uniform(-0.004, 0.006)
            out.append(strip(s, x + 0.003, b - 0.003, k / rows - (0.03 if k else 0), (k + 1) / rows, 0.045, color, 0.07 + up, 0.03 + up, 3))
            x = b
    return both(of('planks', out))


def verge(s, x, wide, thick, color, under=0.03, stuff='planks', t0=-0.02, ends=None):
    """The board along the slope at the end of a roof; `under` puts it lower. `ends`: the colour of its lowest part."""
    out = of(stuff, strip(s, x - wide / 2, x + wide / 2, t0, 1.0, thick, color, -under, -under, 10))
    if ends:
        out += of(stuff, strip(s, x - wide / 2 - 0.012, x + wide / 2 + 0.012, t0 - 0.02, 0.2, thick + 0.024, ends, 0.012 - under, 0.012 - under, 3))
    return both(out)


def ridge(half_x, z, r, color, cap=1.5, long=0.2, stuff='kawara', bands=0, square=False, cap_color=None, sag=0.0):
    cap_color = cap_color or color
    if square:
        out = [box((0, 0, z), (2 * half_x, 2 * r, 2 * r), color, bevel=0.03)] + [box((k * half_x, 0, z + 0.02), (long, 2 * r * cap, 2 * r * cap), cap_color, bevel=0.045) for k in (1, -1)]
        return of(stuff, out)
    x = np.linspace(-half_x, half_x, 7)
    out = [tube([(a, 0, z + sag * (a / half_x) ** 2, r) for a in x], color, seg=20, steps=1, round_ends=False, side=(0, 1, 0))]
    out += [tube([(k * (half_x - long / 2), 0, z + sag, r * cap), (k * (half_x + long / 2), 0, z + sag, r * cap)], cap_color, seg=22, steps=0, round_ends=False) for k in (1, -1)]
    out += [tube([(a - 0.025, 0, z + sag * (a / half_x) ** 2, r * 1.1), (a + 0.025, 0, z + sag * (a / half_x) ** 2, r * 1.1)], color, seg=20, steps=0, round_ends=False, outline=0.5) for a in np.linspace(-half_x, half_x, bands + 2)[1:-1]]
    return of(stuff, out)


def cloth_roof(s, half_x, color, thick=0.03, flap=0.0, tongues=5, wavy=0.012):
    def p(a, b):
        x = -half_x + 2 * half_x * a
        y, z = s.at(b, 0.03 + wavy * math.sin(a * 17) * math.sin(math.pi * b))
        return x, y, z
    out = [plate(p, 24, 8, thick, color)]
    if flap:
        y0, z0 = s.at(0.0, 0.03)
        for i in range(tongues):
            a, b = -half_x + 2 * half_x * i / tongues, -half_x + 2 * half_x * (i + 1) / tongues

            def q(u, v, a=a, b=b):
                drop = flap * (1 - v) * (1 - 0.18 * abs(2 * u - 1) ** 4)
                return a + 0.008 + (b - a - 0.016) * u, y0 - 0.05 * math.sin(math.pi * 0.5 * (1 - v)) - 0.012 * math.cos(2 * math.pi * u) * (1 - v), z0 - drop
            out.append(plate(q, 8, 4, thick, color))
    return both(of('cloth', out))


# ---- curtains and lanterns ----------------------------------------------------------------------------------------------

def curtain(x0, x1, z, drop, widths, color, pictures=(), y=0.0, pole=BAMBOO, pole_r=0.022, loops=None, loop=0.07, over=0.05, wave=0.014, thick=0.013):
    """Panels on a pole at height z, in front of y. `pictures`: for each panel shapes around its middle, or None."""
    total, x, out = sum(widths), x0, []
    if pole:
        out += of('planks', tube([(x0 - over, y, z, pole_r), (x1 + over, y, z, pole_r)], pole, seg=12, steps=1, round_ends=False))
    top = z - (pole_r + 0.018 if loops else 0.0)
    for i, w in enumerate(widths):
        a, b = x + 0.006, x + (x1 - x0) * w / total - 0.006
        x += (x1 - x0) * w / total

        def cloth(u, v, lift=0.0, a=a, b=b, i=i):  # u, v from 0 to 1, from the lower left corner
            f = wave * math.sin(2.1 * math.pi * u + 1.3 * i) * (1.1 - v) + 0.02 * (1 - v)
            return a + (b - a) * u + (0.5 - u) * 0.02 * v, y - 0.012 - f - lift, top - drop * (1 - v) * (1 + 0.012 * math.cos(2 * math.pi * u))
        out += of('cloth', plate(cloth, 12, 6, thick, color))
        if i < len(pictures) and pictures[i]:
            out += picture(pictures[i], lambda px, pz, lift, a=a, b=b, f=cloth: f(0.5 + px / (b - a), 0.5 + pz / drop, lift))
    if loops:
        cuts = np.cumsum([0, *widths]) / total
        for c in cuts:
            q = min(max(x0 + (x1 - x0) * c, x0 + loop / 2), x1 - loop / 2)
            out += of('cloth', box((q, y - 0.004, z - 0.012), (loop, 2 * pole_r + 0.03, 2 * pole_r + 0.05), loops, bevel=0.012, outline=0.6))
    return out


def lantern(x, y, z, r=0.16, high=0.42, color='#fbe6b4', marks=(), cap='#3d332f', bands=None, hang=0.1, hook='#3d332f'):
    """Hangs from (x, y, z)."""
    top = z - hang
    mid = top - 0.03 - high / 2
    wide = lambda v: r * (1 - 0.36 * abs(v / (high / 2)) ** 3)
    v = np.linspace(-1, 1, 11) * high / 2
    body = loft([(mid + q, x, y, wide(q), wide(q)) for q in v], color, seg=30, outline=0.7)
    if bands:
        body.colors = [bands if abs(body.verts[list(f)].mean(0)[2] - mid) > high * 0.3 else color for f in body.faces]
    out = of('paper', body)
    out += of('plain', [can(x, y, mid + k * (high / 2 + 0.012) - 0.025, mid + k * (high / 2 + 0.012) + 0.025, r * 0.72, r * 0.72, cap, bevel=0.01, seg=26) for k in (1, -1)])
    out += of('plain', tube([(x, y, top + 0.03, 0.009), (x, y, z + 0.01, 0.009)], hook, seg=8, steps=1, outline=0.5))
    out += of('plain', hoop((x, y, top + 0.045), 0.026, 0.008, hook, axis='y', outline=0.5, seg=14))

    def place(u, w, lift):
        q = wide(w) + lift * 1.3
        a = u / r
        return x + q * math.sin(a), y - q * math.cos(a), mid + w
    return out + picture(marks, place)


# ---- on the counter: every thing stands at the origin -----------------------------------------------------------------------

def bowl(r=0.1, high=0.085, color='#f4efe4', band=None, inner=None, foot=True):
    pts = [(0.0, 0.5), (0.12, 0.62), (0.45, 0.88), (0.8, 0.98), (1.0, 1.0)]
    out = [loft([(high * t, 0, 0, r * k, r * k) for t, k in pts] + [(high * 1.0, 0, 0, r * 0.9, r * 0.9), (high * 0.72, 0, 0, r * 0.75, r * 0.75)], color, seg=30, outline=0.8)]
    if foot:
        out.append(can(0, 0, -0.012, 0.012, r * 0.52, r * 0.52, color, bevel=0.005, seg=20, outline=0.6))
    for t in (band or {}).items():
        z, c = t
        k = np.interp(z, [p[0] for p in pts], [p[1] for p in pts])
        out.append(hoop((0, 0, high * z), r * k, 0.0055, c, flat=1.0, outline=0, seg=30))
    out = of('lacquer', out)
    if inner:
        out += of('plain', blob((0, 0, high * 0.86), (r * 0.88, r * 0.88, 0.02), inner, outline=0.4))
    return at(out, z=0.012)


def pile_of(make, n, step):
    return [p for i in range(n) for p in at(make(), z=i * step)]


def chopsticks(r=0.045, high=0.13, color=BAMBOO, n=9, long=0.2, sticks='#e9c486', stuff='planks'):
    out = of(stuff, can(0, 0, 0, high, r, r, color, bevel=0.008, seg=20))
    out += of('dark', can(0, 0, high - 0.012, high + 0.002, r * 0.8, r * 0.8, '#5a3c28', seg=16, outline=0))
    for i in range(n):
        a, q = 2.4 * i, r * 0.72 * math.sqrt((i + 0.5) / n)
        out += of('planks', tube([(q * math.cos(a), q * math.sin(a), high * 0.6, 0.0085), (1.55 * q * math.cos(a), 1.55 * q * math.sin(a), long + 0.012 * math.sin(5 * i), 0.0085)], sticks, seg=8, steps=1, round_ends=False, outline=0.5))
    return out


def jar(r=0.05, high=0.1, color=CLAY, lid=None, drip=None, marks=(), knob=True):
    s = [(0, 0.72), (0.12, 0.9), (0.45, 1.0), (0.75, 0.94), (0.9, 0.72), (1.0, 0.72)]
    out = of('lacquer', loft([(high * t, 0, 0, r * k, r * k) for t, k in s], color, seg=26))
    if drip:
        ring = [(0.76 * r * 1.36 * math.cos(a), 0.76 * r * 1.36 * math.sin(a), high * (0.76 + 0.07 * math.sin(6 * a)), 0.13 * r) for a in np.linspace(0, 2 * math.pi, 30, endpoint=False)]
        out += of('lacquer', tube(ring, drip, seg=10, flat=1.0, steps=0, closed=True, outline=0.4), can(0, 0, high * 0.84, high * 1.02, r * 0.92, r * 0.8, drip, bevel=0.006, seg=24, outline=0.6))
    if lid:
        out += of('lacquer', loft([(high * 0.98, 0, 0, r * 0.82, r * 0.82), (high * 1.08, 0, 0, r * 0.84, r * 0.84), (high * 1.2, 0, 0, r * 0.4, r * 0.4)], lid, seg=24))
        if knob:
            out += of('lacquer', blob((0, 0, high * 1.27), (r * 0.26, r * 0.26, r * 0.24), lid, seg=14))

    def place(u, v, lift):
        q = r * float(np.interp(v / high, [t for t, _ in s], [k for _, k in s])) + lift
        return q * math.sin(u / r), -q * math.cos(u / r), v
    return out + picture(moved(marks, 0, high * 0.5) if marks else (), place)


def steamer(r=0.13, tiers=2, high=0.08, color='#c98f4e'):
    out = []
    for i in range(tiers):
        out += of('planks', can(0, 0, i * high, (i + 1) * high - 0.004, r, r, color, bevel=0.008, seg=32))
        out += of('planks', [hoop((0, 0, (i + q) * high), r * 1.012, 0.009, '#a8703a', outline=0.4, seg=32) for q in (0.2, 0.8)])
    z = tiers * high
    out += of('planks', can(0, 0, z, z + 0.035, r * 1.04, r * 1.0, color, bevel=0.01, seg=32), box((0, 0, z + 0.045), (r * 0.7, 0.03, 0.025), '#a8703a', bevel=0.008))
    return out


def tub(r=0.14, high=0.13, color='#b9753c', hoops='#8d5a30', lid=True, stuff='planks', inner='#5a3c28'):
    out = []
    n = 14
    for i in range(n):  # staves
        a = 2 * math.pi * (i + 0.5) / n
        w = 2 * r * math.sin(math.pi / n) - 0.002
        out += [box((0, 0, high / 2), (w, 0.024, high), color, bevel=0.006, outline=0.5).move(0, -r + 0.012, 0).turn(0, 0, a)]
    out = of(stuff, out) + of('planks', [hoop((0, 0, high * q), r * 1.02, 0.011, hoops, outline=0.6, seg=30) for q in (0.22, 0.78)])
    if lid:
        out += of('planks', can(0, 0, high - 0.004, high + 0.032, r * 1.06, r * 1.06, color, bevel=0.012, seg=30), box((0, 0, high + 0.045), (r * 1.1, 0.045, 0.035), color, bevel=0.012))
    else:
        out += of('dark', can(0, 0, 0.01, high * 0.55, r * 0.92, r * 0.92, inner, seg=26, outline=0))
    return out


def pot(r=0.17, high=0.24, color='#a3a5a6', lid=True, ears=True, inside='#6d5440'):
    out = [can(0, 0, 0, high, r * 0.98, r, color, bevel=0.018, seg=36), hoop((0, 0, high), r * 1.015, 0.011, color, outline=0.6, seg=36)]
    if lid:
        out += [loft([(high, 0, 0, r, r), (high + 0.018, 0, 0, r * 0.98, r * 0.98), (high + 0.05, 0, 0, r * 0.62, r * 0.62), (high + 0.062, 0, 0, r * 0.2, r * 0.2)], color, seg=32)]
        out += [tube([(-0.035, 0, high + 0.055, 0.01), (-0.03, 0, high + 0.095, 0.011), (0.03, 0, high + 0.095, 0.011), (0.035, 0, high + 0.055, 0.01)], color, seg=10, steps=3)]
    if ears:
        out += [tube([(k * r * 0.96, -0.045, high * 0.78, 0.011), (k * (r + 0.05), -0.035, high * 0.8, 0.012), (k * (r + 0.05), 0.035, high * 0.8, 0.012), (k * r * 0.96, 0.045, high * 0.78, 0.011)], color, seg=10, steps=3) for k in (1, -1)]
    out = of('steel', out)
    return out if lid else out + of('plain', can(0, 0, high - 0.05, high - 0.006, r * 0.93, r * 0.93, inside, seg=30, outline=0))


def bottle(color='#f3e3b4', cap='#e8d6a4', r=0.036, high=0.15):
    return of('painted', loft([(0, 0, 0, r * 0.9, r * 0.9), (0.012, 0, 0, r, r), (high * 0.74, 0, 0, r, r), (high * 0.86, 0, 0, r * 0.7, r * 0.7)], color, seg=22), can(0, 0, high * 0.84, high * 0.95, r * 0.66, r * 0.6, cap, bevel=0.004, seg=18), loft([(high * 0.94, 0, 0, r * 0.3, r * 0.3), (high * 1.28, 0, 0, r * 0.13, r * 0.13)], cap, seg=12))


def tray(w, d, high, color, wall_=0.014, stuff='planks', floor=True):
    out = [box((0, k * (d / 2 - wall_ / 2), high / 2), (w, wall_, high), color, bevel=0.005) for k in (1, -1)] + [box((k * (w / 2 - wall_ / 2), 0, high / 2), (wall_, d - 2 * wall_ + 0.004, high), color, bevel=0.005) for k in (1, -1)]
    return of(stuff, out + ([box((0, 0, 0.008), (w - 0.01, d - 0.01, 0.014), color, bevel=0.004, outline=0.3)] if floor else []))


def onigiri(r=0.07, white='#fbf6ea', nori='#2c3146', specks=None, plum=False, seed=1):
    tri = smooth([(0.0, 1.0), (0.3, 0.8), (0.95, -0.4), (0.8, -0.8), (0.0, -0.86), (-0.8, -0.8), (-0.95, -0.4), (-0.3, 0.8)], 2)
    base = prism(ccw([(x * r, (z + 0.86) * r) for x, z in tri]), -0.028, 0.028, white, bevel=0.018)
    out = of('rice', base) + of('plain', box((0, 0, 0.026), (0.62 * r, 0.062, 0.054), nori, bevel=0.004, outline=0.4))
    rnd = np.random.default_rng(seed)
    if specks:
        for _ in range(16):
            z = rnd.uniform(0.3, 1.5)
            x = rnd.uniform(-1, 1) * 0.75 * (1.75 - z) * 0.62
            if abs(x) < 0.36 and z < 0.85:
                continue
            out += of('plain', blob((x * r, -0.0285, z * r), (0.0075, 0.004, 0.0062), specks, outline=0, seg=8, rows=6))
    if plum:
        out += of('lacquer', blob((0, -0.027, 1.12 * r), (0.016, 0.009, 0.015), '#d23b3b', seg=12, outline=0.3))
    return out


def ball_stick(colors, r=0.036, gap=1.72, stick='#e4bd7c', long=0.07, stuff='icing', flat=1.0):
    """Balls on a stick that lies along x."""
    n = len(colors)
    out = of('planks', tube([(-(n / 2) * gap * r - long, 0, 0, 0.006), ((n / 2) * gap * r + 0.012, 0, 0, 0.006)], stick, seg=8, steps=1, outline=0.5))
    return out + of(stuff, [blob(((i - (n - 1) / 2) * gap * r, 0, 0), (r * 0.93, r, r * flat), c, seg=20, outline=0.6) for i, c in enumerate(colors)])


def taiyaki(r=0.09, color='#dc9440', deep=0.05, scales=True, stuff='baked', wide=0.007):
    """A cake in the shape of a fish; it stands upright and looks to the left."""
    s = lambda loop, k=1.0: ccw(smooth([(x * r * k, z * r * k) for x, z in loop], 2))
    b = min(deep * 0.36, r * 0.12)
    out = [prism(s(FISH), -deep / 2, deep / 2, color, bevel=b)] + [prism(s(f), -deep * 0.34, deep * 0.34, color, bevel=b * 0.7, outline=0.6) for f in FINS]
    out.append(blob((-0.12 * r, 0, 0), (0.66 * r, deep * 0.78, 0.44 * r), color, seg=26, rows=16, outline=0))
    front = lambda x, z: -max(deep / 2, deep * 0.78 * math.sqrt(max(0.0, 1 - ((x / r + 0.12) / 0.66) ** 2 - (z / r / 0.44) ** 2)))
    line = lambda path, w: tube([(x, front(x, z) + w * 0.25, z, w) for x, z in path], color, seg=8, steps=1, outline=0.5)
    if scales:
        out += [line(path, wide) for path, _ in arcs_of(r, 0)]
        out.append(line([((-0.5 + 0.1 * math.cos(a)) * r, 0.36 * math.sin(a) * r) for a in np.linspace(-1.2, 1.2, 8)], wide))
        out += [line([((0.7 + 0.24 * t) * r, z * (0.35 + t) * r) for t in (0.0, 1.0)], wide * 0.8) for z in (0.2, 0.0, -0.2)]
    x, z = -0.68 * r, 0.14 * r
    out.append(hoop((x, front(x, z) + 0.002, z), 0.085 * r, max(wide, 0.02 * r) * 0.8, color, axis='y', outline=0.5, seg=16))
    return of(stuff, out) + of('dark', blob((x, front(x, z) + 0.002, z), (0.045 * r, 0.008, 0.045 * r), '#5a2c12', seg=10, outline=0))


def case(w, d, high, wood_, slant=0.12, shelves=0):
    """A show case without its panes: what is in it can be seen. `slant`: how far the front leans back."""
    t = 0.022
    y0, y1 = -d / 2, d / 2
    out = [box((0, 0, 0.018), (w, d, 0.036), wood_, bevel=0.007)]
    out += [box((0, y1 - t / 2, high / 2), (w, t, high), wood_, bevel=0.005)]
    out += [beam((k * (w / 2 - t / 2), y0 + t / 2, 0.02), (k * (w / 2 - t / 2), y0 + slant, high), t, t, wood_) for k in (1, -1)]
    out += [box((0, y0 + slant, high), (w, t, t), wood_, bevel=0.005)] + [box((k * (w / 2 - t / 2), (y0 + slant + y1) / 2, high), (t, y1 - y0 - slant, t), wood_, bevel=0.005) for k in (1, -1)]
    out = of('planks', out)
    out += of('glass', box((0, (y0 + slant + y1) / 2, high + 0.004), (w - 0.03, y1 - y0 - slant - 0.01, 0.008), '#bcd3d6', bevel=0.002, outline=0.3))
    for i in range(shelves):
        z = high * (i + 1) / (shelves + 1)
        out += of('glass', box((0, (y0 + slant * z / high + y1) / 2, z), (w - 0.04, y1 - y0 - slant * z / high - 0.03, 0.01), '#bcd3d6', bevel=0.002, outline=0.4))
    return out


def grill(w, d, high, color='#5d565b', bars=9, mouth=True):
    out = of('rock', tray(w, d, high, color, 0.035, floor=False), box((0, 0, 0.02), (w - 0.02, d - 0.02, 0.04), color, outline=0))
    out += of('ember', box((0, 0, high - 0.055), (w - 0.06, d - 0.06, 0.04), '#5a2a20', bevel=0.004, outline=0))
    out += of('steel', [tube([(-w / 2 + 0.03 + (w - 0.06) * i / (bars - 1), -d / 2 + 0.02, high - 0.006, 0.0055), (-w / 2 + 0.03 + (w - 0.06) * i / (bars - 1), d / 2 - 0.02, high - 0.006, 0.0055)], '#4b484d', seg=8, steps=1, outline=0.4) for i in range(bars)])
    if mouth:
        out += of('dark', box((0, -d / 2 + 0.012, high * 0.42), (w * 0.52, 0.03, high * 0.4), '#33211f', bevel=0.012, outline=0.5)) + of('ember', box((0, -d / 2 + 0.004, high * 0.34), (w * 0.44, 0.03, high * 0.2), '#7a2c1c', bevel=0.008, outline=0))
    return out


def sauce_pot(r=0.09, high=0.13, color=CLAY, drip='#d9a24a', spoon=True):
    out = jar(r, high, color, drip=drip) + of('plain', can(0, 0, high * 0.96, high * 1.03, r * 0.66, r * 0.66, '#5a2414', seg=20, outline=0))
    return out + (of('planks', tube([(0, 0, high * 0.8, 0.014), (0.075, -0.02, high * 1.65, 0.017)], '#c78b4c', seg=10, steps=1)) if spoon else [])


def steam(high=0.3, n=3, color='#f4f1ec'):
    out = []
    for i in range(n):
        x, k = (i - (n - 1) / 2) * 0.07, 0.8 + 0.2 * ((i * 7) % 3)
        out.append(tube([(x + 0.022 * math.sin(6.5 * t + i), 0.01 * i, high * k * t, 0.016 * math.sin(math.pi * (0.12 + 0.86 * t)) ** 0.8 + 0.001) for t in np.linspace(0, 1, 9)], color, seg=12, steps=4, outline=0.25))
    return of('icing', out)


def ladle(long=0.28, basket=True, color='#8b8f93'):
    out = [tube([(0, 0, 0, 0.008), (0, 0, -long * 0.6, 0.008)], color, seg=8, steps=1), hoop((0, 0, 0.012), 0.014, 0.005, color, axis='y', seg=12)]
    if basket:
        out += [loft([(-long - 0.03, 0, 0, 0.02, 0.02), (-long, 0, 0, 0.045, 0.045), (-long * 0.62, 0, 0, 0.06, 0.06)], color, seg=20), hoop((0, 0, -long * 0.62), 0.061, 0.008, color, seg=20)]
    return of('steel', out)


def stool(high=0.42, seat='#cf4a43', wood_='#8d5433', r=0.17):
    out = of('lacquer', loft([(high - 0.07, 0, 0, r * 0.93, r * 0.93), (high - 0.045, 0, 0, r, r), (high - 0.02, 0, 0, r, r), (high, 0, 0, r * 0.86, r * 0.86)], seat, seg=30))
    out += of('planks', [beam((k * 0.17, j * 0.17, 0.0), (k * 0.09, j * 0.09, high - 0.06), 0.045, 0.045, wood_) for k in (1, -1) for j in (1, -1)])
    return out + of('planks', [beam((k * 0.145, -0.145, 0.13), (k * 0.145, 0.145, 0.13), 0.03, 0.03, wood_) for k in (1, -1)] + [beam((-0.135, k * 0.135, 0.19), (0.135, k * 0.135, 0.19), 0.03, 0.03, wood_) for k in (1, -1)])


def shelf(x0, x1, z, deep, color, y=0.0):
    return of('planks', box(((x0 + x1) / 2, y - deep / 2, z), (x1 - x0, deep, 0.035), color, bevel=0.008))


def wheel(r=0.42, wide=0.09, wood_='#a5642f', tyre='#4a4348', spokes=10, hub='#5a4a48'):
    """Its axle runs along y."""
    ring = lambda q, w, c, f, seg=44: hoop((0, 0, 0), q, w, c, axis='y', flat=f, outline=0.8, seg=seg)
    out = of('plain', ring(r - wide * 0.42, wide * 0.5, tyre, 0.92)) + of('planks', ring(r - wide * 1.12, wide * 0.36, wood_, 0.9))
    out += of('planks', [beam((0.05 * math.cos(a), 0, 0.05 * math.sin(a)), ((r - wide * 1.2) * math.cos(a), 0, (r - wide * 1.2) * math.sin(a)), 0.045, 0.045, wood_) for a in (2 * math.pi * i / spokes for i in range(spokes))])
    y = wide * 0.75
    return out + of('steel', tube([(0, -y, 0, 0.075), (0, y, 0, 0.075)], hub, seg=20, steps=0, round_ends=False), tube([(0, -y - 0.025, 0, 0.035), (0, y + 0.025, 0, 0.035)], hub, seg=14, steps=0, round_ends=False))


def ropes(a, b, r, color='#d8b06a', n=3, w=0.013):
    """Rope wound around a pole of radius r between a and b."""
    a, b, out = Vector(a), Vector(b), []
    d = (b - a).normalized()
    u = d.orthogonal().normalized()
    v = d.cross(u)
    for i in range(n):
        c = a + (b - a) * ((i + 0.5) / n)
        out.append(tube([(*(c + (u * math.cos(t) + v * math.sin(t)) * r), w) for t in np.linspace(0, 2 * math.pi, 16, endpoint=False)], color, seg=8, flat=1.0, steps=0, closed=True, outline=0.6))
    return of('cloth', out)


def crate(w, d, h, color='#a5672f', lines=2):
    out = [box((0, 0, h / 2), (w, d, h), color, bevel=0.01)]
    return of('planks', out)
