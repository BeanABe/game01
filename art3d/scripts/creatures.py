# Author: Vu Le Minh
"""What monsters are made of: skeletons, faces, fur, rocks, glass and their movements.

A creature is drawn about one metre tall and gets its real size at the end, together with its bones.
Bones of everything on two legs have the same names as in people.py, so movements can be shared.
Every monster knows idle, walk, attack and hurt; a boss also has jump, and some can roll.
"""
import math
import random

import bmesh
import kit
import people
from kit import LINE, Model, Part, blob, fade, loft, oval, patch, tube
from mathutils import Matrix, Vector

DARK, WHITE = '#33241f', '#ffffff'
SIDES = ((1, 'L'), (-1, 'R'))
TAU = 2 * math.pi


def monster(name, title, build, size=1.0, detail=0.75, glass=False, gloss=0.0):
    """`build` gives (pieces, bones, clips, height of the hips or None)."""
    def make():
        usual, kit.DETAIL = kit.DETAIL, detail
        pieces, bones, clips, hip = build()
        kit.DETAIL = usual
        model = Model('monsters', name, title, line=LINE * max(0.9, size) ** 0.6)
        model.glass, model.gloss = glass, gloss
        for piece, parts in pieces.items():
            for p in parts:
                p.bone = p.weights()
                p.verts = p.verts * size
            model.add(piece, parts)
        model.bones = {b: (up, tuple(v * size for v in a), tuple(v * size for v in c)) for b, (up, a, c) in bones.items()}
        model.clips = [(n, f, people._sized(m, size * (hip / 0.36 if hip else 1))) for n, f, m in clips]
        return model
    make.recipe = {'name': name, 'title': title, 'build': build, 'size': size, 'glass': glass, 'gloss': gloss}  # for melt.py
    return make


# ---- on a surface -------------------------------------------------------------------------------

def skin(center, radius, p=2.0):
    """The y of the front of a blob, for stickers."""
    (cx, cy, cz), (rx, ry, rz) = center, radius
    return lambda x, z: cy - ry * max(0.02, 1 - abs((x - cx) / rx) ** p - abs((z - cz) / rz) ** p) ** (1 / p)


def on(center, radius, side, up, lift=0.0):
    """A point on a ball: degrees to its left from the front, degrees up."""
    a, e = math.radians(side), math.radians(up)
    n = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    return Vector(center) + Vector([v * r for v, r in zip(n, radius)]) + n * lift


def arc(center, radius, way, color, bone, flat=1.0, side=(1, 0, 0), sink=0.55, outline=0.0, seg=8, steps=4):
    """A line over a ball through (side, up, width) stations."""
    return tube([(*on(center, radius, a, e, -r * sink * flat), r) for a, e, r in way], color, bone, seg, flat, side, steps, outline)


def dab(point, normal, size, color, bone, outline=0.0, seg=16, rows=10, p=2.0):
    """A flat button (width, height, thickness) that looks along `normal`."""
    n = Vector(normal).normalized()
    u = Vector((0, 0, 1)).cross(n)
    u = (u if u.length > 1e-3 else Vector((1, 0, 0))).normalized()
    m = Matrix((u, n.cross(u), n)).transposed()
    part = blob((0, 0, 0), size, color, bone, p, seg, rows, outline)
    return part.bend(lambda x, y, z: tuple(m @ Vector((x, y, z)) + Vector(point)))


def dab_on(center, radius, side, up, size, color, bone, lift=0.0, **more):
    p = on(center, radius, side, up, lift)
    return dab(p, on(center, radius, side, up, 1) - on(center, radius, side, up), size, color, bone, **more)


def line(points, front, color=DARK, bone='head', lift=0.002, closed=False, seg=8, steps=4, outline=0.0):
    """A drawn line through (x, z, width)."""
    return tube([(x, front(x, z) - lift, z, r) for x, z, r in points], color, bone, seg, steps=0 if closed else steps, closed=closed, side=(0, 1, 0), outline=outline)


def strip(top, low, front, color, bone='head', lift=0.004, rows=4):
    """A sticker between two lines with the same number of (x, z) points."""
    n = len(top)
    verts = []
    for r in range(rows + 1):
        for (a, b), (c, d) in zip(top, low):
            x, z = a + (c - a) * r / rows, b + (d - b) * r / rows
            verts.append((x, front(x, z) - lift, z))
    faces = [(r * n + i, r * n + i + 1, (r + 1) * n + i + 1, (r + 1) * n + i) for r in range(rows) for i in range(n - 1)]
    part = Part(verts, faces, color, bone, 0.0)
    part.sticker = True
    return part


def curve(x0, x1, fn, n=17):
    return [(x0 + (x1 - x0) * i / (n - 1), fn(-1 + 2 * i / (n - 1))) for i in range(n)]


def decal(corners, front, color, bone='head', lift=0.004, cuts=4, rows=3):
    """A sticker with straight sides, given by its (x, z) corners."""
    ring = [(a[0] + (b[0] - a[0]) * i / cuts, a[1] + (b[1] - a[1]) * i / cuts) for a, b in zip(corners, corners[1:] + corners[:1]) for i in range(cuts)]
    cx, cz = (sum(p[k] for p in corners) / len(corners) for k in (0, 1))
    n = len(ring)
    verts = [(cx, front(cx, cz) - lift, cz)]
    for r in range(1, rows + 1):
        for x, z in ring:
            x, z = cx + (x - cx) * r / rows, cz + (z - cz) * r / rows
            verts.append((x, front(x, z) - lift, z))
    faces = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
    faces += [(1 + (r - 1) * n + i, 1 + r * n + i, 1 + r * n + (i + 1) % n, 1 + (r - 1) * n + (i + 1) % n) for r in range(1, rows) for i in range(n)]
    part = Part(verts, faces, color, bone, 0.0)
    part.sticker = True
    return part


# ---- faces --------------------------------------------------------------------------------------

def under_lid(shape, high, slope):
    """Cuts a round eye with a straight, slanted lid."""
    def edge(a):
        x, z = shape(a)
        over = z - slope * x
        k = max(0.02, high) / over if over > max(0.02, high) else 1
        return x * k, z * k
    return edge


