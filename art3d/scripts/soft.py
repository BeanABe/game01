# Author: Vu Le Minh
"""The second shape kit ("ver02"): soft figures without seams. Runs inside Blender.

A shape is a distance field: a function that tells for many points at once how far they are from the
surface, negative inside. Fields melt into each other, get puffs, folds and grooves, and are then
turned into an even net of small faces. Colours are painted on the points, so a colour can fade.
Axes and bones are those of kit.py; one unit is one metre.
"""
import json
import math
import os
import pickle
import subprocess
import threading
import time
from concurrent.futures import ThreadPoolExecutor

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

import joints  # noqa: E402
import kit

try:
    import msvcrt
except ImportError:  # only Windows has it
    msvcrt = None

PIECES = [p for p in os.environ.get('PIECES', '').split(',') if p]  # only these are made anew, the others come from the last build
SHAPE = bool(os.environ.get('SHAPE'))  # only to look at the shape: no light is worked out
HELPERS = ThreadPoolExecutor(int(os.environ.get('THREADS', 6)))
ROUGH = float(os.environ.get('ROUGH', 1))  # above 1: a quick draft with larger faces, only to look at
FAR, NEAR = 0.05, 0.022
ROOM = 0.03  # how large the neighbourhoods are in which points are worked out; larger is faster where few shapes meet
PAD = FAR  # a shape farther away than this does not matter to a group of points; less for points that lie on the surface


# ---- what is being made, for tools/progress.mjs ------------------------------------------------------

_job = {}


def track(name, category):
    """Tells the progress page that a model is begun."""
    _job.clear()
    _job.update(name=name, category=category, pid=os.getpid(), started=time.time(), parts=0)
    report('shaping')


def report(stage=None, **more):
    if not _job:
        return
    _job.update(more, stage=stage or _job['stage'], at=time.time())
    try:
        folder = kit.ROOT / 'progress'
        folder.mkdir(exist_ok=True)
        fresh = folder / f"{_job['name']}.{os.getpid()}.tmp"
        fresh.write_text(json.dumps(_job), encoding='utf8')
        fresh.replace(folder / f"{_job['name']}.json")
    except OSError:
        pass  # somebody is reading it just now; the next report will do


# ---- pieces of the last build, so that a new collar does not cost a new head ------------------------------

def wanted(piece):
    return not PIECES or piece in PIECES


def _shelf(name, piece):
    return kit.ROOT / 'cache' / name / f"{piece.replace(' ', '_')}.pickle"


def keep_piece(name, piece, skins):
    if ROUGH == 1 and not SHAPE:
        _shelf(name, piece).parent.mkdir(parents=True, exist_ok=True)
        _shelf(name, piece).write_bytes(pickle.dumps([s.__dict__ for s in skins], protocol=5))
    return skins


def last_pieces(name):
    """What the last build made and nobody wants anew: {piece: skins}."""
    out = {}
    for f in sorted((kit.ROOT / 'cache' / name).glob('*.pickle')) if PIECES else []:
        piece = f.stem.replace('_', ' ')
        if not wanted(piece):
            out[piece] = [_revived(d) for d in pickle.loads(f.read_bytes())]
    return out


def _revived(state):
    s = Skin.__new__(Skin)
    s.__dict__.update(state)
    return s


SHARE = [int(x) for x in os.environ.get('SHARE', '0/1').split('/')]  # 2/6: this program makes only every sixth piece, others the rest
_met = []


def kept(name, piece, make):
    """A piece from the last build if it is not asked for, else made now and kept for the next time."""
    f = _shelf(name, piece)
    if SHARE[1] > 1:
        if wanted(piece):
            _met.append(piece)
            if (len(_met) - 1) % SHARE[1] == SHARE[0]:
                keep_piece(name, piece, make())
        return []
    if not wanted(piece) and f.exists():
        return [_revived(d) for d in pickle.loads(f.read_bytes())]
    return keep_piece(name, piece, make())


# ---- fields -----------------------------------------------------------------------------------------

class Form:
    def __init__(self, fn, lo, hi):
        self.fn, self.lo, self.hi = fn, np.array(lo, float), np.array(hi, float)

    def __call__(self, p):
        return self.fn(p)


def length(v):
    return np.sqrt(np.einsum('ij,ij->i', v, v))


def fade(v, low, high):
    t = np.clip((v - low) / (high - low), 0, 1)
    return t * t * (3 - 2 * t)


def bump(v, at, wide):
    return np.exp(-((v - at) / wide) ** 2)


def spin(rx=0, ry=0, rz=0):
    return np.array(kit.turned(rx, ry, rz))


def egg(center, radius, p=2.0, q=None, rot=None):
    """A ball, egg or rounded box: p is how boxy it is seen from above, q seen from the side."""
    c, r, q = np.array(center, float), np.array(radius, float), q or p
    m = np.eye(3) if rot is None else rot

    def fn(at):
        x, y, z = (np.abs((at - c) @ m) / r + 1e-9).T
        u = (x ** p + y ** p) ** (1 / p)
        f = (u ** q + z ** q) ** (1 / q)
        k = (u / f) ** (q - 1)
        g = np.sqrt((k * (x / u) ** (p - 1) / r[0]) ** 2 + (k * (y / u) ** (p - 1) / r[1]) ** 2 + ((z / f) ** (q - 1) / r[2]) ** 2)
        return (f - 1) / g
    far = np.abs(m) @ r
    return Form(fn, c - far, c + far)


def curve(points, steps=5, closed=False):
    """A smooth line through points; extra columns are blended too."""
    pts = np.array(points, float)
    if not steps or len(pts) < 3 and not closed:
        return pts
    ext = np.vstack([pts[-1], pts, pts[0], pts[1]]) if closed else np.vstack([2 * pts[0] - pts[1], pts, 2 * pts[-1] - pts[-2]])
    out = []
    for i in range(len(ext) - 3):
        a, b, c, d = ext[i:i + 4]
        for s in range(steps):
            t = s / steps
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out + [pts[0] if closed else pts[-1]])


def rope(points, steps=5, flat=1.0, side=None, closed=False):
    """A sausage along (x, y, z, radius) points. flat < 1 squeezes it; it stays wide along `side`."""
    line = curve(points, steps, closed)
    line[:, 3] = np.maximum(line[:, 3], 5e-4)
    a, b = line[:-1, :3], line[1:, :3]
    ra, rb = line[:-1, 3], line[1:, 3]
    ab = b - a
    l2 = np.maximum((ab ** 2).sum(1), 1e-12)
    frames = None
    if flat != 1.0:
        s = np.array(side, float)
        s = np.broadcast_to(s, ab.shape) if s.ndim == 1 else s[:len(ab)]
        t = ab / np.sqrt(l2)[:, None]
        u = s - t * (s * t).sum(1)[:, None]
        u /= np.maximum(np.linalg.norm(u, axis=1), 1e-6)[:, None]
        frames = np.cross(t, u)  # the thin way
    most = np.maximum(ra, rb)[:, None]
    low, high = np.minimum(a, b) - most, np.maximum(a, b) + most

    def fn(at):
        gap = np.sqrt((np.maximum(0, np.maximum(low - at.max(0), at.min(0) - high)) ** 2).sum(1))
        reach = max(PAD + getattr(_reach, 'more', 0.0), gap.min())  # inside a melted shape a rope has to be exact from farther away, or the surface swells
        best = np.full(len(at), reach)
        for i in np.nonzero(gap <= reach)[0]:  # what is farther away does not matter
            w = at - a[i]
            t = np.clip(w @ ab[i] / l2[i], 0, 1)
            w = w - t[:, None] * ab[i]
            r = ra[i] + (rb[i] - ra[i]) * t
            if frames is None:
                d = length(w) - r
            else:
                v = w @ frames[i]
                rest = np.einsum('ij,ij->i', w, w) - v * v
                f = np.sqrt(np.maximum(rest, 0) + (v / flat) ** 2) + 1e-9
                g = np.sqrt(np.maximum(rest, 0) + v * v / flat ** 4) / f + 1e-9
                d = (f - r) / g
            np.minimum(best, d, out=best)
        return best
    r = line[:, 3].max()
    return Form(fn, line[:, :3].min(0) - r, line[:, :3].max(0) + r)


