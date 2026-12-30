# Author: Vu Le Minh
"""Melts a creature of the first kit into a soft one ("ver02"). Runs inside Blender.

The old model is the mould. Its solid parts are made again at a high detail, become distance fields, melt into
each other where they have one colour, and get fur, folds, grain or pits. Stickers and drawn lines are smoothed and
laid back on the new surface. Colours and bones are read off the mould, so every movement still fits.
What a boss gets beyond that is written in bosses_ver02.py.
"""
import colorsys
import math
import time

import bmesh
import bpy
import numpy as np
import openvdb
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

import kit
import people
import soft
from soft import Figure, Form, Skin, _bones, fade, ink, length, sculpt, smin

BAND = 9.0  # how many cells around a surface its distance is known


# ---- the mould ----------------------------------------------------------------------------------------------

class remembering:
    """While it is open every new Part keeps its colour rule and the shape it was first made in."""

    def __enter__(self):
        self.usual = usual = kit.Part.__init__

        def init(part, verts, faces, color, bone='root', outline=1.0):
            usual(part, verts, faces, color, bone, outline)
            part.rest, part.rule, part.first = part.verts.copy(), color if callable(color) else None, list(part.colors)
        kit.Part.__init__ = init

    def __exit__(self, *_):
        kit.Part.__init__ = self.usual


def mould(make, detail):
    """What `monster` in creatures.py was given, made again with `detail`."""
    r = make.recipe
    usual, kit.DETAIL = kit.DETAIL, detail
    try:
        with remembering():
            pieces, bones, clips, hip = r['build']()
    finally:
        kit.DETAIL = usual
    return r, pieces, bones, clips, hip


def weld(part):
    """Closes a solid whose sides do not share their corners, like the crystals: only a closed one has an inside."""
    if part.sticker or part.open:
        return
    first, own = {}, []
    for i, v in enumerate(part.verts):
        own.append(first.setdefault(tuple(round(c, 6) for c in v), i))
    edges = {}
    for f in part.faces:
        for a, b in zip(f, (*f[1:], f[0])):
            edges[frozenset((a, b))] = edges.get(frozenset((a, b)), 0) + 1
    if all(n > 1 for e, n in edges.items() if len(e) > 1):
        return
    usual, faces, colors = part.colors == part.first, [], []
    for f, c in zip(part.faces, part.colors):
        f = tuple(dict.fromkeys(own[i] for i in f))
        if len(f) > 2:
            faces.append(f)
            colors.append(c)
    part.faces, part.colors = faces, colors
    if usual:
        part.first = list(colors)


