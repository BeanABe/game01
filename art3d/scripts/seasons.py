# Author: Vu Le Minh
"""Trees and leaves of the seasons: a cherry tree in spring, a maple and a ginkgo tree in autumn, their flowers
and leaves, a heap of leaves and a square of ground covered with them.

A crown is made of clouds. A cloud is many balls melted into one skin, so its edge is scalloped. The
balls on the side of the sun get a second skin in the bright color, a hair larger than the deep one,
so the border between light and shade runs along the balls and is scalloped too.
"""
import bmesh
from carpentry import *  # noqa: F403
from carpentry import _rings
from garden import sway
from kit import loft
from plants import blade, edge, facets

TAU = 2 * math.pi
TO_SUN = Vector((-0.42, -0.3, 0.86)).normalized()
PINK = ('#e985a4', '#fab5c9', '#fee3ea', '#dd6a8b')  # deep, bright, patches of light, marks
RED = ('#bf3a2c', '#e4583a', '#f58a55', '#a92f28')
FIRE = ('#d8611f', '#f58f35', '#fcb863', '#c04f1c')
SUNNY = ('#dc8f26', '#f8c243', '#fee08a', '#d07d1f')
BARK, BARK_DEEP, BARK_LIGHT = '#a56c4e', '#6f4434', '#c99470'


# ---- clouds ----------------------------------------------------------------------------------------

def _ball(level):
    """Points and triangles spread evenly over a ball."""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=level, radius=1)
    bm.verts.ensure_lookup_table()
    out = np.array([v.co for v in bm.verts]), np.array([[v.index for v in f.verts] for f in bm.faces])
    bm.free()
    return out


class Cloud:
    def __init__(self, center, radii, tones, seed=0.0, puffs=28, level=5, outline=1.0, shade=-0.04):
        self.center, self.radii, self.tones, self.outline, self.level = np.array(center, float), np.array(radii, float), tones, outline, level
        rnd = np.random.default_rng(int(seed * 10) + 7)
        dirs = rnd.normal(size=(puffs, 3))
        dirs /= np.linalg.norm(dirs, axis=1)[:, None]
        for _ in range(60):  # push the balls apart until they are spread evenly, but not in rows
            gap = dirs[:, None] - dirs[None]
            far = np.linalg.norm(gap, axis=2) + np.eye(puffs)
            dirs += (gap / far[..., None] ** 3).sum(1) * 0.6 / puffs
            dirs /= np.linalg.norm(dirs, axis=1)[:, None]
        wide = math.sqrt(4 / puffs)  # half the way to the next ball
        size = wide * 0.98 * rnd.uniform(0.9, 1.16, puffs)
        balls = [(d * (1.08 - r), r) for d, r in zip(dirs, size)]
        sunny = [d @ np.array(TO_SUN) > shade for d in dirs]
        self.all = [(np.zeros(3), 0.8)] + balls
        self.bright = [(np.zeros(3), 0.5)] + [(c, r * 1.02 + 0.012) for (c, r), on in zip(balls, sunny) if on]
        self.balls = self.all

    def reach(self, d):
        """How far the skin is from the middle in every direction d (in the cloud's own round shape)."""
        best = np.zeros(len(d))
        for c, r in self.balls:
            along = d @ c
            inside = r * r - c @ c + along ** 2
            best = np.maximum(best, np.where(inside > 0, along + np.sqrt(np.maximum(inside, 0)), 0))
        return best

    def depth(self, points):
        """How deep points lie under the skin, in metres; negative is outside."""
        q = (points - self.center) / self.radii
        far = np.linalg.norm(q, axis=1)
        return (self.reach(q / np.maximum(far, 1e-9)[:, None]) - far) * self.radii.min()

    def spot(self, d):
        """A place on the skin and the way it looks."""
        d = np.array(d, float)
        d /= np.linalg.norm(d)
        at = lambda v: self.center + self.radii * v * self.reach(v[None])[0]
        u = np.cross(d, (0, 0, 1) if abs(d[2]) < 0.9 else (1, 0, 0))
        u /= np.linalg.norm(u)
        v = np.cross(u, d)
        around_ = [at((d + 0.16 * (u * math.cos(a) + v * math.sin(a))) / np.linalg.norm(d + 0.16 * (u * math.cos(a) + v * math.sin(a)))) for a in (0, TAU / 3, 2 * TAU / 3)]
        n = np.cross(around_[1] - around_[0], around_[2] - around_[0])
        n *= np.sign(n @ (d * self.radii)) / np.linalg.norm(n)
        return Vector(at(d)), Vector(n)

    def lit(self):
        """The bright skin."""
        out = Cloud.__new__(Cloud)
        out.__dict__.update(self.__dict__)
        out.balls = self.bright
        return out


def crown(clouds):
    """Skins of all clouds without what is hidden inside others, then patches of light."""
    every = [(c, k) for c in clouds for k in (0, 1)]
    skins = {id(c): (c, c.lit()) for c in clouds}
    parts = []
    for c, k in every:
        me = skins[id(c)][k]
        d, faces = _ball(me.level)
        points = me.center + me.radii * d * me.reach(d)[:, None]
        keep = np.ones(len(points), bool)
        for other in clouds:
            for j, skin in enumerate(skins[id(other)]):
                if other is c and j == k:
                    continue
                keep &= skin.depth(points) < (0.022 if other is c else 0.05)
        faces = faces[keep[faces].any(1)]
        used = np.unique(faces)
        place = np.zeros(len(points), int)
        place[used] = range(len(used))
        part = Part(points[used], [tuple(int(place[i]) for i in f) for f in faces], me.tones[k], 'crown', me.outline)
        part.open = True
        parts.append(part)
    return parts


def lights(cloud, *spots):
    """Small clouds of light: (direction, size) for each, made of round patches that touch."""
    out = []
    for d, size in spots:
        d = Vector(d).normalized()
        u = Vector((0, 0, 1)).cross(d).normalized()
        v = d.cross(u)
        for x, y, k in ((0, 0, 1.0), (0.95, 0.5, 0.72), (-0.95, -0.55, 0.66), (1.7, 0.35, 0.42)):
            out.append(lay(blob((0, 0, 0), (size * k, size * k * 0.92, 0.008), cloud.tones[2], seg=20, rows=8, outline=0), cloud, d + (u * x + v * y) * size / cloud.radii.mean(), 0, 0.009))
    return out