def eyes(front, x, z, w, h, iris, iris_size, lid=None, look=(0.0, 0.0), white=WHITE, pupil=None, rim=0.012, rim_color=DARK, bone='eyes', lift=0.004, sides=(1, -1)):
    """Two eyes. lid = (height, slope): a slope above 0 looks cross. look = (toward the nose, up)."""
    parts = []
    for k in sides:
        high, slope = lid or (9, 0)
        slope *= k
        dx, dz = -look[0] * k, look[1]
        at = lambda ow, oh, r=0.0: under_lid(oval(ow, oh), high + r - dz + slope * dx, slope) if r == 0 else under_lid(oval(ow, oh), high + r, slope)
        if rim:
            parts.append(patch((x * k, z), at(w + rim, h + rim, rim), front, rim_color, bone, lift * 0.5, 5, 36))
        parts.append(patch((x * k, z), under_lid(oval(w, h), high, slope), front, white, bone, lift, 5, 36))
        parts.append(patch((x * k + dx, z + dz), at(*iris_size), front, iris, bone, lift * 1.7, 4, 28))
        if pupil:
            parts.append(patch((x * k + dx, z + dz), at(*pupil), front, DARK, bone, lift * 2.3, 3, 20))
        g = min(iris_size) * 0.33
        parts.append(patch((x * k + dx + g * 0.8, z + dz + g * 0.9), oval(g, g), front, WHITE, bone, lift * 2.9, 2, 12))
    return parts


def ball_eyes(center, radius, side, up, r, iris=0.52, look=((0, 0), (0, 0)), bone='eyes', out=0.35, iris_color=DARK):
    """Big round eyes that stand out from the body; look moves each iris (left eye, right eye), in eye sizes."""
    parts = []
    for k, (dx, dz) in zip((1, -1), look):
        n = on((0, 0, 0), (1, 1, 1), side * k, up * 0.5)
        at = on(center, radius, side * k, up)
        parts.append(dab(at, n, (r, r, r * out), WHITE, bone, outline=0.9, seg=24, rows=12))
        u = Vector((0, 0, 1)).cross(n).normalized()
        v = n.cross(u)
        height = lambda a, b: r * out * math.sqrt(max(0.05, 1 - a * a - b * b))
        i = at + u * dx * r + v * dz * r + n * height(dx, dz) * 0.94
        parts.append(dab(i, n, (r * iris, r * iris, r * 0.1), iris_color, bone, seg=18, rows=8))
        parts.append(dab(i + u * r * iris * -0.35 + v * r * iris * 0.4 + n * r * 0.075, n, (r * iris * 0.33, r * iris * 0.33, r * 0.05), WHITE, bone, seg=12, rows=6))
    return parts


def frown(front, x0, z0, x1, z1, r, color=DARK, bone='head', lift=0.004, outline=0.0):
    """Eyebrows from the nose (x0, z0) outward."""
    return [line([(x0 * k, z0, r), ((x0 + x1) / 2 * k, (z0 + z1) / 2 + r * 0.6, r * 1.1), (x1 * k, z1, r * 0.55)], front, color, bone, lift, outline=outline) for k in (1, -1)]


def fang(x, z, w, h, front, bone='head', lift=0.004, color=WHITE):
    """A pointed tooth that hangs from z (h below 0 points up)."""
    return decal([(x - w, z), (x + w, z), (x, z - h)], front, color, bone, lift, 3, 2)


def spiral(cx, cz, r, front, color=DARK, bone='eyes', w=0.0045, turns=2.3, lift=0.007, turn=1):
    n = 26
    pts = []
    for i in range(n):
        a = turn * TAU * turns * i / (n - 1)
        k = r * (0.08 + 0.92 * i / (n - 1))
        pts.append((cx + k * math.cos(a), cz + k * math.sin(a), w))
    return line(pts, front, color, bone, lift, steps=1, seg=6)


# ---- fur, rocks, glass ----------------------------------------------------------------------------

def tufts(center, radius, spots, color, bone, length=0.08, r=0.03, down=0.8, outline=0.8):
    """Pointed locks of fur at (side, up[, size]) on a ball."""
    parts = []
    for side, up, *size in spots:
        s = size[0] if size else 1.0
        p, n = on(center, radius, side, up), on((0, 0, 0), (1, 1, 1), side, up)
        flow = (n * (1 - down * 0.6) + Vector((0, 0, -down))).normalized()
        a, b, c = p - n * r * s * 0.6, p + n * r * s * 0.25 + flow * length * s * 0.4, p + n * r * s * 0.3 + flow * length * s
        parts.append(tube([(*a, r * s), (*b, r * s * 0.8), (*c, 0.003)], color, bone, 8, 0.7, side=tuple(Vector((0, 0, 1)).cross(n) + Vector((1e-3, 0, 0))), steps=3, outline=outline))
    return parts


def ring_of(up, count, start=0.0, size=1.0, skip=lambda a: False):
    """Spots around a ball at one height."""
    out = []
    for i in range(count):
        a = (start + 360 * i / count + 180) % 360 - 180
        if not skip(a):
            out.append((a, up + 5 * math.sin(i * 2.4), size * (1 + 0.15 * math.sin(i * 1.7))))
    return out


ICE = ('#e6f7fd', '#c0e6f6', '#9ad1eb', '#7fbde0')


def lined(part):
    """Flat sides have corners of their own, so their outline has gaps. A twin just below with shared corners draws it."""
    seen, index = {}, []
    for v in part.verts:
        index.append(seen.setdefault(tuple(round(float(c), 5) for c in v), len(seen)))
    points = [Vector(p) for p in seen]
    mid = sum(points, Vector()) / len(points)
    core = Part([tuple(mid + (p - mid) * 0.985) for p in points], [tuple(index[i] for i in f) for f in part.faces], part.colors[0], part.bone, part.outline)
    part.outline = 0.0
    return [part, core]