class Clay:
    """One part of the mould: its surface as a tree, colours and bones for any point near it, and a field."""

    cells = 300  # the longest side of its field

    def __init__(self, part, piece):
        self.part, self.piece, self.outline = part, piece, part.outline
        bm = bmesh.new()
        vs = [bm.verts.new(v) for v in part.verts]
        faces, colors = [], []
        for f, c in zip(part.faces, part.colors):
            try:
                faces.append(bm.faces.new([vs[i] for i in f]))
                colors.append(c)
            except ValueError:
                pass  # the same face twice
        bm.verts.index_update()
        bm.faces.index_update()
        if not (part.sticker or part.open):
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.normal_update()
        if part.sticker and sum(f.normal.y * f.calc_area() for f in bm.faces) > 0:
            bmesh.ops.reverse_faces(bm, faces=bm.faces)
            bm.normal_update()
        sharp = whole = 0.0
        for e in bm.edges:
            if len(e.link_faces) == 2:
                n = e.calc_length()
                whole += n
                sharp += n * (e.calc_face_angle(0) > 0.7)
        self.hard = sharp > 0.07 * whole
        self.area = sum(f.calc_area() for f in bm.faces)
        self.thick = 2 * abs(bm.calc_volume(signed=True)) / max(self.area, 1e-9)
        table = {tuple(sorted(v.index for v in f.verts)): i for i, f in enumerate(bm.faces)}
        color_of = np.array([ink(c) for c in colors])
        self.quads = [[v.index for v in f.verts] for f in bm.faces]
        tris, owner = [], []
        for loop in bm.calc_loop_triangles():
            tris.append([l.vert.index for l in loop])
            owner.append(table[tuple(sorted(v.index for v in loop[0].face.verts))])
        bm.free()
        self.verts, self.tris, self.owner = np.array(part.verts, float), np.array(tris), np.array(owner)
        self.lo, self.hi = self.verts.min(0), self.verts.max(0)
        self.face_color = color_of
        self.mean = color_of.mean(0)
        seen = np.unique(color_of.round(3), axis=0)
        self.motley = len(seen) > 1 and self._steps(seen)
        self.rule = part.rule if part.rule and part.colors == part.first else None
        sums, n = np.zeros((len(self.verts), 3)), np.zeros(len(self.verts))
        for i in range(3):
            np.add.at(sums, self.tris[:, i], color_of[self.owner])
            np.add.at(n, self.tris[:, i], 1)
        self.point_color = sums / np.maximum(n, 1)[:, None]
        rows = part.weights()
        self.names = sorted({b for r in rows for b in r})
        self.shares = np.array([[r.get(b, 0.0) for b in self.names] for r in rows])
        self._tree = None

    @staticmethod
    def _steps(colors):
        """Whether these colours lie apart; tones that run into each other do not."""
        c = np.sort(np.clip(colors[:400], 0, 1) ** 0.45, axis=0)
        return bool(np.diff(c, axis=0).max() > 0.045)

    @property
    def tree(self):
        self._tree = self._tree or BVHTree.FromPolygons(self.verts.tolist(), self.tris.tolist())
        return self._tree

    def nearest(self, pts):
        """The triangle under every point, the place in it, and the signed distance."""
        find = self.tree.find_nearest
        hits = [find(p) for p in pts.tolist()]
        at = np.array([h[0] for h in hits])
        way = np.array([h[1] for h in hits])
        tri = np.array([h[2] for h in hits])
        off = pts - at
        dist = length(off) * np.where((off * way).sum(1) < 0, -1, 1)
        a, b, c = (self.verts[self.tris[tri, i]] for i in range(3))
        u, v, w = b - a, c - a, at - a
        uu, uv, vv, wu, wv = (np.einsum('ij,ij->i', *k) for k in ((u, u), (u, v), (v, v), (w, u), (w, v)))
        det = np.maximum(uu * vv - uv * uv, 1e-18)
        s, t = (vv * wu - uv * wv) / det, (uu * wv - uv * wu) / det
        k = np.clip(np.stack([1 - s - t, s, t], 1), 0, 1)
        return tri, k / np.maximum(k.sum(1), 1e-9)[:, None], dist

    def _mixed(self, values, tri, k):
        return (values[self.tris[tri]] * k[:, :, None]).sum(1)

    def color(self, pts, h, tri=None, k=None):
        """Colours at points. A rule of the mould is asked at several spots around each, so its edges come out smooth."""
        if tri is None:
            tri, k, _ = self.nearest(pts)
        if self.rule is None:
            flat, even = self.face_color[self.owner[tri]], self._mixed(self.point_color, tri, k)
            jump = np.abs(flat - even).max(1)
            return np.where((jump < 0.07)[:, None], even, flat)
        rest = self._mixed(self.part.rest, tri, k)
        known, out = {}, np.zeros((len(pts), 3))
        spots = np.array([(0, 0, 0), (1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)]) * h * 0.55
        for s in spots:
            codes = [self.rule(*q) for q in (rest + s).tolist()]
            for c in set(codes) - known.keys():
                known[c] = ink(c)
            out += np.array([known[c] for c in codes])
        return out / len(spots)

    def bones(self, tri, k):
        return self._mixed(self.shares, tri, k)

    # -- its field

    def _rounded(self):
        """The mould without its flat faces, unless it is meant to have edges."""
        if self.hard:
            return self.verts, self.quads
        mesh = bpy.data.meshes.new('round')
        mesh.from_pydata(self.verts.tolist(), [], self.quads)
        return _subdivided(mesh, 1)[:2]

    def field(self, h, smooth=1):
        size = self.hi - self.lo
        cell = max(h * 0.95, float(size.max()) / self.cells)
        verts, faces = self._rounded()
        tris = np.array([(f[0], f[i], f[i + 1]) for f in faces for i in range(1, len(f) - 1)], np.uint32)
        grid = openvdb.FloatGrid.createLevelSetFromPolygons(np.asarray(verts, np.float32), triangles=tris, transform=openvdb.createLinearTransform(voxelSize=cell), halfWidth=BAND)
        lo, hi = (np.array(v) for v in grid.evalActiveVoxelBoundingBox())
        box = np.empty(hi - lo + 1, np.float32)
        grid.copyToArray(box, ijk=tuple(int(v) for v in lo))
        for _ in range(smooth):  # takes the edge off
            for axis in range(3):
                pad = np.concatenate([np.take(box, [0], axis), box, np.take(box, [-1], axis)], axis)
                a, b, c = (np.take(pad, range(i, i + box.shape[axis]), axis) for i in (0, 1, 2))
                box = 0.25 * a + 0.5 * b + 0.25 * c
        return _read(box, lo * cell, cell), self.lo - cell, self.hi + cell


