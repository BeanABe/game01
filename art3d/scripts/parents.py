# Author: Vu Le Minh
"""Dad and Mom, each in three outfits. They use the clothes of the kids on a grown-up body."""
from kit import blob, hoop, loft, oval, patch, star, tube
from people import *  # noqa: F403
from people import _armed, _leg_bone
from tailor import Cut, bow_knot, cloth, both, fade_out, flap, fur, fur_cuffs, fur_ring, rolled_sleeves, sheet, spot, wide_sleeves

DAD = Build(wide=1.2, deep=1.16, hip=0.6, neck=1.1, arm=1.62, arm_thick=1.02, leg_thick=1.2, hand=1.25, foot=1.25, head=1.16, face=(0.88, 0.95, 1.02))
MOM = Build(wide=1.08, deep=1.08, hip=0.5, neck=0.95, arm=1.4, arm_thick=0.95, leg_thick=1.08, hand=1.08, foot=1.12, head=1.16, face=(0.92, 0.97, 0.98))
IRIS = '#4a2a20'


# ---- faces ----------------------------------------------------------------------------------

def nose(color=SKIN_IN):
    y = lambda x, z: face_y(x, z) - 0.013
    return [blob((0, face_y(0, 0.85) - 0.002, 0.853), (0.013, 0.014, 0.019), SKIN, 'head', seg=14, rows=10, outline=0),
            tube([(-0.011, y(0, 0.84) + 0.007, 0.842, 0.0026), (0.0, y(0, 0.836) + 0.003, 0.8365, 0.0032), (0.011, y(0, 0.84) + 0.007, 0.842, 0.0026)], color, 'head', 8, outline=0)]


def grown_eyes(white, iris, lashes=0.0, z=0.888):
    """Eyes with whites, looking straight ahead."""
    parts, (w, h) = [], white
    for k in (1, -1):
        x = 0.072 * k
        parts.append(patch((x, z), oval(w, h, 2.2), face_y, WHITE, 'eyes', 0.003, 4, 24))
        parts.append(patch((x, z + 0.001), oval(*iris), face_y, IRIS, 'eyes', 0.0055, 4, 20))
        parts.append(patch((x + 0.005, z + 0.007), oval(0.0045, 0.005), face_y, WHITE, 'eyes', 0.008, 2, 10))
        lid = [(-w * 1.02, 0.004, 0.0022), (-w * 0.5, h * 0.92, 0.0036), (w * 0.25, h * 1.03, 0.0042), (w * 1.05, h * 0.35, 0.0036)]
        if lashes:
            lid.append((w * 1.05 + lashes, h * 0.75, 0.0015))
        parts.append(tube([(x + a * k, face_y(x + a * k, z + b) - 0.004, z + b, r) for a, b, r in lid], HAIR, 'eyes', 8, outline=0))
    return parts


def brows(color, thick, line=((0.038, 0.931), (0.07, 0.94), (0.108, 0.928))):
    return [tube([(x * k, face_y(x * k, z) - 0.002, z, thick * r) for (x, z), r in zip(line, (0.8, 1, 0.4))], color, 'head', 8, outline=0) for k in (1, -1)]


def dad_face():
    parts = nose() + grown_eyes((0.024, 0.0175), (0.0125, 0.015)) + brows(HAIR, 0.0072)
    smile = [(x, face_y(x, z) - 0.001, z, r) for x, z, r in ((-0.05, 0.799, 0.0018), (-0.025, 0.788, 0.0032), (0, 0.7845, 0.0035), (0.025, 0.788, 0.0032), (0.05, 0.799, 0.0018))]
    parts.append(tube(smile, MOUTH, 'mouth', 8, outline=0))
    parts.append(patch((-0.092, 0.826), oval(0.0042, 0.0042), face_y, '#a8683f', 'head', 0.003, 2, 10))
    return parts