def rock(center, radius, bone, seed=0, shades=ICE, rough=0.12, turn=(0, 0, 0), boxy=1.0):
    """A chunk with flat sides, light on top."""
    rng = random.Random(seed)
    bm = bmesh.new()
    corner = 0.62 + 0.1 * boxy
    for d in [(a, b, c) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]:
        bm.verts.new([v * corner * (1 + rng.uniform(-rough, rough)) for v in d])
    for d in [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]:
        bm.verts.new([(v + rng.uniform(-0.22, 0.22) * (v == 0)) * (1 + rng.uniform(-rough, rough) * 0.5) for v in d])
    hull = bmesh.ops.convex_hull(bm, input=bm.verts)
    gone = [g for g in hull['geom_interior'] if isinstance(g, bmesh.types.BMVert)]
    bmesh.ops.delete(bm, geom=gone, context='VERTS')
    m = Matrix.Diagonal(radius)
    m = Matrix.Rotation(turn[2], 3, 'Z') @ Matrix.Rotation(turn[1], 3, 'Y') @ Matrix.Rotation(turn[0], 3, 'X') @ m
    bm.verts.index_update()
    points = [m @ v.co + Vector(center) for v in bm.verts]
    faces = [[v.index for v in f.verts] for f in bm.faces]
    bm.free()
    verts, flat, colors = [], [], []
    mid = Vector(center)
    for f in faces:
        a, b, c = (points[i] for i in f)
        n = (b - a).cross(c - a).normalized()
        n = n if n.dot((a + b + c) / 3 - mid) > 0 else -n
        tone = 1.4 - 1.5 * n.z + 0.5 * n.x + rng.uniform(-0.55, 0.55)
        colors.append(shades[min(len(shades) - 1, max(0, round(tone)))])
        flat.append((len(verts), len(verts) + 1, len(verts) + 2))
        verts += [tuple(a), tuple(b), tuple(c)]
    skin_ = Part(verts, flat, shades[0], bone)
    skin_.colors = colors
    skin_.outline = 1.0
    return lined(skin_)


def glass(center, r, tall, color='#c9eefa', bone='head', edge=0.009, low=0.0):
    """A dome that shows only its far wall, from wherever you look, so what is inside stays visible.
    The second, dark shell peeps out around it and looks like an outline. Needs glass=True for the model
    and a piece of its own."""
    parts = []
    cx, cy, cz = center
    for grow, c in ((0, color), (edge, '#4a5a66')):
        rows = []
        for i in range(12):
            a = math.pi / 2 * i / 11.4
            rows.append((cz + low + (tall + grow - low) * math.sin(a), cx, cy, (r + grow) * math.cos(a) ** 0.85, (r + grow) * math.cos(a) ** 0.85))
        shell = loft(rows, c, bone, seg=44, outline=0)
        mid = Vector((cx, cy, cz + tall * 0.4))
        faces = []
        for f in shell.faces:
            p = [Vector(shell.verts[i]) for i in f]
            n = (p[1] - p[0]).cross(p[2] - p[0])
            m = sum(p, Vector()) / len(p)
            faces.append(tuple(reversed(f)) if n.dot(m - mid) > 0 else tuple(f))
        keep = [i for i, f in enumerate(faces) if 0 not in f]  # no floor
        shell.faces, shell.colors, shell.open, shell.bare = [faces[i] for i in keep], [c] * len(keep), True, True
        parts.append(shell)
    return parts


def fit(parts, size, move, about=(0, 0, 0), bone=None, turn=(0, 0, 0)):
    """Takes things made for another body: scales them about a point, turns and moves them."""
    for p in parts:
        p.verts = (p.verts - about) * size + about
        p.turn(*turn, about=about).move(*move)
        if bone:
            p.bone = bone
    return parts


# ---- skeletons ------------------------------------------------------------------------------------

class Rig:
    """Two legs, two arms (at rest they point 45 degrees down) and a head, each of them optional."""
    def __init__(self, hip=0.3, leg_x=0.1, ankle=0.06, shoulder=None, arm=0.34, neck=0.65, top=1.0, eyes=None, legs=True, arm_y=0.0, **extra):
        self.hip, self.leg_x, self.ankle, self.shoulder, self.arm, self.neck, self.top, self.eyes, self.legs, self.arm_y, self.extra = hip, leg_x, ankle, shoulder, arm, neck, top, eyes, legs, arm_y, extra
        self.knee = (hip + ankle) / 2
        self.shift = {1: (0, 0), -1: (0, 0)}  # (x, z) by which one shoulder sits elsewhere, for lopsided bodies

    def along(self, k, t, off=(0, 0, 0)):
        """The point at share t of an arm."""
        d = self.arm * t * math.sqrt(0.5)
        x, z = self.shift[k]
        return (self.shoulder[0] + d) * k + off[0] * k + x, self.arm_y + off[1], self.shoulder[1] - d + off[2] + z

    def bones(self):
        h = self.hip
        out = {'root': (None, (0, 0, 0), (0, 0, 0.1)), 'hips': ('root', (0, 0, h), (0, 0, h + 0.06)), 'spine': ('hips', (0, 0, h + 0.03), (0, 0, self.neck)), 'head': ('spine', (0, 0, self.neck), (0, 0, self.top))}
        if self.eyes:
            y, z = self.eyes
            out['eyes'] = ('head', (0, y, z), (0, y, z + 0.06))
        for k, s in SIDES:
            if self.shoulder:
                out[f'armUp{s}'] = ('spine', self.along(k, 0), self.along(k, 0.5))
                out[f'armLow{s}'] = (f'armUp{s}', self.along(k, 0.5), self.along(k, 0.88))
                out[f'hand{s}'] = (f'armLow{s}', self.along(k, 0.88), self.along(k, 1.05))
            if self.legs:
                x = self.leg_x * k
                out[f'legUp{s}'] = ('hips', (x, 0, h), (x, 0, self.knee))
                out[f'legLow{s}'] = (f'legUp{s}', (x, 0, self.knee), (x, 0, self.ankle))
                out[f'foot{s}'] = (f'legLow{s}', (x, 0, self.ankle), (x, -0.08, self.ankle * 0.4))
        out.update(self.extra)
        return out

    def arm_bone(self, k, s, soft=0.05):
        def bone(x, y, z):
            t = fade((((x - self.shift[k][0]) * k - self.shoulder[0]) + (self.shoulder[1] + self.shift[k][1] - z)) / math.sqrt(2), self.arm * 0.5 - soft, self.arm * 0.5 + soft)
            return {f'armUp{s}': 1 - t, f'armLow{s}': t}
        return bone

    def arms(self, color, radii, flat=1.0, outline=1.0, seg=16, bend=0.0):
        """radii: (share of the arm, thickness)."""
        return [tube([(*self.along(k, t, (0, 0, bend * math.sin(math.pi * min(1, max(0, t))))), r) for t, r in radii], color, self.arm_bone(k, s), seg, flat, side=(0, 1, 0), outline=outline) for k, s in SIDES]

    def leg_bone(self, s):
        def bone(x, y, z):
            up, t = 1 - fade(z, self.hip - 0.02, self.hip + 0.05), 1 - fade(z, self.knee - 0.04, self.knee + 0.04)
            return {'hips': 1 - up, f'legUp{s}': up * (1 - t), f'legLow{s}': up * t}
        return bone

    def leg_tubes(self, color, high, low, r0, r1, seg=16, round_ends=True):
        return [tube([(self.leg_x * k * 0.9, 0, high, r0), (self.leg_x * k, 0, (high + low) / 2, (r0 + r1) / 2), (self.leg_x * k, 0, low, r1)], color, self.leg_bone(s), seg, round_ends=round_ends) for k, s in SIDES]


