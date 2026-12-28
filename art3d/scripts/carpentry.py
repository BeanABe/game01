# Author: Vu Le Minh
"""What buildings are made of: walls, windows, tiled roofs, snow. Everything is built facing -Y
and then put in its place with `at`."""
import math

import kit
import numpy as np
from kit import Model, Part, _rings, beam, blob, box, fade, prism, tube
from mathutils import Matrix, Vector

TIMBER, TIMBER_DARK, PALE_WOOD = '#8f5f3d', '#6b4530', '#b98352'
GLASS, SHINE = '#a9d4e6', '#dff3fa'
SNOW, SNOW_SHADE = '#f8fbff', '#d5e4f3'
STONE, STONE_DARK, STONE_LIGHT = '#a3a7ab', '#83888e', '#bcc0c3'


def at(parts, x=0, y=0, z=0, turn=0.0):
    """Turns (degrees, seen from above) and then moves a group of parts."""
    return [p.turn(0, 0, math.radians(turn)).move(x, y, z) for p in parts]


def block(x, y, z0, z1, low, high, color, bone='root', bevel=0.012, outline=1.0):
    """A box or a pyramid stump standing up: low and high are its (width, depth) at both ends."""
    b = min(bevel, (z1 - z0) * 0.4)
    size = lambda z: [low[i] + (high[i] - low[i]) * (z - z0) / (z1 - z0) for i in (0, 1)]
    rings = []
    for z, cut in ((z0, 2 * b), (z0 + b, 0), (z1 - b, 0), (z1, 2 * b)):
        w, d = (max(0.002, (v - cut) / 2) for v in size(z))
        e = min(b, w * 0.4, d * 0.4)
        rings.append([(x + px, y + py, z) for px, py in ((w - e, -d), (w, -d + e), (w, d - e), (w - e, d), (-w + e, d), (-w, d - e), (-w, -d + e), (-w + e, -d))])
    return Part(*_rings(rings, (x, y, z0), (x, y, z1)), color, bone, outline)


def slab(a, u, v, thick, color, bone='root', bevel=0.012, outline=1.0):
    """A board that starts at corner a and runs along u and v; it grows to the side of u x v."""
    a, u, v = Vector(a), Vector(u), Vector(v)
    n = u.cross(v).normalized()
    part = box((0, 0, 0), (u.length, v.length, thick), color, bone, bevel, outline)
    m = Matrix((u.normalized(), v.normalized(), n)).transposed()
    c = a + (u + v) / 2 + n * thick / 2
    part.verts = part.verts @ np.array(m).T + np.array(c)
    return part


def two_tone(front, side, half):
    """Walls whose left and right sides are a little darker; half = half the width."""
    return lambda x, y, z: side if abs(x) > half - 0.004 else front


def tiles(a, u, v, shades, dark, pitch=0.27, row=0.3, high=0.045):
    """Round roof tiles on a slope: a is a corner at the eave, u runs along the eave, v runs up."""
    a, u, v = Vector(a), Vector(u), Vector(v)
    n = u.cross(v).normalized()
    cols, rows = max(1, round(u.length / pitch)), max(1, round(v.length / row))
    verts, faces, kinds = [], [], []
    steps = 5
    for r in range(rows):
        for c in range(cols):
            base = len(verts)
            for line in range(3):
                for i in range(steps):
                    t = i / (steps - 1)
                    arch = math.sin(math.pi * t) ** 0.7
                    up = (r - 0.14 * arch + (1.0 + 0.14 * arch if line == 0 else 0)) / rows
                    lift = {0: 0.25, 1: 1.0, 2: 0.0}[line] * high * (0.45 + 0.55 * arch)
                    verts.append(tuple(a + u * ((c + 0.045 + 0.91 * t) / cols) + v * up + n * lift))
            shade = shades[(r * 7 + c * 5 + (r * c) % 3) % len(shades)]
            for i in range(steps - 1):
                top, edge, under = base + i, base + steps + i, base + 2 * steps + i
                faces += [(edge, edge + 1, top + 1, top), (under, under + 1, edge + 1, edge)]
                kinds += [shade, dark]
    part = Part(verts, faces, dark, outline=0)
    part.colors, part.open = kinds, True
    return part


