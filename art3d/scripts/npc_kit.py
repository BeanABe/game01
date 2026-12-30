# Author: Vu Le Minh
"""What the people of the town (npcs_ver02.py) share: faces with wrinkles, printed kimonos, jackets, wooden sandals.
Everything is cut on Bean's measures, like soft_people.py, and faces -Y."""
import math
import sys

import numpy as np

import people
import soft_people
from melt import noise, warmer
from parents_ver02 import ARMPIT, bag, creased, long_sleeve, swinging, two_sides
from soft import Form, Skin, bump, curve, cut, egg, fade, flat_line, flat_shape, ink, join, keep, length, loft, mirrored, rope, sculpt, sheet, skin_of, spin, swell, wash
from parents_ver02 import bare_neck
from soft_people import *  # noqa: F403
from soft_people import ARM_ELBOW, ARM_WRIST, EYE_X, EYE_Z, Shoe

ax = lambda p: np.abs(p[:, 0])
sharp = lambda d, w=0.0011: fade(-d, -w, w)  # 1 inside of a line, 0 outside


def tones(skin=None, hair=None):
    """Another colour of skin (light, red, deep, blush) or hair (middle, light, dark) for everything that is made from now on."""
    new = {}
    if skin:
        new.update(zip(('SKIN', 'SKIN_RED', 'SKIN_DEEP', 'BLUSH'), skin))
    if hair:
        new.update(zip(('HAIR', 'HAIR_LIGHT', 'HAIR_DARK'), hair))
    for mod in list(sys.modules.values()):
        if hasattr(mod, 'SKIN_DEEP') and hasattr(mod, 'on_head'):
            for k, v in new.items():
                setattr(mod, k, v)


def grainy(c, k):
    """A colour made lighter or deeper by a share, the same for dark and pale ones."""
    return np.clip(c * (1 + 1.25 * np.asarray(k))[:, None], 0, 1)


def felt(paint, much=0.16, size=0.011):
    """Cloth is never of one tone."""
    base = paint if callable(paint) else wash(paint)
    return lambda p, n: grainy(base(p, n), much * (noise(p / size, 5) - 0.5) + much * (noise(p / (size * 4.5), 6) - 0.5))


# ---- faces ---------------------------------------------------------------------------------------------------------------

def drawn(points, width, color, bone='head', lift=0.0015, look='skin', blunt=0.55, steps=8):
    """A line on the face along (x, z) points, thin at both ends."""
    line = curve([(*q, 0) for q in points], steps)[:, :2]
    way = np.gradient(line, axis=0)
    way /= np.maximum(np.linalg.norm(way, axis=1), 1e-9)[:, None]
    t = np.linspace(0, 1, len(line))

    def at(u, v):
        x, z, dx, dz = (np.interp(u, t, a) for a in (*line.T, *way.T))
        w = (v - 0.5) * width * (np.sin(np.clip(u, 0, 1) * math.pi) ** blunt + 0.04)
        x, z = x - dz * w, z + dx * w
        return np.stack([x, soft_people.face_y(x, z) - lift, z], 1)
    return sheet(at, max(12, len(line)), 3, color, bone, look)


def lines(*groups, width=0.0034, color=None, lift=0.0014):
    """Wrinkles, the same ones on both sides."""
    color = color or soft_people.SKIN_DEEP
    return [drawn([(x * k, z) for x, z in g], width, color, lift=lift) for g in groups for k in (1, -1)]


def face(nose=(0.0135, 0.0125, 0.0105), red=0.4, blush=0.6, extra=(), wings=False, sag=0.0, ear=1.0):
    """A head like soft_people.head, with the nose one wants and more paint."""
    form, fy = soft_people.FACE, soft_people.face_y
    y0 = float(fy(0, 0.838)[0])
    tip = egg((0, y0 - 0.32 * nose[1], 0.838), nose)
    parts = [tip]
    if nose[0] > 0.0145:
        r = 0.55 * nose[0]
        parts.append(rope([(0, y0 - 0.001, 0.846, r), (0, float(fy(0, 0.866)[0]) + 0.002, 0.868, r * 0.72), (0, float(fy(0, 0.89)[0]) + 0.006, 0.892, r * 0.45)]))
    if wings:
        parts.append(mirrored(egg((nose[0] * 0.82, y0 - 0.001, 0.832), (nose[0] * 0.5, nose[1] * 0.62, nose[2] * 0.55))))
    if sag:  # cheeks that hang a little
        parts.append(mirrored(egg((0.088, -0.085, 0.785), (0.05, 0.046, 0.034 + sag))))
    nose_ = join(0.011, *parts)
    turn, spot = spin(0, 0.14, -0.5), np.array((0.176, 0.01, 0.855))
    local = lambda x, y, z: tuple(spot + turn @ np.array((x, y, z)) * ear)
    shell = egg(spot, np.array((0.0175, 0.039, 0.052)) * ear, 2.1, rot=turn)
    bowl = egg(local(0.017, 0.0, 0.002), np.array((0.013, 0.023, 0.035)) * ear, rot=turn)
    ridge = rope([(*local(0.006, 0.006, 0.022), 0.0035), (*local(0.008, -0.009, 0.012), 0.005), (*local(0.008, -0.004, -0.006), 0.0045), (*local(0.007, -0.013, -0.018), 0.003)])
    whole = join(0.012, form, nose_, mirrored(join(0.005, cut(0.012, shell, bowl), ridge)))
    near = lambda x, z, rx, rz: (lambda p: np.exp(-(((ax(p) - x) / rx) ** 2 + ((p[:, 2] - z) / rz) ** 2)) * fade(-p[:, 1], 0.0, 0.05))
    skin, warm, blush_ = soft_people.SKIN, soft_people.SKIN_RED, soft_people.BLUSH
    paint = wash(skin, (lambda p: blush * near(0.1, 0.806, 0.036, 0.026)(p), blush_), (lambda p: red * fade(-tip(p), -0.007, 0.004), warm), (lambda p: 0.75 * fade(-bowl(p), -0.008, 0.006), warm),
                 (lambda p: 0.3 * fade(ax(p), 0.175, 0.2), warm), *extra)
    return [sculpt(whole, 0.0034, felt(paint, 0.07, 0.007), 'head', look='skin', folds=0.8)]


def happy_eyes(wide=0.027, high=0.0135, thick=0.0064, z=0.866):
    """Eyes closed by a smile."""
    return both(drawn([(EYE_X - wide, z - 0.004), (EYE_X - 0.6 * wide, z + 0.72 * high), (EYE_X, z + high), (EYE_X + 0.6 * wide, z + 0.72 * high), (EYE_X + wide, z - 0.004)], thick, '#33211d', 'eyes', 0.0032, 'eye', 0.42))


