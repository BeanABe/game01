# Author: Vu Le Minh
"""Visitors of the rainy day: ten water spirits out of Japanese folk tales, and the boss, the water dragon Aqua-Doragon."""
import people
from creatures import *  # noqa: F403
from kit import box, can, hoop, prism
from monsters_school import small

FOAM, PALE, WATER, DEEP, WET = '#f0fafe', '#c4e8f7', '#93d0ee', '#62b2de', '#c9ecfb'
STRAW, STRAW_LINE, STRAW_IN, STRAW_RIM = '#dcb76f', '#b58c4b', '#a37a41', '#cda25a'
WOOD, WOOD_DARK = '#a8764a', '#6f4a30'


# ---- water and straw ------------------------------------------------------------------------------------------

def tear(at, r, color=WATER, bone='root', turn=(0, 0, 0), long=1.0, outline=0.8, seg=18):
    """A drop of water, its tip upward."""
    shape = [(-1, 0.05), (-0.85, 0.53), (-0.5, 0.87), (0, 1), (0.45, 0.87), (0.9, 0.6), (1.4, 0.3), (1.85, 0.07)]
    drop = [loft([(r * z * (long if z > 0 else 1), 0, 0, r * w, r * w) for z, w in shape], color, bone, seg=seg, outline=outline)]
    drop.append(dab((-r * 0.45, -r * 0.82, r * 0.2), (-0.45, -0.85, 0.2), (r * 0.16, r * 0.3, r * 0.08), FOAM, bone, seg=10, rows=6))
    return [p.turn(*turn).move(*at) for p in drop]


def splash(r, high=0.15, count=9, bone='root', seed=1, drops=5, middle=(0, 0)):
    """A crown of water around something that comes out of it."""
    rng = random.Random(seed)
    x, y = middle
    wavy = [1 + 0.05 * math.sin(3 * TAU * i / 40 + seed) + 0.03 * math.sin(7 * TAU * i / 40) for i in range(40)]
    ring = lambda k, z, w: [(x + r * k * wavy[i] * math.cos(TAU * i / 40), y + r * k * wavy[i] * math.sin(TAU * i / 40), z, w) for i in range(40)]
    parts = [tube(ring(1.0, 0.03, 0.05), WATER, bone, 14, side=(0, 0, 1), steps=0, closed=True).bend(on_floor), tube(ring(1.24, 0.004, 0.028), PALE, bone, 10, 0.5, (0, 0, 1), 0, closed=True, outline=0.7).bend(on_floor)]
    parts.append(tube(ring(1.03, 0.073, 0.011), FOAM, bone, 6, side=(0, 0, 1), steps=0, closed=True, outline=0))
    for i in range(count):
        a = TAU * (i + rng.uniform(-0.2, 0.2)) / count - math.pi / 2 + 0.35
        h, c, s = high * rng.uniform(0.65, 1.15), math.cos(a), math.sin(a)
        way = lambda k, z, w: (x + r * k * c, y + r * k * s, z, w)
        parts.append(tube([way(0.98, 0.02, 0.052), way(1.05, 0.05 + h * 0.4, 0.034), way(1.16, 0.05 + h * 0.85, 0.018), way(1.27, 0.05 + h, 0.022)], WATER, bone, 12, steps=4).bend(on_floor))
        parts.append(tube([way(1.055, 0.06, 0.002), way(1.105, 0.05 + h * 0.4, 0.009), way(1.19, 0.05 + h * 0.8, 0.002)], FOAM, bone, 6, steps=2, outline=0))
    for i in range(drops):
        a = TAU * (i + 0.5) / drops + rng.uniform(-0.3, 0.3)
        parts += tear((x + r * 1.33 * math.cos(a), y + r * 1.33 * math.sin(a), high * rng.uniform(0.95, 1.6)), 0.019 + 0.008 * rng.random(), PALE, bone, (0, 0.6 * math.cos(a), 0), outline=0.7, seg=12)
    return parts


def puddle(r, deep=0.85, bone='root', seed=0):
    """Water on the ground."""
    edge = lambda a: 1 + 0.07 * math.sin(3 * a + seed) + 0.05 * math.sin(5 * a + 2 * seed + 1)
    out = []
    for k, z0, z1, color, line_ in ((1.0, 0.0, 0.014, WATER, 0.8), (0.9, 0.006, 0.0165, PALE, 0.0), (0.72, 0.01, 0.019, WATER, 0.0), (0.6, 0.012, 0.0215, DEEP, 0.0)):
        out.append(can(0, 0, z0, z1, r * k, r * k, color, bone, 0.005, 52, line_).bend(lambda x, y, z: (x * edge(math.atan2(y, x)), y * deep * edge(math.atan2(y, x)), z)))
    return out


def straw_hat(z, R, H, bone='head', tilt=(0, 0, 0), y=0.0):
    """A wide hat plaited of straw, hollow below; z is the height of its rim."""
    r = lambda t: R * (t ** 1.08)
    top = lambda t: z + H * (1 - t)
    thick = 0.03

    def tone(a, b, c):
        t = 1 - (c - z) / H
        return STRAW_IN if math.hypot(a, b) < r(max(0.001, min(1, t))) - thick * R / H * 0.45 else STRAW
    rows = [(top(t) - thick, 0, 0, r(t) * 0.99, r(t) * 0.99) for t in (0.08, 0.35, 0.65, 0.9, 0.985)] + [(top(t), 0, 0, r(t), r(t)) for t in (1.0, 0.9, 0.7, 0.5, 0.3, 0.15, 0.06)]
    parts = [loft(rows, tone, bone, seg=60)]
    for way in (1, -1):
        for i in range(15):
            a = TAU * i / 15
            pts = [(r(t) * math.cos(a + way * 1.0 * t), r(t) * math.sin(a + way * 1.0 * t), top(t) + 0.0015, 0.0032) for t in (0.1, 0.32, 0.55, 0.78, 0.985)]
            parts.append(tube(pts, STRAW_LINE, bone, 6, steps=2, outline=0))
    parts.append(hoop((0, 0, z - 0.004), R * 0.995, 0.014, STRAW_RIM, bone, seg=48))
    parts.append(blob((0, 0, z + H * 0.965), (R * 0.1, R * 0.1, H * 0.07), STRAW_RIM, bone, seg=16, rows=8))
    return [p.turn(*tilt, about=(0, 0, z)).move(0, y, 0) for p in parts]


def fin(base, spokes, color, edge, bone, thick=0.012, notch=0.76, k=1, w=0.012, turn=0.0):
    """A webbed fan: spokes (degrees from the side upward, length) with skin between them. k=-1 mirrors it."""
    bx, by, bz = base
    at_ = lambda a, l: (l * math.cos(math.radians(a)), l * math.sin(math.radians(a)))
    pts = [at_(spokes[0][0] - 25, 0.02)]
    for i, (a, l) in enumerate(spokes):
        if i:
            b, m = spokes[i - 1]
            pts.append(at_((a + b) / 2, (l + m) / 2 * notch))
        pts.append(at_(a, l))
    pts.append(at_(spokes[-1][0] + 25, 0.02))
    skin_ = [(x * k, z) for x, z in pts]
    parts = [prism(skin_ if k > 0 else skin_[::-1], -thick / 2, thick / 2, color, bone, 0.006)]
    for i, (a, l) in enumerate(spokes):
        x, z = at_(a, l)
        first = i in (0, len(spokes) - 1)
        parts.append(tube([(0, 0, 0, w * 1.25), (x * k * 0.55, 0, z * 0.55, w), (x * k * 0.97, 0, z * 0.97, w * 0.45)], edge, bone, 8, steps=2, outline=0.8 if first else 0.0))
    return [p.turn(0, 0, turn * k).move(bx, by, bz) for p in parts]


def sectors(part, rows, seg, pick, color):
    """Another color for some of the long stripes of a tube; pick(sin, cos) of the angle round it, cos toward `side`."""
    n = kit._less(seg)
    for i in range(len(part.faces)):
        a = TAU * (i % n + 0.5) / n
        if pick(math.sin(a), math.cos(a)):
            part.colors[i] = color
    return part


def island(place, u0, v0, du, dv, color, bone, seed=0, rough=0.22, lift=0.004, rows=4, seg=30):
    """A patch with a soft, uneven edge on any surface place(u, v)."""
    def at_(u, v):
        p, a, b = (Vector(place(*q)) for q in ((u, v), (u + 0.01, v), (u, v + 0.01)))
        n = (a - p).cross(b - p).normalized()
        n = n if n.x * p.x + n.y * p.y > 0 else -n
        return p + n * lift, n
    verts, normals = [], []
    for r_, m in [(0, 1)] + [(j / rows, seg) for j in range(1, rows + 1)]:
        for i in range(m):
            a = TAU * i / seg
            k = r_ * (1 + rough * (math.sin(2 * a + seed) + 0.7 * math.sin(3 * a + 2.1 * seed) + 0.5 * math.sin(5 * a + seed * 1.3)))
            p, n = at_(u0 + du * k * math.cos(a), v0 + dv * k * math.sin(a))
            verts.append(tuple(p))
            normals.append(n)
    faces = [(0, 1 + i, 1 + (i + 1) % seg) for i in range(seg)]
    faces += [(1 + (j - 1) * seg + i, 1 + j * seg + i, 1 + j * seg + (i + 1) % seg, 1 + (j - 1) * seg + (i + 1) % seg) for j in range(1, rows) for i in range(seg)]
    a, b, c = (Vector(verts[i]) for i in faces[0])
    if (b - a).cross(c - a).dot(normals[0]) < 0:
        faces = [f[::-1] for f in faces]
    part = Part(verts, faces, color, bone, 0.0)
    part.open = True
    return part


def spots(center, radius, places, color, bone, size=0.016):
    return [dab_on(center, radius, a, e, (size * k, size * k * 0.85, 0.004), color, bone, seg=12, rows=6) for a, e, k in places]


def blush(front, x, z, color='#f4a48c', w=0.034, h=0.022, bone='head', lift=0.003):
    return [patch((x * k, z), oval(w, h), front, color, bone, lift) for k in (1, -1)]


def held(move, **places):
    """The same movement with palms at a place and held things pointing somewhere: R=(palm, look), L=(palm, look)."""
    def pose(t):
        out, s = move(t), 0.02 * math.sin(TAU * t)
        for side, (palm, look) in places.items():
            out[f'reach{side}'] = (palm[0], palm[1], palm[2] + s)
            if look:
                out[f'grip{side}'] = {'look': look}
        return out
    return pose


# ---- kappa ----------------------------------------------------------------------------------------------------------