# ---- arms and legs of things --------------------------------------------------------------------------

def on_floor(x, y, z):
    return x, y, max(z, 0.0)


def fingers(k, s, rig, color, r=0.016, long=0.045, count=3):
    """A small hand with round fingers at the end of an arm."""
    x, y, z = rig.along(k, 1.0)
    out = [blob((x, y, z), (r * 2.3, r * 1.8, r * 2.3), color, f'hand{s}', seg=16, rows=10)]
    for i in range(count):
        a = -math.pi / 4 + (i - (count - 1) / 2) * 0.62
        d = Vector((math.cos(a) * k, 0, math.sin(a)))
        p = Vector((x, y, z))
        out.append(tube([(*(p + d * r), r), (*(p + d * (r + long)), r * 1.05)], color, f'hand{s}', 10, steps=1, outline=0.9))
    return out


def fist(rig, k, s, r, color, t=1.04):
    x, y, z = rig.along(k, t)
    out = [blob((x, y, z), (r, r * 0.95, r * 1.05), color, f'hand{s}', 2.2, 22, 14)]
    out += [blob((x + d * r * k, y - r * 0.72, z - r * 0.25 + abs(d) * r * 0.1), (r * 0.27, r * 0.4, r * 0.48), color, f'hand{s}', seg=12, rows=10, outline=0.7) for d in (-0.55, 0.0, 0.55)]
    return out


def limbs(rig, color, arm=0.034, leg=0.038, hands='fist', hand=None, foot=None, shoe=(0.058, 0.09, 0.048), high=None, start=-0.12):
    """(arms, legs) for a thing that came alive. hands: 'fist', 'open' or None, or one of these for each side (left, right)."""
    hand, foot = hand or color, foot or color
    arms = rig.arms(color, ((start, arm * 1.05), (0.3, arm), (0.65, arm * 0.95), (0.98, arm))) if rig.shoulder else []
    for (k, s), kind in zip(SIDES, hands if isinstance(hands, tuple) else (hands, hands)):
        if kind == 'fist':
            arms += fist(rig, k, s, arm * 1.75, hand, 1.06)
        elif kind == 'open':
            arms += fingers(k, s, rig, hand, arm * 0.55, arm * 1.5, 4)
    legs = []
    if rig.legs:
        legs = rig.leg_tubes(color, high or rig.hip + 0.07, rig.ankle, leg, leg * 0.95)
        legs += [blob((rig.leg_x * k, -0.03, shoe[2] * 0.85), shoe, foot, f'foot{s}', 2.3, 22, 12).bend(on_floor) for k, s in SIDES]
    return arms, legs


def one_body(rig, grip='', **more):
    """Bones for something that is all body: the eyes sit on the spine. grip='R' adds a place in that hand to hold things."""
    out = rig.bones()
    if 'eyes' in out:
        out['eyes'] = ('spine', *out['eyes'][1:])
    for s in grip:
        x, y, z = rig.along(1 if s == 'L' else -1, 1.05)
        out[f'grip{s}'] = (f'hand{s}', (x, y, z), (x, y, z + 0.1))
    out.update(more)
    return out


# ---- faces of things ------------------------------------------------------------------------------------

def wall(y):
    return lambda x, z: y


def front_of(rows):
    """The y of the front of a loft with these rows (z, centre x, centre y, half width, half depth)."""
    def front(x, z):
        a, b = rows[0], rows[-1]
        for a, b in zip(rows, rows[1:]):
            if z <= b[0]:
                break
        t = min(1, max(0, (z - a[0]) / max(1e-6, b[0] - a[0])))
        cx, cy, rx, ry = (a[i] + (b[i] - a[i]) * t for i in range(1, 5))
        return cy - ry * math.sqrt(max(0.02, 1 - ((x - cx) / rx) ** 2))
    return front


def outward(front, x, z, e=0.004):
    return Vector(((front(x + e, z) - front(x - e, z)) / (2 * e), -1, (front(x, z + e) - front(x, z - e)) / (2 * e))).normalized()


def round_eyes(front, spots, r, iris=0.32, bone='eyes', out=0.35, color=DARK):
    """Bulging eyes at (x, z, look sideways, look up[, size]), looks in eye sizes."""
    parts = []
    for x, z, dx, dz, *size in spots:
        q = r * (size[0] if size else 1)
        n, at = outward(front, x, z), Vector((x, front(x, z), z))
        parts.append(dab(at, n, (q, q, q * out), WHITE, bone, outline=0.9, seg=26, rows=12))
        u = Vector((0, 0, 1)).cross(n).normalized()
        v = n.cross(u)
        i = at + u * dx * q + v * dz * q + n * q * out * math.sqrt(max(0.05, 1 - dx * dx - dz * dz)) * 0.94
        parts.append(dab(i, n, (q * iris, q * iris, q * 0.1), color, bone, seg=18, rows=8))
        parts.append(dab(i + u * q * iris * -0.35 + v * q * iris * 0.4 + n * q * 0.075, n, (q * iris * 0.33, q * iris * 0.33, q * 0.05), WHITE, bone, seg=12, rows=6))
    return parts


