# Author: Vu Le Minh
"""Bosses out of folk tales with fur, frost and manes: Nekomata, Yuki-onna, the nine-tailed fox, Komainu and Shisa."""
from bosses_folk import bow_knot
from bosses_parts import *  # noqa: F403
from monsters_evening import flower, shell


def lock(center, radius, way, w, color, bone, flat_=0.42, outline=0.8, seg=12):
    """A lock of hair over a ball: (degrees to its left, degrees up, distance off the ball), pointed at the end."""
    pts = [on(center, radius, a, e, h) for a, e, h in way]
    m = len(pts) // 2
    n = (pts[m] - Vector(center)).normalized()
    side = (pts[-1] - pts[0]).cross(n)
    n_ = len(pts) - 1
    wide = [w * k for k in np.interp([i / n_ for i in range(n_ + 1)], (0, 0.3, 0.6, 0.85, 1), (0.6, 0.95, 1, 0.6, 0.06))]
    return tube([(*p, q) for p, q in zip(pts, wide)], color, bone, seg, flat_, side=tuple(side.normalized()), steps=4, outline=outline)


def brushy(way, color, tip, bone, start=0.66, spikes=9, reach=0.16, seg=26, flat_=1.0, side=(0, 1, 0)):
    """A bushy tail whose colored tip runs into the fur in points. way: (x, y, z, radius)."""
    pts = smooth_path(way, 8)
    n = len(pts) - 1
    i0 = round(start * n)
    parts = [tube(way, color, bone, seg, flat_, side=side, steps=6), tube([(x, y, z, r * 1.02 + 0.002) for x, y, z, r in pts[i0:]], tip, bone, seg, flat_, side=side, steps=0, outline=0.5)]
    if flat_ < 1:
        return parts
    tan = np.gradient(pts[:, :3], axis=0)
    for s in range(spikes):
        a, long = TAU * s / spikes, reach * (0.7 + 0.45 * (s % 2))
        run = []
        for q in range(5):
            i = max(0, min(n, round(i0 + 2 - (long * n + 2) * q / 4)))
            t = Vector(tan[i]).normalized()
            u = (Vector(side) - t * t.dot(Vector(side))).normalized()
            v, r = t.cross(u), pts[i][3]
            run.append((*(Vector(pts[i][:3]) + (u * math.cos(a) + v * math.sin(a)) * (r - 0.002)), r * 0.42 * (1 - q / 4) + 0.001))
        parts.append(tube(run, tip, bone, 8, 0.3, side=tuple(v * math.cos(a) - u * math.sin(a)), steps=2, outline=0))
    return parts


def flake(p, n, r, color, bone, w=0.12, outline=0.7, deep=1.0):
    """A snow crystal lying on a surface."""
    n, p = Vector(n).normalized(), Vector(p)
    u = Vector((0, 0, 1)).cross(n).normalized()
    v = n.cross(u)
    at_ = lambda a, q: p + (u * math.sin(a) + v * math.cos(a)) * r * q
    parts = [dab(p, n, (r * 0.24, r * 0.24, r * w * 1.1 * deep), color, bone, outline, 14, 8)]
    for i in range(6):
        a = TAU * i / 6
        parts.append(tube([(*at_(a, 0.1), r * w), (*at_(a, 1.0), r * w)], color, bone, 8, deep, side=tuple(at_(a + math.pi / 2, 1) - p), steps=1, outline=outline))
        for q, l in ((0.48, 0.3), (0.76, 0.24)):
            for k in (1, -1):
                e = at_(a, q) + (at_(a + 0.95 * k, 1) - p) * l
                parts.append(tube([(*at_(a, q), r * w * 0.85), (*e, r * w * 0.8)], color, bone, 8, deep, side=tuple((e - at_(a, q)).cross(n)), steps=1, outline=outline))
    return parts


TWIG = (((0, 0), (0.06, 0.45), (0.0, 1.0)), ((0.03, 0.2), (-0.2, 0.42), (-0.5, 0.5)), ((-0.22, 0.42), (-0.32, 0.6), (-0.3, 0.8)), ((0.05, 0.42), (0.25, 0.6), (0.55, 0.68)), ((0.27, 0.6), (0.3, 0.78), (0.42, 0.95)), ((0.02, 0.68), (-0.1, 0.8), (-0.16, 0.95)))


def twig(place, u, v, s, bone, color='#ffffff', lean=0.0, core=(0, 0, 0.4), w=0.05, lift=0.004):
    """A bare branch in the snow, painted on cloth."""
    c, d = math.cos(lean), math.sin(lean)
    at_ = lambda a, b: (u + s * (a * c + b * d), v + s * (b * c - a * d))
    return [brush(place, [(*at_(*a), s * w * k) for a, k in zip(way, (1, 0.85, 0.55))], color, bone, lift, 4, core) for way in TWIG]


# ---- the cat with two tails -----------------------------------------------------------------------------------------------