def lay(part, cloud, d, turn=0.0, lift=0.0):
    """Lays something flat (made around the origin, looking up) on a cloud, so that it follows its bumps."""
    p, n = cloud.spot(d)
    m = np.array((n.to_track_quat('Z', 'Y').to_matrix() @ Matrix.Rotation(turn, 3, 'Z')).transposed())
    flat = np.array(p) + part.verts * (1, 1, 0) @ m
    ways = (flat - cloud.center) / cloud.radii
    ways /= np.linalg.norm(ways, axis=1)[:, None]
    far = np.maximum(cloud.reach(ways), cloud.lit().reach(ways))
    part.verts = cloud.center + cloud.radii * ways * far[:, None] + np.outer(part.verts[:, 2] + lift, np.array(n))
    part.bone = 'crown'
    return part


# ---- leaves and petals --------------------------------------------------------------------------------
# All of them lie on the ground: the stalk ends near the origin's -Y side, the tip points to +Y, up is +Z.

def sheet(rim, colors, bend, thick=0.012, middle=(0, 0), rings=(0.4, 0.75, 1.0), outline=1.0):
    """A thin bent plate; `rim` goes around `middle`. colors: left half and right half."""
    mx, my = middle
    n, k = len(rim), len(rings)
    point = lambda x, y, low: (x, y, bend(x, y) - (thick if low else 0))
    top = [point(mx, my, 0)] + [point(mx + (x - mx) * r, my + (y - my) * r, 0) for r in rings for x, y in rim]
    low = [point(mx, my, 1)] + [point(mx + (x - mx) * r, my + (y - my) * r, 1) for r in rings for x, y in rim]
    m = len(top)
    at_ = lambda r, i: 1 + r * n + i % n
    faces = [(0, at_(0, i), at_(0, i + 1)) for i in range(n)] + [(at_(r, i), at_(r + 1, i), at_(r + 1, i + 1), at_(r, i + 1)) for r in range(k - 1) for i in range(n)]
    faces += [tuple(m + i for i in reversed(f)) for f in faces]
    faces += [(at_(k - 1, i), m + at_(k - 1, i), m + at_(k - 1, i + 1), at_(k - 1, i + 1)) for i in range(n)]
    return Part(top + low, faces, lambda x, y, z: colors[0] if x < 0 else colors[1], outline=outline)


def vein(points, r, color, bend, lift=0.004):
    """A thin ribbon on a leaf, pointed at its end."""
    n, pts = len(points), [Vector(p) for p in points]
    verts = []
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        w = r * (1 - 0.8 * i / (n - 1))
        verts += [(x, y, bend(x, y) + lift) for x, y in (p + Vector((d.y, -d.x)) * w, p - Vector((d.y, -d.x)) * w)]
    part = Part(verts, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n - 1)], color, outline=0)
    part.open = True
    return part


def _polar(*points):
    """(degrees from the tip, distance) for the right half of a leaf."""
    return [(r * math.sin(math.radians(a)), r * math.cos(math.radians(a))) for a, r in points]


def _round(points, n=3):
    """A soft curve through the points."""
    return [tuple(p[:2]) for p in kit.smooth_path([(x, y, 0) for x, y in points], n)]


MAPLE = _polar((165, 0.06), (143, 0.36), (131, 0.4), (113, 0.8), (103, 0.6), (95, 0.64), (86, 0.48), (74, 0.7), (69, 0.84), (61, 0.8), (50, 1.12), (42, 0.86), (36, 0.9), (31, 0.68), (26, 0.55), (23, 0.78), (20, 0.93), (13, 0.92), (0, 1.32))


def maple_leaf(size=0.16, tones=RED, curl=0.35, fold=0.18, stalk=True, outline=1.0, veins=True):
    rim = MAPLE + [(-x, y) for x, y in reversed(MAPLE[:-1])]
    rim = [(x * size, y * size) for x, y in rim]
    bend = lambda x, y: size * (0.05 + fold * 0.6 * abs(x) / size + curl * ((x * x + (y - 0.35 * size) ** 2) / size ** 2) * (0.35 if y > 0 else 0.2) - 0.045 * abs(math.sin(3.6 * math.atan2(x, y + 1e-6))) * min(1, math.hypot(x, y) / size))
    deep, bright, _, mark = tones
    out = [sheet(rim, (bright, _mix(bright, deep, 0.45)), bend, size * 0.07, outline=outline)]
    if veins:
        for x, y in ((0, 1.14), (0.74, 0.62), (-0.74, 0.62), (0.6, -0.25), (-0.6, -0.25)):
            out.append(vein([(0, 0), (x * size * 0.5, y * size * 0.5), (x * size, y * size)], size * 0.03, mark, bend, size * 0.012))
    if stalk:
        out.append(tube([(0, 0.02 * size, 0.05 * size, 0.045 * size), (0.03 * size, -0.28 * size, 0.06 * size, 0.035 * size), (0.13 * size, -0.62 * size, 0.1 * size, 0.045 * size)], mark, seg=6, steps=2, outline=outline * 0.8))
    return out


