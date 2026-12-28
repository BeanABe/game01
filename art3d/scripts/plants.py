# Author: Vu Le Minh
"""Grass, wild flowers and a square of lawn, cut from flat facets like folded paper.

The look comes from `facets`: every face gets one of a few tones by the way it looks, so the folds
stay visible in a game that has no light at all. Tall flowers look at the camera (-Y), the
`flower-*` ones look up and are meant to be scattered over a lawn. Everything grows from z = 0.
"""
from carpentry import *  # noqa: F403
from carpentry import _rings
from kit import loft

GRASS, GRASS_DEEP, LEAF, CLOVER = '#74b43c', '#5f9f36', '#66a83e', '#5cab4c'
WHITE, YELLOW, GOLD, ORANGE, PINK = '#fbfaf5', '#f9cc3c', '#f6b92e', '#ef9526', '#f7a9b6'
TURF, EARTH = '#a2cf5f', '#96643f'
LIGHT = Vector((-0.45, -0.55, 0.7)).normalized()


def facets(parts, tones=(0.8, 0.9, 1.0, 1.08)):
    """Paints every face lighter or darker by its direction."""
    for p in parts:
        volume = 0
        normals = []
        for f in p.faces:
            v = [Vector(p.verts[i]) for i in f]
            n = sum(((v[i] - v[0]).cross(v[i + 1] - v[0]) for i in range(1, len(v) - 1)), Vector())
            volume += n.dot(v[0])
            normals.append(n.normalized() if n.length else Vector((0, 0, 1)))
        for i, n in enumerate(normals):
            k = tones[min(len(tones) - 1, int((n.dot(LIGHT) * (1 if volume > 0 else -1) + 1) / 2 * len(tones)))]
            rgb = [min(255, round(int(p.colors[i][c:c + 2], 16) * k)) for c in (1, 3, 5)]
            p.colors[i] = '#%02x%02x%02x' % tuple(rgb)
    return parts


def folded(path, widths, side, color, fold=0.35, back=0.2, outline=0.8):
    """A leaf, blade or petal with a fold along its middle. `path` is its middle line, `widths` half
    its width at every point, `side` where its edges are."""
    pts = [Vector(p) for p in path]
    rings = []
    for i, (p, w) in enumerate(zip(pts, widths)):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        u = Vector(side)
        u = (u - t * u.dot(t)).normalized()
        n = u.cross(t)
        rings.append([tuple(q) for q in (p - u * w, p + n * w * fold, p + u * w, p - n * w * back)])
    a, b = (sum((Vector(q) for q in rings[i]), Vector()) / 4 for i in (0, -1))
    return Part(*_rings(rings, tuple(a), tuple(b)), color, outline=outline)


def blade(x, y, way, high, reach, w, droop=0.0, twist=0.0, color=GRASS, tip=0.16, n=6):
    """A blade of grass that leans towards `way` (degrees, 0 is +X); droop bends its tip down."""
    a, k = math.radians(way), math.radians(twist)
    out, across = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
    path, widths = [], []
    for i in range(n):
        t = i / (n - 1)
        path.append(Vector((x, y, 0)) + out * reach * t ** 1.7 + Vector((0, 0, high * (t - droop * t ** 3) / (1 - droop))))
        widths.append(w * (np.interp(t, (0, 0.35, 0.7, 1), (0.85, 1, 0.72, tip))))
    side = across * math.cos(k) + Vector((out.x, out.y, 0)) * math.sin(k)
    return folded(path, widths, side, color, fold=0.5, back=0.3)


def stem(points, r=0.013, color=LEAF):
    return tube([(*p, r * (1.15 - 0.3 * i / (len(points) - 1))) for i, p in enumerate(points)], color, seg=8, steps=4, outline=0.8)


def petals(n, length, w, color, up=0.15, curl=0.0, start=0.0, inner=0.02, shape=(0.45, 0.85, 1.0, 0.62), fold=0.22):
    """A ring of petals around the origin, looking up. `up` lifts them, `curl` bends the ends up."""
    out = []
    for i in range(n):
        a = 2 * math.pi * i / n + start
        d, side = Vector((math.cos(a), math.sin(a), 0)), (-math.sin(a), math.cos(a), 0)
        k = len(shape)
        path = [d * (inner + length * t) + Vector((0, 0, length * (up * t + curl * t * t))) for t in (j / (k - 1) for j in range(k))]
        out.append(folded(path, [w * s for s in shape], side, color, fold=-fold, back=-fold - 0.28, outline=0.6))
    return out