def mom_face():
    parts = nose() + grown_eyes((0.025, 0.0225), (0.0155, 0.02), lashes=0.007) + brows(HAIR, 0.0045, ((0.042, 0.943), (0.074, 0.946), (0.108, 0.931)))
    parts += [patch((0.098 * k, 0.832), oval(0.03, 0.02), face_y, CHEEK, 'head', 0.0025) for k in (1, -1)]

    def grin(w, up, down):
        return lambda a: (w * math.cos(a), (up if math.sin(a) > 0 else down) * math.sin(a))
    parts.append(patch((0, 0.804), grin(0.05, 0.0075, 0.031), face_y, MOUTH, 'mouth', 0.003))
    parts.append(patch((0, 0.8025), grin(0.0445, 0.004, 0.0245), face_y, WHITE, 'mouth', 0.0055))
    return parts


# ---- hair and hat ---------------------------------------------------------------------------

def dad_hair(color=HAIR):
    parts = [scalp(color, (1.09, 1.12, 1.13), line=0.995, nape=0.8)]
    for k in (1, -1):
        parts.append(tube([(0.15 * k, -0.045, 1.0, 0.022), (0.163 * k, -0.045, 0.945, 0.019), (0.16 * k, -0.05, 0.895, 0.004)], color, 'head', 10, 0.6, side=(0, 1, 0), outline=0.5))
    parts += fringe(color, ((-0.125, -0.15, 1.0), (-0.085, -0.3, 1.25), (-0.045, 0.1, 0.8), (-0.005, 0.45, 1.2), (0.045, 0.5, 1.35), (0.09, 0.4, 1.15), (0.128, 0.15, 1.25)), 0.036, 1.018, 0.028)
    for x, y, dx, dz in ((-0.035, 0.0, -0.05, 0.03), (-0.05, 0.03, -0.075, 0.004), (-0.015, 0.02, -0.018, 0.048)):  # it never lies down on this side
        parts.append(tube([(x + 0.02, y, 1.05, 0.028), (x + dx * 0.4, y, 1.072 + dz * 0.5, 0.019), (x + dx, y - 0.005, 1.078 + dz, 0.003)], color, 'head', 10, 0.7, outline=0.6))
    return parts


def beanie(color='#4d4649', band='#625a5d'):
    """A knitted hat with a turned-up edge and a short brim."""
    rows = [(0.95, 0.16), (0.955, 0.186), (0.98, 0.193), (1.018, 0.191), (1.026, 0.18), (1.06, 0.187), (1.1, 0.179), (1.14, 0.152), (1.168, 0.108), (1.181, 0.045)]

    def rib(x, y, z):
        k = 1 + 0.011 * math.cos(20 * math.atan2(y, x)) * (1 - fade(z, 1.018, 1.026))
        s = fade(z, 1.04, 1.18)  # the top flops back a little
        return x * k, y * k + 0.03 * s, z
    hat = loft([(z, 0, 0.004, r, r * 0.98) for z, r in rows], lambda x, y, z: band if z < 1.022 else color, 'head', 2, 116).bend(rib)
    ribs = [tube([(r * math.cos(a), 0.004 + r * 0.98 * math.sin(a), z, 0.0026) for z, r in ((0.957, 0.186), (0.98, 0.1945), (1.016, 0.192))], '#4f484b', 'head', 6, outline=0) for a in (2 * math.pi * (i + 0.5) / 30 for i in range(30))]
    return [p.turn(-0.1, about=(0, 0, 0.97)) for p in (hat, *ribs, brim(0.178, 0.178, 0.962, color, 0.075))]


# ---- Dad --------------------------------------------------------------------------------------

def dad(n, title, clips=None, **pieces):
    top = {'Head': head(), 'Face': dad_face(), 'Glasses': glasses('#2b2523', 0.057, 0.04, 5), 'Hair': dad_hair()}
    return person(f'dad-{n}', f'Dad, {title}', {**top, **pieces}, DAD, clips)


def collar_wings(color, open_=0.0):
    wing = [(0.008 + open_, 0.652 - open_ * 0.6), (0.03 + open_ * 0.6, 0.682), (0.062, 0.7), (0.088, 0.678), (0.052 + open_ * 0.4, 0.627)]
    return [flap([(x * k, z) for x, z in wing], color) for k in (1, -1)] + [hoop((0, 0.0, 0.7), (0.07, 0.063), 0.014, color, 'spine', outline=0.6)]