def ginkgo_leaf(size=0.17, tones=SUNNY, wave=0.09, outline=1.0):
    rim = [(0.05, -0.02), (0.17, 0.045), (0.4, 0.155)]  # each point further round than the one before, or the leaf folds over itself
    for i in range(19):
        a = math.radians(24 + 66 * i / 18)
        r = 1.02 - 0.03 * abs(math.sin(5.5 * a * 2)) - 0.3 * max(0, 1 - (18 - i) / 3.2) ** 1.3
        rim.append((r * math.cos(a), r * math.sin(a)))
    rim += [(-x, y) for x, y in reversed(rim[:-1])]
    rim = [(x * size, y * size) for x, y in rim]
    bend = lambda x, y: size * (0.04 + wave * math.sin(9 * math.atan2(x, y + 0.05 * size)) * math.hypot(x, y) / size + 0.2 * (x / size) ** 2 + 0.06 * (y / size))
    deep, bright, _, mark = tones
    out = [sheet(rim, (bright, _mix(bright, deep, 0.3)), bend, size * 0.07, (0, 0.03 * size), outline=outline)]
    for a in (43, 57, 73, 107, 123, 137):  # all of them inside the rim
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        out.append(vein([(c * size * 0.16, s * size * 0.2), (c * size * 0.48, s * size * 0.5), (c * size * 0.8, s * size * 0.8)], size * 0.02, mark, bend, size * 0.01))
    out.append(tube([(0, 0.06 * size, 0.05 * size, 0.055 * size), (0.02 * size, -0.35 * size, 0.06 * size, 0.04 * size), (0.14 * size, -0.78 * size, 0.12 * size, 0.055 * size)], _mix(bright, deep, 0.6), seg=6, steps=2, outline=outline * 0.8))
    return out


def oval_leaf(size=0.12, tones=FIRE, wide=0.31, fold=0.35, outline=1.0):
    """A plain pointed leaf from the origin to +Y."""
    half = [(max(0.03, math.sin(math.pi * t) ** 0.9 * (1 - 0.18 * (t - 0.4))) if 0 < t < 1 else 0.0, 1.06 * t) for t in (0, 0.14, 0.3, 0.46, 0.62, 0.78, 0.9, 1)]
    rim = [(x * wide * size, y * size) for x, y in half + [(-x, y) for x, y in reversed(half[1:-1])]]
    bend = lambda x, y: size * (0.03 + fold * abs(x) / size + 0.22 * (y / size - 0.4) ** 2)
    deep, bright, _, mark = tones
    return [sheet(rim, (bright, _mix(bright, deep, 0.5)), bend, size * 0.07, (0, 0.45 * size), (0.45, 0.8, 1.0), outline), vein([(0, 0), (0, 0.45 * size), (0, 0.92 * size)], size * 0.03, mark, bend, size * 0.01)]


def sprig(size=0.13, tones=FIRE, three=True):
    """Two or three small leaves on one twig."""
    out = [tube([(0.05 * size, -0.55 * size, 0.03, 0.05 * size), (0, 0, 0.035, 0.04 * size), (0, 0.35 * size, 0.04, 0.03 * size)], BARK_DEEP, seg=7, steps=3, outline=0.8)]
    for turn, y, k in ((62, 0.0, 0.85), (-58, 0.12, 0.9), (8, 0.35, 1.0))[:3 if three else 2]:
        out += [p.turn(0, 0, math.radians(turn)).move(0, y * size, 0.02) for p in oval_leaf(size * k, tones)]
    return out


def _mix(a, b, t):
    return '#%02x%02x%02x' % tuple(round(int(a[k:k + 2], 16) * (1 - t) + int(b[k:k + 2], 16) * t) for k in (1, 3, 5))


def put(parts, x=0, y=0, z=0, turn=0.0, tilt=0.0, lean=0.0):
    """Tilts and leans (degrees) a flat thing, turns it and moves it."""
    return [p.turn(math.radians(tilt), math.radians(lean), 0).turn(0, 0, math.radians(turn)).move(x, y, z) for p in parts]


PETAL = _round([(0.02, 0.0), (0.17, 0.2), (0.36, 0.48), (0.41, 0.74), (0.31, 0.95), (0.15, 1.05)], 2) + [(0.0, 0.89)]


def petal(size=0.1, colors=('#fbc3d3', '#f7b0c4'), lift=0.2, cup=0.25, blush=True, outline=1.0, simple=False):
    half = PETAL[::2] + PETAL[-1:] if simple else PETAL
    rim = [(x * size, y * size) for x, y in half + [(-x, y) for x, y in reversed(half[:-1])]]
    bend = lambda x, y: size * (lift * y / size + cup * (y / size) ** 2 * 0.5 + 0.55 * (x / size) ** 2)
    out = [sheet(rim, colors, bend, size * 0.08, (0, 0.5 * size), (1.0,) if simple else (0.45, 0.8, 1.0), outline)]
    if blush:
        out.append(sheet([(x * size * 0.62, y * size * 0.5) for x, y in PETAL[:-3] + [(0, 1.0)] + [(-x, y) for x, y in reversed(PETAL[:-3])]], ('#ef7f9d',) * 2, lambda x, y: bend(x, y) + size * 0.02, size * 0.03, (0, 0.25 * size), (0.5, 1.0), 0))
    return out


def blossom(size=0.1, simple=False, line=1.0, colors=('#fbc3d3', '#f7b0c4')):
    """An open cherry flower that looks up."""
    out = []
    for i in range(5):
        out += put(petal(size, colors, simple=simple, outline=line), turn=72 * i, z=0.002 * (i % 2))
    for i in range(0, 10, 2 if simple else 1):
        a, far = TAU * i / 10 + 0.3, size * (0.42 if i % 2 else 0.32)
        tip = (far * math.cos(a), far * math.sin(a), size * 0.26)
        out += [tube([(0, 0, size * 0.08, size * 0.018), (*tip, size * 0.014)], '#d9557c', seg=6, steps=1, outline=0), blob(tip, (size * 0.042,) * 3, '#c93f6b', seg=8, rows=6, outline=0)]
    return out + [blob((0, 0, size * 0.12), (size * 0.1, size * 0.1, size * 0.09), '#fff3d6', seg=10, rows=8, outline=0.4)]


