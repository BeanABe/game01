# Author: Vu Le Minh
"""Visitors of the street, the park and the night: people, pets, an alien, and the bosses slime,
trash can, pumpkin, UFO and cat robot. Balloons are for the bonus round."""
import kit
import parents
import people
from creatures import *  # noqa: F403
from kit import box, can, hoop, prism, star
from people import Build, bare_arms, bare_legs, body_at, body_y, face_y, hands, head, person, trousers, shoes, shirt, waist
from people import BP, ELBOW, SHOULDER, WRIST, _arm_bone, _leg_bone, mid
from tailor import rolled_sleeves

GOLD, RED, BLUE = '#f7c843', '#ee5a50', '#57b4ea'


# ---- four legs ----------------------------------------------------------------------------------

BODY, BODY_R = (0, 0.15, 0.335), (0.152, 0.265, 0.145)
FACE_AT, FACE_R = (0, -0.16, 0.63), (0.23, 0.19, 0.19)


def four_legged(fur, paw, belly, thick=1.0, high=0.0):
    """Body and legs of a dog, a cat or a fox."""
    c = (0, BODY[1], BODY[2] + high)
    body = [blob(c, BODY_R, fur, 'body', 2.3, 28, 16), blob((0, 0.12, c[2] - 0.035), (0.13, 0.215, 0.12), belly, 'body', 2.2, 24, 12, 0.6), blob((0, -0.075, c[2] + 0.02), (0.105, 0.075, 0.12), belly, 'body', outline=0.6)]
    legs = []
    for s, (x, y) in LEGS.items():
        legs.append(tube([(x * 0.85, y, 0.34 + high, 0.07 * thick), (x, y + 0.005, 0.22 + high * 0.6, 0.062 * thick), (x, y, 0.07, 0.049 * thick)], fur, leg_of(s, 0.28 + high), 16))
        legs.append(blob((x, y - 0.02, 0.05), (0.06 * thick, 0.074 * thick, 0.05), paw, f'paw{s}', 2.3, 20, 12))
        legs += [tube([(x + d, y - 0.088 * thick, 0.055, 0.004), (x + d * 0.95, y - 0.096 * thick, 0.03, 0.004)], DARK, f'paw{s}', 6, steps=1, outline=0) for d in (-0.02, 0.02)]
    return {'Body': body, 'Legs': legs}


def dog_head():
    fur, cream, ear = '#c98a4e', '#fbeed6', '#9b5f34'
    f = skin(FACE_AT, FACE_R)
    parts = [blob(FACE_AT, FACE_R, fur, 'head', 2.0, 32, 20)]
    parts.append(blob((0, -0.195, 0.54), (0.185, 0.155, 0.1), cream, 'head', 2.0, 28, 14, 0.5))
    parts.append(arc(FACE_AT, FACE_R, [(0, 0, 0.05), (0, 35, 0.045), (0, 65, 0.05), (0, 92, 0.055), (0, 118, 0.02)], cream, 'head', 0.3, sink=0.2, seg=14))
    snout, sr = (0, -0.345, 0.575), (0.092, 0.068, 0.06)
    parts.append(blob(snout, sr, cream, 'head', 2.1, 24, 14, 0.4))
    parts.append(blob((0, -0.415, 0.607), (0.042, 0.03, 0.028), '#4a2f26', 'head', 2.2, 18, 10, 0.6))
    parts.append(blob((-0.012, -0.441, 0.617), (0.011, 0.006, 0.006), '#f4e4d8', 'head', seg=8, rows=6, outline=0))
    g = skin((0, -0.2, 0.54), (0.185, 0.16, 0.1))
    m = lambda x, z: min(g(x, z), skin(snout, sr)(x, z) if abs(x) < 0.088 else 0)
    parts.append(line([(0, 0.582, 0.004), (0, 0.55, 0.005)], m))
    parts += [line([(0, 0.549, 0.005), (0.035 * k, 0.533, 0.006), (0.075 * k, 0.54, 0.006), (0.105 * k, 0.566, 0.004)], m) for k in (1, -1)]
    parts += eyes(f, 0.098, 0.665, 0.041, 0.043, '#3a2018', (0.024, 0.028), lid=(0.018, 0.5), look=(0.008, -0.004))
    parts += frown(f, 0.045, 0.69, 0.145, 0.735, 0.009)
    for k in (1, -1):  # floppy ears
        parts.append(tube([(0.12 * k, -0.13, 0.795, 0.045), (0.205 * k, -0.14, 0.82, 0.062), (0.262 * k, -0.165, 0.745, 0.07), (0.272 * k, -0.18, 0.655, 0.045)], ear, 'head', 16, 0.42, side=(0, 1, 0.15)))
    for x, dx, h in ((-0.02, -0.05, 0.05), (0.01, 0.0, 0.075), (0.03, 0.05, 0.05)):
        parts.append(tube([(x, -0.15, 0.8, 0.025), (x + dx * 0.5, -0.16, 0.825 + h * 0.4, 0.02), (x + dx, -0.17, 0.815 + h, 0.003)], cream, 'head', 10, 0.7, steps=3, outline=0.7))
    return parts


def dog():
    out = four_legged('#c98a4e', '#fbeed6', '#fbeed6', 1.08)
    out['Body'].append(dab_on(BODY, BODY_R, 115, 52, (0.085, 0.07, 0.02), '#a8683a', 'body', -0.008))
    out['Head'] = dog_head()
    sway = lambda x, y, z: {'tail1': 1 - fade(z, 0.54, 0.6), 'tail2': fade(z, 0.54, 0.6)}
    out['Tail'] = [tube([(0, 0.36, 0.41, 0.045), (0, 0.46, 0.47, 0.055), (0, 0.52, 0.58, 0.058), (0, 0.5, 0.71, 0.03), (0, 0.475, 0.77, 0.006)], lambda x, y, z: '#fbeed6' if z > 0.63 else '#c98a4e', sway, 16, steps=6)]
    return out, four_bones(tail=((0, 0.4, 0.42), (0, 0.52, 0.57), (0, 0.48, 0.76))), FOUR, None


def cat_head():
    fur, dark, cream = '#f5a142', '#d97a26', '#fff0d8'
    f = skin(FACE_AT, FACE_R)
    parts = [blob(FACE_AT, FACE_R, fur, 'head', 2.0, 32, 20), blob((0, -0.21, 0.548), (0.165, 0.14, 0.088), cream, 'head', 2.0, 28, 14, 0.4)]
    for k in (1, -1):
        parts.append(tube([(0.13 * k, -0.13, 0.755, 0.088), (0.165 * k, -0.13, 0.85, 0.05), (0.19 * k, -0.135, 0.93, 0.004)], fur, 'head', 18, 0.45, steps=3))
        parts.append(tube([(0.138 * k, -0.168, 0.78, 0.055), (0.168 * k, -0.158, 0.85, 0.028), (0.184 * k, -0.155, 0.9, 0.003)], '#f58f8f', 'head', 14, 0.3, steps=3, outline=0))
        parts.append(dab_on(FACE_AT, FACE_R, 17 * k, 32, (0.016, 0.022, 0.006), cream, 'head'))
        for e in (-8, -20):
            parts.append(arc(FACE_AT, FACE_R, [(52 * k, e + 3, 0.005), (68 * k, e, 0.011), (86 * k, e + 2, 0.004)], dark, 'head'))
        for z, dz in ((0.585, 0.02), (0.565, -0.012)):
            y = f(0.14, z)
            parts.append(tube([(0.13 * k, y - 0.02, z, 0.003), (0.21 * k, y - 0.03, z + dz * 0.6, 0.003), (0.29 * k, y - 0.015, z + dz, 0.0015)], DARK, 'head', 6, steps=2, outline=0))
    for a, r in ((0, 0.016), (-15, 0.014), (15, 0.014)):
        parts.append(arc(FACE_AT, FACE_R, [(a * 1.4, 88, 0.004), (a * 1.1, 62, r), (a, 40, 0.004)], dark, 'head'))
    m = skin((0, -0.21, 0.548), (0.165, 0.145, 0.088))
    parts.append(blob((0, -0.352, 0.587), (0.02, 0.013, 0.013), '#e8736f', 'head', 2.2, 14, 8, 0.4))
    parts += [line([(0, 0.575, 0.004), (0.01 * k, 0.553, 0.005), (0.04 * k, 0.543, 0.006), (0.072 * k, 0.56, 0.004)], m) for k in (1, -1)]
    parts.append(fang(-0.05, 0.546, 0.013, 0.027, m, lift=0.006))
    parts += eyes(f, 0.098, 0.655, 0.047, 0.043, '#4a2f1c', (0.011, 0.034), lid=(0.012, 0.42), look=(0.006, -0.002), white='#ffe055')
    parts += frown(f, 0.045, 0.672, 0.15, 0.71, 0.007)
    return parts