def moustache(front, x, z, w, h, color, bone='spine', lift=0.004, thick=0.6, curl=0.0, outline=0.8):
    """Two swung halves; curl rolls the tips up."""
    parts = []
    for k in (1, -1):
        way = [(0.0, -0.1, 0.42), (0.22, 0.28, 0.6), (0.5, 0.02, 0.62), (0.78, -0.22, 0.42), (1.0, 0.3, 0.16)]
        if curl:
            way = way[:-1] + [(1.0, 0.0, 0.26), (1.04, 0.0 + curl, 0.2), (0.92, 0.1 + curl, 0.15), (0.88, curl * 0.6, 0.08)]
        y = lambda a, b: front(a, b) - lift
        part = tube([(x + k * w * a, y(x + k * w * a, z + h * b), z + h * b, h * r) for a, b, r in way], color, bone, 12, side=(0, 1, 0), steps=5, outline=outline)
        parts.append(part.bend(lambda a, b, c: (a, y(a, c) + (b - y(a, c)) * thick, c)))
    return parts


def grin(front, x0, x1, top, low, inside='#6b2b33', tongue=None, bone='spine', lift=0.004, rim=0.012, color=DARK, n=21):
    """An open mouth between two lines, functions of -1..1 across the mouth."""
    c, k = (x0 + x1) / 2, 1 + rim * 2 / (x1 - x0)
    wide = lambda pts, d: [(c + (x - c) * k, z + d) for x, z in pts]
    a, b = curve(x0, x1, top, n), curve(x0, x1, low, n)
    parts = [strip(wide(a, rim), wide(b, -rim), front, color, bone, lift * 0.5), strip(a, b, front, inside, bone, lift)]
    if tongue:
        m = (x1 - x0) * 0.28
        f = lambda u: low(u * 0.56)
        parts.append(strip(curve(c - m, c + m, lambda u: min(top(u * 0.56), f(u) + tongue[1] * math.sqrt(max(0, 1 - u * u)))), curve(c - m, c + m, f), front, tongue[0], bone, lift * 1.5))
    return parts


def licking(front, x, z, size=1.0, bone='spine', color='#e8788a'):
    """A tongue that hangs out of a mouth line."""
    y = front(x, z)
    return [tube([(x - 0.006 * size, y - 0.002, z + 0.006 * size, 0.022 * size), (x + 0.01 * size, y - 0.02 * size, z - 0.022 * size, 0.027 * size), (x + 0.02 * size, y - 0.018 * size, z - 0.05 * size, 0.023 * size)], color, bone, 12, 0.5, steps=3, outline=0.8),
            tube([(x + 0.002 * size, y - 0.017 * size, z - 0.005 * size, 0.0035 * size), (x + 0.013 * size, y - 0.034 * size, z - 0.036 * size, 0.0035 * size)], '#b94d63', bone, 6, steps=1, outline=0)]


# ---- icing and other things that run down ------------------------------------------------------------------

def coat(radius, top, edge, color, bone='spine', lift=0.018, soft=0.035, seg=72, depth=1.0, outline=1.0):
    """Icing over something round: radius(z) is what it covers, edge(angle) is how low it runs."""
    seg = kit._less(seg)
    rings = []
    for grow, at in ((-0.012, 'in'), (0.55, 'low'), (1.0, 0.12), (1.0, 0.5), (1.0, 1.0), (0.8, 'round'), (None, 'top'), (None, 'flat')):
        ring = []
        for i in range(seg):
            a = TAU * i / seg
            low = edge(a)
            z = {'in': low + lift * 0.6, 'low': low, 'round': top - soft * 0.3, 'top': top, 'flat': top + 0.002}.get(at) if isinstance(at, str) else low + lift * 0.7 + (top - soft - low - lift * 0.7) * at
            r = radius(top) * 0.5 if at == 'flat' else radius(top) + lift - soft * 0.8 if at == 'top' else radius(z) + (grow if at == 'in' else grow * lift)
            ring.append((r * math.cos(a), r * depth * math.sin(a), z))
        rings.append(ring)
    return Part(*kit._rings(rings, (0, 0, sum(p[2] for p in rings[0]) / seg), (0, 0, top + 0.003)), color, bone, outline)


def drips(count, low, high, seed=0, sharp=2.0):
    """An edge for `coat` with tongues between two heights."""
    rng = random.Random(seed)
    deep = [rng.uniform(0.35, 1) for _ in range(count)]

    def edge(a):
        u = (a / TAU % 1) * count
        i = int(u) % count
        return high - (high - low) * deep[i] * math.sin(math.pi * (u - int(u))) ** sharp
    return edge


def swirl(center, radius, high, color, bone='spine', turns=2.0, r=0.03, seg=12, outline=1.0):
    """A dollop of whipped cream."""
    x, y, z = center
    n = max(5, int(7 * turns))
    way = []
    for i in range(n + 1):
        t = i / n
        k = radius * (1 - t) ** 0.8 * 0.55
        way.append((x + k * math.cos(TAU * turns * t), y + k * math.sin(TAU * turns * t), z + high * t ** 1.15 * 0.85 + r * 0.4, max(0.003, r * (1.15 - t))))
    return tube(way, color, bone, seg, side=(0, 0, 1), steps=1, outline=outline)


# ---- movements ------------------------------------------------------------------------------------

def pulse(t, a, b, c, d):
    """0, up between a and b, down again between c and d."""
    return fade(t, a, b) * (1 - fade(t, c, d))


def flat(k):
    """The size of an upright bone pressed down (k above 0) or stretched (below 0)."""
    return 1 + 0.6 * k, 1 - k, 1 + 0.6 * k


def _legs(out, up, low, foot=0.0, spread=0.0):
    for s, k in (('L', 1), ('R', -1)):
        out[f'legUp{s}'], out[f'legLow{s}'], out[f'foot{s}'] = {'turn': (up, -spread * k, 0)}, {'turn': (low, 0, 0)}, {'turn': (foot, 0, 0)}