def dot_eyes(w=0.0165, h=0.0265, x=None, lash=0):
    """Dark ovals with a light in them."""
    out = []
    for k in (1, -1):
        cx = (x or EYE_X) * k
        up = lambda p: (p[:, 2] - EYE_Z) / h
        out += [disc((cx, EYE_Z), (w, h), wash('#2b1b18', (lambda p: 0.55 * fade(-up(p), 0.1, 0.9), '#6d4630')), 'eyes', 0.0022, 2.1), disc((cx - 0.3 * w, EYE_Z + 0.42 * h), (0.3 * w, 0.24 * h), '#ffffff', 'eyes', 0.0034, seg=20, rings=3)]
        for i in range(lash):
            a, r = 0.5 + 0.45 * i, 0.012 - 0.002 * i
            q = (cx + k * w * math.cos(a) * 0.95, EYE_Z + h * math.sin(a) * 0.95)
            out.append(drawn([q, (q[0] + k * r * 0.6, q[1] + r * 0.25), (q[0] + k * r, q[1] + r * 0.75)], 0.0036, '#2b1b18', 'eyes', 0.0032, 'eye', steps=4))
    return out


def tired_eyes(white=(0.0255, 0.0185), iris=(0.0125, 0.0155), lid=0.25, slant=0.0, under=True):
    """Grown-up eyes with a heavy upper lid; `lid` is how much of the white it hides, `slant` lets it drop towards the nose."""
    (w, h), (iw, ih), out = white, iris, []
    fy, skin, deep = soft_people.face_y, soft_people.SKIN, soft_people.SKIN_DEEP
    for k in (1, -1):
        cx = EYE_X * k
        edge = lambda x: EYE_Z + h * (1 - 2 * lid) + slant * x * k / w * h  # x from the middle of the eye
        out.append(disc((cx, EYE_Z), (w, h), wash('#fffaf4', (lambda p: 0.6 * fade((p[:, 2] - EYE_Z) / h, -0.4, 0.7), '#cbbfcb')), 'eyes', 0.0014, 2.3))
        iz = EYE_Z - 0.1 * h
        out.append(disc((cx, iz), (iw, ih), wash('#2f1d19', (lambda p: 0.6 * fade(EYE_Z - p[:, 2], 0.0, ih), '#74492f')), 'eyes', 0.0024, seg=36))
        out.append(disc((cx - 0.3 * iw, float(edge(0)) - 0.4 * ih), (0.24 * iw, 0.2 * ih), '#ffffff', 'eyes', 0.0032, seg=16, rings=3))
        out.append(between(edge, lambda x: np.maximum(edge(x), EYE_Z + 1.12 * h * np.sqrt(np.maximum(0, 1 - (x / (w * 1.12)) ** 2))), w * 1.09, wash(skin, (lambda p: 0.25 + 0 * p[:, 0], deep)), 'eyes', 0.0038, cx, look='skin'))
        out.append(drawn([(cx + x, float(edge(x)) - 0.1 * h * (x / w) ** 2) for x in np.linspace(-1.08 * w, 1.08 * w, 7)], 0.0056, '#2a1a18', 'eyes', 0.005, 'eye', 0.4))
        out.append(drawn([(cx + x, EYE_Z + h * 1.32 - 0.35 * h * (x / w) ** 2 + slant * x * k / w * h) for x in np.linspace(-0.95 * w, 0.95 * w, 6)], 0.003, deep, 'head', 0.0014))
        if under:
            out.append(drawn([(cx + x, EYE_Z - h * 1.25 + 0.4 * h * (x / w) ** 2) for x in np.linspace(-0.9 * w, 0.9 * w, 6)], 0.0032, deep, 'head', 0.0012))
    return out


def brow(points, thick, color, light=None):
    """Thick eyebrows along (x, z) points on the left."""
    fy = soft_people.face_y
    n = len(points)
    r = [thick * (0.62 + 0.38 * math.sin(math.pi * (i + 0.5) / n)) * (0.55 if i == n - 1 else 1) for i in range(n)]
    form = rope([(x, float(fy(x, z)[0]) - 0.0015, z, q) for (x, z), q in zip(points, r)], flat=0.62, side=(0.2, 0, 1))
    form = swell(form, lambda p: 0.0007 * np.sin((p[:, 0] * 0.8 + p[:, 2] * 1.4) * 700))
    return both(sculpt(form, 0.0019, wash(color, (lambda p: 0.4 * fade(noise(p / np.array((0.012, 0.01, 0.003)), 3), 0.5, 0.8), light or color)), 'head', 0.25, 'hair', folds=0.3))


# ---- cloth with prints --------------------------------------------------------------------------------------------------------

def places(p):
    """Every point of a kimono as (u, v) on one of three pieces of cloth: 0 around the body, from the middle of the front to the left, 2 left and 3 right sleeve."""
    s, on = arm_way(p), in_sleeve(p, 0.16) > 0.5
    on &= s > 0.02
    r = round_arm(p)
    round_ = np.arctan2(p[:, 0] / 0.166, -p[:, 1] / 0.136) * 0.166
    u = np.where(on, r * 0.062, round_)
    v = np.where(on, s, p[:, 2])
    return u, v, np.where(on, np.where(p[:, 0] > 0, 2, 3), 0)


def prints(stamps, only=None):
    """Layers for wash(): `stamps` are (place, u, v, size, turn, picture) and a picture is a list of (distance, colour)."""
    out = []
    for place, u, v, size, turn, picture in stamps:
        c, s = math.cos(turn), math.sin(turn)
        flip = -1 if only and place == 1 else 1
        if place == 1 and not only:  # the back: seen from behind, and the cloth goes on around the body
            place, u = 0, math.pi * 0.166 - u
        for shape, color in picture:
            def share(p, shape=shape, u=u, v=v, size=size, c=c, s=s, place=place, flip=flip):
                a, b, k = only(p) if only else places(p)
                x, y = (a - u) * flip, b - v
                if not only and place == 0:
                    x = (x + math.pi * 0.166) % (2 * math.pi * 0.166) - math.pi * 0.166
                near = (k == place) & (np.abs(x) < 2.6 * size) & (np.abs(y) < 2.6 * size)
                res = np.zeros(len(p))
                if near.any():
                    x, y = x[near] / size, y[near] / size
                    res[near] = sharp(shape(x * c + y * s, y * c - x * s) * size)
                return res
            out.append((share, color))
    return out


_petals = lambda n, far, r, spin_=0.0: (lambda x, y: np.min([np.hypot(x - far * math.sin(2 * math.pi * i / n + spin_), y - far * math.cos(2 * math.pi * i / n + spin_)) for i in range(n)], 0) - r)
_dot = lambda r, cx=0.0, cy=0.0: (lambda x, y: np.hypot(x - cx, y - cy) - r)


