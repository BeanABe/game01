# Author: Vu Le Minh
"""What the bosses out of Japanese tales and kitchens share: wave prints, curls of cloud and mane, glazes, and rolling."""
import numpy as np
import people
from creatures import *  # noqa: F403
from kit import box, can, hoop, prism, smooth_path
from monsters_evening import ball, bell, blush, brush, dots, lifted, mix, rope, seal, shut, smile, tassel, tones
from monsters_rain import held, island
from monsters_school import small

INK = '#2f2a48'
CREAM, CREAM_DARK = '#f6e6cf', '#e3cba9'
at_front = lambda front: (lambda u, v: Vector((u, front(u, v), v)))  # a front as a surface for brush and seal


def lathe(points, color, bone='spine', depth=1.0, seg=64, steps=5, outline=1.0):
    """Something turned: smooth through (height, radius). Gives the part, its rows and the radius at a height."""
    rows = [(float(z), 0, 0, float(max(0.004, r)), float(max(0.004, r)) * depth) for z, r in smooth_path([(z, r) for z, r in points], steps)]
    zs, rs = [r[0] for r in rows], [r[3] for r in rows]
    top = zs.index(max(zs)) + 1
    return loft(rows, color, bone, seg=seg, outline=outline), rows[:top], lambda z: float(np.interp(z, zs[:top], rs[:top]))


def round_about(radius, depth=1.0):
    """The surface of something turned, for a print all around it: angle from the front in radians, height."""
    return lambda a, z: Vector((radius(z) * math.sin(a), -radius(z) * depth * math.cos(a), z))


def seigaiha(place, waves, R, bone, dark=None, light=CREAM, rings=(0.9, 0.62, 0.34), w=0.075, core=(0, 0, 0.4), low=-9.0, lift=0.004, wide=1.0, wrap=0.0):
    """The old print of waves: (u, v) of every fan, the hindmost first; each one hides what lies behind it.
    wide is how much u a metre along the skin takes, wrap how much u once around is; nothing is drawn below v = low."""
    parts, n = [], 22
    apart = lambda d: abs((d + wrap / 2) % wrap - wrap / 2) if wrap else abs(d)
    hidden = lambda i, u, v: any(math.hypot(apart(u - a) / wide, v - b) < R * 0.985 for a, b in waves[i + 1:])
    if dark:
        for u, v in waves:
            rim = [(wide * R * math.cos(TAU * i / 26), max(low - v, R * math.sin(TAU * i / 26))) for i in range(26)]
            parts.append(seal(place, (u, v), rim, dark, bone, lift * 0.6, 3, core))
    for i, (u, v) in enumerate(waves):
        for q in rings:
            run = []
            for j in range(n + 1):
                a = math.pi * (-0.12 + 1.24 * j / n)
                p = (u + wide * R * q * math.cos(a), v + R * q * math.sin(a), R * w)
                if p[1] > low and not hidden(i, p[0], p[1]):
                    run.append(p)
                    if j < n:
                        continue
                if len(run) > 2:
                    parts.append(_stroke(place, run, light, bone, lift, core, wide))
                run = []
    return parts


def _stroke(place, way, color, bone, lift, core, wide=1.0):
    """brush for a surface whose u is not in metres."""
    pts = [(u / wide, v, w) for u, v, w in way]
    return brush(lambda u, v: place(u * wide, v), pts, color, bone, lift, 1, core)


def curl(p, n, r, color, ink, bone, thick=0.55, turns=1.55, flip=1, start=0.6, w=0.06, outline=1.0, seg=22):
    """A round tuft of cloud, mane or hair with a snail line on it."""
    n = Vector(n).normalized()
    u = Vector((0, 0, 1)).cross(n)
    u = (u if u.length > 1e-3 else Vector((1, 0, 0))).normalized()
    v, p = n.cross(u), Vector(p)
    parts = [dab(p, n, (r, r, r * thick), color, bone, outline, seg, 12)]
    way, m = [], int(11 * turns) + 2
    for i in range(m):
        t = i / (m - 1)
        k, a = 0.1 + 0.8 * t, start + flip * TAU * turns * (1 - t)
        a_, b_ = k * math.cos(a), k * math.sin(a)
        way.append((*(p + (u * a_ + v * b_) * r + n * r * thick * math.sqrt(max(0.02, 1 - k * k))), r * w * (0.55 + 0.6 * math.sin(math.pi * min(1, 0.15 + t * 0.9)))))
    parts.append(tube(way, ink, bone, 6, steps=1, outline=0))
    return parts


