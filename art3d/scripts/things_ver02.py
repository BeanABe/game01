# Author: Vu Le Minh
"""Buildings, trees, plants, fences and helpers, finely made ("ver02"). Runs inside Blender:
blender --background --python art3d/scripts/things_ver02.py -- [name ...]

The first models are the moulds (melt.py). A house is brought to the size of a large toy, a daisy too; there they are
sculpted and then grow back to their own size. What a part is made of is read off its colour and its piece: boards get
their own grain along their length, stones get pits and moss, leaves get veins, a crown is made of many small petals.
"""
import math
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.dont_write_bytecode = True

import bpy
import numpy as np
from mathutils import Vector

import buildings
import carpentry
import garden
import kit
import melt
import plants
import schoolyard
import seasons
import soft
import sweetshop
import upgrades
from kit import Part
from melt import Clay, Creature, Lump, both_of, crumbs, frame, hue_gap, laid, noise, remembering, rough, spots, warmer, weld
from soft import Figure, fade, ink, length
from weapons_ver02 import year_rings

Clay.cells = 420  # weapons_ver02 asks for more, which walls do not need
MODULES = (buildings, carpentry, garden, plants, schoolyard, seasons, sweetshop, upgrades)
MOULDS = {n: m for mod in (buildings, garden, plants, seasons, sweetshop, schoolyard, upgrades) for n, m in mod.MODELS.items()}
SIZE = {'buildings': 1.75, 'decor': 1.35, 'plants': 0.85, 'fence': 1.0, 'helpers': 1.05}  # the longest side while it is sculpted
SIZES = {'lawn': 1.5, 'autumn-ground': 1.5, 'leaf-pile': 1.2, 'ground': 1.6, 'ground-snow': 1.6, 'sakura-spring': 1.6, 'maple-autumn': 1.6, 'ginkgo-autumn': 1.6}


# ---- parts of the moulds that were open sheets, now closed ------------------------------------------------------

def tiles(a, u, v, shades, dark, pitch=0.27, row=0.3, high=0.045):
    """Round roof tiles, each a bent plate that lies on the one below it. Rows take turns in two parts, so no part cuts itself."""
    a, u, v = Vector(a), Vector(u), Vector(v)
    n = u.cross(v).normalized()
    cols, rows = max(1, round(u.length / pitch)), max(1, round(v.length / row))
    rnd, steps, out = np.random.default_rng(int(u.length * 100 + v.length * 10)), 9, []
    for half in (0, 1):
        verts, faces, kinds = [], [], []
        for r in range(half, rows, 2):
            for c in range(cols):
                base, slip = len(verts), rnd.uniform(-0.012, 0.012)
                for low in (0, 1):  # the upper side, then the lower one
                    for s in (0.0, 0.12, 0.55, 1.12):
                        for i in range(steps):
                            t = i / (steps - 1)
                            arch = math.sin(math.pi * t) ** 0.7
                            up = (r + slip - 0.16 * arch * (1 - min(1, s * 2)) + s) / rows
                            lift = high * ((0.1 + 1.3 * arch) * (1 - 0.62 * min(1, s)) + (0.1 if 0.05 < s < 0.2 else 0)) - (0.55 * high if low else 0)
                            verts.append(tuple(a + u * ((c + 0.04 + 0.92 * t) / cols) + v * up + n * lift))
                m, tone = 4 * steps, seasons._mix(shades[int(rnd.integers(len(shades)))], ('#8fb4d6', dark)[int(rnd.random() < 0.6)], rnd.uniform(0, 0.24))
                q = lambda k, i, low=0: base + low * m + k * steps + i
                new = [(q(k, i), q(k, i + 1), q(k + 1, i + 1), q(k + 1, i)) for k in range(3) for i in range(steps - 1)]
                new += [(q(k, i, 1), q(k + 1, i, 1), q(k + 1, i + 1, 1), q(k, i + 1, 1)) for k in range(3) for i in range(steps - 1)]
                new += [f for i in range(steps - 1) for f in ((q(0, i), q(0, i, 1), q(0, i + 1, 1), q(0, i + 1)), (q(3, i), q(3, i + 1), q(3, i + 1, 1), q(3, i, 1)))]
                new += [f for k in range(3) for f in ((q(k, 0), q(k + 1, 0), q(k + 1, 0, 1), q(k, 0, 1)), (q(k, steps - 1), q(k, steps - 1, 1), q(k + 1, steps - 1, 1), q(k + 1, steps - 1)))]
                faces += new
                kinds += [tone] * len(new)
        if faces:
            part = Part(verts, faces, dark, outline=0.45)
            part.colors = kinds
            part.stuff = 'tile'
            out.append(part)
    return Several(out)


class Several(list):
    """Stands where one part is expected; `flatten` opens it again."""

    def turn(self, *a, **k):
        return Several(p.turn(*a, **k) for p in self)

    def move(self, *a, **k):
        return Several(p.move(*a, **k) for p in self)


def flatten(parts):
    return [q for p in parts for q in (flatten(p) if isinstance(p, list) else [p])]


def closed_pillow(usual):
    def pillow(a, u, v, thick=0.09, color=carpentry.SNOW, wave=0.07, seed=0, round_=0.16, outline=0.8, step=0.13):
        part = usual(a, u, v, thick, color, wave, seed, round_, outline, step)
        a, u, v = Vector(a), Vector(u), Vector(v)
        n = np.array(u.cross(v).normalized())
        nu, nv = max(4, round(u.length / step)), max(4, round(v.length / 0.16)) + 1
        k, m = nu + 1, (nu + 1) * (nv + 1)
        top = part.verts[:m]
        low = top - np.outer((top - np.array(a)) @ n + 0.03, n)
        rim = list(range(k)) + [j * k + nu for j in range(1, nv + 1)] + [nv * k + i for i in range(nu - 1, -1, -1)] + [j * k for j in range(nv - 1, 0, -1)]
        grid = part.faces[:nu * nv]
        faces = grid + [tuple(m + i for i in reversed(f)) for f in grid] + [(m + i, m + j, j, i) for i, j in zip(rim, rim[1:] + rim[:1])]
        out = Part(np.concatenate([top, low]), faces, color, outline=outline)
        out.stuff = 'icing' if color not in (carpentry.SNOW, '#ffffff') else 'snow'
        return out
    return pillow


def crown(clouds):
    """Whole clouds; they melt together, so nothing has to be cut away."""
    out = []
    for c in clouds:
        for k, me in enumerate((c, c.lit())):
            d, faces = seasons._ball(me.level)
            part = Part(me.center + me.radii * d * me.reach(d)[:, None], [tuple(int(i) for i in f) for f in faces], me.tones[k], 'crown', me.outline)
            part.stuff = 'crown'
            out.append(part)
    return out