def cat():
    fur, dark, cream = '#f5a142', '#d97a26', '#fff0d8'
    out = four_legged(fur, cream, cream)
    for up in (0.0, 0.11, 0.22, 0.33):  # stripes over the back
        a = [(0.153 * math.sin(q) * math.sqrt(1 - ((up - 0.11) / 0.27) ** 2), 0.04 + up, 0.335 + 0.146 * math.cos(q) * math.sqrt(1 - ((up - 0.11) / 0.27) ** 2)) for q in (-1.35, -0.9, -0.45, 0, 0.45, 0.9, 1.35)]
        out['Body'].append(tube([(*p, r) for p, r in zip(a, (0.004, 0.013, 0.017, 0.018, 0.017, 0.013, 0.004))], dark, 'body', 8, 0.6, side=(0, 1, 0), steps=3, outline=0))
    out['Head'] = cat_head()
    way = [(0, 0.37, 0.4, 0.036), (0, 0.47, 0.44, 0.042), (0, 0.55, 0.55, 0.044), (0.0, 0.53, 0.68, 0.044), (0.02, 0.51, 0.8, 0.046), (0.05, 0.53, 0.88, 0.044)]
    tone = lambda x, y, z: cream if z > 0.83 else dark if int((z + y * 0.5) / 0.05) % 2 else fur
    sway = lambda x, y, z: {'tail1': 1 - fade(z, 0.52, 0.62), 'tail2': fade(z, 0.52, 0.62)}
    out['Tail'] = [tube(way, tone, sway, 16, steps=6)]
    return out, four_bones(tail=((0, 0.4, 0.41), (0, 0.55, 0.57), (0, 0.53, 0.88))), FOUR, None


# ---- the alien and its saucer ---------------------------------------------------------------------

GREEN, GREEN_DARK = '#8fd45c', '#6fb544'
ALIEN = Rig(hip=0.17, leg_x=0.088, ankle=0.05, shoulder=(0.14, 0.44), arm=0.31, neck=0.5, top=0.95, eyes=(-0.2, 0.715))


def alien_head():
    c, r = (0, -0.01, 0.725), (0.255, 0.225, 0.225)
    f = skin(c, r)
    parts = [blob(c, r, GREEN, 'head', 2.0, 32, 20)]
    for k in (1, -1):
        parts.append(tube([(0.09 * k, 0, 0.9, 0.02), (0.125 * k, 0, 0.99, 0.015), (0.165 * k, 0, 1.06, 0.014)], GREEN, 'head', 12))
        parts.append(blob((0.175 * k, 0, 1.085), (0.042, 0.042, 0.042), GREEN, 'head', seg=18, rows=12))
        parts.append(blob((0.165 * k, -0.034, 1.1), (0.012, 0.008, 0.012), '#d3f3ae', 'head', seg=10, rows=6, outline=0))
        t = 0.5 * k  # the tops lean outward
        shape = lambda a, t=t: (0.066 * math.cos(a) * math.cos(t) + 0.09 * math.sin(a) * math.sin(t), -0.066 * math.cos(a) * math.sin(t) + 0.09 * math.sin(a) * math.cos(t))
        parts.append(patch((0.112 * k, 0.725), shape, f, DARK, 'eyes', 0.004, 6, 32))
        parts.append(patch((0.118 * k + 0.012, 0.768), oval(0.021, 0.02), f, WHITE, 'eyes', 0.008, 3, 14))
    top, low = curve(-0.045, 0.045, lambda u: 0.607 + 0.004 * u * u), curve(-0.045, 0.045, lambda u: 0.607 - 0.042 * math.sqrt(max(0, 1 - u * u)))
    parts += [strip(top, low, f, '#6b332a'), patch((0, 0.578), oval(0.022, 0.011), f, '#f08379', 'head', 0.008, 3, 16)]
    parts.append(arc(c, r, [(-38, 42, 0.008), (-26, 52, 0.026), (-10, 58, 0.008)], '#c9f0a0', 'head', 0.4, sink=0.3))
    return parts


def alien():
    rows = [(0.09, 0.09, 0.08), (0.12, 0.145, 0.125), (0.2, 0.172, 0.15), (0.3, 0.168, 0.145), (0.4, 0.145, 0.125), (0.48, 0.115, 0.1), (0.55, 0.08, 0.07)]
    body = [loft([(z, 0, 0, a, b) for z, a, b in rows], GREEN, 'spine', 2.1, 28)]
    legs = ALIEN.leg_tubes(GREEN, 0.18, 0.07, 0.07, 0.06) + [blob((0.09 * k, -0.025, 0.045), (0.065, 0.085, 0.045), GREEN, f'foot{s}', 2.2, 18, 10) for k, s in SIDES]
    arms = ALIEN.arms(GREEN, ((-0.1, 0.045), (0.3, 0.042), (0.65, 0.037), (1.0, 0.032)))
    for k, s in SIDES:
        arms += fingers(k, s, ALIEN, GREEN)
    clips = [('idle', 90, people.idle), ('walk', 24, waddle), ('attack', 30, attack), ('hurt', 24, hurt), ('wave', 60, people.wave)]
    return {'Head': alien_head(), 'Body': body, 'Arms': arms, 'Legs': legs}, ALIEN.bones(), clips, ALIEN.hip


UFO_BONES = {'root': (None, (0, 0, 0), (0, 0, 0.1)), 'hips': ('root', (0, 0, 0.34), (0, 0, 0.44)), 'head': ('hips', (0, 0, 0.42), (0, 0, 0.72)), 'eyes': ('head', (0, -0.1, 0.62), (0, -0.1, 0.66)), 'lights': ('hips', (0, 0, 0.33), (0, 0, 0.43)),
             'armUpL': ('head', (0.07, -0.02, 0.5), (0.13, -0.05, 0.5)), 'armUpR': ('head', (-0.07, -0.02, 0.5), (-0.13, -0.05, 0.5))}


def ufo():
    violet, dark, steel = '#8f7fdb', '#6b5bb8', '#8b96a8'
    rows = [(0.235, 0.16), (0.24, 0.24), (0.27, 0.42), (0.31, 0.545), (0.345, 0.575), (0.38, 0.55), (0.42, 0.44), (0.452, 0.3), (0.462, 0.26)]
    disc = [loft([(z, 0, 0, r, r) for z, r in rows], lambda x, y, z: dark if z < 0.327 else violet, 'hips', seg=60)]
    disc += [hoop((0, 0, 0.462), 0.262, 0.022, '#a99cf0', 'hips', seg=36), can(0, 0, 0.2, 0.245, 0.13, 0.17, '#fff2a8', 'hips', seg=28, bevel=0.015), hoop((0, 0, 0.24), 0.17, 0.016, steel, 'hips', seg=28)]
    disc.append(tube([(0.47 * math.sin(math.radians(a)), -0.47 * math.cos(math.radians(a)), 0.412, w) for a, w in ((-52, 0.004), (-40, 0.016), (-25, 0.016), (-12, 0.004))], '#c6bcf8', 'hips', 8, 0.6, side=(0, 0, 1), outline=0))
    lights = []
    for i in range(12):
        a = TAU * i / 12 + 0.26
        lights.append(blob((0.525 * math.sin(a), -0.525 * math.cos(a), 0.302), (0.034, 0.034, 0.03), ('#ffe14d', '#ff7b7b', '#7be0ff')[i % 3], 'lights', seg=16, rows=10, outline=0.8))
    legs = []
    for i in range(3):
        a = TAU * i / 3 + math.pi / 3
        s, c = math.sin(a), -math.cos(a)
        legs += [tube([(0.24 * s, 0.24 * c, 0.27, 0.02), (0.34 * s, 0.34 * c, 0.05, 0.018)], steel, 'hips', 10, steps=1), blob((0.345 * s, 0.345 * c, 0.036), (0.045, 0.045, 0.036), '#5b6678', 'hips', seg=16, rows=10)]
    pilot = fit(alien_head(), 0.56, (0, -0.02, -0.105), (0, 0, 0.725)) + [loft([(0.44, 0, 0, 0.09, 0.075), (0.48, 0, 0, 0.09, 0.075), (0.53, 0, 0, 0.05, 0.045)], GREEN, 'head')]
    for k, s in SIDES:
        up = 1 if k > 0 else 0
        pilot.append(tube([(0.06 * k, -0.02, 0.5, 0.02), (0.11 * k, -0.05, 0.49 + 0.02 * up, 0.019), (0.15 * k, -0.07, 0.5 + 0.06 * up, 0.024)], GREEN, f'armUp{s}', 10, steps=3))
    dome = glass((0, 0, 0.455), 0.265, 0.4, bone='hips')
    shine = [tube([(0.24 * math.sin(math.radians(a)) * w, -0.24 * math.cos(math.radians(a)) * w, z, r) for a, w, z, r in ((-52, 1.03, 0.56, 0.005), (-50, 0.98, 0.64, 0.013), (-46, 0.86, 0.72, 0.012), (-40, 0.66, 0.785, 0.004))], WHITE, 'hips', 8, steps=3, outline=0)]
    spin = lambda move: lambda t: {**move(t), 'lights': {'turn': (0, 0, TAU * t / 4)}}
    clips = [('idle', 90, spin(hover(0.0, 0.03))), ('walk', 45, spin(hover(0.02, 0.03, 0.16))), ('attack', 30, swoop()), ('hurt', 24, reel()), ('jump', 36, jump)]
    return {'Disc': disc, 'Lights': lights, 'Legs': legs, 'Pilot': pilot, 'Dome': dome, 'Shine': shine}, UFO_BONES, clips, None