def bud(size=0.1, open_=0.5):
    """A flower that is still closed, from the origin to +Z, with its dark cup."""
    out = [loft([(0, 0, 0, size * 0.1, size * 0.1), (size * 0.2, 0, 0, size * 0.22, size * 0.22), (size * 0.42, 0, 0, size * 0.25, size * 0.25), (size * 0.46, 0, 0, size * 0.1, size * 0.1)], '#a84a63', seg=12, outline=0.8)]
    out += [p.turn(math.radians(72)).turn(0, 0, TAU * i / 5).move(0.17 * size * math.cos(TAU * i / 5 + math.pi / 2) * 1.05, 0.17 * size * math.sin(TAU * i / 5 + math.pi / 2) * 1.05, size * 0.3) for i in range(5) for p in oval_leaf(size * 0.36, ('#8f3b53', '#a84a63', '', '#8f3b53'), 0.5, 0.1, 0.6)[:1]]
    for ring, (n, k, tilt) in enumerate(((3, 0.86, 86), (5, 0.95, 80 - 26 * open_))):
        for i in range(n):
            a = TAU * (i + 0.5 * ring) / n
            out += [p.turn(math.radians(tilt)).turn(0, 0, a).move(0, 0, size * 0.3) for p in petal(size * k, (('#f9b9cb', '#f5a5bb'), ('#fdcfdb', '#f9bccd'))[ring], -0.15, 0.3 + 0.5 * (1 - open_), False)]
    return out


# ---- trees -------------------------------------------------------------------------------------------------

def _lean(x, y, z):
    t = fade(z, 0.4, 1.7)
    return {'crown': t, 'root': 1 - t}


def trunk(line, roots, branches, stripes):
    """A trunk that bends along `line`; roots: (angle, length); branches: lists of points with their thickness."""
    out = [tube(line, BARK, _lean, 22, steps=8, round_ends=False)]
    x0, y0 = line[0][:2]
    for a, r in roots:
        c, s = math.cos(a), math.sin(a)
        out.append(tube([(x0 + 0.05 * c, y0 + 0.05 * s, 0.34, 0.1), (x0 + 0.17 * c, y0 + 0.17 * s, 0.13, 0.095), (x0 + 0.3 * c, y0 + 0.3 * s, 0.045, 0.07), (x0 + r * c, y0 + r * s, 0.008, 0.02)], BARK, _lean, 12))
    out += [tube(b, BARK, _lean, 12) for b in branches]
    path = kit.smooth_path(line, 12)
    for a, z0, z1, tone in stripes:  # grooves and lit ridges in the bark
        pts = []
        for z in np.linspace(z0, z1, 5):
            x, y, _, r = path[np.argmin(abs(path[:, 2] - z))]
            b = a + 0.25 * math.sin(3 * z + a)
            pts.append((x + r * 0.985 * math.cos(b), y + r * 0.985 * math.sin(b), z, 0.013 * math.sin(math.pi * (0.12 + 0.76 * (z - z0) / (z1 - z0)))))
        out.append(tube(pts, tone, _lean, 6, outline=0))
    return out


GREEN, STRAW = ('#6fa648', '#a5d673', '', '#5d9440'), ('#c0964a', '#e3c27a', '', '#a87f3a')


def sprout(x, y, size=1.0, tones=GREEN):
    """Three round leaves of grass, as in a picture book."""
    out = []
    for turn, tilt, high in ((62, 40, 0.19), (-62, 38, 0.17), (6, 70, 0.21)):
        out += put(oval_leaf(high * size, tones, 0.17, 0.3, 0.7), x, y, 0.0, turn, tilt)
    return out


def marks(cloud, spots, make):
    """Small leaves or petals on a cloud: (direction, turn) for each."""
    return [lay(part, cloud, d, math.radians(turn), 0.011) for i, (d, turn) in enumerate(spots) for part in make(i)]