def kappa():
    green, dark, belly = '#7bcba8', '#4f9f80', '#cdebb9'
    leaf, leaf_dark = '#3f8f58', '#2f7046'
    rig = Rig(hip=0.2, leg_x=0.105, ankle=0.06, shoulder=(0.16, 0.45), arm=0.27, neck=0.49, top=0.98, eyes=(-0.2, 0.74))
    c, r = (0, 0, 0.695), (0.222, 0.2, 0.2)
    front = skin(c, r, 2.25)
    head = [blob(c, r, green, 'head', 2.25, 38, 24)] + spots(c, r, ((-62, 8, 1), (-70, -6, 0.6), (-54, -2, 0.5), (66, 14, 0.8), (76, 2, 0.6), (160, 20, 1.1), (190, 0, 0.8)), dark, 'head')
    for k in (1, -1):
        head.append(patch((0.128 * k, 0.632), oval(0.032, 0.02), front, '#f3a38b', 'head', 0.003))
    face = eyes(front, 0.098, 0.732, 0.05, 0.053, DARK, (0.021, 0.025), look=(0.006, 0.002), rim=0.008)
    fy = front(0, 0.65)
    beak = [blob((0, fy - 0.012, 0.645), (0.068, 0.05, 0.03), '#7a2f2a', 'head', seg=26, rows=12, outline=0.6), blob((0, fy - 0.022, 0.634), (0.038, 0.04, 0.016), '#f08379', 'head', seg=18, rows=8, outline=0)]
    raised_ = lambda x, y, z: (x, y, z + 0.034 * (1 - min(1, abs(x) / 0.075) ** 1.6) - 0.012 * fade(-(y - fy), 0.02, 0.07))
    beak += [blob((0, fy - 0.022, 0.659), (0.09, 0.062, 0.017), '#f4bb3f', 'head', seg=30, rows=12).bend(raised_), blob((0, fy - 0.014, 0.614), (0.062, 0.052, 0.014), '#e9a62f', 'head', seg=26, rows=10).bend(lambda x, y, z: (x, y, z + 0.16 * abs(x) ** 1.3))]
    beak += [dab((0.02 * k, fy - 0.052, 0.697), (0.2 * k, -1, 0.6), (0.004, 0.006, 0.003), '#a8641f', 'head', seg=8, rows=6) for k in (1, -1)]
    top = 0.887
    crown_ = [can(0, 0, top - 0.035, top + 0.014, 0.165, 0.16, leaf, 'head', 0.01, 44)]
    n = 13
    for i in range(n):
        a = TAU * i / n + 0.12
        u = Vector((math.sin(a), -math.cos(a), 0))
        l = 1 + 0.12 * math.sin(i * 2.3)
        pts = [(u.x * q, u.y * q, z, w) for q, z, w in ((0.12, top, 0.036), (0.185, top - 0.012, 0.042), (0.218 + 0.012 * l, top - 0.036, 0.03), (0.25 + 0.02 * l, top - 0.07 * l, 0.003))]
        crown_.append(tube([(x * 1.03, y * 0.95, z, w) for x, y, z, w in pts], (leaf, leaf_dark)[i % 2], 'head', 12, 0.35, side=(-u.y, u.x, 0), steps=4))
    crown_ += [hoop((0, 0, top + 0.012), (0.142, 0.134), 0.014, leaf_dark, 'head', seg=40), can(0, 0, top - 0.005, top + 0.016, 0.134, 0.126, WATER, 'head', 0.003, 40, 0), can(0, 0, top + 0.005, top + 0.0185, 0.1, 0.094, PALE, 'head', 0.003, 36, 0), can(0.02, 0, top + 0.01, top + 0.021, 0.062, 0.056, WATER, 'head', 0.003, 30, 0)]
    water = [tube([(0.03, -0.02, top + 0.005, 0.045), (0.045, -0.02, top + 0.05, 0.026), (0.075, -0.025, top + 0.095, 0.014), (0.1, -0.025, top + 0.11, 0.016)], WATER, 'splash', 12, steps=4), tube([(-0.005, -0.03, top + 0.005, 0.03), (-0.018, -0.035, top + 0.045, 0.014), (-0.035, -0.04, top + 0.065, 0.015)], WATER, 'splash', 10, steps=3)]
    water += tear((0.135, -0.03, top + 0.15), 0.017, PALE, 'splash', (0, 0.5, 0)) + tear((0.175, -0.02, top + 0.105), 0.013, PALE, 'splash', (0, 0.9, 0)) + tear((0.06, -0.03, top + 0.165), 0.011, PALE, 'splash', (0, 0.2, 0))
    rows = [(0.12, 0, 0, 0.09, 0.08), (0.135, 0, 0, 0.145, 0.13), (0.2, 0, 0, 0.18, 0.16), (0.3, 0, 0, 0.183, 0.163), (0.4, 0, 0, 0.165, 0.147), (0.48, 0, 0, 0.13, 0.115), (0.54, 0, 0, 0.09, 0.08)]
    fb = front_of(rows)
    body = [loft(rows, green, 'spine', seg=40), patch((0, 0.31), oval(0.125, 0.15, 2.2), fb, belly, 'spine', 0.004, 6, 40), line([(-0.008, 0.268, 0.003), (0.002, 0.26, 0.0045), (0.012, 0.268, 0.003)], fb, '#7fae7a', 'spine', 0.006)]
    sc, sr = (0, 0.135, 0.335), (0.225, 0.115, 0.215)
    shell = [blob(sc, sr, '#96643f', 'spine', 2.1, 40, 22), blob((0, 0.105, 0.335), (0.24, 0.05, 0.23), '#cf9f6a', 'spine', 2.1, 40, 14)]
    for a, e in ((180, 0), (180, 48), (180, -48), (132, 24), (228, 24), (132, -24), (228, -24)):
        shell.append(dab_on(sc, sr, a, e, (0.064, 0.056, 0.016), '#7c4f33', 'spine', outline=0.5, p=2.6, seg=14, rows=8))
        shell.append(dab_on(sc, sr, a, e, (0.046, 0.04, 0.012), '#a9744a', 'spine', 0.009, p=2.6, seg=14, rows=8))
    arms = rig.arms(green, ((-0.12, 0.05), (0.3, 0.05), (0.65, 0.046), (0.95, 0.04)))
    legs = rig.leg_tubes(green, 0.24, 0.05, 0.075, 0.06)
    for k, s in SIDES:
        arms += fingers(k, s, rig, green, 0.021, 0.036, 3)
        x = rig.leg_x * k
        legs.append(blob((x, -0.02, 0.034), (0.062, 0.075, 0.036), green, f'foot{s}', 2.2, 20, 10).bend(on_floor))
        for d in (-1, 0, 1):
            legs.append(tube([(x + d * 0.022, -0.05, 0.026, 0.026), (x + d * 0.045, -0.108 + 0.012 * abs(d), 0.02, 0.019), (x + d * 0.05, -0.128 + 0.014 * abs(d), 0.014, 0.01)], green, f'foot{s}', 10, 0.8, steps=2).bend(on_floor))
        legs.append(line([(x - 0.018, 0.115, 0.003), (x, 0.109, 0.004), (x + 0.018, 0.115, 0.003)], wall(-0.064), dark, f'legLow{s}', 0.0))
    x, y, z = rig.along(1, 1.05)
    cuc = [tube([(x - 0.012, y, z - 0.13, 0.022), (x + 0.003, y, z - 0.09, 0.034), (x + 0.008, y, z, 0.036), (x + 0.002, y, z + 0.1, 0.034), (x - 0.016, y, z + 0.145, 0.02)], '#4c9a3f', 'gripL', 16, steps=4), tube([(x - 0.016, y, z + 0.15, 0.009), (x - 0.02, y, z + 0.195, 0.008)], '#2f7046', 'gripL', 8, steps=1)]
    rng = random.Random(3)
    for i in range(16):
        a, h = rng.uniform(-1.5, 1.5) - 0.2, -0.1 + 0.23 * i / 15
        cuc.append(dab((x + 0.005 + 0.0345 * math.sin(a), y - 0.0345 * math.cos(a), z + h), (math.sin(a), -math.cos(a), 0), (0.0055, 0.0055, 0.004), '#8ccf6b', 'gripL', seg=8, rows=6))
    grip, look = (0.52, -0.5, 0.05), (0.1, 0.15, 0)
    bob = lambda m: (lambda t: {**m(t), 'splash': {'size': flat(-0.12 * math.sin(2 * TAU * t))}})
    clips = [(n_, f, bob(held(m, L=(grip, look)))) for n_, f, m in small(WADDLE)]
    clips = swapped(clips, attack=bob(strike(grip, (0.35, 0.15, 0.85), (0.0, -0.95, 0.0), look, (-0.7, 0.1, 0), (1.5, 0.1, 0), people._sized(attack, 0.6), 'L')))
    bones = one_body(rig, 'L', eyes=('head', (0, -0.2, 0.74), (0, -0.2, 0.8)), splash=('head', (0.03, 0, top + 0.01), (0.03, 0, top + 0.1)))
    return {'Body': body, 'Head': head, 'Face': face, 'Beak': beak, 'Dish': crown_, 'Water': water, 'Shell': shell, 'Arms': arms, 'Legs': legs, 'Cucumber': cuc}, bones, clips, None


# ---- the rain boy --------------------------------------------------------------------------------------------------------

def geta(x, bone, y=-0.02, size=1.0, turn=0.0):
    """A wooden sandal with two teeth; the foot stands at 0.058 times size."""
    w, d = 0.05 * size, 0.098 * size
    parts = [box((x, y, 0.047 * size), (w * 2, d * 2, 0.022 * size), WOOD, bone, 0.008)]
    parts += [box((x, y + e * size, 0.019 * size), (w * 1.9, 0.03 * size, 0.038 * size), WOOD_DARK, bone, 0.006) for e in (-0.045, 0.05)]
    for k in (1, -1):
        parts.append(tube([(x, y - 0.062 * size, 0.062 * size, 0.008 * size), (x + 0.03 * k * size, y - 0.03 * size, 0.1 * size, 0.011 * size), (x + 0.05 * k * size, y + 0.02 * size, 0.064 * size, 0.009 * size)], '#5a3a2a', bone, 8, steps=3, outline=0.6))
    return [p.turn(0, 0, turn, about=(x, 0, 0)) for p in parts]


def rainboy():
    skin_, inner, hair = '#f6c79a', '#e9a878', '#2f2523'
    blue, dark, sash = '#5b8dc4', '#3a679a', '#f0cd62'
    F = people.face_y
    head = people.head(skin_, inner)
    face = eyes(F, 0.076, 0.878, 0.034, 0.04, DARK, (0.021, 0.029), look=(0.004, 0.0), rim=0.006)
    face += frown(F, 0.045, 0.946, 0.108, 0.95, 0.0085, hair, lift=0.004)
    face.append(line([(-0.045, 0.8, 0.003), (-0.022, 0.786, 0.0052), (0, 0.782, 0.0056), (0.022, 0.786, 0.0052), (0.045, 0.8, 0.003)], F, DARK, 'mouth', 0.003))
    face += blush(F, 0.107, 0.817, '#f5a284', 0.029, 0.021)
    for k in (1, -1):
        face += [patch((x * k, z), oval(0.0036, 0.0036), F, '#c9764c', 'head', 0.006, 2, 8) for x, z in ((0.095, 0.827), (0.11, 0.82), (0.103, 0.808), (0.033, 0.845), (0.022, 0.852))]
    hair_ = people.hair_short(hair, True) + people.fringe(hair, ((-0.125, -0.2, 1.3), (-0.095, 0.3, 1.8), (-0.06, -0.25, 1.9), (-0.022, 0.3, 1.6), (0.02, -0.3, 1.9), (0.055, 0.25, 1.6), (0.09, -0.2, 1.9), (0.125, 0.2, 1.4)), 0.034, 1.0, 0.021)
    hat = straw_hat(1.0, 0.315, 0.2, 'head', (-0.34, 0.07, 0), 0.035)
    cord = [tube([(0.155 * k, -0.045, 1.01, 0.006), (0.158 * k, -0.075, 0.88, 0.006), (0.132 * k, -0.095, 0.775, 0.006), (0.06 * k, -0.115, 0.712, 0.006), (0.0, -0.122, 0.7, 0.006)], STRAW_LINE, 'head', 8, steps=4, outline=0.5) for k in (1, -1)]
    cord += [blob((0, -0.128, 0.698), (0.012, 0.01, 0.011), STRAW_LINE, 'head', seg=10, rows=8, outline=0.6)]
    for k in (1, -1):
        cord += [tube([(0.0, -0.13, 0.698, 0.004), (0.028 * k, -0.138, 0.71, 0.007), (0.034 * k, -0.138, 0.692, 0.006), (0.0, -0.132, 0.696, 0.004)], STRAW_LINE, 'head', 8, steps=3, outline=0.5), tube([(0.002 * k, -0.13, 0.695, 0.005), (0.016 * k, -0.138, 0.665, 0.005)], STRAW_LINE, 'head', 8, steps=1, outline=0.5)]
    gown = people.shirt(blue) + people.coat_skirt(blue, 0.235, 0.182)
    gown += [people.on_chest([(-0.07, 0.69, 0.011), (-0.02, 0.61, 0.012), (0.055, 0.52, 0.011)], dark, flat=0.5, outline=0.3, lift=0.004), people.on_chest([(0.07, 0.69, 0.011), (0.03, 0.63, 0.011), (-0.0, 0.59, 0.01)], dark, flat=0.5, outline=0.3, lift=0.002), people.on_chest([(-0.03, 0.685, 0.011), (0.0, 0.655, 0.012), (0.03, 0.685, 0.011)], '#fbf5e8', flat=0.5, lift=0.0)]
    gown += [loft([(0.445, 0, 0, 0.14, 0.11), (0.449, 0, 0, 0.166, 0.135), (0.5, 0, 0, 0.164, 0.134), (0.505, 0, 0, 0.14, 0.11)], sash, 'spine', people.BP, 36), loft([(0.471, 0, 0, 0.1675, 0.1365), (0.479, 0, 0, 0.1675, 0.1365)], '#cfa03c', 'spine', people.BP, 36, 0)]
    gown += [blob((0, 0.15, 0.475), (0.055, 0.03, 0.04), sash, 'spine', 2.6, 20, 10)]
    skirt = lambda z: 0.1 + 0.047 * (0.45 - z) / 0.2
    gown.append(tube([(0.04, -skirt(0.44) - 0.028, 0.44, 0.005), (0.055, -skirt(0.34) - 0.022, 0.34, 0.005), (0.062, -skirt(0.25) + 0.003, 0.25, 0.005)], dark, 'hips', 6, steps=3, outline=0))
    sleeve = []
    for k, s in SIDES:
        f = lambda t, w: (*[v * (k if i == 0 else 1) for i, v in enumerate(people.mid(people.SHOULDER, people.WRIST, t))], w)
        sleeve += [tube([f(-0.1, 0.05), f(0.05, 0.06), f(0.4, 0.064), f(0.72, 0.078)], blue, people._arm_bone(k, s), 20, side=(0, 1, 0), round_ends=False), tube([f(0.69, 0.08), f(0.745, 0.081)], dark, people._arm_bone(k, s), 20, side=(0, 1, 0), steps=1, round_ends=False, outline=0.6)]
    feet = []
    for k, s in SIDES:
        feet += [blob((0.088 * k, -0.02, 0.083), (0.043, 0.082, 0.032), skin_, f'foot{s}', 2.3, 20, 10)] + geta(0.088 * k, f'foot{s}', turn=0.14 * k)
    px, py, pz = people.PALM
    z = pz - 0.13
    glow, warm, frame = '#ffe58a', '#fff4c4', '#4a3428'
    lamp = [loft([(z - 0.085, px, py, 0.035, 0.035), (z - 0.075, px, py, 0.05, 0.05), (z - 0.04, px, py, 0.066, 0.066), (z, px, py, 0.07, 0.07), (z + 0.04, px, py, 0.066, 0.066), (z + 0.075, px, py, 0.05, 0.05), (z + 0.085, px, py, 0.035, 0.035)], glow, 'gripL', seg=28)]
    lamp += [dab((px - 0.012, py - 0.062, z), (-0.15, -1, 0), (0.032, 0.05, 0.01), warm, 'gripL', seg=18, rows=8)]
    lamp += [hoop((px, py, z + d), w, 0.0032, '#d9a440', 'gripL', seg=24, outline=0) for d, w in ((-0.055, 0.0615), (-0.028, 0.069), (0, 0.0715), (0.028, 0.069), (0.055, 0.0615))]
    lamp += [can(px, py, z - 0.102, z - 0.08, 0.036, 0.042, frame, 'gripL', 0.006, 20), can(px, py, z + 0.08, z + 0.102, 0.042, 0.036, frame, 'gripL', 0.006, 20)]
    lamp += [tube([(px - 0.03, py, z + 0.1, 0.004), (px - 0.018, py, z + 0.128, 0.004), (px, py, z + 0.138, 0.004), (px + 0.018, py, z + 0.128, 0.004), (px + 0.03, py, z + 0.1, 0.004)], '#e9dfca', 'gripL', 6, steps=2, outline=0.5)]
    lift, still = (0.72, -0.45, -0.05), (0.0, 0.0, 0.0)
    clips = [('idle', 90, held(people.idle, L=(lift, still))), ('walk', 24, held(people.walk, L=(lift, (0.1, 0.0, 0.0)))), ('attack', 30, strike(lift, (0.6, 0.1, 0.75), (0.25, -0.95, 0.15), still, (-0.7, 0, 0), (0.9, 0, 0), attack, 'L')), ('hurt', 24, held(hurt, L=((0.75, -0.2, 0.3), (-0.3, 0.3, 0))))]
    pieces = {'Head': head, 'Face': face, 'Hair': hair_, 'Hat': hat, 'Cord': cord, 'Kimono': gown, 'Sleeves': sleeve + people.bare_arms(skin_), 'Hands': people.hands(skin_), 'Legs': people.bare_legs(skin_), 'Geta': feet, 'Lantern': lamp}
    return pieces, people.Build(hip=0.29, neck=0.6, head=1.12, arm=0.9, size=1.0), clips


def rain_child(name, title):
    def make():
        usual, kit.DETAIL = kit.DETAIL, 0.7
        pieces, build, clips = rainboy()
        kit.DETAIL = usual
        model = people.person(name, title, pieces, build, clips)
        model.category = 'monsters'
        return model
    return make


# ---- the doll that brings the weather ------------------------------------------------------------------------------------------