def loose_hem(color, low=0.318, wide=0.17):
    return [loft([(low, 0, 0, wide * 0.9, wide * 0.72), (low + 0.008, 0, 0, wide, wide * 0.8), (0.36, 0, 0, wide * 0.985, wide * 0.785), (0.44, 0, 0, 0.1545, 0.1235), (0.46, 0, 0, 0.13, 0.1)], color, 'hips', BP, 36)]


def _shoulder(s):
    def bone(x, y, z):
        t = fade(abs(x), 0.08, 0.15)
        return {'spine': 1 - t, f'armUp{s}': t}
    return bone


def dad_1():
    blue, navy, light = '#3f86cc', '#33508c', '#8fc0ee'
    stripes = []
    for k, s in SIDES:
        line = [(*[c * (k if i == 0 else 1) for i, c in enumerate(mid(SHOULDER, ELBOW, t))], 0) for t in (-0.05, 0.2, 0.45, 0.72)]
        stripes.append(tube([(0.08 * k, 0, 0.688, 0.016), (0.125 * k, 0, 0.682, 0.018)] + [(x + 0.0455 * k, y, z + 0.0455, 0.018) for x, y, z, _ in line[1:]], blue, _shoulder(s), 10, 0.35, side=(0, 1, 0), outline=0.25))
    placket = [on_chest([(0, 0.655, 0.013), (0, 0.625, 0.013), (0, 0.585, 0.013)], blue, flat=0.4, outline=0.5), blob((0, body_y(0, 0.6) - 0.008, 0.6), (0.005, 0.004, 0.005), WHITE, 'spine', seg=10, rows=6, outline=0)]
    sides = [tube([(0.158 * k, -0.01, z, 0.014) for z in (0.35, 0.29, 0.23)], light, f'legUp{s}', 10, 0.35, side=(0, 1, 0), outline=0.25) for k, s in SIDES]
    return dad(1, 'badminton', _held((-1.25, -0.3, 0)), Shirt=shirt(WHITE) + loose_hem(WHITE) + short_sleeves(WHITE, blue) + stripes + collar_wings(blue) + placket, Neck=undershirt(SKIN), Arms=bare_arms(),
               Shorts=shorts(navy, 0.215) + sides, Legs=bare_legs(), Socks=socks(WHITE, high=0.135), Shoes=shoes(blue, '#5a9bdc'), Hands=hands())