# ---- slime ------------------------------------------------------------------------------------------

def dome_body(main, dark, light, wide=0.47, tall=0.84, flare=0.07, waves=7, shine=WHITE):
    """The body of a slime, and a function that gives points on it: (degrees, height, lift)."""
    radius = lambda z: wide * max(0.0, 1 - (z / tall) ** 2.3) ** 0.46 + flare * (1 - fade(z, 0.0, 0.2))
    rows = [(0.0, 0, 0, 0.86 * wide, 0.79 * wide), (0.006, 0, 0, 1.07 * wide, 0.985 * wide)]
    for i in range(1, 19):
        z = (0.022, 0.05, 0.085, 0.118, 0.15)[i - 1] if i < 6 else 0.15 + (tall - 0.15) * math.sin(math.pi / 2 * (i - 5) / 13.5)
        rows.append((z, 0, 0, radius(z), radius(z) * 0.92))

    def hem(x, y, z):
        a, k = math.atan2(y, x), 1 - fade(z, 0.02, 0.2)
        g = 1 + 0.06 * math.cos(waves * a) * k
        return x * g, y * g, z + 0.028 * (1 - math.cos(waves * a)) * (1 - fade(z, 0.0, 0.12))
    body = [loft(rows, lambda x, y, z: dark if z < 0.15 else main, 'hips', seg=98).bend(hem)]
    front = lambda x, z: -0.92 * math.sqrt(max(1e-4, radius(max(z, 0.05)) ** 2 - x * x))

    def at(side, z, lift=0.0):
        a, r = math.radians(side), radius(z) + lift
        return Vector((r * math.sin(a), -0.92 * r * math.cos(a), z))
    body.append(tube([(*at(a, z, -0.008), r) for a, z, r in ((-50, 0.44, 0.006), (-47, 0.54, 0.021), (-42, 0.64, 0.022), (-32, 0.72, 0.007))], shine, 'hips', 10, steps=4, outline=0))
    for a, z, r in ((-56, 0.36, 0.02), (52, 0.4, 0.03), (60, 0.29, 0.016), (-34, 0.2, 0.022), (30, 0.19, 0.018), (110, 0.45, 0.035), (150, 0.3, 0.025), (-120, 0.5, 0.03), (-160, 0.36, 0.02)):
        p = at(a, z)
        body.append(dab(p, (p.x, p.y, 0.25), (r, r, r * 0.3), light, 'hips', seg=14, rows=6))
    return body, front, at


def crown(z, r, tall, points=5, color=GOLD, dark='#d99a2b', bone='head', gems=(RED, BLUE), lean=0.12):
    n = points * 10
    outer, low = [], []
    rings = []
    for grow, h in ((0.94, 'top'), (0.94, 0), (1.0, 0), (1.0, 0.28), (1.0, 'top')):
        ring = []
        for i in range(n):
            a = TAU * i / n - math.pi / 2
            u = abs(((i / 10 + 0.5) % 1) - 0.5) * 2
            high = tall * (1 - 0.55 * u) if h == 'top' else tall * h
            k = r * grow * (1 + lean * high / tall)
            ring.append((k * math.cos(a), k * math.sin(a), z + high))
        rings.append(ring)
    verts = [v for ring in rings for v in ring]
    faces, colors = [], []
    for j in range(5):
        for i in range(n):
            faces.append((j * n + i, j * n + (i + 1) % n, ((j + 1) % 5) * n + (i + 1) % n, ((j + 1) % 5) * n + i))
            colors.append(dark if j in (0, 2) else color)
    part = Part(verts, faces, color, bone)
    part.colors = colors
    parts = [part]
    for i in range(points):
        a = TAU * i / points - math.pi / 2
        k = r * (1 + lean)
        parts.append(blob((k * math.cos(a), k * math.sin(a), z + tall + 0.012), (0.03, 0.03, 0.03), gems[i % 2 if i else 1], bone, seg=16, rows=10))
        parts.append(dab((r * 1.03 * math.cos(a), r * 1.03 * math.sin(a), z + tall * 0.36), (math.cos(a), math.sin(a), 0), (0.024, 0.024, 0.012), gems[(i + 1) % 2 if i else 0], bone, outline=0.6, seg=14, rows=8))
    return parts


SLIME_BONES = {'root': (None, (0, 0, 0), (0, 0, 0.1)), 'hips': ('root', (0, 0, 0), (0, 0, 0.4)), 'head': ('hips', (0, 0, 0.45), (0, 0, 0.85)), 'eyes': ('hips', (0, -0.44, 0.46), (0, -0.44, 0.52))}


def slime():
    body, front, at = dome_body('#b678e2', '#9857c6', '#d3a6f2', shine='#ecd6fb')
    c, r = (0, 0, 0.0), (0.5, 0.46, 0.84)
    face = []
    for part in ball_eyes((0, 0, 0.46), (0.445, 0.41, 0.3), 19, 0, 0.078, look=((-0.12, 0.0), (0.12, 0.0))):
        face.append(part)
    face += [line([(x * k, z, w) for x, z, w in ((0.055, 0.548, 0.012), (0.14, 0.585, 0.015), (0.24, 0.612, 0.01))], front, lift=0.012, bone='hips', outline=0.3) for k in (1, -1)]
    top, low = curve(-0.14, 0.14, lambda u: 0.325 + 0.012 * u * u + 0.012), curve(-0.14, 0.14, lambda u: 0.337 - 0.105 * (1 - u ** 4) ** 0.7)
    face += [strip(curve(-0.152, 0.152, lambda u: 0.349 + 0.01 * u * u), curve(-0.152, 0.152, lambda u: 0.349 - 0.13 * (1 - u ** 4) ** 0.7), front, DARK, 'hips', 0.004), strip(top, low, front, '#7a2d52', 'hips', 0.008)]
    face.append(strip(curve(-0.08, 0.08, lambda u: 0.262 + 0.022 * (1 - u * u)), curve(-0.08, 0.08, lambda u: 0.262 - 0.022 * (1 - u * u)), front, '#f58ba0', 'hips', 0.012))
    face.append(fang(-0.075, 0.342, 0.022, 0.045, front, 'hips', 0.013))
    face += [patch((0.265 * k, 0.345), oval(0.042, 0.026), front, '#f7a0b8', 'hips', 0.006) for k in (1, -1)]
    return {'Body': body, 'Face': face, 'Crown': crown(0.775, 0.19, 0.21)}, SLIME_BONES, BLOB + BLOB_JUMP, None


def jelly():
    body, front, at = dome_body('#d9a1f2', '#ba7be0', '#ecc9fa', shine='#f8eafe', tall=0.8)
    face = ball_eyes((0, 0, 0.42), (0.455, 0.42, 0.3), 19, 0, 0.082, look=((-0.05, 0.0), (0.05, 0.0)))
    face.append(line([(-0.065, 0.315, 0.007), (-0.03, 0.293, 0.009), (0.03, 0.293, 0.009), (0.065, 0.315, 0.007)], front, bone='hips', lift=0.004))
    face += [patch((0.25 * k, 0.325), oval(0.042, 0.026), front, '#fba6bf', 'hips', 0.006) for k in (1, -1)]
    return {'Body': body, 'Face': face}, SLIME_BONES, BLOB, None


# ---- trash can ----------------------------------------------------------------------------------------