def round_stones(usual):
    """The stones of a wall were flat patches; now each of them is a pebble that sticks out."""
    def cobbles(*args, **more):
        out = []
        for i, p in enumerate(usual(*args, **more)):
            lo, hi = p.verts.min(0), p.verts.max(0)
            half = (hi - lo) / 2 * 1.13
            flat = int(half.argmin())
            half[flat] = 0.02 + 0.004 * (i % 3)
            stone_ = kit.blob(tuple((lo + hi) / 2), tuple(half), p.colors[0], p.bone, p=2.5, seg=22, rows=14, outline=0.7)
            stone_.stuff = 'stone'
            out.append(stone_)
        return out
    return cobbles


def pointed(usual):
    def maple_leaf(*args, **more):
        out = usual(*args, **more)
        for p in out:
            p.pointed = True
        return out
    return maple_leaf


coarse = kit._less
kit._less = lambda n: coarse(n * 1.7)  # rounder barrels and balls than in the first models
garden.cobbles = round_stones(garden.cobbles)
seasons.maple_leaf = pointed(seasons.maple_leaf)
for mod in MODULES:
    for name_, new_ in (('tiles', tiles), ('pillow', closed_pillow(carpentry.pillow) if hasattr(mod, 'pillow') and mod is not carpentry else None), ('crown', crown), ('facets', lambda parts, tones=None: parts)):
        if new_ and hasattr(mod, name_):
            setattr(mod, name_, new_)


# ---- parts with a direction --------------------------------------------------------------------------------------------

class Piece(Clay):
    """A part that knows which way it is long, and is painted along it."""
    paint = None
    bows = 0  # how often its edges are rounded, whatever they were
    cage = None

    def widen(self, k):
        """Rounding takes some of the width; this gives it back. A ring of four points is one step of the leaf."""
        self.bows, self.hard = 2, False
        n = (len(self.verts) - 2) // 4
        if len(self.verts) % 4 == 2 and n > 2:
            self.cage = self.verts.copy()
            rings = self.cage[1:-1].reshape(n, 4, 3)  # a point at either end
            mid = 0.5 * (rings[:, 0] + rings[:, 2])[:, None]
            rings[:, 0::2] = mid + (rings[:, 0::2] - mid) * k
        lo = self.verts if self.cage is None else self.cage
        self.lo, self.hi = np.minimum(self.lo, lo.min(0)), np.maximum(self.hi, lo.max(0))
        return min(1.0, self.thick / 0.011)  # how deep its veins may be

    def _rounded(self):
        if not self.bows:
            return super()._rounded()
        mesh = bpy.data.meshes.new('round')
        mesh.from_pydata((self.verts if self.cage is None else self.cage).tolist(), [], self.quads)
        return melt._subdivided(mesh, self.bows)[:2]

    def ways(self):
        q = self.verts - self.verts.mean(0)
        _, axes = np.linalg.eigh(q.T @ q)
        w = axes[:, 2]
        if w[np.abs(w).argmax()] < 0:
            w = -w
        return axes[:, 1], w

    def along(self, foot=None):
        """How far points are on the way from the foot to the tip (0 to 1) and how far from the middle line (-1 to 1)."""
        side, w = self.ways()
        pts = np.asarray(self._rounded()[0])
        pts = np.concatenate([pts, 0.5 * (self.verts[self.tris[:, 0]] + self.verts[self.tris[:, 1]])])
        z = pts @ w
        ends = [pts[z <= np.quantile(z, 0.04)].mean(0), pts[z >= np.quantile(z, 0.96)].mean(0)]
        turned = ends[1][2] < ends[0][2] - 1e-3 if foot is None else length(ends[1][None] - foot)[0] < length(ends[0][None] - foot)[0]
        if turned:
            w, z = -w, -z
        lo, hi = z.min(), z.max()
        t = (z - lo) / max(hi - lo, 1e-9)
        s = pts @ side
        at, mid, half = [], [], []
        for a in np.linspace(0, 1, 9):
            near = np.abs(t - a) < 0.09
            if near.sum() > 2:
                at.append(a)
                mid.append((s[near].max() + s[near].min()) / 2)
                half.append(max((s[near].max() - s[near].min()) / 2, 1e-4))

        def where(p):
            t = np.clip((p @ w - lo) / max(hi - lo, 1e-9), 0, 1)
            return t, np.clip((p @ side - np.interp(t, at, mid)) / np.interp(t, at, half), -1, 1)
        return where

    def color(self, pts, h, tri=None, k=None):
        c = super().color(pts, h, tri, k)
        return self.paint(pts, c) if self.paint is not None else c


# ---- what things are made of ---------------------------------------------------------------------------------------------
# Every stuff gives (settings of a Lump, painter of one part or None). `d` is the direction of the part.

def glossy(p, n, c, much=0.4):
    """Two slanting lights, one wide and one thin, here and there on polished things."""
    q = (p[:, 0] + p[:, 1] + 0.8 * p[:, 2]) / 0.3 + 0.15 * noise(p / 0.2, 41)
    at = q % 1
    bands = (1 - fade(np.abs(at - 0.4), 0.055, 0.075)) + (1 - fade(np.abs(at - 0.52), 0.014, 0.026))
    return laid(c, '#ffffff', much * 0.55 * bands * fade(np.maximum(n[:, 2], -n[:, 1]), 0.25, 0.8))


def mossy(p, n, c, much=0.55):
    s = fade(noise(p / 0.07, 21) + 0.4 * noise(p / 0.018, 22) + 0.35 * n[:, 2], 0.95, 1.2) * much
    return laid(c, '#7f9a4c', s)


def wood(d, clay, deep=0.0009, wide=0.011, share=0.42):
    lines = year_rings(d, wide, 0.32, 3)

    def tint(p, n, c):
        q = np.stack([p @ a / b for a, b in zip(frame(d), (0.03, 0.03, 0.28))], 1)
        light = fade(c[:, 0], 0.2, 0.5)[:, None]  # light wood would turn pale under the lamps
        c = warmer(c * (0.88 + light * np.array((-0.03, -0.14, -0.26))), 0.36 * (noise(q, 8) - 0.55))
        end = fade(np.abs(n @ (np.asarray(d) / np.linalg.norm(d))), 0.6, 0.85)  # the sawn ends are plain
        c = c * (1 - share * lines(p) * (1 - end))[:, None] ** np.array((0.8, 1.0, 1.1)) * (1 - 0.12 * end)[:, None]
        return laid(c, '#fff0d0', 0.1 * fade(n[:, 2], 0.3, 1.0))
    seed = int(abs(clay.lo.sum() * 1000)) % 97
    k = 0.2 * (((seed * 0.618) % 1) - 0.5)  # no two boards have the same tone
    return dict(look='cloth', by=lambda p: -deep * lines(p), tint=tint, tone=0.5, edge=0.2, k=0.0015, folds=0.9), lambda p, c: warmer(c, np.full(len(p), k))