def sakura_spring():
    clouds = [
        Cloud((0, 0.05, 1.82), (1.26, 1.18, 0.66), PINK, 0.4, 52), Cloud((0.0, 0.04, 2.32), (1.0, 0.94, 0.72), PINK, 1.1, 42, 5, 0.7),
        Cloud((-0.76, -0.5, 1.8), (0.62, 0.56, 0.5), PINK, 2.0, 28, 5, 0.8), Cloud((0.56, -0.6, 1.8), (0.62, 0.52, 0.46), PINK, 0.2, 30, 5, 0.9),
        Cloud((0.92, 0.22, 1.84), (0.54, 0.54, 0.48), PINK, 1.5, 28, 5, 0.7), Cloud((0.2, 0.84, 1.74), (0.62, 0.52, 0.46), PINK, 0.9, 28, 5, 0.7), Cloud((-0.78, 0.5, 1.74), (0.56, 0.54, 0.46), PINK, 2.6, 28, 5, 0.7),
    ]
    _, top, left, right, east, back, west = clouds
    leaves = crown(clouds)
    glow = lights(top, ((-0.5, -0.64, 0.6), 0.125), ((0.1, -0.7, 0.75), 0.045), ((-0.25, -0.1, 0.97), 0.06))
    glow += lights(left, ((-0.35, -0.6, 0.72), 0.095)) + lights(right, ((-0.3, -0.55, 0.78), 0.095)) + lights(east, ((-0.05, -0.55, 0.8), 0.08)) + lights(west, ((-0.6, 0.1, 0.8), 0.06)) + lights(back, ((-0.2, 0.3, 0.9), 0.06))
    one = lambda size, tone: oval_leaf(size, (PINK[3], tone, '', '#c65478'), 0.3, 0.08, 0)
    pair = lambda i: put(one(0.13, '#ea86a4'), -0.035, 0, 0, 28) + put(one(0.15, '#f093ae'), 0.03, 0.01, 0, -34)
    single = lambda i: one(0.14, '#ec8ba8')
    flowers = marks(top, (((0.35, -0.8, 0.45), 20), ((0.7, -0.35, 0.6), -60), ((-0.2, 0.3, 0.92), 100), ((-0.75, 0.3, 0.5), 60)), pair) + marks(top, (((-0.62, -0.7, 0.2), 70), ((0.05, -0.2, 0.97), -20)), single)
    flowers += marks(left, (((-0.15, -0.95, 0.2), 60), ((-0.9, -0.2, 0.35), 10)), pair) + marks(right, (((0.42, -0.8, 0.4), 80), ((0.85, -0.2, 0.45), -40)), single) + marks(right, (((0.0, -0.98, 0.05), -10),), pair) + marks(east, (((0.6, -0.3, 0.7), 30), ((0.6, 0.6, 0.45), -80)), pair) + marks(back, (((-0.3, 0.6, 0.7), 30), ((-0.8, 0.1, 0.5), 110)), pair)
    # a few open flowers, so that it is a cherry tree from near too
    for c, d, s, turn in ((left, (0.3, -0.72, 0.6), 0.1, 10), (right, (0.55, -0.6, 0.62), 0.09, 40), (top, (-0.05, -0.92, 0.35), 0.1, 25), (top, (0.55, -0.6, 0.62), 0.085, 0), (east, (0.45, -0.7, 0.45), 0.09, 15), (clouds[0], (-0.95, -0.1, 0.1), 0.09, 50), (clouds[0], (0.15, -1, -0.05), 0.08, 5), (top, (-0.4, 0.75, 0.55), 0.1, 35), (back, (0.2, 0.8, 0.5), 0.09, 0), (west, (-0.6, -0.1, 0.75), 0.09, 20)):
        flowers += marks(c, ((d, turn),), lambda i, s=s: blossom(s * 1.15, True, 0, ('#fff1f5', '#ffe0e9')))
    wood = trunk([(0.0, 0, 0.0, 0.25), (-0.02, 0, 0.12, 0.215), (-0.05, 0, 0.36, 0.165), (0.0, 0, 0.68, 0.155), (0.04, 0, 0.95, 0.165), (0.03, 0, 1.3, 0.13), (0, 0, 1.6, 0.09)],
                 ((-2.75, 0.5), (-1.45, 0.42), (-0.45, 0.48), (0.8, 0.44), (2.1, 0.46)),
                 [[(0.0, -0.02, 0.86, 0.1), (-0.26, -0.12, 1.12, 0.075), (-0.56, -0.24, 1.4, 0.05)], [(-0.2, -0.1, 1.08, 0.05), (-0.24, -0.26, 1.22, 0.045), (-0.3, -0.42, 1.42, 0.035)],
                  [(0.06, -0.02, 0.84, 0.1), (0.3, -0.16, 1.08, 0.07), (0.52, -0.34, 1.36, 0.045)], [(0.04, 0.03, 0.95, 0.09), (0.3, 0.26, 1.2, 0.06), (0.6, 0.4, 1.45, 0.04)], [(0, 0.04, 0.95, 0.085), (-0.24, 0.34, 1.22, 0.055), (-0.4, 0.56, 1.42, 0.04)]],
                 ((-1.9, 0.2, 0.85, BARK_DEEP), (-1.15, 0.12, 0.62, BARK_DEEP), (-0.55, 0.3, 0.95, BARK_DEEP), (-2.5, 0.16, 0.8, BARK_LIGHT), (-2.2, 0.55, 1.1, BARK_LIGHT), (0.4, 0.2, 0.8, BARK_DEEP)))
    ground = [q for x, y, s in ((-0.62, -0.32, 1.15), (0.66, -0.3, 1.25), (-0.18, -0.62, 0.8), (0.42, -0.62, 0.8), (0.35, 0.62, 1.0), (-0.6, 0.42, 1.0)) for q in sprout(x, y, s)]
    for i, (a, r) in enumerate(((0.2, 0.75), (1.1, 1.0), (2.2, 0.7), (3.0, 1.05), (3.6, 0.72), (4.2, 0.95), (4.75, 0.78), (5.2, 1.1), (5.7, 0.72), (6.0, 1.05))):
        ground += put(petal(0.085, lift=0.05, blush=False, outline=0.6), r * math.cos(a), r * math.sin(a), 0.012, 70 * i)
    ground += put(blossom(0.11, True, 0.35), -0.42, -0.82, 0.012, 20) + put(blossom(0.1, True, 0.35), 0.86, -0.12, 0.012, 50)
    return {'Trunk': wood, 'Blossom': leaves, 'Light': glow, 'Flowers': flowers, 'Ground': ground}