def trash():
    steel, dark, rim, goo, goo_dark = '#8d9dac', '#6f7f8e', '#a5b4c2', '#8ac05c', '#69a03f'
    rig = Rig(hip=0.1, leg_x=0.13, ankle=0.05, shoulder=(0.27, 0.42), arm=0.42, neck=0.62, top=0.95, eyes=(-0.2, 0.795), lid=('head', (0, 0.2, 0.9), (0, 0.2, 1.05)), tongue=('spine', (0, -0.27, 0.33), (0, -0.36, 0.2)))
    k = lambda z: 0.245 + 0.075 * (z - 0.08) / 0.54
    front = lambda x, z: -math.sqrt(max(1e-4, k(z) ** 2 - x * x))
    body = [can(0, 0, 0.08, 0.62, k(0.08), k(0.62), steel, 'spine', seg=44, bevel=0.02), hoop((0, 0, 0.615), k(0.615), 0.022, rim, 'spine', seg=36), hoop((0, 0, 0.1), k(0.1) + 0.002, 0.015, dark, 'spine', seg=36)]
    for i in range(16):
        a = TAU * (i + 0.5) / 16
        if abs((a - math.pi * 1.5)) < 0.95:
            top = 0.2
        else:
            top = 0.54
        body.append(tube([((k(z) - 0.002) * math.cos(a), (k(z) - 0.002) * math.sin(a), z, 0.0085) for z in (0.14, top)], dark, 'spine', 8, steps=1, outline=0))
    w = 0.215
    face = [strip(curve(-w - 0.014, w + 0.014, lambda u: 0.548 + 0.0 * u), curve(-w - 0.014, w + 0.014, lambda u: 0.27 + 0.045 * u * u), front, DARK, 'spine', 0.004), strip(curve(-w, w, lambda u: 0.534), curve(-w, w, lambda u: 0.285 + 0.045 * u * u), front, '#4b2e3b', 'spine', 0.009)]
    face += [fang(x, 0.536, 0.026, h, front, 'spine', 0.014) for x, h in ((-0.18, 0.06), (-0.12, 0.045), (-0.06, 0.05), (0.0, 0.042), (0.06, 0.05), (0.12, 0.045), (0.18, 0.06))]
    face += [fang(x, 0.31, 0.022, -0.04, front, 'spine', 0.014) for x in (-0.16, 0.165)]
    face.append(tube([(0.0, -0.24, 0.35, 0.07), (0.01, -0.31, 0.335, 0.088), (0.03, -0.355, 0.27, 0.085), (0.045, -0.35, 0.19, 0.066)], '#f27d96', 'tongue', 18, 0.32, steps=5))
    face.append(tube([(0.005, -0.335, 0.35, 0.004), (0.028, -0.384, 0.28, 0.006), (0.04, -0.375, 0.215, 0.004)], '#cf5673', 'tongue', 6, steps=3, outline=0))
    slop = [blob((0, 0, 0.64), (0.3, 0.3, 0.06), goo_dark, 'head', 2.2, 36, 12), blob((0, 0, 0.7), (0.262, 0.262, 0.075), goo, 'head', 2.2, 36, 12), blob((0.01, 0.02, 0.77), (0.2, 0.19, 0.08), goo, 'head', 2.1, 30, 12)]
    slop += [tube([(x, -math.sqrt(0.318 ** 2 - x * x), 0.645, 0.03), (x, -math.sqrt(0.333 ** 2 - x * x), 0.61, 0.028), (x, -math.sqrt(0.335 ** 2 - x * x), h, 0.03)], goo_dark, 'spine', 12, steps=3, outline=0.8) for x, h in ((-0.2, 0.575), (0.24, 0.585))]
    peel = [tube([(0.17, -0.06, 0.8, 0.02), (0.25, -0.07, 0.84, 0.036), (0.32, -0.06, 0.9, 0.022), (0.35, -0.055, 0.935, 0.008)], '#ffd84d', 'head', 12, 0.6, side=(0, 0, 1)), tube([(0.19, -0.075, 0.8, 0.018), (0.265, -0.11, 0.79, 0.028), (0.3, -0.12, 0.735, 0.006)], '#f6c93a', 'head', 12, 0.45, side=(0, 1, 0)), blob((0.355, -0.055, 0.945), (0.012, 0.012, 0.014), DARK, 'head', seg=8, rows=6)]
    look = []
    for s, x, dx in (('L', 0.098, -0.15), ('R', -0.098, 0.15)):
        look.append(blob((x, -0.165, 0.815), (0.09, 0.075, 0.094), WHITE, 'eyes', seg=26, rows=16))
        look.append(dab((x + dx * 0.09, -0.236, 0.812), (0, -1, 0), (0.044, 0.046, 0.014), DARK, 'eyes', seg=18, rows=8))
        look.append(dab((x + dx * 0.09 - 0.014, -0.249, 0.829), (0, -1, 0), (0.015, 0.016, 0.006), WHITE, 'eyes', seg=10, rows=6))
    look += [tube([(0.02 * m, -0.225, 0.876, 0.013), (0.09 * m, -0.228, 0.908, 0.015), (0.16 * m, -0.185, 0.93, 0.008)], DARK, 'head', 8, outline=0.3) for m in (1, -1)]
    lid = [loft([(0.0, 0, 0, 0.3, 0.3), (0.012, 0, 0, 0.315, 0.315), (0.035, 0, 0, 0.312, 0.312), (0.075, 0, 0, 0.24, 0.24), (0.105, 0, 0, 0.12, 0.12), (0.112, 0, 0, 0.05, 0.05)], lambda x, y, z: dark if z < 0.035 else rim, 'lid', seg=40),
           tube([(-0.055, 0, 0.095, 0.014), (-0.045, 0, 0.145, 0.014), (0.045, 0, 0.145, 0.014), (0.055, 0, 0.095, 0.014)], dark, 'lid', 10)]
    lid = [p.turn(-0.2, 0.16).move(0, 0.035, 0.925) for p in lid]
    arms = rig.arms('#7f8e9d', ((-0.08, 0.042), (0.3, 0.042), (0.6, 0.041), (0.92, 0.04)))
    for m, s in SIDES:
        for t in (0.2, 0.35, 0.5, 0.65, 0.8):
            a, b = rig.along(m, t - 0.012), rig.along(m, t + 0.012)
            arms.append(tube([(*a, 0.046), (*b, 0.046)], dark, rig.arm_bone(m, s), 14, steps=1, round_ends=False, outline=0))
        x, y, z = rig.along(m, 1.02)
        arms += [tube([(*rig.along(m, 0.86), 0.052), (*rig.along(m, 0.92), 0.052)], WHITE, f'hand{s}', 14, steps=1, round_ends=False), blob((x, y, z), (0.066, 0.06, 0.07), '#f6f1e4', f'hand{s}', 2.2, 20, 14), blob((x - 0.03 * m, y - 0.055, z + 0.01), (0.024, 0.028, 0.032), '#f6f1e4', f'hand{s}', seg=12, rows=10)]
    feet = [blob((0.13 * m, -0.03, 0.04), (0.095, 0.13, 0.05), '#7a4e33', f'foot{s}', 2.6, 24, 12).bend(lambda x, y, z: (x, y, max(z, 0.0))) for m, s in SIDES] + [can(0.13 * m, 0, 0.04, 0.12, 0.06, 0.06, '#5f3b26', f'legLow{s}', seg=18) for m, s in SIDES]

    def flap(base, much=0.22, beat=1):
        def pose(t):
            out = base(t)
            b = abs(math.sin(math.pi * beat * t))
            out['lid'] = {'turn': (-much * b, 0, 0), 'move': (0, 0, 0.05 * b)}
            out['tongue'] = {'turn': (0.16 * math.sin(TAU * beat * t), 0, 0.1 * math.sin(TAU * t))}
            return out
        return pose
    clips = [('idle', 90, flap(people.idle, 0.12, 2)), ('walk', 24, flap(waddle, 0.3, 2)), ('attack', 30, flap(attack, 0.8)), ('hurt', 24, flap(hurt, 0.5)), ('jump', 36, flap(jump, 0.6))]
    clips = [(n, f, people._sized(m, 0.8)) for n, f, m in clips]
    return {'Can': body, 'Face': face, 'Slop': slop + peel, 'Eyes': look, 'Lid': lid, 'Arms': arms, 'Feet': feet}, rig.bones(), clips, 0.36


# ---- pumpkin --------------------------------------------------------------------------------------------