def siding(d, clay):
    """A wall of level boards; the grain runs around the corners."""
    high = 0.115
    part = lambda p: (p[:, 2] - clay.lo[2]) / high
    seam = lambda p: 1 - fade(np.abs((part(p) + 0.5) % 1 - 0.5) * high, 0.003, 0.0055)

    def lines(p):
        board = np.floor(part(p))
        q = np.stack([(p[:, 0] + p[:, 1]) / 0.3 + 7.3 * board, p[:, 2] / 0.03, board * 3.1], 1)
        return 1 - fade(np.abs((5 * noise(q, 3) % 1) - 0.5), 0.02, 0.17)

    def tint(p, n, c):
        board = np.floor(part(p))
        c = warmer(c * np.array((0.86, 0.76, 0.66)), 0.3 * ((board * 0.618) % 1 - 0.5) + 0.2 * (noise(p / 0.06, 6) - 0.5))
        return c * ((1 - 0.36 * lines(p)) * (1 - 0.45 * seam(p)))[:, None] ** np.array((0.8, 1.0, 1.1))
    return dict(look='cloth', by=lambda p: -0.0035 * seam(p) - 0.0008 * lines(p), tint=tint, tone=0.4, edge=0.2, k=0.0015, folds=0.9), None


def stone(d, clay, moss=True):
    size = clay.hi - clay.lo
    much = 0.12 if min(size[:2]) > 0.3 else 0.3 if size[2] < 0.4 * min(size[:2]) else 0.55  # a whole roof of moss would look dirty
    seed = int(abs(clay.lo.sum() * 1000)) % 97
    k = 0.22 * (((seed * 0.618) % 1) - 0.5)

    def tint(p, n, c):
        c = warmer(c, 0.3 * (noise(p / 0.028, 4) - 0.5) + 0.2 * (noise(p / 0.007, 5) - 0.5))
        dots, who = spots(p / 0.02, 6)
        c = laid(c, '#ffffff', 0.22 * (1 - fade(dots, 0.1, 0.24)) * (who > 0.6))
        return mossy(p, n, c, much) if moss else c
    return dict(look='stone', by=rough(0.0022, 0.036, 0.0007) if clay.hard else rough(0.0034, 0.03, 0.0016), tint=tint, tone=0.9, edge=0.5, k=0.002), lambda p, c: warmer(c, np.full(len(p), k))


def plaster(d, clay):
    def tint(p, n, c):
        c = warmer(c, 0.13 * (noise(p / 0.11, 4) + 0.5 * noise(p / 0.03, 5) - 0.75))
        streak = noise(np.stack([p[:, 0] / 0.02, p[:, 1] / 0.02, p[:, 2] / 0.25], 1), 9)
        return laid(c, '#b98f62', 0.16 * fade(streak, 0.62, 0.95) + 0.22 * (1 - fade(p[:, 2], 0.02, 0.2)))
    return dict(look='cloth', by=rough(0.0009, 0.03), tint=tint, tone=0.35, k=0.0015, share=0.2), None


def tile(d, clay):
    def tint(p, n, c):
        c = warmer(c * np.array((0.68, 0.72, 0.8)), 0.2 * (noise(p / 0.02, 4) - 0.55) + 0.12 * (noise(p / 0.1, 6) - 0.55))
        c = laid(c, '#86b0d6', 0.2 * fade(n[:, 2], 0.8, 1.0))
        c = laid(c, '#3b5a86', 0.2 * fade(noise(p / 0.13, 8), 0.4, 0.8))
        return laid(c, '#7f9a4c', 0.35 * fade(noise(p / 0.09, 31) + 0.4 * noise(p / 0.02, 32), 1.02, 1.25))
    return dict(look='cloth', by=rough(0.0007, 0.012), tint=tint, tone=0.15, edge=0.1, k=0.0015, all=True, h=0.0032), None


def snow(d, clay):
    def tint(p, n, c):
        c = laid(c, '#ffffff', 0.7)
        c = laid(c, '#bcd3ee', 0.55 * fade(-n[:, 2], -0.45, 0.6) + 0.16 * fade(noise(p / 0.08, 3), 0.55, 0.9))
        dots, who = spots(p / 0.016, 8)
        return laid(c, '#e3f3ff', 0.5 * (1 - fade(dots, 0.05, 0.2)) * (who > 0.5))
    high = 0.0115 if getattr(clay, 'on_leaves', False) else 0.0  # or the leaves would stick out of it
    return dict(look='cloth', by=both_of(rough(0.0026, 0.05), rough(0.0007, 0.008), lambda p: np.full(len(p), high)), tint=tint, tone=0.2, k=0.012, folds=0.35, shade=0.6), None


def glass(d, clay):
    lo, hi = clay.lo, clay.hi
    tall = max(hi[2] - lo[2], 1e-3)

    def paint(p, c):
        t = (p[:, 2] - lo[2]) / tall
        c = laid(c, '#e9f8ff', 0.5 * fade(t, 0.35, 1.0))
        c = laid(c, '#5d97c4', 0.42 * (1 - fade(t, 0.0, 0.5)))
        q = ((p[:, 0] + p[:, 1]) + 0.7 * p[:, 2]) / 0.085  # the sky in it, in slanting bands
        return laid(c, '#ffffff', 0.5 * fade(np.sin(2 * math.pi * q * 0.5), 0.72, 0.86))
    return dict(look='glaze', tone=0.0, folds=0.5, k=0.001, share=0.4, line=0.3), paint


def steel(d, clay, much=0.35):
    def tint(p, n, c):
        q = np.stack([p @ a / b for a, b in zip(frame(d), (0.004, 0.004, 0.09))], 1)
        c = warmer(c, 0.16 * (noise(q, 4) - 0.5) + 0.12 * (noise(p / 0.05, 5) - 0.5))
        c = c * (0.86 + 0.24 * fade(n[:, 2], -0.4, 0.8))[:, None]
        return glossy(p, n, c, much)
    return dict(look='metal', tint=tint, tone=0.3, edge=0.6, folds=0.9, k=0.002), None


def gold(d, clay):
    how, _ = steel(d, clay, 0.6)
    return {**how, 'edge': 0.45}, None


def roofing(clay):
    """Paint on a wide roof: the shine of small things would bleach it."""
    if min((clay.hi - clay.lo)[:2]) > 0.3:
        return dict(look='cloth', tint=lambda p, n, c: warmer(c * 0.96, 0.1 * (noise(p / 0.07, 4) - 0.5) + 0.07 * (noise(p / 0.012, 5) - 0.5)), by=rough(0.0006, 0.02), tone=0.4, edge=0.25, k=0.002)


def painted(d, clay):
    if roofing(clay):
        return roofing(clay), None
    return dict(look='rubber', tint=lambda p, n, c: glossy(p, n, warmer(c, 0.14 * (noise(p / 0.05, 4) - 0.5)), 0.1), by=rough(0.0004, 0.02), tone=0.6, edge=0.35, k=0.002), None


def lacquer(d, clay):
    if roofing(clay):
        return roofing(clay), None
    return dict(look='glaze', tint=lambda p, n, c: glossy(p, n, warmer(c, 0.16 * (noise(p / 0.06, 4) - 0.5)), 0.1), tone=0.5, edge=0.3, k=0.002), None