def heart(r, high, color, z=0.0):
    """The button in the middle of a flower."""
    return loft([(z - high * 0.6, 0, 0, r * 0.9, r * 0.9), (z, 0, 0, r, r), (z + high * 0.6, 0, 0, r * 0.82, r * 0.82), (z + high, 0, 0, r * 0.4, r * 0.4)], color, seg=12, outline=0.6)


def head(parts, x, y, z, tilt, turn=0.0):
    """Puts a flower on its stem: tilt 0 looks up, 90 to the front."""
    for p in parts:
        p.turn(math.radians(tilt)).turn(0, 0, math.radians(turn)).move(x, y, z)
    return parts


def leaf(a, b, w, color=LEAF, sag=0.02, side=None):
    """A pointed leaf from a to b."""
    a, b = Vector(a), Vector(b)
    d = b - a
    side = side or d.cross(Vector((0, 0, 1))).normalized() * 0.6 + Vector((0, -0.75, 0.55))
    path = [a + d * t + Vector((0, 0, sag * math.sin(math.pi * t))) for t in (0, 0.22, 0.5, 0.78, 1)]
    return folded(path, [w * s for s in (0.18, 0.75, 1, 0.68, 0.04)], side, color, fold=-0.25, back=-0.45)


# ---- grass -------------------------------------------------------------------------------------

def grass_small():
    return {'Blades': facets([
        blade(-0.01, 0.015, 172, 0.31, 0.1, 0.036, 0.0, 70),
        blade(-0.045, -0.015, 190, 0.17, 0.095, 0.03, 0.2, 60),
        blade(0.045, -0.005, 8, 0.24, 0.12, 0.027, 0.12, 65)])}


def grass_large():
    return {'Blades': facets([
        blade(0.03, 0.03, 20, 0.45, 0.11, 0.046, 0.0, 70),
        blade(-0.035, 0.045, 160, 0.38, 0.09, 0.037, 0.0, 65, GRASS_DEEP),
        blade(-0.075, 0.01, 176, 0.33, 0.17, 0.035, 0.12, 60),
        blade(0.08, 0.02, 6, 0.32, 0.14, 0.034, 0.08, 60),
        blade(-0.1, -0.02, 190, 0.19, 0.12, 0.028, 0.2, 60),
        blade(0.115, -0.015, -8, 0.19, 0.12, 0.028, 0.2, 60),
        blade(-0.03, -0.055, 235, 0.21, 0.13, 0.04, 0.28, 25),
        blade(0.05, -0.065, -55, 0.15, 0.1, 0.036, 0.28, 25),
        blade(0.0, 0.075, 95, 0.27, 0.13, 0.036, 0.15, 25, GRASS_DEEP)])}


def tuft_blades(x=0.0, y=0.0, size=1.0, n=6, seed=0.0):
    """Pointed blades in a star, one upright in the middle."""
    out = [blade(x, y, 40 + 50 * seed, 0.4 * size, 0.03 * size, 0.042 * size, 0, 20, tip=0.03)]
    for i in range(n):
        a = 360 * i / n + 57 * seed + 12 * math.sin(5 * i + seed)
        far = size * (0.2 + 0.04 * math.sin(3 * i + 2 * seed))
        out.append(blade(x + 0.035 * size * math.cos(math.radians(a)), y + 0.035 * size * math.sin(math.radians(a)), a, size * (0.25 + 0.05 * math.sin(7 * i + seed)), far, 0.036 * size, 0.08, 0, (GRASS, GRASS_DEEP)[i % 2], tip=0.03, n=5))
    return out


# ---- tall flowers --------------------------------------------------------------------------------

def daisy():
    top = (0.02, -0.015, 0.36)
    low = [blade(0.028 * math.cos(math.radians(a)), 0.02 * math.sin(math.radians(a)), a, h, r, 0.014, 0.12, 40, n=4) for a, h, r in ((185, 0.06, 0.07), (150, 0.08, 0.05), (235, 0.045, 0.045), (-5, 0.055, 0.07), (35, 0.085, 0.05), (-60, 0.045, 0.045))]
    flower = petals(11, 0.115, 0.027, '#eceae6', 0.02, 0.0, 0.28, 0.025) + [p.move(0, 0, 0.016) for p in petals(11, 0.108, 0.027, WHITE, 0.06, 0.05, 0, 0.025)]
    return {
        'Stem': facets([stem([(0, 0, 0), (0.0, 0, 0.12), (0.022, 0, 0.24), top], 0.017)]),
        'Leaves': facets([leaf((0.005, -0.005, 0.155), (-0.12, -0.03, 0.25), 0.036), leaf((0.012, -0.005, 0.16), (0.155, -0.03, 0.245), 0.036)] + low),
        'Petals': facets(head(flower, 0.02, -0.03, 0.375, 74, -6), (0.86, 0.93, 0.98, 1.0)),
        'Heart': facets(head([heart(0.042, 0.03, GOLD, 0.022)], 0.02, -0.03, 0.375, 74, -6))}