def attack(t):
    """Winds up and strikes forward with both arms."""
    wind, hit = pulse(t, 0, 0.3, 0.38, 0.5), pulse(t, 0.38, 0.5, 0.65, 1)
    out = people.idle(0)
    out['hips'] = {'move': (0, 0.05 * wind - 0.16 * hit, -0.03 * wind), 'turn': (-0.12 * wind + 0.22 * hit, 0, 0)}
    out['spine'] = {'turn': (-0.18 * wind + 0.3 * hit, 0, 0)}
    out['head'] = {'turn': (0.1 * wind - 0.3 * hit, 0, 0)}
    for s, k in (('L', 1), ('R', -1)):
        out[f'armUp{s}'] = {'turn': (-2.3 * wind - 1.25 * hit, 0.32 * k * (1 - hit), 0)}
        out[f'armLow{s}'] = {'turn': (-0.5 * wind - 0.25, 0.1 * k, 0)}
        out[f'legUp{s}'] = {'turn': ((-0.35 if k > 0 else 0.3) * hit - 0.2 * wind, 0, 0)}
        out[f'legLow{s}'] = {'turn': (0.35 * wind + 0.15 * hit, 0, 0)}
    return out


def hurt(t):
    """Knocked back, eyes shut, then shakes it off."""
    k, shake = pulse(t, 0, 0.15, 0.45, 1), math.sin(6 * math.pi * t) * (1 - t)
    out = people.idle(0)
    out['hips'] = {'move': (0, 0.1 * k, -0.02 * k), 'turn': (-0.22 * k, 0.06 * shake, 0)}
    out['spine'] = {'turn': (-0.15 * k, 0.08 * shake, 0)}
    out['head'] = {'turn': (-0.15 * k, 0, 0.3 * shake)}
    out['eyes'] = {'size': 1 - 0.85 * k}
    for s, m in (('L', 1), ('R', -1)):
        out[f'armUp{s}'] = {'turn': (-0.5 * k, (0.32 - 1.0 * k) * m, 0)}
        out[f'armLow{s}'] = {'turn': (-0.25 - 0.5 * k, 0.1 * m, 0)}
        out[f'legUp{s}'] = {'turn': (-0.3 * k * (m > 0), 0, 0)}
        out[f'legLow{s}'] = {'turn': (0.3 * k, 0, 0)}
    return out


def jump(t):
    """Crouches, flies up and lands with a bang."""
    low, air = pulse(t, 0, 0.18, 0.22, 0.3) + pulse(t, 0.66, 0.72, 0.76, 1), math.sin(math.pi * min(1, max(0, (t - 0.24) / 0.44)))
    out = people.idle(0)
    out['hips'] = {'move': (0, 0, 0.75 * air - 0.09 * low), 'turn': (0.12 * low, 0, 0)}
    out['spine'] = {'turn': (0.2 * low - 0.1 * air, 0, 0)}
    _legs(out, -0.7 * low - 0.9 * air, 1.3 * low + 1.1 * air, -0.6 * low + 0.2 * air, 0.12 * air)
    for s, k in (('L', 1), ('R', -1)):
        out[f'armUp{s}'] = {'turn': (0.5 * low, (0.32 - 1.7 * air) * k, 0)}
    return out


def raised(base, up=0.0, bend=0.0, only='LR', front=0.0):
    """The same movement with the arms lifted sideways."""
    def pose(t):
        out = base(t)
        for s, k in (('L', 1), ('R', -1)):
            if s in only:
                a, b = (out.get(f'{n}{s}', {}).get('turn', (0, 0, 0)) for n in ('armUp', 'armLow'))
                out[f'armUp{s}'] = {'turn': (a[0] * 0.5 - front, a[1] - up * k, a[2])}
                out[f'armLow{s}'] = {'turn': (b[0] * 0.5, b[1] - bend * k, b[2])}
        return out
    return pose


def waddle(t):
    """Short legs: the whole body rocks from foot to foot."""
    a = TAU * t
    s, c = math.sin(a), math.cos(a)
    out = {'hips': {'move': (0.02 * s, 0, 0.03 * abs(c)), 'turn': (0.04, 0.13 * s, -0.12 * c)}, 'head': {'turn': (0, -0.1 * s, 0.08 * c)}}
    for leg, k in (('L', 1), ('R', -1)):
        lift = max(0, -s * k)
        out[f'legUp{leg}'] = {'turn': (-0.55 * c * k * 0.8 - 0.25 * lift, -0.13 * s, 0)}
        out[f'legLow{leg}'] = {'turn': (0.45 * lift, 0, 0)}
        out[f'armUp{leg}'] = {'turn': (0.45 * c * k, (0.2 - 0.12 * s * k) * k, 0)}
        out[f'armLow{leg}'] = {'turn': (-0.3, 0, 0)}
    return out


BIPED = [('idle', 90, people.idle), ('walk', 24, people.walk), ('attack', 30, attack), ('hurt', 24, hurt)]
WADDLE = [('idle', 90, people.idle), ('walk', 24, waddle), ('attack', 30, attack), ('hurt', 24, hurt)]
JUMP = [('jump', 36, jump)]


def blob_idle(t):
    s = math.sin(TAU * t)
    return {'hips': {'size': flat(0.035 * s)}, 'head': {'turn': (0, 0.02 * math.sin(TAU * t + 1), 0)}, 'eyes': {'size': people.blink(t, 0.6)},
            **{f'armUp{a}': {'turn': (0, 0.08 * s * k, 0)} for a, k in (('L', 1), ('R', -1))}}


def blob_hop(t):
    """Presses down, hops, lands."""
    air = math.sin(math.pi * min(1, max(0, (t - 0.25) / 0.5)))
    low = pulse(t, 0, 0.15, 0.18, 0.3) + pulse(t, 0.7, 0.8, 0.82, 1)
    return {'hips': {'move': (0, 0, 0.2 * air), 'size': flat(0.17 * low - 0.1 * air), 'turn': (0.06 * low, 0, 0)}, 'head': {'turn': (0.08 * low - 0.08 * air, 0, 0)},
            **{f'armUp{a}': {'turn': (0, (0.2 * low - 0.5 * air) * k, 0)} for a, k in (('L', 1), ('R', -1))}}


def blob_attack(t):
    wind, hit = pulse(t, 0, 0.3, 0.38, 0.5), pulse(t, 0.38, 0.5, 0.62, 1)
    return {'hips': {'move': (0, 0.08 * wind - 0.28 * hit, 0.05 * hit), 'size': flat(0.16 * wind - 0.1 * hit), 'turn': (-0.2 * wind + 0.35 * hit, 0, 0)}, 'head': {'turn': (-0.1 * wind + 0.12 * hit, 0, 0)},
            **{f'armUp{a}': {'turn': (-1.6 * wind - 1.0 * hit, -0.5 * wind * k, 0)} for a, k in (('L', 1), ('R', -1))}}