def nekomata():
    fur, dark, soft = '#514a5c', '#403949', '#645b70'
    lilac, cream, grey = '#9a80b4', '#f7e8d6', '#cbbfbd'
    rig = Rig(hip=0.12, leg_x=0.12, ankle=0.045, shoulder=(0.165, 0.4), arm=0.22, neck=0.48, top=0.95, eyes=(-0.22, 0.66))
    coat_ = lambda x, y, z: tones((dark, fur, soft), 0.2 + z * 1.2)
    trunk, rows, rad = lathe([(0.05, 0.1), (0.06, 0.19), (0.11, 0.245), (0.18, 0.25), (0.28, 0.222), (0.38, 0.19), (0.45, 0.15), (0.5, 0.08)], coat_, depth=0.86, seg=54)
    front = front_of(rows)
    heart = []
    for i in range(40):
        a = TAU * i / 40
        x, z = 0.122 * math.cos(a), 0.1 * math.sin(a)
        z += 0.018 * abs(math.sin(4 * a)) * (math.sin(a) > 0) - 0.03 * max(0, math.sin(a)) * (1 - min(1, abs(x) / 0.05))
        heart.append((x * (1 - 0.18 * max(0, -math.sin(a))), z))
    body = [trunk, seal(at_front(front), (0, 0.19), heart, grey, 'spine', 0.005, 5, (0, 0, 0.2))]
    legs = []
    for k, s in SIDES:
        x = rig.leg_x * k
        legs += [tube([(x, 0, 0.17, 0.085), (x, 0, 0.09, 0.079)], coat_, rig.leg_bone(s), 22, steps=2), blob((x, -0.02, 0.036), (0.083, 0.098, 0.044), cream, f'foot{s}', 2.4, 26, 14).bend(on_floor)]
        legs += [line([(x + d, 0.05, 0.002), (x + d, 0.034, 0.004), (x + d, 0.018, 0.002)], skin((x, -0.02, 0.036), (0.083, 0.098, 0.044), 2.4), '#a08478', f'foot{s}', 0.002, steps=2) for d in (-0.026, 0.026)]
    arms = rig.arms(coat_, ((-0.2, 0.052), (0.2, 0.062), (0.6, 0.064), (0.85, 0.058)))
    for k, s in SIDES:
        p = Vector(rig.along(k, 0.98))
        arms.append(blob(p, (0.057, 0.055, 0.057), cream, f'hand{s}', 2.1, 24, 14))
        arms += [tube([(p.x + d * k - 0.003 * k, p.y - 0.052, p.z - 0.024, 0.0015), (p.x + d * k, p.y - 0.049, p.z - 0.038, 0.0035), (p.x + d * k + 0.003 * k, p.y - 0.038, p.z - 0.05, 0.002)], '#a08478', f'hand{s}', 6, steps=2, outline=0) for d in (-0.012, 0.014)]
    # face
    c, r = (0, 0, 0.665), (0.225, 0.195, 0.165)
    F = skin(c, r, 2.1)
    H = at_front(F)
    head = [blob(c, r, fur, 'head', 2.1, 44, 26)]
    rim = [(0.0, 0.12), (0.028, 0.055), (0.055, 0.012), (0.1, -0.005), (0.122, -0.035), (0.098, -0.05), (0.107, -0.068), (0.075, -0.075), (0.06, -0.1), (0.0, -0.112)]
    rim = rim + [(-x, z) for x, z in rim[-2:0:-1]]
    face = [seal(H, (0, 0.645), rim[::-1], cream, 'head', 0.004, 5, c)]
    for k in (1, -1):
        face.append(patch((0.104 * k, 0.648), oval(0.061, 0.046, 2.3), F, '#fff6ea', 'eyes', 0.0065, 5, 36))
        face.append(patch((0.1 * k, 0.647), oval(0.0355, 0.042), F, '#a8732f', 'eyes', 0.0085, 4, 30))
        face.append(patch((0.1 * k, 0.64), oval(0.0285, 0.0305), F, '#dfa64a', 'eyes', 0.0105, 4, 26))
        face.append(patch((0.1 * k, 0.65), oval(0.0085, 0.027), F, '#33232c', 'eyes', 0.0125, 3, 20))
        face.append(patch((0.1 * k - 0.013, 0.666), oval(0.0095, 0.0105), F, WHITE, 'eyes', 0.0145, 2, 14))
        face.append(line([(0.043 * k, 0.652, 0.003), (0.062 * k, 0.681, 0.0075), (0.104 * k, 0.695, 0.0095), (0.148 * k, 0.678, 0.0085), (0.178 * k, 0.677, 0.0015)], F, '#2c2433', 'eyes', 0.0095))
        face.append(line([(0.075 * k, 0.604, 0.0015), (0.108 * k, 0.6, 0.003), (0.145 * k, 0.612, 0.0015)], F, '#5b4650', 'eyes', 0.008))
        face += [line([(0.128 * k, z, 0.003), (0.17 * k, z + d, 0.0042), (0.2 * k, z + 1.6 * d, 0.0015)], F, cream, 'head', 0.006) for z, d in ((0.594, 0.002), (0.574, -0.004))]
        face += blush(F, 0.1, 0.578, '#efb8a4', 0.02, 0.012)[:1] if k > 0 else []
    face.append(patch((0, 0.603), lambda a: (0.0125 * math.cos(a), 0.0085 * math.sin(a)), F, '#b06a68', 'head', 0.0095, 3, 16))
    face.append(line([(-0.043, 0.587, 0.002), (-0.027, 0.577, 0.0042), (-0.01, 0.58, 0.0042), (0, 0.59, 0.0042), (0.01, 0.58, 0.0042), (0.027, 0.577, 0.0042), (0.043, 0.587, 0.002)], F, '#4a333a', 'head', 0.008))
    # ears and untidy hair
    ears = []
    for k in (1, -1):
        ears.append(tube([(0.15 * k, 0.0, 0.78, 0.085), (0.187 * k, -0.005, 0.875, 0.072), (0.218 * k, -0.01, 0.955, 0.034), (0.232 * k, -0.01, 1.0, 0.004)], fur, 'head', 20, 0.45, steps=4))
        ears.append(tube([(0.165 * k, -0.032, 0.8, 0.055), (0.192 * k, -0.036, 0.875, 0.05), (0.216 * k, -0.026, 0.942, 0.018), (0.225 * k, -0.018, 0.97, 0.002)], '#dba08f', 'head', 16, 0.25, steps=4, outline=0))
        for i, (dx, z, l) in enumerate(((0.128, 0.83, 0.07), (0.15, 0.835, 0.085), (0.175, 0.83, 0.075), (0.2, 0.815, 0.055))):
            ears.append(tube([(dx * k, -0.055, z - 0.04, 0.02), (dx * k, -0.062, z, 0.021), ((dx + 0.008) * k, -0.05, z + l * 0.7, 0.002)], cream, 'head', 10, 0.6, steps=3, outline=0.4))
    hc, hr = (0, 0.012, 0.7), (0.243, 0.215, 0.2)
    hair = [mantle(lambda a, e: on(hc, hr, math.degrees(a), e), lambda a: 34 - 66 * fade(abs((a + math.pi) % TAU - math.pi), 0.95, 1.5), 90, fur, 'head', 0.02, 84, 8, hc)]
    L = lambda way, w, tone=fur, f=0.42: hair.append(lock(hc, hr, way, w, tone, 'head', f))
    for k in (1, -1):
        L([(6 * k, 74, 0.012), (12 * k, 45, 0.026), (15 * k, 22, 0.03), (13 * k, 4, 0.022)], 0.05)
        L([(22 * k, 66, 0.012), (32 * k, 40, 0.028), (38 * k, 20, 0.034), (34 * k, 3, 0.03)], 0.055)
        L([(45 * k, 55, 0.012), (55 * k, 28, 0.03), (62 * k, 2, 0.04), (58 * k, -22, 0.055)], 0.058, soft)
        L([(60 * k, 35, 0.012), (74 * k, 8, 0.03), (76 * k, -22, 0.045), (62 * k, -48, 0.05)], 0.06)
        L([(70 * k, 28, 0.01), (84 * k, 6, 0.035), (92 * k, -8, 0.075), (98 * k, -10, 0.14)], 0.055)  # flying ends
        L([(80 * k, 8, 0.01), (92 * k, -14, 0.035), (98 * k, -28, 0.075), (104 * k, -32, 0.13)], 0.055, soft)
        L([(88 * k, -4, 0.01), (96 * k, -30, 0.03), (92 * k, -50, 0.05), (80 * k, -66, 0.07)], 0.055)
        L([(34 * k, 60, 0.026), (47 * k, 33, 0.043), (54 * k, 12, 0.05), (50 * k, -6, 0.05)], 0.027, lilac, 0.5)
        L([(64 * k, 14, 0.026), (74 * k, -14, 0.047), (72 * k, -34, 0.056), (60 * k, -50, 0.056)], 0.027, lilac, 0.5)
        for a, low in ((112, -60), (136, -54), (160, -62)):
            L([(a * k, 30, 0.012), (a * k, -5, 0.03), ((a + 3) * k, -36, 0.045), ((a + 9) * k, low, 0.07)], 0.066, (fur, soft)[a == 136])
        L([(125 * k, 36, 0.03), (132 * k, 10, 0.045), (138 * k, -14, 0.055), (132 * k, -34, 0.056)], 0.024, lilac, 0.5)
        L([(104 * k, 30, 0.01), (110 * k, 4, 0.04), (116 * k, -10, 0.08), (120 * k, -10, 0.13)], 0.05)
    L([(0, 78, 0.02), (-2, 50, 0.034), (-3, 26, 0.036), (1, 8, 0.028)], 0.045, soft)
    L([(180, 34, 0.02), (180, 0, 0.034), (180, -34, 0.045), (180, -64, 0.06)], 0.066)
    L([(-22, 72, 0.035), (-14, 54, 0.045), (2, 36, 0.046), (14, 30, 0.042)], 0.024, lilac, 0.5)
    for k, l in ((1, 0.05), (-1, 0.075)):
        hair.append(tube([(0.005 * k, 0.0, 0.905, 0.012), (0.03 * k, -0.01, 0.945, 0.0125), (0.03 * k + l * k, -0.02, 0.945, 0.0015)], fur, 'head', 10, 0.6, steps=4))
    for part in (head, face, ears, hair):  # a big head on a small body
        fit(part, 1.09, (0, 0, 0), (0, 0, 0.5))
    # scarf, bell and cherry flowers
    rose, wine = '#ad5055', '#843a42'
    ring = lambda a, z, w: (0.178 * math.sin(a), -0.155 * math.cos(a) - 0.012, z + 0.012 * math.cos(a) * -1, w)
    scarf = [tube([ring(TAU * i / 28, 0.482, 0.038 + 0.004 * math.sin(3 * TAU * i / 28)) for i in range(28)], rose, 'spine', 16, 0.75, side=(0, 0, 1), steps=0, closed=True)]
    scarf += [tube([(*(Vector(ring(a + 0.06 * j, 0.482 + dz * (1 - 0.6 * j), 0)[:3]) + Vector((math.sin(a), -math.cos(a), 0)) * 0.03), w) for j, w in ((-2, 0.0015), (0, 0.0035), (2, 0.0015))], wine, 'spine', 6, steps=3, outline=0) for a, dz in ((-0.8, 0.008), (0.25, -0.008), (-0.3, 0.004), (2.4, 0.006), (-2.4, -0.004), (3.1, 0.006))]
    kx, ky, kz = 0.135, -0.185, 0.452
    scarf.append(tube([(kx, ky, kz, 0.022), (kx + 0.055, ky - 0.012, kz + 0.035, 0.05), (kx + 0.12, ky + 0.01, kz + 0.025, 0.056), (kx + 0.145, ky + 0.02, kz + 0.02, 0.04)], rose, 'scarf', 16, 0.4, side=(0, 0, 1), steps=5))
    scarf.append(tube([(kx, ky, kz, 0.02), (kx + 0.05, ky - 0.006, kz - 0.02, 0.036), (kx + 0.105, ky + 0.006, kz - 0.045, 0.042)], rose, 'scarf', 16, 0.35, side=(0.4, 0, 1), steps=5))
    scarf.append(tube([(kx, ky, kz, 0.026), (kx + 0.012, ky - 0.028, kz - 0.09, 0.05), (kx + 0.022, ky - 0.03, kz - 0.2, 0.062)], rose, 'scarf', 18, 0.24, side=(1, 0, 0), steps=6, round_ends=False))
    scarf.append(blob((kx, ky - 0.012, kz), (0.035, 0.03, 0.038), rose, 'scarf', 2.3, 20, 12))
    flat_at = lambda u, v: Vector((u, ky - 0.0135 - 0.03 * fade(kz - v, 0.02, 0.1) - 0.24 * 0.058, v))
    for u, v, q in ((kx + 0.03, kz - 0.115, 0.026), (kx + 0.003, kz - 0.165, 0.0175), (kx + 0.048, kz - 0.172, 0.0165)):
        scarf += flower(flat_at, u, v, q, '#f8dccb', '#c9785f', 'scarf', u * 9, 0.003, (u, 0.1, v))
    chime = bell(0, -0.225, 0.4, 0.058, 'chime') + [hoop((0, -0.215, 0.462), 0.013, 0.005, '#a87f35', 'chime', axis='y', seg=16)]
    tails, bones = [], rig.bones()
    for k, s in SIDES:
        way = [(0.05 * k, 0.16, 0.13, 0.05), (0.2 * k, 0.26, 0.105, 0.088), (0.36 * k, 0.275, 0.15, 0.11), (0.48 * k, 0.24, 0.27, 0.112), (0.51 * k, 0.21, 0.4, 0.09), (0.46 * k, 0.19, 0.51, 0.05), (0.42 * k, 0.18, 0.565, 0.003)]
        hold = lambda x, y, z, s=s: (lambda t: {f'tail{s}1': 1 - t, f'tail{s}2': t})(fade(abs(x) + z, 0.42, 0.62))
        tails += brushy(way, fur, lilac, hold, 0.62, 9, 0.15)
        pts = smooth_path(way, 8)
        for t, turn in ((0.3, 1), (0.42, 1), (0.54, 1), (0.66, 1), (0.78, 1), (0.5, -1), (0.66, -1), (0.8, -1)):  # the fur stands off along the tail
            i = round(t * (len(pts) - 1))
            p, r_ = Vector(pts[i][:3]), pts[i][3]
            d = (Vector(pts[i + 1][:3]) - Vector(pts[i - 1][:3])).normalized()
            o = Vector((d.z * k, 0, -d.x * k)).normalized() * turn
            tails.append(tube([(*(p + o * r_ * 0.55 - d * 0.03), 0.045), (*(p + o * r_ * 0.86 + d * 0.035), 0.044), (*(p + o * r_ * 1.2 + d * 0.125), 0.003)], lilac if t > 0.6 else fur, hold, 14, 0.8, side=(0, 1, 0), steps=5, outline=0.8))
        bones[f'tail{s}1'] = ('spine', (0.05 * k, 0.16, 0.13), (0.36 * k, 0.27, 0.15))
        bones[f'tail{s}2'] = (f'tail{s}1', (0.38 * k, 0.27, 0.17), (0.5 * k, 0.21, 0.42))
    bones.update(chime=('spine', (0, -0.215, 0.46), (0, -0.215, 0.36)), scarf=('spine', (kx, ky, kz), (kx, ky, kz - 0.2)))
    clips = lively(calm(swapped(BIPED, walk=waddle), 0.6) + JUMP, tailL1=(0.05, 0.14, 0.3), tailL2=(0.06, 0.2, 1.1), tailR1=(0.05, -0.14, 0.6), tailR2=(0.06, -0.2, 1.4), chime=(0.12, 0.1, 0.5), scarf=(0.08, 0.05, 0.9))
    return {'Body': body, 'Legs': legs, 'Arms': arms, 'Head': head, 'Face': face, 'Ears': ears, 'Hair': hair, 'Scarf': scarf, 'Bell': chime, 'Tails': tails}, bones, clips, None