def dad_2():
    haori, border, kimono, gold, hakama, inner = '#2b3553', '#5a80ab', '#3b5585', '#d3a63c', '#333c57', '#202842'
    robe = Cut((0.2, 0.2, 0.165), (0.32, 0.178, 0.143), (0.42, 0.165, 0.133))
    edge = lambda z: 25 + 6 * fade_out(z, 0.2, 0.45)
    coat = [robe.wrap(0.2, 0.69, edge, lambda z: 360 - edge(z), haori, lift=0.012, thick=0.012, seg=44, rows=16)]
    for k in (1, -1):
        coat.append(robe.wrap(0.198, 0.692, lambda z: (edge(z) - 1) * k, lambda z: (edge(z) + 9) * k, border, lift=0.018, thick=0.012, seg=4, rows=16, outline=0.7))
    chest = [on_chest([(0.05, 0.69, 0.016), (0.026, 0.645, 0.016), (-0.012, 0.6, 0.016)], WHITE, flat=0.4, outline=0.4, lift=0.0), on_chest([(-0.05, 0.69, 0.016), (-0.026, 0.645, 0.016), (0.0, 0.615, 0.016)], WHITE, flat=0.4, outline=0.4, lift=0.0),
             on_chest([(-0.066, 0.68, 0.02), (-0.03, 0.62, 0.021), (0.0, 0.58, 0.021)], '#466396', flat=0.4, outline=0.6, lift=0.002),
             on_chest([(0.066, 0.68, 0.02), (0.03, 0.62, 0.021), (-0.03, 0.54, 0.021), (-0.07, 0.478, 0.021)], '#466396', flat=0.4, outline=0.6, lift=0.008)]
    belt = [loft([(0.408, 0, 0, 0.15, 0.12), (0.412, 0, 0, 0.166, 0.134), (0.468, 0, 0, 0.163, 0.132), (0.472, 0, 0, 0.145, 0.115)], gold, waist, BP, 36), on_chest([(-0.1, 0.44, 0.003), (0, 0.436, 0.003), (0.1, 0.44, 0.003)], '#a97f24', waist, lift=0.011)]
    belt += bow_knot((0, -0.148, 0.436), gold, 'hips', 0.95, 0.105, -1)

    def pleat(x, y, z):
        k = 1 + 0.035 * math.cos(14 * math.atan2(y, x)) * (1 - fade(z, 0.3, 0.41))
        return x * k, y * k, z
    skirt = [loft([(0.075, 0, 0, 0.17, 0.14), (0.082, 0, 0, 0.198, 0.165), (0.2, 0, 0, 0.18, 0.146), (0.32, 0, 0, 0.16, 0.128), (0.42, 0, 0, 0.152, 0.12)], hakama, with_legs(0.9, 0.36, 0.12, 0.7), 2.3, 100).bend(pleat)]
    fold = Cut((0.075, 0.198, 0.165), (0.2, 0.18, 0.146), (0.32, 0.16, 0.128), (0.42, 0.152, 0.12), p=2.3)
    skirt += [tube([(x * (1 + 1.1 * (0.4 - z)), fold.y(x * (1 + 1.1 * (0.4 - z)), z) - 0.004, z, 0.0032) for z in (0.09, 0.17, 0.26, 0.34, 0.41)], '#232a42', with_legs(0.9, 0.36, 0.12, 0.7), 6, outline=0) for x in (-0.075, -0.045, -0.015, 0.015, 0.045, 0.075)]
    return dad(2, 'samurai', _held((-0.95, 0.1, -0.75)), Kimono=shirt(kimono) + chest, Neck=undershirt(SKIN), Haori=coat + wide_sleeves(haori, inner, 0.8, 0.092), Obi=belt, Hakama=skirt, Arms=bare_arms(), Sandals=sandals(), Hands=hands())


def sandals(sole='#8a5a34', strap='#6d4426', sock='#f6f5f2'):
    parts = []
    for k, s in SIDES:
        x, own = 0.088 * k, []
        own.append(blob((x, -0.035, 0.014), (0.062, 0.115, 0.014), sole, f'foot{s}', 3, 26, 8))
        own.append(blob((x, -0.03, 0.05), (0.05, 0.095, 0.04), sock, f'foot{s}', 2.6, 24, 12, outline=0.8))
        own.append(tube([(x, 0.012, 0.06, 0.045), (x, 0.008, 0.13, 0.045)], sock, f'foot{s}', 16, steps=2, round_ends=False))
        for j in (1, -1):
            own.append(tube([(x, -0.1, 0.081, 0.008), (x + 0.03 * j, -0.06, 0.083, 0.0095), (x + 0.054 * j, -0.01, 0.03, 0.008)], strap, f'foot{s}', 8, outline=0.5))
        parts += [p.turn(0, 0, 0.16 * k, about=(x, 0, 0)) for p in own]
    return parts