def loft(rows, p=2.2, k=0.01, steps=6):
    """A body from level slices (z, centre x, centre y, half width, half depth), with ends rounded by k."""
    line = curve(rows, steps)
    zs = line[:, 0]
    z0, z1 = rows[0][0], rows[-1][0]

    def fn(at):
        z = np.clip(at[:, 2], z0, z1)
        cx, cy, rx, ry = (np.interp(z, zs, line[:, i]) for i in range(1, 5))
        x, y = np.abs(at[:, 0] - cx) / rx + 1e-9, np.abs(at[:, 1] - cy) / ry + 1e-9
        f = (x ** p + y ** p) ** (1 / p)
        g = np.sqrt(((x / f) ** (p - 1) / rx) ** 2 + ((y / f) ** (p - 1) / ry) ** 2)
        return smax((f - 1) / g, np.maximum(z0 - at[:, 2], at[:, 2] - z1), k)
    wide = lambda c, r, s: (line[:, c] + s * line[:, r])
    return Form(fn, (wide(1, 3, -1).min(), wide(2, 4, -1).min(), z0), (wide(1, 3, 1).max(), wide(2, 4, 1).max(), z1))


def smin(a, b, k):
    if k <= 0:
        return np.minimum(a, b)
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.minimum(a, b) - h * h * k / 4


def smax(a, b, k):
    return -smin(-a, -b, k)


_reach = threading.local()


class _wider:
    """Inside a melted shape its pieces have to know their distance from farther away."""

    def __init__(self, k):
        self.more = 2.5 * k  # flattened eggs feel nearer than they are

    def __enter__(self):
        self.old = getattr(_reach, 'more', 0.0)
        _reach.more = self.old + self.more
        return PAD + _reach.more

    def __exit__(self, *_):
        _reach.more = self.old


def _gap(p, form):
    lo, hi = p.min(0), p.max(0)
    return math.sqrt((np.maximum(0, np.maximum(form.lo - hi, lo - form.hi)) ** 2).sum())


def join(k, *forms):
    """Shapes that melt into each other over about k metres."""
    forms = [f for g in forms for f in (g if isinstance(g, (list, tuple)) else [g])]

    def fn(at):
        out, far = None, 1e3
        with _wider(k) as reach:
            for f in forms:
                gap = _gap(at, f)
                if gap > reach:
                    far = min(far, gap)
                    continue
                d = f(at)
                out = d if out is None else smin(out, d, k)
        return np.full(len(at), far) if out is None else out
    return Form(fn, np.min([f.lo for f in forms], 0), np.max([f.hi for f in forms], 0))


def cut(k, form, *tools):
    tool = join(0, *tools)

    def fn(at):
        with _wider(k) as reach:
            d = form(at)
            return d if _gap(at, tool) > reach else smax(d, -tool(at), k)
    return Form(fn, form.lo, form.hi)


def keep(k, form, *others):
    """Only what lies inside all of them. The others may be plain functions."""
    def fn(at):
        d = others[0](at)
        for o in others[1:]:
            d = smax(d, o(at), k)
        near = d < 0.03 + k  # outside of the others the shape itself does not matter
        if near.all():
            return smax(form(at), d, k)
        if near.any():
            d[near] = smax(form(at[near]), d[near], k)
        return d
    lo, hi = form.lo, form.hi
    for o in others:
        if isinstance(o, Form):
            lo, hi = np.maximum(lo, o.lo), np.minimum(hi, o.hi)
    return Form(fn, lo, hi)


def swell(form, by, most=0.015):
    """Pushes the surface out by a number or by a function of the points."""
    return Form(lambda at: form(at) - (by(at) if callable(by) else by), form.lo - most, form.hi + most)


def skin_of(form, low, high, k=0.002):
    """The layer between two depths over a surface: straps, seams, pockets and badges are cut out of it."""
    mid, half = (low + high) / 2, (high - low) / 2
    return Form(lambda at: np.abs(form(at) - mid) - half, form.lo - high, form.hi + high)


def mirrored(form):
    """The same thing on the right side as well."""
    flip = np.array((-1, 1, 1))
    lo, hi = form.lo, form.hi
    other = Form(lambda at: form(at * flip), (-hi[0], lo[1], lo[2]), (-lo[0], hi[1], hi[2]))
    return join(0, form, other)


def flat_line(points, axes=(0, 2), steps=5, closed=False):
    """How far points are from a line drawn on a wall: (u, v) or (u, v, half width)."""
    line = curve(points, steps, closed)
    a, b = line[:-1, :2], line[1:, :2]
    ab = b - a
    l2 = np.maximum((ab ** 2).sum(1), 1e-12)
    wide = line[:, 2] if line.shape[1] > 2 else np.zeros(len(line))

    def fn(at):
        q = at[:, axes]
        best = np.full(len(at), 1e3)
        for i in range(len(a)):
            w = q - a[i]
            t = np.clip(w @ ab[i] / l2[i], 0, 1)
            w = w - t[:, None] * ab[i]
            np.minimum(best, length(w) - (wide[i] + (wide[i + 1] - wide[i]) * t), out=best)
        return best
    return fn


def flat_shape(points, axes=(0, 2)):
    """The inside of a closed polygon drawn on a wall."""
    pts = np.array(points, float)
    edge = flat_line(np.vstack([pts, pts[:1]]), axes, 0)

    def fn(at):
        x, y = at[:, axes[0]], at[:, axes[1]]
        inside = np.zeros(len(at), bool)
        for (x0, y0), (x1, y1) in zip(pts, np.roll(pts, -1, 0)):
            if y0 != y1:
                inside ^= ((y0 > y) != (y1 > y)) & (x < (x1 - x0) * (y - y0) / (y1 - y0) + x0)
        d = edge(at)
        return np.where(inside, -d, d)
    return fn


def slits(*lines, depth=0.004, wide=0.005, axes=(0, 2), front=True, fading=False):
    """How much to press in along lines drawn on the front: a seam or a fold. Use it with swell.
    A `fading` one is deep in the middle and runs out softly at both ends, as folds do."""
    made = [(flat_line(l, axes), np.min([q[:2] for q in l], 0) - 3 * wide, np.max([q[:2] for q in l], 0) + 3 * wide, l) for l in lines]

    def fn(at):
        lo, hi = at[:, axes].min(0), at[:, axes].max(0)
        near = [(m(at), l) for m, a, b, l in made if (lo < b).all() and (hi > a).all()]
        if not near:
            return np.zeros(len(at))
        d, soft = np.min([m for m, _ in near], 0), 1.0
        if fading:
            ends = []
            for _, l in near:
                size = 0.4 * np.linalg.norm(np.subtract(l[-1][:2], l[0][:2]))
                ends.append(np.prod([1 - np.exp(-((at[:, axes] - e[:2]) ** 2).sum(1) / size ** 2) for e in (l[0], l[-1])], 0))
            soft = np.stack(ends)[np.argmin([m for m, _ in near], 0), np.arange(len(at))]
        side = 1.0 if front is None else fade(-at[:, 1] if front else at[:, 1], 0.015, 0.055)
        return depth * (0.45 * np.exp(-((d - 1.7 * wide) / wide) ** 2) - np.exp(-(d / wide) ** 2)) * side * soft  # a crease between two soft ridges
    return fn