def terubozu():
    cloth, fold, ink = '#fdfcf8', '#dde5ea', '#33302f'
    c, r = (0, 0, 0.66), (0.225, 0.215, 0.215)
    front = skin(c, r)
    head = [blob(c, r, cloth, 'head', 2.0, 40, 26), dab_on(c, r, -32, 48, (0.03, 0.018, 0.004), WHITE, 'head'), dab_on(c, r, -16, 58, (0.012, 0.009, 0.004), WHITE, 'head')]
    for a, l in ((-50, 1), (-25, 0.7), (0, 1.1), (22, 0.8), (48, 1), (90, 0.9), (130, 1), (180, 1), (225, 0.9), (270, 1)):
        head.append(arc(c, r, [(a, -66, 0.006), (a, -55, 0.0045), (a, -46 + 4 * l, 0.0015)], fold, 'head', sink=0.4))
    face = [patch((-0.093, 0.672), under_lid(oval(0.027, 0.038), 0.018, -0.55), front, ink, 'eyes', 0.004, 4, 28), patch((-0.086, 0.677), oval(0.008, 0.009), front, WHITE, 'eyes', 0.008, 2, 12)]
    face += [line([(-0.138, 0.722, 0.004), (-0.1, 0.708, 0.0085), (-0.05, 0.686, 0.005)], front, ink, 'head', 0.005, outline=0.0)]
    face += [line([(0.138, 0.697, 0.004), (0.098, 0.68, 0.0075), (0.062, 0.671, 0.0045)], front, ink, 'head', 0.004), line([(0.06, 0.671, 0.0045), (0.1, 0.66, 0.0065), (0.135, 0.648, 0.004)], front, ink, 'head', 0.004), line([(0.05, 0.728, 0.004), (0.085, 0.746, 0.0065), (0.118, 0.758, 0.003)], front, ink, 'head', 0.004)]
    face += [line([(-0.045, 0.598, 0.003), (-0.015, 0.585, 0.006), (0.02, 0.587, 0.006), (0.047, 0.608, 0.0045)], front, ink, 'head', 0.004), line([(0.036, 0.602, 0.003), (0.05, 0.611, 0.0055), (0.058, 0.604, 0.003)], front, ink, 'head', 0.004)]
    face += blush(front, 0.143, 0.615, '#f79f90', 0.03, 0.02)
    n = 9
    hem = lambda a: 0.022 * math.sin(n * a) + 0.02 * math.sin(2 * a + 1)

    def folds(x, y, z):
        a, t = math.atan2(y, x), fade(z, 0.13, 0.46)
        k = 1 + (0.13 * (1 - t) + 0.015) * math.cos(n * a)
        return x * k, y * k, z + hem(a) * (1 - t)
    soft = lambda x, y, z: {'spine': fade(z, 0.3, 0.44), 'tail1': (1 - fade(z, 0.3, 0.44)) * fade(z, 0.18, 0.32), 'tail2': 1 - fade(z, 0.18, 0.32)}
    tone = lambda x, y, z: '#c3cfd8' if z < 0.142 else cloth
    skirt = [loft([(0.24, 0, 0, 0.05, 0.05), (0.15, 0, 0, 0.2, 0.19), (0.13, 0, 0, 0.232, 0.22), (0.145, 0, 0, 0.246, 0.232), (0.2, 0, 0, 0.215, 0.203), (0.28, 0, 0, 0.172, 0.163), (0.36, 0, 0, 0.128, 0.122), (0.43, 0, 0, 0.094, 0.09), (0.475, 0, 0, 0.088, 0.085)], tone, soft, seg=112).bend(folds)]
    for i in range(n):
        a = TAU * (i + 0.5) / n
        at_ = lambda z, w, q: (*folds(w * math.cos(a), w * math.sin(a) * 0.945, z), q)
        skirt.append(tube([at_(0.17, 0.2325, 0.0075), at_(0.25, 0.19, 0.006), at_(0.38, 0.12, 0.002)], fold, soft, 6, steps=3, outline=0))
    tie = [hoop((0, 0, 0.463), (0.105, 0.1), 0.02, '#cfdad6', 'spine', seg=32)]
    for k, s in SIDES:
        for x, z, w, q in ((0.31, 0.435, 0.02, f'ribbon{s}'), (0.27, 0.37, 0.017, f'ribbon{s}')):
            tie.append(tube([(0.09 * k, 0.01, 0.462, 0.014), (0.17 * k, 0.0, 0.45, w), (0.24 * k, -0.01, (0.47 + z) / 2 + 0.012, w), (x * k, 0.0, z, w * 1.1)], '#dfe7e3', q, 10, 0.28, side=(0, 0.2, 1), steps=4, round_ends=False))
        tie.append(blob((0.098 * k, 0.005, 0.462), (0.024, 0.024, 0.024), '#cfdad6', 'spine', seg=14, rows=10))
    cy, cz, grey, shade = 0.02, 1.06, '#d7e6f0', '#aec7d8'
    cloud = [painted(blob((x, cy + y, cz + z), q, WHITE, 'cloud', 2.0, 26, 18), lambda a, b, h: shade if h < cz - 0.018 else grey) for x, y, z, q in ((0, 0, 0.035, (0.115, 0.095, 0.085)), (-0.105, 0, 0.01, (0.085, 0.08, 0.062)), (0.105, 0, 0.012, (0.085, 0.08, 0.06)), (-0.175, 0, -0.012, (0.055, 0.06, 0.04)), (0.178, 0, -0.012, (0.052, 0.06, 0.038)), (0.0, -0.02, -0.012, (0.13, 0.09, 0.045)))]
    cloud += [dab((-0.045, cy - 0.075, cz + 0.09), (-0.4, -0.8, 0.7), (0.024, 0.012, 0.004), WHITE, 'cloud')]
    drops = []
    for x, z, b in ((-0.15, 0.965, 'rain1'), (-0.075, 0.94, 'rain2'), (0.0, 0.96, 'rain1'), (0.075, 0.94, 'rain2'), (0.15, 0.965, 'rain1')):
        drops += tear((x, cy - 0.01, z), 0.0145, '#8cc6e8', b, (0, 0.12, 0), seg=12)
    bones = {'root': (None, (0, 0, 0), (0, 0, 0.1)), 'hips': ('root', (0, 0, 0.2), (0, 0, 0.3)), 'spine': ('hips', (0, 0, 0.44), (0, 0, 0.5)), 'head': ('spine', (0, 0, 0.47), (0, 0, 0.85)), 'eyes': ('head', (0, -0.2, 0.672), (0, -0.2, 0.73)),
             'tail1': ('spine', (0, 0, 0.42), (0, 0, 0.3)), 'tail2': ('tail1', (0, 0, 0.3), (0, 0, 0.15)), 'cloud': ('root', (0, 0.02, 1.05), (0, 0.02, 1.15)), 'rain1': ('cloud', (0, 0.02, 0.98), (0, 0.02, 0.93)), 'rain2': ('cloud', (0, 0.02, 0.98), (0, 0.02, 0.93)),
             'ribbonL': ('spine', (0.09, 0, 0.46), (0.2, 0, 0.45)), 'ribbonR': ('spine', (-0.09, 0, 0.46), (-0.2, 0, 0.45))}

    def weather(move, falls=2):
        """The cloud follows a little late and rains."""
        def pose(t):
            out, late = move(t), move(max(0, t - 0.03) if t < 1 else 1)
            for q in ('tail1', 'tail2'):
                if q in out:
                    out[q] = {'turn': tuple(v * 0.7 for v in out[q]['turn'])}
            x, y, z = late['hips'].get('move', (0, 0, 0))
            out['cloud'] = {'move': (0.012 * math.sin(TAU * t + 1), y * 0.9, z * 0.9)}
            for q, start in (('rain1', 0), ('rain2', 0.5)):
                u = (falls * t + start) % 1
                k = max(0.02, fade(u, 0, 0.2) * (1 - fade(u, 0.8, 1)))
                out[q] = {'move': (0, 0, 0.03 - 0.1 * u), 'size': (k, k, k)}
            for s, k in (('L', 1), ('R', -1)):
                out[f'ribbon{s}'] = {'turn': (0, 0.2 * math.sin(2 * TAU * t + k), 0.15 * math.sin(TAU * t))}
            return out
        return pose
    clips = [('idle', 90, weather(hover(0.06, 0.035), 3)), ('walk', 45, weather(hover(0.07, 0.04, 0.2), 2)), ('attack', 30, weather(swoop(0.06))), ('hurt', 24, weather(reel(0.06)))]
    return {'Head': head, 'Face': face, 'Skirt': skirt, 'Ribbon': tie, 'Cloud': cloud, 'Rain': drops}, bones, clips, None


def painted(part, color):
    part.colors = [color(*part.verts[list(f)].mean(0)) for f in part.faces]
    return part


# ---- the umbrella that hops ------------------------------------------------------------------------------------------------------

def kasa():
    red, red_dark, cream, cream_line = '#d9493f', '#a92f30', '#f3dfae', '#b98f5e'
    skin_ = '#f0bf92'
    n = 12
    pleats = lambda deep: lambda x, y, z: (lambda a, q: (x * q, y * q, z + 0.0))(math.atan2(y, x), 1 - deep * abs(math.sin(n / 2 * math.atan2(y, x))) * fade(-z, -0.75, -0.3))

    zs = [0.24 + 0.66 * i / 8 for i in range(9)]
    wide = lambda z: 0.285 - 0.205 * (z - 0.24) / 0.66
    body = [loft([(0.27, 0, 0, 0.05, 0.05), (0.245, 0, 0, 0.255, 0.245)] + [(z, 0, 0, wide(z), wide(z) * 0.95) for z in zs], cream, 'spine', seg=140).bend(pleats(0.05))]
    front = lambda x, z: -math.sqrt(max(1e-4, wide(z) ** 2 - x * x)) * 0.95
    fold = pleats(0.05)
    cone_ = lambda a, z: fold(wide(z) * math.cos(a), wide(z) * 0.95 * math.sin(a), z)
    rim_ = lambda a: 0.36 + 0.05 * math.sin(3 * a + 0.6) + 0.035 * math.sin(5 * a + 2) + 0.02 * math.sin(9 * a)
    N, M = 120, 5
    grid = [cone_(TAU * i / N, 0.241 + (rim_(TAU * i / N) - 0.241) * j / M) for j in range(M + 1) for i in range(N)]
    hem = Part([(x * 1.017, y * 1.017, z) for x, y, z in grid], [(j * N + i, j * N + (i + 1) % N, (j + 1) * N + (i + 1) % N, (j + 1) * N + i) for j in range(M) for i in range(N)], red, 'spine', 0.0)
    hem.open = True
    body.append(hem)
    body += [island(cone_, a, z, da, dz, red, 'spine', sd) for a, z, da, dz, sd in ((-0.72, 0.52, 0.13, 0.035, 1), (-0.5, 0.62, 0.1, 0.022, 4), (-2.55, 0.6, 0.16, 0.035, 2), (0.4, 0.56, 0.2, 0.045, 3), (1.5, 0.62, 0.24, 0.05, 5), (2.4, 0.5, 0.17, 0.035, 6))]
    for i in range(n):
        a = TAU * i / n
        u = (math.cos(a), math.sin(a) * 0.95)
        body.append(tube([(u[0] * (wide(z) + 0.001), u[1] * (wide(z) + 0.001), z, 0.0042) for z in (0.25, 0.45, 0.65, 0.86)], cream_line, 'spine', 6, steps=1, outline=0))
        body.append(tube([(u[0] * wide(0.27), u[1] * wide(0.27), 0.27, 0.0115), (u[0] * (wide(0.215) + 0.002), u[1] * (wide(0.215) + 0.002), 0.212, 0.0115)], '#c99a62', 'spine', 8, steps=1))
    R, z0, z1 = 0.41, 0.8, 1.02
    up = lambda t: z1 - (z1 - z0) * t ** 1.12

    def cap(x, y, z):
        d = math.hypot(x, y)
        return red_dark if z < up(min(1, d / R)) - 0.013 else red
    ts = [0.06 + 0.94 * i / 8 for i in range(9)]
    rows = [(up(t) - 0.03, 0, 0, R * t * 0.99, R * t * 0.99) for t in (0.1, 0.4, 0.7, 0.97)] + [(up(t), 0, 0, R * t, R * t) for t in reversed(ts)]
    scallop = lambda x, y, z: (lambda a, t: (x * (1 - 0.07 * t * t * abs(math.sin(n / 2 * a))), y * (1 - 0.07 * t * t * abs(math.sin(n / 2 * a))), z + 0.022 * t * t * abs(math.sin(n / 2 * a))))(math.atan2(y, x), min(1, math.hypot(x, y) / R))
    canopy = [loft(rows, cap, 'head', seg=150).bend(scallop)]
    roof = lambda a, t: scallop(R * t * math.cos(a), R * t * math.sin(a), up(t))
    canopy += [island(roof, a, t, da, dt, cream, 'head', sd, 0.24, 0.0045) for a, t, da, dt, sd in ((-1.95, 0.6, 0.24, 0.1, 1), (-1.05, 0.55, 0.26, 0.12, 4), (-0.3, 0.72, 0.13, 0.08, 2), (0.6, 0.56, 0.27, 0.11, 3), (1.7, 0.66, 0.24, 0.1, 6), (2.6, 0.55, 0.25, 0.12, 5), (3.6, 0.68, 0.17, 0.09, 7))]
    for i in range(n):
        a = TAU * i / n
        canopy.append(tube([(R * t * math.cos(a), R * t * math.sin(a), up(t) + 0.002, 0.005) for t in (0.08, 0.35, 0.65, 0.95)], '#7c2a28', 'head', 6, steps=2, outline=0))
        canopy.append(tube([(R * 0.95 * math.cos(a), R * 0.95 * math.sin(a), up(0.95) - 0.004, 0.0105), (R * 1.06 * math.cos(a), R * 1.06 * math.sin(a), up(1.06) - 0.006, 0.0105)], '#c99a62', 'head', 8, steps=1))
        canopy.append(tube([(R * 0.25 * math.cos(a), R * 0.25 * math.sin(a), 0.84, 0.006), (R * 0.72 * math.cos(a), R * 0.72 * math.sin(a), up(0.72) - 0.03, 0.006)], '#c99a62', 'head', 6, steps=1, outline=0.4))
    knob = [can(0, 0, 1.0, 1.1, 0.033, 0.037, '#8f6242', 'head', 0.01, 20), can(0, 0, 1.085, 1.107, 0.03, 0.03, '#b98a5c', 'head', 0.005, 18, 0)]
    for i in range(8):
        a = TAU * i / 8
        u = Vector((math.cos(a), math.sin(a), 0))
        knob.append(tube([(u.x * q, u.y * q, z, w) for q, z, w in ((0.02, 1.04, 0.022), (0.055, 1.023, 0.024), (0.088, 0.993, 0.005))], '#6f4a33', 'head', 10, 0.45, side=(-u.y, u.x, 0), steps=3))
    face = round_eyes(front, [(0.0, 0.595, 0.08, 0.02)], 0.088, 0.44, out=0.34)
    face += [tube([(x, front(x, z) - 0.012, z, w) for x, z, w in ((-0.072, 0.7, 0.005), (-0.03, 0.72, 0.0115), (0.03, 0.72, 0.0115), (0.074, 0.698, 0.005))], DARK, 'spine', 8, steps=4, outline=0.0)]
    face += grin(front, -0.115, 0.115, lambda u: 0.482 + 0.028 * u * u, lambda u: 0.482 + 0.028 * u * u - 0.088 * (1 - abs(u) ** 2.4) ** 0.62, '#5b2330', None, 'spine', 0.004, 0.009)
    face += [line([(k * 0.108, 0.5, 0.003), (k * 0.122, 0.516, 0.006), (k * 0.134, 0.512, 0.003)], front, DARK, 'spine', 0.005) for k in (1, -1)]
    y = front(-0.02, 0.42)
    face += [tube([(-0.02, y + 0.012, 0.44, 0.032), (-0.024, y - 0.022, 0.41, 0.038), (-0.036, y - 0.04, 0.355, 0.041), (-0.044, y - 0.042, 0.315, 0.036)], '#ee7383', 'tongue', 16, 0.5, steps=4, outline=0.9), tube([(-0.022, y - 0.04, 0.4, 0.0035), (-0.037, y - 0.0615, 0.345, 0.0045)], '#c04a60', 'tongue', 6, steps=2, outline=0)]
    for q in canopy + knob:  # tipped back, so that the face looks out
        q.turn(-0.3, 0.05, 0, about=(0, 0, 0.9)).move(0, 0.03, 0)
    rig = Rig(hip=0.0, shoulder=(0.19, 0.43), arm=0.24, neck=0.76, top=1.0, legs=False, eyes=(-0.16, 0.6))
    arms = rig.arms(skin_, ((-0.2, 0.027), (0.3, 0.027), (0.65, 0.026), (0.95, 0.023)))
    for k, s in SIDES:
        arms += fingers(k, s, rig, skin_, 0.0145, 0.036, 4)
    leg = [tube([(0, 0, 0.32, 0.05), (0, 0.005, 0.2, 0.045), (0, 0.01, 0.1, 0.036)], skin_, lambda x, y, z: {'hips': fade(z, 0.13, 0.22), 'footL': 1 - fade(z, 0.13, 0.22)}, 18, steps=3), blob((0, -0.025, 0.093), (0.047, 0.088, 0.036), skin_, 'footL', 2.3, 20, 10)] + geta(0.0, 'footL', -0.02, 1.12)
    leg += [blob((x, -0.108, 0.088), (0.013, 0.014, 0.014), skin_, 'footL', seg=8, rows=8, outline=0.6) for x in (-0.032, -0.011, 0.011, 0.032)]
    bones = one_body(rig, spine=('hips', (0, 0, 0.24), (0, 0, 0.7)), tongue=('spine', (-0.02, y + 0.01, 0.44), (-0.03, y - 0.03, 0.33)), footL=('hips', (0, 0.01, 0.15), (0, 0.0, 0.05)))

    def spook(move, much, open_=0.0):
        """The paper sways, the tongue follows, the canopy opens and shuts."""
        def pose(t):
            out = raised(move, 1.35, 0.35)(t)
            s = math.sin(TAU * t)
            out['spine'] = {'turn': (0.4 * much * math.cos(TAU * t), much * s, 0)}
            out['tongue'] = {'turn': (0.25 * math.sin(TAU * t - 1), 0.25 * math.sin(TAU * t - 0.6), 0)}
            k = 0.05 * math.sin(2 * TAU * t) + open_ * pulse(t, 0.3, 0.5, 0.65, 1)
            out['head'] = {'size': (1 + 0.5 * k, 1 - k, 1 + 0.5 * k), 'turn': (0, -0.5 * much * s, 0)}
            return out
        return pose
    clips = [('idle', 60, spook(blob_idle, 0.04)), ('walk', 24, spook(blob_hop, 0.09)), ('attack', 30, spook(blob_attack, 0.05, 0.3)), ('hurt', 24, spook(blob_hurt, 0.12))]
    return {'Paper': body, 'Canopy': canopy, 'Knob': knob, 'Face': face, 'Arms': arms, 'Leg': leg}, bones, clips, None