def dark(d, clay):
    """Holes and things in the dark: no light on them."""
    return dict(look='cloth', tone=0.3, edge=0.05, k=0.002), None


def cloth(d, clay):
    def by(p):
        a, b = (p[:, 0] + p[:, 1]) * math.pi / 0.0085, (p[:, 2] + p[:, 1] * 0.4) * math.pi / 0.0085
        return 0.0008 * np.sin(a) * np.sin(b)
    return dict(look='cloth', by=by, tone=0.8, edge=0.25, k=0.002), None


def grass(d, clay):
    fine = clay.widen(1.25)
    where = clay.along()

    def paint(p, c):
        t, s = where(p)
        c = warmer(c, -0.5 * (1 - fade(t, 0.0, 0.5)))
        c = laid(c, '#a6d93f', 0.6 * fade(t, 0.35, 1.0))
        c = laid(c, '#dcef8a', 0.55 * (1 - fade(np.abs(s), 0.03, 0.14)) * fade(t, 0.03, 0.3))
        return laid(c, '#2f7a2a', 0.26 * fade(np.sin(np.abs(s) * 19), 0.3, 1.0))

    def by(p):
        t, s = where(p)
        return fine * (-0.0016 * (1 - fade(np.abs(s), 0.02, 0.16)) + 0.0006 * np.sin(np.abs(s) * 19))
    return dict(look='cloth', alone=True, by=by, tone=0.5, edge=0.15, k=0.001, folds=0.7, shade=0.9), paint


def leaf(d, clay):
    fine = clay.widen(1.3)
    where = clay.along()
    ribs = lambda t, s: (1 - fade(np.abs((t * 6 - 1.3 * np.abs(s)) % 1 - 0.5), 0.02, 0.14)) * fade(np.abs(s), 0.04, 0.16) * (1 - fade(np.abs(s), 0.72, 0.95))

    def paint(p, c):
        t, s = where(p)
        c = warmer(c, -0.34 * (1 - fade(t, 0.0, 0.35)))
        c = laid(c, '#9fd84a', 0.4 * fade(t, 0.4, 1.0) + 0.12 * fade(np.abs(s), 0.5, 1.0))
        c = laid(c, '#d6f08f', 0.7 * (1 - fade(np.abs(s), 0.03, 0.12)))
        return laid(c, '#d6f08f', 0.5 * ribs(t, s))

    def by(p):
        t, s = where(p)
        return -fine * (0.0024 * (1 - fade(np.abs(s), 0.02, 0.15)) + 0.0014 * ribs(t, s))
    return dict(look='rubber', alone=True, by=by, tone=0.5, edge=0.12, k=0.001, folds=0.7, shade=0.9), paint


def dry_leaf(d, clay):
    """Maple and ginkgo leaves: a light middle, a burnt rim."""
    sharp = getattr(clay.part, 'pointed', False)
    clay.bows, clay.hard = int(not sharp), sharp
    if clay.part.open:  # its veins
        return dict(look='cloth'), None
    mid, r = clay.verts.mean(0), float(np.linalg.norm(clay.hi - clay.lo)) / 2

    def paint(p, c):
        far = length(p - mid) / max(r, 1e-6)
        c = laid(c, '#ffd070', 0.24 * (1 - fade(far, 0.1, 0.6))) if r > 0.08 else c * np.array((0.98, 0.86, 0.7))
        c = laid(c, '#8a3216', 0.28 * fade(far + 0.35 * noise(p / (0.12 * r), 4), 0.85, 1.2))
        return warmer(c, 0.25 * (noise(p / (0.2 * r), 7) - 0.5))
    return dict(look='cloth', alone=True, tone=0.4 if r > 0.08 else 0.15, edge=0.4 if r > 0.08 else 0.0, k=0.001, folds=0.6, shade=0.75), paint


def petal(d, clay):
    fine = clay.widen(1.4) if len(clay.verts) < 40 else 0.6
    if len(clay.verts) >= 40:  # petals of the cherry are plates
        clay.bows, clay.hard = 1, False
    where = clay.along(clay.heart)
    pale = float((np.clip(clay.mean, 0, 1) ** 0.45).min()) > 0.85
    base = '#e9dc9a' if pale else None
    tip = '#ffffff' if clay.mean[2] > 0.25 else '#ffef8a'

    def paint(p, c):
        t, s = where(p)
        c = laid(c, base, 0.5 * (1 - fade(t, 0.05, 0.45))) if base else warmer(c, -0.45 * (1 - fade(t, 0.0, 0.5)))
        c = laid(c, tip, 0.34 * fade(t, 0.55, 1.0))
        lines = fade(np.cos(np.abs(s) * 14), 0.55, 1.0) * (1 - fade(t, 0.55, 0.95)) * fade(t, 0.05, 0.2)
        return c * (1 - 0.13 * lines)[:, None]

    def by(p):
        t, s = where(p)
        return -0.0012 * fine * fade(np.cos(np.abs(s) * 14), 0.4, 1.0) * (1 - fade(t, 0.6, 1.0))
    return dict(look='skin', by=by, alone=True, tone=0.35, edge=0.3 if float((clay.hi - clay.lo).max()) > 0.09 else 0.0, k=0.001, folds=0.45, shade=0.7), paint


def heart(d, clay):
    r = float((clay.hi - clay.lo).max())
    return dict(look='cloth', by=crumbs(r / 11, r / 55), tint=lambda p, n, c: laid(warmer(c, 0.3 * (noise(p / (r / 11), 3) - 0.5)), '#fff0a0', 0.4 * fade(n[:, 2] - 0.5 * n[:, 1], 0.5, 1.1)), tone=0.6, k=0.002), None


def crown_(d, clay):
    """What lies under the leaves of a tree: soft, uneven and a step deeper than they are."""
    def tint(p, n, c):
        return warmer(c, -0.2 + 0.4 * (noise(p / 0.03, 5) - 0.6))
    return dict(look='cloth', by=rough(0.006, 0.035), tint=tint, tone=0.8, k=0.007, all=True, folds=0.9, share=0.3), None


def bark(d, clay):
    u, v, w = frame(d)

    def ridges(p):
        q = np.stack([p @ u / 0.02, p @ v / 0.02, p @ w / 0.16], 1)
        return np.abs(2 * noise(q + 0.5 * noise(p / 0.05, 3)[:, None], 6) - 1)

    def tint(p, n, c):
        c = laid(c, '#4f2f26', 0.6 * (1 - fade(ridges(p), 0.02, 0.3)))
        c = laid(c, '#d9a583', 0.3 * fade(ridges(p), 0.55, 0.95))
        return mossy(p, n, c, 0.5 * 1.0)
    return dict(look='cloth', by=lambda p: 0.0065 * (fade(ridges(p), 0.0, 0.5) - 0.6), tint=tint, tone=0.8, k=0.02, h=0.0032, all=True), None