def maple_autumn():
    clouds = [
        Cloud((0, 0.08, 2.4), (0.74, 0.68, 0.54), RED, 0.5, 34),
        Cloud((-0.58, -0.36, 2.04), (0.5, 0.44, 0.36), SUNNY, 1.2, 28), Cloud((0.12, -0.74, 1.72), (0.56, 0.44, 0.38), SUNNY, 0.1, 28), Cloud((0.72, -0.26, 2.0), (0.5, 0.46, 0.4), FIRE, 2.2, 28),
        Cloud((-0.98, 0.12, 1.66), (0.46, 0.46, 0.42), RED, 0.8, 28), Cloud((1.02, 0.1, 1.6), (0.46, 0.46, 0.42), RED, 1.7, 28),
        Cloud((-0.6, -0.56, 1.46), (0.52, 0.44, 0.36), FIRE, 2.7, 28), Cloud((0.74, -0.58, 1.4), (0.48, 0.42, 0.35), FIRE, 0.3, 28),
        Cloud((0, 0.18, 1.62), (0.86, 0.62, 0.5), RED, 1.0, 36),
        Cloud((-0.42, 0.72, 1.96), (0.5, 0.42, 0.38), FIRE, 1.9, 28), Cloud((0.45, 0.72, 1.98), (0.48, 0.42, 0.38), SUNNY, 0.6, 28), Cloud((0.0, 0.92, 1.55), (0.6, 0.44, 0.4), RED, 2.4, 28),
    ]
    top, y1, y2, o1, r1, r2, o2, o3, _, o4, y3, r3 = clouds
    leaves, glow, shapes = crown(clouds), [], []
    for c, s in ((top, 0.11), (y1, 0.075), (y2, 0.085), (o1, 0.075), (o2, 0.075), (o3, 0.07), (r2, 0.06), (r1, 0.07)):
        glow += lights(c, ((-0.45, -0.58, 0.68), s * 0.9))
    drawn = lambda c, size, deep=True: (lambda i: maple_leaf(size, (c.tones[3], c.tones[0] if deep else c.tones[2], '', c.tones[3] if deep else c.tones[1]), 0.05, 0.03, False, 0))
    two = lambda c: (lambda i: put(oval_leaf(0.1, (c.tones[3], c.tones[0], '', c.tones[3]), 0.3, 0.06, 0), -0.03, 0, 0, 25) + put(oval_leaf(0.11, (c.tones[3], c.tones[0], '', c.tones[3]), 0.3, 0.06, 0), 0.03, 0, 0, -30))
    for c, a, b in ((top, (0.42, -0.72, 0.5), (0.1, 0.1, 1)), (y1, (-0.1, -0.85, 0.45), (0.45, -0.4, 0.8)), (y2, (-0.2, -0.9, 0.25), (0.4, -0.7, 0.55)), (o1, (0.4, -0.75, 0.5), (0.5, 0.1, 0.8)), (o2, (-0.1, -0.95, 0.2), (0.35, -0.8, 0.45)), (o3, (0.1, -0.9, 0.3), (0.65, -0.55, 0.45)), (r2, (0.35, -0.75, 0.5), (0.7, -0.1, 0.65)), (r1, (-0.5, -0.75, 0.35), (-0.7, -0.1, 0.65)), (o4, (-0.2, 0.7, 0.6), (-0.6, 0.4, 0.6)), (y3, (0.3, 0.7, 0.6), (0.7, 0.3, 0.6)), (r3, (0.1, 0.85, 0.4), (-0.5, 0.7, 0.4))):
        shapes += marks(c, ((a, -20 + 47 * a[0]),), drawn(c, 0.11)) + marks(c, ((b, 60 * b[0]),), two(c))
    shapes += marks(top, (((-0.35, -0.82, 0.32), 25),), drawn(top, 0.11, False)) + marks(top, (((0.7, 0.2, 0.6), 80), ((-0.6, 0.4, 0.6), 200)), drawn(top, 0.1))
    wood = trunk([(0, 0, 0.0, 0.255), (0.0, 0, 0.12, 0.215), (0.0, 0, 0.36, 0.17), (0.01, 0, 0.7, 0.155), (0.0, 0, 1.0, 0.165), (0.0, 0, 1.35, 0.13), (0, 0.02, 1.9, 0.08)],
                 ((-2.8, 0.48), (-1.7, 0.42), (-0.4, 0.52), (0.85, 0.46), (2.2, 0.46)),
                 [[(-0.02, -0.02, 0.88, 0.1), (-0.28, -0.16, 1.1, 0.07), (-0.55, -0.36, 1.32, 0.045)], [(0.02, -0.02, 0.86, 0.1), (0.3, -0.16, 1.06, 0.07), (0.62, -0.38, 1.28, 0.045)], [(0.02, -0.04, 1.08, 0.075), (0.14, -0.28, 1.32, 0.055), (0.14, -0.5, 1.55, 0.04)],
                  [(-0.02, 0, 1.3, 0.08), (-0.3, -0.2, 1.62, 0.05), (-0.5, -0.32, 1.85, 0.035)], [(0.02, 0, 1.3, 0.08), (0.38, -0.1, 1.6, 0.055), (0.64, -0.2, 1.85, 0.035)], [(0, 0.04, 0.95, 0.09), (0.05, 0.4, 1.2, 0.06), (0, 0.7, 1.4, 0.04)]],
                 ((-1.9, 0.2, 0.85, BARK_DEEP), (-1.3, 0.12, 0.7, BARK_DEEP), (-0.7, 0.25, 0.95, BARK_DEEP), (-2.45, 0.16, 0.85, BARK_LIGHT), (-1.6, 0.6, 1.1, BARK_LIGHT), (0.4, 0.2, 0.8, BARK_DEEP)))
    ground = [q for x, y, s in ((-0.62, -0.3, 1.1), (0.66, -0.26, 1.1), (-0.2, -0.62, 0.75), (0.45, -0.6, 0.75), (0.4, 0.6, 1.0), (-0.55, 0.5, 1.0)) for q in sprout(x, y, s, STRAW)]
    for i, (a, r, kind) in enumerate(((3.5, 0.78, RED), (4.25, 0.98, SUNNY), (4.8, 0.72, FIRE), (5.35, 1.05, RED), (5.9, 0.8, SUNNY), (0.3, 1.0, FIRE), (1.2, 0.85, RED), (2.2, 0.95, SUNNY), (2.9, 1.05, FIRE))):
        ground += put(maple_leaf(0.115, kind), r * math.cos(a), r * math.sin(a), 0.01, 77 * i)
    return {'Trunk': wood, 'Leaves': leaves, 'Light': glow, 'Leaf marks': shapes, 'Ground': ground}


GOLDEN = ('#dd9d28', '#f9cd45', '#ffe88e', '#cf8a1f')