def pumpkin():
    orange, groove, green, glow = '#f58f2a', '#d9701c', '#69a845', '#ffe04d'
    rig = Rig(hip=0.12, leg_x=0.13, ankle=0.05, shoulder=(0.36, 0.5), arm=0.3, neck=0.3, top=0.8, eyes=(-0.34, 0.545))
    c, r = (0, 0, 0.46), (0.42, 0.39, 0.365)
    rib = lambda a: 1 - 0.075 * abs(math.cos(5 * (a - math.pi / 2))) ** 6

    def front(x, z):
        k = max(0.02, 1 - ((z - c[2]) / r[2]) ** 2)
        y = -r[1] * math.sqrt(max(0.02, k - (x / r[0]) ** 2))
        return y * rib(math.atan2(y, x))
    body = [blob(c, r, orange, 'spine', 2.0, 100, 22).bend(lambda x, y, z: (x * rib(math.atan2(y, x)), y * rib(math.atan2(y, x)), z - 0.05 * max(0, 1 - math.hypot(x, y) / 0.2) * (z > c[2])))]
    for i in range(10):
        a = math.pi / 2 + math.pi * (i + 0) / 5
        pts = []
        for e in (-70, -40, -10, 20, 50, 74):
            q = math.radians(e)
            pts.append((r[0] * math.cos(a) * math.cos(q) * rib(a) * 0.995, r[1] * math.sin(a) * math.cos(q) * rib(a) * 0.995, c[2] + r[2] * math.sin(q), 0.009 if abs(e) < 65 else 0.003))
        body.append(tube(pts, groove, 'spine', 6, steps=4, outline=0))
    body.append(arc(c, (r[0], r[1], r[2]), [(-50, 18, 0.006), (-48, 32, 0.022), (-42, 45, 0.02), (-32, 54, 0.005)], '#ffc27a', 'spine', sink=0.9))
    face = []

    def glowing(points, bone, lift=0.012):
        x0, z0 = (sum(p[i] for p in points) / len(points) for i in (0, 1))
        big = []
        for x, z in points:
            d = math.hypot(x - x0, z - z0)
            big.append((x + (x - x0) / d * 0.017, z + (z - z0) / d * 0.017))
        return [decal(big, front, '#5a2a14', bone, lift * 0.6, 6), decal(points, front, glow, bone, lift, 6)]
    for m in (1, -1):
        face += glowing([(0.055 * m, 0.505), (0.2 * m, 0.52), (0.245 * m, 0.625), (0.05 * m, 0.555)], 'eyes')
        face.append(patch((0.135 * m, 0.54), oval(0.03, 0.028), front, DARK, 'eyes', 0.018, 3, 18))
    face += glowing([(-0.032, 0.435), (0.032, 0.435), (0, 0.48)], 'spine')
    n = 33
    xs = [-0.25 + 0.5 * i / (n - 1) for i in range(n)]
    u = [x / 0.25 for x in xs]
    tooth = lambda x, spots, w, h: sum(max(0, 1 - abs(x - s) / w) * h for s in spots)
    top = [(x, 0.385 + 0.035 * v * v - 0.0 - tooth(x, (-0.047, 0.094), 0.032, 0.045)) for x, v in zip(xs, u)]
    low = [(x, 0.235 + 0.17 * abs(v) ** 2.6 + tooth(x, (-0.094, 0.062), 0.034, 0.05)) for x, v in zip(xs, u)]
    low = [(x, min(z, t[1] - 0.002)) for (x, z), t in zip(low, top)]
    face += [strip([(x * 1.055, z + 0.014) for x, z in top], [(x * 1.055, z - 0.015) for x, z in low], front, '#5a2a14', 'spine', 0.007), strip(top, low, front, glow, 'spine', 0.012)]
    stem = [tube([(0, 0, 0.76, 0.075), (0, 0, 0.83, 0.05), (-0.03, 0, 0.92, 0.046), (-0.095, -0.01, 0.985, 0.052)], green, 'spine', 14, round_ends=False), hoop((0, 0, 0.785), 0.075, 0.022, '#568f38', 'spine', seg=16)]
    leaf = [(0.03, 0, 0.82, 0.01), (0.1, -0.01, 0.875, 0.05), (0.19, -0.02, 0.9, 0.05), (0.28, -0.03, 0.89, 0.004)]
    stem += [tube(leaf, '#7dbd52', 'spine', 14, 0.25, side=(0, 1, 0.3)), tube([(0.05, -0.012, 0.858, 0.004), (0.16, -0.022, 0.913, 0.005), (0.25, -0.035, 0.903, 0.003)], '#4f8a34', 'spine', 6, outline=0)]
    vines = []
    for m, s in SIDES:
        curl = [(0.0, 0.0, 0.034), (0.07, 0.03, 0.032), (0.13, 0.01, 0.03), (0.15, -0.06, 0.028), (0.115, -0.11, 0.025), (0.065, -0.1, 0.021), (0.06, -0.055, 0.017), (0.09, -0.05, 0.012)]
        x0, y0, z0 = rig.along(m, 0)
        vines.append(tube([(x0 + a * m, 0, z0 + b + 0.02, w) for a, b, w in curl], green, lambda x, y, z, s=s, x0=x0: {f'armUp{s}': 1 - fade(abs(x), 0.44, 0.49), f'armLow{s}': fade(abs(x), 0.44, 0.49)}, 12, side=(0, 1, 0), steps=5))
    feet = [blob((0.13 * m, -0.04, 0.045), (0.1, 0.135, 0.06), '#4f7fb0', f'foot{s}', 2.5, 24, 12).bend(lambda x, y, z: (x, y, max(z, 0.0))) for m, s in SIDES] + [can(0.13 * m, 0, 0.04, 0.17, 0.05, 0.055, '#3f6690', f'legLow{s}', seg=16) for m, s in SIDES]

    def roll(t):
        """Tumbles forward; as far as the ball is round."""
        out = {'hips': {'turn': (TAU * t, 0, 0), 'move': (0, 0.34 * math.sin(TAU * t), 0.34 * (1 - math.cos(TAU * t)) + 0.03 * abs(math.sin(TAU * t)) - 0.04)}}
        for s, k in (('L', 1), ('R', -1)):
            out[f'legUp{s}'], out[f'armUp{s}'] = {'turn': (-0.5, 0, 0), 'move': (0, 0, 0.05)}, {'turn': (0, 0.4 * k, 0)}
        return out
    clips = [(n, f, people._sized(m, 0.8)) for n, f, m in WADDLE + JUMP] + [('roll', 20, roll)]
    return {'Body': body, 'Face': face, 'Stem': stem, 'Vines': vines, 'Feet': feet}, rig.bones(), clips, 0.36


# ---- cat robot -------------------------------------------------------------------------------------------

def robot():
    amber, dark, steel, pale = '#f5ab45', '#d98a2b', '#8593a2', '#b7c1cc'
    rig = Rig(hip=0.16, leg_x=0.13, ankle=0.06, shoulder=(0.26, 0.48), arm=0.42, neck=0.6, top=0.95, eyes=(-0.1, 0.77), ears=('spine', (0, 0, 0.62), (0, 0, 0.8)))
    side = lambda z: 0.215 + 0.06 * (z - 0.15) / 0.42
    front = lambda x, z: -side(z) * 0.82
    from carpentry import block
    body = [block(0, 0, 0.15, 0.57, (0.43, 0.35), (0.55, 0.45), amber, 'spine', bevel=0.035)]
    body += [loft([(0.55, 0, 0, 0.27, 0.225), (0.562, 0, 0, 0.297, 0.255), (0.615, 0, 0, 0.297, 0.255), (0.63, 0, 0, 0.27, 0.235)], steel, 'spine', 5, 44)]
    body.append(prism([(-0.15, 0.24), (0.15, 0.24), (0.155, 0.41), (-0.155, 0.41)], -0.225, -0.17, '#24414f', 'spine', bevel=0.02))
    fish = lambda x, z: -0.2262
    body.append(strip(curve(-0.075, 0.055, lambda u: 0.325 + 0.036 * math.sqrt(max(0, 1 - u * u))), curve(-0.075, 0.055, lambda u: 0.325 - 0.036 * math.sqrt(max(0, 1 - u * u))), fish, '#7fe0ff', 'spine', 0.002))
    body += [decal([(0.045, 0.325), (0.105, 0.29), (0.09, 0.325), (0.105, 0.36)], fish, '#7fe0ff', 'spine', 0.003), patch((-0.045, 0.333), oval(0.007, 0.007), fish, '#24414f', 'spine', 0.005, 2, 10)]
    body += [dab((x, -side(z) * 0.82 - 0.012, z), (0, -1, 0), (0.017, 0.017, 0.012), '#a4641e', 'spine', seg=12, rows=6) for x, z in ((-0.185, 0.505), (0.185, 0.505), (-0.165, 0.195), (0.165, 0.195))]
    ears = []
    for m in (1, -1):
        ears += [prism([(0.125 * m, 0.0), (0.27 * m, 0.0), (0.262 * m, 0.24)][::m], -0.03, 0.03, amber, 'ears', bevel=0.015).turn(0, 0.12 * m).move(0.025 * m, 0.02, 0.79), prism([(0.172 * m, 0.03), (0.243 * m, 0.03), (0.241 * m, 0.155)][::m], -0.036, -0.02, '#f7a8b4', 'ears', bevel=0.006, outline=0).turn(0, 0.12 * m).move(0.025 * m, 0.02, 0.79)]
        ears.append(tube([(0.245 * m, 0.02, 0.62, 0.02), (0.258 * m, 0.02, 0.72, 0.018), (0.235 * m, 0.02, 0.82, 0.018)], steel, 'ears', 10))
    pilot = fit(cat_head(), 0.72, (0, 0.1, 0.13), FACE_AT)
    pilot += [blob((0, 0.06, 0.64), (0.105, 0.12, 0.09), '#f5a142', 'head', outline=0.8), tube([(0.05, 0.16, 0.64, 0.02), (0.15, 0.15, 0.7, 0.022), (0.17, 0.13, 0.8, 0.022), (0.15, 0.13, 0.85, 0.02)], lambda x, y, z: '#d97a26' if int(z / 0.03) % 2 else '#f5a142', 'head', 12, steps=6)]
    dome = glass((0, 0, 0.615), 0.255, 0.4, bone='spine')
    top = [tube([(0.235 * math.sin(math.radians(a)) * w, -0.235 * math.cos(math.radians(a)) * w, z, r) for a, w, z, r in ((-56, 1.03, 0.72, 0.005), (-54, 0.98, 0.8, 0.013), (-50, 0.86, 0.88, 0.012), (-44, 0.68, 0.94, 0.004))], WHITE, 'spine', 8, steps=3, outline=0)]
    top += [tube([(0, 0, 1.01, 0.012), (0, 0, 1.08, 0.012)], DARK, 'spine', 8, steps=1), blob((0, 0, 1.1), (0.034, 0.034, 0.034), RED, 'spine', seg=18, rows=12), blob((0, 0, 1.012), (0.045, 0.045, 0.014), steel, 'spine', seg=18, rows=8)]
    arms = rig.arms(pale, ((-0.1, 0.045), (0.3, 0.043), (0.6, 0.042), (0.95, 0.041)))
    for m, s in SIDES:
        arms += [tube([(*rig.along(m, t - 0.012), 0.048), (*rig.along(m, t + 0.012), 0.048)], '#96a3b1', rig.arm_bone(m, s), 14, steps=1, round_ends=False, outline=0) for t in (0.15, 0.3, 0.45, 0.6, 0.75)]
        x, y, z = rig.along(m, 1.1)
        arms += [tube([(*rig.along(m, 0.84), 0.058), (*rig.along(m, 0.92), 0.06)], WHITE, f'hand{s}', 16, steps=1, round_ends=False), blob((x, y, z), (0.095, 0.09, 0.095), RED, f'hand{s}', 2.2, 24, 16), blob((x - 0.05 * m, y - 0.07, z + 0.015), (0.036, 0.042, 0.045), RED, f'hand{s}', seg=14, rows=10), blob((x + 0.01 * m, y - 0.075, z + 0.05), (0.02, 0.012, 0.014), '#ffb0a8', f'hand{s}', seg=10, rows=6, outline=0)]
    legs = [can(0.13 * m, 0, 0.06, 0.2, 0.052, 0.052, steel, rig.leg_bone(s), seg=18) for m, s in SIDES] + [blob((0.13 * m, -0.03, 0.03), (0.105, 0.135, 0.085), amber, f'foot{s}', 2.3, 26, 14).bend(lambda x, y, z: (x, y, max(z, 0.0))) for m, s in SIDES]
    clips = [(n, f, people._sized(m, 0.8)) for n, f, m in WADDLE + JUMP]
    return {'Body': body, 'Ears': ears, 'Pilot': pilot, 'Dome': dome, 'Antenna': top, 'Arms': arms, 'Legs': legs}, rig.bones(), clips, 0.36