def bush(d, clay):
    return crown_(d, clay)


def turf(d, clay):
    """Short grass seen from above."""
    def by(p):
        d1, who = spots(p / np.array((0.016, 0.016, 0.05)), 5)
        return 0.0048 * (1 - fade(d1, 0.05, 0.75)) * (0.5 + who) - 0.002

    def tint(p, n, c):
        d1, who = spots(p / np.array((0.016, 0.016, 0.05)), 5)
        c = warmer(c, 0.42 * (who - 0.5) - 0.3 * fade(d1, 0.4, 0.8) + 0.4 * (noise(p / 0.14, 7) - 0.5))
        return laid(c, '#e2ef8e', 0.35 * (1 - fade(d1, 0.05, 0.35)) * (who > 0.55))
    return dict(look='cloth', by=by, tint=tint, tone=0.3, h=0.0036, share=0.34, folds=0.7), None


def earth(d, clay):
    def tint(p, n, c):
        c = warmer(c, 0.5 * (noise(np.stack([p[:, 0] / 0.12, p[:, 1] / 0.12, p[:, 2] / 0.018], 1), 3) - 0.5))
        dots, who = spots(p / 0.03, 6)
        return laid(c, '#d8b48c', 0.55 * (1 - fade(dots, 0.12, 0.26)) * (who > 0.62))
    return dict(look='cloth', by=both_of(rough(0.004, 0.03), crumbs(0.03, 0.002, 6)), tint=tint, tone=0.6, k=0.004), None


def leafy_ground(d, clay):
    how, _ = turf(d, clay)

    def tint(p, n, c):
        d1, who = spots(p / 0.026, 5)
        c = warmer(c, 0.6 * (who - 0.5) - 0.3 * fade(d1, 0.4, 0.8))
        return laid(c, '#f0b65a', 0.35 * (who > 0.72))
    return {**how, 'tint': tint, 'by': rough(0.004, 0.022)}, None


def pool(d, clay):
    def tint(p, n, c):
        w = np.sin(p[:, 0] * 46 + 4 * noise(p / 0.12, 3)) + np.sin(p[:, 1] * 58 + 5 * noise(p / 0.1, 4))
        c = laid(c, '#d9f6ff', 0.4 * (1 - fade(np.abs(w), 0.03, 0.3)))
        return laid(c, '#2f7fb8', 0.3 * fade(noise(p / 0.16, 5), 0.5, 0.9))
    return dict(look='jelly', by=rough(0.0014, 0.05), tint=tint, tone=0.1, folds=0.6), None


def ice(d, clay):
    def tint(p, n, c):
        c = laid(c, '#ffffff', 0.45 * fade(n[:, 2] - 0.4 * n[:, 1], 0.4, 1.1))
        return laid(c, '#7fc4ee', 0.35 * fade(noise(p / 0.05, 5), 0.5, 0.85))
    return dict(look='ice', by=rough(0.0014, 0.02), tint=tint, tone=0.3, edge=0.4, k=0.004), None


def lamp(d, clay):
    return dict(look='glow', tint=lambda p, n, c: laid(c, '#fffbe0', 0.4 * fade(noise(p / 0.05, 3), 0.4, 0.8)), tone=0.2, folds=0.4, shade=0.4, k=0.002), None


def cake(d, clay):
    def tint(p, n, c):
        c = laid(c, '#c07a35', 0.32 * fade(noise(p / 0.075, 2) + 0.35 * noise(p / 0.024, 3), 0.75, 1.15))
        return laid(c, '#fff0c0', 0.3 * fade(noise(p / 0.05, 7), 0.55, 0.85))
    return dict(look='cloth', by=both_of(crumbs(0.013, 0.0022, 1, True), rough(0.0016, 0.03)), tint=tint, tone=0.5, edge=0.25, k=0.003), None


def icing(d, clay):
    return dict(look='glaze', tint=lambda p, n, c: glossy(p, n, laid(warmer(c, 0.2 * (noise(p / 0.09, 4) - 0.5)), '#ffffff', 0.25 * fade(n[:, 2], 0.6, 1.0)), 0.5), by=rough(0.0012, 0.05), tone=0.6, edge=0.2, k=0.01, folds=0.7), None


def cream(d, clay):
    return dict(look='glaze', by=rough(0.0012, 0.02), tone=0.7, k=0.004, folds=0.8), None


def fluff(d, clay):
    return dict(look='cloth', by=crumbs(0.014, 0.0045), tint=lambda p, n, c: laid(c, '#ffffff', 0.4 * fade(n[:, 2], 0.2, 1.0)), tone=0.8, k=0.016, folds=0.5), None


def fish(d, clay):
    return dict(look='glaze', by=None, tone=0.7, k=0.006, tint=lambda p, n, c: laid(c, '#ffffff', 0.3 * fade(n[:, 2], 0.6, 1.0))), None


STUFF = {
    'wood': (wood, '#8f5f3d #6b4530 #b98352 #b27a48 #cf9a62 #c58f58 #8a5a35 #a87040 #c78f58 #7d5030 #a8703f #7a4e2e #a56c3f #7c3f17 #8a5f4a #5a3026 #8f4a36 #4c3426 #d99a26 #c08a50 #a9713d #a34f22'),
    'siding': (siding, ''),
    'stone': (stone, '#a3a7ab #83888e #bcc0c3 #a59c90 #b5ada2 #8f877d #b3a496 #978a7f #a89f94 #b9bdc3 #8c8071 #c3bbb0 #d1cabf #b3a48e #c9bda8 #d8cdb9'),
    'plaster': (plaster, '#f7e9cb #e9d3a9 #f3dfba #e3c79d #fbeed3 #f6e3b9 #ecd19c #e2c48d'),
    'tile': (tile, '#5f80a2 #587796 #6787a9 #5b7b9b'),
    'glass': (glass, '#a9d4e6 #a5dcf5 #a5d4ea #bcdbe4 #8fd6ea'),
    'steel': (steel, '#b9c7d6 #8a9bb0 #454f5e #5e6e82 #7f8894 #7f8892 #354a62 #7f898e #c9d0d3 #9aa4a8 #4a4643'),
    'gold': (gold, '#ffc93c #f2bb3f #ffe175 #ffc62e #e8a52a #e8ae35 #f3c64f'),
    'lacquer': (lacquer, '#c9503f #8f3529 #d5524a #ea8470 #de3f4c #e4475a #d93a3a #1f5a48'),
    'lamp': (lamp, '#ffe39a #fff1b8 #ffd98a #62dcff'),
    'ice': (ice, '#f4fcff #d8f3fd #8fd0f2'),
}
STUFFS = {name: make for name, (make, _) in STUFF.items()}
STUFFS.update(dark=dark, painted=painted, snow=snow, cloth=cloth, grass=grass, leaf=leaf, dry_leaf=dry_leaf, petal=petal, heart=heart, crown=crown_, bark=bark, bush=bush, turf=turf, earth=earth, leafy_ground=leafy_ground, pool=pool, cake=cake, icing=icing, cream=cream, fluff=fluff, fish=fish)
SWATCHES = [(ink(c), name) for name, (_, colors) in STUFF.items() for c in colors.split()]
GREENERY = '#74b43c #5f9f36 #66a83e #5cab4c #4f9f58 #6fae4c #5f9e45 #79b657 #6fa648 #a5d673 #8abe5e'