def dad_3():
    vest, dark, glow, white = '#527990', '#3f6076', '#6fe8f2', '#f7f8fa'
    cut = Cut((0.36, 0.163, 0.13))
    edge = lambda z: 17 + 14 * fade(z, 0.55, 0.69)
    parts = [cut.wrap(0.365, 0.688, edge, lambda z: 360 - edge(z), vest, lift=0.013, thick=0.018, seg=44, rows=14)]
    for k in (1, -1):
        parts.append(cut.wrap(0.352, 0.392, lambda z: (edge(z) - 1) * k, 181 * k, dark, lift=0.015, thick=0.014, seg=24, rows=2))
        parts.append(cut.wrap(0.375, 0.69, lambda z: (edge(z) - 1) * k, lambda z: (edge(z) + 4) * k, dark, lift=0.017, thick=0.02, seg=3, rows=14, outline=0.4))
        parts.append(cut.wrap(0.632, 0.672, 47 * k, 66 * k, glow, lift=0.016, thick=0.012, seg=5, rows=4, outline=0.4))
        on = lambda points, r, color, out=0.35: tube([(x * k, cut.y(x, z) - 0.012, z, r) for x, z in points], color, waist, 8, 0.5, outline=out)
        parts.append(on(((0.066, 0.445), (0.082, 0.432), (0.1, 0.415)), 0.0085, glow))
        parts.append(on(((0.062, 0.53), (0.095, 0.515), (0.13, 0.52)), 0.0035, dark, 0))
    shield = lambda a: (0.026 * math.copysign(abs(math.cos(a)) ** 0.6, math.cos(a)) * (1 if math.sin(a) > -0.2 else 0.92), (0.024 if math.sin(a) > 0 else 0.032) * math.copysign(abs(math.sin(a)) ** (0.5 if math.sin(a) > 0 else 1), math.sin(a)))
    small = lambda a: tuple(v * 0.62 for v in shield(a))
    parts += [patch((-0.09, 0.585), shield, cut.y, dark, 'spine', 0.0165, 4, 24), patch((-0.09, 0.585), lambda a: tuple(v * 0.86 for v in shield(a)), cut.y, glow, 'spine', 0.019, 4, 24), patch((-0.09, 0.585), small, cut.y, '#a9f5f8', 'spine', 0.0215, 4, 24)]
    parts.append(tube([(x, cut.y(x, 0.585) - 0.013, 0.585, 0.0085) for x in (0.075, 0.09, 0.105)], glow, 'spine', 8, 0.5, side=(0, 0, 1), outline=0.35))
    wear = shirt(white) + loose_hem(white, 0.322, 0.162) + rolled_sleeves(white, '#e4e8ee') + collar_wings(white, 0.012) + [on_chest([(0, 0.35 + 0.056 * i, 0.003) for i in range(6)], '#b9c2cd', waist, lift=0.004)]
    return dad(3, 'inventor', _aiming(), Shirt=wear, Neck=undershirt(SKIN), Vest=parts, Arms=bare_arms(), Trousers=trousers('#454853', '#3b3e48', 0.95, 0.105), Shoes=shoes('#5f7f95', '#7494a9', '#e6ebef'), Hands=hands())


MOM_TIPS = ((-0.12, -0.1, 1.5), (-0.07, -0.35, 1.7), (0.05, 0.5, 1.6), (0.1, 0.3, 1.7))


# ---- Mom --------------------------------------------------------------------------------------

def mom(n, title, clips=None, **pieces):
    top = {'Head': head(), 'Face': mom_face(), 'Hair': hair_long(hat=True, low=0.7, tips=MOM_TIPS), 'Hat': beanie()}
    return person(f'mom-{n}', f'Mom, {title}', {**top, **pieces}, MOM, clips)