def _stroke(points, wide):
    pts = curve([(*q, 0) for q in points], 4)[:, :2]

    def fn(x, y):
        best = np.full(len(x), 9.0)
        for a, b in zip(pts[:-1], pts[1:]):
            d = b - a
            t = np.clip(((x - a[0]) * d[0] + (y - a[1]) * d[1]) / max(d @ d, 1e-9), 0, 1)
            best = np.minimum(best, np.hypot(x - a[0] - t * d[0], y - a[1] - t * d[1]))
        return best - wide
    return fn


def _leaf(cx, cy, long, wide, turn):
    c, s = math.cos(turn), math.sin(turn)
    return lambda x, y: (np.sqrt((((x - cx) * c + (y - cy) * s) / long) ** 2 + (((y - cy) * c - (x - cx) * s) / wide) ** 2) - 1) * min(long, wide)


def plum(petal='#f2dcc0', heart='#c98a5a'):
    return [(_petals(5, 0.56, 0.4), petal), (_dot(0.27), heart)]


def sprig(petal='#f2dcc0', heart='#c98a5a', stem='#a8966a', big=True):
    """A twig with leaves and one or two blossoms."""
    out = [(_stroke([(0.1, -2.1), (0.0, -1.0), (0.0, 0.0)], 0.1), stem), (_leaf(-0.85, -1.3, 0.55, 0.27, -0.5), stem), (_leaf(0.75, -1.35, 0.5, 0.25, 0.55), stem)]
    if big:
        off = lambda f, dx, dy, k: (lambda x, y: f((x - dx) / k, (y - dy) / k) * k)
        out += [(_stroke([(0.05, -1.6), (1.0, -0.8), (1.45, 0.4)], 0.09), stem), (_leaf(1.75, -0.6, 0.5, 0.25, 0.4), stem)]
        out += [(off(f, 1.5, 1.15, 0.72), c) for f, c in plum(petal, heart)]
    return out + plum(petal, heart)


def morning_glory():
    rim = lambda x, y: np.hypot(x, y) - 0.93 - 0.07 * np.cos(5 * np.arctan2(x, y))
    rays = lambda x, y: np.hypot(x, y) * (1 + 1.5 * np.abs(np.sin(2.5 * np.arctan2(x, y))) ** 0.8) - 0.6
    return [(_stroke([(0.2, -0.6), (0.35, -1.5)], 0.09), '#5f7d4a'), (_leaf(-0.45, -1.35, 0.52, 0.32, 0.6), '#4f7a4e'), (_leaf(0.95, -1.3, 0.55, 0.33, -0.6), '#5f8a52'), (rim, '#fbeee4'), (rays, '#ee8d8a'), (_dot(0.17), '#f7d98a')]


def leaves_only():
    return [(_leaf(-0.5, 0.0, 0.62, 0.36, 0.7), '#4f7a4e'), (_leaf(0.5, 0.15, 0.62, 0.36, -0.7), '#5f8a52'), (_leaf(0.0, -0.75, 0.5, 0.3, 1.57), '#4f7a4e')]


def wave_fan(base, light='#8fb4c8', pale='#a9c8d6'):
    """One scale of the old wave pattern: three rings over a hill of the base colour."""
    top = lambda r: (lambda x, y: np.maximum(np.hypot(x, y) - r, -y - 0.02))
    return [(top(1.0), pale), (top(0.84), base), (top(0.7), light), (top(0.54), base), (top(0.4), pale), (top(0.25), base), (top(0.13), light)]


# ---- seams -------------------------------------------------------------------------------------------------------------------------

def hit(form, start, way, far=0.5):
    """Where rays that come from outside first meet a shape; `start` is a point inside, `way` the direction outwards."""
    start, way = np.atleast_2d(np.asarray(start, float)), np.atleast_2d(np.asarray(way, float))
    start, way = np.broadcast_arrays(start, way)
    way = way / np.linalg.norm(way, axis=1)[:, None]
    t = np.full(len(start), float(far))
    for _ in range(90):
        t = t - np.clip(form(start + way * t[:, None]), -0.02, 0.04) * 0.75
    return start + way * t[:, None]


def met(form, pts):
    """Points of a path that really lie on the shape; rays that passed it by become gaps."""
    pts = np.array(pts)
    pts[np.abs(form(pts)) > 0.004] = np.nan
    return pts


def stitches(path, bone, color='#e2cda6', every=0.0205, long=0.0062, r=0.0017, closed=False, out=None):
    """Threads along a path that lies on cloth: little seeds, one after the other. `out` is the middle they look away from."""
    line = np.asarray(path, float)
    if closed:
        line = np.vstack([line, line[:1]])
    good = np.isfinite(line).all(1)
    who, line = np.nonzero(good)[0], line[good]
    far = np.linalg.norm(np.diff(line, axis=0), axis=1)
    hole = (np.diff(who) > 1) | (far > max(0.03, 5 * float(np.median(far))) if len(far) > 3 else np.zeros(len(far), bool))
    step = np.concatenate([[0], np.cumsum(far)])
    n = max(1, int(step[-1] / every))
    at = (np.arange(n) + 0.5) / n * step[-1]
    for i in np.nonzero(hole)[0]:
        at = at[(at < step[i] - long) | (at > step[i + 1] + long)]
    where = lambda s: np.stack([np.interp(s, step, line[:, i]) for i in range(3)], 1)
    a, b = where(at - long), where(at + long)
    ring, rows = 6, ((-1.0, 0.05), (-0.8, 0.75), (0.0, 1.0), (0.8, 0.75), (1.0, 0.05))
    pts, normal, faces = [], [], []
    for p, q in zip(a, b):
        d = (q - p) / 2
        t = d / max(np.linalg.norm(d), 1e-9)
        u = np.cross(t, (0.31, 0.17, 0.93) if abs(t[2]) < 0.9 else (1.0, 0, 0))
        u /= np.linalg.norm(u)
        v, base = np.cross(t, u), len(pts)
        for s, w in rows:
            for i in range(ring):
                g = 2 * math.pi * i / ring
                e = u * math.cos(g) + v * math.sin(g)
                pts.append((p + q) / 2 + d * s + e * r * w)
                normal.append(e + t * s * 0.8)
        for k in range(len(rows) - 1):
            for i in range(ring):
                j = (i + 1) % ring
                o = base + k * ring
                faces += [(o + i, o + j, o + ring + j), (o + i, o + ring + j, o + ring + i)]
    pts, normal, faces = np.array(pts), np.array(normal), np.array(faces)
    normal /= length(normal)[:, None]
    x, y, z = (pts[faces[:, i]] for i in range(3))
    turned_ = np.einsum('ij,ij->i', np.cross(y - x, z - x), normal[faces[:, 0]]) < 0
    faces[turned_] = faces[turned_][:, ::-1]
    weights = bone(pts) if callable(bone) else {bone: np.ones(len(pts))}
    return Skin(pts, faces, normal, np.tile(ink(color), (len(pts), 1)), {k: np.broadcast_to(w, (len(pts),)) for k, w in weights.items()}, 0.0, 'cloth', 0.5)