def _read(box, origin, cell):
    """A field from a block of distances, without the steps of its cells."""
    n = np.array(box.shape)
    flat = box.ravel()
    step = np.array((n[1] * n[2], n[2], 1))

    def fn(p):
        q = (p - origin) / cell
        inside = np.clip(q, 1, n - 2)
        out = length(q - inside) * cell
        mid = np.clip(np.round(inside).astype(np.int64), 1, n - 2)
        t = (inside - mid).astype(np.float32)
        w = np.stack([0.5 * (0.5 - t) ** 2, 0.75 - t * t, 0.5 * (0.5 + t) ** 2])  # w[which neighbour][point][axis]
        base = mid @ step
        d = np.zeros(len(p), np.float32)
        for i in range(3):
            for j in range(3):
                wij = w[i, :, 0] * w[j, :, 1]
                at = base + (i - 1) * step[0] + (j - 1) * step[1]
                d += wij * (w[0, :, 2] * flat[at - 1] + w[1, :, 2] * flat[at] + w[2, :, 2] * flat[at + 1])
        return d + out
    return fn


def _subdivided(mesh, levels, corners=0.0):
    """Points, faces and directions after Catmull and Clark; with `corners` sharp turns of an open edge stay."""
    obj = bpy.data.objects.new('round', mesh)
    bpy.context.scene.collection.objects.link(obj)
    if corners:
        bm = bmesh.new()
        bm.from_mesh(mesh)
        layer = bm.verts.layers.float.new('crease_vert')
        for v in bm.verts:
            rim = [e for e in v.link_edges if e.is_boundary]
            if len(rim) == 2:
                a, b = (e.other_vert(v).co - v.co for e in rim)
                if a.length > 0 and b.length > 0 and math.pi - a.angle(b) > corners:
                    v[layer] = 1.0
        bm.to_mesh(mesh)
        bm.free()
    mod = obj.modifiers.new('round', 'SUBSURF')
    mod.levels, mod.boundary_smooth = levels, 'ALL'
    out = obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    pts, way = np.empty(len(out.vertices) * 3), np.empty(len(out.vertices) * 3)
    out.vertices.foreach_get('co', pts)
    out.vertices.foreach_get('normal', way)
    faces = [tuple(f.vertices) for f in out.polygons]
    bpy.data.objects.remove(obj)
    bpy.data.meshes.remove(mesh)
    return pts.reshape(-1, 3), faces, way.reshape(-1, 3)


# ---- grain ----------------------------------------------------------------------------------------------------

def _hash(i, j, k, seed):
    n = (i * 73856093) ^ (j * 19349663) ^ (k * 83492791) ^ (seed * 2654435761)
    n = (n ^ (n >> 13)) * 1274126177
    return ((n ^ (n >> 16)) & 0xffffff) / 0xffffff


def noise(q, seed=0):
    """Soft chance between 0 and 1; one bump for every step of q."""
    i = np.floor(q).astype(np.int64)
    f = q - i
    f = f * f * (3 - 2 * f)
    out = np.zeros(len(q))
    for a in (0, 1):
        wa = f[:, 0] if a else 1 - f[:, 0]
        for b in (0, 1):
            wb = wa * (f[:, 1] if b else 1 - f[:, 1])
            for c in (0, 1):
                out += wb * (f[:, 2] if c else 1 - f[:, 2]) * _hash(i[:, 0] + a, i[:, 1] + b, i[:, 2] + c, seed)
    return out


def spots(q, seed=0, spread=0.8):
    """Distance to the nearest of many scattered spots, one for every step of q, and a number of that spot."""
    i = np.floor(q).astype(np.int64)
    best, who = np.full(len(q), 9.0), np.zeros(len(q))
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            for c in (-1, 0, 1):
                g = (i[:, 0] + a, i[:, 1] + b, i[:, 2] + c)
                r = [_hash(*g, seed + s) for s in (1, 2, 3)]
                d = sum((g[k] + 0.5 + spread * (r[k] - 0.5) - q[:, k]) ** 2 for k in range(3))
                near = d < best
                best, who = np.where(near, d, best), np.where(near, r[0], who)
    return np.sqrt(best), who