def blob_hurt(t):
    k, shake = pulse(t, 0, 0.15, 0.4, 1), math.sin(6 * math.pi * t) * (1 - t)
    return {'hips': {'move': (0, 0.1 * k, 0), 'size': flat(0.2 * k * math.cos(5 * math.pi * t)), 'turn': (-0.2 * k, 0.12 * shake, 0)}, 'head': {'turn': (0, 0.1 * shake, 0)}, 'eyes': {'size': 1 - 0.85 * k},
            **{f'armUp{a}': {'turn': (0, -0.7 * k * m, 0)} for a, m in (('L', 1), ('R', -1))}}


def blob_jump(t):
    low, air = pulse(t, 0, 0.18, 0.22, 0.3) + 1.3 * pulse(t, 0.66, 0.72, 0.76, 1), math.sin(math.pi * min(1, max(0, (t - 0.24) / 0.44)))
    return {'hips': {'move': (0, 0, 0.8 * air), 'size': flat(0.22 * low - 0.14 * air)}, **{f'armUp{a}': {'turn': (0, (0.2 * low - 0.9 * air) * k, 0)} for a, k in (('L', 1), ('R', -1))}}


BLOB = [('idle', 60, blob_idle), ('walk', 24, blob_hop), ('attack', 30, blob_attack), ('hurt', 24, blob_hurt)]
BLOB_JUMP = [('jump', 36, blob_jump)]


def hover(base=0.0, bob=0.04, lean=0.0, arms=0.12):
    """Floats; a lean above 0 moves forward."""
    def pose(t):
        a = TAU * t
        s, c = math.sin(a), math.cos(a)
        out = {'hips': {'move': (0, 0, base + bob * s), 'turn': (lean + 0.02 * c, 0.05 * c, 0)}, 'head': {'turn': (-0.6 * lean, 0.03 * s, 0.06 * c)}, 'eyes': {'size': people.blink(t, 0.6)}}
        for n in range(1, 4):  # tails and strings follow late
            out[f'tail{n}'] = {'turn': (0.8 * lean + 0.12 * math.sin(a - n), 0.16 * math.sin(a - 0.9 * n), 0)}
        for side, k in (('L', 1), ('R', -1)):
            out[f'armUp{side}'] = {'turn': (0.6 * lean, arms * s * k, 0)}
            out[f'armLow{side}'] = {'turn': (0, arms * math.sin(a - 0.8) * k, 0)}
        return out
    return pose


def swoop(base=0.0):
    def pose(t):
        wind, hit = pulse(t, 0, 0.3, 0.38, 0.5), pulse(t, 0.38, 0.5, 0.65, 1)
        out = hover(base)(0)
        out['hips'] = {'move': (0, 0.1 * wind - 0.3 * hit, base + 0.1 * wind - 0.08 * hit), 'turn': (-0.25 * wind + 0.4 * hit, 0, 0)}
        for s, k in (('L', 1), ('R', -1)):
            out[f'armUp{s}'] = {'turn': (-1.4 * wind - 0.9 * hit, -0.7 * wind * k, 0)}
        return out
    return pose


def reel(base=0.0):
    def pose(t):
        k, shake = pulse(t, 0, 0.15, 0.4, 1), math.sin(6 * math.pi * t) * (1 - t)
        out = hover(base)(0)
        out['hips'] = {'move': (0, 0.14 * k, base - 0.06 * k), 'turn': (-0.3 * k, 0.25 * shake, 0)}
        out['eyes'] = {'size': 1 - 0.85 * k}
        return out
    return pose


# ---- movements of things that hold something, lean or wobble -------------------------------------------------

def plus(base, **extra):
    """The same movement with turns added: bone=(rx, ry, rz), or a function of t that gives it."""
    def pose(t):
        out = base(t)
        for bone, turn in extra.items():
            was = out.get(bone, {})
            turn = turn(t) if callable(turn) else turn
            out[bone] = {**was, 'turn': tuple(a + b for a, b in zip(was.get('turn', (0, 0, 0)), turn))}
        return out
    return pose


def aim(base, right=None, left=None, look=None):
    """The same movement with palms at a place, in arm lengths from the shoulder; look: how a held thing points."""
    def pose(t):
        out, s = base(t), 0.02 * math.sin(TAU * t)
        for side, at_ in (('R', right), ('L', left)):
            if at_:
                out[f'reach{side}'] = (at_[0], at_[1], at_[2] + s)
        if look:
            out['gripR'] = {'look': (look[0], look[1] + s, look[2])}
        return out
    return pose


def strike(rest, up, down, look, back, front, base=attack, side='R'):
    """Swings something long: the palm goes rest, up, down and the thing points look, back, front."""
    def pose(t):
        wind, hit = pulse(t, 0, 0.3, 0.38, 0.5), pulse(t, 0.38, 0.5, 0.65, 1)
        mix = lambda a, b, c: tuple(p * (1 - max(wind, hit)) + (q * wind + r * hit) / max(1e-6, wind + hit) * max(wind, hit) for p, q, r in zip(a, b, c))
        out = base(t)
        out[f'reach{side}'] = mix(rest, up, down)
        out[f'grip{side}'] = {'look': mix(look, back, front)}
        return out
    return pose


def each(change, clips, only=None):
    """Changes some movements of a list."""
    return [(n, f, change(m) if only is None or n in only else m) for n, f, m in clips]


def swapped(clips, **new):
    return [(n, f, new.get(n, m)) for n, f, m in clips]


# ---- four legs --------------------------------------------------------------------------------------

LEGS = {'FL': (0.1, -0.02), 'FR': (-0.1, -0.02), 'BL': (0.105, 0.33), 'BR': (-0.105, 0.33)}


