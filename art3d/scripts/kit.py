# Author: Vu Le Minh
"""Shape kit for the 3D library. Runs inside Blender.

Axes in Blender: a model faces -Y, its left is +X, up is +Z. One unit is one metre.
In the exported GLB that becomes: faces +Z, left is +X, up is +Y.
"""
import json
import math
import os
import time
from contextlib import contextmanager
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

HOME = Path(__file__).resolve().parents[1]
ROOT = Path(os.environ.get('MODELS_OUT', HOME))  # where finished files go: the library itself, or a batch in its workshop


class Part:
    def __init__(self, verts, faces, color, bone='root', outline=1.0):
        self.verts = np.array(verts, float)
        self.faces = faces
        # '#rrggbb', or a function of a face centre in the shape as first made
        self.colors = [color(*self.verts[list(f)].mean(0)) if callable(color) else color for f in faces]
        self.bone = bone        # a bone name, or a function of a point giving {bone: weight}
        self.outline = outline
        self.sticker = False
        self.open = False       # an open sheet: its faces already look the right way
        self.bare = False       # True for a whole piece: it gets no drawn outline

    def weights(self):
        """{bone: share} for every point."""
        if isinstance(self.bone, list):
            return self.bone
        return [self.bone(*v) if callable(self.bone) else {self.bone: 1.0} for v in self.verts]

    def turn(self, rx=0, ry=0, rz=0, about=(0, 0, 0)):
        m = np.array(Matrix.Rotation(rz, 3, 'Z') @ Matrix.Rotation(ry, 3, 'Y') @ Matrix.Rotation(rx, 3, 'X'))
        self.verts = (self.verts - about) @ m.T + about
        return self

    def move(self, x=0, y=0, z=0):
        self.verts = self.verts + (x, y, z)
        return self

    def bend(self, fn):
        self.verts = np.array([fn(*v) for v in self.verts], float)
        return self


DETAIL = 0.7  # share of the asked-for detail; enough for a kid that fills half a screen


def _less(n):
    return max(6, 2 * round(n * DETAIL / 2))


def _power(v, p):
    return math.copysign(abs(v) ** (2 / p), v)


def _rings(rings, start, end):
    """Close a stack of equal rings with a point at each end."""
    n = len(rings[0])
    verts = [start] + [v for ring in rings for v in ring] + [end]
    at = lambda r, i: 1 + r * n + i % n
    faces = [(0, at(0, i + 1), at(0, i)) for i in range(n)]
    for r in range(len(rings) - 1):
        faces += [(at(r, i), at(r, i + 1), at(r + 1, i + 1), at(r + 1, i)) for i in range(n)]
    faces += [(len(verts) - 1, at(len(rings) - 1, i), at(len(rings) - 1, i + 1)) for i in range(n)]
    return verts, faces


def blob(center, radius, color, bone='root', p=2.0, seg=24, rows=12, outline=1.0):
    """A ball, egg or rounded box (p above 2 is boxier)."""
    rx, ry, rz = radius
    seg, rows = _less(seg), _less(rows)
    rings = []
    for r in range(1, rows):
        a = -math.pi / 2 + math.pi * r / rows
        w, z = _power(math.cos(a), p), _power(math.sin(a), p)
        rings.append([(rx * w * _power(math.cos(t), p), ry * w * _power(math.sin(t), p), rz * z)
                      for t in (2 * math.pi * i / seg for i in range(seg))])
    return Part(*_rings(rings, (0, 0, -rz), (0, 0, rz)), color, bone, outline).move(*center)


def loft(sections, color, bone='root', p=2.0, seg=28, outline=1.0):
    """A body built from level slices: (z, centre x, centre y, half width, half depth)."""
    seg = _less(seg)
    rings = [[(cx + rx * _power(math.cos(t), p), cy + ry * _power(math.sin(t), p), z)
              for t in (2 * math.pi * i / seg for i in range(seg))] for z, cx, cy, rx, ry in sections]
    a, b = sections[0], sections[-1]
    return Part(*_rings(rings, (a[1], a[2], a[0]), (b[1], b[2], b[0])), color, bone, outline)


def smooth_path(points, steps=6):
    """Catmull-Rom curve through the points; extra columns (radii) are blended too."""
    pts = np.array(points, float)
    ext = np.vstack([2 * pts[0] - pts[1], pts, 2 * pts[-1] - pts[-2]])
    out = []
    for i in range(len(pts) - 1):
        a, b, c, d = ext[i:i + 4]
        for s in range(steps):
            t = s / steps
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out + [pts[-1]])