TREES = ('sakura', 'sakura-snow', 'sakura-spring', 'maple-autumn', 'ginkgo-autumn')
WINTER = lambda name: 'snow' in name


def green(c):
    c = np.clip(c, 0, 1) ** 0.45
    return c[1] > c[0] * 1.06 and c[1] > c[2] * 1.18


def white(c):
    return float((np.clip(c, 0, 1) ** 0.45).min()) > 0.9


def stuff_of(name, category, clay):
    """The name of what a part is made of."""
    given, piece, c = getattr(clay.part, 'stuff', None), clay.piece, clay.mean
    if given:
        return given
    if name == 'flower-box-snow' and piece == 'Flowers' and white(c):
        if (clay.hi - clay.lo).max() < 0.07:  # a white flower
            return 'painted'
        clay.on_leaves = True
    if piece == 'Snow' or (WINTER(name) and white(c) and category != 'helpers'):
        return 'snow'
    if piece == 'Roof' and hue_gap(c, ink('#354a62')) < 0.05:
        return 'dark'
    size = clay.hi - clay.lo
    if name.startswith('flower-box') and piece == 'Flowers' and green(c) and size.min() > 0.6 * size.max():
        return 'bush'
    if name.startswith('kennel') and piece == 'Walls' and size[2] > 0.3:
        return 'siding'
    if name.startswith('school-gate') and piece == 'Rails':
        return 'steel'
    if name == 'kiosk':
        if piece == 'Walls':
            return 'painted'
        if any(hue_gap(c, ink(q)) < 0.05 for q in ('#f7a8c0', '#c39a7b', '#fff6e0', '#fff3d6', '#b98a63')):
            return 'cream'
        if hue_gap(c, ink('#7d4760')) < 0.05:
            return 'dark'
    if piece == 'Stones':
        return 'bush' if green(c) else 'stone'
    if (np.clip(c, 0, 1) ** 0.45).max() < 0.34:
        return 'dark'
    if name in TREES:
        if piece in ('Blossom', 'Leaves'):
            return 'crown'
        if piece == 'Trunk':
            return 'bark'
        if piece in ('Leaf marks', 'Flowers', 'Ground'):
            return 'grass' if green(c) else 'dry_leaf' if 'autumn' in name else 'petal'
    if category == 'plants':
        by_piece = {'Blades': 'grass', 'Grass': 'grass', 'Corners': 'grass', 'Stem': 'grass', 'Stems': 'grass', 'Leaves': 'leaf', 'Clover': 'leaf', 'Petals': 'petal', 'Heart': 'heart', 'Hearts': 'heart', 'Earth': 'earth', 'Turf': 'turf', 'Cover': 'leafy_ground', 'Twig': 'bark', 'Heap': 'leafy_ground', 'Bits': 'dry_leaf'}
        if name in ('leaf-pile', 'autumn-ground') and piece == 'Leaves':
            return 'dry_leaf'
        if piece == 'Leaf':
            return 'petal' if 'sakura' in name else 'dry_leaf'
        if piece == 'Flowers':
            return 'petal'
        if piece in by_piece:
            return by_piece[piece]
    if name in ('ground', 'ground-snow'):
        return 'earth' if piece == 'Earth' else 'turf'
    if piece in ('Bush',):
        return 'bush' if green(c) else 'petal'
    if piece in ('Water',):
        return 'pool' if c[2] > c[0] * 1.3 else 'painted'
    if piece in ('Carp', 'Fox'):
        return 'fish' if piece == 'Carp' else 'stone' if abs(c[0] - c[2]) < 0.12 else 'lacquer'
    if piece in ('Lily', 'Plants', 'Bamboo', 'Flowers', 'Front') and green(c):
        return 'leaf' if piece == 'Lily' else 'grass'
    if piece == 'Icicles':
        return 'ice'
    if name == 'sweet-shop':
        sweet = {'Walls': 'cake', 'Cream': 'cream', 'Ridge': 'cream', 'Cotton candy': 'fluff', 'Gumdrops': 'icing', 'Candy canes': 'lacquer', 'Lollipop': 'lacquer', 'Awnings': 'icing', 'Donut window': 'icing'}
        if hue_gap(c, ink('#a9d4e6')) < 0.09:
            return 'glass'
        if hue_gap(c, ink('#74422e')) < 0.1 or hue_gap(c, ink('#935a3d')) < 0.1:
            return 'icing'
        if any(hue_gap(c, ink(q)) < 0.09 for q in ('#fae2ab', '#f5d698', '#dc9c58', '#b9763a')):
            return 'cake'
        return sweet.get(piece, 'icing')
    if name == 'kiosk' and piece == 'Awning':
        return 'cloth'
    if green(c) and category == 'fence' and 'school' not in name:
        return 'leaf'
    gap, best = min((hue_gap(c, q), s) for q, s in SWATCHES)
    if best == 'plaster' and category not in ('buildings', 'fence'):
        best = 'painted'
    if best == 'wood' and (name.startswith(('sprinkler', 'mailbox')) and piece != 'Post' or piece == 'Flowers'):
        best = 'painted'
    if best == 'wood' and name.startswith('tower') and piece == 'Arrow' and hue_gap(c, ink('#a63c25')) < 0.05:
        best = 'painted'
    if best == 'wood' and (name.startswith('lamp') and piece == 'Lantern' or name.startswith('cannon') and piece == 'Barrel'):
        best = 'gold'  # copper roofs
    if best == 'ice' and 'ice' not in name:
        best = 'painted'
    if best == 'tile' and category != 'buildings':
        best = 'painted'
    return best if gap < (0.12 if best == 'wood' else 0.075) else 'painted'


# ---- one thing -----------------------------------------------------------------------------------------------------------------