def buttercup(size=1.0, color=GOLD, button=ORANGE):
    """A yellow cup looking up."""
    parts = petals(5, 0.075 * size, 0.043 * size, color, 0.35, 0.45, 0.3, 0.012 * size, shape=(0.4, 0.92, 1.05, 0.62), fold=0.25)
    return parts, [heart(0.024 * size, 0.026 * size, button, 0.014 * size)], [p.move(0, 0, -0.012 * size) for p in petals(5, 0.035 * size, 0.013 * size, LEAF, 0.15, 0.2, 0.9, 0.0, shape=(0.8, 1.0, 0.1))]


def lobed(a, b, w):
    """A leaf with fingers: one long middle one and two pairs beside it."""
    a, b = Vector(a), Vector(b)
    d = b - a
    up = Vector((0, 0.45, 1)).normalized()
    across = (up - d * up.dot(d) / d.length_squared).normalized()
    out = [leaf(a, b, w * 0.8, sag=0.0, side=across)]
    for t, far in ((0.35, 0.95), (0.62, 0.8)):
        for k in (1, -1):
            root = a + d * t
            tip = root + d * 0.3 * far + across * k * w * 1.9 * far
            out.append(folded([root, root.lerp(tip, 0.45), root.lerp(tip, 0.85), tip], [w * s for s in (0.3, 0.5, 0.42, 0.12)], (across * 0.4 - d.normalized() * k), LEAF, fold=-0.25, back=-0.55, outline=0.6))
    return out


def buttercups():
    stems, leaves, cups, hearts = [], [], [], []
    for foot, bow, top, tilt, turn, size in (((-0.005, 0.01), (-0.01, 0.2), (0.015, 0.33), 42, 8, 1.1), ((-0.035, -0.01), (-0.045, 0.12), (-0.105, 0.235), 55, -28, 1.0), ((0.03, -0.012), (0.045, 0.1), (0.1, 0.205), 50, 26, 0.95)):
        stems.append(stem([(foot[0], foot[1], 0), (bow[0], foot[1], bow[1]), (top[0], foot[1] - 0.01, top[1])], 0.012))
        for group, parts in zip((cups, hearts, stems), buttercup(size)):
            group += head(parts, top[0], foot[1] - 0.015, top[1] + 0.012, tilt, turn)
    leaves += lobed((-0.045, -0.01, 0.1), (-0.155, -0.04, 0.155), 0.028) + lobed((0.045, -0.012, 0.075), (0.16, -0.04, 0.115), 0.028)
    leaves += lobed((-0.005, 0.01, 0.15), (0.05, 0.045, 0.215), 0.022) + lobed((-0.01, 0.01, 0.19), (-0.045, 0.03, 0.26), 0.016)
    return {'Stems': facets(stems), 'Leaves': facets(leaves), 'Petals': facets(cups, (0.86, 0.94, 1.0, 1.06)), 'Hearts': facets(hearts)}


def clover(x, y, z, size, tilt, turn, foot):
    four, long, w = [], 0.045 * size, 0.0245 * size
    half = [(0, 0), (0.55 * w, 0.36 * long), (0.98 * w, 0.68 * long), (0.9 * w, 0.92 * long), (0.5 * w, 1.0 * long), (0, 0.8 * long)]
    for i in range(4):  # four hearts, each with a fold in the middle
        for k in (1, -1):
            pts = [(k * px, pz) for px, pz in half][::k]
            four.append(prism(pts, -0.1 * w, 0.1 * w, CLOVER, bevel=0.05 * w, outline=0.5).turn(rz=0.3 * k).turn(rx=-math.pi / 2 + 0.12).turn(rz=math.pi / 4 + math.pi / 2 * i))
    return [stem([(*foot, 0), ((foot[0] * 2 + x) / 3, foot[1], z * 0.6), (x, y, z)], 0.0055, CLOVER)] + head(four, x, y - 0.004, z, tilt, turn)