def tube(points, color, bone='root', seg=12, flat=1.0, side=(1, 0, 0), steps=6, outline=1.0, closed=False, round_ends=True):
    """A sausage along (x, y, z, radius) points. flat < 1 makes a ribbon that is wide along `side`."""
    seg = _less(seg)
    steps = math.ceil(steps * 0.6)
    path = smooth_path(points, steps) if steps else np.array(points, float)
    pos, rad = path[:, :3], path[:, 3]
    if closed:
        tan = np.roll(pos, -1, 0) - np.roll(pos, 1, 0)
    else:
        tan = np.gradient(pos, axis=0)
    rings = []
    for c, r, t in zip(pos, rad, tan):
        t = Vector(t).normalized()
        u = Vector(side) - t * t.dot(Vector(side))
        u = (u if u.length > 1e-4 else t.orthogonal()).normalized()
        v = t.cross(u)
        rings.append((Vector(c), t, u, v, r))
    circle = [2 * math.pi * i / seg for i in range(seg)]
    ring = lambda c, u, v, r: [tuple(c + u * (r * math.cos(a)) + v * (r * flat * math.sin(a))) for a in circle]
    if closed:
        loops = [ring(c, u, v, r) for c, t, u, v, r in rings]
        verts = [v for loop in loops for v in loop]
        m = len(loops)
        faces = [(k * seg + i, k * seg + (i + 1) % seg, ((k + 1) % m) * seg + (i + 1) % seg, ((k + 1) % m) * seg + i) for k in range(m) for i in range(seg)]
        return Part(verts, faces, color, bone, outline)
    loops = []
    c, t, u, v, r = rings[0]
    e = 1 if round_ends else 0.12
    start = tuple(c - t * r * e)
    for a in (0.35, 0.8, 1.2):
        loops.append(ring(c - t * (r * e * math.cos(a)), u, v, r * math.sin(a)))
    loops += [ring(c, u, v, r) for c, t, u, v, r in rings]
    c, t, u, v, r = rings[-1]
    for a in (1.2, 0.8, 0.35):
        loops.append(ring(c + t * (r * e * math.cos(a)), u, v, r * math.sin(a)))
    return Part(*_rings(loops, start, tuple(c + t * r * e)), color, bone, outline)


def patch(center, shape, front, color, bone='root', lift=0.002, rows=5, seg=28):
    """A flat sticker on a surface. shape(angle) gives its (x, z) edge; front(x, z) gives the surface's y."""
    cx, cz = center
    verts = [(cx, front(cx, cz) - lift, cz)]
    for r in range(1, rows + 1):
        for i in range(seg):
            x, z = shape(2 * math.pi * i / seg)
            x, z = cx + x * r / rows, cz + z * r / rows
            verts.append((x, front(x, z) - lift, z))
    at = lambda r, i: 1 + (r - 1) * seg + i % seg
    faces = [(0, at(1, i), at(1, i + 1)) for i in range(seg)]
    for r in range(1, rows):
        faces += [(at(r, i), at(r + 1, i), at(r + 1, i + 1), at(r, i + 1)) for i in range(seg)]
    part = Part(verts, faces, color, bone, 0.0)
    part.sticker = True
    return part


def oval(rx, rz, p=2.0):
    return lambda a: (rx * _power(math.cos(a), p), rz * _power(math.sin(a), p))


def fade(value, low, high):
    t = min(1, max(0, (value - low) / (high - low)))
    return t * t * (3 - 2 * t)


def prism(points, y0, y1, color, bone='root', bevel=0.012, outline=1.0):
    """A flat outline in (x, z), counter-clockwise seen from the front, pushed from y0 back to y1, with soft edges."""
    pts = [Vector(p) for p in points]
    n = len(pts)
    ring = []
    for i, p in enumerate(pts):  # cut every corner
        for q in (pts[i - 1], pts[(i + 1) % n]):
            d = q - p
            ring.append(p + d.normalized() * min(bevel, d.length * 0.4))
    m = len(ring)
    inner = []
    for i, p in enumerate(ring):  # the same shape, a little smaller
        a, b = ring[i - 1], ring[(i + 1) % m]
        t1, t2 = (p - a).normalized(), (b - p).normalized()
        n1, n2 = Vector((-t1.y, t1.x)), Vector((-t2.y, t2.x))
        v = (n1 + n2).normalized()
        inner.append(p + v * (bevel / max(0.5, v.dot(n1))))
    e = min(bevel, (y1 - y0) * 0.4)
    loops = [(inner, y0), (ring, y0 + e), (ring, y1 - e), (inner, y1)]
    verts = [(p.x, y, p.y) for loop, y in loops for p in loop]
    faces = [tuple(range(m)), tuple(reversed(range(3 * m, 4 * m)))]
    for k in range(3):
        faces += [(k * m + i, (k + 1) * m + i, (k + 1) * m + (i + 1) % m, k * m + (i + 1) % m) for i in range(m)]
    return Part(verts, faces, color, bone, outline)