def ginkgo_autumn():
    """A tall ginkgo in gold: its clouds stand in tiers that get smaller toward the top."""
    clouds = [Cloud((0.02, 0, 3.02), (0.42, 0.4, 0.5), GOLDEN, 0.3, 26, 5)]
    for n, far, z, size, high, turn in ((4, 0.34, 2.52, 0.4, 0.33, -1.9), (5, 0.55, 2.04, 0.45, 0.34, -1.35), (6, 0.74, 1.55, 0.47, 0.34, -1.75)):
        for i in range(n):
            a = turn + TAU * i / n
            clouds.append(Cloud((far * math.cos(a), far * 0.94 * math.sin(a), z + 0.05 * math.sin(2.3 * i + z)), (size, size * 0.94, high), GOLDEN, 0.7 * i + z, 24, 5 if math.sin(a) < 0.25 else 4, 1.0))
    clouds += [Cloud((0, 0, 2.2), (0.5, 0.48, 0.75), GOLDEN, 1.3, 26, 4), Cloud((0, 0, 1.62), (0.72, 0.68, 0.36), GOLDEN, 2.2, 28, 4)]
    leaves, glow, shapes = crown(clouds), [], []
    outer = clouds[:-2]
    for i, c in enumerate(outer):
        if c.center[1] < 0.35:
            glow += lights(c, ((-0.45, -0.58, 0.68), 0.075 + 0.02 * (i == 0)))
    drawn = lambda size: (lambda i: ginkgo_leaf(size, (GOLDEN[3], '#f0b638', '', '#b87416'), 0.0, 0))
    for i, c in enumerate(outer):
        out = Vector((c.center[0], c.center[1], 0))
        out = out.normalized() if out.length > 0.1 else Vector((0.2, -1, 0))
        shapes += marks(c, (((out.x + 0.35 * math.sin(3 * i), out.y - 0.25, 0.35), 40 * math.sin(2 * i)),), drawn(0.12))
    for c, d, turn, tilt in ((clouds[0], (-0.95, -0.2, 0.05), 65, 62), (clouds[0], (0.95, -0.1, 0.0), -60, 62), (clouds[5], (-1, 0, 0.35), 70, 58), (clouds[7], (1, 0.1, 0.3), -75, 58), (clouds[9], (-0.5, -0.9, 0.3), 25, 58), (clouds[12], (0.95, -0.2, 0.3), -70, 60)):  # leaves that stick out
        p, n = c.spot(d)
        shapes += [q.move(*(p + n * 0.01)) for q in put(ginkgo_leaf(0.13, GOLDEN), 0, 0, 0, turn, tilt)]
        for q in shapes[-9:]:
            q.bone = 'crown'
    wood = trunk([(0, 0, 0.0, 0.24), (0.0, 0, 0.12, 0.2), (0.0, 0, 0.36, 0.155), (0.01, 0, 0.75, 0.14), (0.0, 0, 1.1, 0.145), (0.0, 0, 1.7, 0.11), (0, 0, 2.6, 0.07)],
                 ((-2.8, 0.46), (-1.7, 0.4), (-0.4, 0.5), (0.85, 0.44), (2.2, 0.44)),
                 [[(-0.02, -0.02, 0.9, 0.09), (-0.3, -0.18, 1.14, 0.06), (-0.55, -0.34, 1.34, 0.04)], [(0.02, -0.02, 0.86, 0.09), (0.3, -0.18, 1.08, 0.06), (0.6, -0.36, 1.32, 0.04)], [(0, 0.04, 0.95, 0.08), (0.05, 0.4, 1.2, 0.055), (0, 0.65, 1.4, 0.04)],
                  [(-0.02, -0.04, 1.4, 0.07), (-0.2, -0.38, 1.66, 0.045), (-0.3, -0.5, 1.85, 0.03)], [(0.02, -0.04, 1.35, 0.07), (0.32, -0.34, 1.62, 0.045), (0.5, -0.42, 1.85, 0.03)]],
                 ((-1.9, 0.2, 0.85, BARK_DEEP), (-1.3, 0.12, 0.7, BARK_DEEP), (-0.7, 0.25, 0.95, BARK_DEEP), (-2.45, 0.16, 0.85, BARK_LIGHT), (-1.6, 0.6, 1.1, BARK_LIGHT), (0.4, 0.2, 0.8, BARK_DEEP)))
    ground = [q for x, y, s in ((-0.6, -0.3, 1.05), (0.64, -0.26, 1.1), (0.42, -0.6, 0.75), (-0.5, 0.5, 1.0)) for q in sprout(x, y, s, STRAW)]
    for i, (a, r) in enumerate(((3.45, 0.75), (3.9, 1.05), (4.3, 0.72), (4.75, 0.95), (5.2, 0.7), (5.6, 1.05), (6.1, 0.82), (0.5, 0.9), (1.4, 0.8), (2.5, 0.92))):
        ground += put(ginkgo_leaf(0.125, GOLDEN), r * math.cos(a), r * math.sin(a), 0.01, 77 * i)
    return {'Trunk': wood, 'Leaves': leaves, 'Light': glow, 'Leaf marks': shapes, 'Ground': ground}


# ---- on the ground -------------------------------------------------------------------------------------------

MIX = (lambda s: maple_leaf(s, RED), lambda s: ginkgo_leaf(s * 1.05), lambda s: maple_leaf(s * 0.95, FIRE), lambda s: oval_leaf(s * 1.5, SUNNY, 0.36), lambda s: maple_leaf(s * 0.8, SUNNY),
       lambda s: maple_leaf(s * 0.85, RED), lambda s: ginkgo_leaf(s * 0.8), lambda s: oval_leaf(s * 1.45, FIRE, 0.36), lambda s: maple_leaf(s * 1.05, FIRE), lambda s: oval_leaf(s * 1.3, RED, 0.36), lambda s: sprig(s * 0.95, SUNNY))