# ---- balloons ----------------------------------------------------------------------------------------------

def balloon(color, light, dark):
    def build():
        c, r = (0, 0, 0.8), (0.225, 0.225, 0.27)

        def drop(x, y, z):  # narrower toward the knot
            k = 1 - 0.32 * (1 - fade(z, 0.52, 0.85)) ** 1.5
            return x * k, y * k, z
        skin_ = [blob(c, r, color, 'hips', 2.0, 36, 24).bend(drop), can(0, 0, 0.485, 0.54, 0.045, 0.018, dark, 'hips', seg=18), arc(c, r, [(-46, 8, 0.004), (-44, 24, 0.018), (-38, 40, 0.017), (-26, 52, 0.004)], light, 'hips', sink=0.85)]
        cord = lambda x, y, z: (lambda t: {'hips': max(0, 1 - 3 * t), 'tail1': max(0, 1 - abs(3 * t - 1)), 'tail2': max(0, 1 - abs(3 * t - 2)), 'tail3': max(0, 3 * t - 2)})((0.5 - min(0.5, max(0, z))) / 0.5)
        string = [tube([(0, 0, 0.5, 0.006), (0.02, 0, 0.38, 0.006), (-0.02, 0, 0.25, 0.006), (0.015, 0, 0.12, 0.006), (0, 0, 0.02, 0.005)], '#8a6f5c', cord, 6, steps=6, outline=0.3)]
        bones = {'root': (None, (0, 0, 0), (0, 0, 0.1)), 'hips': ('root', (0, 0, 0.5), (0, 0, 0.8)), 'tail1': ('hips', (0, 0, 0.42), (0, 0, 0.28)), 'tail2': ('tail1', (0, 0, 0.28), (0, 0, 0.14)), 'tail3': ('tail2', (0, 0, 0.14), (0, 0, 0))}

        def pop(t):
            k = fade(t, 0, 0.35)
            s = 1 + 0.35 * k if t < 0.4 else 0.001
            return {'hips': {'size': (s, s, s), 'move': (0, 0, 0)}}
        return {'Balloon': skin_, 'String': string}, bones, [('idle', 90, hover(0, 0.04)), ('walk', 60, hover(0.03, 0.05, 0.14)), ('hurt', 12, pop)], None
    return build


# ---- people ---------------------------------------------------------------------------------------------------

def visitor(name, title, pieces, build, clips):
    def make():
        model = person(name, title, pieces(), build, clips)
        model.category = 'monsters'
        return model
    return make


def holding(base, right=None, left=None):
    """The same movement with the palms in fixed places (from the shoulder, in arm lengths)."""
    def pose(t):
        out = base(t)
        s = 0.02 * math.sin(TAU * t)
        for side, at in (('R', right), ('L', left)):
            if at:
                out[f'reach{side}'] = (at[0], at[1], at[2] + s)
        return out
    return pose


def striped(z0, z1, high, one, two):
    """The trunk with level stripes."""
    n = round((z1 - z0) / high)
    rows = [(z0 - 0.004, 0, 0, 0.12, 0.09)] + [(z0 + (z1 - z0) * i / n, 0, 0, *body_at(z0 + (z1 - z0) * i / n)) for i in range(n + 1)]
    return loft(rows, lambda x, y, z: (one, two)[int((z - z0) / (z1 - z0) * n) % 2], waist, BP, 36)


def striped_sleeves(one, two, r=0.053, n=9):
    out = []
    for k, s in people.SIDES:
        path = [mid(SHOULDER, ELBOW, -0.2)] + [mid(SHOULDER, WRIST, i / (n - 1) * 0.97) for i in range(n)]
        pts = [(p[0] * k, p[1], p[2], r if i else 0.045) for i, p in enumerate(path)]
        step = 0.97 * math.dist(SHOULDER, WRIST) / (n - 1)
        tone = lambda x, y, z, k=k: (one, two)[int(max(0, ((x * k - SHOULDER[0]) + (SHOULDER[2] - z)) / math.sqrt(2)) / step) % 2]
        out.append(tube(pts, tone, _arm_bone(k, s), 18, side=(0, 1, 0), steps=1))
    return out


def sack(at, size=1.0, bone='spine', color='#c4a472', dark='#8f7448'):
    """A bag of loot; `at` is its middle, the neck points up and forward."""
    x, y, z = at
    s = size
    bag = [blob((x, y, z), (0.15 * s, 0.13 * s, 0.17 * s), color, bone, 2.1, 26, 16)]
    neck = [(x + 0.01, y - 0.02 * s, z + 0.14 * s, 0.06 * s), (x + 0.015, y - 0.05 * s, z + 0.2 * s, 0.034 * s), (x + 0.02, y - 0.08 * s, z + 0.24 * s, 0.034 * s)]
    bag += [tube(neck, color, bone, 16), hoop((x + 0.015, y - 0.055 * s, z + 0.2 * s), 0.034 * s, 0.011 * s, dark, bone, seg=14)]
    bag += [tube([(x - 0.05 * s, y + 0.115 * s, z - 0.03 * s, 0.004), (x + 0.03 * s, y + 0.125 * s, z + 0.03 * s, 0.004)], dark, bone, 6, steps=1, outline=0)]
    return bag


KID_SIZE = dict(wide=1.12, deep=1.12, hip=0.33, arm_thick=1.05, leg_thick=1.1, head=1.2)
SCOWL = ((0.028, 0.925), (0.068, 0.943), (0.115, 0.962))


def cross_eyes(z=0.888):
    parts = eyes(face_y, 0.074, z, 0.031, 0.027, '#4a2a20', (0.0145, 0.018), lid=(0.013, 0.4), look=(0.007, -0.002), rim=0)
    return parts


def thief_():
    ink, cream = '#33333a', '#f6f0e4'
    mask = [strip(curve(-0.158, 0.158, lambda u: 0.926 + 0.004 * math.cos(3 * u), 25), curve(-0.158, 0.158, lambda u: 0.852 + 0.022 * max(0, 1 - abs(u) / 0.28) - 0.004 * abs(u) + 0.012 * abs(u) ** 6, 25), face_y, ink, 'head', 0.003, 5)]
    mask += [tube([(0.15 * k, face_y(0.15, 0.89) + 0.004, 0.892, 0.028), (0.17 * k, -0.02, 0.893, 0.026), (0.165 * k, 0.06, 0.895, 0.024)], ink, 'head', 12, 0.25, side=(0, 0, 1), outline=0.3) for k in (1, -1)]
    grin = [strip(curve(-0.056, 0.056, lambda u: 0.812 + 0.006 * u * u), curve(-0.056, 0.056, lambda u: 0.812 - 0.043 * (1 - u ** 4) ** 0.6), face_y, DARK, 'mouth', 0.003), strip(curve(-0.05, 0.05, lambda u: 0.8075 + 0.005 * u * u), curve(-0.05, 0.05, lambda u: 0.8065 - 0.032 * (1 - u ** 4) ** 0.6), face_y, WHITE, 'mouth', 0.006)]
    grin += [line([(-0.047, 0.792, 0.0018), (0, 0.789, 0.0018), (0.047, 0.792, 0.0018)], face_y, '#a99a94', 'mouth', 0.007)] + [line([(x, 0.806, 0.0016), (x, 0.779, 0.0016)], face_y, '#a99a94', 'mouth', 0.007, steps=1) for x in (-0.025, 0, 0.025)]
    face = mask + cross_eyes() + parents.brows(people.HAIR, 0.0085, SCOWL) + grin + parents.nose() + [patch((0.112 * k, 0.815), oval(0.027, 0.018), face_y, people.CHEEK, 'head', 0.003) for k in (1, -1)]
    bag = sack((-0.13, 0.2, 0.5), 1.15)
    bag += [tube([(-0.115, 0.14, 0.72, 0.034), (-0.12, 0.05, 0.725, 0.03), (-0.095, -0.06, 0.7, 0.028), (-0.075, -0.125, 0.635, 0.032), (-0.065, -0.15, 0.575, 0.045)], '#c4a472', 'spine', 14, 0.7)]
    return {'Head': head(), 'Face': face, 'Hair': people.hair_short(hat=True), 'Beanie': parents.beanie('#3b3b42', '#4b4b54')[:-1], 'Shirt': [striped(0.345, 0.71, 0.0365, ink, cream), *people.collar(ink), *striped_sleeves(cream, ink)], 'Hands': hands(), 'Sack': bag,
            'Trousers': trousers('#a98f6c', '#8f7655'), 'Shoes': shoes('#3b3a40', sole='#2a292e', laces=None)}