# ---- the toad that blows bubbles ------------------------------------------------------------------------------------------------------

def toad():
    green, dark, cream, blue, blue_dark = '#a3c25f', '#728f41', '#f1ecb6', '#3f73b0', '#2f5788'
    B, H = 'spine', 'head'
    b, rb = (0, 0.03, 0.33), (0.31, 0.275, 0.31)
    c, r = (0, -0.03, 0.66), (0.29, 0.235, 0.185)
    body = [blob(b, rb, green, B, 2.1, 42, 26)] + spots(b, rb, ((62, 32, 1.6), (78, 14, 1.9), (72, 48, 1.0), (98, 30, 2.2), (120, 8, 1.7), (-64, 30, 1.4), (-80, 12, 1.9), (-100, 34, 2.1), (-122, 10, 1.6), (165, 28, 2.4), (200, 10, 2.0), (182, 52, 1.6)), dark, B)
    fb = skin(b, rb, 2.1)
    body += [patch((0, 0.3), oval(0.2, 0.235, 2.2), fb, cream, B, 0.004, 7, 52)]
    body += [line([(-0.1, 0.475, 0.002), (0, 0.455, 0.0055), (0.1, 0.475, 0.002)], fb, '#cfc98c', B, 0.005)]
    head = [blob(c, r, lambda x, y, z: cream if z < -0.035 and y < 0.06 else green, H, 2.2, 44, 30)] + spots(c, r, ((58, 28, 1.6), (70, 8, 1.8), (-64, 24, 1.3), (-72, 4, 1.0), (4, 46, 0.7), (-6, 40, 0.6), (10, 38, 0.5), (150, 30, 2.0), (205, 26, 1.7)), dark, H)
    front = skin(c, r, 2.2)
    face = grin(front, -0.19, 0.19, lambda u: 0.655 + 0.022 * u * u + 0.004, lambda u: 0.655 + 0.022 * u * u - 0.082 * (1 - abs(u) ** 2.2) ** 0.7, '#7a2c34', ('#ee8088', 0.05), H, 0.005, 0.0085)
    face += [line([(k * 0.186, 0.672, 0.003), (k * 0.206, 0.688, 0.006), (k * 0.214, 0.7, 0.003)], front, DARK, H, 0.005) for k in (1, -1)]
    face += [dab((0.024 * k, front(0.024, 0.745) - 0.001, 0.745), (0.2 * k, -1, 0.3), (0.0055, 0.009, 0.003), '#4e672c', H, seg=8, rows=6) for k in (1, -1)]
    ball = []
    for k in (1, -1):
        e = Vector((0.168 * k, -0.095, 0.812))
        ball += [blob(e, (0.088, 0.082, 0.084), green, H, seg=28, rows=18)]
        n = Vector((0.12 * k, -1, 0.05)).normalized()
        q = e + n * 0.079
        face += [dab(q, n, (0.06, 0.06, 0.016), cream, 'eyes', outline=0.7, seg=28, rows=10)]
        u = Vector((0, 0, 1)).cross(n).normalized()
        v = n.cross(u)
        pt = lambda a, h, w, o=0.018: (*(q + u * a + v * h + n * o), w)
        lid = [pt(0.042 * math.cos(a), -0.006 + 0.034 * math.sin(a), 0.0068) for a in (TAU * 0.5 * i / 8 for i in range(9))]
        face += [dab(q + v * 0.006 + n * 0.012, n, (0.036, 0.026, 0.006), DARK, 'eyes', seg=20, rows=8), tube(lid, DARK, 'eyes', 8, steps=1, outline=0), dab(q - u * 0.012 + v * 0.017 + n * 0.018, n, (0.01, 0.008, 0.003), WHITE, 'eyes', seg=10, rows=6), dab(q - v * 0.017 + n * 0.0135, n, (0.034, 0.013, 0.005), cream, 'eyes', seg=18, rows=6)]
    band = [arc(c, (r[0] * 1.0, r[1] * 1.0, r[2] * 1.0), [(a, 47 - 13 * abs(math.sin(math.radians(a))), 0.026) for a in range(-180, 180, 20)] + [(180, 47, 0.026)], blue, H, 0.35, (0, 0, 1), sink=0.1, outline=0.8, seg=12, steps=3)]
    kx = Vector((0.272, 0.05, 0.775))
    band += [blob(kx, (0.03, 0.03, 0.032), blue_dark, H, seg=16, rows=10)]
    for way in ([(0.05, 0.01, 0.055, 0.03), (0.105, 0.02, 0.09, 0.006)], [(0.06, 0.02, 0.005, 0.032), (0.125, 0.03, 0.02, 0.005)], [(0.035, 0.01, -0.05, 0.028), (0.075, 0.02, -0.1, 0.006)]):
        band.append(tube([(*kx, 0.014)] + [(kx.x + x, kx.y + y, kx.z + z, w) for x, y, z, w in way], blue, 'knot', 12, 0.35, side=(0, 0.3, 1), steps=4))
    arms, legs = [], []
    bones = {'root': (None, (0, 0, 0), (0, 0, 0.1)), 'hips': ('root', (0, 0, 0), (0, 0, 0.2)), 'spine': ('hips', (0, 0, 0.2), (0, 0, 0.5)), 'head': ('spine', (0, 0, 0.53), (0, 0, 0.8)), 'eyes': ('head', (0, -0.17, 0.812), (0, -0.17, 0.87)), 'knot': ('head', tuple(kx), (kx.x + 0.1, kx.y, kx.z))}
    for k, s in SIDES:
        bones[f'armUp{s}'] = ('spine', (0.27 * k, -0.08, 0.46), (0.31 * k, -0.16, 0.34))
        bones[f'legUp{s}'] = ('hips', (0.27 * k, 0.05, 0.13), (0.27 * k, -0.15, 0.03))
        arms.append(tube([(0.235 * k, -0.05, 0.49, 0.062), (0.3 * k, -0.13, 0.4, 0.06), (0.265 * k, -0.22, 0.315, 0.05), (0.185 * k, -0.275, 0.285, 0.042)], green, f'armUp{s}', 18, steps=5))
        for x, z in ((0.095, 0.325), (0.075, 0.275), (0.11, 0.228), (0.165, 0.215)):
            arms += [tube([(0.18 * k, -0.28, 0.283, 0.024), ((0.18 + x) / 2 * k, -0.292, (0.283 + z) / 2, 0.016), (x * k, -0.293, z, 0.0135)], green, f'armUp{s}', 10, steps=2), blob((x * k, -0.294, z), (0.0195, 0.0175, 0.0195), green, f'armUp{s}', seg=12, rows=8)]
        legs += [blob((0.3 * k, 0.02, 0.165), (0.135, 0.19, 0.16), green, f'legUp{s}', 2.1, 30, 18).bend(on_floor)]
        legs += spots((0.3 * k, 0.02, 0.165), (0.135, 0.19, 0.16), ((60 * k, 20, 1.6), (30 * k, 45, 1.1), (80 * k, 45, 1.3)), dark, f'legUp{s}')
        legs.append(tube([(0.28 * k, -0.08, 0.06, 0.055), (0.3 * k, -0.2, 0.035, 0.042)], green, f'legUp{s}', 14, 0.8, steps=2).bend(on_floor))
        for x, y in ((0.215, -0.305), (0.275, -0.335), (0.345, -0.325), (0.405, -0.27)):
            legs += [tube([(0.3 * k, -0.19, 0.03, 0.03), (x * k, y, 0.02, 0.0175)], green, f'legUp{s}', 10, steps=1).bend(on_floor), blob((x * k, y, 0.02), (0.026, 0.026, 0.02), green, f'legUp{s}', seg=12, rows=8).bend(on_floor)]
    bubbles = []
    for i, (x, y, z, q) in enumerate(((-0.255, -0.33, 0.66, 0.062), (-0.36, -0.31, 0.77, 0.05), (-0.31, -0.3, 0.9, 0.04), (-0.22, -0.3, 0.98, 0.027), (-0.17, -0.31, 0.8, 0.018))):
        bones[f'bubble{i}'] = ('root', (x, y, z), (x, y, z + 0.06))
        bubbles += [blob((x, y, z), (q, q, q), PALE, f'bubble{i}', seg=22, rows=14, outline=0.6), dab((x - q * 0.35, y - q * 0.82, z + q * 0.38), (-0.4, -0.85, 0.4), (q * 0.27, q * 0.16, 0.004), WHITE, f'bubble{i}', seg=12, rows=6), dab((x + q * 0.4, y - q * 0.85, z - q * 0.35), (0.4, -0.85, -0.3), (q * 0.12, q * 0.12, 0.003), WHITE, f'bubble{i}', seg=8, rows=6)]

    def blow(move, times=1):
        """Bubbles leave the mouth, grow and rise."""
        def pose(t):
            out = move(t)
            for i in range(5):
                u = (times * t + i * 0.37) % 1
                k = max(0.02, fade(u, 0, 0.35) * (1 - fade(u, 0.93, 1)))
                out[f'bubble{i}'] = {'move': (0.02 * math.sin(TAU * u + i), 0, -0.06 + 0.16 * u), 'size': (k, k, k)}
            air = out['hips'].get('move', (0, 0, 0))[2]
            for s in 'LR':
                out[f'legUp{s}'] = {'turn': (4.0 * air, 0, 0)}
                if f'armUp{s}' in out:
                    a, b_, d = out[f'armUp{s}']['turn']
                    out[f'armUp{s}'] = {'turn': (a * 0.35, b_ * 0.6, d)}
            out['knot'] = {'turn': (0, 0.25 * math.sin(2 * TAU * t), 0)}
            out['head'] = {**out.get('head', {}), 'size': flat(-0.035 * math.sin(2 * TAU * t))}
            return out
        return pose
    clips = [(n, f, blow(m, 2 if n == 'idle' else 1)) for n, f, m in BLOB]
    return {'Body': body, 'Head': head + ball, 'Face': face, 'Band': band, 'Arms': arms, 'Legs': legs, 'Bubbles': bubbles}, bones, clips, None