def frame(flow):
    """Two directions across a third."""
    w = np.array(flow, float)
    w /= np.linalg.norm(w)
    u = np.cross(w, (0.31, 0.9, 0.29))
    u /= np.linalg.norm(u)
    return u, np.cross(w, u), w


def tuft(s):
    """How high a tuft of hair is along its way: it rises slowly and ends in a soft step."""
    return s ** 1.5 * (1 - fade(s, 0.88, 1.0))


def fur(long=0.06, wide=0.0085, deep=0.0032, flow=(0, 0, -1), seed=0):
    """Combed hair: soft strands in overlapping clumps along `flow`."""
    u, v, w = frame(flow)
    wide = wide * 1.35  # finer strands than the net can hold show as specks

    def by(p):
        wave = 0.35 * wide * np.sin(p @ w / long * 5 + 9 * noise(p / 0.05, seed + 7))
        a, b, c = (p @ u + wave) / wide, (p @ v + wave) / wide, p @ w / long
        strand = np.abs(2 * noise(np.stack([a, b, c * 0.7], 1), seed) - 1)
        clump = noise(np.stack([a / 2.6, b / 2.6, c * 0.2], 1), seed + 5)
        return deep * (0.9 * tuft((c + 2.2 * clump) % 1) - 0.5 - 0.8 * (1 - strand) ** 2.5)
    by.hairy = True
    return by


def folds(deep=0.003, wide=0.045, flow=(0, 0, 1), long=0.16, seed=0):
    """Soft folds of cloth that run along `flow`."""
    u, v, w = frame(flow)

    def by(p):
        n = noise(np.stack([p @ u / wide, p @ v / wide, p @ w / long], 1), seed)
        m = noise(p / (wide * 0.55), seed + 4)
        return deep * (1.4 * np.abs(2 * n - 1) - 0.7 + 0.5 * (m - 0.5))
    return by


def rough(deep=0.0016, wide=0.02, pits=0.0, seed=0):
    """Hewn stone or clay; `pits` is how deep small holes are."""
    def by(p):
        out = deep * (noise(p / wide, seed) + 0.5 * noise(p / wide * 2.3, seed + 1) + 0.3 * noise(p / wide * 5, seed + 2) - 0.9)
        if pits:
            d, who = spots(p / (wide * 0.95), seed + 9)
            out = out - pits * (1 - fade(d, 0.1, 0.32)) * (who > 0.45)
        return out
    return by


def grain(deep=0.0014, wide=0.012, long=0.22, flow=(0, 0, 1), seed=0):
    """Lines of wood along `flow`."""
    u, v, w = frame(flow)

    def by(p):
        q = np.stack([p @ u / wide / 2.4, p @ v / wide / 2.4, p @ w / long], 1)
        n = noise(q, seed) * 5
        return -deep * (1 - fade(np.abs((n % 1) - 0.5), 0.0, 0.2))
    return by


def crumbs(size=0.012, deep=0.002, seed=0, inward=False):
    """Close little bumps, or holes like in a sponge cake."""
    def by(p):
        d, who = spots(p / size, seed)
        k = 1 - fade(d, 0.05, 0.75)
        return -deep * k * (who > 0.35) if inward else deep * (k - 0.5)
    return by


def fur_from(center, long=0.06, wide=0.0085, deep=0.0032, seed=0, reach=0.25):
    """Hair that is combed away from a point; `reach` is how far off its strands are `wide`."""
    c, wide = np.array(center, float), wide * 1.35

    def by(p):
        d = p - c
        r = np.maximum(length(d), 1e-4)
        a = d / r[:, None] * reach / wide + 0.3 * noise(p / 0.05, seed + 7)[:, None]
        t = (r / long)[:, None]
        strand = np.abs(2 * noise(a + 0.7 * t * 0.3, seed) - 1)
        return deep * (0.9 * tuft((r / long + 2.2 * noise(a / 2.6, seed + 5)) % 1) - 0.5 - 0.8 * (1 - strand) ** 2.5)
    by.hairy = True
    return by


def scales(size=0.032, deep=0.0022, about=(0, 0), rows=1.0):
    """Overlapping scales in rows around an upright axis."""
    def by(p):
        a = np.arctan2(p[:, 0] - about[0], about[1] - p[:, 1])
        n = max(8, round(2 * math.pi * 0.24 / size))
        v = p[:, 2] / (size * 0.62 * rows)
        best = np.zeros(len(p))
        for k in (0, 1):
            row = np.floor(v) + k
            u = a / (2 * math.pi) * n + 0.5 * (row % 2)
            du, dv = (u % 1) - 0.5, v - row + 0.9
            r = np.sqrt((du * 1.7) ** 2 + (dv * 0.8 - 0.75) ** 2)
            best = np.maximum(best, np.where(r < 1, (1.15 - 0.5 * dv) * fade(1 - r, 0, 0.18), 0))
        return deep * (best - 0.5)
    return by