GRAB = (0.2, -0.62, 0.02)
THIEF_CLIPS = [('idle', 90, holding(people.idle, GRAB)), ('walk', 22, holding(people.walk, GRAB)), ('attack', 30, attack), ('hurt', 24, hurt)]


def spiral_eyes(back=None, r=0.034, w=0.0042, rim=False):
    parts = []
    for k in (1, -1):
        if back:
            parts += [patch((0.074 * k, 0.888), oval(r + 0.007, r + 0.007), face_y, DARK, 'eyes', 0.002, 4, 24), patch((0.074 * k, 0.888), oval(r + 0.002, r + 0.002), face_y, back, 'eyes', 0.004, 4, 24)]
        parts.append(spiral(0.074 * k, 0.888, r * (0.8 if back else 1), face_y, w=w, turn=k))
    return parts


def gape(w, up, down, z=0.803, tongue='#f08379', teeth=()):
    """A mouth that hangs open with the tongue out."""
    parts = [strip(curve(-w, w, lambda u: z + up * (1 - u * u)), curve(-w, w, lambda u: z - down * (1 - u ** 4) ** 0.6), face_y, people.MOUTH, 'mouth', 0.003)]
    parts.append(tube([(0.012, face_y(0, z - down * 0.4) + 0.004, z - down * 0.45, 0.017), (0.016, face_y(0, z - down) - 0.008, z - down * 0.95, 0.017), (0.018, face_y(0, z - down) - 0.006, z - down * 1.5, 0.013)], tongue, 'mouth', 12, 0.45, outline=0.5))
    parts += [strip([(x - 0.009, z + up * 0.85), (x + 0.009, z + up * 0.85)], [(x - 0.008, z + up * 0.85 - 0.014), (x + 0.008, z + up * 0.85 - 0.014)], face_y, '#fffbe8', 'mouth', 0.006, 2) for x in teeth]
    return parts


def dizzy_():
    blue, fold = '#a5cdec', '#7fb0d8'
    worried = ((0.04, 0.955), (0.075, 0.952), (0.112, 0.935))
    face = spiral_eyes() + parents.nose() + parents.brows(people.HAIR, 0.0085, worried) + gape(0.048, 0.007, 0.036) + [patch((0.1 * k, 0.826), oval(0.032, 0.022), face_y, '#f58f7f', 'head', 0.0025) for k in (1, -1)] + [patch((0, 0.862), oval(0.03, 0.012), face_y, '#f7ab8d', 'head', 0.0015)]
    tie = [people.on_chest([(0, 0.668, 0.018), (0.002, 0.645, 0.014)], '#c0474f', flat=0.6, outline=0.7, lift=0.012), people.on_chest([(0.002, 0.64, 0.011), (0.012, 0.56, 0.021), (0.022, 0.49, 0.026), (0.024, 0.455, 0.005)], '#c0474f', flat=0.35, outline=0.8, lift=0.01)]
    buttons = [blob((-0.012, body_y(-0.012, z) - 0.002, z), (0.0055, 0.004, 0.0055), WHITE, waist, seg=10, rows=6, outline=0.3) for z in (0.4, 0.46)]
    return {'Head': head(), 'Face': face, 'Hair': people.hair_short(), 'Shirt': shirt(blue) + parents.loose_hem(blue, 0.31, 0.168) + parents.collar_wings(blue, 0.012) + rolled_sleeves(blue, fold) + buttons, 'Tie': tie, 'Neck': people.undershirt(people.SKIN), 'Arms': bare_arms(), 'Hands': hands(),
            'Trousers': trousers('#b39a72', '#957d58'), 'Shoes': shoes('#6d7f9c', '#8899b3')}


def stagger(base, much):
    """Sways like someone who has turned around too often."""
    def pose(t):
        out = base(t)
        s, c = math.sin(TAU * t), math.cos(TAU * t)
        h = out.setdefault('hips', {})
        a, m = h.get('turn', (0, 0, 0)), h.get('move', (0, 0, 0))
        h['turn'], h['move'] = (a[0] + 0.5 * much * c, a[1] + much * s, a[2]), (m[0] + 0.12 * much * s, m[1], m[2])
        out['head'] = {'turn': (0.8 * much * c, -1.1 * much * s, 0.5 * much * c)}
        out['armUpR'] = {'turn': (-0.35, 1.25 + 0.5 * much * s, 0)}
        out['armLowR'] = {'turn': (0, 0.5 + much * c, 0)}
        return out
    return pose


DIZZY_CLIPS = [('idle', 90, stagger(people.idle, 0.12)), ('walk', 32, stagger(people.walk, 0.24)), ('attack', 30, attack), ('hurt', 24, hurt)]


def thug_():
    coal, dark = '#4c4c53', '#36363c'
    hat = [p.turn(0, 0, math.pi, about=(0, 0.004, 0)) for p in people.cap(coal, coal)]
    y_hat = lambda x, z: 0.004 - 0.168 * math.sqrt(max(0.01, 1 - (x / 0.173) ** 2 - ((z - 0.972) / 0.142) ** 2))
    hat += [strip(curve(-0.052, 0.052, lambda u: 0.99 + 0.05 * math.sqrt(max(0, 1 - u * u))), curve(-0.052, 0.052, lambda u: 0.99), y_hat, people.HAIR, 'head', 0.008), line([(-0.058, 0.99, 0.0045), (-0.045, 1.028, 0.0045), (0, 1.044, 0.0045), (0.045, 1.028, 0.0045), (0.058, 0.99, 0.0045)], y_hat, dark, lift=0.01),
            line([(-0.058, 0.99, 0.011), (0, 0.99, 0.011), (0.058, 0.99, 0.011)], y_hat, coal, lift=0.008, outline=0.4)] + [dab((x, y_hat(x, 0.99) - 0.02, 0.99), (0, -1, 0), (0.004, 0.004, 0.003), dark, 'head', seg=8, rows=6) for x in (-0.03, 0, 0.03)]
    shades = []
    for k in (1, -1):
        lens = [(0.012 * k, 0.905), (0.14 * k, 0.913), (0.132 * k, 0.868), (0.105 * k, 0.848), (0.045 * k, 0.852), (0.02 * k, 0.875)]
        shades += [decal(lens, lambda x, z: face_y(x, z) - 0.012, '#1f1b1d', 'eyes', 0.004, 4), decal([(0.06 * k + 0.012, 0.9), (0.06 * k + 0.027, 0.9), (0.06 * k - 0.004, 0.86), (0.06 * k - 0.019, 0.86)], lambda x, z: face_y(x, z) - 0.012, '#77737a', 'eyes', 0.008, 3, 2)]
        shades.append(tube([(x, face_y(x, z) - 0.012, z, 0.0065) for x, z in lens], '#1f1b1d', 'eyes', 8, steps=0, closed=True, side=(0, 1, 0), outline=0.35))
        shades.append(tube([(0.136 * k, face_y(0.136, 0.905) - 0.012, 0.905, 0.009), (0.162 * k, -0.06, 0.903, 0.008), (0.17 * k, 0, 0.9, 0.007)], '#1f1b1d', 'head', 8, outline=0.35))
    shades.append(line([(-0.02, 0.9, 0.0065), (0.02, 0.9, 0.0065)], lambda x, z: face_y(x, z) - 0.013, '#1f1b1d', 'eyes', steps=1, outline=0.35))
    skin_ = '#f0bd90'
    face = [blob((0, face_y(0, 0.845) - 0.004, 0.846), (0.024, 0.024, 0.021), '#eda87c', 'head', seg=18, rows=12, outline=0.35), line([(-0.045, 0.782, 0.0035), (-0.02, 0.797, 0.0045), (0.02, 0.797, 0.0045), (0.045, 0.782, 0.0035)], face_y, bone='mouth', lift=0.004), line([(-0.014, 0.768, 0.003), (0.014, 0.768, 0.003)], face_y, '#c98f68', 'mouth', 0.003, steps=1)]
    face += parents.brows(people.HAIR, 0.011, ((0.022, 0.925), (0.068, 0.945), (0.12, 0.96))) + [patch((0, 0.775), oval(0.105, 0.05), face_y, '#e2ab7e', 'head', 0.0012, 5, 28)]
    return {'Head': head(skin_, '#d99468'), 'Face': face, 'Glasses': shades, 'Hair': people.hair_short(hat=True)[:3], 'Cap': hat, 'Hoodie': shirt(coal, dark) + people.sleeves(coal, dark) + people.hood_down(coal) + people.belly_pocket('#26262b') + people.strings('#b9b5b0'), 'Neck': people.undershirt(coal), 'Hands': hands(skin_),
            'Trousers': trousers('#c9b48e', '#ab956d'), 'Shoes': shoes('#4a4a52', '#5c5c66')}