def box(center, size, color, bone='root', bevel=0.012, outline=1.0):
    (cx, cy, cz), (w, d, h) = center, (v / 2 for v in size)
    return prism([(cx - w, cz - h), (cx + w, cz - h), (cx + w, cz + h), (cx - w, cz + h)], cy - d, cy + d, color, bone, min(bevel, w * 0.45, d * 0.45, h * 0.45), outline)


def beam(a, b, w, h, color, bone='root', bevel=0.01, outline=1.0):
    """A square bar from a to b; h is its height when it lies level."""
    a, b = Vector(a), Vector(b)
    d = b - a
    part = box((0, 0, 0), (w, d.length, h), color, bone, bevel, outline)
    m = d.to_track_quat('Y', 'Z').to_matrix()
    part.verts = part.verts @ np.array(m).T + np.array((a + b) / 2)
    return part


def can(x, y, z0, z1, r0, r1, color, bone='root', bevel=0.012, seg=24, outline=1.0):
    """A cylinder or cone standing up, with soft edges."""
    b = min(bevel, (z1 - z0) * 0.4)
    k = lambda z: r0 + (r1 - r0) * (z - z0) / (z1 - z0)
    return loft([(z0, x, y, max(r0 - b, 0.001), max(r0 - b, 0.001)), (z0 + b, x, y, k(z0 + b), k(z0 + b)), (z1 - b, x, y, k(z1 - b), k(z1 - b)), (z1, x, y, max(r1 - b, 0.001), max(r1 - b, 0.001))], color, bone, seg=seg, outline=outline)


def hoop(center, radius, w, color, bone='root', axis='z', flat=1.0, outline=1.0, seg=24):
    """A ring around an axis."""
    cx, cy, cz = center
    rx, ry = radius if isinstance(radius, tuple) else (radius, radius)
    pts = []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        u, v = rx * math.cos(a), ry * math.sin(a)
        pts.append({'z': (cx + u, cy + v, cz, w), 'y': (cx + u, cy, cz + v, w), 'x': (cx, cy + u, cz + v, w)}[axis])
    side = {'z': (0, 0, 1), 'y': (0, 1, 0), 'x': (1, 0, 0)}[axis]
    return tube(pts, color, bone, 10, flat, side, steps=0, closed=True, outline=outline)


def star(center, r, color, bone='root', depth=0.03, points=5, inner=0.5, outline=1.0):
    cx, cy, cz = center
    pts = []
    for i in range(points * 2):
        a = math.pi / 2 + math.pi * i / points
        k = r if i % 2 == 0 else r * inner
        pts.append((cx + k * math.cos(a), cz + k * math.sin(a)))
    return prism(pts, cy - depth / 2, cy + depth / 2, color, bone, r * 0.08, outline)


def crystal(base, tip, r, color, bone='root', sides=6, outline=1.0):
    """An ice shard with flat sides."""
    a, b = Vector(base), Vector(tip)
    d = (b - a).normalized()
    u = d.orthogonal().normalized()
    v = d.cross(u)
    shoulder = a + (b - a) * 0.68
    verts, faces = [], []
    ring = lambda c, k: [c + u * (k * math.cos(2 * math.pi * i / sides)) + v * (k * math.sin(2 * math.pi * i / sides)) for i in range(sides)]
    low, high = ring(a, r * 0.85), ring(shoulder, r)
    for i in range(sides):  # every side has its own corners, so it stays flat
        j = (i + 1) % sides
        n = len(verts)
        verts += [low[i], low[j], high[j], high[i], high[i], high[j], b]
        faces += [(n, n + 1, n + 2, n + 3), (n + 4, n + 5, n + 6)]
    n = len(verts)
    verts += low
    faces.append(tuple(reversed(range(n, n + sides))))
    return Part([tuple(p) for p in verts], faces, color, bone, outline)