# ---- amabie ------------------------------------------------------------------------------------------------------------------------------

def leaf_fin(points, color, vein, bone, side, flat_=0.25, w=0.0035, seg=14):
    """One lobe of a tail fin along points (x, y, z, half width), with lines in it."""
    parts = [tube(points, color, bone, seg, flat_, side, 5)]
    n = Vector(side).normalized()
    for d in (-0.45, 0.0, 0.45):
        for face_ in (1, -1):
            way = []
            for i in (0, 1, 2):
                p, q = Vector(points[min(i, len(points) - 1)][:3]), points[min(i, len(points) - 1)][3]
                t = (Vector(points[-1][:3]) - Vector(points[0][:3])).normalized()
                up = n.cross(t).normalized()
                way.append((*(p + n * d * q + up * face_ * q * flat_ * math.sqrt(1 - d * d) * 1.0), w if i == 1 else w * 0.5))
            parts.append(tube(way, vein, bone, 6, steps=3, outline=0))
    return parts


def amabie():
    skin_, hair, hair_dark, hair_light = '#fde0d9', '#f7afc0', '#e58ba3', '#fcd3da'
    mint, mint_line, mint_light = '#8fdcc0', '#5cb89a', '#c2efdf'
    c, r = (0, 0, 0.75), (0.2, 0.175, 0.175)
    front = skin(c, r, 2.2)
    rig = Rig(hip=0.42, shoulder=(0.095, 0.5), arm=0.27, neck=0.56, top=1.0, legs=False, eyes=(-0.17, 0.755))
    head = [blob(c, r, skin_, 'head', 2.2, 36, 22), tube([(0, 0, 0.5, 0.05), (0, 0, 0.62, 0.05)], skin_, 'spine', 14, steps=1, outline=0)]
    face = eyes(front, 0.092, 0.752, 0.036, 0.044, '#7c3b4c', (0.028, 0.036), pupil=(0.016, 0.022), look=(0.003, -0.002), rim=0.006, rim_color='#5b2c38')
    for k in (1, -1):
        face += [line([(0.12 * k, 0.785, 0.005), (0.138 * k, 0.8, 0.003)], front, '#5b2c38', 'eyes', 0.004, steps=1), line([(0.128 * k, 0.77, 0.005), (0.147 * k, 0.779, 0.003)], front, '#5b2c38', 'eyes', 0.004, steps=1), line([(0.07 * k, 0.822, 0.002), (0.092 * k, 0.829, 0.0045), (0.115 * k, 0.824, 0.002)], front, '#c9728a', 'head', 0.004)]
    face += blush(front, 0.128, 0.695, '#f9a5a8', 0.029, 0.019)
    fy = front(0, 0.71)
    face += [blob((0, fy - 0.005, 0.692), (0.033, 0.026, 0.021), '#8b3a44', 'head', seg=18, rows=10, outline=0.6), blob((0, fy - 0.011, 0.685), (0.017, 0.022, 0.01), '#f08a8f', 'head', seg=12, rows=6, outline=0)]
    face += [blob((0, fy - 0.01, 0.706), (0.045, 0.036, 0.011), '#f4bf47', 'head', seg=22, rows=10).bend(lambda x, y, z: (x, y, z + 0.018 * (1 - min(1, abs(x) / 0.045) ** 1.5) - 0.01 * fade(-(y - fy), 0.0, 0.045))), blob((0, fy - 0.004, 0.673), (0.029, 0.03, 0.009), '#e8a935', 'head', seg=20, rows=8).bend(lambda x, y, z: (x, y, z + 0.4 * abs(x) ** 1.3))]
    # hair: a cap, two curtains that part above the nose, and long waves
    cap = blob((0, 0.012, 0.775), (0.222, 0.2, 0.185), hair, 'head', 2.2, 40, 24)
    part_ = lambda x: 0.905 - 0.62 * abs(x) ** 1.05 - 5.2 * abs(x) ** 3
    cap = cap.bend(lambda x, y, z: (x, y, z) if y > -0.02 or z > part_(x) else (x * 0.84, max(y * 0.72, -0.12), z))
    mane = [cap]
    for k in (1, -1):
        mane += [tube([(0.0, front(0, 0.9) + 0.02, 0.925, 0.022), (0.05 * k, front(0.05, 0.88) - 0.012, 0.886, 0.042), (0.115 * k, front(0.12, 0.85) - 0.012, 0.835, 0.045), (0.176 * k, -0.07, 0.765, 0.034), (0.186 * k, -0.05, 0.7, 0.006)], hair, 'head', 14, 0.5, side=(0, 0, 1), steps=5, outline=0.9)]
        mane += [tube([(0.17 * k, -0.015, 0.83, 0.04), (0.205 * k, -0.035, 0.74, 0.05), (0.2 * k, -0.045, 0.6, 0.045), (0.225 * k, -0.04, 0.49, 0.036), (0.262 * k, -0.045, 0.42, 0.006)], hair, 'hair1', 16, 0.75, side=(0, 1, 0), steps=5)]
        mane += [tube([(0.16 * k, 0.05, 0.8, 0.06), (0.215 * k, 0.07, 0.66, 0.085), (0.225 * k, 0.09, 0.48, 0.075), (0.27 * k, 0.085, 0.36, 0.05), (0.335 * k, 0.07, 0.3, 0.006)], hair, 'hair1', 18, 0.8, side=(1, 0, 0), steps=5)]
        mane += [tube([(0.09 * k, 0.09, 0.78, 0.08), (0.12 * k, 0.15, 0.6, 0.1), (0.135 * k, 0.16, 0.42, 0.08), (0.17 * k, 0.15, 0.3, 0.05), (0.225 * k, 0.13, 0.225, 0.006)], hair, 'hair1', 18, 0.7, side=(1, 0, 0), steps=5)]
        mane += [tube([(0.217 * k, -0.075, 0.7, 0.002), (0.21 * k, -0.082, 0.6, 0.006), (0.235 * k, -0.068, 0.48, 0.002)], hair_dark, 'hair1', 6, steps=3, outline=0), tube([(0.285 * k, 0.03, 0.62, 0.002), (0.295 * k, 0.04, 0.48, 0.006), (0.315 * k, 0.045, 0.36, 0.002)], hair_dark, 'hair1', 6, steps=3, outline=0)]
    mane += [tube([(0.0, 0.09, 0.78, 0.1), (0.0, 0.17, 0.6, 0.11), (0.0, 0.18, 0.42, 0.08), (0.02, 0.17, 0.27, 0.006)], hair, 'hair1', 18, 0.7, side=(1, 0, 0), steps=5)]
    ch, rh = (0, 0.012, 0.775), (0.222, 0.2, 0.185)
    mane += [arc(ch, rh, [(-50, 28, 0.004), (-42, 42, 0.016), (-28, 50, 0.014), (-14, 54, 0.004)], hair_light, 'head', sink=0.85), arc(ch, rh, [(-58, 14, 0.003), (-55, 21, 0.009), (-51, 26, 0.003)], hair_light, 'head', sink=0.85), arc(ch, rh, [(34, 44, 0.004), (46, 34, 0.012), (54, 22, 0.004)], hair_light, 'head', sink=0.85)]
    ears = []
    for k in (1, -1):
        ears += fin((0.205 * k, -0.03, 0.775), ((-48, 0.085), (-12, 0.115), (24, 0.125), (62, 0.13)), '#fde9b8', '#7fcdb9', 'head', 0.013, 0.8, k, 0.0095, 0.25)
    trunk = [loft([(0.36, 0, 0, 0.1, 0.09), (0.44, 0, 0, 0.105, 0.09), (0.5, 0, 0, 0.1, 0.082), (0.55, 0, 0, 0.07, 0.06), (0.585, 0, 0, 0.045, 0.045)], skin_, 'spine', seg=30)]
    way = [(0, 0, 0.475, 0.108), (0.0, -0.005, 0.4, 0.128), (-0.005, 0.0, 0.3, 0.13), (-0.035, 0.03, 0.2, 0.105), (-0.09, 0.075, 0.125, 0.07), (-0.145, 0.12, 0.09, 0.042), (-0.18, 0.15, 0.08, 0.034)]

    def swim(x, y, z):  # which joint moves a point of the tail
        a, b_ = 1 - fade(z, 0.2, 0.36), fade(y, 0.03, 0.12)
        return {'spine': 1 - a, 'tail1': a * (1 - b_), 'tail2': a * b_}
    tail = [tube(way, mint, swim, 30, side=(1, 0, 0), steps=7, round_ends=False)]
    curve_ = kit.smooth_path(way, 8)
    for j, i in enumerate(range(3, 40, 5)):  # rows of scales
        p, q = curve_[i], curve_[min(len(curve_) - 1, i + 1)]
        t = Vector(q[:3] - p[:3]).normalized()
        u = (Vector((1, 0, 0)) - t * t.x).normalized()
        v = t.cross(u)
        count = max(5, round(p[3] / 0.0165))
        w = TAU / count
        for m in range(count):
            a = w * (m + 0.5 * (j % 2))
            on_ = lambda e, d, q_: (*(Vector(p[:3]) + t * d + (u * math.cos(a + e) + v * math.sin(a + e)) * (p[3] + 0.0005)), q_)
            tail.append(tube([on_(w * e * 0.5, 0.036 * math.sqrt(1 - e * e), 0.0034) for e in (-1, -0.8, -0.35, 0.35, 0.8, 1)], mint_line, swim, 6, steps=0, outline=0))
    n = 11
    for i in range(n):  # the scalloped edge at the chest
        a = TAU * i / n
        tail.append(blob((0.1 * math.cos(a), 0.088 * math.sin(a), 0.477), (0.034, 0.03, 0.03), mint, 'spine', seg=16, rows=10, outline=0.8))
    e = Vector((-0.17, 0.142, 0.08))
    tail += leaf_fin([(*e, 0.022), (e.x - 0.08, e.y + 0.03, e.z + 0.06, 0.05), (e.x - 0.15, e.y + 0.05, e.z + 0.085, 0.036), (e.x - 0.2, e.y + 0.06, e.z + 0.075, 0.005)], mint, mint_line, 'tail3', (0.3, 0.3, 1))
    tail += leaf_fin([(*e, 0.022), (e.x - 0.03, e.y + 0.04, e.z - 0.01, 0.046), (e.x - 0.08, e.y + 0.07, e.z - 0.045, 0.036), (e.x - 0.13, e.y + 0.09, e.z - 0.06, 0.005)], mint, mint_line, 'tail3', (1, 0.2, -0.4))
    tail += [tube([(-0.09, -0.098, 0.42, 0.002), (-0.108, -0.082, 0.34, 0.01), (-0.106, -0.065, 0.25, 0.002)], mint_light, 'spine', 6, steps=3, outline=0)]
    arms = rig.arms(skin_, ((-0.15, 0.036), (0.3, 0.037), (0.65, 0.034), (0.95, 0.028)))
    for k, s in SIDES:
        arms += fingers(k, s, rig, skin_, 0.0135, 0.02, 4)
    bones = one_body(rig, hips=('root', (0, 0, 0.4), (0, 0, 0.46)), spine=('hips', (0, 0, 0.42), (0, 0, 0.56)), eyes=('head', (0, -0.17, 0.752), (0, -0.17, 0.81)), tail1=('spine', (0, 0, 0.34), (-0.05, 0.04, 0.2)), tail2=('tail1', (-0.05, 0.04, 0.18), (-0.13, 0.11, 0.1)), tail3=('tail2', (-0.16, 0.135, 0.085), (-0.24, 0.18, 0.09)), hair1=('head', (0, 0.05, 0.82), (0, 0.07, 0.5)))

    def swims(move, much=1.0, up=None):
        def pose(t):
            out = move(t)
            a = TAU * t
            lean = out['hips'].get('turn', (0, 0, 0))[0]
            for i, q in enumerate(('tail1', 'tail2', 'tail3')):
                out[q] = {'turn': (0.35 * lean + 0.12 * much * math.sin(a - 0.8 * i), 0.14 * much * math.sin(a - 0.8 * i - 0.5), 0)}
            out['hair1'] = {'turn': (0.3 * lean + 0.03 * math.sin(a - 1), 0.05 * much * math.sin(a - 0.7), 0)}
            if up:
                out['armUpL'] = {'turn': (-0.25, -1.0, 0)}
                out['armLowL'] = {'turn': (0, -0.45 + 0.35 * math.sin(3 * a), 0)}
            return out
        return pose
    clips = [('idle', 90, swims(hover(0.04, 0.03, 0, 0.12), 1, True)), ('walk', 40, swims(hover(0.06, 0.04, 0.22, 0.25), 1.8)), ('attack', 30, swims(swoop(0.05), 2)), ('hurt', 24, swims(reel(0.05), 1.5))]
    return {'Head': head, 'Face': face, 'Hair': mane, 'Ears': ears, 'Body': trunk, 'Tail': tail, 'Arms': arms}, bones, clips, None


# ---- the crab under a hat ------------------------------------------------------------------------------------------------------------------------