def mantle(surface, edge, top, color, bone, lift=0.018, seg=72, rows=8, core=(0, 0, 0.5), outline=1.0, end=None):
    """A thick skin over the upper part of something round, from edge(a) up to its pole at v = top.
    surface(a, v): a in radians round it, v upward. With end below top the skin stops there (a band)."""
    seg = kit._less(seg)
    e, rings = 0.01, []

    def out(a, v, up):
        p = Vector(surface(a, v))
        span = (top - edge(0)) * 0.01
        m = min(v, top - 3 * span)
        n = (Vector(surface(a + e, m)) - Vector(surface(a - e, m))).cross(Vector(surface(a, m + span)) - Vector(surface(a, m - span)))
        n = n.normalized() if n.length > 1e-12 else Vector((0, 0, 1))
        return tuple(p + (n if n.dot(p - Vector(core)) > 0 else -n) * up)
    last = end if end is not None else top
    steps = [(0, -0.8), (0, 0.45), (0.025, 1.0)] + [(0.025 + 0.95 * (i / rows), 1.0) for i in range(1, rows + 1)]
    if end is not None:
        steps += [(1, 0.45), (1, -0.8)]
    for q, up in steps:
        rings.append([out(TAU * i / seg, edge(TAU * i / seg) + (last - edge(TAU * i / seg)) * q, up * lift) for i in range(seg)])
    mid = lambda ring: tuple(sum(p[k] for p in ring) / seg for k in range(3))
    pole = Vector(surface(0, top)) + Vector((0, 0, lift)) if end is None else mid(rings[-1])
    return Part(*kit._rings(rings, mid(rings[0]), tuple(pole)), color, bone, outline)


def tongues(count, low, high, seed=0, sharp=1.4, turn=0.0, least=0.45, soft=False):
    """An edge for `mantle`: runs down to `low` in tongues between notches at `high`; soft ones have round notches."""
    rng = random.Random(seed)
    deep = [rng.uniform(least, 1) for _ in range(count)]

    def edge(a):
        u = ((a + turn) / TAU % 1) * count
        i = int(u) % count
        w = math.sin(math.pi * (u - int(u)))
        return high - (high - low) * deep[i] * (w * w if soft else w ** sharp)
    return edge


def twine(way, r, color, dark, bone, turns=9, closed=False, seg=16, steps=8):
    """A smooth cord with the lines of its twist painted on."""
    pts = smooth_path([(*p, 0) for p in way], steps)[:, :3]
    n, tan = len(pts), np.gradient(pts, axis=0)
    parts = [tube([(*p, r) for p in pts], color, bone, seg, steps=0, side=(0, 0, 1))]
    for k in (0, 1):
        spin = []
        for i, (p, t) in enumerate(zip(pts, tan)):
            t = Vector(t).normalized()
            u = Vector((0, 0, 1)) - t * t.z
            u = (u if u.length > 0.15 else t.orthogonal()).normalized()
            v, a = t.cross(u), TAU * turns * i / (n - 1) + math.pi * k
            spin.append((*(Vector(p) + (u * math.cos(a) + v * math.sin(a)) * r * 0.97), r * 0.13))
        parts.append(tube(spin, dark, bone, 6, steps=0, outline=0))
    return parts


def slab(rim, hub, y0, y1, color, bone, puff=0.35, outline=1.0, soft=0.02):
    """A flat thing with any edge that can be seen from its hub: (x, z) points, pushed from y0 to y1, a little pillowed."""
    n, mid, half = len(rim), (y0 + y1) / 2, (y1 - y0) / 2
    rings = []
    for q, h in ((0.45, 1.0), (0.8, 0.96), (None, 0.78), (1.0, 0.25), (1.0, -0.25), (None, -0.78), (0.8, -0.96), (0.45, -1.0)):
        ring = []
        for x, z in rim:
            dx, dz = x - hub[0], z - hub[1]
            k = q if q is not None else max(0.8, 1 - soft * 0.45 / max(1e-6, math.hypot(dx, dz)))
            ring.append((hub[0] + dx * k, mid - half * h, hub[1] + dz * k))
        rings.append(ring)
    return Part(*kit._rings(rings, (hub[0], mid - half * (1 + puff), hub[1]), (hub[0], mid + half * (1 + puff), hub[1])), color, bone, outline)