# ---- the snow maiden --------------------------------------------------------------------------------------------------------

def yukionna():
    ice, deep, blue, snow = '#c3cfe6', '#94a8cc', '#86aacd', '#f8f7fb'
    silver, silver_dark, silver_light = '#d5d1e2', '#c1bdd4', '#e6e3ee'
    flesh = '#fbe4d8'
    rig = Rig(hip=0.24, leg_x=0.068, ankle=0.06, shoulder=(0.088, 0.6), arm=0.3, neck=0.655, top=1.0, eyes=(-0.14, 0.757))
    # the robe opens like a bell
    top_, rows, rad = lathe([(0.45, 0.1), (0.52, 0.1), (0.58, 0.108), (0.625, 0.098), (0.655, 0.055), (0.668, 0.03)], ice, depth=0.82, seg=44)
    front = front_of(rows)
    skirt_r = lambda z: float(np.interp(z, (0.17, 0.2, 0.28, 0.38, 0.47), (0.232, 0.226, 0.195, 0.146, 0.102)))
    fold = lambda a, z: 1 + 0.045 * (1 - fade(z, 0.2, 0.46)) * math.cos(9 * a)
    skirt = lambda a, z: Vector((skirt_r(z) * fold(a, z) * math.sin(a), -0.86 * skirt_r(z) * fold(a, z) * math.cos(a), z + 0.012 * (1 - fade(z, 0.18, 0.35)) * math.cos(9 * a)))
    hold = lambda x, y, z: (lambda t, q: {'hips': 1 - t, 'legUpL': t * q, 'legUpR': t * (1 - q)})(0.6 * (1 - fade(z, 0.17, 0.4)), fade(x, -0.1, 0.1))
    robe = [top_, shell(lambda s, t: skirt(TAU * s, 0.47 - 0.3 * t), 108, 10, 0.012, ice, hold)]
    robe.append(mantle(lambda a, z: skirt(a, z) + Vector((0, 0, 0.012 * math.sin(5 * a + 1) * fade(z, 0.18, 0.22))), lambda a: 0.163, 0.4, snow, hold, 0.0135, 108, 4, (0, 0, 0.2), end=0.212))
    print_at = lambda u, v: skirt(u / 0.2, v)
    for u, v, s, l in ((0.115, 0.215, 0.1, 0.1), (0.2, 0.225, 0.075, 0.35), (-0.15, 0.22, 0.085, -0.15), (-0.255, 0.22, 0.095, 0.1), (0.33, 0.22, 0.095, -0.1), (0.46, 0.22, 0.1, 0.12), (0.62, 0.22, 0.105, -0.1), (-0.4, 0.22, 0.1, -0.2), (-0.52, 0.22, 0.08, 0.2)):
        robe += twig(print_at, u, v, s, hold, '#f4f6fc', l, (0, 0, 0.3))
    robe.append(brush(print_at, [(-0.03, 0.465, 0.009), (-0.035, 0.36, 0.014), (-0.036, 0.26, 0.018), (-0.037, 0.18, 0.02)], snow, hold, 0.0065, 6, (0, 0, 0.3)))
    robe += [brush(print_at, [(u, 0.45, 0.0008), (u * 1.05, 0.38, 0.0022), (u * 1.08, 0.3, 0.0008)], deep, hold, 0.003, 4, (0, 0, 0.3)) for u in (0.06, -0.12, 0.16, -0.22, 0.4, 0.5, 0.62, 0.75, 0.88)]
    for x0, x1, dz in ((-0.062, 0.034, 0.0), (0.062, -0.034, 0.004)):
        robe.append(line([(x0, 0.655, 0.0125), ((x0 + x1) / 2, 0.61, 0.0135), (x1, 0.555, 0.0125)], front, snow, 'spine', 0.004 + dz, outline=0.5))
    robe.append(hoop((0, 0.008, 0.654), (0.066, 0.06), 0.0145, snow, 'spine', seg=32, outline=0.6))
    waist = round_about(rad, 0.82)
    robe += [mantle(waist, lambda a: 0.474, 0.62, blue, 'spine', 0.018, 56, 3, (0, 0, 0.52), end=0.572)]
    robe += [mantle(waist, lambda a, z=z: z, 0.62, '#6f94bd', 'spine', 0.0195, 56, 1, (0, 0, 0.52), 0.3, end=z + 0.011) for z in (0.481, 0.554)]
    robe += twine([((0.1 + 0.022) * math.sin(TAU * i / 24), -(0.1 + 0.024) * 0.82 * math.cos(TAU * i / 24), 0.523) for i in range(25)], 0.0085, snow, '#a9b6d2', 'spine', 16, steps=3)
    y0 = front(0, 0.523) - 0.03
    robe += flake((0, y0 - 0.008, 0.527), (0, -1, 0), 0.04, snow, 'spine', 0.13, 0.7)
    for k in (1, -1):
        robe.append(tube([(0, y0, 0.518, 0.005), (0.022 * k, y0 - 0.006, 0.497, 0.006), (0.024 * k, y0 - 0.004, 0.474, 0.005)], '#6f94bd', 'tassels', 8, steps=3, outline=0.6))
        robe += tassel(0.024 * k, y0 - 0.004, 0.48, 0.065, 0.0165, snow, '#a9b6d2', 'tassels')
    # the great bow at the back
    at_ = (0, 0.125, 0.545)
    big = bow_knot(at_, 0.18, blue, '#5f85b0', 'bow', deep=0.5)
    for i, p in enumerate(big):
        p.turn(0, 0, math.pi, about=at_)
    plane = lambda off: (lambda u, v: Vector((u, at_[1] + off, v)))
    for k in (1, -1):
        big += twig(plane(0.017), 0.05 * k, 0.4, 0.06, 'bow', '#eef3fb', 0.2 * k, (0, 0, 0.45), lift=0.002)
        big += flake((0.1 * k, 0.153, 0.555), (0, 1, 0), 0.026, '#eef3fb', 'bow', 0.12, 0, 0.6)
    # sleeves with a border of snow
    sleeves, arms = [], []
    for k, s in SIDES:
        side = Vector((0.7071 * k, 0, 0.7071))
        shape = lambda t: float(np.interp(t, (-0.15, 0.1, 0.4, 0.75, 1.0), (0.04, 0.054, 0.076, 0.112, 0.128)))
        deepness = lambda t: float(np.interp(t, (0, 1.0), (0.95, 0.6)))
        axis = lambda t, k=k: Vector(rig.along(k, t, (0, 0, -0.045 * t * t)))
        place = lambda phi, t, axis=axis, side=side: axis(t) + side * shape(t) * math.cos(phi) + Vector((0, -1, 0)) * shape(t) * deepness(t) * math.sin(phi)
        hold_s = rig.arm_bone(k, s)
        sleeves.append(shell(lambda q, t, place=place: place(TAU * q, -0.12 + 1.1 * t), 40, 10, 0.008, lambda x, y, z: ice, hold_s))
        band_ = lambda a, v, place=place: place(a, v - 0.035 * math.sin(3 * a) * fade(-v, -0.9, -0.82))
        ring = []
        for v, up in ((0.8, -0.002), (0.81, 0.007), (0.86, 0.0115), (0.95, 0.0125), (1.0, 0.011), (1.015, 0.004), (1.0, -0.008), (0.93, -0.01)):
            row = []
            for i in range(40):
                a = TAU * i / 40
                p, m = band_(a, v), axis(v)
                row.append(tuple(p + (p - m).normalized() * up))
            ring.append(row)
        sleeves.append(Part(*kit._rings(ring, tuple(axis(0.82)), tuple(axis(0.9))), snow, hold_s))
        for phi, t, z_, l in ((1.35, 0.8, 0.1, 0.0), (2.1, 0.8, 0.075, 0.2), (0.75, 0.8, 0.07, -0.2)):
            sleeves += twig(lambda u, v, place=place, phi=phi: place(phi + u * 9.5 * k, 0.8 - v / 0.3), 0, 0.0, z_, hold_s, '#f4f6fc', l * k, tuple(axis(0.6)), lift=0.0035)
            sleeves += twig(lambda u, v, place=place, phi=phi: place(-phi + u * 9.5 * k, 0.8 - v / 0.3), 0, 0.0, z_, hold_s, '#f4f6fc', l * k, tuple(axis(0.6)), lift=0.0035)
        arms += [tube([(*rig.along(k, 0.55), 0.026), (*axis(0.86), 0.026)], flesh, hold_s, 12, steps=2), blob(axis(0.9), (0.031, 0.026, 0.031), flesh, f'hand{s}', seg=16, rows=10)]
    legs = []
    for k, s in SIDES:
        x = rig.leg_x * k
        legs += [tube([(x, 0, 0.3, 0.042), (x, 0, 0.12, 0.04)], flesh, rig.leg_bone(s), 16, steps=2), tube([(x, 0, 0.135, 0.054), (x, 0, 0.05, 0.057)], '#eceaf3', f'legLow{s}', 22, steps=2), blob((x, -0.018, 0.04), (0.062, 0.084, 0.047), '#f3f1f8', f'foot{s}', 2.5, 26, 14).bend(on_floor)]
        legs.append(blob((x, 0, 0.128), (0.066, 0.066, 0.03), snow, f'legLow{s}', 2.4, 26, 12))
        legs += [blob((x + 0.06 * math.sin(a), -0.06 * math.cos(a), 0.128 + 0.008 * math.sin(3.1 * i)), (0.021, 0.021, 0.026), snow, f'legLow{s}', seg=12, rows=8, outline=0.8) for i, a in enumerate(TAU * j / 11 for j in range(11))]
    # head
    c, r = (0, -0.005, 0.765), (0.148, 0.136, 0.112)
    F = skin(c, r, 2.1)
    head = [blob(c, r, flesh, 'head', 2.1, 40, 24), tube([(0, 0, 0.62, 0.036), (0, 0, 0.69, 0.036)], flesh, 'head', 16, steps=1)]
    face = blush(F, 0.088, 0.722, '#f6bcae', 0.024, 0.014)
    for k in (1, -1):
        x, z = 0.066 * k, 0.757
        face += [patch((x, z), oval(0.0335, 0.0345, 2.3), F, '#ffffff', 'eyes', 0.004, 4, 30), patch((x - 0.002 * k, z), oval(0.0245, 0.0335), F, '#4f74a8', 'eyes', 0.006, 4, 28), patch((x - 0.002 * k, z - 0.009), oval(0.019, 0.0225), F, '#83addb', 'eyes', 0.0075, 3, 24), patch((x - 0.002 * k, z + 0.004), oval(0.0095, 0.0145), F, '#2d4468', 'eyes', 0.009, 3, 18), patch((x - 0.0105, z + 0.0145), oval(0.0075, 0.0085), F, WHITE, 'eyes', 0.0105, 2, 12)]
        face.append(line([(0.029 * k, 0.775, 0.0025), (0.045 * k, 0.791, 0.0055), (0.068 * k, 0.797, 0.0068), (0.093 * k, 0.787, 0.0062), (0.108 * k, 0.778, 0.0012)], F, '#4c5578', 'eyes', 0.0075))
        face.append(line([(0.05 * k, 0.721, 0.001), (0.069 * k, 0.7185, 0.0022), (0.088 * k, 0.725, 0.001)], F, '#c08d8c', 'eyes', 0.005))
        face.append(line([(0.045 * k, 0.822, 0.0012), (0.068 * k, 0.828, 0.0028), (0.09 * k, 0.822, 0.0012)], F, '#a9a4c2', 'head', 0.005))
    face.append(line([(-0.016, 0.7, 0.0015), (0, 0.6945, 0.0036), (0.016, 0.7, 0.0015)], F, '#a8645f', 'head', 0.004))
    # silver hair down to the shoulders
    hc, hr = (0, 0.012, 0.815), (0.172, 0.16, 0.165)
    tone = (silver, silver_light, silver_dark)
    hair = [mantle(lambda a, e: on(hc, hr, math.degrees(a), e), lambda a: 26 - 78 * fade(abs((a + math.pi) % TAU - math.pi), 0.95, 1.45), 90, silver, 'head', 0.018, 84, 8, hc)]
    L = lambda way, w, q=0, f=0.4: hair.append(lock(hc, hr, way, w, tone[q], 'head', f))
    for k in (1, -1):
        L([(5 * k, 78, 0.012), (10 * k, 50, 0.022), (14 * k, 26, 0.025), (13 * k, 6, 0.02)], 0.036)
        L([(16 * k, 72, 0.012), (26 * k, 46, 0.024), (33 * k, 24, 0.028), (32 * k, 3, 0.024)], 0.04, 1)
        L([(34 * k, 64, 0.012), (44 * k, 40, 0.026), (50 * k, 14, 0.03), (47 * k, -10, 0.027)], 0.042)
        L([(50 * k, 50, 0.012), (60 * k, 14, 0.03), (62 * k, -22, 0.036), (50 * k, -50, 0.03)], 0.045, 1)
    for i, a in enumerate(range(62, 299, 17)):  # the bob: down, then outward
        k = 1 if a <= 180 else -1
        b = a if a <= 180 else a - 360
        out_ = 0.022 + 0.034 * fade(180 - abs(b), 40, 95)
        d = on((0, 0, 0), (1, 0.93, 1), b, 0)
        p = lambda q, z: (hc[0] + d.x * q, hc[1] + d.y * q, z)
        hair.append(tube([(*p(0.162, 0.87), 0.036), (*p(0.202, 0.79), 0.05), (*p(0.21 + out_ * 0.7, 0.71), 0.052), (*p(0.198 + out_ * 0.8, 0.645), 0.04), (*p(0.19 + out_ * (1.0 + 0.9 * (i % 2)), 0.603 + 0.022 * (i % 2)), 0.004)], tone[i % 3], 'hair', 14, 0.5, side=(d.y, -d.x, 0), steps=5, outline=0.8))
    for k in (1, -1):
        hair.append(tube([(0.15 * k, -0.065, 0.8, 0.03), (0.17 * k, -0.095, 0.73, 0.036), (0.155 * k, -0.115, 0.665, 0.026), (0.115 * k, -0.125, 0.64, 0.003)], silver_light, 'hair', 14, 0.5, steps=5, outline=0.8))
        n = on((0, 0, 0), (1, 1, 1), 48 * k, 24)
        hair += flake(on(hc, hr, 48 * k, 24, 0.05), n, 0.052, '#ffffff', 'head', 0.14, 0.9)
    bones = rig.bones()
    bones.update(hair=('head', (0, 0.01, 0.8), (0, 0.01, 0.64)), tassels=('spine', (0, y0, 0.518), (0, y0, 0.42)), bow=('spine', at_, (0, 0.13, 0.38)))
    clips = lively(calm(BIPED, 0.55) + JUMP, hair=(0.03, 0.03, 0.8), tassels=(0.12, 0.08, 0.5), bow=(0.05, 0.04, 0.9))
    return {'Robe': robe, 'Bow': big, 'Sleeves': sleeves, 'Hands': arms, 'Boots': legs, 'Head': head, 'Face': face, 'Hair': hair}, bones, clips, None