def sawagani():
    red, dark, light, cream = '#ee6350', '#c23b33', '#f58f74', '#f9d5a4'
    c, r = (0, 0, 0.335), (0.285, 0.23, 0.195)
    front = skin(c, r, 2.15)
    body = [blob(c, r, red, 'hips', 2.15, 44, 26)]
    fb = front
    body += [patch((0, 0.268), oval(0.165, 0.092, 2.3), fb, cream, 'hips', 0.004, 7, 48)]
    body += [line([(-w, z + 0.012, 0.002), (0, z, 0.0045), (w, z + 0.012, 0.002)], fb, '#d6a26c', 'hips', 0.005) for z, w in ((0.305, 0.125), (0.258, 0.13), (0.212, 0.1))]
    body += [patch((0.185 * k, 0.385), oval(0.03, 0.02), front, light, 'hips', 0.004) for k in (1, -1)]
    face = [line([(-0.045, 0.4, 0.004), (-0.022, 0.42, 0.007), (0.0, 0.425, 0.007), (0.022, 0.42, 0.007), (0.045, 0.4, 0.004)], front, '#5a1f1c', 'hips', 0.004)]
    for k in (1, -1):
        e = Vector((0.098 * k, -0.135, 0.56))
        face += [tube([(0.085 * k, -0.12, 0.47, 0.035), (e.x, e.y + 0.01, 0.53, 0.036)], red, 'hips', 14, steps=1)]
        # a cross eyelid: the ball is painted in rings and then tipped toward the nose
        lid = lambda x, y, z: red if z > 0.027 else dark if z > 0.017 else WHITE
        face.append(blob(e, (0.078, 0.072, 0.078), lid, 'eyes', seg=32, rows=34).turn(0.2, -0.42 * k, 0, about=e))
        n = Vector((-0.12 * k, -1, -0.02)).normalized()
        q = e + Vector((n.x * 0.078, n.y * 0.07, n.z * 0.076))
        face += [dab(q, n, (0.025, 0.029, 0.008), DARK, 'eyes', seg=18, rows=8), dab(q + Vector((-0.009, -0.007, 0.01)), n, (0.008, 0.009, 0.003), WHITE, 'eyes', seg=10, rows=6)]
    hat = straw_hat(0.665, 0.39, 0.24, 'hat', (-0.36, 0.05, 0.0), 0.05)
    cord = [tube([(0.262 * k, -0.02, 0.69, 0.009), (0.268 * k, -0.12, 0.52, 0.009), (0.2 * k, front(0.2, 0.39) - 0.012, 0.39, 0.009), (0.1 * k, min(front(0.1, 0.33), fb(0.1, 0.33)) - 0.011, 0.325, 0.009), (0, fb(0, 0.305) - 0.012, 0.305, 0.009)], STRAW_RIM, 'hips', 8, steps=5, outline=0.7) for k in (1, -1)]
    y = fb(0, 0.3) - 0.02
    cord.append(blob((0, y, 0.303), (0.018, 0.015, 0.018), STRAW_RIM, 'hips', seg=14, rows=8))
    for k in (1, -1):
        cord += [tube([(0, y - 0.004, 0.303, 0.006), (0.04 * k, y - 0.012, 0.325, 0.009), (0.058 * k, y - 0.01, 0.3, 0.009), (0.0, y - 0.006, 0.298, 0.006)], STRAW_RIM, 'hips', 8, steps=4, outline=0.8), tube([(0.004 * k, y - 0.002, 0.298, 0.008), (0.018 * k, y - 0.008, 0.25, 0.0085), (0.024 * k, y + 0.002, 0.215, 0.0085)], STRAW_RIM, 'hips', 8, steps=2, outline=0.8)]
    claws, legs = [], []
    bones = {'root': (None, (0, 0, 0), (0, 0, 0.1)), 'hips': ('root', (0, 0, 0.16), (0, 0, 0.45)), 'eyes': ('hips', (0, -0.16, 0.56), (0, -0.16, 0.62)), 'hat': ('hips', (0, 0.02, 0.5), (0, 0.02, 0.8))}
    # the right claw rests low in front, the left one is up for a pinch
    for k, s, elbow, wrist, d in ((1, 'L', (0.4, -0.06, 0.38), (0.465, -0.09, 0.5), (0.15, -0.1, 1.0)), (-1, 'R', (-0.37, -0.12, 0.35), (-0.4, -0.2, 0.31), (0.75, -0.5, -0.32))):
        up, low, tip = f'armUp{s}', f'armLow{s}', f'hand{s}'
        root, elbow, wrist, d = Vector((0.24 * k, -0.06, 0.38)), Vector(elbow), Vector(wrist), Vector(d).normalized()
        u = Vector((k, 0, 0)) if k > 0 else Vector((-0.55, -0.35, 0.8))  # away from the thumb
        u = (u - d * u.dot(d)).normalized()
        n = d.cross(u).normalized()
        at_ = lambda a, b, w=0.0: wrist + d * a + u * b + n * w
        bones.update({up: ('hips', tuple(root), tuple(elbow)), low: (up, tuple(elbow), tuple(wrist)), tip: (low, tuple(at_(0.1, -0.045)), tuple(at_(0.25, -0.07)))})
        claws += [tube([(*root, 0.045), (*elbow, 0.052)], red, up, 16, steps=2), tube([(*elbow, 0.05), (*wrist, 0.056)], red, low, 16, steps=2)]
        claws += [tube([(*at_(0.0, 0.0), 0.06), (*at_(0.08, 0.012), 0.105), (*at_(0.17, 0.04), 0.092), (*at_(0.26, 0.05), 0.055), (*at_(0.335, 0.022), 0.006)], red, low, 24, 0.78, side=tuple(u), steps=5)]
        claws += [tube([(*at_(0.09, -0.06), 0.05), (*at_(0.17, -0.09), 0.045), (*at_(0.245, -0.085), 0.03), (*at_(0.3, -0.055), 0.005)], red, tip, 18, 0.8, side=tuple(u), steps=4)]
        front_n = n if n.y < 0 else -n
        claws += [dab(at_(0.1, 0.05) + front_n * 0.075, front_n, (0.03, 0.017, 0.004), light, low), dab(at_(0.045, 0.045) + front_n * 0.066, front_n, (0.01, 0.01, 0.004), light, low)]
    for k, s in SIDES:
        for i, (x, y_) in enumerate(((0.2, -0.1), (0.25, 0.02), (0.22, 0.12))):
            leg = f'crab{s}{i}'
            out = 1.0 + 0.12 * i
            bones[leg] = ('hips', (x * k, y_, 0.27), ((x + 0.2) * k, y_ - 0.02, 0.02))
            foot_y = y_ + (-0.09, -0.0, 0.1)[i]
            legs += [tube([(x * k, y_, 0.27, 0.036), ((x + 0.1 * out) * k, (y_ + foot_y) / 2, 0.285 - 0.03 * (i == 0), 0.036), ((x + 0.155 * out) * k, foot_y, 0.215, 0.031)], red, leg, 14, steps=3), tube([((x + 0.158 * out) * k, foot_y, 0.2, 0.031), ((x + 0.175 * out) * k, foot_y, 0.12, 0.026)], red, leg, 12, steps=1), tube([((x + 0.177 * out) * k, foot_y, 0.1, 0.026), ((x + 0.165 * out) * k, foot_y - 0.005, 0.05, 0.018), ((x + 0.14 * out) * k, foot_y - 0.008, 0.008, 0.005)], red, leg, 12, steps=3)]
    rock_ = lambda m, much: plus(m, hat=lambda t: (0.3 * much * math.cos(TAU * t), -much * math.sin(TAU * t - 0.6), 0))
    clips = [(n, f, rock_(m, 0.05 if n == 'idle' else 0.1)) for n, f, m in CRAB]
    return {'Body': body, 'Face': face, 'Hat': hat, 'Cord': cord, 'Claws': claws, 'Legs': legs}, bones, clips, None


# ---- umibozu ----------------------------------------------------------------------------------------------------------------------------------------

def umibozu():
    navy, light = '#4d80b4', '#9cc7ea'
    dome = lambda t: (0.31 - 0.035 * fade(t, 0.15, 0.7)) * (max(0.0, 1 - max(0, (t - 0.42) / 0.58) ** 2.3)) ** 0.5
    rows = [(0.0, 0, 0, 0.29, 0.26)] + [(0.86 * t, 0, 0, dome(t), dome(t) * 0.89) for t in (0.02, 0.2, 0.4, 0.5, 0.6, 0.68, 0.75, 0.81, 0.86, 0.9, 0.935, 0.96, 0.98, 0.993, 0.999)]
    front = front_of(rows)
    body = [loft(rows, navy, 'hips', seg=60)]
    body += [line([(-0.19, 0.69, 0.004), (-0.165, 0.735, 0.017), (-0.115, 0.775, 0.004)], front, light, 'hips', 0.0), line([(-0.215, 0.635, 0.003), (-0.21, 0.652, 0.01), (-0.204, 0.665, 0.003)], front, light, 'hips', 0.0)]
    body += [dab((-0.12, front(-0.12, 0.36), 0.36), outward(front, -0.12, 0.36), (0.022, 0.028, 0.004), '#5c8dbd', 'hips'), dab((0.17, front(0.17, 0.28), 0.28), outward(front, 0.17, 0.28), (0.014, 0.022, 0.004), '#5c8dbd', 'hips')]
    face = eyes(front, 0.118, 0.61, 0.05, 0.053, DARK, (0.027, 0.034), look=(0.008, 0.004), rim=0.008, rim_color='#22354d')
    face += grin(front, -0.068, 0.068, lambda u: 0.535 + 0.004 * u * u, lambda u: 0.535 - 0.078 * (1 - abs(u) ** 2.3) ** 0.62, '#7d2f3c', ('#f2858c', 0.034), 'hips', 0.004, 0.008, '#22354d')
    face += [patch((0.178 * k, 0.525), oval(0.036, 0.022), front, '#c98a9c', 'hips', 0.004) for k in (1, -1)]
    face += [line([(-0.028, 0.425, 0.002), (0, 0.417, 0.005), (0.028, 0.425, 0.002)], front, '#2c517a', 'hips', 0.002)]
    arms = []
    bones = {'root': (None, (0, 0, 0), (0, 0, 0.1)), 'hips': ('root', (0, 0, 0), (0, 0, 0.45)), 'head': ('hips', (0, 0, 0.5), (0, 0, 0.8)), 'eyes': ('hips', (0, -0.22, 0.61), (0, -0.22, 0.67)), 'splash': ('root', (0, 0, 0), (0, 0, 0.1))}
    for k, s in SIDES:
        bones[f'armUp{s}'] = ('hips', (0.23 * k, 0, 0.36), (0.36 * k, -0.02, 0.44))
        bones[f'armLow{s}'] = (f'armUp{s}', (0.36 * k, -0.02, 0.44), (0.41 * k, -0.03, 0.58))
        soft = lambda x, y, z, s=s: {f'armUp{s}': 1 - fade(z, 0.4, 0.5), f'armLow{s}': fade(z, 0.4, 0.5)}
        arms.append(tube([(0.22 * k, 0, 0.31, 0.092), (0.33 * k, -0.01, 0.37, 0.09), (0.405 * k, -0.02, 0.46, 0.073), (0.425 * k, -0.03, 0.555, 0.056)], navy, soft, 22, steps=5))
        for d, z in ((0.036, 0.605), (-0.005, 0.622), (-0.042, 0.598)):
            arms.append(blob(((0.427 + d) * k, -0.03, z - 0.01), (0.027, 0.03, 0.034), navy, f'armLow{s}', seg=16, rows=10))
        arms.append(tube([(0.365 * k, -0.095, 0.41, 0.002), (0.415 * k, -0.092, 0.48, 0.008), (0.43 * k, -0.084, 0.535, 0.002)], '#5c8dbd', soft, 6, steps=3, outline=0))
    wave_ = splash(0.36, 0.17, 10, 'splash', 4, 6)
    churn = lambda t: {'splash': {'size': (1 + 0.03 * math.sin(2 * TAU * t), 1 + 0.16 * math.sin(2 * TAU * t + 1), 1 + 0.03 * math.sin(2 * TAU * t))}}
    lift = lambda out, z: {**out, 'hips': {**out['hips'], 'move': (out['hips'].get('move', (0, 0, 0))[0], out['hips'].get('move', (0, 0, 0))[1], z)}}

    def idle_(t):
        s = math.sin(TAU * t)
        return {**lift(blob_idle(t), 0.02 * s), **churn(t), **{f'armUp{a}': {'turn': (0, 0.16 * math.sin(TAU * t + 0.5) * k, 0)} for k, a in SIDES}, **{f'armLow{a}': {'turn': (0, 0.2 * math.sin(2 * TAU * t) * k, 0)} for k, a in SIDES}}

    def glide(t):  # swims through the ground like through the sea
        s, c = math.sin(TAU * t), math.cos(TAU * t)
        return {'hips': {'move': (0, 0, -0.03 + 0.05 * s), 'turn': (0.07 + 0.04 * c, 0.05 * s, 0), 'size': flat(-0.04 * s)}, **churn(t), **{f'armUp{a}': {'turn': (0.35 * math.cos(TAU * t + 0.6 * k), 0.3 * s * k, 0)} for k, a in SIDES}}
    def along(move):  # the water comes along
        def pose(t):
            out, ring = move(t), churn(t)
            ring['splash']['move'] = (0, 0.95 * out['hips'].get('move', (0, 0, 0))[1], 0)
            return {**out, **ring}
        return pose

    def lunge(t):
        wind, hit = pulse(t, 0, 0.3, 0.38, 0.5), pulse(t, 0.38, 0.5, 0.62, 1)
        return {**blob_attack(t), **{f'armUp{a}': {'turn': (-0.5 * wind + 1.0 * hit, 0, 0)} for k, a in SIDES}}
    clips = [('idle', 60, idle_), ('walk', 30, glide), ('attack', 30, along(lunge)), ('hurt', 24, along(blob_hurt))]
    return {'Body': body, 'Face': face, 'Arms': arms, 'Splash': wave_}, bones, clips, None


# ---- the catfish that shakes the ground -------------------------------------------------------------------------------------------------------------------