def mom_1():
    blue, navy, cream, seam = '#5da7e2', '#2d3f6e', '#f6e8c6', '#d9c398'
    cut = Cut((0.19, 0.196, 0.158), (0.3, 0.176, 0.142), (0.42, 0.16, 0.128))
    half = lambda z: 78 if z < 0.47 else 78 - 42 * fade(z, 0.47, 0.6)
    apron = [cut.wrap(0.19, 0.6, lambda z: -half(z), half, cream, cloth(0.85), lift=0.01, thick=0.01, seg=26, rows=16)]
    for k in (1, -1):
        apron.append(tube([(0.074 * k, cut.y(0.074, 0.59) - 0.008, 0.59, 0.014), (0.076 * k, -0.075, 0.665, 0.014), (0.07 * k, 0.0, 0.704, 0.014), (0.045 * k, 0.075, 0.69, 0.014)], cream, 'spine', 10, 0.35, outline=0.7))
        apron.append(tube([(*spot_at(cut, a * k, 0.462, 0.008), 0.462, 0.011) for a in (72, 100, 130, 160, 180)], cream, waist, 8, 0.4, side=(0, 0, 1), outline=0.6))
        pocket = lambda size: (lambda a: tuple(v * size for v in oval(0.036, 0.036, 6)(a)))
        apron += [patch((0.078 * k, 0.33), pocket(1.0), cut.y, seam, cloth(0.85), 0.0125, 4, 28), patch((0.078 * k, 0.329), pocket(0.9), cut.y, '#fbf0d5', cloth(0.85), 0.015, 4, 28)]
        apron.append(tube([((0.078 + d) * k, cut.y(0.078 + d, 0.352) - 0.016, 0.352, 0.0025) for d in (-0.032, 0, 0.032)], seam, cloth(0.85), 6, outline=0))
    apron += bow_knot((0, 0.15, 0.462), cream, 'spine', 1.15, 0.12)
    toes = [blob((0.088 * k, -0.1, 0.045), (0.05, 0.042, 0.036), WHITE, f'foot{s}', 2.4, 18, 10, outline=0.5).turn(0, 0, 0.16 * k, about=(0.088 * k, 0, 0)) for k, s in SIDES]
    neck = [hoop((0, -0.004, 0.69), (0.074, 0.067), 0.016, navy, 'spine', outline=0.6)]
    return mom(1, 'cook', _held((-1.94, 0, math.pi - 0.25)), Shirt=shirt(blue, navy) + sleeves(blue, navy) + neck, Neck=undershirt(SKIN), Apron=apron, Jeans=trousers('#3d5c88', '#8fabc9', 0.95, 0.125), Ankles=bare_legs(), Shoes=shoes('#40414f', '#4c4d5c') + toes, Hands=hands())


def spot_at(cut, deg, z, lift=0.0):
    a, b = cut.at(z)
    return spot(a + lift, b + lift, deg)