def smirk(front, w, z, deep, r=0.0075, tongue=0.6, bone='spine', inside='#9c3f46', pink='#f08d86', color=INK, lift=0.004):
    """An open laughing mouth, flat on top and round below."""
    low = lambda u: z - deep * max(0.0, 1 - abs(u) ** 2.5) ** 0.52
    return grin(front, -w, w, lambda u: z - 0.004 * u * u, low, inside, (pink, deep * tongue), bone, lift, r, color, 33)


def plain_eyes(front, x, z, w, h, color='#46302e', glow='#7a5040', bone='eyes', lift=0.004, cx=0.0):
    """Quiet dark eyes, a little lighter below."""
    out = []
    for k in (1, -1):
        out += [patch((cx + x * k, z), oval(w, h), front, color, bone, lift, 4, 30), patch((cx + x * k, z - h * 0.3), oval(w * 0.6, h * 0.5), front, glow, bone, lift * 1.7, 3, 20)]
    return out


def bow_loops(at, r, w, colors, bone, turns=5, drop=0.8):
    """Two loops of cord at a point on the front."""
    x, y, z = at
    out = []
    for k in (1, -1):
        out += rope([(x, y, z), (x + 0.5 * r * k, y - 0.012, z + 0.42 * r), (x + 1.05 * r * k, y - 0.006, z + 0.3 * r), (x + 1.1 * r * k, y, z - 0.12 * r * drop), (x + 0.6 * r * k, y - 0.006, z - 0.3 * r * drop), (x, y, z - 0.03)], w, colors, bone, turns)
    return out


def stubs(rig, color, r=(0.1, 0.12, 0.05), leg=0.06, high=None, seg=24, y=-0.03, p=2.3):
    """Two short legs with round feet."""
    out = []
    for k, s in SIDES:
        x = rig.leg_x * k
        out += [tube([(x, 0, high or rig.hip + 0.05, leg), (x, 0, rig.ankle, leg * 1.02)], color, rig.leg_bone(s), 18, steps=2), blob((x, y, r[2] * 0.85), r, color, f'foot{s}', p, seg, 14).bend(on_floor)]
    return out


# ---- movements ----------------------------------------------------------------------------------------------------------

def tumble(cz, tuck=(), wide=1.0, sink=0.0):
    """Rolls forward like a ball whose middle is at cz; the bones in `tuck` are pulled in."""
    def pose(t):
        a = TAU * t
        out = {'hips': {'turn': (a, 0, 0), 'move': (0, cz * math.sin(a), cz * (1 - math.cos(a)) * wide - sink)}}
        for b in tuck:
            out[b] = {'size': (0.35, 0.35, 0.35)}
        return out
    return pose


def about_hip(move, hip):
    """tumble turns about the ground; for a skeleton whose hips are at `hip` the way is a little shorter."""
    def pose(t):
        out, a = move(t), TAU * t
        x, y, z = out['hips']['move']
        out['hips']['move'] = (x, y - hip * math.sin(a), z - hip * (1 - math.cos(a)))
        return out
    return pose


def late(move, waves=1.0, **sway):
    """Adds the late swing of what hangs or sticks out: bone=(forward, sideways, delay)."""
    def pose(t):
        out = move(t)
        for b, (f, s, d) in sway.items():
            a = TAU * waves * t - d
            was = out.get(b, {})
            turn = was.get('turn', (0, 0, 0))
            out[b] = {**was, 'turn': (turn[0] + f * math.sin(a), turn[1] + s * math.cos(a), turn[2])}
        return out
    return pose


def lively(clips, much=(0.6, 1.4, 1.6, 1.8, 1.5), **sway):
    """`late` for a whole list: livelier while it moves."""
    how = dict(zip(('idle', 'walk', 'attack', 'hurt', 'jump'), much))
    return [(n, f, late(m, 2 if n == 'walk' else 1, **{b: (v[0] * how.get(n, 0), v[1] * how.get(n, 0), v[2]) for b, v in sway.items()}) if n in how else m) for n, f, m in clips]


def calm(clips, k=0.6):
    """Big things move with weight."""
    return [(n, f, people._sized(m, k)) for n, f, m in clips]


STEADY = calm(WADDLE, 0.6) + JUMP