def clover_flower():
    top = (-0.045, -0.01, 0.17)
    flower = petals(5, 0.062, 0.031, PINK, 0.1, 0.1, math.pi / 2, 0.012, shape=(0.4, 0.88, 1.05, 0.66))
    return {
        'Stem': facets([stem([(-0.03, 0, 0), (-0.032, 0, 0.09), top], 0.009)]),
        'Leaves': facets([leaf((-0.032, -0.004, 0.045), (-0.1, -0.02, 0.078), 0.017), leaf((-0.032, -0.004, 0.055), (0.015, -0.015, 0.098), 0.014)]),
        'Petals': facets(head(flower, -0.045, -0.02, 0.18, 70, -6), (0.88, 0.95, 1.0, 1.04)),
        'Heart': facets(head([heart(0.019, 0.014, YELLOW, 0.008)], -0.045, -0.02, 0.18, 70, -6)),
        'Clover': facets(clover(0.032, -0.03, 0.055, 0.95, 55, 10, (0.034, -0.02)) + clover(0.085, 0.0, 0.112, 1.25, 58, -12, (0.064, 0.0)))}


# ---- flowers that look up, for a lawn ------------------------------------------------------------

def low_flower(kind, x=0.0, y=0.0, size=1.0, turn=0.0):
    """{piece: parts} of one flower on a short stem."""
    high = {'white': 0.17, 'yellow': 0.14, 'pink': 0.16}[kind]
    if kind == 'white':
        cup, button = petals(8, 0.105, 0.036, WHITE, 0.05, 0.05, 0.2, 0.028, shape=(0.5, 0.85, 1, 0.68)), [heart(0.046, 0.032, YELLOW, 0.012)]
    elif kind == 'yellow':
        cup, button, _ = buttercup(1.25, '#fcd84a', '#f0b429')
    else:
        cup, button = petals(5, 0.115, 0.054, PINK, 0.1, 0.02, 0.3, 0.02, shape=(0.35, 0.85, 1.05, 0.7)), [heart(0.034, 0.026, YELLOW, 0.012)]
    leaves = [leaf((0, 0, 0.02), (0.15 * math.cos(a), 0.15 * math.sin(a), 0.075), 0.034, '#4f9f58', 0.03, side=(-math.sin(a), math.cos(a), 0)) for a in (0.15, 1.6, 3.0)]
    out = {'Stems': [stem([(0, 0, 0), (0.004, 0, high * 0.5), (0, 0, high)], 0.011, '#4f9f58')], 'Leaves': leaves, 'Petals': head(cup, 0, 0, high, 10), 'Hearts': head(button, 0, 0, high, 10)}
    for parts in out.values():
        for p in parts:
            p.verts = p.verts * size
            p.turn(0, 0, math.radians(turn)).move(x, y, 0)
        facets(parts, (0.84, 0.92, 0.98, 1.0) if parts is out['Petals'] else (0.8, 0.9, 1.0, 1.08))
    return out


# ---- a square of lawn ------------------------------------------------------------------------------

def edge(half, z, cut=0.2, n=14, wave=None):
    """Points around a square with cut corners."""
    c = half - cut
    corners = [(half, -c), (half, c), (half - cut * 0.3, half - cut * 0.3), (c, half), (-c, half), (-half + cut * 0.3, half - cut * 0.3), (-half, c), (-half, -c), (-half + cut * 0.3, -half + cut * 0.3), (-c, -half), (c, -half), (half - cut * 0.3, -half + cut * 0.3)]
    out = []
    for i, (a, b) in enumerate(zip(corners, corners[1:] + corners[:1])):
        for k in range(n if i % 3 == 0 else 1):
            t = k / n
            x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            out.append((x, y, z + (wave(x, y) if wave else 0)))
    return out