def mom_2():
    red, dark, gold, cream, tunic, brown = '#d94f4c', '#a93540', '#f0b03a', '#f8dfa0', '#4b3f49', '#7b4a2b'
    cut = Cut((0.21, 0.196, 0.16), (0.32, 0.174, 0.14), (0.42, 0.16, 0.128))
    edge = lambda z: 13 + 13 * fade_out(z, 0.21, 0.42)
    robe = [cut.wrap(0.21, 0.67, edge, lambda z: 360 - edge(z), red, cloth(0.85), lift=0.01, thick=0.012, seg=44, rows=14)]
    for k in (1, -1):
        robe.append(cut.wrap(0.208, 0.67, lambda z: (edge(z) - 1) * k, lambda z: (edge(z) + 7) * k, cream, cloth(0.85), lift=0.015, thick=0.012, seg=3, rows=14, outline=0.6))
        robe.append(cut.wrap(0.206, 0.236, lambda z: (edge(z) - 1) * k, 181 * k, cream, cloth(0.85), lift=0.0155, thick=0.013, seg=24, rows=2, outline=0.7))
    robe += wide_sleeves(red, dark, 0.86, 0.066, cream, 0.006)
    under = shirt(tunic) + [loft([(0.235, 0, 0, 0.15, 0.12), (0.243, 0, 0, 0.168, 0.136), (0.33, 0, 0, 0.158, 0.126), (0.42, 0, 0, 0.15, 0.12)], tunic, cloth(0.85), BP, 36)]
    belt = [loft([(0.418, 0, 0, 0.15, 0.12), (0.421, 0, 0, 0.176, 0.144), (0.452, 0, 0, 0.175, 0.143), (0.455, 0, 0, 0.15, 0.12)], brown, waist, BP, 36),
            tube([(0.026 * x, -0.149, 0.4365 + 0.021 * z, 0.0055) for x, z in ((1, 1), (-1, 1), (-1, -1), (1, -1))], gold, 'hips', 8, steps=0, closed=True, side=(0, 1, 0), outline=0.5)]

    def shoulders(x, y, z):  # the short cape lifts a little with the arms
        t = 0.85 * fade(abs(x), 0.1, 0.24)
        return {'spine': 1 - t, 'armUpL' if x > 0 else 'armUpR': t}
    gap = lambda z: 10 + 16 * fade_out(z, 0.54, 0.68)
    short = Cut(top=[(0.525, 0.32, 0.182), (0.58, 0.27, 0.168), (0.63, 0.22, 0.146), (0.665, 0.172, 0.117), (0.69, 0.1, 0.083)], p=2.1)
    cape_ = [short.wrap(0.53, 0.69, gap, lambda z: 360 - gap(z), red, shoulders, lift=0.0, thick=0.012, seg=48, rows=9)]
    for k in (1, -1):
        cape_.append(short.wrap(0.526, 0.553, lambda z: (gap(z) - 1) * k, 181 * k, cream, shoulders, lift=0.005, thick=0.013, seg=26, rows=2, outline=0.7))
        cape_.append(short.wrap(0.528, 0.67, lambda z: (gap(z) - 1) * k, lambda z: (gap(z) + 6) * k, cream, shoulders, lift=0.005, thick=0.013, seg=3, rows=8, outline=0.6))
        cape_.append(blob((0.036 * k, -0.128, 0.655), (0.014, 0.011, 0.014), gold, 'spine', seg=14, rows=8, outline=0.6))
    cape_ += [tube([(-0.034, -0.133, 0.655, 0.005), (0, -0.137, 0.65, 0.005), (0.034, -0.133, 0.655, 0.005)], gold, 'spine', 8, outline=0.4)] + hood_down(red)

    def sway(x, y, z):
        t = 1 - fade(z, 0.4, 0.54)
        return {'cape': t, 'spine': 1 - t}
    wave_ = lambda x, y, z: (x, y + 0.012 * math.cos(x * 48) * (1 - fade(z, 0.25, 0.55)), z)
    lines = [(0.12, 0.27, 0.245), (0.2, 0.256, 0.232), (0.3, 0.236, 0.212), (0.4, 0.21, 0.182), (0.5, 0.186, 0.152), (0.6, 0.155, 0.126), (0.655, 0.12, 0.1)]
    turn_ = lambda z: 98 + 10 * fade(z, 0.3, 0.6)
    long = [sheet([(z, a, b, turn_(z), 360 - turn_(z)) for z, a, b in lines], dark, sway, 0.012, 48, p=2.1).bend(wave_)]
    long += [sheet([(z, a + 0.006, b + 0.006, turn_(z) * k - k, (turn_(z) + 7) * k) for z, a, b in lines], gold, sway, 0.02, 4, 0.7, 2.1).bend(wave_) for k in (1, -1)]
    long.append(sheet([(z, a + 0.006, b + 0.006, turn_(z) + 7, 353 - turn_(z)) for z, a, b in lines], red, sway, 0.01, 48, 0.0, 2.1).bend(wave_))
    return mom(2, 'fire mage', _with_staff(), Tunic=under, Neck=undershirt(SKIN), Robe=robe, Belt=belt, Shoulders=cape_, Cape=long, Leggings=trousers('#3b343c', slim=0.88, low=0.13), Boots=boots(brown, high=0.15) + cuffs_on_boots('#966039'), Hands=hands())


def cuffs_on_boots(color, z=0.15):
    return [tube([(0.086 * k, 0.004, z + 0.012, 0.071), (0.086 * k, 0.004, z - 0.022, 0.077)], color, f'legLow{s}', 20, steps=2, round_ends=False) for k, s in SIDES]