def four_bones(high=0.28, head=(0, -0.05, 0.46), eyes=(-0.33, 0.64), tail=((0, 0.4, 0.42), (0, 0.52, 0.56), (0, 0.55, 0.78))):
    out = {'root': (None, (0, 0, 0), (0, 0, 0.1)), 'body': ('root', (0, 0.15, high), (0, 0.15, high + 0.15)), 'head': ('body', head, (0, head[1], head[2] + 0.35)),
           'eyes': ('head', (0, eyes[0], eyes[1]), (0, eyes[0], eyes[1] + 0.06)), 'tail1': ('body', tail[0], tail[1]), 'tail2': ('tail1', tail[1], tail[2])}
    for s, (x, y) in LEGS.items():
        out[f'leg{s}'] = ('body', (x, y, high), (x, y, high * 0.5))
        out[f'paw{s}'] = (f'leg{s}', (x, y, high * 0.5), (x, y, 0.03))
    return out


def leg_of(s, high=0.28):
    def bone(x, y, z):
        up, t = 1 - fade(z, high - 0.03, high + 0.06), 1 - fade(z, high * 0.5 - 0.04, high * 0.5 + 0.04)
        return {'body': 1 - up, f'leg{s}': up * (1 - t), f'paw{s}': up * t}
    return bone


def four_idle(t):
    s, w = math.sin(TAU * t), math.sin(3 * TAU * t)
    return {'body': {'size': (1, 1 + 0.015 * s, 1)}, 'head': {'turn': (-0.03 * s, 0.03 * s, 0.05 * math.sin(TAU * t + 1))}, 'eyes': {'size': people.blink(t, 0.6)}, 'tail1': {'turn': (0, 0.22 * w, 0)}, 'tail2': {'turn': (0, 0.22 * math.sin(3 * TAU * t - 0.8), 0)}}


def trot(t):
    a = TAU * t
    s, c = math.sin(a), math.cos(a)
    out = {'body': {'move': (0, 0, 0.035 * abs(c)), 'turn': (0.03 * math.sin(2 * a), 0.03 * s, 0)}, 'head': {'turn': (-0.05 * math.sin(2 * a), 0, 0)}, 'tail1': {'turn': (0.2, 0.2 * s, 0)}, 'tail2': {'turn': (0.1, 0.25 * math.sin(a - 0.8), 0)}}
    for leg, k in (('FL', 1), ('BR', 1), ('FR', -1), ('BL', -1)):
        swing_, lift = s * k, max(0, c * k)
        out[f'leg{leg}'] = {'turn': (-0.65 * swing_ - 0.25 * lift, 0, 0)}
        out[f'paw{leg}'] = {'turn': (0.8 * lift, 0, 0)}
    return out


def pounce(t):
    wind, hit = pulse(t, 0, 0.3, 0.38, 0.5), pulse(t, 0.38, 0.5, 0.65, 1)
    out = {'body': {'move': (0, 0.08 * wind - 0.25 * hit, -0.06 * wind + 0.12 * hit), 'turn': (0.18 * wind - 0.35 * hit, 0, 0)}, 'head': {'turn': (0.05 * wind + 0.3 * hit, 0, 0)}, 'tail1': {'turn': (-0.4 * wind + 0.4 * hit, 0, 0)}}
    for leg in LEGS:
        front = leg[0] == 'F'
        out[f'leg{leg}'] = {'turn': (((-0.9 if front else 0.7) * hit) - (0.5 if front else 0.35) * wind, 0, 0)}
        out[f'paw{leg}'] = {'turn': (0.6 * wind + (0.4 if front else 0.1) * hit, 0, 0)}
    return out


def four_hurt(t):
    k, shake = pulse(t, 0, 0.15, 0.45, 1), math.sin(6 * math.pi * t) * (1 - t)
    out = {'body': {'move': (0, 0.1 * k, -0.03 * k), 'turn': (-0.12 * k, 0.1 * shake, 0)}, 'head': {'turn': (0.2 * k, 0, 0.35 * shake)}, 'eyes': {'size': 1 - 0.85 * k}, 'tail1': {'turn': (0.7 * k, 0, 0)}}
    for leg in LEGS:
        out[f'leg{leg}'] = {'turn': (-0.3 * k, 0, 0)}
        out[f'paw{leg}'] = {'turn': (0.35 * k, 0, 0)}
    return out


FOUR = [('idle', 90, four_idle), ('walk', 20, trot), ('attack', 27, pounce), ('hurt', 24, four_hurt)]


# ---- six legs and two claws ----------------------------------------------------------------------------

def crab(base, pace=0, wide=0.0):
    def pose(t):
        out = base(t)
        for k, s in SIDES:
            for i in range(3):
                q = TAU * pace * t + math.pi * (i + (k < 0))
                out[f'crab{s}{i}'] = {'turn': (0.12 * math.sin(q) * bool(pace), 0.38 * math.cos(q) * bool(pace), 0), 'move': (0, 0, 0.03 * max(0, math.sin(q)) * bool(pace))}
            out[f'hand{s}'] = {'turn': (0, (0.2 + 0.2 * math.sin(2 * TAU * t)) * -k * (1 if pace else 0.5) + wide * k, 0)}
        return out
    return pose


def stand(t):
    s = math.sin(TAU * t)
    return {'hips': {'move': (0, 0, 0.01 * s), 'turn': (0, 0.02 * s, 0)}, 'eyes': {'size': people.blink(t, 0.6)}, **{f'armUp{a}': {'turn': (0, 0.07 * s * k, 0)} for k, a in SIDES}}


def scuttle(t):
    s = math.sin(TAU * t)
    return {'hips': {'move': (0.03 * s, 0, 0.02 * abs(math.cos(TAU * t))), 'turn': (0, 0.07 * s, 0)}, **{f'armUp{a}': {'turn': (0, 0.16 * s, 0)} for k, a in SIDES}}


def pinch(t):
    wind, hit = pulse(t, 0, 0.3, 0.38, 0.5), pulse(t, 0.38, 0.5, 0.65, 1)
    return {'hips': {'move': (0, 0.06 * wind - 0.2 * hit, 0), 'turn': (-0.12 * wind + 0.12 * hit, 0, 0)}, **{f'armUp{a}': {'turn': (-0.25 * wind + 0.95 * hit, 0.3 * wind * k - 0.1 * hit * k, 0)} for k, a in SIDES}}


def ouch(t):
    out = blob_hurt(t)
    out['hips'].pop('size')
    return out


CRAB = [('idle', 90, crab(stand)), ('walk', 24, crab(scuttle, 1)), ('attack', 30, crab(pinch, 2)), ('hurt', 24, crab(ouch, 2))]