class Thing(Creature):
    def __init__(self, name, skip=None):
        with remembering():
            mould = MOULDS[name]()
        self.mould, self.levels = mould, 2
        pieces = {p: flatten(g) for p, g in mould.pieces.items()}
        every = np.concatenate([q.verts for g in pieces.values() for q in g])
        self.k = k = SIZES.get(name, SIZE[mould.category]) / float((every.max(0) - every.min(0)).max())
        self.lumps, self.flat, self.bare, self.count = [], [], {}, {}
        hearts = [q.verts.mean(0) * k for p, g in pieces.items() if p in ('Heart', 'Hearts') for q in g]
        groups = {}
        for piece, parts in pieces.items():
            if name in TREES and piece in ('Light', 'Leaf marks', 'Flowers'):
                continue  # the crown gets its lights from its own bumps
            for part in parts:
                hangs = part.bone if mould.category == 'fence' and isinstance(part.bone, str) else ''  # two leaves of a gate stay two pieces
                weights = part.weights()  # a rule for bones knows only the old size
                part.verts = part.verts * k
                part.bone = weights
                if not part.open:
                    weld(part)
                clay = Piece(part, piece)
                mid = clay.verts.mean(0)
                clay.heart = min(hearts, key=lambda h: ((h - mid) ** 2).sum()) if hearts else None if name not in ('sakura-flower', 'sakura-petal') else np.zeros(3)
                kind = stuff_of(name, mould.category, clay)
                self.count[kind] = self.count.get(kind, 0) + 1
                clay.kind = kind
                clay.flow = clay.ways()[1] if kind in GRAINED else np.array((0, 0, 1.0))
                wide, deep, high = clay.hi - clay.lo
                if kind in ('wood', 'planks') and high < 0.5 * wide and abs(wide - deep) < 0.1 * wide:
                    clay.flow = np.array((1.0, 0, 0))  # a square board
                clay.how, clay.paint = STUFFS[kind](clay.flow, clay)
                if part.sticker or part.open or clay.thick < 0.0019 or (not part.outline and clay.area < 0.0011):
                    self.flat.append(clay)
                    continue
                clay.fine = 0 if clay.thick > 0.011 else 1
                key = (piece, kind, clay.hard, clay.fine, hangs, *(np.round(clay.flow, 1) + 0.0 if kind != 'bark' else ()), len(groups) if clay.how.get('alone') else 0)
                for i in range(99):  # parts of one stuff but very different colours stay apart
                    g = groups.setdefault((*key, i), [])
                    if not g or clay.how.get('all') or hue_gap(g[0].mean, clay.mean) < 0.13:
                        g.append(clay)
                        break
        self.groups = [c for g in groups.values() for c in self._near_ones(g)]

    @staticmethod
    def _near_ones(group, gap=0.006):
        """Only what touches is sculpted together, or most of the room would be empty."""
        lo, hi = np.array([c.lo for c in group]) - gap, np.array([c.hi for c in group]) + gap
        left, out = set(range(len(group))), []
        while left:
            some, new = [], [left.pop()]
            while new:
                i = new.pop()
                some.append(i)
                touch = [j for j in left if (lo[i] < hi[j]).all() and (lo[j] < hi[i]).all()]
                left.difference_update(touch)
                new += touch
            out.append([group[i] for i in sorted(some)])
        return out

    def settings(self, clay):
        return {'still': True}

    def build(self):
        out, crowns = {}, []
        for i, g in enumerate(self.groups):
            if not soft.wanted(g[0].piece):
                continue
            how = {k: v for k, v in g[0].how.items() if k not in ('all', 'alone')}
            line = how.pop('line', 1.0)
            how.setdefault('smooth', 1)
            start = time.time()
            thin = min(c.thick for c in g)
            h = how.pop('h', None) or float(np.clip(thin / 4.2, 0.0017, 0.0036))
            area = sum(c.area for c in g)
            most = 260000 if g[0].kind in ('bark', 'turf', 'tile', 'kawara') else 80000  # a wall needs no finer net than a stone
            h = max(h, min(math.sqrt(area / most), 0.0085, thin / 2.2))
            soft.ROOM = max(0.05, (12 if len(g) > 12 else 24) * h)
            lump = Lump(g, outline=line, h=h, **how)
            lump.piece = g[0].piece
            self.lumps.append(lump)
            try:
                skin = lump.skin()
                out.setdefault(lump.piece, []).append(skin)
                if g[0].kind in ('crown', 'bush'):
                    skin.under = np.clip(skin.color, 0, 1)
                    crowns.append((lump, skin))
            except ValueError:  # thinner than its net
                self.flat += g
                self.lumps.pop()
            if time.time() - start > 20:
                print('SLOW', self.mould.name, lump.piece, g[0].kind, len(g), 'parts', round(time.time() - start), 'seconds')
        name = self.mould.name
        for lump, skin in crowns:
            far = lump._near(skin.pts)
            who = far.argmin(0)
            for i, clay in enumerate(lump.clays):  # the pure colour, without the deeper tone under the leaves
                mine = who == i
                if mine.any():
                    skin.under[mine] = clay.color(skin.pts[mine], lump.h)
            shape, size, apart, more = LEAFAGE[name] if name in LEAFAGE else BUSHES
            for layer in (0, 1):
                out[lump.piece].append(foliage(self, skin, shape, size, apart, 3 + layer, **more))
        for clay in self.flat:
            if not soft.wanted(clay.piece):
                continue
            s = self.sticker(clay)
            s.look, s.shade = clay.how['look'] if clay.kind in ('glass', 'lamp', 'petal', 'dry_leaf', 'snow', 'gold', 'steel') else 'cloth', 0.6
            s.outline = np.full(len(s.pts), 0.0 if clay.part.open or clay.part.sticker else 0.5 * float(clay.outline))
            out.setdefault(clay.piece, []).append(s)
        self.skins = {p: g for p, g in out.items() if g}
        return self.skins


# ---- leaves on a crown --------------------------------------------------------------------------------------------------------

def rim_of(points):
    """A leaf from its right half: (degrees from the tip, distance)."""
    return [(math.radians(a), q) for a, q in points] + [(-math.radians(a), q) for a, q in reversed(points) if 0 < a < 180]


SHAPES = {
    'maple': rim_of([(0, 1.0), (16, 0.55), (42, 0.95), (62, 0.5), (92, 0.85), (125, 0.42), (165, 0.3)]),
    'ginkgo': rim_of([(0, 0.62), (7, 0.8), (28, 0.93), (48, 0.92), (66, 0.78), (95, 0.36), (180, 0.5)]),
    'oval': rim_of([(0, 1.0), (14, 0.78), (34, 0.56), (70, 0.42), (120, 0.42), (150, 0.55), (180, 0.7)]),
    'blossom': [(math.radians(72 * i + a), q) for i in range(5) for a, q in ((-36, 0.36), (-22, 0.88), (-9, 1.0), (0, 0.86), (9, 1.0), (22, 0.88))],
}