def knit(rows=0.013, wide=0.012, deep=0.0022, flow=(0, 0, 1), seed=0):
    """Rows of stitches."""
    u, v, w = frame(flow)

    def by(p):
        z = p @ w / rows
        a = (p @ u + p @ v) / wide
        return deep * (np.abs(np.sin(math.pi * (a + 0.32 * np.abs((z % 1) - 0.5)))) ** 0.7 * (0.55 + 0.45 * np.abs(np.sin(math.pi * z))) - 0.5)
    return by


def rings(step=0.02, deep=0.0018, flow=(0, 0, 1), wave=0.0, seed=0):
    """Grooves across `flow`: horns, carrots, thrown clay."""
    w = np.array(flow, float) / np.linalg.norm(flow)

    def by(p):
        z = p @ w / step + (wave * noise(p / 0.06, seed) if wave else 0)
        return -deep * (1 - fade(np.abs((z % 1) - 0.5), 0.02, 0.28))
    return by


def both_of(*several):
    def by(p):
        return sum(f(p) for f in several)
    by.hairy = any(getattr(f, 'hairy', False) for f in several)
    return by


def where(share, by):
    """A grain only in some places: `share` of the points, from 0 to 1."""
    def some(p):
        return share(p) * by(p)
    some.hairy = getattr(by, 'hairy', False)
    return some


def grained(form, by, most=0.012):
    """Like swell, but works the grain out only where the surface is."""
    def fn(p):
        d = np.array(form(p), float)
        near = np.abs(d) < most + soft.PAD * 0.4
        if near.any():
            d[near] -= by(p[near])
        return d
    return Form(fn, form.lo - most * 0.5, form.hi + most * 0.5)


# ---- paint --------------------------------------------------------------------------------------------------------

def laid(color, code, share):
    """Another colour over a colour."""
    s = np.broadcast_to(np.clip(share, 0, 1), (len(color),))[:, None]
    return color * (1 - s) + ink(code) * s


def cracks(p, size, seed=0, thin=0.05):
    """1 on thin lines between scattered fields."""
    q = p + 0.004 * (noise(p / 0.02, seed + 3) - 0.5)[:, None]
    best, second = np.full(len(p), 9.0), np.full(len(p), 9.0)
    i = np.floor(q / size).astype(np.int64)
    for x in (-1, 0, 1):
        for y in (-1, 0, 1):
            for z in (-1, 0, 1):
                g = (i[:, 0] + x, i[:, 1] + y, i[:, 2] + z)
                d = np.sqrt(sum((g[k] + 0.5 + 0.8 * (_hash(*g, seed + 1 + k) - 0.5) - q[:, k] / size) ** 2 for k in range(3)))
                second = np.where(d < best, best, np.minimum(second, d))
                best = np.minimum(best, d)
    return 1 - fade(second - best, 0.0, thin)


def warmer(c, k):
    """A colour a step lighter (k above 0) or deeper, never greyer."""
    c = np.clip(c, 0, 1)
    light = c + (1 - c) * np.array((1.0, 0.94, 0.86))
    dark = c * np.array((0.62, 0.5, 0.6))
    k = np.asarray(k)[:, None]
    return np.where(k > 0, c + (light - c) * k, c + (dark - c) * -k)