def leaf_pile():
    base = blob((0, 0, 0), (0.7, 0.58, 0.36), '#a34f22', seg=26, rows=16).bend(lambda x, y, z: (x, y, max(0, z)))
    leaves, n = [], 74
    for i in range(n):
        t = (i + 0.5) / n
        a, r = i * math.pi * (3 - math.sqrt(5)), math.sqrt(t)
        x, y = 0.74 * r * math.cos(a), 0.62 * r * math.sin(a)
        h = 0.42 * (1 - r ** 2.1) + 0.03
        slope = 46 * r + 12 * math.sin(3 * i)
        parts = MIX[(i * 7 + i // 11) % 10](0.17 + 0.02 * math.sin(2.1 * i))
        # tips point down the slope, every leaf a little its own way
        leaves += [p.turn(math.radians(-slope)).turn(0, 0, a - math.pi / 2 + 0.8 * math.sin(4.7 * i)).move(x, y, h) for p in parts]
    leaves += put(ginkgo_leaf(0.2), 0.02, -0.12, 0.46, -150, 30) + put(maple_leaf(0.2, FIRE), 0.2, 0.0, 0.44, 20, 46) + put(maple_leaf(0.18, RED), -0.2, 0.02, 0.42, 60, 34)
    for p in leaves:  # what would hang below the ground lies on it
        p.bend(lambda x, y, z: (x, y, 0.004 + 0.5 * (z + math.sqrt(z * z + 0.0012))))
    return {'Heap': [base], 'Leaves': leaves}


def autumn_ground():
    """3 m wide; its top is at z = 0 and the earth lies below."""
    s, top, side = 1.5, '#c18048', '#99603a'
    swell = lambda x, y: 0.02 * math.sin(3.1 * x + 2.3 * y + 0.6) + 0.012 * math.sin(6.7 * x - 5.2 * y)

    def wavy(ring):
        out = []
        for x, y, z in ring:
            a = math.atan2(y, x)
            k = 1 + 0.022 * math.sin(5 * a + 0.7) + 0.014 * math.sin(9 * a)
            out.append((x * k, y * k, z))
        return out
    earth = Part(*_rings([wavy(edge(s - 0.06, -0.5)), wavy(edge(s - 0.015, -0.45)), wavy(edge(s, -0.3)), wavy(edge(s, -0.1))], (0, 0, -0.5), (0, 0, -0.1)), side)
    cover = Part(*_rings([wavy(edge(s - 0.05, -0.14, wave=swell)), wavy(edge(s + 0.014, -0.13, wave=swell)), wavy(edge(s + 0.014, -0.04)), wavy(edge(s - 0.05, 0.0))], (0, 0, -0.13), (0, 0, 0)), top)
    stones = [blob((x, y, z), r, '#6f4229', seg=10, rows=8, outline=0) for x, y, z, r in ((-0.9, -1.49, -0.27, (0.05, 0.02, 0.03)), (-0.1, -1.5, -0.33, (0.035, 0.02, 0.025)), (0.7, -1.5, -0.24, (0.045, 0.02, 0.028)), (1.49, -0.6, -0.3, (0.02, 0.045, 0.03)), (1.5, 0.35, -0.25, (0.02, 0.035, 0.025)), (0.25, -1.51, -0.2, (0.025, 0.02, 0.02)))]
    corners = [q for x, y in ((-1.3, -1.3), (1.3, -1.3), (-1.3, 1.3), (1.3, 1.3)) for k in range(5) for q in facets([blade(x, y, math.degrees(math.atan2(y, x)) - 80 + 40 * k, 0.14, 0.17, 0.07, 0.4, 0, ('#b9783f', '#a96a36')[k % 2], tip=0.3, n=5)])]
    leaves, i = [], 0
    for r, n in ((0.0, 1), (0.38, 7), (0.8, 13), (1.12, 16)):
        for k in range(n):
            a = TAU * k / n + r * 5
            x, y = r * math.cos(a) + 0.07 * math.sin(5.1 * i), r * math.sin(a) + 0.07 * math.cos(3.7 * i)
            leaves += put(MIX[(i * 7 + i // 11) % 11](0.25 + 0.03 * math.sin(2.7 * i)), x, y, 0.012 + 0.006 * (i % 3), 137 * i)
            i += 1
    bits = [blob((1.3 * math.sin(2.4 * j), 1.3 * math.sin(3.9 * j + 1), 0.004), (0.03, 0.013, 0.006), ('#e0a75a', '#a5622f')[j % 2], seg=8, rows=6, outline=0).turn(0, 0, 0) for j in range(26)]
    return {'Earth': [earth] + stones, 'Cover': [cover], 'Corners': corners, 'Leaves': leaves, 'Bits': bits}


def flower_sprig():
    """A twig with an open flower and buds, standing up and looking at the camera."""
    wood = [tube(p, '#94485c', seg=10) for p in ([(0.05, 0.02, 0.0, 0.016), (0.03, 0.01, 0.14, 0.014), (0.0, 0.0, 0.3, 0.013), (-0.1, 0, 0.42, 0.011)], [(0.0, 0.0, 0.3, 0.012), (0.09, 0, 0.44, 0.01), (0.12, 0, 0.5, 0.009)], [(0.02, 0, 0.24, 0.011), (0.12, 0, 0.32, 0.009), (0.17, 0, 0.36, 0.008)], [(0.03, 0, 0.17, 0.01), (0.12, 0, 0.21, 0.008), (0.17, 0, 0.215, 0.008)])]
    flowers = put(blossom(0.125), 0.0, -0.035, 0.27, 0, 78)
    for x, z, lean, size, wide in ((-0.1, 0.42, -28, 0.12, 0.8), (0.12, 0.5, 22, 0.125, 0.9), (0.17, 0.36, 42, 0.1, 0.2), (0.17, 0.215, 80, 0.095, 0.15)):
        flowers += put(bud(size, wide), x, 0, z, 0, 0, lean)
    return {'Twig': wood, 'Flowers': flowers}


def lying(name, title, build, line=0.006):
    return thing('plants', name, title, lambda: {'Leaf': build()}, line, 1.0)


TREE = {'line': 0.012, 'detail': 1.0, 'bones': {'crown': ('root', (0, 0, 0.9), (0, 0, 2.2))}, 'clips': [('sway', 120, sway)], 'depth': 0.75}
MODELS = {
    'sakura-spring': thing('decor', 'sakura-spring', 'Cherry tree in spring', sakura_spring, **TREE),
    'maple-autumn': thing('decor', 'maple-autumn', 'Maple tree in autumn', maple_autumn, **TREE),
    'ginkgo-autumn': thing('decor', 'ginkgo-autumn', 'Ginkgo tree in autumn', ginkgo_autumn, **TREE),
    'leaf-pile': thing('plants', 'leaf-pile', 'Heap of autumn leaves', leaf_pile, 0.007, 1.0),
    'autumn-ground': thing('plants', 'autumn-ground', 'Square of ground with autumn leaves', autumn_ground, 0.008, 1.0),
    'leaf-maple-red': lying('leaf-maple-red', 'Red maple leaf', lambda: maple_leaf(0.17, RED)),
    'leaf-maple-orange': lying('leaf-maple-orange', 'Orange maple leaf', lambda: maple_leaf(0.15, FIRE)),
    'leaf-maple-yellow': lying('leaf-maple-yellow', 'Yellow maple leaf', lambda: maple_leaf(0.16, SUNNY)),
    'leaf-ginkgo': lying('leaf-ginkgo', 'Ginkgo leaf', ginkgo_leaf),
    'leaf-sprig': lying('leaf-sprig', 'Twig with three autumn leaves', lambda: sprig(0.15, FIRE)),
    'sakura-flower': lying('sakura-flower', 'Cherry flower', lambda: blossom(0.12)),
    'sakura-petal': lying('sakura-petal', 'Petal of a cherry flower', lambda: petal(0.1, blush=False), 0.0025),
    'sakura-sprig': thing('plants', 'sakura-sprig', 'Cherry twig with buds and a flower', flower_sprig, 0.006, 1.0),
}