def ring_at(form, z, lift=0.0, n=60, span=(0, 2 * math.pi)):
    """A path around the body at a height; z may depend on the angle (0 in front, positive to the left)."""
    a = np.linspace(*span, n, endpoint=span[1] - span[0] < 6.28)
    zz = z(a) if callable(z) else np.full(n, float(z))
    way = np.stack([np.sin(a), -np.cos(a), 0 * a], 1)
    return met(form, hit(form, np.stack([0 * a, 0 * a, zz], 1), way)) + way * lift


def ring_on_arm(arm, s, lift=0.0, n=40):
    """A path around the left arm, `s` metres from the shoulder."""
    along, up, side = np.array((1, 0, -1)) / math.sqrt(2), np.array((1, 0, 1)) / math.sqrt(2), np.array((0, 1.0, 0))
    a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    way = np.cos(a)[:, None] * up + np.sin(a)[:, None] * side
    mid_ = np.array(SHOULDER) + along * s
    return met(arm, hit(arm, np.tile(mid_, (n, 1)), way, 0.2)) + way * lift


def down(form, line, front=True, lift=0.0, n=40):
    """A path on the front or the back along (x, z) points."""
    q = curve([(*p, 0) for p in line], max(2, n // len(line)))[:, :2]
    way = (0, -1.0 if front else 1.0, 0)
    return met(form, hit(form, np.stack([q[:, 0], 0 * q[:, 0], q[:, 1]], 1), np.tile(way, (len(q), 1)))) + np.array(way) * lift


# ---- clothes ------------------------------------------------------------------------------------------------------------------------

def turndown(form, wing, color, light, behind=0.668, over=None, high=0.0098, stand=(0.0745, 0.069, 0.7125, 0.0112), deep=-0.009, h=0.0024, bone='spine'):
    """A collar like parents_ver02.collar with other points: `wing` is the outline of its left half in front."""
    base = join(0.014, form, over) if over else form
    back = two_sides([(0.0, 0.8), (0.1, 0.8), (0.103, behind + 0.03), (0.095, behind + 0.012), (0.06, behind + 0.003), (0.0, behind)])
    side = flat_shape(wing)
    way = lambda p: np.where(p[:, 1] < 0, side(np.stack([ax(p), p[:, 1], p[:, 2]], 1)), back(p))
    fold = keep(0.004, skin_of(base, deep, high), way, lambda p: 0.52 - p[:, 2])
    fold = swell(fold, lambda p: -0.001 * bump(way(p), -0.006, 0.0014))
    if stand:
        a, b, z, r = stand
        fold = join(0.006, fold, rope([(a * math.sin(t), 0.001 - b * math.cos(t), z - 0.006 * math.cos(t), r) for t in np.linspace(0.6, math.tau - 0.6, 22)], 3))
    return sculpt(fold, h, felt(wash(color, (lambda p: 0.4 * fade(p[:, 2], 0.68, 0.715), light)), 0.1), bone, 0.9, share=0.4)


def kimono(color, deep, light, rows, stamps, end, wide, sash, edge=None, inner='#f3e6cf', thread='#e2cda6', pale=None, tip=0.6, share=0.75, seam=-0.066, obi=(0.43, 0.548), sash_paint=(), sash_grow=0.0125):
    """A kimono from the neck to the hem. `rows` (z, half width, half depth) are below the waist, `end` is where the sleeves end, `wide` how far they open.
    Gives {piece: skins}, the sash as a shape and the bones of the skirt."""
    low = rows[0][0]
    body, arm = bag(rows, 0.006), long_sleeve(end, wide)
    flap = lambda p: -0.0034 * bump(p[:, 0], seam, 0.0034) * fade(-p[:, 1], 0.03, 0.06) * fade(-p[:, 2], -obi[0], -obi[0] + 0.02) + 0.0022 * fade(p[:, 0] - seam, 0.0, 0.004) * fade(-p[:, 1], 0.02, 0.05) * fade(-p[:, 2], -obi[0], -obi[0] + 0.02)
    wave = lambda p: (0.0024 * np.cos(5 * turned_round(p) + 0.6) * fade(-p[:, 2], -0.4, -0.25) + flap(p)) * (1 - in_sleeve(p, 0.13)) + ARMPIT(p) * 0.8 + armhole(p, 0.0016)
    whole = swell(join(0.014, body, mirrored(arm)), wave)
    hollow = keep(0.004, bag(((low - 0.05, *rows[0][1:]), *rows), -0.005), lambda p: p[:, 2] - 0.33)
    inside = keep(0.004, long_sleeve(9, wide, -0.0085), lambda p: end - 0.07 - arm_way(p))
    form = cut(0.003, whole, hollow, mirrored(inside), *neck_hole(tip, 0.06, 0.004))
    bone = swinging(body, arm, share, 0.38, 0.12, 0.45 if low < 0.16 else 0.0)
    mirror = lambda f: (lambda p: f(p * np.where(p[:, :1] < 0, -1, 1) ** np.array((1, 0, 0))))
    lining = pale or deep
    ground = [(lambda p: 0.35 * fade(p[:, 2], 0.55, 0.68), light), *prints(stamps), (lambda p: fade(-hollow(p), -0.0035, -0.0005) * (1 - in_sleeve(p, 0.1)), lining), (lambda p: fade(-mirror(inside)(p), -0.0035, -0.0005) * in_sleeve(p, 0.16), lining)]
    paint = wash(color, *ground)
    lap = lambda line, c, a, b, w=0.0165: sculpt(strip(body, line, w, a, b, 5, 0.003), 0.0024, felt(c, 0.12), 'spine', 0.5)
    around = lambda a, b, z, r, c, start, drop: sculpt(rope([(a * math.sin(t), 0.003 - b * math.cos(t), z - 0.004 * math.cos(t) - drop * float(fade(math.cos(t), 0.25, 0.75)), r * (1 - 0.45 * float(fade(math.cos(t), 0.3, 0.75)))) for t in np.linspace(start, math.tau - start, 24)], 3), 0.0024, felt(c, 0.12), 'spine', 0.6)
    trim = edge or light
    neck_ = [around(0.0785, 0.073, 0.7035, 0.0115, trim, 0.8, 0.02), lap([(-0.0775, 0.71), (-0.054, 0.645), (-0.008, 0.575)], trim, -0.004, 0.0066), lap([(0.0775, 0.71), (0.052, 0.64), (0.0, 0.565), (-0.075, 0.478)], trim, -0.004, 0.0105)]
    if inner:
        neck_ += [lap([(-0.056, 0.715), (-0.04, 0.665), (-0.004, 0.61)], inner, -0.004, 0.004, 0.012), lap([(0.056, 0.715), (0.038, 0.665), (-0.006, 0.596)], inner, -0.004, 0.0056, 0.012), around(0.0665, 0.0615, 0.7105, 0.0095, inner, 0.92, 0.006)]
    belt = keep(0.005, swell(body, sash_grow), lambda p: obi[0] - p[:, 2], lambda p: p[:, 2] - obi[1])
    belt = swell(belt, lambda p: -0.0011 * (bump(p[:, 2], obi[0] + 0.009, 0.0016) + bump(p[:, 2], obi[1] - 0.009, 0.0016)) + 0.0009 * np.cos(4 * turned_round(p) + 1))
    sash_skin = lambda: [sculpt(belt, 0.0032, felt(wash(sash, *sash_paint), 0.2), 'spine', 0.85, borders=(lambda p: wash(sash, *sash_paint)(p, None)) if sash_paint else None)]
    threads = lambda: [stitches(ring_at(swell(body, wave), low + 0.0145, 0.0004), bone, thread, closed=True), *both(stitches(ring_on_arm(arm, end - 0.013, 0.0004, 60), bone, thread, closed=True)),
                       stitches(down(whole, [(seam + 0.011, low + 0.02), (seam + 0.011, obi[0] - 0.006)], lift=0.0004), bone, thread)]
    wear = lambda: [sculpt(form, 0.0031, felt(paint, 0.16), bone, borders=lambda p: paint(p, None)), *neck_]
    return {'Kimono': wear, 'Stitches': threads, 'Sash': sash_skin}, belt, bone, whole


def bare_foot(z=0.0):
    """The left foot with its toes, `z` above the ground: the shape without the toes, and the whole."""
    foot = join(0.03, egg((0.088, -0.07, 0.03), (0.043, 0.058, 0.0285), 2.3), egg((0.088, 0.012, 0.044), (0.036, 0.047, 0.047), 2.2), egg((0.088, -0.034, 0.056), (0.031, 0.044, 0.035)), keep(0.012, rope([(0.0875, 0.006, 0.05, 0.036), (0.0872, 0.007, 0.13, 0.037)], 0), lambda p: p[:, 2] - 0.115))
    toes = [egg((0.088 + x, y, 0.02), (r, r * 1.35, r * 1.05)) for x, y, r in ((-0.0245, -0.122, 0.0162), (-0.0025, -0.1285, 0.0118), (0.0135, -0.1235, 0.0109), (0.027, -0.1145, 0.0101), (0.0385, -0.1035, 0.0092))]
    whole = keep(0.004, join(0.0045, foot, *toes), lambda p: 0.004 - p[:, 2])
    return foot, whole


def sandals_for(strap, sole='#7d5636', geta=False, sock=None, strap_light=None):
    """Sandals held by a strap between the toes: on wooden teeth (geta) or flat, on bare feet or on white socks."""
    s = Shoe(0.1, 0.9, 0.043)
    s.hole = None
    z = 0.0465 if geta else 0.022
    foot, whole = bare_foot()
    split = 0.088 - 0.0125
    if sock:
        whole = swell(join(0.012, foot, *[egg((0.088 + x, y, 0.024), (rx, 0.026, 0.0205), 2.3) for x, y, rx in ((-0.025, -0.107, 0.0175), (0.013, -0.106, 0.026))]), lambda p: 0.0022 - 0.0066 * bump(p[:, 0], split, 0.0034) * fade(-p[:, 1], 0.08, 0.115))
        whole = keep(0.004, whole, lambda p: 0.004 - p[:, 2])
        paint, look = felt(wash(sock, (lambda p: 0.3 * fade(-p[:, 2], -0.04, -0.01), '#c9c0bd')), 0.08), 'cloth'
    else:
        paint, look = felt(wash(soft_people.SKIN, (lambda p: 0.4 * fade(-p[:, 1], 0.1, 0.135), soft_people.SKIN_RED), (lambda p: 0.3 * fade(-p[:, 2], -0.03, -0.01), soft_people.SKIN_RED)), 0.06), 'skin'
    up = np.array((0, 0, z))
    lifted = Form(lambda p: whole(p - up), whole.lo + up, whole.hi + up)
    s.add(lifted, 0.0023, paint, 0.85, look, 0.9)
    top = front_of(lifted, 0.25, 2, -1)
    grain = lambda p: np.abs((5 * noise(np.stack([p[:, 0] / 0.02, p[:, 1] / 0.16, p[:, 2] / 0.012], 1), 3) % 1) - 0.5)
    wood = felt(wash(sole, (lambda p: 0.5 * (1 - fade(grain(p), 0.02, 0.16)), '#4e3120'), (lambda p: 0.25 * fade(p[:, 2], z - 0.004, z), '#a9794e')), 0.18)
    board = lambda p: smax_(np.abs(p[:, 0] - 0.0885) - 0.0535 - 0.006 * fade(-p[:, 1], 0.0, 0.1), np.abs(p[:, 1] + 0.0385) - 0.1075)
    plate = Form(lambda p: smax_(board(p), np.abs(p[:, 2] - z + (0.0095 if geta else 0.0105)) - (0.0095 if geta else 0.0105)), (0.02, -0.16, 0), (0.16, 0.08, z + 0.002))
    if geta:
        s.add(plate, 0.0024, wood, 0.8)
        for y in (-0.098, 0.022):
            s.add(egg((0.0885, y, 0.0155), (0.0485, 0.0165, 0.0165), 7, 7), 0.0024, wood, 0.8)
    else:
        s.add(plate, 0.0024, wood, 0.8, 'rubber')
    for k in (1, -1):
        pts = []
        for t in np.linspace(0, 1, 7):
            x, y = split + (0.088 + 0.0455 * k - split) * t ** 0.8, -0.104 + 0.098 * t
            pts.append((x, y, float(top(np.array([x - 0.009 * k * t ** 3]), np.array([y]))[0]) + 0.003 - 0.036 * t ** 5, 0.0072 + 0.0012 * math.sin(math.pi * t)))
        s.add(rope(pts, 4, 0.72, (0, 0, 1)), 0.0021, felt(wash(strap, (lambda p: 0.35 * fade(p[:, 2], z + 0.05, z + 0.07), strap_light or strap)), 0.14), 0.6)
    s.add(rope([(split, -0.107, z + 0.004, 0.005), (split, -0.105, float(top(np.array([split]), np.array([-0.104]))[0]) + 0.005, 0.0068)], 0), 0.002, strap, 0.5)
    return s.done()


def smax_(a, b, k=0.007):
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.maximum(a, b) + h * h * k / 4


def low_legs(z=0.0, sock=None):
    """Bare shins (or stockings) from the knee to the ankle."""
    leg = rope([(HIP[0], 0, 0.3, 0.052), (0.08, 0, 0.25, 0.05), (KNEE[0], -0.002, KNEE[2], 0.0465), (0.0835, 0.005, 0.16, 0.0475), (0.086, 0.005, 0.115 + 0.4 * z, 0.0405), (0.0873, 0.005, 0.09 + z, 0.0375)])
    skin = soft_people.SKIN
    paint = felt(wash(sock or skin, (lambda p: (0 if sock else 0.35) * bump(p[:, 2], KNEE[2], 0.02) * fade(-p[:, 1], 0.015, 0.045), soft_people.SKIN_RED)), 0.06)
    return both(sculpt(leg, 0.004, paint, on_legs, 0.9, 'cloth' if sock else 'skin'))


def leather_shoes(color='#2b2a2e', light='#55545c', sole='#1d1c20', laces='#141417', high=0.094):
    """Black leather shoes with round toes."""
    s = Shoe(high, 1.08, 0.0475)
    x = lambda p: np.abs(p[:, 0] - 0.088)
    s.slab(0.0, 0.0165, 0.002, sole, lambda p: -0.004 * fade(-np.abs(p[:, 1] + 0.012), -0.022, -0.012) * fade(-p[:, 2], -0.009, -0.002))
    s.slab(0.0155, 0.0255, 0.0036, light)
    seam = lambda p: -0.0016 * bump(p[:, 1] + 0.088 - 1.1 * x(p) ** 1.4, 0, 0.002) - 0.0014 * bump(p[:, 1], 0.03 + (0.06 - p[:, 2]) * 0.4, 0.0018)
    s.body(wash(color, (lambda p: 0.45 * fade(p[:, 2], 0.05, 0.08) * fade(-p[:, 1], 0.05, 0.1), light), (lambda p: 0.25 * noise(p / 0.02, 3), light)), seam, 'rubber')
    s.tongue(color, 0.0185)
    s.laces((-0.054, -0.066, -0.077), laces, 0.02, 0.0034)
    return s.done()


def jacket(color, light, deep, rows=((0.325, 0.176, 0.141), (0.4, 0.165, 0.134), (0.46, 0.161, 0.131)), tip=0.545, wide=0.066, vent=True, lapel=None, wing=None, cuffs='#f4f2ee', end=ARM_WRIST - 0.022):
    """A buttoned jacket with lapels; a white cuff shows at the wrists. Gives its skins, its outside, its bones and its arm."""
    arm = long_sleeve(end, 0.004, 0.0015)
    body = bag(rows, 0.0085)
    low = rows[0][0]
    front_ = lambda p: fade(-p[:, 1], 0.02, 0.05)
    by = lambda p: ARMPIT(p) + creased(p, 0.0042) * in_sleeve(p, 0.1) + armhole(p, 0.0022) - 0.0034 * bump(p[:, 0], 0.0, 0.0026) * front_(p) * fade(-p[:, 2], -tip, -tip + 0.02) - 0.0016 * bump(p[:, 0], 0, 0.002) * fade(p[:, 1], 0.03, 0.06) - 0.0011 * bump(p[:, 2], low + 0.012, 0.0016) * (1 - in_sleeve(p, 0.1)) + 0.002 * np.cos(4 * turned_round(p) + 0.7) * fade(-p[:, 2], -0.42, -0.34)
    whole = swell(join(0.014, body, mirrored(arm)), by)
    vee = flat_shape([(-wide, 0.75), (wide, 0.75), (0.0, tip)])
    tools = [egg((0, 0.002, 0.735), (0.078, 0.074, 0.058)), Form(lambda p: np.maximum(vee(p), p[:, 1] + 0.01), (-wide, -0.24, tip), (wide, 0, 0.75)), keep(0.004, bag(((low - 0.05, *rows[0][1:]), *rows), -0.003), lambda p: p[:, 2] - 0.4)]
    wedge = flat_shape([(-0.03, low - 0.03), (0.03, low - 0.03), (0.0, low + 0.045)])
    tools.append(Form(lambda p: np.maximum(wedge(p), p[:, 1] + 0.02), (-0.03, -0.26, low - 0.03), (0.03, 0, low + 0.05)))
    if vent:
        slit = flat_shape([(-0.007, low - 0.03), (0.007, low - 0.03), (0.0, low + 0.085)])
        tools.append(Form(lambda p: np.maximum(slit(p), -p[:, 1] + 0.02), (-0.007, 0.0, low - 0.03), (0.007, 0.26, low + 0.09)))
    form = cut(0.004, whole, *tools)
    bone = swinging(body, arm, 0.4, 0.38, 0.14)
    paint = felt(wash(color, (lambda p: 0.35 * fade(p[:, 2], 0.52, 0.68), light), (lambda p: 0.3 * fade(-p[:, 2], -0.42, -0.34), deep)), 0.2)
    lapel = lapel or [(0.0, tip - 0.004), (0.026, 0.6), (0.053, 0.672), (0.0785, 0.668), (0.069, 0.648), (0.0925, 0.646), (0.082, 0.606), (0.03, tip - 0.008)]
    flaps = []
    for k in (1, -1):
        pts = [(x * k, z) for x, z in lapel]
        f = flat_shape(pts)
        flaps.append(swell(badge(whole, pts, -0.005, 0.0062, 0.0028), lambda p, f=f: -0.001 * bump(f(p), -0.005, 0.0013)))
    wing = wing or [(0.05, 0.8), (0.106, 0.8), (0.108, 0.69), (0.0905, 0.657), (0.068, 0.668), (0.0505, 0.712)]
    skins = lambda: [sculpt(form, 0.0036, paint, bone), sculpt(join(0, *flaps), 0.0024, felt(wash(color, (lambda p: 0.5 + 0 * p[:, 0], light)), 0.16), 'spine', 0.8, share=0.4),
                     turndown(whole, wing, color, light, 0.664, high=0.0085, stand=(0.081, 0.0755, 0.7085, 0.0105)),
                     *(both(sculpt(keep(0.004, rope([(*mid(ELBOW, WRIST, 0.6), 0.047), (*mid(ELBOW, WRIST, 1.3), 0.0465)], 0), lambda p: end - 0.02 - arm_way(p), lambda p: arm_way(p) - end - 0.0125), 0.0027, cuffs, 'armLowL', 0.8)) if cuffs else [])]
    return skins, whole, bone, arm, body


def shirt_and_tie(white, tie, tie_light, tie_deep, grow=-0.004):
    """The shirt in the opening of a jacket, with its collar and a tie. Only the part one sees: a jacket gives way
    under the arm when the arm swings, and a whole shirt would come through there as a white patch."""
    shirt = trunk(grow, 0.44)
    seen = lambda p: np.minimum(np.maximum(np.abs(p[:, 0]) - 0.03 - 0.36 * np.maximum(p[:, 2] - 0.52, 0), p[:, 1] + 0.02), 0.672 - p[:, 2])
    wing = [(0.034, 0.8), (0.085, 0.8), (0.085, 0.715), (0.043, 0.644), (0.0045, 0.667), (0.03, 0.716)]
    blade = badge(shirt, [(-0.0085, 0.632), (0.0085, 0.632), (0.0215, 0.55), (0.0, 0.515), (-0.0215, 0.55)], -0.003, 0.0075, 0.003)
    knot = badge(shirt, [(-0.0175, 0.664), (0.0175, 0.664), (0.0105, 0.63), (-0.0105, 0.63)], -0.003, 0.0135, 0.004)
    return lambda: [sculpt(keep(0.004, cut(0.005, shirt, *neck_hole()[:1]), seen), 0.0044, white, 'spine'), turndown(shirt, wing, white, '#ffffff', 0.685, high=0.009, stand=(0.069, 0.0635, 0.7155, 0.0095)),
                    sculpt(blade, 0.0022, felt(wash(tie, (lambda p: 0.4 * fade(p[:, 2], 0.6, 0.63), tie_deep)), 0.12), 'spine', 0.7), sculpt(knot, 0.0021, wash(tie, (lambda p: 0.5 * fade(p[:, 2], 0.645, 0.662), tie_light)), 'spine', 0.7)]


def flap(form, x, z, w=0.034, h=0.0125, lift=0.0056, color='#444', light='#555', bone='hips', turn=0.0):
    pts = boxy(x, z, w, h, 0.3, turn)
    f = flat_shape(pts)
    return sculpt(swell(badge(form, pts, -0.004, lift, 0.0028), lambda p: -0.001 * bump(f(p), -0.0045, 0.0012)), 0.0022, felt(wash(color, (lambda p: 0.35 + 0 * p[:, 0], light)), 0.15), bone, 0.7, share=0.45)


def belt_around(body, z, half, grow, color, light, bone='hips', look='rubber'):
    band = keep(0.0025, skin_of(body, grow - 0.012, grow), lambda p: np.abs(p[:, 2] - z) - half)
    return sculpt(band, 0.0028, wash(color, (lambda p: 0.4 * bump(p[:, 2], z + 0.4 * half, 0.4 * half), light)), bone, 0.8, look)


def buckle(y, z, w=0.021, h=0.0165, color='#c4c8d0', light='#f4f6fa', bone='hips', x=0.0):
    ring = rope([(x + w * a, y, z + h * b, 0.0042) for a, b in ((1, 0.75), (0.75, 1), (-0.75, 1), (-1, 0.75), (-1, -0.75), (-0.75, -1), (0.75, -1), (1, -0.75))], 2, closed=True)
    pin = rope([(x - w * 0.9, y - 0.002, z, 0.0028), (x + w * 0.95, y - 0.003, z, 0.0026)], 0)
    return sculpt(join(0.001, ring, pin), 0.0017, wash(color, (lambda p: 0.6 * fade(p[:, 2], z, z + h), light)), bone, 0.5, 'metal')


def knob(at, r, bone, color='#e0b659', light='#ffe9a8', deep=0.45):
    return sculpt(egg(at, (r, r * deep, r), 2, 2.4), max(0.0011, r / 5), wash(color, (lambda p: 0.6 * fade(p[:, 2], at[2], at[2] + r), light)), bone, 0.4, 'metal')


def on_surface(form, x, z, lift=0.0, front=True):
    q = hit(form, (x, 0, z), (0, -1.0 if front else 1.0, 0))[0]
    return (float(q[0]), float(q[1]) + (-lift if front else lift), float(q[2]))


def on_arm(arm, pts, low, high, k=0.0018):
    """A badge on the outside of the left sleeve; its outline is given as (towards the back, down the arm)."""
    f = flat_shape(pts)
    way = lambda p: f(np.stack([p[:, 1], arm_way(p), arm_way(p)], 1))
    out_ = lambda p: 0.015 - ((np.abs(p[:, 0]) - SHOULDER[0]) + (p[:, 2] - SHOULDER[2])) / math.sqrt(2)
    return keep(k, skin_of(arm, low, high), way, out_)


def silver_hair(p, n, dark=None, where=None):
    """Hair with long pale and deep strands; `where` mixes in another colour."""
    base = wash(soft_people.HAIR)(p, n)
    a = turned_round(p, *HAIR_AT[:2])
    k = noise(np.stack([a * 9, p[:, 2] / 0.09, 0 * a], 1), 4) - 0.5
    c = grainy(base, 0.4 * k + 0.26 * (noise(np.stack([a * 26, p[:, 2] / 0.05, 0 * a], 1), 7) - 0.5) + 0.14 * fade(n[:, 2], 0.2, 0.9))
    if where is not None:
        s = where(p)[:, None]
        c = c * (1 - s) + grainy(np.tile(ink(dark), (len(p), 1)), 0.4 * k) * s
    return c


def sweep(ways, thick, lift=(0.008, 0.02, 0.008), flat_=0.5, tip=0.002):
    """A lock combed over the head through several places (round, down), whatever way it turns; `thick` in its middle."""
    v = np.array([(math.sin(d) * math.sin(a), -math.sin(d) * math.cos(a), math.cos(d)) for a, d in ways])
    v = curve(v, 24 // (len(v) - 1) + 1)
    v /= np.linalg.norm(v, axis=1)[:, None]
    t = np.linspace(0, 1, len(v))
    up = np.interp(t, np.linspace(0, 1, len(lift)), lift)
    p = HAIR_AT + v * (HAIR_R + up[:, None])
    r = thick * np.interp(t, (0, 0.25, 0.55, 0.75, 0.9, 1), (0.55, 1.0, 0.92, 0.66, 0.34, tip / thick))
    sides = np.cross(v, np.gradient(p, axis=0))
    sides /= np.linalg.norm(sides, axis=1)[:, None]
    return rope([(*q, max(tip, w)) for q, w in zip(p, r)], 0, flat_, sides)


def combed(locks_, base, paint, h=0.0029, melt_=0.0045):
    return [sculpt(join(melt_, base, *locks_), h, paint, 'head', 0.7, 'hair', folds=1.0, share=0.34)]


def bob(low, fringe, front_low, seed=3, wide=1.0):
    """Hair to the chin that is tucked behind the ears and bends in at the tips. `fringe`: (places, thickness), `front_low`: where the locks before the ears end."""
    rnd = np.random.default_rng(seed)
    base = keep(0.012, egg(HAIR_AT, HAIR_R * 1.02, 2.1), lambda p: soft_people._hairline(p) - 0.004)
    out_ = lambda z: float(np.interp(z, (low, low + 0.03, low + 0.08, 0.86, 0.93), (0.168, 0.192, 0.2, 0.19, 0.178))) * wide
    deep = lambda z: float(np.interp(z, (low, low + 0.03, low + 0.08, 0.86, 0.93), (0.14, 0.166, 0.176, 0.174, 0.166)))
    shell = loft([(low + 0.02, 0, 0.012, out_(low + 0.01) - 0.012, deep(low + 0.01) - 0.012), (low + 0.07, 0, 0.01, out_(low + 0.07) - 0.014, deep(low + 0.07) - 0.014), (0.86, 0, 0.008, 0.176, 0.16), (0.96, 0, 0.006, 0.15, 0.14)], 2.1, 0.02)
    inside = loft([(low - 0.05, 0, -0.004, 0.152, 0.126), (low + 0.05, 0, -0.004, 0.156, 0.13), (0.84, 0, -0.01, 0.14, 0.12)], 2.1, 0.02)
    back = keep(0.016, cut(0.01, shell, inside), lambda p: 0.062 - p[:, 1] - 0.05 * fade(p[:, 2], 0.895, 0.93))
    locks, n = [], 15
    for i in range(n):
        a = 1.96 + (2 * math.pi - 3.92) * i / (n - 1)
        soft_ = float(np.interp(min(i, n - 1 - i), (0, 1, 2, 3), (0.35, 0.65, 0.88, 1.0)))  # the first ones lie flatter, or they would make a step
        pts = [(*on_scalp(a * 0.98 + math.pi * 0.02, d, up * soft_), r * (0.55 + 0.45 * soft_)) for d, up, r in ((0.12, 0.004, 0.018), (0.5, 0.013, 0.025), (0.95, 0.018, 0.0275), (1.3, 0.018, 0.0275))]
        for z, r in ((low + 0.075, 0.0265), (low + 0.03, 0.021), (low + 0.004 * (i % 2), 0.004)):
            pts.append((out_(z) * math.sin(a), 0.008 - deep(z) * math.cos(a), z, r * (1 + 0.1 * rnd.uniform(-1, 1))))
        locks.append(rope(pts, 5, 0.46, curve([(math.cos(a), math.sin(a), 0)] * len(pts), 5)[:-1]))
    for k in (1, -1):
        for a, r, end in ((1.09, 0.021, front_low), (1.24, 0.019, front_low + 0.018)):  # before the ears
            pts = [(*on_scalp(a * k * 0.9, 0.7, 0.008), r), (*on_scalp(a * k, 1.12, 0.012), r * 1.1)]
            for t in (0.4, 0.8, 1.0):
                z = 0.93 + (end - 0.93) * t
                x = float(np.interp(z, (0.76, 0.8, 0.86, 0.92), (0.15, 0.163, 0.171, 0.172))) + 0.004
                pts.append((x * math.sin(1.16 * a) * k, -0.02 - 0.155 * math.cos(1.16 * a), z, r * (1.0, 0.72, 0.08)[(0.4, 0.8, 1.0).index(t)]))
            locks.append(rope(pts, 5, 0.5, curve([(0.25 * k, 1.0, 0)] * len(pts), 5)[:-1]))
        for i in range(4):  # from the parting over the ears
            locks.append(sweep([(0.35 * k, 0.12 + 0.05 * i), ((0.95 + 0.2 * i) * k, 0.75), ((1.4 + 0.17 * i) * k, 1.18), ((1.75 + 0.12 * i) * k, 1.5)], 0.029, (0.002, 0.011, 0.016, 0.01)))
    locks += [sweep(places, thick, (0.002, 0.01, 0.012, 0.006), 0.46) for places, thick in fringe]
    return combed(locks, join(0.012, base, back), soft_people._hair_paint)


def straight_trousers(color, seam, low=0.088, slim=1.0):
    """Trousers with a crease, hardly folded; `low` is where they end."""
    seat = egg((0, 0, 0.352), (0.133, 0.104, 0.052), 2.4)
    leg = rope([(0.066, 0, 0.37, 0.073), (HIP[0], 0, 0.33, 0.0745), (0.079, 0, 0.27, 0.071 * slim), (KNEE[0], -0.001, KNEE[2], 0.0675 * slim), (0.0865, 0.002, 0.15, 0.0655 * slim), (0.088, 0.003, low - 0.03, 0.066 * slim)], 5)
    leg = keep(0.007, leg, lambda p: low - p[:, 2])
    hole = rope([(0.0878, 0.004, low - 0.04, 0.053 * slim), (0.0875, 0.004, low + 0.03, 0.05 * slim)])
    form = join(0.012, seat, mirrored(cut(0.004, leg, hole)))
    fold = soft_people.slits([(0.05, 0.125), (0.09, 0.116), (0.125, 0.124)], [(-0.052, 0.118), (-0.09, 0.127), (-0.126, 0.119)], depth=0.0055, wide=0.01, fading=True)
    behind = soft_people.slits([(0.05, 0.222), (0.085, 0.214), (0.12, 0.224)], [(-0.05, 0.218), (-0.085, 0.21), (-0.122, 0.221)], depth=0.005, wide=0.01, fading=True, front=False)
    fly = soft_people.slits([(0.0, 0.375), (0.004, 0.33), (0.0, 0.306)], depth=0.0022, wide=0.0024)

    def by(p):
        a, z = soft_people.leg_round(p), p[:, 2]
        return -0.0016 * bump(np.abs(a), math.pi / 2, 0.05) * fade(-z, -0.36, -0.33) - 0.0013 * bump(z, low + 0.013, 0.0018) + 0.0018 * bump(a, 0, 0.09) * fade(-z, -0.3, -0.24) + fold(p) + behind(p) + fly(p)
    paint = felt(wash(color, (lambda p: 0.45 * bump(np.abs(soft_people.leg_round(p)), math.pi / 2, 0.06), seam)), 0.14)
    return [sculpt(swell(form, by), 0.0041, paint, on_legs, look='cloth')]


def spiky(seed=3, thick=0.03, up=0.03, rings=((0.05, 6), (0.3, 10), (0.6, 14), (0.9, 17))):
    """Short thick hair that stands off a little: rows of pointed leaves over each other."""
    rnd = np.random.default_rng(seed)
    out = []
    for i, (d, n) in enumerate(rings):
        for k in range(n):
            a = -math.pi + 2 * math.pi * (k + 0.5 * (i % 2)) / n + rnd.uniform(-0.07, 0.07)
            b = a + rnd.uniform(-0.22, 0.22)
            out.append(sweep([(a, d), ((a + b) / 2, d + 0.24), (b, d + 0.5 + rnd.uniform(-0.05, 0.06))], thick, (0.004, 0.016, up), 0.5))
    return out