def titles():
    """The full names of the models made from drawings: {short name: title}."""
    return {n: t[0] for group in json.loads((HOME / 'names.json').read_text(encoding='utf8')).values() for n, t in group.items()}


# ---- one palette for the whole library ---------------------------------------------------------
# Every color has a cell in palette.png. New colors are added at the end, so old cells never move.

GRID, CELL = 64, 4
WELL = ROOT if os.environ.get('SHAPE') else HOME  # rough shapes leave the colours of the library alone
PALETTE = WELL / 'palette.json'
_palette = []  # filled by add_colors


@contextmanager
def _alone(patience=60):
    """Several builds may run side by side; only one at a time may touch the palette."""
    lock, end = WELL / 'palette.lock', time.time() + patience
    while True:
        try:
            os.close(os.open(lock, os.O_CREAT | os.O_EXCL))
            break
        except (FileExistsError, PermissionError):
            if time.time() > end:
                raise TimeoutError(f'another build holds {lock}; delete that file if none is running')
            time.sleep(0.05)
    try:
        yield
    finally:
        lock.unlink()


def add_colors(colors):
    """Gives every new color a cell, on top of what other builds have saved by now."""
    if PALETTE.exists():
        _palette[:] = json.loads(PALETTE.read_text())
    new = [c for c in dict.fromkeys(c.lower() for c in colors) if c not in _palette]
    assert len(_palette) + len(new) <= GRID * GRID, 'the palette is full'
    _palette.extend(new)
    if new or not (WELL / 'palette.png').exists():
        save_palette()