def namazu():
    grey, dark, pale, light, ray = '#8399b8', '#5f7391', '#dfe5ec', '#a5b7cd', '#5f738f'
    c, r = (0, -0.16, 0.27), (0.29, 0.26, 0.245)
    front = skin(c, r, 2.1)
    way = [(0, -0.1, 0.262, 0.262), (0, 0.06, 0.255, 0.255), (0, 0.24, 0.215, 0.2), (0, 0.4, 0.215, 0.14), (0, 0.52, 0.29, 0.095), (0, 0.585, 0.4, 0.068), (0, 0.6, 0.49, 0.054)]

    def back(x, y, z):
        a, b_ = fade(y, 0.12, 0.32), fade(z, 0.2, 0.4) * fade(y, 0.4, 0.52)
        return {'hips': 1 - a, 'tail1': a * (1 - b_), 'tail2': a * b_}
    body = [blob(c, r, lambda x, y, z: pale if z < -0.07 else grey, 'hips', 2.1, 46, 34), sectors(tube(way, grey, back, 40, 0.96, steps=6), 0, 40, lambda s_, c_: s_ > 0.5, pale)]
    body = [p.bend(on_floor) for p in body]
    both = front
    face = round_eyes(both, [(-0.13, 0.41, 0.1, 0.02), (0.13, 0.41, -0.1, 0.02)], 0.056, 0.56, out=0.42)
    face += grin(both, -0.135, 0.135, lambda u: 0.305 + 0.012 * u * u, lambda u: 0.305 + 0.012 * u * u - 0.1 * (1 - abs(u) ** 2.3) ** 0.65, '#7d2f3a', ('#f08a88', 0.05), 'hips', 0.005, 0.009, '#2f3a4b')
    lip = [(-0.205, 0.31, 0.012), (-0.13, 0.336, 0.017), (0, 0.33, 0.019), (0.13, 0.336, 0.017), (0.205, 0.31, 0.012)]
    face.append(tube([(x, both(x, z) - 0.006, z, w) for x, z, w in lip], light, 'hips', 10, 0.7, side=(0, 0, 1), steps=4, outline=0.6))
    face += [dab((0.028 * k, both(0.028, 0.372), 0.372), (0.2 * k, -1, 0.4), (0.005, 0.008, 0.003), '#3a475a', 'hips', seg=8, rows=6) for k in (1, -1)]
    face += [patch((0.2 * k, 0.345), oval(0.032, 0.021), both, '#e8979d', 'hips', 0.005) for k in (1, -1)]
    shine = [arc(c, r, [(-46, 42, 0.003), (-38, 54, 0.014), (-24, 60, 0.003)], light, 'hips', sink=0.9), dab_on(c, r, 10, 66, (0.02, 0.012, 0.004), light, 'hips'), dab_on(c, r, 28, 60, (0.011, 0.008, 0.004), light, 'hips')]
    feelers = []
    bones = {'root': (None, (0, 0, 0), (0, 0, 0.1)), 'hips': ('root', (0, 0, 0), (0, 0, 0.3)), 'head': ('hips', (0, -0.1, 0.3), (0, -0.1, 0.5)), 'eyes': ('hips', (0, -0.36, 0.41), (0, -0.36, 0.47)), 'tail1': ('hips', (0, 0.2, 0.22), (0, 0.45, 0.24)), 'tail2': ('tail1', (0, 0.5, 0.28), (0, 0.6, 0.48)), 'fin': ('hips', (0, 0.0, 0.5), (0, 0.06, 0.65)), 'drops': ('root', (0, 0, 0.5), (0, 0, 0.7))}
    fins = []
    for k, s in SIDES:
        bones[f'feeler{s}'] = ('hips', (0.19 * k, -0.33, 0.315), (0.32 * k, -0.35, 0.27))
        bones[f'armUp{s}'] = ('hips', (0.24 * k, -0.15, 0.17), (0.38 * k, -0.13, 0.08))
        feelers.append(tube([(0.17 * k, -0.35, 0.318, 0.02), (0.255 * k, -0.385, 0.262, 0.017), (0.345 * k, -0.37, 0.275, 0.014), (0.385 * k, -0.35, 0.37, 0.0125), (0.355 * k, -0.35, 0.455, 0.011), (0.372 * k, -0.35, 0.52, 0.0095), (0.41 * k, -0.35, 0.55, 0.0085)], dark, f'feeler{s}', 12, steps=6))
        fins += leaf_fin([(0.215 * k, -0.15, 0.175, 0.04), (0.32 * k, -0.17, 0.115, 0.07), (0.4 * k, -0.18, 0.065, 0.06), (0.44 * k, -0.18, 0.045, 0.02)], grey, ray, f'armUp{s}', (0.2 * k, 1, 0.2), 0.3)
        fins += leaf_fin([(0.0, 0.595, 0.47, 0.035), (0.075 * k, 0.615, 0.56, 0.06), (0.15 * k, 0.63, 0.645, 0.052), (0.185 * k, 0.635, 0.695, 0.008)], grey, ray, 'tail2', (1, 0, -0.7 * k), 0.28)
    fins += leaf_fin([(0, 0.0, 0.47, 0.06), (0, 0.045, 0.58, 0.062), (0, 0.105, 0.655, 0.042), (0, 0.135, 0.68, 0.008)], grey, ray, 'fin', (0, 1, -0.35), 0.28)
    drops = tear((0.32, 0.1, 0.62), 0.032, PALE, 'drops', (0, 0.5, 0)) + tear((0.4, 0.05, 0.56), 0.02, PALE, 'drops', (0, 0.8, 0)) + tear((-0.42, -0.1, 0.2), 0.024, PALE, 'drops', (0, -0.9, 0)) + tear((-0.4, -0.05, 0.3), 0.016, PALE, 'drops', (0, -0.6, 0)) + tear((0.46, 0.0, 0.24), 0.022, PALE, 'drops', (0, 1.0, 0))

    def flop(move, much=1.0, slam=0.0):
        def pose(t):
            out, a = move(t), TAU * t
            hit, wind = pulse(t, 0.38, 0.5, 0.65, 1) * slam, pulse(t, 0, 0.3, 0.38, 0.5) * slam
            out['tail1'] = {'turn': (0.1 * much * math.sin(a) - 0.35 * wind + 0.1 * hit, 0, 0.22 * much * math.sin(a))}
            out['tail2'] = {'turn': (0.2 * much * math.sin(a - 0.8) - 0.4 * wind + 0.75 * hit, 0, 0.3 * much * math.sin(a - 0.8))}
            out['fin'] = {'turn': (0.08 * math.sin(a), 0, 0)}
            for k, s in SIDES:
                out[f'feeler{s}'] = {'turn': (0.1 * math.sin(a + k), 0.12 * much * math.sin(a + 0.4) * k, 0.1 * math.cos(a) * k)}
                out[f'armUp{s}'] = {'turn': (0, (0.12 + 0.3 * much * math.sin(2 * a if much > 1 else a)) * -abs(k) * k, 0)}
            air = out['hips'].get('move', (0, 0, 0))[2]
            out['hips']['move'] = (0, *out['hips'].get('move', (0, 0, 0))[1:])
            q = max(0.02, 0.6 + 0.4 * math.sin(a + 1) + 1.2 * air)
            out['drops'] = {'size': (q, q, q), 'move': (0, 0, air + 0.02 * math.sin(a))}
            return out
        return pose
    clips = [('idle', 60, flop(blob_idle, 0.8)), ('walk', 26, flop(people._sized(blob_hop, 0.75), 1.4)), ('attack', 32, flop(people._sized(blob_attack, 0.9), 0.4, 1.0)), ('hurt', 24, flop(blob_hurt, 1.2))]
    return {'Body': body, 'Face': face, 'Shine': shine, 'Whiskers': feelers, 'Fins': fins, 'Drops': drops}, bones, clips, None


# ---- the drop of water with a leaf ---------------------------------------------------------------------------------------------------------------------------

def shizuku():
    blue, light, dark, leaf, leaf_dark = '#9bd8f7', '#d8f1fc', '#66b2e0', '#7fbf5c', '#5a9a44'
    rig = Rig(hip=0.16, leg_x=0.1, ankle=0.05, shoulder=(0.24, 0.42), arm=0.3, neck=0.6, top=0.95, eyes=(-0.25, 0.55))
    rows = [(0.115, 0, 0, 0.1, 0.09), (0.13, 0, 0, 0.17, 0.155), (0.19, 0, 0, 0.245, 0.22), (0.28, 0, 0, 0.287, 0.257), (0.37, 0, 0, 0.297, 0.265), (0.46, 0, 0, 0.283, 0.253), (0.56, 0, 0, 0.243, 0.218), (0.66, 0, 0, 0.187, 0.168), (0.76, 0, 0, 0.127, 0.114), (0.85, 0, 0, 0.073, 0.066), (0.91, 0, 0, 0.03, 0.028)]
    front = front_of(rows)
    body = [loft(rows, blue, 'spine', seg=50)]
    body += [line([(-0.2, 0.6, 0.003), (-0.165, 0.68, 0.017), (-0.125, 0.745, 0.004)], front, WHITE, 'spine', -0.004), line([(-0.225, 0.545, 0.003), (-0.218, 0.565, 0.011), (-0.21, 0.58, 0.003)], front, WHITE, 'spine', -0.003)]
    body += [line([(0.252, 0.3, 0.003), (0.24, 0.245, 0.013), (0.205, 0.2, 0.004)], front, light, 'spine', -0.003), line([(-0.12, 0.165, 0.002), (0.0, 0.158, 0.008), (0.12, 0.165, 0.002)], front, dark, 'spine', -0.002)]
    face = []
    for k in (1, -1):
        face += [patch((0.095 * k, 0.548), oval(0.0235, 0.033), front, '#2c3a4c', 'eyes', 0.004, 4, 24), patch((0.095 * k - 0.006, 0.561), oval(0.008, 0.01), front, WHITE, 'eyes', 0.008, 2, 12)]
    face += [line([(-0.034, 0.505, 0.003), (-0.015, 0.493, 0.0055), (0.015, 0.493, 0.0055), (0.034, 0.505, 0.003)], front, '#2c3a4c', 'spine', 0.004)]
    face += [patch((0.152 * k, 0.5), oval(0.034, 0.022), front, '#f7a99a', 'spine', 0.004) for k in (1, -1)]
    arms, legs = limbs(rig, blue, 0.043, 0.055, None, shoe=(0.062, 0.07, 0.045), high=0.2)
    for k, s in SIDES:
        arms += [blob(rig.along(k, 1.0), (0.05, 0.048, 0.05), blue, f'hand{s}', seg=20, rows=12)]
    fy = front(0, 0.38)
    held_ = [tube([(-0.2, fy + 0.0, 0.4, 0.02), (-0.12, fy - 0.06, 0.385, 0.036), (0.0, fy - 0.075, 0.355, 0.044), (0.11, fy - 0.055, 0.37, 0.034), (0.18, fy + 0.0, 0.385, 0.018)], WET, 'water', 14, steps=5), tube([(0.0, fy - 0.075, 0.35, 0.034), (0.006, fy - 0.08, 0.29, 0.018), (0.008, fy - 0.08, 0.25, 0.017)], WET, 'water', 12, steps=3)]
    held_ += [tube([(-0.17, fy - 0.03, 0.4, 0.028), (-0.235, fy - 0.05, 0.445, 0.019), (-0.3, fy - 0.06, 0.45, 0.02)], WET, 'water', 12, steps=3), tube([(-0.14, fy - 0.05, 0.4, 0.025), (-0.19, fy - 0.08, 0.36, 0.014), (-0.24, fy - 0.09, 0.355, 0.015)], WET, 'water', 10, steps=3), tube([(0.1, fy - 0.055, 0.38, 0.022), (0.125, fy - 0.075, 0.42, 0.013), (0.15, fy - 0.08, 0.425, 0.014)], WET, 'water', 10, steps=3)]
    held_ += [tube([(-0.12, fy - 0.092, 0.4, 0.002), (-0.01, fy - 0.114, 0.372, 0.008), (0.09, fy - 0.085, 0.385, 0.002)], WHITE, 'water', 6, steps=3, outline=0)]
    held_ += tear((-0.33, fy - 0.03, 0.54), 0.021, WET, 'water', (0, -0.8, 0)) + tear((-0.36, fy - 0.05, 0.37), 0.015, WET, 'water', (0, -1.2, 0)) + tear((0.24, fy - 0.06, 0.47), 0.015, WET, 'water', (0, 0.7, 0))
    n = 72
    edge = lambda a: 0.255 * (1 + 0.075 * math.sin(6 * a) + 0.03 * math.sin(11 * a + 1)) * (1 - 0.2 * math.exp(-((a + math.pi * 0.4) / 0.11) ** 2))
    drop = lambda t: 0.93 - 0.2 * t ** 1.7
    rings = []
    for t, low in ((0.12, 0.018), (0.5, 0.018), (0.93, 0.018), (1.0, 0.004), (0.96, 0.0), (0.75, 0.0), (0.5, 0.0), (0.25, 0.0), (0.08, 0.0)):
        rings.append([(edge(a) * t * math.cos(a), edge(a) * t * 0.93 * math.sin(a), drop(t) - low + 0.012 * t * t * math.sin(6 * a)) for a in (TAU * i / n - math.pi for i in range(n))])
    hat = [Part(*kit._rings(rings, (0, 0, drop(0.05) - 0.02), (0, 0, drop(0.02))), lambda x, y, z: leaf, 'leaf')]
    seg_ = n
    hat[0].colors = [leaf_dark if len(f) == 3 and 0 in f or max(f) <= 3 * seg_ else leaf for f in hat[0].faces]
    for i in range(9):
        a = TAU * i / 9 + 0.35
        pts = [(edge(a) * t * math.cos(a), edge(a) * t * 0.93 * math.sin(a), drop(t) + 0.012 * t * t * math.sin(6 * a) + 0.0005, 0.0045 * (1.1 - t)) for t in (0.05, 0.35, 0.65, 0.93)]
        hat.append(tube(pts, leaf_dark, 'leaf', 6, steps=2, outline=0))
    hat.append(tube([(0, 0, 0.92, 0.016), (0.008, 0, 0.97, 0.013), (0.035, 0, 1.015, 0.013), (0.068, 0, 1.03, 0.017)], leaf_dark, 'leaf', 10, steps=4))
    hat = [p.turn(0.05, 0.16, 0, about=(0, 0, 0.9)).move(0.0, 0.015, 0.015) for p in hat]
    bones = one_body(rig, leaf=('spine', (0, 0, 0.86), (0, 0, 0.98)), water=('spine', (0, -0.3, 0.37), (0, -0.3, 0.45)))

    def wet(move, much, hug=True):
        def pose(t):
            out = move(t)
            a = TAU * t
            was = out.get('spine', {}).get('turn', (0, 0, 0))
            out['spine'] = {'turn': was, 'size': flat(much * math.sin(2 * a))}
            out['leaf'] = {'turn': (0.1 * math.sin(2 * a - 1), 0.08 * math.sin(a - 0.6), 0)}
            k = 1 + 0.1 * math.sin(2 * a)
            out['water'] = {'size': (1 / k, k, 1 / k), 'turn': (0, 0.06 * math.sin(a), 0)}
            if hug:
                out['reachL'], out['reachR'] = (-0.33, -0.86, -0.1 + 0.03 * math.sin(a)), (0.33, -0.86, -0.1 + 0.03 * math.sin(a + 1))
            return out
        return pose

    def throw(t):
        out = wet(people._sized(attack, 0.6), 0.03, False)(t)
        wind, hit = pulse(t, 0, 0.3, 0.38, 0.5), pulse(t, 0.38, 0.5, 0.65, 1)
        for s, k in (('L', 1), ('R', -1)):
            rest, up, on_ = (-0.33 * k, -0.86, -0.1), (0.15 * k, -0.6, 0.65), (0.1 * k, -0.95, 0.2)
            out[f'reach{s}'] = tuple(p * (1 - wind - hit) + q * wind + w * hit for p, q, w in zip(rest, up, on_))
        out['water'] = {'move': (0, -0.22 * hit, 0.22 * wind + 0.1 * hit), 'size': (1 + 0.3 * hit,) * 3}
        return out
    clips = [('idle', 90, wet(people.idle, 0.015)), ('walk', 24, wet(small(WADDLE)[1][2], 0.035)), ('attack', 30, throw), ('hurt', 24, wet(people._sized(hurt, 0.6), 0.06))]
    return {'Drop': body, 'Face': face, 'Leaf': hat, 'Arms': arms, 'Legs': legs, 'Water': held_}, bones, clips, None