# ---- the fox with nine tails -----------------------------------------------------------------------------------------------------

def kyubi():
    fur, shade, light, scarlet, deep = '#f6e8d2', '#e2cbb0', '#fcf3e4', '#d2564a', '#a63c3c'
    high = 0.2
    legs_at = {'FL': (0.095, -0.03), 'FR': (-0.095, -0.03), 'BL': (0.105, 0.26), 'BR': (-0.105, 0.26)}
    bones = four_bones(high, (0, -0.04, 0.42), (-0.28, 0.575), ((0, 0.34, 0.27), (0, 0.42, 0.34), (0, 0.44, 0.45)))
    bones.pop('tail2')
    tone = lambda x, y, z: tones((shade, fur, light), 0.25 + 1.6 * z)
    body = [tube([(0, -0.06, 0.4, 0.13), (0, 0.0, 0.31, 0.168), (0, 0.13, 0.27, 0.16), (0, 0.25, 0.265, 0.165), (0, 0.33, 0.27, 0.12)], tone, 'body', 40, steps=6)]
    for s, (x, y) in legs_at.items():
        bones[f'leg{s}'] = ('body', (x, y, high), (x, y, high * 0.5))
        bones[f'paw{s}'] = (f'leg{s}', (x, y, high * 0.5), (x, y, 0.03))
        hold = leg_of(s, high)
        if s[0] == 'B':
            body.append(blob((x * 1.12, y - 0.01, 0.2), (0.09, 0.125, 0.12), tone, hold, seg=26, rows=16))
        body += [tube([(x, y, high + 0.06, 0.075), (x, y, 0.1, 0.062), (x, y, 0.05, 0.063)], tone, hold, 20, steps=3), blob((x, y - 0.025, 0.036), (0.069, 0.086, 0.043), light, f'paw{s}', 2.4, 24, 14).bend(on_floor)]
        body += [line([(x + d, 0.05, 0.0018), (x + d, 0.034, 0.0036), (x + d, 0.018, 0.0018)], skin((x, y - 0.025, 0.036), (0.069, 0.086, 0.043), 2.4), '#8d6a5e', f'paw{s}', 0.002, steps=2) for d in (-0.022, 0.022)]
    cc, cr = (0, -0.05, 0.33), (0.155, 0.125, 0.125)
    body += tufts(cc, cr, [(a, e, s) for e, n, s0 in ((22, 11, 1.0), (-6, 9, 1.05), (-34, 6, 1.1)) for a, _, s in ring_of(e, n * 2, 0, s0, lambda a: abs(a) > 98) for _ in (0,)], fur, 'body', 0.085, 0.05, 1.0, 0.35)
    # head
    c, r = (0, -0.1, 0.6), (0.232, 0.19, 0.172)
    F = skin(c, r, 2.1)
    H = at_front(F)
    head = [blob(c, r, lambda x, y, z: tones((shade, fur, light), 0.75 + z / 0.4), 'head', 2.1, 48, 28)]
    y1 = F(0, 0.535)
    m, mr = (0, y1 + 0.02, 0.527), (0.082, 0.06, 0.05)
    M = skin(m, mr)
    head.append(blob(m, mr, light, 'head', 2.0, 30, 18, 0))
    for k in (1, -1):
        for x, z, dx, dz, w in ((0.2, 0.575, 0.09, -0.018, 0.06), (0.185, 0.525, 0.085, -0.045, 0.055), (0.15, 0.48, 0.055, -0.055, 0.048)):
            head.append(tube([((x - 0.05) * k, -0.12, z, w), (x * k, -0.12, z - 0.008, w * 0.88), ((x + dx) * k, -0.11, z + dz, 0.003)], fur, 'head', 14, 0.7, side=(0, 0, 1), steps=4))
        e = [(0.13 * k, -0.07, 0.72, 0.088), (0.165 * k, -0.075, 0.82, 0.071), (0.193 * k, -0.08, 0.91, 0.035), (0.21 * k, -0.08, 0.965, 0.003)]
        head += brushy(e, fur, scarlet, 'head', 0.5, 0, 0, 22, 0.45, (1, 0, 0))
        head.append(tube([(0.142 * k, -0.105, 0.735, 0.056), (0.168 * k, -0.109, 0.82, 0.045), (0.192 * k, -0.1, 0.895, 0.016), (0.2 * k, -0.092, 0.925, 0.002)], '#dc9482', 'head', 16, 0.22, steps=4, outline=0))
        head += [tube([((0.112 + 0.026 * i) * k, -0.125, 0.72, 0.022), ((0.114 + 0.026 * i) * k, -0.134, 0.752, 0.021), ((0.122 + 0.024 * i) * k, -0.122, 0.8 - 0.012 * abs(i - 1), 0.002)], light, 'head', 10, 0.6, steps=3, outline=0.4) for i in range(4)]
    head += [tube([(x, -0.13, 0.755, 0.022), (x * 1.3, -0.14, 0.785, 0.019), (x * 2.2, -0.135, 0.815 - abs(x) * 0.6, 0.002)], fur, 'head', 10, 0.7, steps=3, outline=0.8) for x in (-0.028, 0.0, 0.03)]
    face = []
    P = lambda way, tone_=scarlet, lift=0.005: face.append(brush(H, way, tone_, 'head', lift, 6, c))
    dia = lambda w, h: [(w * math.copysign(abs(math.cos(a)) ** 1.6, math.cos(a)), h * math.copysign(abs(math.sin(a)) ** 1.6, math.sin(a))) for a in (TAU * i / 32 for i in range(32))]
    face += [seal(H, (0, 0.672), dia(0.031, 0.066), scarlet, 'head', 0.005, 4, c), seal(H, (0, 0.672), dia(0.0165, 0.038), fur, 'head', 0.0068, 3, c), seal(H, (0, 0.672), dia(0.006, 0.017), scarlet, 'head', 0.0086, 2, c)]
    for k in (1, -1):
        P([(0.05 * k, 0.642, 0.001), (0.059 * k, 0.662, 0.0095), (0.073 * k, 0.69, 0.001)])
        P([(0.082 * k, 0.652, 0.001), (0.093 * k, 0.663, 0.006), (0.106 * k, 0.68, 0.001)])
        for z, d, l in ((0.552, 0.012, 1.0), (0.522, -0.002, 1.05), (0.494, -0.014, 0.8)):
            P([(0.135 * k, z, 0.0012), (0.165 * k, z + d * 0.6, 0.0075), ((0.165 + 0.04 * l) * k, z + d * 1.5, 0.001)])
        x, z = 0.097 * k, 0.578
        face += [patch((x, z), oval(0.0385, 0.041, 2.2), F, '#352a42', 'eyes', 0.005, 5, 34), patch((x, z - 0.012), oval(0.0275, 0.0245), F, '#64547c', 'eyes', 0.0072, 4, 26), patch((x, z + 0.002), oval(0.013, 0.019), F, '#2a2036', 'eyes', 0.009, 3, 18), patch((x - 0.0135, z + 0.0165), oval(0.0105, 0.0115), F, WHITE, 'eyes', 0.0108, 2, 14)]
        face.append(line([(0.053 * k, 0.583, 0.002), (0.069 * k, 0.612, 0.0055), (0.1 * k, 0.624, 0.0072), (0.13 * k, 0.612, 0.0066), (0.16 * k, 0.618, 0.001)], F, '#35283c', 'eyes', 0.0085))
        face.append(line([(0.132 * k, 0.602, 0.005), (0.15 * k, 0.6, 0.001)], F, '#35283c', 'eyes', 0.0085, steps=1))
    face.append(blob((0, M(0, 0.545) - 0.002, 0.546), (0.0205, 0.014, 0.0135), '#3a2b33', 'head', 2.2, 18, 10, 0.5))
    face += [line([(0, 0.535, 0.003), (0, 0.522, 0.0038)], M, '#4a333a', 'head', 0.003, steps=1), line([(-0.043, 0.518, 0.002), (-0.024, 0.507, 0.004), (0, 0.521, 0.004), (0.024, 0.507, 0.004), (0.043, 0.518, 0.002)], M, '#4a333a', 'head', 0.003)]
    # collar of rope, bow, bell and tassels
    cords = twine([(0.152 * math.sin(TAU * i / 24), -0.055 - 0.14 * math.cos(TAU * i / 24), 0.435 - 0.02 * math.cos(TAU * i / 24)) for i in range(25)], 0.0165, scarlet, deep, 'body', 17, steps=4)
    by, bz = -0.222, 0.412
    for k in (1, -1):
        cords += twine([(0, by, bz), (0.05 * k, by - 0.016, bz + 0.036), (0.112 * k, by - 0.012, bz + 0.03), (0.13 * k, by - 0.004, bz - 0.015), (0.085 * k, by - 0.012, bz - 0.042), (0.03 * k, by - 0.006, bz - 0.022), (0, by, bz - 0.004)], 0.0145, scarlet, deep, 'bow', 9, steps=6)
        cords += twine([(0.008 * k, by - 0.004, bz - 0.01), (0.045 * k, by - 0.014, bz - 0.06), (0.068 * k, by - 0.012, bz - 0.12)], 0.0125, scarlet, deep, 'bow', 4, steps=6)
        cords += tassel(0.07 * k, by - 0.012, bz - 0.115, 0.095, 0.028, scarlet, deep, 'bow')
    cords.append(blob((0, by - 0.012, bz + 0.003), (0.026, 0.022, 0.027), scarlet, 'bow', seg=18, rows=12))
    cords += bell(0, by - 0.045, bz - 0.062, 0.046, 'bow')
    # a fan of nine tails
    tails = []
    fan = [(0.0, 0.985, 0.02, 0.0)]
    for k in (1, -1):
        fan += [(0.37 * k, 0.86, -0.01, 0.3), (0.53 * k, 0.61, -0.04, 0.5), (0.55 * k, 0.325, -0.07, 0.6), (0.42 * k, 0.09, -0.1, 0.45)]
    for i, (x, z, dy, bend) in enumerate(fan):
        a = Vector((0.05 * (x > 0) - 0.05 * (x < 0), 0.36, 0.29))
        b = Vector((x, 0.44 + dy + (0.05 if i == 0 else 0), z))
        d = b - a
        up = Vector((-d.z, 0, d.x)).normalized() * (1 if x > 0 else -1)
        p = lambda q, h: a + d * q - up * h * bend * d.length * (1 if x else 0) + Vector((0, 0.09 * math.sin(math.pi * min(1, q * 1.1)), 0))
        w = 0.09 if i else 0.1
        way = [(*p(0, 0), 0.045), (*p(0.25, 0.1), w * 0.8), (*p(0.52, 0.17), w * 1.08), (*p(0.76, 0.13), w * 0.86), (*p(0.92, 0.02), w * 0.4), (*p(1.02, -0.09), 0.003)]
        bone = f'brush{i}'
        bones[bone] = ('tail1', tuple(a), tuple(p(0.6, 0.16)))
        tails += brushy(way, tone, scarlet, bone, 0.6, 9, 0.13, 26)
    waves = {f'brush{i}': (0.05 + 0.01 * (i % 3), 0.045 * (1 if x >= 0 else -1), 0.55 * i) for i, (x, *_) in enumerate(fan)}
    bones['bow'] = ('body', (0, by, bz), (0, by, bz - 0.12))
    clips = lively(calm(FOUR, 0.8) + [('jump', 36, leap)], bow=(0.1, 0.07, 0.5), **waves)
    return {'Body': body, 'Head': head, 'Face': face, 'Cords': cords, 'Tails': tails}, bones, clips, None