class Lump:
    """Several clays that melt together."""

    def __init__(self, clays, k=0.01, h=None, by=None, look='cloth', smooth=None, tint=None, tone=1.0, folds=None, edge=0.0, outline=1.0, share=0.26, mix=None, bend=0.009, shade=None, slit=None):
        hairy = getattr(by, 'hairy', False)  # between hairs it does not get as dark as in folds
        folds, self.shade = (0.3 if hairy else 0.9) if folds is None else folds, (0.6 if hairy else 1.0) if shade is None else shade
        self.clays, self.look, self.tint, self.tone, self.folds, self.edge, self.line, self.share = clays, look, tint, tone, folds, edge, outline, share
        thin = min(c.thick for c in clays)
        self.h = h or float(np.clip(thin / 4.2, 0.0017, 0.0036))
        self.mix, self.bend = mix or self.h * 0.5, bend  # over how much the colours and the bones of two parts run into each other
        made = [c.field(self.h, (2 if c.hard else 1) if smooth is None else smooth) for c in clays]
        self.fields = [Form(*m) for m in made]
        self.los, self.his = np.array([f.lo for f in self.fields]), np.array([f.hi for f in self.fields])
        self.slit = slit  # below this height an arm does not grow together with the body it touches
        self.plain = Form(self._melted(k), self.los.min(0) - 0.002, self.his.max(0) + 0.002)
        self.form = grained(self.plain, by) if by else self.plain

    def _melted(self, k):
        """Fingers and toes melt less than the rest, or they would be lost."""
        small = [self._finger(c) for c in self.clays]
        order = sorted(range(len(small)), key=lambda i: small[i])

        def fn(p):
            lo, hi = p.min(0), p.max(0)
            gap = np.sqrt((np.maximum(0, np.maximum(self.los - hi, lo - self.his)) ** 2).sum(1))
            reach = soft.PAD + 2.5 * k
            out, sides = None, [None, None]
            for i in order:
                if gap[i] > reach:
                    continue
                d = self.fields[i](p)
                out = d if out is None else smin(out, d, min(k, 0.0045) if small[i] else k)
                if self.slit:
                    side = int(self.clays[i].names[0].startswith(('arm', 'hand', 'finger')))
                    sides[side] = d if sides[side] is None else np.minimum(sides[side], d)
            if self.slit and sides[0] is not None and sides[1] is not None:
                out = np.maximum(out, 0.018 - 0.06 * fade(p[:, 2], self.slit, self.slit + 0.05) - np.abs(sides[0] - sides[1]))
            return np.full(len(p), float(gap.min())) if out is None else out
        return fn

    def _finger(self, clay):
        """A small part on a hand or a foot, next to a larger one."""
        if not all(n.startswith(('hand', 'foot')) for n in clay.names):
            return False
        size = lambda c: float(np.prod(c.hi - c.lo)) ** (1 / 3)
        return size(clay) < 0.62 * max(size(c) for c in self.clays if set(c.names) & set(clay.names))

    def _near(self, pts):
        """For every clay the points it takes part in: which, how far, colours come later."""
        far = np.full((len(self.clays), len(pts)), 9.0, np.float32)
        for i, f in enumerate(self.fields):
            at = np.nonzero(((pts > f.lo - 0.02) & (pts < f.hi + 0.02)).all(1))[0]
            if len(at):
                far[i, at] = f(pts[at])
        return far - far.min(0)

    def skin(self):
        state = {}

        def paint(pts, normal):
            far = self._near(pts)
            color, total = np.zeros((len(pts), 3)), np.zeros(len(pts))
            state['bones'], state['line'] = {}, np.zeros(len(pts))
            held = np.zeros(len(pts))
            for i, clay in enumerate(self.clays):
                wc, wb = np.exp(-far[i] / self.mix), np.exp(-far[i] / self.bend)
                at = np.nonzero(wb > 0.03)[0]
                if not len(at):
                    continue
                tri, k, _ = clay.nearest(pts[at])
                shares = clay.bones(tri, k)
                for j, name in enumerate(clay.names):
                    state['bones'].setdefault(name, np.zeros(len(pts)))[at] += wb[at] * shares[:, j]
                held[at] += wb[at]
                own = wc[at] > 0.03
                color[at[own]] += clay.color(pts[at[own]], self.h, tri[own], k[own]) * wc[at[own], None]
                total[at[own]] += wc[at[own]]
                state['line'][at[own]] += wc[at[own]] * clay.outline
            state['line'] /= np.maximum(total, 1e-9)
            for name in state['bones']:
                state['bones'][name] /= np.maximum(held, 1e-9)
            color /= np.maximum(total, 1e-9)[:, None]
            blot = noise(pts / 0.09, 11) + 0.5 * noise(pts / 0.03, 12) - 0.75
            up = 0.055 * normal[:, 2] - 0.03
            shift = self.tone * (0.1 * blot + up)
            if self.edge:  # light on what sticks out
                e = self.h * 2.2
                shift = shift + self.edge * np.clip((soft._many(self.form, pts - normal * e) + e) / e - 0.12, 0, 0.8)
            color = warmer(color, shift)
            return self.tint(pts, normal, color) if self.tint else color
        def borders(pts):
            far = self._near(pts)
            first, color = far.argmin(0), np.zeros((len(pts), 3))
            for i, clay in enumerate(self.clays):
                at = np.nonzero(first == i)[0]
                if len(at):
                    color[at] = clay.color(pts[at], self.h) if clay.motley else clay.mean
            return color
        means = [c.mean for c in self.clays]
        many = any(c.motley for c in self.clays) or max(hue_gap(means[0], m) for m in means) > 0.05
        s = sculpt(self.form, self.h, paint, 'root', self.line, self.look, folds=self.folds, shade=self.shade, share=self.share, borders=borders if many else None)
        s.bones = state['bones']
        s.outline = s.outline * state['line']
        return s