def cell(color):
    i = _palette.index(color.lower())
    return ((i % GRID) + 0.5) / GRID, 1 - ((i // GRID) + 0.5) / GRID


def save_palette():
    PALETTE.write_text(json.dumps(_palette, indent=0) + '\n')
    size = GRID * CELL
    px = np.ones((size, size, 4), np.float32)
    for i, code in enumerate(_palette):
        y, x = size - (i // GRID + 1) * CELL, (i % GRID) * CELL
        px[y:y + CELL, x:x + CELL, :3] = [int(code[k:k + 2], 16) / 255 for k in (1, 3, 5)]
    img = bpy.data.images.new('palette', size, size)
    img.pixels.foreach_set(px.ravel())
    img.filepath_raw, img.file_format = str(WELL / 'palette.png'), 'PNG'
    img.save()
    bpy.data.images.remove(img)


# ---- into Blender ------------------------------------------------------------------------------

LINE = 0.0095  # thickness of the drawn outline, in metres


def _materials(gloss=0.0):
    """'cartoon' and 'outline' show the drawn look in Blender; 'palette' is what goes into the GLB."""
    img = bpy.data.images.load(str(WELL / 'palette.png'))
    img.name = 'palette'
    img.pack()

    def make(name):
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        t = mat.node_tree
        t.nodes.clear()
        tex = t.nodes.new('ShaderNodeTexImage')
        tex.image, tex.interpolation = img, 'Closest'
        out = t.nodes.new('ShaderNodeOutputMaterial')
        return mat, t, tex, out
    plain, t, tex, out = make('palette')
    bsdf = t.nodes.new('ShaderNodeBsdfPrincipled')
    bsdf.inputs['Roughness'].default_value = 1 - 0.7 * gloss
    t.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
    t.links.new(bsdf.outputs[0], out.inputs['Surface'])
    plain.use_fake_user = True

    toon, t, tex, out = make('cartoon')

    def sums(operation, *values):
        n = t.nodes.new('ShaderNodeVectorMath')
        n.operation = operation
        for slot, v in zip(n.inputs, values):
            if isinstance(v, tuple):
                slot.default_value = v
            else:
                t.links.new(v, slot)
        return n.outputs[0]

    def steps(value, *stops):
        """A soft staircase from dark to light."""
        n = t.nodes.new('ShaderNodeValToRGB')
        n.color_ramp.interpolation = 'EASE'
        while len(n.color_ramp.elements) < len(stops):
            n.color_ramp.elements.new(0.5)
        for e, (at, v) in zip(n.color_ramp.elements, stops):
            e.position, e.color = at, (v, v, v, 1)
        t.links.new(value, n.inputs[0])
        return n.outputs[0]

    def lit(kind, **inputs):
        shader, rgb = t.nodes.new(kind), t.nodes.new('ShaderNodeShaderToRGB')
        for k, v in inputs.items():
            shader.inputs[k].default_value = v
        t.links.new(shader.outputs[0], rgb.inputs[0])
        return rgb.outputs[0]
    baked = t.nodes.new('ShaderNodeVertexColor')
    baked.layer_name = SHADE
    color = sums('MULTIPLY', tex.outputs[0], baked.outputs[0])
    light = steps(lit('ShaderNodeBsdfDiffuse'), (0.03, 0.0), (0.12, 0.72), (0.5, 0.8), (0.85, 1.0))
    # in the shade a color gets deeper, not greyer
    shade = sums('MULTIPLY', color, sums('MULTIPLY_ADD', color, (0.42, 0.42, 0.42), (0.31, 0.25, 0.36)))
    mix = t.nodes.new('ShaderNodeMix')
    mix.data_type = 'VECTOR'
    slots = [n for n in mix.inputs if n.enabled]
    t.links.new(light, slots[0])
    t.links.new(shade, slots[1])
    t.links.new(sums('MULTIPLY', color, (1.06, 1.05, 1.03)), slots[2])
    look = next(n for n in mix.outputs if n.enabled)
    if gloss:
        shine = steps(lit('ShaderNodeBsdfGlossy', Roughness=0.27), (0.35, 0.0), (0.9, 0.55 * gloss))
        look = sums('ADD', look, shine)
    glow = t.nodes.new('ShaderNodeEmission')
    t.links.new(look, glow.inputs[0])
    t.links.new(glow.outputs[0], out.inputs['Surface'])

    line, t, tex, out = make('outline')
    line.use_backface_culling = True
    dark = t.nodes.new('ShaderNodeVectorMath')
    dark.operation = 'MULTIPLY_ADD'
    dark.inputs[1].default_value, dark.inputs[2].default_value = (0.08, 0.08, 0.08), (0.027, 0.011, 0.008)
    glow = t.nodes.new('ShaderNodeEmission')
    t.links.new(tex.outputs[0], dark.inputs[0])
    t.links.new(dark.outputs[0], glow.inputs[0])
    ghost, ray, pick = (t.nodes.new(f'ShaderNode{k}') for k in ('BsdfTransparent', 'LightPath', 'MixShader'))
    t.links.new(ray.outputs['Is Shadow Ray'], pick.inputs[0])  # the outline throws no shadow
    t.links.new(glow.outputs[0], pick.inputs[1])
    t.links.new(ghost.outputs[0], pick.inputs[2])
    t.links.new(pick.outputs[0], out.inputs['Surface'])
    return toon, line, plain


SHADE = 'shade'  # vertex colors: how deep the color is at every corner; alpha is the share of the outline


def _around(n=56):
    """Directions spread evenly over a ball."""
    out = []
    for i in range(n):
        z = 1 - 2 * (i + 0.5) / n
        a, r = math.pi * (3 - math.sqrt(5)) * i, math.sqrt(1 - z * z)
        out.append(Vector((r * math.cos(a), r * math.sin(a), z)))
    return out


def _depth(objs, grounded, strength):
    """Paints folds, undersides and the places where parts meet in a deeper tone of their own color.
    It is stored in the vertex colors, so it goes into the GLB and costs a game nothing."""
    points, faces = [], []
    for obj, soft, _ in objs:
        base = len(points)
        points += [v.co.copy() for v in obj.data.vertices]
        faces += [[base + i for i in p.vertices] for p in obj.data.polygons if not soft[p.vertices[0]]]
    if not faces or not strength:
        return
    tree = BVHTree.FromPolygons(points, faces)
    low, high = min(p.z for p in points), max(p.z for p in points)
    size = max(high - low, 0.5 * max(max(p[k] for p in points) - min(p[k] for p in points) for k in (0, 1)))
    far, rays = 0.3 * size, _around()
    for obj, soft, colors in objs:
        mesh = obj.data
        light = []
        for v in mesh.vertices:
            n, seen, all_ = v.normal, 0.0, 0.0
            start = v.co + n * 0.004 * size
            for d in rays:
                c = d.dot(n)
                if c < 0.08:
                    continue
                all_ += c
                hit = tree.ray_cast(start, d, far)[3]
                if grounded and d.z < -1e-3:
                    floor = max(0.0, (start.z - low) / -d.z)
                    hit = min(floor, hit if hit is not None else far)
                seen += c * (1 if hit is None else min(1, hit / far))
            back = 0
            for d in (Vector((0.1, 0.2, 1)), Vector((1, 0.15, 0.2)), Vector((-0.2, -1, 0.15))):
                _, way, _, _ = tree.ray_cast(v.co, d)
                back += way is not None and way.dot(d) > 0
            light.append(None if back > 1 and not soft[v.index] else seen / all_ if all_ else 1)  # None: hidden inside another part
        near = [[] for _ in light]
        for a, b in (e.vertices for e in mesh.edges):
            near[a].append(b)
            near[b].append(a)
        for _ in range(3):  # what is hidden takes a little less than what is around it, or faces that end there turn black
            light = [(max((light[j] for j in k if light[j] is not None), default=None) if v is None else v) for v, k in zip(light, near)]
        light = [0.75 if v is None else v for v in light]
        for _ in range(2):  # soft like an airbrush
            light = [0.5 * v + 0.5 * sum(light[j] for j in k) / len(k) if k else v for v, k in zip(light, near)]
        tone = []
        for v, open_, sticker in zip(mesh.vertices, light, soft):
            up = (v.co.z - low) / max(1e-6, high - low)
            s = min(1, open_ * 1.12) ** 1.3 * (0.8 + 0.2 * min(1, 0.75 + 0.5 * v.normal.z)) * (0.88 + 0.12 * up)
            tone.append(1 - (1 - s) * strength * (0.45 if sticker else 1))
        paint = mesh.color_attributes[SHADE].data
        for poly, color in zip(mesh.polygons, colors):
            rgb = [(int(color[k:k + 2], 16) / 255) ** 2.2 for k in (1, 3, 5)]
            top = max(max(rgb), 0.02)
            deep = [t * (0.16 + 0.46 * c / top) for c, t in zip(rgb, (1.05, 0.95, 1.1))]
            for i in poly.loop_indices:
                s = tone[mesh.loops[i].vertex_index]
                paint[i].color = (*(d + (1 - d) * s for d in deep), paint[i].color[3])


def _mesh(name, parts, toon, line):
    verts, faces, normals, uvs, shares, bones, soft, colors = [], [], [], [], [], [], [], []
    for part in parts:
        bm = bmesh.new()
        vs = [bm.verts.new(v) for v in part.verts]
        for f in part.faces:
            bm.faces.new([vs[i] for i in f])
        bm.normal_update()
        if part.open:
            pass
        elif not part.sticker:
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        elif sum(f.normal.y * f.calc_area() for f in bm.faces) > 0:  # stickers face the front
            bmesh.ops.reverse_faces(bm, faces=bm.faces)
        bm.normal_update()
        bm.verts.index_update()
        base = len(verts)
        for v in bm.verts:  # large faces decide the direction, so boxes look flat and keep soft edges
            total = sum((f.normal * f.calc_area() ** 2 for f in v.link_faces), Vector())
            verts.append(tuple(v.co))
            normals.append(tuple(total.normalized() if total.length > 0 else v.normal))
            bones.append(part.weights()[v.index] if isinstance(part.bone, list) else part.bone(*v.co) if callable(part.bone) else {part.bone: 1.0})
            shares.append(part.outline)
            soft.append(part.sticker or part.bare or not part.outline)
        for f, c in zip(bm.faces, part.colors):
            faces.append([base + v.index for v in f.verts])
            uvs.append(cell(c))
            colors.append(c)
        bm.free()
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    uv = mesh.uv_layers.new(name='palette')
    share = mesh.color_attributes.new(SHADE, 'FLOAT_COLOR', 'CORNER')
    for loop, corner in zip(mesh.loops, share.data):
        corner.color = (1, 1, 1, shares[loop.vertex_index])
    for poly, at in zip(mesh.polygons, uvs):
        poly.use_smooth = True
        for i in poly.loop_indices:
            uv.data[i].uv = at
    mesh.normals_split_custom_set_from_vertices(normals)
    mesh.materials.append(toon)
    mesh.materials.append(line)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    edge = obj.vertex_groups.new(name='outline')
    for i, s in enumerate(shares):
        if s:
            edge.add([i], s, 'REPLACE')
    return obj, bones, soft, colors


class Model:
    """One thing of the library: named pieces, and maybe a skeleton with movements."""

    def __init__(self, category, name, title, line=LINE):
        self.category, self.name, self.title, self.line = category, name, title, line
        self.pieces, self.bones, self.clips = {}, None, []
        self.depth, self.gloss = 1.0, 0.0  # how deep the folds are painted, how shiny it is
        self.glass = False  # True: faces show from one side only, which is how a glass dome works (see creatures.glass)

    def add(self, piece, *parts):
        for p in parts:
            self.pieces.setdefault(piece, []).extend(p if isinstance(p, list) else [p])
        return self

    @property
    def parts(self):
        return [p for group in self.pieces.values() for p in group]

    def save(self):
        """Writes blend/<category>/<name>.blend for people and glb/<category>/<name>.glb for games."""
        bpy.ops.wm.read_factory_settings(use_empty=True)
        scene = bpy.context.scene
        scene.render.fps = 30
        scene.view_settings.view_transform = 'Standard'
        with _alone():
            add_colors(c for p in self.parts for c in p.colors)
            toon, line, plain = _materials(self.gloss)
        toon.use_backface_culling = plain.use_backface_culling = self.glass
        rig = self._skeleton() if self.bones else None
        objs, painted = [], []
        for piece, parts in self.pieces.items():
            obj, bones, soft, colors = _mesh(piece, parts, toon, line)
            objs.append(obj)
            painted.append((obj, soft, colors))
            if rig:
                for i, w in enumerate(bones):
                    for bone, s in w.items():
                        if s > 0.001:
                            assert bone in self.bones, f'{self.name}/{piece}: no bone {bone}'
                            (obj.vertex_groups.get(bone) or obj.vertex_groups.new(name=bone)).add([i], s, 'REPLACE')
                obj.parent = rig
                obj.modifiers.new('skeleton', 'ARMATURE').object = rig
            if all(p.bare for p in parts):
                continue
            hull = obj.modifiers.new('outline', 'SOLIDIFY')
            hull.thickness, hull.offset, hull.use_flip_normals, hull.use_rim = self.line, 1, True, False
            hull.material_offset, hull.vertex_group, hull.thickness_vertex_group = 1, 'outline', 0
        _depth(painted, self.category != 'weapons', self.depth)
        if rig:
            for c in self.clips:
                _record(rig, *c)
        sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN'))
        sun.data.energy, sun.data.angle = math.pi, math.radians(3)
        sun.rotation_euler = Vector((0.55, 0.95, -0.9)).to_track_quat('-Z', 'Y').to_euler()
        scene.collection.objects.link(sun)
        size = [f(v[k] for p in self.parts for v in p.verts) for k in range(3) for f in (min, max)]
        info = {'name': self.name, 'category': self.category, 'title': self.title,
                'size': [round(size[1] - size[0], 2), round(size[3] - size[2], 2), round(size[5] - size[4], 2)],
                'triangles': sum(len(f) - 2 for p in self.parts for f in p.faces), 'pieces': list(self.pieces), 'clips': [c[0] for c in self.clips]}
        scene['title'] = self.title
        blend = ROOT / 'blend' / self.category / f'{self.name}.blend'
        glb = ROOT / 'glb' / self.category / f'{self.name}.glb'
        for f in (blend, glb):
            f.parent.mkdir(parents=True, exist_ok=True)
        for img in bpy.data.images:
            if img.name == 'palette':
                img.pack()
        bpy.ops.wm.save_as_mainfile(filepath=str(blend), compress=True)
        self._export(glb, objs, rig, sun, plain)
        backup = blend.with_suffix('.blend1')
        if backup.exists():
            backup.unlink()  # made a moment ago by the line above
        return info

    def _export(self, path, objs, rig, sun, plain):
        """One mesh with one material, so a game draws the whole thing in one go."""
        bpy.data.objects.remove(sun)
        for o in objs:
            if 'outline' in o.modifiers:
                o.modifiers.remove(o.modifiers['outline'])
            o.vertex_groups.remove(o.vertex_groups['outline'])
            o.data.materials.clear()
            o.data.materials.append(plain)
            o.select_set(True)
        bpy.context.view_layer.objects.active = objs[0]
        if len(objs) > 1:
            bpy.ops.object.join()
        body = bpy.context.view_layer.objects.active
        body.name = body.data.name = self.name
        bpy.ops.export_scene.gltf(
            filepath=str(path), export_format='GLB', export_yup=True, export_vertex_color='ACTIVE', export_animations=bool(self.clips),
            export_animation_mode='ACTIONS', export_force_sampling=True, export_frame_step=2, export_optimize_animation_size=True, export_copyright='Vu Le Minh',
        )

    def _skeleton(self):
        data = bpy.data.armatures.new('skeleton')
        rig = bpy.data.objects.new('skeleton', data)
        bpy.context.collection.objects.link(rig)
        bpy.context.view_layer.objects.active = rig
        data.display_type = 'STICK'
        rig.show_in_front = True
        bpy.ops.object.mode_set(mode='EDIT')
        for key, (parent, head, tail) in self.bones.items():
            b = data.edit_bones.new(key)
            b.head, b.tail = head, tail
            if key.startswith('grip'):  # a place to hang things: same axes as the thing itself
                b.align_roll((0, -1, 0))
            if parent:
                b.parent = data.edit_bones[parent]
        bpy.ops.object.mode_set(mode='OBJECT')
        for key in self.bones:
            if key.startswith('grip'):
                data.bones[key].use_deform = True
        return rig


def turned(rx=0, ry=0, rz=0):
    return Matrix.Rotation(rz, 3, 'Z') @ Matrix.Rotation(ry, 3, 'Y') @ Matrix.Rotation(rx, 3, 'X')


def _point(bone, direction):
    """Swing a pose bone about its head so that it points along `direction` (model axes)."""
    now = (bone.tail - bone.head).normalized()
    q = now.rotation_difference(Vector(direction).normalized()).to_matrix().to_4x4()
    here = Matrix.Translation(bone.head)
    bone.matrix = here @ q @ here.inverted() @ bone.matrix
    bpy.context.view_layer.update()


def _reach(rig, side, target):
    """Bend one arm so that the palm lands on a point, measured from the shoulder in arm lengths."""
    up, low, hand = (rig.pose.bones[f'{b}{side}'] for b in ('armUp', 'armLow', 'hand'))
    a, b = up.bone.length, low.bone.length + hand.bone.length
    target = up.head + Vector(target) * (a + b)
    line = target - up.head
    d = min(line.length, (a + b) * 0.999)
    line.normalize()
    cos = max(-1, min(1, (a * a + d * d - b * b) / (2 * a * d)))
    out = Vector((0.75 if side == 'L' else -0.75, 0.35, -1))  # elbows hang down, out and a little back
    out = (out - line * out.dot(line)).normalized()
    _point(up, line * cos + out * math.sqrt(1 - cos * cos))
    _point(low, target - low.head)
    hand.matrix_basis = Matrix()
    bpy.context.view_layer.update()


def _record(rig, name, frames, pose, step=3):
    """pose(t), t in 0..1, gives {bone: {'turn': (rx, ry, rz), 'move': (x, y, z), 'size': k}} in the model's own axes.
    'reachL' / 'reachR' put a palm somewhere (see _reach), 'gripR' / 'gripL': {'look': (rx, ry, rz)} set where a held thing points."""
    action = bpy.data.actions.new(name)
    action.use_fake_user = True
    rig.animation_data_create().action = action
    frame = 0
    while True:
        want = pose(frame / frames)
        for b in rig.pose.bones:
            rest = b.bone.matrix_local.to_3x3()
            w = want.get(b.name, {})
            b.rotation_mode = 'QUATERNION'
            q = (rest.inverted() @ turned(*w.get('turn', (0, 0, 0))) @ rest).to_quaternion()
            q.make_compatible(b.rotation_quaternion)  # or a full turn would take a short cut
            b.rotation_quaternion = q
            b.location = rest.inverted() @ Vector(w.get('move', (0, 0, 0)))
            size = w.get('size', 1)  # one number stretches the bone, three change its whole shape
            b.scale = size if isinstance(size, tuple) else (1, size, 1)
        bpy.context.view_layer.update()
        for side in 'LR':
            if f'reach{side}' in want:
                _reach(rig, side, want[f'reach{side}'])
            look = want.get(f'grip{side}', {}).get('look')
            if look:
                b = rig.pose.bones[f'grip{side}']
                b.matrix = Matrix.Translation(b.head) @ (turned(*look) @ b.bone.matrix_local.to_3x3()).to_4x4()
        for b in rig.pose.bones:
            b.keyframe_insert('rotation_quaternion', frame=frame)
            b.keyframe_insert('location', frame=frame)
            b.keyframe_insert('scale', frame=frame)
        if frame == frames:
            break
        frame = min(frames, frame + step)
    rig.animation_data.action = None
    for b in rig.pose.bones:
        b.matrix_basis = Matrix()