def pillow(a, u, v, thick=0.09, color=SNOW, wave=0.07, seed=0, round_=0.16, outline=0.8, step=0.13):
    """Snow lying on a slope or a board. Its lower edge (along u, at a) is wavy."""
    a, u, v = Vector(a), Vector(u), Vector(v)
    n = u.cross(v).normalized()
    nu, nv = max(4, round(u.length / step)), max(4, round(v.length / 0.16))
    verts, faces = [], []
    heights = [0, min(0.25, 0.05 / v.length)] + [j / nv for j in range(1, nv + 1)]  # a narrow first row for the rim
    nv += 1
    for t in heights:
        for i in range(nu + 1):
            s = i / nu
            edge = min(s * u.length, (1 - s) * u.length, t * v.length, (1 - t) * v.length)
            lift = thick * math.sqrt(max(0, 1 - (1 - min(1, edge / round_)) ** 2)) * (1 + 0.12 * math.sin(5 * s * u.length + seed) * math.sin(4 * t * v.length + 2 * seed))
            down = wave * (math.sin(s * u.length * 5.3 + seed * 1.7) + 0.6 * math.sin(s * u.length * 9.1 + seed)) * 0.6 * (1 - t) ** 3
            verts.append(tuple(a + u * s + v * t + v.normalized() * down + n * lift))
    k = nu + 1
    faces = [(j * k + i, j * k + i + 1, (j + 1) * k + i + 1, (j + 1) * k + i) for j in range(nv) for i in range(nu)]
    m = len(verts)
    low = [i for i in range(k)] + [j * k + nu for j in range(1, nv + 1)] + [nv * k + i for i in range(nu - 1, -1, -1)] + [j * k for j in range(nv - 1, 0, -1)]
    verts += [tuple(Vector(verts[i]) - n * 0.03) for i in low]  # tucked into what it lies on
    faces += [(m + i, m + (i + 1) % len(low), low[(i + 1) % len(low)], low[i]) for i in range(len(low))]
    part = Part(verts, faces, color, outline=outline)
    part.colors = [SNOW_SHADE if i < nu or i >= nu * nv else color for i in range(len(faces))]  # a soft rim at the eave
    part.open = True
    return part


def heap(x, y, rx, ry, h, color=SNOW, z=0.0, outline=0.8):
    """A small drift of snow on the ground."""
    k = lambda px, py: 1 + 0.1 * math.sin(3 * math.atan2(py - y, px - x) + x * 7)
    return blob((x, y, z), (rx, ry, h), color, p=2.0, seg=24, rows=14, outline=outline).bend(lambda px, py, pz: (x + (px - x) * k(px, py), y + (py - y) * k(px, py), max(pz, z - 0.004)))


def ball(center, radius, color, snow=False, share=0.25, seed=0.0, cap_color=SNOW, thick=0.06, line=None, **more):
    """A ball, stone or bush; in winter it wears a cap of snow (or of another color, as a patch of light)."""
    parts = [blob(center, radius, color, **more)]
    if snow:
        (x, y, z), (rx, ry, rz) = center, radius
        low = lambda a: share + 0.13 * math.sin(3 * a + seed) + 0.07 * math.sin(5 * a + 2 * seed)

        def cap(px, py, pz):
            t = (pz - z) / (rz * (1.02 + thick))
            edge = low(math.atan2(py - y, px - x))
            if t < edge:  # everything under the edge slips inside the ball
                k = 0.8
                return x + (px - x) * k, y + (py - y) * k, z + edge * rz * 0.9
            return px, py, pz
        parts.append(blob(center, (rx * (1 + thick), ry * (1 + thick), rz * (1.02 + thick)), cap_color, **{**more, 'rows': 18, 'seg': 26, **({} if line is None else {'outline': line})}).bend(cap))
    return parts