def foliage(c, skin, shape, size, apart, seed=1, heart=None, pale='#ffffff', deep=0.3, away=None):
    """Thin leaves all over a surface, each with its own tone, tilt and turn. They take their colour from what is under them."""
    rnd = np.random.default_rng(seed)
    order = rnd.permutation(len(skin.pts))
    cell = np.floor(skin.pts[order] / apart).astype(np.int64) + 4096
    _, first = np.unique((cell[:, 0] << 26) + (cell[:, 1] << 13) + cell[:, 2], return_index=True)
    at = order[first]
    if away is not None:
        at = at[~away(skin.pts[at])]
    p, n, count = skin.pts[at], skin.normal[at], len(at)
    rim = SHAPES[shape]
    turn = rnd.uniform(-math.pi, math.pi, count) if shape == 'blossom' else rnd.normal(math.pi, 0.75, count)  # leaves hang down
    up = np.tile((0.0, 0.0, 1.0), (count, 1)) + rnd.normal(0, 0.05, (count, 3))
    u = np.cross(up, n)
    u /= np.maximum(length(u), 1e-6)[:, None]
    v = np.cross(n, u)
    big = size * rnd.uniform(0.78, 1.2, count)
    lean = rnd.normal(0, 0.22, (count, 2))
    rings = (0.0, 0.45, 0.88, 1.0) if heart else (0.0, 0.86, 1.0)
    local = [(0.0, 0.0, 0.0)] + [(q * k * math.sin(a), q * k * math.cos(a), q * k) for k in rings[1:] for a, q in rim]
    m = len(rim)
    faces = [(0, 1 + (i + 1) % m, 1 + i) for i in range(m)]
    for k in range(len(rings) - 2):
        a, b = 1 + k * m, 1 + (k + 1) * m
        for i in range(m):
            j = (i + 1) % m
            faces += [(a + i, a + j, b + j), (a + i, b + j, b + i)]
    local, faces = np.array(local), np.array(faces)
    x, y, far = local.T
    co, si = np.cos(turn)[:, None], np.sin(turn)[:, None]
    a, b = (x * co + y * si) * big[:, None], (y * co - x * si) * big[:, None]
    high = big[:, None] * (0.24 - 0.3 * far ** 2 + 0.1 * np.abs(x)) + a * lean[:, :1] + b * lean[:, 1:]
    pts = p[:, None] + a[:, :, None] * u[:, None] + b[:, :, None] * v[:, None] + high[:, :, None] * n[:, None]
    way = n[:, None] + (a[:, :, None] * u[:, None] + b[:, :, None] * v[:, None]) / big[:, None, None] * 0.35 - (lean[:, :1, None] * u[:, None] + lean[:, 1:, None] * v[:, None]) * 0.8
    way /= length(way.reshape(-1, 3)).reshape(way.shape[:2])[:, :, None]
    base = skin.under[at]
    sun = fade(n @ np.array(seasons.TO_SUN), 0.1, 0.95)
    color = warmer(base, rnd.normal(0.02, 0.13, count) + 0.1 * sun - 0.08)
    color = laid(color, pale, (0.3 if heart else 0.22) * sun * (rnd.random(count) < 0.45))
    ring = np.concatenate([[0], np.repeat(np.arange(1, len(rings)), m)])
    tones = np.array((0.0, 0.03, 0.05, -deep) if heart else (-0.05, 0.05, -deep))[ring]
    full = warmer(np.repeat(color, len(local), 0), np.tile(tones, count))
    if heart:
        full = laid(full, heart[0], np.tile(np.where(ring == 0, 1.0, np.where(ring == 1, 0.55, 0)), count))
        full = laid(full, heart[1], np.tile(np.where(ring == 0, 0.9, 0), count))
    faces = (faces[None] + np.arange(count)[:, None, None] * len(local)).reshape(-1, 3)
    bones = {k: np.repeat(np.broadcast_to(w, (len(skin.pts),))[at], len(local)) for k, w in skin.bones.items()}
    return soft.Skin(pts.reshape(-1, 3), faces, way.reshape(-1, 3), full, bones, 0.0, 'cloth', 0.75)


GRAINED = ('wood', 'planks', 'steel', 'gold', 'bark')  # stuffs with lines along the part
LEAFAGE = {  # shape, size, how far apart, more
    'sakura': ('blossom', 0.039, 0.044, dict(heart=('#e0557f', '#fff0b0'), deep=0.22)),
    'sakura-snow': ('blossom', 0.039, 0.044, dict(heart=('#e0557f', '#fff0b0'), deep=0.22)),
    'sakura-spring': ('blossom', 0.039, 0.044, dict(heart=('#e0557f', '#fff0b0'), deep=0.22)),
    'maple-autumn': ('maple', 0.052, 0.041, dict(pale='#ffd070')),
    'ginkgo-autumn': ('ginkgo', 0.05, 0.041, dict(pale='#ffe884')),
}
BUSHES = ('oval', 0.042, 0.03, dict(pale='#e8f7a0'))

MORE = {}  # what one thing gets beyond that: a function of the finished Thing, {piece: skins}


def lamps_of(mould, k=1.0):
    """Paper lanterns and glowing coals light up what is near them, see soft._lamp_light."""
    out = []
    for part in (p for parts in mould.pieces.values() for p in parts):
        stuff = getattr(part, 'stuff', None)
        if stuff not in ('paper', 'ember'):
            continue
        lo, hi = part.verts.min(0) / k, part.verts.max(0) / k  # the mould is made smaller by k
        mid, size = (lo + hi) / 2, hi - lo
        if stuff == 'paper':
            c = soft.ink(part.colors[len(part.colors) // 2] if part.colors else '#ffd27a')
            red = c[1] < 0.35 * c[0]
            out.append((mid, 0.42 * float(max(size[:2])), 1.0, 1.0, '#ff7038' if red else '#ffbe58'))
        elif size.max() > 0.12:  # a bed of coals: a few lights along it
            axis = int(size.argmax())
            n = max(1, round(size[axis] / 0.16))
            for i in range(n):
                at = mid.copy()
                at[axis] = lo[axis] + size[axis] * (i + 0.5) / n
                at[2] += 0.05
                out.append((at, 0.06, 0.8, 1.0 / n ** 0.4, '#ff7426'))
    return out


def build(name):
    start = time.time()
    mould = MOULDS[name]
    c = Thing(name)
    old = c.mould
    soft.track(f'{name}-ver02', old.category)
    pieces = c.build()
    for piece, skins in (MORE[name](c) if name in MORE else {}).items():
        pieces.setdefault(piece, []).extend(skins)
    model = Figure(old.category, f'{name}-ver02', old.title + ', ver02')
    for group in pieces.values():
        for s in group:
            s.pts = s.pts / c.k
    for piece, skins in pieces.items():
        soft.keep_piece(f'{name}-ver02', piece, skins)
    pieces.update(soft.last_pieces(f'{name}-ver02'))
    model.line, model.pieces, model.lamps = old.line * 0.72, pieces, lamps_of(old, c.k)
    pts = np.concatenate([s.pts for g in pieces.values() for s in g])
    low, size = float(pts[:, 2].min()), float((pts.max(0) - pts.min(0)).max())
    model.sky = {'far': 0.11 / c.k, 'ground': low - 0.001 / c.k, 'wide': 2 * size, 'samples': 128}
    if old.bones:
        model.bones, model.clips = old.bones, old.clips
    else:
        model._skeleton, model._weigh = lambda: None, lambda *_: None
        for g in pieces.values():
            for s in g:
                s.bones = {}
    info = model.save()
    print('BUILT', info['name'], 'size', *info['size'], 'triangles', info['triangles'], 'seconds', round(time.time() - start), c.count)


if __name__ == '__main__':
    for name in sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else MOULDS:
        build(name)