def mom_3():
    ice, white, soft = '#98cdee', '#f8fbff', '#e6f0fa'
    cut = Cut((0.19, 0.212, 0.172), (0.3, 0.186, 0.15), (0.42, 0.162, 0.13))
    rows = [(z, *cut.at(z)) for z in (0.45, 0.4, 0.36, 0.3, 0.25, 0.19)]
    coat = shirt(ice) + [loft([(z, 0, 0, a + 0.004 * (z < 0.4), b + 0.004 * (z < 0.4)) for z, a, b in reversed(rows)] + [(0.46, 0, 0, 0.13, 0.1)], ice, cloth(0.85), BP, 40)] + sleeves(ice)
    coat.append(cut.wrap(0.19, 0.66, -9, 9, white, cloth(0.85), lift=0.008, thick=0.012, seg=6, rows=14, outline=0.45))
    ring = [(*spot_at(cut, 360 * i / 16, 0.19), 0.19, 0.03) for i in range(16)]
    trims = [fur(ring, white, cloth(0.85))] + fur_cuffs(white)
    collar_ = []
    for deg, r in ((14, 0.028), (45, 0.038), (80, 0.042), (120, 0.046), (150, 0.05), (180, 0.052)):
        a = math.radians(deg)
        collar_.append((0.125 * math.sin(a), 0.012 - 0.118 * math.cos(a), 0.655 + 0.05 * fade(deg, 10, 110), r))
    trims.append(fur(collar_ + [(-x, y, z, r) for x, y, z, r in reversed(collar_[:-1])], white, 'spine', closed=False))
    trims.append(blob((0, 0.155, 0.655), (0.12, 0.062, 0.085), ice, 'spine', 2.3))
    for k in (1, -1):
        trims.append(on_chest([(0.05 * k, 0.63, 0.005), (0.056 * k, 0.6, 0.005), (0.054 * k, 0.565, 0.005)], white, outline=0.5, lift=0.008))
        trims.append(blob((0.054 * k, body_y(0.054, 0.55) - 0.016, 0.55), (0.016, 0.015, 0.016), white, 'spine', seg=14, rows=8, outline=0.6))
        trims.append(tube([(x * k, cut.y(x, z) - 0.006, z, 0.009) for x, z in ((0.068, 0.415), (0.092, 0.43), (0.114, 0.45))], white, cloth(0.85), 8, 0.5, outline=0.4))
        for x, z, r in ((0.082, 0.262, 0.025), (0.14, 0.27, 0.022), (0.112, 0.322, 0.014)):
            for a in (0, 60, 120):
                c, s = math.cos(math.radians(a + 30)) * r, math.sin(math.radians(a + 30)) * r
                trims.append(tube([((x + c * t) * k, cut.y(x + c * t, z + s * t) - 0.006, z + s * t, 0.0033) for t in (-1, 0, 1)], white, cloth(0.85), 6, 0.6, outline=0))
    neck = [hoop((0, 0, 0.7), (0.062, 0.057), 0.018, '#5f97ac', 'spine', outline=0.5)]
    rims = [fur_ring((0.086 * k, 0.004, 0.165), 0.052, 0.052, 0.026, white, f'legLow{s}', 8) for k, s in SIDES]
    return mom(3, 'ice coat', _with_staff(), Coat=coat, Scarf=neck + undershirt('#5f97ac'), Fur=trims, Leggings=trousers('#3f5878', slim=0.85, low=0.13), Boots=boots(soft, high=0.15) + rims, Mittens=hands(white))


# ---- movement -------------------------------------------------------------------------------

def _swap(**new):
    return [(n, f, new.get(n, m)) for n, f, m in CLIPS]


def _raised(look):
    """Cheering, with the right hand lifting something up."""
    def pose(t):
        return {**cheer(t), 'gripR': {'look': look}}
    return pose


def _held(look):
    """The usual movements, with another way to hold what is in the right hand."""
    return _swap(hold=_armed(idle, (-0.38, -0.5, -0.22), look), cheer=_raised((-1.45, -0.25, 0)))


def _aiming():
    return _swap(hold=_armed(idle, (-0.1, -0.8, -0.15), (-0.1, 0, -0.1)), cheer=_raised((-0.9, -0.3, 0)))


def _with_staff():
    return _swap(hold=_armed(idle, (-0.42, -0.5, -0.3), (0.0, -0.06, 0)), walk=_armed(walk, (-0.45, -0.5, -0.24), (0.06, -0.06, 0)), cheer=_raised((0, -0.12, 0)))


MODELS = {f.__name__.replace('_', '-'): f for f in (dad_1, dad_2, dad_3, mom_1, mom_2, mom_3)}