def window(w, h, frame=TIMBER, panes=2, rows=1, curtain=None, glass=GLASS, sill=True, line=0.035):
    """Centre of the glass at the origin, facing -Y."""
    parts = [box((0, 0.0, 0), (w, 0.03, h), glass, bevel=0.003, outline=0)]
    if curtain:
        for k in (1, -1):
            parts.append(prism([(k * w * 0.5, -h / 2), (k * w * 0.5, h / 2), (k * w * 0.12, h / 2), (k * w * 0.3, h * 0.05), (k * w * 0.34, -h / 2)][::-k or 1], -0.022, -0.016, curtain, bevel=0.004, outline=0))
    for k in range(panes):
        x = w * ((k + 0.5) / panes - 0.5)
        if not curtain:
            s = min(w / panes, h) * 0.22
            parts.append(tube([(x - s, -0.017, -s * 0.9, 0.008), (x + s * 0.9, -0.017, s * 1.1, 0.008)], SHINE, seg=6, steps=1, flat=0.5, outline=0))
    f = lambda c, s: box(c, s, frame, bevel=0.007, outline=0.7)
    parts += [f((0, -0.02, h / 2), (w + 2 * line, 0.075, line)), f((0, -0.02, -h / 2), (w + 2 * line, 0.075, line))]
    parts += [f((k * w / 2, -0.02, 0), (line, 0.075, h)) for k in (1, -1)]
    parts += [f((w * (k / panes - 0.5), -0.015, 0), (line * 0.8, 0.05, h)) for k in range(1, panes)]
    parts += [f((0, -0.015, h * (k / rows - 0.5)), (w, 0.05, line * 0.7)) for k in range(1, rows)]
    if sill:
        parts.append(f((0, -0.045, -h / 2 - line * 0.6), (w + 4 * line, 0.12, line)))
    return parts


def grain(points, color=TIMBER_DARK, r=0.005):
    """A thin line in the wood."""
    return tube([(*p, r) for p in points], color, seg=6, steps=1, outline=0)


def pot_plant(size=1.0):
    parts = [kit.can(0, 0, 0, 0.15, 0.065, 0.09, '#c8744d', bevel=0.012, seg=18), kit.can(0, 0, 0.13, 0.165, 0.1, 0.1, '#d98660', bevel=0.01, seg=18)]
    for i in range(8):
        a = 2 * math.pi * i / 8 + 0.3
        far, up = (0.12, 0.2) if i % 2 else (0.07, 0.29)
        parts.append(tube([(0, 0, 0.15, 0.015), (far * 0.5 * math.cos(a), far * 0.5 * math.sin(a), 0.15 + up * 0.6, 0.022), (far * math.cos(a), far * math.sin(a), 0.13 + up, 0.003)], ('#5f9e45', '#79b657')[i % 2], flat=0.35, side=(-math.sin(a), math.cos(a), 0), seg=8, outline=0.6))
    for p in parts:
        p.verts = p.verts * size
    return parts


def tuft(x, y, size=1.0, z=0.0, color='#6fae4c'):
    """A few blades of grass."""
    return [tube([(x, y, z, 0.012 * size), (x + d * 0.5 * size, y, z + h * 0.6 * size, 0.011 * size), (x + d * size, y - 0.01, z + h * size, 0.002)], color, seg=6, steps=3, outline=0.5)
            for d, h in ((-0.08, 0.13), (-0.03, 0.2), (0.03, 0.17), (0.085, 0.11))]


DEPTH = {'buildings': 0.4, 'fence': 0.7, 'decor': 0.8, 'plants': 0.7, 'roads': 0.7}  # large walls have few corners, so strong tones would spread too far


def thing(category, name, title, build, line=0.011, detail=0.8, bones=None, clips=(), gloss=0.0, depth=None):
    """`build` gives {piece: parts}."""
    def make():
        model, usual = Model(category, name, title, line=line), kit.DETAIL
        model.gloss, model.depth = gloss, DEPTH.get(category, 1.0) if depth is None else depth
        kit.DETAIL = detail
        for piece, parts in build().items():
            model.add(piece, parts)
        kit.DETAIL = usual
        if bones:
            model.bones, model.clips = {'root': (None, (0, 0, 0), (0, 0, 0.1)), **bones}, list(clips)
        return model
    return make