def leap(t):
    """Up from all four legs and down again."""
    low, air = pulse(t, 0, 0.18, 0.22, 0.32) + pulse(t, 0.72, 0.8, 0.84, 1), math.sin(math.pi * fade(t, 0.25, 0.75))
    out = {'body': {'move': (0, 0, 0.42 * air - 0.05 * low), 'turn': (0.18 * math.cos(math.pi * fade(t, 0.25, 0.75)) * air, 0, 0)}, 'tail1': {'turn': (-0.35 * air, 0, 0)}, 'head': {'turn': (0.12 * low - 0.08 * air, 0, 0)}}
    for leg in LEGS:
        k = -1 if leg[0] == 'F' else 1
        out[f'leg{leg}'] = {'turn': (0.55 * k * air + 0.25 * k * low, 0, 0)}
        out[f'paw{leg}'] = {'turn': (0.35 * air, 0, 0)}
    return out


# ---- the two stone guards -------------------------------------------------------------------------------------------------------------

def steps(move, k):
    """The same movement with smaller steps, for short thick legs."""
    def pose(t):
        out = move(t)
        for b, w in out.items():
            if b[:3] in ('leg', 'paw') and 'turn' in w:
                w['turn'] = tuple(v * k for v in w['turn'])
        return out
    return pose