def upright(n, turn=0.0):
    """The axes of something that lies on a surface with direction n: across, up, out."""
    n = np.array(n, float) / np.linalg.norm(n)
    u = np.cross((0, 0, 1.0), n)
    u = u / np.linalg.norm(u) if np.linalg.norm(u) > 1e-3 else np.array((1.0, 0, 0))
    v = np.cross(n, u)
    c, s = math.cos(turn), math.sin(turn)
    return np.stack([u * c + v * s, v * c - u * s, n], 1)


def pebble(p, n, size, turn=0.0, lift=0.0, power=2.0):
    """A little egg on a surface: its width, height and thickness."""
    return soft.egg(np.array(p) + np.array(n) * lift, size, power, rot=upright(n, turn))


# ---- the whole creature --------------------------------------------------------------------------------------------

def hue_gap(a, b):
    """How different two colours (as light) look."""
    a, b = np.clip(a, 0, 1) ** 0.45, np.clip(b, 0, 1) ** 0.45
    return float(np.abs(a - b).max())


class Creature:
    """Reads a mould and sorts its parts. `rules` is a list of (pieces, colours, settings); the first that fits counts.
    pieces: names or None for all; colours: hex codes the mean colour has to be near to, or None."""

    welds = False  # whether solids with loose sides are closed first

    def __init__(self, make, rules=(), melt=(), detail=1.7, skip=None, apart=0.13, levels=2):
        self.recipe, pieces, self.bones, self.clips, self.hip = mould(make, detail)
        self.rules, self.levels = rules, levels
        self.lumps, self.flat, self.bare = [], [], {}
        home = {b: a for a, *rest in melt for b in (a, *rest)}
        solid = []
        for piece, parts in pieces.items():
            for i, part in enumerate(parts):
                if skip and skip(piece, i, part):
                    continue
                if self.welds:
                    weld(part)
                clay = Clay(part, home.get(piece, piece))
                if part.bare:
                    self.bare.setdefault(piece, []).append(clay)
                elif part.sticker or part.open or not part.outline or clay.thick < 0.0022:
                    self.flat.append(clay)
                else:
                    solid.append(clay)
        groups = []
        for clay in solid:
            set_ = self.settings(clay)
            clay.fine = 0 if clay.thick > 0.011 else 1
            for g in groups:
                o = g[0]
                if o.piece == clay.piece and o.hard == clay.hard and o.fine == clay.fine and self.settings(o) is set_ and (hue_gap(o.mean, clay.mean) < apart or (set_ and set_.get('all'))):
                    g.append(clay)
                    break
            else:
                groups.append([clay])
        self.groups = groups

    def settings(self, clay):
        for names, colors, how in self.rules:
            if (names is None or clay.piece in names) and (colors is None or any(hue_gap(clay.mean, ink(c)) < 0.09 for c in colors)):
                return how
        return None

    def build(self):
        out = {}
        for g in self.groups:
            how = {k: v for k, v in (self.settings(g[0]) or {}).items() if k not in ('all', 'flat', 'still')}
            if g[0].hard:
                how.setdefault('k', 0.003)
                how.setdefault('edge', 0.3)
            lump = Lump(g, **how)
            lump.piece = g[0].piece
            self.lumps.append(lump)
            start = time.time()
            out.setdefault(lump.piece, []).append(lump.skin())
            if time.time() - start > 15:
                print('SLOW', self.recipe['name'], lump.piece, len(g), 'parts', round(time.time() - start), 'seconds')
        for clay in self.flat:
            out.setdefault(clay.piece, []).append(self.sticker(clay))
        self.skins = out
        self.bare_skins = {piece: [self.sheet(c) for c in clays] for piece, clays in self.bare.items()}
        return out

    def form(self, *pieces):
        """The finished surface of some pieces, to put more things on."""
        return soft.join(0, *[l.form for l in self.lumps if l.piece in pieces or not pieces])

    def follow(self, *pieces):
        """Bones for new things: those of the finished surface next to them."""
        group = [s for piece in (pieces or self.skins) for s in self.skins[piece]]
        base = np.concatenate([s.pts[::3] for s in group])
        names = sorted({b for s in group for b in s.bones})
        table = np.concatenate([np.stack([np.broadcast_to(s.bones.get(b, 0.0), len(s.pts))[::3] for b in names], 1) for s in group])
        tree = KDTree(len(base))
        for i, q in enumerate(base.tolist()):
            tree.insert(q, i)
        tree.balance()

        def bone(p):
            at = np.array([tree.find(q)[1] for q in p.tolist()])
            return dict(zip(names, table[at].T))
        return bone

    def scatter(self, pieces, count, pick=None, apart=0.04, seed=1):
        """Places on the finished surface: (point, direction). `pick` tells which points will do."""
        group = [s for piece in pieces for s in self.skins[piece] if s.look not in ('eye', 'drawn')]
        pts, way = np.concatenate([s.pts for s in group]), np.concatenate([s.normal for s in group])
        ok = np.nonzero(pick(pts, way))[0] if pick else np.arange(len(pts))
        chance, out = np.random.default_rng(seed), []
        for i in chance.permutation(ok):
            if all(((pts[i] - q) ** 2).sum() > apart ** 2 for q, _ in out):
                out.append((pts[i], way[i]))
                if len(out) == count:
                    break
        return out

    def lay(self, pts):
        """Moves points so that they are as far from the new surface as they were from the old one."""
        near = [l for l in self.lumps if ((l.form.hi > pts.min(0) - 0.02) & (l.form.lo < pts.max(0) + 0.02)).all()]
        if not near:
            return pts
        all_ = soft.join(0, *[l.form for l in near])
        d0 = np.full(len(pts), 9.0)
        for l in near:
            for c in l.clays:
                if ((c.hi > pts.min(0) - 0.02) & (c.lo < pts.max(0) + 0.02)).all():
                    d = c.nearest(pts)[2]
                    d0 = np.minimum(d0, d)
        for _ in range(2):
            d1, way = soft._slope(all_, pts, 0.0012)
            way /= np.maximum(length(way), 1e-6)[:, None]
            k = 1 - fade(np.abs(d0), 0.022, 0.034)
            want = np.where(d0 > 0.0004, np.maximum(d0, 0.0016), d0)
            pts = pts + way * (np.clip(want - d1, -0.02, 0.02) * k)[:, None]
        return pts

    def sheet(self, clay, levels=1, look='drawn', shade=0.0):
        mesh = bpy.data.meshes.new('flat')
        mesh.from_pydata(clay.verts.tolist(), [], clay.quads)
        pts, faces, way = _subdivided(mesh, levels, 0.55)
        tris = np.array([(f[0], f[i], f[i + 1]) for f in faces for i in range(1, len(f) - 1)])
        tri, k, _ = clay.nearest(pts)
        shares = clay.bones(tri, k)
        return Skin(pts, tris, way, clay.color(pts, 0.002, tri, k), dict(zip(clay.names, shares.T)), 0.0, look, shade)

    def sticker(self, clay):
        how = self.settings(clay) or {}
        size = float((clay.hi - clay.lo).max())
        many = len(clay.quads)
        levels = min(self.levels, 1 if many > 700 else 2)
        s = self.sheet(clay, 0 if clay.hard and not clay.part.sticker and not clay.part.open else levels, 'eye' if size < 0.3 else 'drawn', 0.4)
        if not how.get('still'):
            s.pts = self.lay(s.pts)
        a, b, c = (s.pts[s.faces[:, i]] for i in range(3))
        flat = np.cross(b - a, c - a)
        way = np.zeros_like(s.pts)
        for i in range(3):
            np.add.at(way, s.faces[:, i], flat)
        s.normal = way / np.maximum(length(way), 1e-15)[:, None]
        if how.get('flat'):
            for key, v in how['flat'].items():
                setattr(s, key, v)
        return s


def figure(creature, skins, title):
    """The finished model with the movements of the old one."""
    r = creature.recipe
    size = r['size']
    model = Figure('monsters', f"{r['name']}-ver02", title)
    model.line, model.glass = soft.LINE * max(1.0, size) ** 0.72, r['glass']
    for piece, group in skins.items():
        for s in group:
            s.pts = s.pts * size
        model.pieces[piece] = group
    model.bare = creature.bare_skins
    for group in model.bare.values():
        for s in group:
            s.pts = s.pts * size
    model.bones = {b: (up, tuple(v * size for v in a), tuple(v * size for v in c)) for b, (up, a, c) in creature.bones.items()}
    hip = creature.hip
    model.clips = [(n, f, people._sized(m, size * (hip / 0.36 if hip else 1))) for n, f, m in creature.clips]
    return model