def lawn():
    """3 m wide; its grass is at z = 0 and the earth lies below."""
    s = 1.5
    lip = lambda x, y: 0.022 * math.sin(3.1 * x + 2.3 * y + 0.6) + 0.014 * math.sin(6.7 * x - 5.2 * y)
    earth = Part(*_rings([edge(s - 0.05, -0.52), edge(s - 0.01, -0.47), edge(s, -0.3), edge(s, -0.14)], (0, 0, -0.52), (0, 0, -0.14)), EARTH)
    turf = Part(*_rings([edge(s - 0.05, -0.2, wave=lip), edge(s + 0.012, -0.19, wave=lip), edge(s + 0.012, -0.045), edge(s - 0.045, 0.0)], (0, 0, -0.19), (0, 0, 0)), TURF)
    out = {'Earth': facets([earth], (0.9, 0.96, 1.0, 1.06)), 'Turf': facets([turf], (0.8, 0.88, 0.94, 1.0))}
    grass = []
    for x, y, size, n, seed in ((-1.08, 1.08, 1.3, 6, 0.2), (1.08, 1.08, 1.2, 6, 1.4), (-1.08, -1.05, 1.25, 6, 2.1), (1.1, -1.08, 1.1, 6, 3.3), (0.3, 1.05, 0.8, 4, 0.7), (-1.08, 0.24, 0.8, 4, 1.9), (1.12, 0.2, 0.72, 4, 2.6), (-0.18, 0.06, 0.95, 5, 0.4), (0.32, -0.12, 0.7, 4, 3.0)):
        grass += moving(facets(tuft_blades(x, y, size, n, seed)), seed)
    out['Grass'] = grass
    for i, (kind, x, y, size) in enumerate((('yellow', -0.2, 1.18, 1.0), ('white', -0.5, 0.65, 1.2), ('white', 0.78, 0.5, 1.2), ('yellow', 1.05, -0.32, 1.0), ('pink', -0.72, -0.5, 1.1), ('pink', 0.55, -0.72, 1.1), ('yellow', -0.28, -1.0, 1.0))):
        for piece, parts in low_flower(kind, x, y, size * 1.12, (0, -25, 20, 160, 30, -15, 40)[i]).items():
            out.setdefault(piece, []).extend(moving(parts, 1.3 * i))
    return out


# ---- wind ------------------------------------------------------------------------------------------

WINDS = 3


def moving(parts, seed):
    """Lets plants on a lawn lean with one of the winds, the more the higher they are."""
    wind = f'wind{int(seed * 10) % WINDS}'
    for p in parts:
        p.bone = lambda x, y, z: {'root': 1 - fade(z, 0, 0.5), wind: fade(z, 0, 0.5)}
    return parts


def lawn_wind(t):
    wave = lambda i: 2 * math.pi * t - 0.9 * i
    return {f'wind{i}': {'move': (0.06 * math.sin(wave(i)), 0.02 * math.cos(wave(i)), 0)} for i in range(WINDS)}


def sway(t):
    a = 2 * math.pi * t
    return {'crown': {'turn': (0.03 * math.cos(a), 0.085 * math.sin(a) + 0.02 * math.sin(2 * a), 0)}}


def plant(name, title, build, high):
    """A plant that bends in the wind; its foot stays where it is."""
    def soft():
        pieces = build()
        for parts in pieces.values():
            for p in parts:
                p.bone = lambda x, y, z: {'root': 1 - fade(z, 0, high * 0.8), 'crown': fade(z, 0, high * 0.8)}
        return pieces
    return thing('plants', name, title, soft, 0.0055, 1.0, {'crown': ('root', (0, 0, 0.001), (0, 0, high * 0.6))}, [('sway', 90, sway)])


MODELS = {
    'grass-small': plant('grass-small', 'Three blades of grass', grass_small, 0.31),
    'grass-large': plant('grass-large', 'Tall grass', grass_large, 0.45),
    'grass-tuft': plant('grass-tuft', 'Tuft of pointed grass', lambda: {'Blades': facets(tuft_blades(n=6, seed=1.05))}, 0.4),
    'daisy': plant('daisy', 'Daisy', daisy, 0.5),
    'buttercups': plant('buttercups', 'Three buttercups', buttercups, 0.42),
    'clover-flower': plant('clover-flower', 'Pink flower with four-leaf clovers', clover_flower, 0.25),
    'flower-white': plant('flower-white', 'Low white flower', lambda: low_flower('white'), 0.2),
    'flower-yellow': plant('flower-yellow', 'Low yellow flower', lambda: low_flower('yellow'), 0.2),
    'flower-pink': plant('flower-pink', 'Low pink flower', lambda: low_flower('pink'), 0.2),
    'lawn': thing('plants', 'lawn', 'Square of lawn with grass and flowers', lawn, 0.009, 1.0, {f'wind{i}': ('root', (0, 0, 0), (0, 0, 0.3)) for i in range(WINDS)}, [('sway', 90, lawn_wind)]),
}