def guard(coat_, mane, shade, ink, stone):
    """A sitting lion dog. stone: Komainu, grey with a bib and a bell; otherwise Shisa, painted, with fangs."""
    high = 0.24
    legs_at = {'FL': (0.15, -0.09), 'FR': (-0.15, -0.09), 'BL': (0.215, 0.24), 'BR': (-0.215, 0.24)}
    bones = four_bones(high, (0, -0.04, 0.48), (-0.31, 0.715), ((0, 0.4, 0.22), (0, 0.47, 0.42), (0, 0.47, 0.62)))
    dark, base, light = coat_
    tone = lambda x, y, z: tones((dark, base, light), 0.3 + z * 1.3)
    hair = lambda x, y, z: tones(mane, 0.45 + z * 1.6)
    body = [tube([(0, -0.03, 0.47, 0.17), (0, 0.0, 0.35, 0.205), (0, 0.14, 0.25, 0.215), (0, 0.29, 0.21, 0.2), (0, 0.37, 0.2, 0.13)], tone, 'body', 40, steps=6)]
    for s, (x, y) in legs_at.items():
        k = 1 if x > 0 else -1
        bones[f'leg{s}'] = ('body', (x, y, high), (x, y, high * 0.5))
        bones[f'paw{s}'] = (f'leg{s}', (x, y, high * 0.5), (x, y, 0.03))
        hold = leg_of(s, high)
        if s[0] == 'F':
            body.append(tube([(x * 0.86, y + 0.02, 0.44, 0.1), (x, y, 0.32, 0.122), (x * 1.02, y - 0.01, 0.17, 0.104), (x * 1.04, y - 0.015, 0.06, 0.098)], tone, hold, 28, steps=4))
            foot, fr = (x * 1.05, y - 0.05, 0.048), (0.113, 0.125, 0.058)
        else:
            body.append(blob((x, y, 0.2), (0.135, 0.185, 0.18), tone, hold, 2.2, 32, 20))
            foot, fr = (x * 1.28, y - 0.13, 0.044), (0.098, 0.13, 0.054)
        body.append(blob(foot, fr, tone, f'paw{s}', 2.5, 30, 16).bend(on_floor))
        G = skin(foot, fr, 2.5)
        body += [line([(foot[0] + d, 0.078, 0.002), (foot[0] + d * 1.05, 0.05, 0.0048), (foot[0] + d * 1.05, 0.022, 0.0025)], G, ink, f'paw{s}', 0.002, steps=2) for d in (-0.038, 0.038)]
        # swirls on shoulder and haunch
        if s[0] == 'F':
            p, n, q = Vector((x + 0.088 * k, y - 0.07, 0.31)), Vector((0.85 * k, -0.6, 0.12)), 0.062
        else:
            p, n, q = Vector((x + 0.118 * k, y - 0.03, 0.24)), Vector((1.0 * k, -0.28, 0.2)), 0.085
        n = n.normalized()
        if stone:
            body += curl(p, n, q, tone, ink, hold, 0.42, 1.5, k, 1.1, 0.062, 0)
        else:
            u = Vector((0, 0, 1)).cross(n).normalized() * k  # toward the back
            v = Vector((0, 0, 1)) - n * n.z
            green, rim_ = '#6d8a62', '#ecdca9'
            for w_, tone_, up in ((1.17, rim_, 0.0), (0.98, green, 0.006)):
                body.append(dab(p + n * up, n, (q * w_, q * w_, q * 0.34), tone_, hold, 0.8 if up == 0 else 0, 26, 12))
                flame = [(-0.25, 0.75, 0.42), (0.55, 0.85, 0.4), (1.15, 1.25, 0.24), (1.35, 1.75, 0.03)] if s[0] == 'F' else [(0.2, -0.7, 0.45), (0.85, -0.85, 0.42), (1.35, -1.25, 0.26), (1.45, -1.75, 0.03)]
                grow = (0.14 if up == 0 else -0.03) * q
                body.append(tube([(*(p + n * (up - 0.012 - 0.004 * i) + u * a * q + v * b * q), max(0.003, r_ * q + grow * (i < 3))) for i, (a, b, r_) in enumerate(flame)], tone_, hold, 14, 0.4, side=tuple(v), steps=4, outline=0.8 if up == 0 else 0))
            body += curl(p + n * 0.007, n, q * 0.86, green, rim_, hold, 0.36, 1.35, k, 1.1, 0.085, 0)
    # the big quiet head
    c, r = (0, -0.09, 0.685), (0.262, 0.212, 0.2)
    F = skin(c, r, 2.4)
    head = [blob(c, r, tone, 'head', 2.4, 50, 30)]
    m, mr = (0, F(0, 0.63) + 0.035, 0.632), (0.158, 0.075, 0.083)
    M = skin(m, mr, 2.2)
    head.append(blob(m, mr, tone, 'head', 2.2, 36, 20, 0.0))
    eye = '#2f3350'
    face = []
    for k in (1, -1):
        face += [patch((0.138 * k, 0.716), oval(0.0325, 0.0375), F, eye, 'eyes', 0.005, 4, 30), patch((0.138 * k - 0.0105, 0.7295), oval(0.0085, 0.0095), F, WHITE if not stone else '#cfd3e2', 'eyes', 0.0075, 2, 12)]
    y0 = M(0, 0.678)
    if stone:
        face.append(blob((0, y0 + 0.004, 0.685), (0.036, 0.022, 0.017), '#5f5a66', 'head', 2.2, 24, 12, 0.6))
        face.append(tube([(0, y0 - 0.006, 0.675, 0.004), (0, y0 - 0.008, 0.655, 0.0045)], ink, 'head', 8, steps=1, outline=0))
        mouth = [(-0.092, 0.644, 0.003), (-0.07, 0.625, 0.0062), (-0.03, 0.626, 0.0062), (0, 0.65, 0.0062), (0.03, 0.626, 0.0062), (0.07, 0.625, 0.0062), (0.092, 0.644, 0.003)]
    else:
        face.append(blob((0, y0 - 0.002, 0.69), (0.047, 0.03, 0.022), '#a05a42', 'head', 2.3, 26, 14, 0.8))
        face += [dab((0.018 * k, y0 - 0.029, 0.683), (0.1 * k, -1, -0.4), (0.0085, 0.006, 0.004), '#6b372c', 'head', seg=12, rows=6) for k in (1, -1)]
        mouth = [(-0.122, 0.655, 0.003), (-0.1, 0.634, 0.0062), (-0.05, 0.625, 0.0062), (0, 0.647, 0.0062), (0.05, 0.625, 0.0062), (0.1, 0.634, 0.0062), (0.122, 0.655, 0.003)]
        for k in (1, -1):
            y = M(0.088, 0.62)
            face.append(tube([(0.08 * k, y - 0.004, 0.632, 0.021), (0.081 * k, y - 0.008, 0.612, 0.0155), (0.082 * k, y - 0.004, 0.585, 0.003)], '#fdf4e4', 'head', 12, 0.6, steps=3, outline=0.8))
    face.append(line(mouth, M, ink, 'head', 0.004, steps=6))
    for k in (1, -1):
        head.append(tube([(0.2 * k, -0.06, 0.845, 0.085), (0.262 * k, -0.075, 0.905, 0.082), (0.322 * k, -0.085, 0.965, 0.042), (0.355 * k, -0.085, 0.998, 0.006)], tone, 'head', 20, 0.5, side=(0.7 * k, 0, -0.7), steps=4))
        head.append(tube([(0.225 * k, -0.105, 0.855, 0.052), (0.27 * k, -0.114, 0.905, 0.05), (0.316 * k, -0.106, 0.952, 0.02), (0.332 * k, -0.098, 0.968, 0.002)], shade, 'head', 16, 0.25, side=(0.7 * k, 0, -0.7), steps=4, outline=0))
    # a mane of snail curls
    locks = [blob((0, -0.04, 0.845), (0.18, 0.18, 0.125), hair, 'head', 2.2, 34, 20), blob((0, 0.04, 0.69), (0.275, 0.17, 0.215), hair, 'head', 2.2, 36, 22)]
    C = lambda x, y, z, n, w, flip=1, start=0.6, bone='head', thick=0.62: locks.extend(curl((x, y, z), n, w, hair, ink, bone, thick, 1.4, flip, start, 0.062, seg=24))
    for k in (1, -1):
        C(0.062 * k, -0.285, 0.812, (0.1 * k, -1, 0.25), 0.058, k, 0.4)  # brows
        C(0.158 * k, -0.27, 0.826, (0.3 * k, -1, 0.25), 0.066, -k, 2.4)
        C(0.236 * k, -0.215, 0.795, (0.7 * k, -1, 0.1), 0.054, k, 0.6)
        C(0.312 * k, -0.1, 0.765, (0.75 * k, -0.7, 0.1), 0.075, k, 0.3)  # cheeks
        C(0.338 * k, -0.085, 0.64, (0.8 * k, -0.7, 0), 0.082, -k, 1.5)
        C(0.295 * k, -0.12, 0.52, (0.7 * k, -0.75, -0.2), 0.077, k, 0.7)
        C(0.202 * k, -0.225, 0.478, (0.4 * k, -1, -0.2), 0.07, -k, 1.0)
        C(0.345 * k, 0.04, 0.72, (1.0 * k, 0.2, 0.2), 0.088, -k, 0.4)
        C(0.335 * k, 0.05, 0.56, (1.0 * k, 0.15, -0.1), 0.088, k, 0.8)
        C(0.25 * k, 0.05, 0.86, (0.8 * k, 0.5, 0.7), 0.085, k, 0.2)
        C(0.24 * k, 0.165, 0.73, (0.6 * k, 1, 0.2), 0.1, k, 0.5)  # behind
        C(0.23 * k, 0.17, 0.565, (0.55 * k, 1, -0.1), 0.095, -k, 0.9)
        C(0.1 * k, 0.215, 0.62, (0.2 * k, 1, 0), 0.1, k, 1.2)
        C(0.105 * k, 0.165, 0.81, (0.3 * k, 1, 0.7), 0.1, -k, 0.2)
        if not stone:
            C(0.122 * k, -0.268, 0.458, (0.2 * k, -1, -0.3), 0.056, k, 0.7)
            C(0.04 * k, -0.285, 0.45, (0.05 * k, -1, -0.3), 0.05, -k, 0.7)
    C(0.0, 0.225, 0.72, (0, 1, 0.3), 0.105, 1, 0.3)
    C(0.0, 0.195, 0.52, (0, 1, -0.2), 0.09, -1, 0.3)
    # bib or collar
    top, R, half = 0.475, 0.268, 1.12
    long = 0.265 if stone else 0.2
    cloth, cloth_dark = ('#4d8583', '#39696a') if stone else ('#6d8a62', '#547049')

    def bib(u, v):
        a = u / R
        return Vector((R * 0.92 * math.sin(a), -(R + 0.026 * math.sin(math.pi * min(1, max(0, (top - v) / long)))) * math.cos(a), v))
    low = lambda a: top - 0.03 - (long - 0.03) * math.sqrt(max(0, 1 - (a / half) ** 2))
    fn = lambda s, t: (lambda a: bib(a * R, top - (top - low(a)) * t))(half * (2 * s - 1))
    chest = [shell(fn, 34, 8, 0.012, cloth, 'body')]
    edge = [half * (2 * i / 32 - 1) for i in range(33)]
    chest.append(tube([(*bib(a * R, low(a)), 0.0085 if stone else 0.0115) for a in edge], cloth_dark if stone else '#ecdca9', 'body', 10, steps=0, outline=0.8))
    collar = [((R - 0.02) * math.sin(TAU * i / 30), 0.01 - (R - 0.03) * math.cos(TAU * i / 30), 0.462 + 0.0 * i, 0.021) for i in range(30)]
    chest.append(tube(collar, cloth, 'body', 12, 0.6, side=(0, 0, 1), steps=0, closed=True))
    if stone:
        waves = [(x, z) for z, row in ((0.312, (-0.17, -0.0567, 0.0567, 0.17)), (0.288, (-0.1133, 0.0, 0.1133)), (0.264, (-0.0567, 0.0567)), (0.24, (0.0,))) for x in row]
        chest += seigaiha(bib, waves, 0.052, 'body', None, '#efdfc0', (0.88, 0.5), 0.09, (0, 0, 0.35), -9, 0.004)
        chime = bell(0, -0.345, 0.372, 0.078, 'chime') + [hoop((0, -0.33, 0.456), 0.017, 0.0065, '#a87f35', 'chime', axis='y', seg=18)]
        bones['chime'] = ('body', (0, -0.31, 0.455), (0, -0.33, 0.33))
    else:
        for u, v, q, f in ((0.055, 0.345, 0.046, 1), (-0.055, 0.345, 0.046, -1), (0.155, 0.385, 0.04, 1), (-0.155, 0.385, 0.04, -1)):
            p = bib(u, v)
            n = Vector((math.sin(u / R), -math.cos(u / R), 0))
            chest += curl(p + n * 0.002, n, q, cloth, '#ecdca9', 'body', 0.2, 1.35, f, 2.2, 0.1, 0)
        chime = []
    # the tail curls up behind
    tail = []
    if stone:
        t_tone = tone
        lower = (0.02, 0.47, 0.265)
        tail += [blob(lower, (0.158, 0.13, 0.158), t_tone, 'tail1', seg=34, rows=20), blob((-0.035, 0.5, 0.535), (0.125, 0.115, 0.125), t_tone, 'tail2', seg=30, rows=18)]
        tail.append(tube([(0.15, 0.47, 0.31, 0.06), (0.14, 0.49, 0.43, 0.075), (0.07, 0.5, 0.56, 0.075), (-0.02, 0.5, 0.61, 0.055)], t_tone, 'tail2', 18, 0.85, steps=5))
        spots = ((lower, (0.158, 0.13, 0.158), 'tail1', 1), ((-0.035, 0.5, 0.535), (0.125, 0.115, 0.125), 'tail2', -1))
    else:
        t_tone = lambda x, y, z: tones(('#a8472f', '#c95f3e', '#d9744f'), 0.5 + z)
        lower = (0.0, 0.45, 0.235)
        tail.append(blob(lower, (0.198, 0.135, 0.198), t_tone, 'tail1', seg=40, rows=24))
        for dx, w, l in ((0.0, 0.085, 0.0), (0.03, 0.055, -0.045)):
            tail.append(tube([(-0.09 + dx, 0.44 + dx, 0.36, w), (-0.09 + dx, 0.455 + dx, 0.47 + l, w * 0.95), (-0.03 + dx, 0.45 + dx, 0.565 + l, w * 0.75), (0.06 + dx, 0.44 + dx, 0.6 + l, w * 0.4), (0.115 + dx, 0.43 + dx, 0.57 + l, 0.003)], t_tone, 'tail2', 18, 0.8, side=(0, 1, 0), steps=5))
        spots = ((lower, (0.198, 0.135, 0.198), 'tail1', 1),)
    for p, q, b, f in spots:
        for n in ((0, 1, 0.1), (1, 0.35, 0.1), (-1, 0.35, 0.1)):
            n = Vector(n).normalized()
            at_ = Vector(p) + Vector([n[i] * q[i] * 0.72 for i in range(3)])
            tail += curl(at_, n, q[2] * (0.8 if n.y > 0.9 else 0.62), t_tone, ink if stone else '#7e3323', b, 0.4, 1.7, f, 0.6, 0.05, 0)
    clips = [(n, f, steps(m, 0.42)) for n, f, m in calm(FOUR, 0.6) + [('jump', 36, leap)]]
    sway = dict(tail1=(0.02, 0.05, 0.4), tail2=(0.04, 0.08, 1.2))
    if stone:
        sway['chime'] = (0.13, 0.1, 0.5)
    pieces = {'Body': body, 'Head': head, 'Face': face, 'Mane': locks, 'Bib': chest, 'Tail': tail}
    if chime:
        pieces['Bell'] = chime
    return pieces, bones, lively(clips, **sway), None


def komainu():
    return guard(('#b3ada6', '#cdc7be', '#ded9d0'), ('#b5afa8', '#d0cac1', '#e2ddd4'), '#a39c96', '#66606a', True)


def shisa():
    return guard(('#c6845a', '#dea172', '#eab487'), ('#c05c52', '#dc7568', '#e88877'), '#a55f42', '#8c3a38', False)


MODELS = {
    'nekomata': monster('nekomata', 'Nekomata, the cat with two tails', nekomata, 2.2, 0.62),
    'yukionna': monster('yukionna', 'Yuki-onna, the snow maiden', yukionna, 2.35, 0.54),
    'kyubi': monster('kyubi', 'Kyubi, the fox with nine tails', kyubi, 2.25, 0.52),
    'komainu': monster('komainu', 'Komainu, the stone guard', komainu, 2.15, 0.6),
    'shisa': monster('shisa', 'Shisa, the guard of the south', shisa, 2.15, 0.6),
}