# ---- the boss: Aqua-Doragon ---------------------------------------------------------------------------------------------------------------------------------------

def aquadragon():
    blue, dark, light, cream, cream_line = '#84c4f3', '#4a90cc', '#c0e3fb', '#fbf1d9', '#e0c99c'
    teal, teal_light, teal_deep = '#8fe6e6', '#d3f8f5', '#35c5d6'
    rig = Rig(hip=0.21, leg_x=0.13, ankle=0.06, shoulder=(0.17, 0.455), arm=0.31, neck=0.49, top=0.95, eyes=(-0.2, 0.72))
    c, r = (0, -0.01, 0.69), (0.232, 0.2, 0.198)
    cheeks = lambda z: 1 + 0.085 * fade(-z, -0.74, -0.62)  # wider below the eyes
    fa = skin(c, r, 2.25)
    front = lambda x, z: c[1] + (fa(x / cheeks(z), z) - c[1]) * cheeks(z) ** 0.6
    head = [blob(c, r, blue, 'head', 2.25, 50, 30).bend(lambda x, y, z: (x * cheeks(z), c[1] + (y - c[1]) * cheeks(z) ** 0.6, z))]
    head += [arc(c, r, [(-46, 34, 0.003), (-40, 47, 0.015), (-30, 54, 0.003)], light, 'head', sink=0.9), dab_on(c, r, -48, 24, (0.011, 0.009, 0.004), light, 'head')]
    snout = (0, front(0, 0.655) + 0.012, 0.655)
    head += [blob(snout, (0.078, 0.04, 0.036), blue, 'head', seg=26, rows=14, outline=0.0), dab((0, snout[1] - 0.032, 0.682), (0, -1, 0.9), (0.03, 0.006, 0.003), light, 'head')]
    nose = skin(snout, (0.078, 0.04, 0.036))
    face = [line([(0.02 * k, 0.657, 0.0045), (0.034 * k, 0.663, 0.0055)], nose, DARK, 'head', 0.001, steps=1) for k in (1, -1)]
    face += eyes(front, 0.112, 0.725, 0.045, 0.058, '#3d2a26', (0.032, 0.046), look=(0.007, 0.0), rim=0.008)
    face += [patch((0.112 * k - 0.007 * k + 0.012, 0.706), oval(0.008, 0.009), front, '#7a5a50', 'eyes', 0.012, 2, 12) for k in (1, -1)]
    face += [line([(0.062 * k, 0.8, 0.0035), (0.085 * k, 0.815, 0.0075)], front, dark, 'head', 0.004, steps=1) for k in (1, -1)]
    low = lambda x, z: min(front(x, z), nose(x, z) if abs(x) < 0.076 and abs(z - snout[2]) < 0.034 else 0)
    face += [line([(-0.092, 0.614, 0.0035), (-0.055, 0.594, 0.0065), (0.0, 0.592, 0.007), (0.055, 0.606, 0.0068), (0.094, 0.632, 0.005)], low, DARK, 'head', 0.004), line([(0.082, 0.634, 0.0035), (0.097, 0.636, 0.0065), (0.106, 0.626, 0.0035)], low, DARK, 'head', 0.004), fang(0.052, 0.603, 0.0175, 0.034, low, 'head', 0.007), line([(0.0345, 0.602, 0.003), (0.052, 0.567, 0.0032), (0.0695, 0.608, 0.003)], low, DARK, 'head', 0.006, steps=0)]
    hz = 0.845
    horn = tear((0, -0.115, hz + 0.03), 0.056, teal, 'horn', (0.32, 0, 0), 1.05, 1.0, 28)
    horn += [q.turn(0.32, 0, 0).move(0, -0.115, hz + 0.03) for q in (dab((0, -0.05, -0.006), (0, -1, 0), (0.034, 0.042, 0.012), teal_deep, 'horn', seg=20, rows=8), dab((-0.013, -0.0605, 0.014), (-0.2, -1, 0.1), (0.008, 0.014, 0.003), WHITE, 'horn', seg=10, rows=6), dab((0.0, -0.036, 0.055), (0, -1, 0.6), (0.01, 0.018, 0.004), teal_light, 'horn', seg=10, rows=6))]
    ears = []
    for k, s in SIDES:
        ears += fin((0.205 * k, 0.02, 0.735), ((-34, 0.135), (-4, 0.125), (26, 0.15), (58, 0.225)), teal, blue, f'ear{s}', 0.018, 0.74, k, 0.0165, 0.3)
        ears.append(blob((0.212 * k, 0.018, 0.745), (0.035, 0.032, 0.05), blue, f'ear{s}', seg=16, rows=10, outline=0.6))
    rows = [(0.115, 0, 0.0, 0.1, 0.09), (0.13, 0, 0, 0.16, 0.145), (0.2, 0, 0, 0.196, 0.178), (0.3, 0, 0, 0.198, 0.178), (0.4, 0, 0, 0.18, 0.158), (0.48, 0, 0, 0.145, 0.126), (0.54, 0, 0, 0.11, 0.098)]
    fb = front_of(rows)
    body = [loft(rows, blue, 'spine', seg=46), patch((0, 0.295), oval(0.137, 0.165, 2.15), fb, dark, 'spine', 0.003, 6, 44), patch((0, 0.295), oval(0.132, 0.16, 2.15), fb, cream, 'spine', 0.0055, 6, 44)]
    body += [line([(-0.098, 0.2, 0.002), (0, 0.185, 0.0045), (0.098, 0.2, 0.002)], fb, cream_line, 'spine', 0.007)]
    arms = rig.arms(blue, ((-0.15, 0.062), (0.15, 0.066), (0.4, 0.062), (0.7, 0.056), (0.95, 0.05)))
    for k, s in SIDES:
        arms += fist(rig, k, s, 0.066, blue, 1.04)
        x, y, z = rig.along(k, 1.04)
        arms.append(tube([(x - 0.05 * k, y - 0.03, z + 0.03, 0.02), (x - 0.035 * k, y - 0.07, z + 0.012, 0.021), (x - 0.005 * k, y - 0.08, z + 0.008, 0.017)], blue, f'hand{s}', 10, steps=3, outline=0.8))
    legs = rig.leg_tubes(blue, 0.27, 0.06, 0.1, 0.072)
    for k, s in SIDES:
        x = rig.leg_x * k
        legs.append(blob((x, -0.025, 0.046), (0.085, 0.1, 0.05), blue, f'foot{s}', 2.3, 24, 12).bend(on_floor))
        legs += [blob((x + d, -0.108 + abs(d) * 0.35, 0.033), (0.028, 0.032, 0.03), blue, f'foot{s}', seg=14, rows=10).bend(on_floor) for d in (-0.05, 0.0, 0.05)]
    way = [(0, 0.09, 0.225, 0.125), (0.05, 0.22, 0.165, 0.1), (0.14, 0.31, 0.15, 0.08), (0.235, 0.34, 0.205, 0.062), (0.29, 0.34, 0.3, 0.042), (0.31, 0.335, 0.385, 0.02), (0.316, 0.333, 0.42, 0.006)]

    def follow(x, y, z):
        a, b_ = fade(y, 0.1, 0.22), fade(x + 0.5 * z, 0.16, 0.32)
        return {'hips': 1 - a, 'tail1': a * (1 - b_), 'tail2': a * b_}
    tail = [sectors(tube(way, blue, follow, 32, steps=7), 0, 32, lambda s_, c_: s_ > 0.62, cream)]
    W = 'wave'
    flame = lambda way_, seg: tube([(x, y, z, w * 0.62) for x, y, z, w in way_], teal, W, seg, 1.6, side=(0, 1, 0), steps=6)
    wave_ = [flame([(0.295, 0.35, 0.3, 0.03), (0.31, 0.355, 0.38, 0.075), (0.335, 0.36, 0.47, 0.09), (0.37, 0.365, 0.55, 0.078), (0.425, 0.37, 0.605, 0.052), (0.49, 0.37, 0.615, 0.038), (0.54, 0.37, 0.59, 0.022)], 22)]
    wave_ += [flame([(0.29, 0.355, 0.42, 0.06), (0.262, 0.355, 0.5, 0.042), (0.245, 0.355, 0.56, 0.024)], 16), flame([(0.37, 0.36, 0.46, 0.055), (0.435, 0.365, 0.475, 0.038), (0.495, 0.365, 0.465, 0.026)], 16)]
    for side in (-1, 1):  # deeper water inside, on both flat sides
        y = lambda w: 0.36 + side * w
        wave_ += [dab((0.325, y(0.05), 0.45), (-0.05, side, 0), (0.045, 0.075, 0.012), teal_deep, W, seg=22, rows=8), dab((0.362, y(0.041), 0.53), (0, side, 0), (0.03, 0.045, 0.01), teal_deep, W, seg=18, rows=8), dab((0.42, y(0.03), 0.6), (0, side, 0.3), (0.028, 0.013, 0.008), teal_light, W, seg=14, rows=6), dab((0.285, y(0.04), 0.47), (0, side, 0.1), (0.009, 0.026, 0.006), teal_light, W, seg=12, rows=6), dab((0.36, y(0.05), 0.505), (0, side, 0), (0.008, 0.008, 0.006), WHITE, W, seg=10, rows=6)]
    fit(wave_, 1.22, (0, 0, 0), (0.3, 0.35, 0.33))
    pool = puddle(0.4, 0.85, 'pool', 2)
    rng = random.Random(8)
    for i, a in enumerate((-2.75, -2.45, -0.75, -0.42, 1.1, 2.2)):
        x, y = 0.37 * math.cos(a), 0.32 * math.sin(a)
        h = 0.07 + 0.05 * rng.random()
        pool += [tube([(x, y, 0.01, 0.032), (x * 1.05, y * 1.05, h * 0.6, 0.018), (x * 1.14, y * 1.14, h, 0.013), (x * 1.2, y * 1.2, h * 1.05, 0.016)], WATER, 'pool', 10, steps=3).bend(on_floor)]
        pool += tear((x * 1.27, y * 1.27, h * 1.55), 0.016, PALE, 'pool', (0, 0.6 * math.copysign(1, x), 0), seg=12)
    neck, k_ = (0, 0, 0.5), 1.13
    for q in head + face + horn + ears:
        q.verts = (q.verts - neck) * k_ + neck
    bones = rig.bones()
    up_ = lambda *p: tuple(a + (b - a) * k_ for a, b in zip(neck, p))
    bones['eyes'] = ('head', up_(0, -0.2, 0.725), up_(0, -0.2, 0.785))
    bones.update({'horn': ('head', up_(0, -0.1, hz), up_(0, -0.13, hz + 0.12)), 'tail1': ('hips', (0, 0.12, 0.21), (0.14, 0.31, 0.16)), 'tail2': ('tail1', (0.18, 0.33, 0.17), (0.3, 0.34, 0.36)), W: ('tail2', (0.3, 0.35, 0.34), (0.37, 0.36, 0.55)), 'pool': ('root', (0, 0, 0), (0, 0, 0.1)), **{f'ear{s}': ('head', up_(0.2 * k, 0.02, 0.735), up_(0.32 * k, 0.04, 0.8)) for k, s in SIDES}})

    def flows(move, much=1.0, whip=0.0):
        def pose(t):
            out, a = move(t), TAU * t
            hit = whip * pulse(t, 0.38, 0.5, 0.65, 1)
            out['tail1'] = {'turn': (0.05 * much * math.sin(a), 0, 0.14 * much * math.sin(a) + 0.5 * hit)}
            out['tail2'] = {'turn': (0.08 * much * math.sin(a - 0.7), 0.1 * much * math.sin(a - 0.7), 0.14 * much * math.sin(a - 0.7))}
            k = 0.05 * math.sin(2 * a)
            out[W] = {'turn': (0, 0.12 * math.sin(a - 1.2), 0), 'size': (1 - k, 1 + 1.5 * k, 1 - k)}
            out['horn'] = {'size': (1 - k * 0.6, 1 + k, 1 - k * 0.6)}
            for m, s in SIDES:
                out[f'ear{s}'] = {'turn': (0, 0.1 * much * math.sin(2 * a + 1) * m, 0.1 * math.sin(2 * a) * m)}
            out['pool'] = {'size': (1 + 0.025 * math.sin(2 * a), 1 + 0.25 * math.sin(2 * a + 1), 1 + 0.025 * math.sin(2 * a))}
            return out
        return pose
    proud = lambda m: held(m, R=((-0.62, -0.42, 0.42), None), L=((0.16, -0.36, -0.55), None))
    blow = strike((-0.62, -0.42, 0.42), (-0.6, 0.25, 0.35), (0.15, -0.98, 0.1), (0, 0, 0), (0, 0, 0), (0, 0, 0), people._sized(attack, 0.8))
    punch = lambda t: {q: v for q, v in blow(t).items() if q != 'gripR'}
    heavy = lambda m: people._sized(m, 0.7)
    clips = [('idle', 90, flows(proud(people.idle))), ('walk', 30, flows(heavy(waddle), 1.6)), ('attack', 32, flows(punch, 0.6, 1.0)), ('hurt', 24, flows(heavy(hurt), 1.4)), ('jump', 36, flows(jump, 1.2))]
    return {'Body': body, 'Head': head, 'Face': face, 'Horn': horn, 'Ears': ears, 'Arms': arms, 'Legs': legs, 'Tail': tail, 'Wave': wave_, 'Puddle': pool}, bones, clips, rig.hip


MODELS = {
    'kappa': monster('kappa', 'Kappa', kappa, 1.05, gloss=0.15),
    'rainboy': rain_child('rainboy', 'Rain boy'),
    'terubozu': monster('terubozu', 'Teru-teru-bozu', terubozu, 1.1),
    'kasa': monster('kasa', 'Hopping umbrella', kasa, 1.15),
    'toad': monster('toad', 'Bubble toad', toad, 1.1, gloss=0.2),
    'amabie': monster('amabie', 'Amabie', amabie, 1.1, gloss=0.25),
    'sawagani': monster('sawagani', 'Straw hat crab', sawagani, 1.0, gloss=0.15),
    'umibozu': monster('umibozu', 'Umibozu', umibozu, 1.2, gloss=0.2),
    'namazu': monster('namazu', 'Rumble catfish', namazu, 1.2, gloss=0.25),
    'shizuku': monster('shizuku', 'Water drop', shizuku, 1.0, gloss=0.25),
    'aquadragon': monster('aquadragon', 'Aqua-Doragon', aquadragon, 2.2, 0.8, gloss=0.15),
}