# ---- from a field to a net ----------------------------------------------------------------------------

_CORNERS = np.array([(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)])
_EDGES = [(a, b) for a in range(8) for b in range(a + 1, 8) if np.abs(_CORNERS[a] - _CORNERS[b]).sum() == 1]


def _sample(form, h, block=8):
    """The field on a grid; only the neighbourhood of the surface is worked out."""
    lo = form.lo - (2.87, 2.91, 2.79) * np.full(3, h)  # odd steps: a flat side never lies exactly on a layer of the grid
    blocks = np.ceil((form.hi + 2.5 * h - lo) / (h * block)).astype(int)
    shape = blocks * block
    grid = np.empty(shape, np.float32)
    big = 4  # blocks that are worked out together
    reach = h * block * 0.87 * 1.7
    offsets = np.stack(np.meshgrid(*[np.arange(block)] * 3, indexing='ij'), -1).reshape(-1, 3)

    def work(corner):
        ids = np.stack(np.meshgrid(*[np.arange(c * big, min((c + 1) * big, n)) for c, n in zip(corner, blocks)], indexing='ij'), -1).reshape(-1, 3)
        d = form(lo + (ids * block + (block - 1) / 2) * h)
        for i in np.nonzero(np.abs(d) >= reach)[0]:
            x, y, z = ids[i] * block
            grid[x:x + block, y:y + block, z:z + block] = d[i]
        near = ids[np.abs(d) < reach]
        if len(near):
            cells = (near[:, None] * block + offsets[None]).reshape(-1, 3)
            grid[tuple(cells.T)] = form(lo + cells * h)
    list(HELPERS.map(work, np.ndindex(*(-(-blocks // big)))))
    return grid, lo


def net(form, h, relax=2):
    """Points, four-cornered faces and exact directions of the surface."""
    grid, lo = _sample(form, h)
    inside = grid < 0
    count = sum(inside[i:inside.shape[0] - 1 + i, j:inside.shape[1] - 1 + j, k:inside.shape[2] - 1 + k].astype(np.int8) for i, j, k in _CORNERS)
    cells = np.argwhere((count > 0) & (count < 8))
    if not len(cells):
        raise ValueError('an empty shape')
    corner = np.stack([grid[tuple((cells + c).T)] for c in _CORNERS], 1)
    total, n = np.zeros((len(cells), 3)), np.zeros(len(cells))
    for a, b in _EDGES:
        va, vb = corner[:, a], corner[:, b]
        cross = (va < 0) != (vb < 0)
        t = np.where(cross, va / np.where(cross, va - vb, 1), 0)
        total += (cross[:, None]) * (_CORNERS[a] + t[:, None] * (_CORNERS[b] - _CORNERS[a]))
        n += cross
    pts = lo + (cells + total / n[:, None]) * h
    where = np.full(count.shape, -1, np.int32)
    where[tuple(cells.T)] = np.arange(len(cells))
    faces = []
    for axis in range(3):
        u, v = [(1, 2), (2, 0), (0, 1)][axis]
        a = inside
        first = np.take(a, range(a.shape[axis] - 1), axis)
        second = np.take(a, range(1, a.shape[axis]), axis)
        for flip in (False, True):
            at = np.argwhere((first & ~second) if not flip else (~first & second))
            at = at[(at[:, u] > 0) & (at[:, v] > 0) & (at[:, u] < count.shape[u]) & (at[:, v] < count.shape[v])]
            quad = []
            for du, dv in ((1, 1), (0, 1), (0, 0), (1, 0)):
                c = at.copy()
                c[:, u] -= du
                c[:, v] -= dv
                quad.append(where[tuple(c.T)])
            quad = np.stack(quad, 1)
            faces.append(quad[:, ::-1] if flip else quad)
    faces = np.concatenate(faces)
    faces = faces[(faces >= 0).all(1)]
    pts = _settle(form, pts, h, 2)
    a, b = np.concatenate([faces[:, i] for i in range(4)]), np.concatenate([faces[:, (i + 1) % 4] for i in range(4)])
    for _ in range(relax):  # even faces, still exactly on the surface
        deg = np.bincount(a, minlength=len(pts)) + np.bincount(b, minlength=len(pts))
        mean = np.stack([(np.bincount(a, pts[b, k], len(pts)) + np.bincount(b, pts[a, k], len(pts))) / np.maximum(deg, 1) for k in range(3)], 1)
        pts = _settle(form, np.where(deg[:, None] > 0, 0.5 * pts + 0.5 * mean, pts), h, 1)
    normal = _slope(form, pts, h * 0.35)[1]
    normal /= np.maximum(length(normal), 1e-9)[:, None]
    return pts, faces, normal


def _no_crumbs(pts, faces, least=12):
    """Without the tiny loose bits that a cut leaves behind: fewer than `least` points, beside something far larger."""
    a, b = faces.ravel(), np.roll(faces, -1, 1).ravel()
    label = np.arange(len(pts))
    while True:
        low = label.copy()
        np.minimum.at(low, a, label[b])
        np.minimum.at(low, b, label[a])
        low = low[low]
        if (low == label).all():
            break
        label = low
    many = np.bincount(label, minlength=len(pts))[label]
    stay = (many >= least) | (many * 200 > many.max())
    if stay.all():
        return pts, faces
    return pts[stay], (np.cumsum(stay) - 1)[faces[stay[faces].all(1)]]


def _calm(pts, faces, share, stay=None):
    """Fewer faces: small ones stay where the surface bends, large ones where it is even. `stay` is from 0 to 1 where none may go."""
    mesh = bpy.data.meshes.new('calm')
    mesh.from_pydata(pts.tolist(), [], faces.tolist())
    obj = bpy.data.objects.new('calm', mesh)
    bpy.context.scene.collection.objects.link(obj)
    mod = obj.modifiers.new('calm', 'DECIMATE')
    mod.ratio, mod.use_collapse_triangulate = share, True
    if stay is not None and stay.max() > 0.1:
        group = obj.vertex_groups.new(name='stay')
        for v in np.unique(stay.round(1)):
            if v:
                group.add(np.nonzero(stay.round(1) == v)[0].tolist(), float(v), 'REPLACE')
        mod.vertex_group, mod.invert_vertex_group, mod.vertex_group_factor = 'stay', True, 50.0
        mod.ratio = min(0.9, share + 0.8 * float((stay > 0.05).mean()))
    out = obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    out.calc_loop_triangles()
    p, f = np.empty(len(out.vertices) * 3, np.float32), np.empty(len(out.loop_triangles) * 3, np.int32)
    out.vertices.foreach_get('co', p)
    out.loop_triangles.foreach_get('vertices', f)
    bpy.data.objects.remove(obj)
    bpy.data.meshes.remove(mesh)
    return p.reshape(-1, 3).astype(float), f.reshape(-1, 3)


def _many(form, pts, size=60000):
    """Works a long list of points near the surface out in neighbourhoods, so that shapes far away can be skipped."""
    global PAD
    PAD = NEAR
    cell = np.floor(pts / ROOM).astype(np.int64) + 512
    key = (cell[:, 0] << 20) + (cell[:, 1] << 10) + cell[:, 2]
    order = np.argsort(key, kind='stable')
    edge = np.concatenate([[0], np.nonzero(np.diff(key[order]))[0] + 1, [len(pts)]])
    out = np.empty(len(pts))

    def work(k):
        for i in range(edge[k], edge[k + 1], size // 12):
            part = order[i:min(i + size // 12, edge[k + 1])]
            out[part] = form(pts[part])
    list(HELPERS.map(work, range(len(edge) - 1)))
    PAD = FAR
    return out


def _slope(form, pts, e):
    ways = np.array([(1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)]) / math.sqrt(3)
    four = np.stack([_many(form, pts + e * w) for w in ways], 1)  # the corners of a small pyramid
    return four.mean(1), four @ ways * 0.75 / e


def _settle(form, pts, h, times):
    for _ in range(times):
        d, g = _slope(form, pts, h * 0.3)
        move = (d / np.maximum((g * g).sum(1), 0.2))[:, None] * g
        pts = pts - np.clip(move, -h, h)
    return pts


# ---- paint ----------------------------------------------------------------------------------------------

def ink(code):
    """'#rrggbb' as light."""
    c = np.array([int(code[k:k + 2], 16) / 255 for k in (1, 3, 5)])
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def wash(base, *layers):
    """A colour with others laid over it: (share, colour); share is a function of the points from 0 to 1."""
    def paint(p, n):
        c = base(p, n) if callable(base) else np.broadcast_to(ink(base), (len(p), 3)).copy()
        for share, color in layers:
            s = np.clip(share(p), 0, 1)[:, None]
            c = c * (1 - s) + ink(color) * s
        return c
    return paint


class Skin:
    """A finished surface: points, faces, directions, colours, bones and how it is drawn."""

    def __init__(self, pts, faces, normal, color, bones, outline=1.0, look='cloth', shade=1.0):
        self.pts, self.faces, self.normal, self.color, self.look, self.shade = pts, faces, normal, color, look, shade
        self.bones = bones  # {bone: share of every point}
        self.outline = np.broadcast_to(np.asarray(outline, float), (len(pts),)).copy()


def _bones(bone, pts):
    if isinstance(bone, str):
        return {bone: np.ones(len(pts))}
    return {b: np.broadcast_to(w, (len(pts),)) for b, w in bone(pts).items()}


def sculpt(form, h, paint, bone, outline=1.0, look='cloth', folds=1.0, shade=1.0, relax=2, share=0.26, crisp=True, borders=None):
    """Turns a field into a surface. `folds` is how much deeper the colour gets in narrow places;
    `crisp` keeps the drawn line out of them, `outline` is its share, a number or a function of the points, `share` is how many of the faces stay;
    `borders` tells the colours of points when there are sharp borders between them, which then keep their small faces."""
    h *= ROUGH
    pts, faces, normal = net(form, h, relax)
    if len(faces) > 500:
        stay = None
        if borders:
            c = np.clip(borders(pts), 0, 1) ** 0.45
            stay = np.zeros(len(pts))
            for i in range(4):
                a, b = faces[:, i], faces[:, (i + 1) % 4]
                step = np.clip(np.abs(c[a] - c[b]).max(1) * 14 - 0.3, 0, 1)
                np.maximum.at(stay, a, step)
                np.maximum.at(stay, b, step)
        pts, faces = _no_crumbs(*_calm(pts, faces, share, stay))
        pts = _settle(form, pts, h, 1)
        normal = _slope(form, pts, h * 0.35)[1]
        normal /= np.maximum(length(normal), 1e-9)[:, None]
    else:
        faces = np.concatenate([faces[:, :3], faces[:, [0, 2, 3]]])
    outline = np.full(len(pts), float(outline)) if not callable(outline) else np.array(outline(pts), float)
    a, b = np.concatenate([faces[:, i] for i in range(3)]), np.concatenate([faces[:, (i + 1) % 3] for i in range(3)])
    n = np.maximum(np.bincount(a, minlength=len(pts)), 1)
    for turn in range(7):  # tiny faces that folded over would show as dark specks: pull them flat
        x, y, z = (pts[faces[:, i]] for i in range(3))
        way = np.cross(y - x, z - x)
        way /= np.maximum(length(way), 1e-15)[:, None]
        bent = np.unique(faces[np.min([np.einsum('ij,ij->i', way, normal[faces[:, i]]) for i in range(3)], 0) < 0.2])
        if not len(bent):
            break
        if turn == 6:
            outline[bent] = 0
            break
        if turn % 2:  # and what is around them
            bent = np.unique(b[np.isin(a, bent)])
        mean = np.stack([np.bincount(a, pts[b, k], len(pts)) / n for k in range(3)], 1)
        pts[bent] = mean[bent]
        pts[bent] = _settle(form, pts[bent], h, 1) if turn < 4 else pts[bent]
        slope = _slope(form, pts[bent], h * 0.35)[1]
        normal[bent] = slope / np.maximum(length(slope), 1e-9)[:, None]
    color = paint(pts, normal) if callable(paint) else np.broadcast_to(ink(paint), (len(pts), 3)).copy()
    if folds:
        deep = 0
        for e in (0.0035, 0.009):
            deep = deep + np.clip((e - _many(form, pts + normal * e)) / e, 0, 1)
        tone = 1 - np.clip(deep * 0.46 * folds, 0, 0.7)
        if crisp:
            line = 1 - np.clip(deep * 1.7 - 0.15, 0, 1)
            a, b = np.concatenate([faces[:, i] for i in range(3)]), np.concatenate([faces[:, (i + 1) % 3] for i in range(3)])
            n = np.maximum(np.bincount(a, minlength=len(pts)), 1)
            for _ in range(2):  # a line that fades instead of fraying
                line = np.minimum(line, np.bincount(a, line[b], len(pts)) / n)
            outline *= line
        color = color * tone[:, None] ** np.array((0.92, 1.0, 0.96))
    report(parts=_job.get('parts', 0) + 1)
    return Skin(pts, faces, normal, color, _bones(bone, pts), outline, look, shade)


def sheet(at, nu, nv, paint, bone, look='drawn', wrap=False, outline=0.0, shade=0.5):
    """A thin sticker: at(u, v) gives points for u and v from 0 to 1."""
    u, v = np.meshgrid(np.arange(nu + (not wrap)) / nu, np.arange(nv + 1) / nv)
    pts = at(u.ravel(), v.ravel())
    m = nu if wrap else nu + 1
    i, j = np.meshgrid(np.arange(nu), np.arange(nv))
    i, j = i.ravel(), j.ravel()
    faces = np.stack([j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m, (j + 1) * m + i], 1)
    a, b, c = pts[faces[:, 0]], pts[faces[:, 1]], pts[faces[:, 2]]
    way = np.cross(b - a, c - a)
    if way[:, 1].sum() > 0:
        faces, way = faces[:, ::-1], -way
    normal = np.zeros_like(pts)
    for k in range(4):
        np.add.at(normal, faces[:, k], way)
    normal /= np.maximum(length(normal), 1e-12)[:, None]
    faces = np.concatenate([faces[:, :3], faces[:, [0, 2, 3]]])
    color = paint(pts, normal) if callable(paint) else np.broadcast_to(ink(paint), (len(pts), 3)).copy()
    return Skin(pts, faces, normal, color, _bones(bone, pts), outline, look, shade)


# ---- into Blender -----------------------------------------------------------------------------------------

LINE = 0.0052  # thinner than ver01 and of a warm brown
#        how far light creeps round,  shine,  how wide the shine is,  warmth of the shade,  sun on the edge
LOOKS = {
    'skin': (0.36, 0.04, 0.5, (0.58, 0.36, 0.32), 0.2),
    'cloth': (0.20, 0.0, 0.5, (0.33, 0.27, 0.37), 0.16),
    'puffer': (0.22, 0.10, 0.5, (0.33, 0.27, 0.37), 0.22),
    'hair': (0.20, 0.045, 0.6, (0.40, 0.30, 0.36), 0.25),
    'shiny': (0.16, 0.45, 0.24, (0.33, 0.27, 0.37), 0.25),
    'rubber': (0.2, 0.14, 0.42, (0.42, 0.27, 0.24), 0.2),  # rubber and oilskin
    'satin': (0.2, 0.2, 0.48, (0.42, 0.27, 0.3), 0.25),  # smooth plastic, as of toys
    'china': (0.24, 0.18, 0.45, (0.62, 0.56, 0.58), 0.2),  # the same in white
    'drawn': (0.35, 0.0, 0.5, (0.55, 0.42, 0.45), 0.0),
    'jelly': (0.42, 0.5, 0.2, (0.62, 0.42, 0.66), 0.5),
    'metal': (0.12, 0.6, 0.3, (0.3, 0.27, 0.38), 0.35),
    'polish': (0.14, 0.55, 0.3, (0.33, 0.29, 0.4), 0.9),  # leather shoes brushed until they shine
    'glaze': (0.24, 0.55, 0.18, (0.42, 0.34, 0.42), 0.25),  # glazed clay, icing, lacquer
    'stone': (0.14, 0.03, 0.6, (0.34, 0.3, 0.4), 0.12),
    'ice': (0.4, 0.6, 0.2, (0.5, 0.6, 0.75), 0.6),
    'glow': (0.9, 0.0, 0.3, (0.9, 0.8, 0.8), 0.0),
    'eye': (0.6, 0.0, 0.3, (0.70, 0.60, 0.66), 0.0),
}
PAINT = 'shade'  # the name kit.py and the game know; here it holds the whole colour, and the outline in alpha


def _materials():
    def new(t, kind, *links, **values):
        n = t.nodes.new(f'ShaderNode{kind}')
        for k, v in values.items():
            if hasattr(n, k):
                setattr(n, k, v)
            else:
                n.inputs[k.replace('_', ' ')].default_value = v
        for slot, source in enumerate(links):
            if source is not None:
                if isinstance(source, (int, float, tuple)):
                    n.inputs[slot].default_value = source
                else:
                    t.links.new(source, n.inputs[slot])
        return n

    def start(name):
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        mat.node_tree.nodes.clear()
        t = mat.node_tree
        return mat, t, new(t, 'VertexColor', layer_name=PAINT).outputs[0]
    looks = {}
    for name, (creep, shine, wide, warm, edge) in LOOKS.items():
        mat, t, color = start(name)
        ramp = new(t, 'ValToRGB', new(t, 'ShaderToRGB', new(t, 'BsdfDiffuse').outputs[0]).outputs[0])
        ramp.color_ramp.interpolation = 'EASE'
        stops = ((0.0, 0.0), (0.05 + creep * 0.35, 0.55), (0.12 + creep, 0.85), (0.92, 1.0))
        while len(ramp.color_ramp.elements) < len(stops):
            ramp.color_ramp.elements.new(0.5)
        for e, (at, v) in zip(ramp.color_ramp.elements, stops):
            e.position, e.color = at, (v, v, v, 1)
        light = ramp.outputs[0]
        math_ = lambda op, *v: new(t, 'VectorMath', *v, operation=op).outputs[0]
        shade = math_('MULTIPLY', color, math_('MULTIPLY_ADD', color, (0.42, 0.42, 0.42), warm))
        lit = math_('MULTIPLY', color, (1.05, 1.04, 1.02))
        mix = t.nodes.new('ShaderNodeMix')
        mix.data_type = 'VECTOR'
        slots = [n for n in mix.inputs if n.enabled]
        for s, v in zip(slots, (light, shade, lit)):
            t.links.new(v, s)
        look = next(n for n in mix.outputs if n.enabled)
        if edge:  # the sun catches the rim
            rim = new(t, 'ValToRGB', new(t, 'LayerWeight', Blend=0.35).outputs['Facing'])
            a, b = rim.color_ramp.elements
            a.position, a.color, b.position, b.color = 0.55, (0, 0, 0, 1), 1.0, (edge,) * 3 + (1,)
            look = math_('ADD', look, math_('MULTIPLY', math_('MULTIPLY', rim.outputs[0], light), math_('MULTIPLY_ADD', color, (0.8, 0.8, 0.8), (0.1, 0.09, 0.08))))
        if shine:
            spot = new(t, 'ValToRGB', new(t, 'ShaderToRGB', new(t, 'BsdfGlossy', Roughness=wide).outputs[0]).outputs[0])
            a, b = spot.color_ramp.elements
            a.position, a.color, b.position, b.color = 0.12, (0, 0, 0, 1), 0.95, (shine,) * 3 + (1,)
            spot.color_ramp.interpolation = 'EASE'
            look = math_('ADD', look, spot.outputs[0])
        t.links.new(new(t, 'Emission', look).outputs[0], new(t, 'OutputMaterial').inputs[0])
        looks[name] = mat
    line, t, color = start('outline')
    line.use_backface_culling = True
    dark = new(t, 'VectorMath', color, (0.16, 0.13, 0.13), (0.035, 0.013, 0.009), operation='MULTIPLY_ADD')
    pick = new(t, 'MixShader', new(t, 'LightPath').outputs['Is Shadow Ray'], new(t, 'Emission', dark.outputs[0]).outputs[0], new(t, 'BsdfTransparent').outputs[0])
    t.links.new(pick.outputs[0], new(t, 'OutputMaterial').inputs[0])
    lens, t, _ = start('lens')
    lens.surface_render_method = 'BLENDED'
    glass = new(t, 'MixShader', 0.012, new(t, 'BsdfTransparent').outputs[0], new(t, 'Emission', (0.85, 0.95, 1, 1)).outputs[0])
    t.links.new(glass.outputs[0], new(t, 'OutputMaterial').inputs[0])
    looks['lens'] = lens
    pane, t, color = start('pane')  # windows and domes: see-through in the middle, more colour at the rim
    pane.surface_render_method, pane.use_backface_culling = 'BLENDED', True
    rim = new(t, 'ValToRGB', new(t, 'LayerWeight', Blend=0.45).outputs['Facing'])
    a, b = rim.color_ramp.elements
    a.position, a.color, b.position, b.color = 0.3, (0.24,) * 3 + (1,), 1.0, (0.78,) * 3 + (1,)
    spot = new(t, 'ValToRGB', new(t, 'ShaderToRGB', new(t, 'BsdfGlossy', Roughness=0.22).outputs[0]).outputs[0])
    a, b = spot.color_ramp.elements
    a.position, a.color, b.position, b.color = 0.3, (0, 0, 0, 1), 0.9, (0.75,) * 3 + (1,)
    much = new(t, 'Math', rim.outputs[0], spot.outputs[0], operation='ADD', use_clamp=True)
    tone = new(t, 'VectorMath', color, spot.outputs[0], operation='ADD')
    clear = new(t, 'MixShader', much.outputs[0], new(t, 'BsdfTransparent').outputs[0], new(t, 'Emission', tone.outputs[0]).outputs[0])
    t.links.new(clear.outputs[0], new(t, 'OutputMaterial').inputs[0])
    looks['pane'] = pane
    return looks, line


def _mesh(name, skins, looks, line):
    base = np.cumsum([0] + [len(s.pts) for s in skins])
    pts, normal = np.concatenate([s.pts for s in skins]), np.concatenate([s.normal for s in skins])
    faces = np.concatenate([s.faces + b for s, b in zip(skins, base)])
    mesh = bpy.data.meshes.new(name)
    mesh.vertices.add(len(pts))
    mesh.vertices.foreach_set('co', pts.astype(np.float32).ravel())
    mesh.loops.add(faces.size)
    mesh.loops.foreach_set('vertex_index', faces.astype(np.int32).ravel())
    mesh.polygons.add(len(faces))
    mesh.polygons.foreach_set('loop_start', np.arange(0, faces.size, 3, dtype=np.int32))
    kinds = list(dict.fromkeys(s.look for s in skins))
    for k in kinds:
        mesh.materials.append(looks[k])
    mesh.polygons.foreach_set('material_index', np.concatenate([np.full(len(s.faces), kinds.index(s.look), np.int32) for s in skins]))
    mesh.polygons.foreach_set('use_smooth', np.ones(len(faces), bool))
    mesh.update(calc_edges=True)
    mesh.validate()
    mesh.normals_split_custom_set_from_vertices(normal.tolist())
    for _ in kinds:  # the drawn line lies as many places further on
        mesh.materials.append(line)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj['kinds'] = len(kinds)
    return obj


class _turn:
    """One model after the other on the graphics card: several at once fill its memory and all of them stand still."""

    def __enter__(self):
        folder = kit.ROOT / 'progress'
        folder.mkdir(exist_ok=True)
        self.file = (folder / 'light.lock').open('a+b')
        if msvcrt:
            while True:  # the system opens the lock by itself if its owner ends
                try:
                    self.file.seek(0)
                    msvcrt.locking(self.file.fileno(), msvcrt.LK_NBLCK, 1)
                    break
                except OSError:
                    time.sleep(0.3)

    def __exit__(self, *_):
        if msvcrt:
            self.file.seek(0)
            msvcrt.locking(self.file.fileno(), msvcrt.LK_UNLCK, 1)
        self.file.close()


def _card_is_busy():
    """Whether open windows already need the graphics card; the processor is faster then."""
    try:
        said = subprocess.run(['nvidia-smi', '--query-gpu=utilization.gpu,memory.free', '--format=csv,noheader,nounits'], capture_output=True, text=True, timeout=10).stdout
        busy, free = map(int, said.splitlines()[0].split(','))
        return busy > 60 or free < 2500
    except (OSError, ValueError, IndexError, subprocess.SubprocessError):
        return False


def _open_sky(objs, far=0.16, samples=192, ground=0.0, wide=2.0):
    """How open every point is to the sky, worked out by Cycles for the whole figure at once."""
    if SHAPE:
        return np.ones(sum(len(o.data.vertices) for o in objs))
    scene = bpy.context.scene
    copies = []
    for o in objs:
        c = o.copy()
        c.data = o.data.copy()
        scene.collection.objects.link(c)
        copies.append(c)
        o.hide_render = True
    floor = bpy.data.meshes.new('floor')
    floor.from_pydata([(-wide, -wide, ground), (wide, -wide, ground), (wide, wide, ground), (-wide, wide, ground)], [], [(0, 1, 2, 3)])
    ground = bpy.data.objects.new('floor', floor)
    scene.collection.objects.link(ground)
    with bpy.context.temp_override(active_object=copies[0], selected_editable_objects=copies, selected_objects=copies):
        bpy.ops.object.join()
    body = copies[0]
    body.data.materials.clear()
    gray = bpy.data.materials.new('gray')
    gray.use_nodes = True
    body.data.materials.append(gray)
    body.data.polygons.foreach_set('material_index', np.zeros(len(body.data.polygons), np.int32))
    layer = body.data.color_attributes.new('sky', 'FLOAT_COLOR', 'POINT')
    body.data.color_attributes.active_color = layer
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'GPU'
    try:
        prefs = bpy.context.preferences.addons['cycles'].preferences
        for kind in ('OPTIX', 'CUDA', 'HIP', 'ONEAPI'):
            try:
                prefs.compute_device_type = kind
                prefs.get_devices()
                if any(d.type == kind for d in prefs.devices):
                    for d in prefs.devices:
                        d.use = d.type == kind
                    break
            except TypeError:
                continue
    except KeyError:
        scene.cycles.device = 'CPU'
    scene.cycles.samples = samples if ROUGH <= 1 else 32
    scene.world = scene.world or bpy.data.worlds.new('world')
    scene.world.light_settings.distance = far
    bpy.ops.object.select_all(action='DESELECT')
    body.select_set(True)
    bpy.context.view_layer.objects.active = body
    with _turn():
        if _card_is_busy():
            scene.cycles.device = 'CPU'
        bpy.ops.object.bake(type='AO', target='VERTEX_COLORS')
    out = np.empty(len(body.data.vertices) * 4, np.float32)
    body.data.color_attributes['sky'].data.foreach_get('color', out)
    sky = out.reshape(-1, 4)[:, 0].astype(float)
    edges = np.empty(len(body.data.edges) * 2, np.int32)
    body.data.edges.foreach_get('vertices', edges)
    a, b = edges.reshape(-1, 2).T
    deg = np.maximum(np.bincount(a, minlength=len(sky)) + np.bincount(b, minlength=len(sky)), 1)
    for _ in range(3):  # no grain
        sky = 0.4 * sky + 0.6 * (np.bincount(a, sky[b], len(sky)) + np.bincount(b, sky[a], len(sky))) / deg
    for o in (body, ground):
        data = o.data
        bpy.data.objects.remove(o)
        bpy.data.meshes.remove(data)
    bpy.data.materials.remove(gray)
    bpy.data.worlds.remove(scene.world)
    for o in objs:
        o.hide_render = False
    scene.render.engine = 'BLENDER_EEVEE'
    return sky


def _lamp_light(objs, pieces, lamps):
    """The warm light of lanterns and coals on what is near: how strong it is at every point (from 0 to 1) and its colour.
    A lamp is (place, radius, how far it reaches, how strong, colour). Things in between throw a shadow."""
    sizes = [len(o.data.vertices) for o in objs]
    pts, normal = (np.concatenate([getattr(s, k) for o in objs for s in pieces[o.name]]) for k in ('pts', 'normal'))
    lit = np.concatenate([np.full(len(s.pts), s.look != 'glow') for o in objs for s in pieces[o.name]])
    faces, base = [], 0
    for o in objs:
        for s in pieces[o.name]:
            if s.look != 'glow':  # light comes through paper
                faces.append(s.faces + base)
            base += len(s.pts)
    tree = BVHTree.FromPolygons(pts.tolist(), np.concatenate(faces).tolist())
    strong, tint = np.zeros(len(pts)), np.zeros((len(pts), 3))
    for place, radius, reach, power, color in lamps:
        way = np.array(place) - pts
        far = np.maximum(length(way), 1e-6)
        way /= far[:, None]
        far = np.maximum(far - radius, 0)
        much = power * np.clip(1 - far / reach, 0, 1) ** 1.5 * np.clip((way * normal).sum(1) * 0.6 + 0.4, 0, 1) * lit
        ids = np.nonzero(much > 0.015)[0]
        start, step = (pts[ids] + normal[ids] * 0.014).tolist(), way[ids].tolist()
        free = np.array([d < 0.02 or tree.ray_cast(p, w, d)[0] is None for p, w, d in zip(start, step, (far[ids] - 0.014).tolist())], float)
        got = np.zeros(len(pts))
        got[ids] = much[ids] * free
        strong = 1 - (1 - strong) * (1 - got)
        tint += got[:, None] * ink(color)
    tint /= np.maximum(tint.max(1), 1e-6)[:, None]
    out, base = [], 0
    for o, n in zip(objs, sizes):  # soft edges
        s, t = strong[base:base + n], tint[base:base + n]
        edges = np.empty(len(o.data.edges) * 2, np.int32)
        o.data.edges.foreach_get('vertices', edges)
        a, b = edges.reshape(-1, 2).T
        deg = np.maximum(np.bincount(a, minlength=n) + np.bincount(b, minlength=n), 1)
        for _ in range(6):
            s = 0.4 * s + 0.6 * (np.bincount(a, s[b], n) + np.bincount(b, s[a], n)) / deg
        out.append((s * lit[base:base + n], np.where(t.max(1, keepdims=True) > 0, t, 1.0)))
        base += n
    return out


OUTER = {'Jacket', 'Cardigan', 'Haori', 'Robe', 'Coat', 'Hoodie', 'Vest', 'Shirt'}  # what is worn on top ...
INNER = {'Undershirt', 'Blouse', 'Tunic', 'Kimono', 'Obi', 'Chest', 'Shirt'}  # ... and what goes under it


def only(s, stay):
    """Leaves just the faces of a skin whose points all stay. Gives back which points are used."""
    faces = np.asarray(s.faces)[stay[np.asarray(s.faces)].all(1)]
    used = np.zeros(len(s.pts), bool)
    used[faces] = True
    s.faces = (np.cumsum(used) - 1)[faces]
    for what in ('pts', 'normal', 'color', 'outline'):
        setattr(s, what, getattr(s, what)[used])
    s.bones = {b: np.asarray(w)[used] for b, w in s.bones.items()}
    return used


def arm_share(s):
    return sum((np.asarray(w, float) for b, w in s.bones.items() if b.startswith(('arm', 'hand'))), np.zeros(len(s.pts)))


def belly(s, top):
    """The skin of a body above and inside of its shorts, whose upper edge is at `top`. The lower belly goes with the hips like
    the shorts, or it hangs over them in a bow. Beside the hip an arm belongs to the arm alone (see `slit` in melt.py)."""
    z, reach, arms = s.pts[:, 2], 0.43 * top, arm_share(s)
    bones = {b: np.asarray(w, float).copy() for b, w in s.bones.items()}
    if 'spine' not in bones:
        return
    beside = z < 0.86 * top
    for b, w in bones.items():
        w[beside & ((arms > 0.5) != b.startswith(('arm', 'hand'))) & (arms > 0.02)] = 0
    low = fade(-z, -(top + reach), -top) * bones['spine']
    bones['hips'] = bones.get('hips', np.zeros(len(z))) + low
    bones['spine'] = bones['spine'] - low
    s.bones = bones


OPEN = {'Cardigan', 'Robe', 'Haori'}  # worn open: the front edge moves aside when an arm swings


def trim(pieces, spare=0.03):
    """Takes away what nobody can see of the clothes below. A coat gives way under the arm when the arm swings, and the
    shirt, which stays where it is, would come through as a patch. `spare` stays round everything one can see."""
    from mathutils.kdtree import KDTree
    names = list(pieces)
    spare = 0.05 if OPEN & set(names) else spare
    pants = {'Body': {'Shorts'}}  # the belly of an oni
    if not (INNER & set(names) and OUTER & set(names) or 'Body' in names and 'Shorts' in names):
        return
    skins = [(n, s) for n in names for s in pieces[n]]
    first = np.cumsum([0, *(len(s.pts) for _, s in skins)])
    faces = np.concatenate([np.asarray(s.faces)[:, :3] + first[i] for i, (_, s) in enumerate(skins)])
    owner = np.concatenate([np.full(len(s.faces), names.index(n)) for n, s in skins])
    tree = BVHTree.FromPolygons(np.concatenate([s.pts for _, s in skins]).tolist(), faces.tolist(), all_triangles=True)
    i = np.arange(48) + 0.5
    up = 1 - i / 24
    ways = np.stack([np.cos(i * 2.399963) * np.sqrt(1 - up ** 2), np.sin(i * 2.399963) * np.sqrt(1 - up ** 2), up], 1)
    gone = {}
    for n, s in skins:
        over = OUTER - {n} - (set() if n in ('Undershirt', 'Chest') else {'Shirt'}) if n in INNER else pants.get(n, set())
        above = {names.index(o) for o in over if o in names}
        if not above:
            continue
        seen = np.ones(len(s.pts), bool)
        for v, (p, q) in enumerate(zip(s.pts, s.normal)):
            hit = tree.ray_cast(Vector(p + q * 0.0008), Vector(q), 0.25)
            if hit[0] is not None and owner[hit[2]] in above:
                at = Vector(p + q * 0.0015)
                seen[v] = any(tree.ray_cast(at, Vector(w))[0] is None for w in ways[ways @ q > 0.05])
        if n in pants:
            seen |= arm_share(s) > 0.5  # the inside of an arm lies on the shorts only as long as it hangs
        if seen.all():
            continue
        near = KDTree(max(1, int(seen.sum())))
        for v in np.nonzero(seen)[0]:
            near.insert(s.pts[v], int(v))
        near.balance()
        stay = np.array([ok or (seen.any() and near.find(p)[2] < spare) for ok, p in zip(seen, s.pts)])
        used = only(s, stay)
        gone[n] = gone.get(n, 0) + int((~used).sum())
        if n in pants:
            belly(s, max(q.pts[:, 2].max() for o in pants[n] for q in pieces[o]))
    for n in list(gone):
        pieces[n] = [s for s in pieces[n] if len(s.faces)]
        if not pieces[n]:
            del pieces[n]
    if gone:
        print('TRIMMED', ', '.join(f'{n} {k} points' for n, k in gone.items()), flush=True)


class Figure(kit.Model):
    """Like Model in kit.py, made of skins. `lenses` are only for Blender and stay out of the GLB."""

    def __init__(self, *args, **more):
        super().__init__(*args, **more)
        self.bare, self.sky, self.lamps = {}, {}, []  # `sky`: settings of _open_sky, `lamps`: see _lamp_light

    def save(self):
        if SHARE[1] > 1:  # the pieces are on the shelf; the next program puts them together
            return {'name': 'pieces', 'size': (0, 0, 0), 'triangles': 0}
        bpy.ops.wm.read_factory_settings(use_empty=True)
        scene = bpy.context.scene
        scene.render.fps = 30
        scene.view_settings.view_transform = 'Standard'
        with kit._alone():
            kit.add_colors(['#ffffff'])
            toon, old, plain = kit._materials()
        bpy.data.materials.remove(toon)
        bpy.data.materials.remove(old)
        looks, line = _materials()
        lenses, panes = self.pieces.pop('Lenses', []), self.pieces.pop('Glass', [])
        if self.glass:  # a dome shows only its far wall
            for mat in (*looks.values(), plain):
                mat.use_backface_culling = True
        if self.clips and not SHAPE:
            trim(self.pieces)
        objs = [_mesh(name, skins, looks, line) for name, skins in self.pieces.items()]
        report('light')
        sky = np.split(_open_sky(objs, **self.sky), np.cumsum([len(o.data.vertices) for o in objs])[:-1])
        for name, skins in self.bare.items():  # throws no shade and gets no line
            self.pieces[name] = skins
            objs.append(_mesh(name, skins, looks, line))
            sky.append(np.ones(len(objs[-1].data.vertices)))
        shine = _lamp_light(objs, self.pieces, self.lamps) if self.lamps and not SHAPE else [None] * len(objs)
        rig = self._skeleton()
        white = kit.cell('#ffffff')
        for (name, skins), obj, open_, warm in zip(self.pieces.items(), objs, sky, shine):
            color, outline, shade = (np.concatenate([getattr(s, k) if k != 'shade' else np.full(len(s.pts), s.shade) for s in skins]) for k in ('color', 'outline', 'shade'))
            s = np.clip(open_ * 1.25, 0.12, 1) ** 0.85
            s = (1 - (1 - s) * shade)[:, None]
            top = np.maximum(color.max(1), 0.02)[:, None]
            deep = np.array((1.08, 0.95, 1.05)) * (0.2 + 0.42 * color / top)
            plain_, color = color, np.clip(color * (deep + (1 - deep) * s), 0, 1)
            if warm:
                much, tint = warm[0][:, None], warm[1]
                color = np.clip(color + much * (np.clip(plain_ * 1.9 * tint + 0.15 * tint, 0, 1) - color), 0, 1)
            paint = obj.data.color_attributes.new(PAINT, 'FLOAT_COLOR', 'POINT')
            paint.data.foreach_set('color', np.column_stack([color, outline]).astype(np.float32).ravel())
            obj.data.color_attributes.active_color = paint
            uv = obj.data.uv_layers.new(name='palette')
            uv.data.foreach_set('uv', np.tile(np.array(white, np.float32), len(obj.data.loops)))
            self._weigh(obj, skins, rig)
            edge = obj.vertex_groups.new(name='outline')
            for v in np.unique(outline[outline > 0].round(2)):
                edge.add(np.nonzero(outline.round(2) == v)[0].tolist(), float(v), 'REPLACE')
            if name in self.bare:
                del obj['kinds']
                continue
            hull = obj.modifiers.new('outline', 'SOLIDIFY')
            hull.thickness, hull.offset, hull.use_flip_normals, hull.use_rim = self.line, 1, True, False
            hull.use_quality_normals = True  # or thin faces of the line fold over and show as specks
            hull.material_offset, hull.vertex_group, hull.thickness_vertex_group = obj['kinds'], 'outline', 0
            del obj['kinds']
        clear = []
        if lenses:
            for s in lenses:
                s.look = 'lens'
            clear = [_mesh('Lenses', lenses, looks, line)]
            del clear[0]['kinds']
            clear[0].visible_shadow = False
            self._weigh(clear[0], lenses, rig)
        self.panes = None
        if panes:  # clear windows and domes; they go into the GLB as a second mesh with a see-through material
            for s in panes:
                s.look = 'pane'
            self.panes = _mesh('Glass', panes, looks, line)
            del self.panes['kinds']
            self.panes.visible_shadow = False
            paint = self.panes.data.color_attributes.new(PAINT, 'FLOAT_COLOR', 'POINT')
            paint.data.foreach_set('color', np.column_stack([np.concatenate([s.color for s in panes]), np.zeros(sum(len(s.pts) for s in panes))]).astype(np.float32).ravel())
            self.panes.data.color_attributes.active_color = paint
            self._weigh(self.panes, panes, rig)
        for c in self.clips:
            kit._record(rig, *c)
        if self.clips and not SHAPE:
            joints.halve(rig, [*objs, *clear, *([self.panes] if self.panes else [])])
        sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN'))
        sun.data.energy, sun.data.angle = math.pi, math.radians(5)
        sun.rotation_euler = Vector((0.5, 0.95, -0.95)).to_track_quat('-Z', 'Y').to_euler()
        scene.collection.objects.link(sun)
        pts = np.concatenate([s.pts for g in self.pieces.values() for s in g])
        size = (pts.max(0) - pts.min(0)).round(2)
        info = {'name': self.name, 'size': size.tolist(), 'triangles': sum(len(s.faces) for g in self.pieces.values() for s in g)}
        scene['title'] = self.title
        blend, glb = (kit.ROOT / kind / self.category / f'{self.name}.{kind}' for kind in ('blend', 'glb'))
        for f in (blend, glb):
            f.parent.mkdir(parents=True, exist_ok=True)
        report('saving')
        bpy.ops.wm.save_as_mainfile(filepath=str(blend), compress=True)
        for o in clear:
            bpy.data.objects.remove(o)
        self._export(glb, objs, rig, sun, plain)
        old = blend.with_suffix('.blend1')
        if old.exists():
            old.unlink()  # made a moment ago by saving over the last version
        report('done', triangles=info['triangles'])
        return info

    def _export(self, path, objs, rig, sun, plain):
        """The windows stay a mesh of their own, with a clear material that games can show."""
        if self.panes:
            glass = bpy.data.materials.new('glass')
            glass.use_nodes = True
            glass.surface_render_method, glass.use_backface_culling = 'BLENDED', True
            shader = next(n for n in glass.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
            paint = glass.node_tree.nodes.new('ShaderNodeVertexColor')
            paint.layer_name = PAINT
            glass.node_tree.links.new(paint.outputs[0], shader.inputs['Base Color'])
            shader.inputs['Alpha'].default_value, shader.inputs['Roughness'].default_value = 0.34, 0.12
            mesh = self.panes.data
            mesh.materials.clear()
            mesh.materials.append(glass)
            color = np.empty(len(mesh.vertices) * 4, np.float32)
            mesh.color_attributes[PAINT].data.foreach_get('color', color)
            color[3::4] = 1
            mesh.color_attributes[PAINT].data.foreach_set('color', color)
        super()._export(path, objs, rig, sun, plain)

    def _weigh(self, obj, skins, rig):
        """At most four bones for a point, and all shares together are one."""
        names = list(self.bones)
        table = np.zeros((len(obj.data.vertices), len(names)))
        base = 0
        for s in skins:
            for bone, share in s.bones.items():
                table[base:base + len(s.pts), names.index(bone)] += share
            base += len(s.pts)
        if len(names) > 4:
            table[table < np.sort(table, 1)[:, -4:-3]] = 0
        table /= np.maximum(table.sum(1), 1e-9)[:, None]
        table = np.round(table, 2)
        for i, bone in enumerate(names):
            column = table[:, i]
            if column.max() > 0.004:
                group = obj.vertex_groups.new(name=bone)
                for v in np.unique(column[column > 0.004]):
                    group.add(np.nonzero(column == v)[0].tolist(), float(v), 'REPLACE')
        obj.parent = rig
        obj.modifiers.new('skeleton', 'ARMATURE').object = rig