PROUD = dict(right=(-0.02, -0.2, -0.66), left=(0.02, -0.2, -0.66))
THUG_CLIPS = [('idle', 90, holding(people.idle, **PROUD)), ('walk', 28, people.walk), ('attack', 30, attack), ('hurt', 24, hurt)]


def zombie_():
    skin_, inner, rag, jeans = '#9dbf8c', '#789a69', '#8a6a50', '#5f7d9c'
    f = face_y
    face = spiral_eyes('#fbf6c4', 0.037) + gape(0.055, 0.02, 0.026, 0.796, '#ee8d84', (-0.028, 0.018)) + parents.brows('#55703f', 0.006, ((0.045, 0.952), (0.078, 0.955), (0.112, 0.94)))
    face += [patch((0.0075 * k, 0.842), oval(0.0038, 0.008), f, '#4a5f3f', 'head', 0.004, 2, 10) for k in (1, -1)]
    face += [line([(-0.05, 0.99, 0.0022), (0, 0.984, 0.003), (0.05, 0.99, 0.0022)], f, inner), line([(-0.03, 1.004, 0.002), (0.02, 1.0, 0.0026), (0.045, 1.004, 0.002)], f, inner), patch((0.085, 0.985), oval(0.026, 0.018), f, inner, 'head', 0.002, 3, 18), patch((0.118, 0.955), oval(0.009, 0.009), f, inner, 'head', 0.002, 2, 12), line([(0.125, 0.835, 0.002), (0.135, 0.815, 0.0035), (0.125, 0.79, 0.002)], f, inner), line([(-0.125, 0.835, 0.002), (-0.138, 0.81, 0.0035)], f, inner, steps=1)]
    hair = []
    for a, e, h in ((-60, 60, 0.05), (-25, 74, 0.06), (30, 70, 0.055), (70, 55, 0.05), (110, 45, 0.045), (-110, 48, 0.05), (160, 60, 0.05), (85, 30, 0.035)):
        p, q = on(people.HEAD, people.FACE, a, e, -0.004), on(people.HEAD, people.FACE, a, e, h)
        hair.append(tube([(*p, 0.0045), (*((p + q) / 2 + Vector((0.008, 0, 0.004))), 0.004), (*(q + Vector((0.02, 0, -0.008))), 0.0015)], '#4b4a38', 'head', 6, steps=3, outline=0.2))
    jag = lambda x, y, z, n=11: 0.5 + 0.5 * math.cos(n * math.atan2(y, x)) * (1 if math.sin(3 * math.atan2(y, x) + 1) > -0.4 else 0.4)
    torn = lambda z0: lambda x, y, z: (x, y, z - 0.035 * jag(x, y, z) * (1 - fade(z, z0, z0 + 0.03)))
    top = shirt(rag)[:1] + [loft([(0.33, 0, 0, 0.14, 0.11), (0.332, 0, 0, 0.165, 0.132), (0.37, 0, 0, 0.162, 0.13), (0.44, 0, 0, 0.156, 0.125), (0.46, 0, 0, 0.13, 0.1)], rag, 'hips', BP, 90).bend(torn(0.335))] + people.collar('#6f5340', 0.01)
    top += people.short_sleeves(rag) + [patch((x, z), oval(w, w * 0.8), body_y, '#5f4635', 'spine', 0.003, 3, 14) for x, z, w in ((0.045, 0.5, 0.014), (0.02, 0.475, 0.008), (-0.07, 0.56, 0.01))]
    legs = trousers(jeans, low=0.15) + [bare for bare in bare_legs(skin_)]
    for k, s in people.SIDES:
        legs.append(tube([(0.0865 * k, 0.003, 0.19, 0.067), (0.087 * k, 0.004, 0.135, 0.069)], jeans, f'legLow{s}', 60, steps=2, round_ends=False).bend(lambda x, y, z, k=k: (x, y, z - 0.03 * (0.5 + 0.5 * math.cos(6 * math.atan2(y, x - 0.087 * k))) * (1 - fade(z, 0.135, 0.17)))))
    knee = lambda k: lambda x, z: -0.066 * max(0.2, 1 - ((x - 0.082 * k) / 0.07) ** 2) ** 0.5
    for k, s, z in ((1, 'L', 0.215), (-1, 'R', 0.255)):
        legs += [decal([(0.082 * k - 0.03, z - 0.025), (0.082 * k + 0.028, z - 0.03), (0.082 * k + 0.032, z + 0.026), (0.082 * k - 0.026, z + 0.03)], knee(k), '#86a06a', _leg_bone(s), 0.006, 4)]
        legs += [line([(0.082 * k + a, z + b, 0.002), (0.082 * k + a + c, z + b + d, 0.002)], knee(k), '#3e5163', _leg_bone(s), 0.009, steps=1, seg=6) for a, b, c, d in ((-0.036, 0, 0.014, 0.0), (0.024, 0, 0.014, 0.0), (0, 0.022, 0, 0.014), (0, -0.036, 0, 0.014))]
    feet = []
    for k, s in people.SIDES:
        feet.append(blob((0.088 * k, -0.03, 0.035), (0.048, 0.09, 0.036), skin_, f'foot{s}', 2.4, 24, 12))
        feet += [blob((0.088 * k + d, -0.113 + abs(d - 0.02 * -k) * 0.35, 0.022), (0.0135, 0.02, 0.018), skin_, f'foot{s}', seg=10, rows=8, outline=0.8) for d in (-0.034, -0.012, 0.012, 0.034)]
    arms = bare_arms(skin_) + [blob((0.265 * k, -0.034, 0.5), (0.014, 0.008, 0.01), inner, f'armLow{s}', seg=12, rows=6, outline=0) for k, s in people.SIDES]
    return {'Head': head(skin_, inner), 'Face': face, 'Hair': hair, 'Shirt': top, 'Arms': arms, 'Hands': hands(skin_), 'Trousers': legs, 'Feet': feet}


def shuffle(t):
    """Drags its feet, arms stretched out."""
    out = people.walk(t)
    for b in ('legUpL', 'legUpR', 'legLowL', 'legLowR'):
        out[b] = {'turn': tuple(0.6 * v for v in out[b]['turn'])}
    out['hips']['turn'] = (0.06, 0.12 * math.sin(TAU * t), -0.06 * math.sin(TAU * t))
    out['head'] = {'turn': (0.05, 0.14 * math.sin(TAU * t + 0.6), 0)}
    return out


SLEEPY = dict(right=(0.12, -0.93, -0.1), left=(-0.12, -0.93, 0.0))
ZOMBIE_CLIPS = [('idle', 90, holding(people.idle, **SLEEPY)), ('walk', 36, holding(shuffle, **SLEEPY)), ('attack', 30, attack), ('hurt', 24, hurt)]


COLORS = {'': ('#ff7b7b', '#ffc9c4', '#d9534f'), '-blue': ('#6fc3f2', '#c9ebfb', '#4499cc'), '-green': ('#8fdc6b', '#d3f5bd', '#67b445'), '-yellow': ('#f9d45c', '#fff1b8', '#dba92f'), '-purple': ('#d59bf0', '#f0d6fb', '#ab6bcb')}

MODELS = {
    'dog': monster('dog', 'Cheeky dog', dog, 0.92),
    'cat': monster('cat', 'Fish thief cat', cat, 0.86),
    'thief': visitor('thief', 'Masked thief', thief_, Build(size=1.04, **KID_SIZE), THIEF_CLIPS),
    'dizzy': visitor('dizzy', 'Dizzy man', dizzy_, Build(size=1.08, **KID_SIZE), DIZZY_CLIPS),
    'thug': visitor('thug', 'Tough guy', thug_, Build(wide=1.42, deep=1.36, hip=0.33, neck=0.72, arm=1.08, arm_thick=1.32, leg_thick=1.25, hand=1.2, foot=1.15, head=1.2, face=(1.1, 1.05, 0.98), size=1.28), THUG_CLIPS),
    'alien': monster('alien', 'Little alien', alien, 1.02, gloss=0.35),
    'zombie': visitor('zombie', 'Sleepy zombie', zombie_, Build(size=1.05, **{**KID_SIZE, 'wide': 1.02, 'arm': 1.1}), ZOMBIE_CLIPS),
    'jelly': monster('jelly', 'Little jelly', jelly, 0.62, 0.8, gloss=1),
    'slime': monster('slime', 'Slime king', slime, 1.75, 0.95, gloss=1),
    'trash': monster('trash', 'Trash can monster', trash, 1.75, gloss=0.35),
    'pumpkin': monster('pumpkin', 'Rolling pumpkin', pumpkin, 1.75, gloss=0.4),
    'ufo': monster('ufo', 'Flying saucer', ufo, 1.95, glass=True, gloss=0.8),
    'robot': monster('robot', 'Cat robot', robot, 1.95, glass=True, gloss=0.7),
    **{f'balloon{n}': monster(f'balloon{n}', f'Balloon{n.replace("-", ", ")}', balloon(*c), 1.0, gloss=1.0) for n, c in COLORS.items()},
}
