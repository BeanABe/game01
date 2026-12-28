# Author: Vu Le Minh
"""Visitors of the snowy place: frost slimes, imp, fox, penguin, spirit and polar bear, and the bosses
frost king, snowman, yeti, ice golem and snow blower robot."""
import people
from carpentry import block
from creatures import *  # noqa: F403
from kit import box, can, crystal, hoop, prism
from monsters import FACE_AT, FACE_R, SLIME_BONES, dome_body, fingers, four_legged, sack

SNOW, SNOW_BLUE, FROST = '#f6fafe', '#dcebf6', '#c3daeb'
NAVY, CARROT, SCARF = '#34435f', '#f49a3a', '#d8473f'
INK = '#2c3f57'  # softer than black on white fur


def shards(spots, bone, tones=('#c6eefc', '#a9e0f7', '#e0f7fe')):
    """Ice crystals: (foot, tip, thickness)."""
    return [p for i, (a, b, r) in enumerate(spots) for p in lined(crystal(a, b, r, tones[i % len(tones)], bone, 6))]


# ---- frost slimes -------------------------------------------------------------------------------------

def frost_face(front, r=0.09):
    face = ball_eyes((0, 0, 0.46), (0.45, 0.415, 0.3), 21, 0, r, iris=0.3, look=((0.42, 0.18), (0.25, 0.05)))
    n = 25
    wave = [(-0.15 + 0.3 * i / (n - 1), 0.3 + 0.016 * math.sin(i / (n - 1) * 5 * math.pi) + 0.03 * abs(2 * i / (n - 1) - 1) ** 2, 0.0085) for i in range(n)]
    face.append(line(wave, front, INK, 'hips', 0.004, steps=1))
    for x in (-0.085, 0.095):
        face += [fang(x, 0.314, 0.028, 0.06, front, 'hips', 0.007, INK), fang(x, 0.312, 0.021, 0.045, front, 'hips', 0.011)]
    return face


def frostling():
    body, front, at = dome_body('#8dd4f3', '#6cbfe8', '#c5edfc')
    ice = shards([((-0.12, 0, 0.72), (-0.17, -0.02, 1.08), 0.085), ((-0.24, -0.02, 0.62), (-0.36, -0.04, 0.86), 0.055), ((0.04, 0.02, 0.76), (0.07, 0.02, 0.96), 0.045), ((-0.08, 0.13, 0.7), (-0.1, 0.22, 0.9), 0.05)], 'head')
    return {'Body': body, 'Face': frost_face(front), 'Ice': ice}, SLIME_BONES, BLOB, None


def frostking():
    body, front, at = dome_body('#6fc3ee', '#4ea6dc', '#b5e4fa')
    spots = [((0, 0, 0.74), (0, 0, 1.16), 0.085)]
    for i in range(7):
        a = TAU * i / 7 - math.pi / 2
        c, s, h = math.cos(a), math.sin(a), 0.98 if i % 2 else 1.06
        spots.append(((0.17 * c, 0.17 * s, 0.72), (0.27 * c, 0.27 * s, h), 0.055 if i % 2 else 0.066))
    for a, z in ((-75, 0.5), (75, 0.52), (125, 0.42), (-130, 0.46)):  # and some on its back
        p = at(a, z, -0.03)
        d = Vector((p.x, p.y, 0)).normalized()
        spots.append((tuple(p), tuple(p + d * 0.14 + Vector((0, 0, 0.13))), 0.05))
    band = [hoop((0, 0, 0.765), 0.222, 0.024, '#f7cf55', 'head', seg=32)] + [dab((0.244 * math.sin(TAU * i / 7 + 0.45), -0.244 * math.cos(TAU * i / 7 + 0.45), 0.765), (math.sin(TAU * i / 7 + 0.45), -math.cos(TAU * i / 7 + 0.45), 0), (0.019, 0.019, 0.01), '#ee5a50', 'head', outline=0.6, seg=12, rows=6) for i in range(7)]
    brows = [line([(0.055 * k, 0.575, 0.012), (0.14 * k, 0.612, 0.015), (0.245 * k, 0.632, 0.01)], front, INK, 'hips', 0.012, outline=0.3) for k in (1, -1)]
    return {'Body': body, 'Face': frost_face(front, 0.084) + brows, 'Ice': shards(spots, 'head'), 'Band': band}, SLIME_BONES, BLOB + BLOB_JUMP, None


# ---- snow imp -------------------------------------------------------------------------------------------

def imp():
    rig = Rig(hip=0.17, leg_x=0.13, ankle=0.06, shoulder=(0.27, 0.52), arm=0.33, neck=0.3, top=0.85, eyes=(-0.28, 0.575))
    c, r = (0, 0, 0.5), (0.35, 0.3, 0.335)
    f = skin(c, r)
    body = [blob(c, r, SNOW, 'spine', 2.0, 36, 22)]
    away = lambda a: abs(a) < 48
    body += tufts(c, r, ring_of(38, 14, 8, 0.9, lambda a: abs(a) < 30) + ring_of(12, 16, 0, 1.0, away) + ring_of(-14, 16, 11, 1.0, away) + ring_of(-38, 14, 0, 1.0), SNOW, 'spine', 0.1, 0.042)
    body += [tube([(x, -0.02, 0.81, 0.04), (x + d * 0.5, -0.04, 0.86, 0.032), (x + d, -0.05, 0.87 + h, 0.003)], SNOW, 'spine', 10, 0.7, steps=3) for x, d, h in ((-0.06, -0.08, 0.02), (0.0, -0.02, 0.06), (0.06, 0.07, 0.025))]
    body += [arc(c, r, [(a - 9, e + 3, 0.004), (a, e - 4, 0.007), (a + 9, e + 4, 0.004)], '#b5cbdd', 'spine') for a, e in ((-22, -36), (12, -42), (32, -27), (-40, -20))]
    horns = shards([((0.19 * k, 0, 0.74), (0.31 * k, -0.01, 1.03), 0.075) for k in (1, -1)], 'spine', ('#9adcf6', '#9adcf6'))
    face = eyes(f, 0.12, 0.575, 0.056, 0.058, '#2f6288', (0.046, 0.05), lid=(0.024, 0.5), look=(0.004, -0.004), rim_color=INK, pupil=(0.026, 0.03))
    face += frown(f, 0.05, 0.6, 0.19, 0.665, 0.011, INK, 'spine')
    face += [patch((0.205 * k, 0.5), oval(0.04, 0.022), f, '#b9dcf0', 'spine', 0.004) for k in (1, -1)]
    face.append(line([(-0.125, 0.487, 0.006), (-0.07, 0.462, 0.009), (0, 0.454, 0.0095), (0.07, 0.462, 0.009), (0.125, 0.487, 0.006)], f, INK, 'spine', 0.004))
    for x in (-0.075, 0.075):
        face += [fang(x, 0.464, 0.027, 0.056, f, 'spine', 0.007, INK), fang(x, 0.464, 0.018, 0.04, f, 'spine', 0.011)]
    arms = rig.arms(SNOW, ((-0.2, 0.05), (0.2, 0.075), (0.6, 0.08), (0.95, 0.07)))
    for k, s in SIDES:
        for t, o in ((0.25, 0.05), (0.5, 0.06), (0.72, 0.06)):
            x, y, z = rig.along(k, t)
            arms.append(tube([(x + 0.03 * k, y, z + 0.03, 0.04), (x + (0.03 + o) * k, y, z + 0.02, 0.032), (x + (0.06 + o) * k, y, z - 0.04, 0.003)], SNOW, rig.arm_bone(k, s), 8, 0.7, side=(0, 1, 0), steps=3))
        x, y, z = rig.along(k, 1.02)
        arms += [tube([(x + d * k, y - 0.03, z + d, 0.024), (x + (d + 0.02) * k, y - 0.045, z + d - 0.035, 0.02)], SNOW, f'hand{s}', 8, steps=1) for d in (-0.035, 0.0, 0.035)]
    legs = rig.leg_tubes(SNOW, 0.24, 0.08, 0.1, 0.085)
    for k, s in SIDES:
        legs.append(blob((0.13 * k, -0.03, 0.05), (0.09, 0.115, 0.052), SNOW, f'foot{s}', 2.3, 22, 12))
        legs += [tube([(0.13 * k + d, -0.13, 0.06, 0.0045), (0.13 * k + d, -0.143, 0.03, 0.0045)], INK, f'foot{s}', 6, steps=1, outline=0) for d in (-0.028, 0.028)]
    return {'Body': body, 'Face': face, 'Horns': horns, 'Arms': arms, 'Legs': legs}, rig.bones(), WADDLE, rig.hip


# ---- arctic fox -----------------------------------------------------------------------------------------

def fox():
    fur, shade, deep = '#e9f1f8', '#c7d7e6', '#a3bad0'
    up = 0.07
    out = four_legged(fur, deep, '#f8fbfe', 0.84, up)
    c = (0, -0.09, 0.44)
    out['Body'] += tufts(c, (0.12, 0.085, 0.11), [(0, -25, 1.1), (-35, -10), (35, -10), (-60, 15), (60, 15), (0, 15)], '#f8fbfe', 'body', 0.085, 0.035)
    f = skin(FACE_AT, FACE_R)
    h = [blob(FACE_AT, FACE_R, fur, 'head', 2.0, 32, 20)]
    h.append(tube([(0, -0.24, 0.585, 0.1), (0, -0.35, 0.567, 0.066), (0, -0.44, 0.565, 0.034)], '#f8fbfe', 'head', 20, 0.85, outline=0.5))
    h += [blob((0, -0.47, 0.583), (0.03, 0.024, 0.022), INK, 'head', 2.2, 16, 10, 0.5), blob((-0.008, -0.49, 0.592), (0.008, 0.005, 0.005), WHITE, 'head', seg=8, rows=6, outline=0)]
    h += [tube([(0.004 * k, -0.462, 0.548, 0.004), (0.036 * k, -0.415, 0.536, 0.0055), (0.066 * k, -0.35, 0.542, 0.0055), (0.09 * k, -0.31, 0.566, 0.003)], INK, 'head', 6, outline=0) for k in (1, -1)]
    h.append(tube([(-0.052, -0.392, 0.54, 0.0085), (-0.053, -0.396, 0.512, 0.001)], WHITE, 'head', 8, steps=1, outline=0.5))
    for k in (1, -1):
        h.append(tube([(0.115 * k, -0.12, 0.75, 0.095), (0.15 * k, -0.12, 0.88, 0.062), (0.175 * k, -0.125, 1.0, 0.004)], fur, 'head', 18, 0.42, steps=3))
        h.append(tube([(0.125 * k, -0.162, 0.785, 0.058), (0.152 * k, -0.152, 0.88, 0.033), (0.168 * k, -0.148, 0.955, 0.003)], deep, 'head', 14, 0.3, steps=3, outline=0))
        h += [tube([(0.18 * k, -0.17, z, 0.05), (0.25 * k, -0.165, z - 0.03, 0.036), (0.31 * k, -0.15, z - 0.05, 0.003)], fur, 'head', 10, 0.6, side=(0, 1, 0), steps=3) for z in (0.6, 0.55)]
        h.append(dab_on(FACE_AT, FACE_R, 17 * k, 34, (0.018, 0.022, 0.006), WHITE, 'head'))
    h += eyes(f, 0.1, 0.665, 0.044, 0.038, INK, (0.011, 0.03), lid=(0.01, 0.45), look=(0.004, -0.002), white='#ffd34a', rim_color=INK)
    h += frown(f, 0.042, 0.672, 0.155, 0.722, 0.008, INK)
    out['Head'] = fit(h, 1.0, (0, 0, up))
    out['Legs'] = [p for p in out['Legs']]
    way = [(0, 0.37, 0.45, 0.04), (0, 0.47, 0.47, 0.06), (0, 0.58, 0.55, 0.092), (0.01, 0.62, 0.7, 0.1), (0.03, 0.58, 0.85, 0.07), (0.05, 0.52, 0.96, 0.004)]
    sway = lambda x, y, z: {'tail1': 1 - fade(z, 0.54, 0.66), 'tail2': fade(z, 0.54, 0.66)}
    out['Tail'] = [tube(way, lambda x, y, z: WHITE if z > 0.74 else shade if z < 0.0 else fur, sway, 18, steps=7)]
    out['Tail'] += [tube([(0.02 + 0.09 * math.sin(a), 0.61 - 0.09 * math.cos(a), 0.71, 0.028), (0.02 + 0.105 * math.sin(a), 0.61 - 0.105 * math.cos(a), 0.75, 0.024), (0.025 + 0.1 * math.sin(a), 0.6 - 0.1 * math.cos(a), 0.8, 0.003)], fur, 'tail2', 8, 0.5, side=(math.cos(a), math.sin(a), 0), steps=3, outline=0.3) for a in (TAU * i / 7 for i in range(7))]
    return out, four_bones(0.28 + up, (0, -0.05, 0.46 + up), (-0.33, 0.66 + up), ((0, 0.4, 0.46), (0, 0.6, 0.6), (0.03, 0.55, 0.95))), FOUR, None


# ---- penguin ---------------------------------------------------------------------------------------------

def knitted(size, at, color, band, puff, tilt=(0, 0, 0), stripes=None, drop=0.0):
    """The knitted hat of the kids for a head of another size; `at` is the middle of its edge."""
    hat = people.bobble_hat(color, band)
    for p in hat[1:]:
        p.colors = [puff] * len(p.colors)
    if stripes:
        zs = [hat[0].verts[list(f)].mean(0)[2] for f in hat[0].faces]
        hat[0].colors = [stripes[int((z - 1.02) / 0.034) % 2] if z > 1.026 else c for z, c in zip(zs, hat[0].colors)]
    if drop:  # the tip falls to one side
        for p in hat:
            p.bend(lambda x, y, z: (x + drop * fade(z, 1.03, 1.2) ** 1.3, y, z - 0.45 * abs(drop) * fade(z, 1.08, 1.2)))
    about = (0, 0.004, 0.97)
    return fit(hat, size, (at[0], at[1], at[2] - 0.97), about, 'head', tilt)


def penguin():
    rig = Rig(hip=0.12, leg_x=0.095, ankle=0.05, shoulder=(0.205, 0.55), arm=0.36, neck=0.52, top=1.0, eyes=(-0.2, 0.745))
    rows = [(0.07, 0.12, 0.1), (0.09, 0.19, 0.165), (0.16, 0.25, 0.22), (0.28, 0.275, 0.24), (0.42, 0.262, 0.228), (0.54, 0.235, 0.205), (0.64, 0.223, 0.198), (0.76, 0.218, 0.195), (0.86, 0.185, 0.165), (0.93, 0.115, 0.1), (0.955, 0.04, 0.04)]
    trunk = lambda x, y, z: {'spine': 1 - fade(z, 0.5, 0.62), 'head': fade(z, 0.5, 0.62)}

    def front(x, z):
        for (z0, a0, b0), (z1, a1, b1) in zip(rows, rows[1:]):
            if z <= z1:
                t = max(0, (z - z0) / (z1 - z0))
                a, b = a0 + (a1 - a0) * t, b0 + (b1 - b0) * t
                break
        return -b * math.sqrt(max(0.03, 1 - (x / a) ** 2))
    body = [loft([(z, 0, 0, a, b) for z, a, b in rows], NAVY, trunk, 2.0, 40)]
    white = '#fdf8ee'
    n = 25
    top = [(-0.19 * math.cos(math.pi * i / (n - 1)), 0.4 + 0.22 * math.sin(math.pi * i / (n - 1)) ** 0.8) for i in range(n)]
    low = [(-0.19 * math.cos(math.pi * i / (n - 1)), 0.4 - 0.25 * math.sin(math.pi * i / (n - 1)) ** 0.7) for i in range(n)]
    belly = [strip(top, low, front, white, trunk, 0.01, 10)]
    belly += [patch((0.08 * k, 0.74), oval(0.088, 0.098), front, white, 'head', 0.005 + 0.0008 * (k > 0), 6, 36) for k in (1, -1)] + [patch((0, 0.655), oval(0.13, 0.062), front, white, 'head', 0.0065, 6, 32)]
    face = eyes(front, 0.082, 0.75, 0.043, 0.04, '#3f4d63', (0.021, 0.025), lid=(0.006, 0.42), look=(0.007, -0.004), pupil=(0.012, 0.015), lift=0.009)
    face += frown(front, 0.036, 0.752, 0.14, 0.795, 0.008, DARK, 'head', 0.012)
    beak = [blob((0, -0.225, 0.69), (0.056, 0.07, 0.022), CARROT, 'head', 2.0, 20, 10), blob((0, -0.215, 0.672), (0.046, 0.05, 0.016), '#d9772a', 'head', 2.0, 18, 8, 0.6)]
    for p in beak:
        p.turn(0.12, about=(0, -0.2, 0.69))
    wings = []
    for k, s in SIDES:
        a = [rig.along(k, t) for t in (-0.12, 0.25, 0.6, 0.9, 1.12)]
        wings.append(tube([(*p, r) for p, r in zip(a, (0.05, 0.075, 0.078, 0.055, 0.01))], NAVY, rig.arm_bone(k, s), 18, 0.42, side=(0, 1, 0)))
    feet = [can(0.095 * k, 0, 0.03, 0.13, 0.032, 0.036, CARROT, f'legLow{s}', seg=14) for k, s in SIDES]
    for k, s in SIDES:
        feet += [tube([(0.095 * k, 0.03, 0.035, 0.034), (0.095 * k + d * 0.6, -0.07, 0.03, 0.034), (0.095 * k + d, -0.14, 0.024, 0.024)], CARROT, f'foot{s}', 12, 0.6, side=(1, 0, 0), steps=3) for d in (-0.055, 0.0, 0.055)]
    tail = [tube([(0, 0.2, 0.18, 0.06), (0, 0.27, 0.14, 0.04), (0, 0.33, 0.13, 0.008)], NAVY, 'spine', 12, 0.5)]
    bag = sack((-0.2, 0.2, 0.42), 1.12) + [tube([(-0.17, 0.14, 0.64, 0.032), (-0.2, 0.04, 0.655, 0.03), (-0.18, -0.09, 0.625, 0.028), (-0.16, -0.19, 0.545, 0.03), (-0.155, -0.225, 0.48, 0.044)], '#c4a472', 'spine', 14, 0.7)]
    hat = knitted(1.12, (0, 0.012, 0.855), '#d8473f', '#f6f0e6', '#fdfaf4', (-0.12, 0.1, 0))
    clips = WADDLE[:]
    return {'Body': body, 'Belly': belly, 'Face': face + beak, 'Wings': wings, 'Feet': feet + tail, 'Sack': bag, 'Hat': hat}, rig.bones(), clips, 0.24


# ---- spirit ------------------------------------------------------------------------------------------------

def spirit():
    main, light, blush = '#b6efee', '#dcfafa', '#8fd9e6'
    tail = {'tail1': ('hips', (0, 0.01, 0.33), (0.02, 0.02, 0.22)), 'tail2': ('tail1', (0.02, 0.02, 0.22), (0.09, 0.03, 0.12)), 'tail3': ('tail2', (0.09, 0.03, 0.12), (0.2, 0.03, 0.08))}
    rig = Rig(hip=0.36, shoulder=(0.13, 0.53), arm=0.33, neck=0.55, top=0.98, eyes=(-0.2, 0.785), legs=False, **tail)
    c, r = (0, 0, 0.77), (0.235, 0.21, 0.23)
    f = skin(c, r)

    def bone(x, y, z):
        a, b, d = 1 - fade(z, 0.3, 0.42), 1 - fade(z, 0.17, 0.26), fade(x, 0.07, 0.13) * (z < 0.2)
        return {'spine': 1 - a, 'tail1': a * (1 - b), 'tail2': a * b * (1 - d), 'tail3': a * b * d}
    body = [blob(c, r, main, 'head', 2.0, 34, 22), tube([(0, 0, 0.62, 0.13), (0, 0, 0.5, 0.175), (0, 0.01, 0.37, 0.165), (0.015, 0.02, 0.25, 0.125), (0.07, 0.03, 0.14, 0.085), (0.15, 0.03, 0.09, 0.05), (0.21, 0.028, 0.108, 0.03), (0.25, 0.025, 0.148, 0.016), (0.262, 0.02, 0.19, 0.004)], main, bone, 28, 1.08, (0, 1, 0), steps=6)]
    body += [arc(c, r, [(-58, 0, 0.004), (-56, 14, 0.016), (-50, 26, 0.004)], WHITE, 'head', sink=0.85), dab((-0.09, -0.135, 0.4), (-0.5, -1, 0), (0.02, 0.032, 0.006), light, 'spine')]
    face = [patch((-0.095, 0.79), oval(0.043, 0.062), f, '#2c5a72', 'eyes', 0.004, 5, 30), patch((-0.082, 0.815), oval(0.015, 0.019), f, WHITE, 'eyes', 0.008, 2, 14), patch((-0.1, 0.762), oval(0.012, 0.012), f, '#7cc3d6', 'eyes', 0.008, 2, 12)]
    face += [line([(0.055, 0.775, 0.006), (0.1, 0.8, 0.0105), (0.145, 0.778, 0.006)], f, '#2c5a72', lift=0.004), line([(0.07, 0.85, 0.005), (0.11, 0.846, 0.007), (0.14, 0.862, 0.004)], f, '#2c5a72', lift=0.004), line([(-0.13, 0.87, 0.004), (-0.09, 0.882, 0.007), (-0.055, 0.873, 0.004)], f, '#2c5a72', lift=0.004)]
    face += [patch((x, 0.715), oval(0.034, 0.019), f, blush, 'head', 0.003) for x in (-0.145, 0.145)]
    face += [strip(curve(-0.055, 0.055, lambda u: 0.708 + 0.006 * u * u), curve(-0.055, 0.055, lambda u: 0.708 - 0.062 * (1 - abs(u) ** 2.6) ** 0.7), f, '#2c4a63', 'head', 0.004), strip(curve(-0.028, 0.028, lambda u: 0.668 + 0.012 * (1 - u * u)), curve(-0.028, 0.028, lambda u: 0.668 - 0.015 * (1 - u * u)), f, '#f0808a', 'head', 0.008)]
    arms = rig.arms(main, ((-0.15, 0.05), (0.3, 0.05), (0.7, 0.043), (1.0, 0.038)))
    for k, s in SIDES:
        arms += fingers(k, s, rig, main, 0.019, 0.045, 4)
    hat = knitted(1.28, (0.0, 0.0, 0.885), '#d9524a', '#f2b544', '#f2b544', (-0.05, 0.16, 0), ('#d9524a', '#f2b544'), 0.09)
    wide = lambda move: raised(move, 1.0, 0.45)
    clips = [('idle', 90, wide(hover(0.1, 0.05, 0, 0.18))), ('walk', 45, wide(hover(0.12, 0.05, 0.25, 0.25))), ('attack', 30, swoop(0.1)), ('hurt', 24, reel(0.1))]
    return {'Body': body, 'Face': face, 'Arms': arms, 'Hat': hat}, rig.bones(), clips, None


# ---- polar bear and yeti --------------------------------------------------------------------------------------

def paws(rig, color, size, toe, claws=INK):
    """Feet with toes."""
    out = []
    for k, s in SIDES:
        x = rig.leg_x * k
        out.append(blob((x, -0.035, 0.05), (size, size * 1.3, 0.055), color, f'foot{s}', 2.3, 24, 12))
        out += [tube([(x + d, -0.035 - size * 1.25, 0.062, 0.0045), (x + d, -0.035 - size * 1.36, 0.03, 0.0045)], claws, f'foot{s}', 6, steps=1, outline=0) for d in (-toe, toe)]
    return out


def bear():
    fur, muzzle = '#fbf6ec', '#ead5bb'
    rig = Rig(hip=0.23, leg_x=0.12, ankle=0.06, shoulder=(0.18, 0.585), arm=0.38, neck=0.66, top=1.08, eyes=(-0.2, 0.885), scarf=('spine', (-0.1, 0.13, 0.67), (-0.24, 0.24, 0.6)))
    bc, br = (0, 0, 0.42), (0.26, 0.22, 0.275)
    body = [blob(bc, br, fur, 'spine', 2.15, 34, 20), blob((0, 0.2, 0.28), (0.06, 0.055, 0.055), fur, 'spine', seg=16, rows=10)]
    body += [arc(bc, br, [(a - 5, e + 6, 0.003), (a, e, 0.006), (a + 5, e + 7, 0.003)], '#d8c8b4', 'spine') for a, e in ((12, 22), (-28, -12))]
    c, r = (0, -0.02, 0.86), (0.235, 0.205, 0.2)
    f = skin(c, r, 2.15)
    h = [blob(c, r, fur, 'head', 2.15, 34, 20)]
    for k in (1, -1):
        h += [blob((0.17 * k, 0.01, 1.03), (0.07, 0.04, 0.07), fur, 'head', seg=20, rows=12), dab((0.172 * k, -0.027, 1.03), (0, -1, 0.1), (0.042, 0.042, 0.01), '#e9cdb6', 'head', seg=16, rows=8)]
    h += tufts(c, r, [(-88, -18), (88, -18), (-80, -34), (80, -34), (-100, 0, 0.8), (100, 0, 0.8)], fur, 'head', 0.08, 0.034)
    h += [tube([(x, -0.03, 1.045, 0.03), (x + d * 0.5, -0.045, 1.08, 0.024), (x + d, -0.055, 1.075 + g, 0.003)], fur, 'head', 10, 0.7, steps=3) for x, d, g in ((-0.045, -0.06, 0.025), (0.0, 0.0, 0.05), (0.045, 0.06, 0.025))]
    mc, mr = (0, -0.2, 0.805), (0.105, 0.055, 0.085)
    m = skin(mc, mr)
    h += [blob(mc, mr, muzzle, 'head', 2.0, 26, 16, 0.25), blob((0, -0.262, 0.85), (0.046, 0.026, 0.03), '#3f302b', 'head', 2.2, 18, 10, 0.6), blob((-0.012, -0.284, 0.862), (0.012, 0.006, 0.006), '#c9bcb4', 'head', seg=8, rows=6, outline=0)]
    h += [line([(0, 0.825, 0.0045), (0, 0.795, 0.005)], m), line([(-0.045, 0.768, 0.0045), (-0.02, 0.788, 0.006), (0.02, 0.788, 0.006), (0.045, 0.768, 0.0045)], m)]
    h += eyes(f, 0.108, 0.9, 0.04, 0.036, '#5b3a26', (0.019, 0.021), lid=(0.005, 0.32), look=(0.005, -0.006))
    h += frown(f, 0.05, 0.9, 0.165, 0.938, 0.0095)
    arms = rig.arms(fur, ((-0.12, 0.07), (0.25, 0.082), (0.6, 0.078), (0.92, 0.07)))
    for k, s in SIDES:
        arms += fist(rig, k, s, 0.078, fur)
    legs = rig.leg_tubes(fur, 0.3, 0.07, 0.115, 0.09, 18) + paws(rig, fur, 0.095, 0.03, '#8a7466')
    scarf = [hoop((0, -0.005, 0.665), (0.175, 0.155), 0.052, SCARF, 'spine', flat=0.8, seg=36), hoop((0, -0.01, 0.632), (0.19, 0.168), 0.03, '#b93a36', 'spine', flat=0.8, seg=36)]
    scarf.append(tube([(-0.1, 0.13, 0.67, 0.045), (-0.17, 0.19, 0.69, 0.058), (-0.26, 0.23, 0.66, 0.06), (-0.33, 0.25, 0.7, 0.056)], SCARF, 'scarf', 16, 0.35, side=(0, 0, 1), round_ends=False))
    scarf += [tube([(-0.32, 0.247, 0.7 + d, 0.011), (-0.375, 0.262, 0.715 + d * 1.15, 0.009)], '#b93a36', 'scarf', 8, steps=1, outline=0.6) for d in (-0.042, -0.014, 0.014, 0.042)]

    def windy(base, much):
        def pose(t):
            out = base(t)
            out['scarf'] = {'turn': (0.1 * math.sin(TAU * t), much * math.sin(TAU * t + 1), 0.12 * math.sin(TAU * t))}
            return out
        return pose
    clips = [('idle', 90, windy(people.idle, 0.1)), ('walk', 28, windy(people.walk, 0.3)), ('attack', 30, windy(attack, 0.2)), ('hurt', 24, windy(hurt, 0.3))]
    return {'Body': body, 'Head': h, 'Arms': arms, 'Legs': legs, 'Scarf': scarf}, rig.bones(), clips, rig.hip


def yeti():
    fur, blue, deep = SNOW, '#86b2d3', '#6394b9'
    rig = Rig(hip=0.24, leg_x=0.14, ankle=0.06, shoulder=(0.2, 0.55), arm=0.42, neck=0.6, top=1.08, eyes=(-0.27, 0.845))
    bc, br = (0, 0, 0.41), (0.27, 0.225, 0.25)
    body = [blob(bc, br, fur, 'spine', 2.1, 34, 20)] + tufts(bc, br, ring_of(20, 13, 0, 1.0) + ring_of(-6, 14, 13, 1.05) + ring_of(-32, 13, 0, 1.1), fur, 'spine', 0.1, 0.042)
    c, r = (0, 0.02, 0.82), (0.285, 0.23, 0.255)
    fc, fr = (0, -0.1, 0.8), (0.205, 0.155, 0.18)
    f = skin(fc, fr)
    h = [blob(c, r, fur, 'head', 2.0, 34, 20), blob(fc, fr, blue, 'head', 2.1, 32, 20, 0.4)]
    for i in range(18):  # the mane around the face
        a = TAU * i / 18
        x, z = math.cos(a), math.sin(a)
        n = 1 + 0.16 * math.sin(i * 2.3)
        h.append(tube([(0.2 * x, -0.11, 0.805 + 0.18 * z, 0.045), (0.245 * x, -0.15, 0.8 + 0.215 * z, 0.036), ((0.29 + 0.03 * n) * x, -0.13, 0.79 + (0.255 + 0.03 * n) * z, 0.003)], fur, 'head', 9, 0.6, side=(-z, 0, x), steps=3, outline=0.8))
    h += tufts(c, r, ring_of(25, 10, 180, 1.1, lambda a: abs(a) < 65) + ring_of(-5, 10, 162, 1.1, lambda a: abs(a) < 65) + ring_of(-32, 9, 180, 1.1, lambda a: abs(a) < 65), fur, 'head', 0.11, 0.045)
    h += [tube([(x, 0.0, 1.04, 0.045), (x + d * 0.5, -0.02, 1.09, 0.036), (x + d, -0.03, 1.09 + g, 0.003)], fur, 'head', 10, 0.7, steps=3) for x, d, g in ((-0.08, -0.08, 0.03), (-0.025, -0.03, 0.07), (0.035, 0.04, 0.06), (0.085, 0.09, 0.02))]
    for k in (1, -1):
        h.append(tube([(0.2 * k, 0.0, 0.97, 0.06), (0.27 * k, -0.01, 1.03, 0.05), (0.295 * k, -0.015, 1.11, 0.033), (0.26 * k, -0.02, 1.19, 0.004)], '#d9c4a5', 'head', 16, steps=5))
        for (x, z, w) in ((0.245, 1.005, 0.057), (0.282, 1.055, 0.046), (0.293, 1.11, 0.034)):
            h.append(tube([(x * k - 0.004 * k, -0.01, z - 0.005, w), (x * k + 0.004 * k, -0.011, z + 0.005, w)], '#b89c78', 'head', 14, steps=1, round_ends=False, outline=0))
    face = eyes(f, 0.077, 0.852, 0.035, 0.033, '#3a2420', (0.017, 0.02), lid=(0.012, 0.45), look=(0.006, -0.003), rim_color=INK)
    face += [tube([(0.028 * k, f(0.028, 0.872) - 0.012, 0.872, 0.02), (0.085 * k, f(0.085, 0.905) - 0.014, 0.905, 0.026), (0.15 * k, f(0.14, 0.92) - 0.006, 0.93, 0.004)], WHITE, 'head', 10, 0.7, side=(0, 0, 1), outline=0.8) for k in (1, -1)]
    face += [blob((0, f(0, 0.818) - 0.004, 0.818), (0.04, 0.026, 0.022), deep, 'head', 2.2, 18, 10, 0.5)] + [patch((0.015 * k, 0.814), oval(0.007, 0.006), lambda x, z: f(0, 0.818) - 0.028, INK, 'head', 0.003, 2, 10) for k in (1, -1)]
    up = lambda w, z, a: curve(-w, w, lambda u: z + a * (1 - u * u))
    down = lambda w, z, a: curve(-w, w, lambda u: z - a * (1 - u ** 4) ** 0.6)
    face += [strip(up(0.132, 0.775, 0.012), down(0.132, 0.775, 0.113), f, INK, 'head', 0.004), strip(up(0.122, 0.768, 0.012), down(0.122, 0.768, 0.097), f, '#7c2f3a', 'head', 0.008), strip(curve(-0.07, 0.07, lambda u: 0.694 + 0.026 * (1 - u * u)), curve(-0.07, 0.07, lambda u: 0.694 - 0.016 * (1 - u * u)), f, '#ee7f86', 'head', 0.012)]
    face += [fang(x, z, 0.021, t, f, 'head', 0.014) for x, z, t in ((-0.085, 0.774, 0.052), (0.085, 0.774, 0.052), (-0.08, 0.687, -0.045), (0.08, 0.687, -0.045))]
    arms = rig.arms(fur, ((-0.15, 0.08), (0.25, 0.09), (0.55, 0.088), (0.78, 0.076)))
    for k, s in SIDES:
        for t in (0.3, 0.5, 0.7):
            p = Vector(rig.along(k, t))
            for q in (0.0, 2.1, 4.2):
                d = Vector((0.7 * math.cos(q) * k, math.sin(q), 0.7 * math.cos(q)))
                e = Vector((0.7 * k, 0, -0.7))
                arms.append(tube([(*(p + d * 0.055), 0.04), (*(p + d * 0.095 + e * 0.04), 0.03), (*(p + d * 0.105 + e * 0.1), 0.003)], fur, rig.arm_bone(k, s), 8, 0.7, steps=3))
        arms += fist(rig, k, s, 0.082, blue, 1.0)
    legs = rig.leg_tubes(fur, 0.3, 0.1, 0.12, 0.105, 18)
    for k, s in SIDES:
        x = rig.leg_x * k
        legs += [tube([(x + 0.075 * math.cos(q), 0.075 * math.sin(q), 0.15, 0.042), (x + 0.11 * math.cos(q), 0.11 * math.sin(q), 0.11, 0.032), (x + 0.12 * math.cos(q), 0.12 * math.sin(q), 0.06, 0.003)], fur, f'legLow{s}', 8, 0.7, steps=3) for q in (TAU * i / 7 for i in range(7))]
        legs.append(blob((x, -0.045, 0.045), (0.09, 0.12, 0.05), blue, f'foot{s}', 2.3, 24, 12))
        legs += [blob((x + d, -0.155 + abs(d) * 0.3, 0.036), (0.031, 0.038, 0.034), blue, f'foot{s}', seg=14, rows=10, outline=0.8) for d in (-0.056, 0.0, 0.056)]

    def roll(t):
        a, d = TAU * t, 0.32 / 0.67
        out = {'hips': {'turn': (a, 0, 0), 'move': (0, d * math.sin(a), d * (1 - math.cos(a)) + 0.05)}, 'head': {'turn': (0.35, 0, 0)}, 'spine': {'turn': (0.25, 0, 0)}}
        for s in 'LR':
            out[f'legUp{s}'], out[f'legLow{s}'] = {'turn': (-1.5, 0, 0)}, {'turn': (1.3, 0, 0)}
            out[f'armUp{s}'], out[f'armLow{s}'] = {'turn': (-0.9, 0.3 if s == 'L' else -0.3, 0)}, {'turn': (-1.0, 0, 0)}
        return out
    wild = lambda move, u=1.25: raised(move, u, 0.5)
    clips = [('idle', 90, people.idle), ('walk', 24, wild(people.walk)), ('attack', 30, attack), ('hurt', 24, hurt), ('jump', 36, jump), ('roll', 20, roll)]
    return {'Body': body, 'Head': h, 'Face': face, 'Arms': arms, 'Legs': legs}, rig.bones(), clips, rig.hip


# ---- snowman -----------------------------------------------------------------------------------------------------

def snowman():
    wood, coal = '#7b5a41', '#3a3a42'
    rig = Rig(hip=0.0, shoulder=(0.17, 0.64), arm=0.42, neck=0.76, top=1.1, eyes=(-0.17, 0.94), legs=False, bucket=('head', (0, 0, 1.03), (0, 0, 1.2)), scarf=('spine', (-0.06, -0.17, 0.74), (-0.07, -0.24, 0.5)))
    lump = lambda c, r, seed, bone: blob(c, r, SNOW, bone, 2.0, 38, 24).bend(lambda x, y, z: (x, y, max(z + 0.006 * math.sin(9 * x + seed) * math.cos(8 * y + seed), 0.0)))
    c3, r3 = (0, 0, 0.9), (0.195, 0.185, 0.185)
    f = skin(c3, r3)
    balls = [lump((0, 0, 0.25), (0.31, 0.29, 0.27), 0, 'hips'), lump((0, 0, 0.6), (0.225, 0.21, 0.2), 1, 'spine'), lump(c3, r3, 2, 'head')]
    balls += [blob((0.19 * k, -0.17, 0.03), (0.13, 0.1, 0.07), SNOW, 'hips', seg=20, rows=12).bend(lambda x, y, z: (x, y, max(z, 0.0))) for k in (1, -1)]
    for c, r, bone, spots in (((0, 0, 0.25), (0.31, 0.29, 0.27), 'hips', ((-35, 25), (40, -5), (110, 20), (-120, 10))), ((0, 0, 0.6), (0.225, 0.21, 0.2), 'spine', ((-40, -20), (150, 10)))):
        balls += [dab_on(c, r, a, e, (0.04, 0.026, 0.005), SNOW_BLUE, bone, -0.001) for a, e in spots]
    face = [patch((0.077 * k, 0.945), oval(0.026, 0.03), f, coal, 'eyes', 0.005, 4, 22) for k in (1, -1)] + [patch((0.077 * k + 0.008, 0.957), oval(0.008, 0.009), f, WHITE, 'eyes', 0.009, 2, 10) for k in (1, -1)]
    face += frown(f, 0.035, 0.965, 0.135, 1.005, 0.0105, coal, outline=0.2)
    face.append(line([(-0.06, 0.822, 0.0055), (-0.03, 0.84, 0.0075), (0.03, 0.84, 0.0075), (0.06, 0.822, 0.0055)], f, coal))
    face += [tube([(0, -0.16, 0.9, 0.042), (0.0, -0.27, 0.9, 0.032), (0.01, -0.38, 0.892, 0.018), (0.015, -0.44, 0.888, 0.004)], CARROT, 'head', 16, steps=3)]
    face += [tube([(-0.02 * k, y, 0.9 + z, 0.003), (0.012 * k, y - 0.002, 0.9 + z + 0.002, 0.003)], '#c9702a', 'head', 6, steps=1, outline=0) for k, y, z in ((1, -0.225, 0.034), (-1, -0.29, 0.027), (1, -0.34, 0.02))]
    buttons = [dab_on((0, 0, 0.6), (0.225, 0.21, 0.2), 6, 5, (0.024, 0.024, 0.016), coal, 'spine', outline=0.6), dab_on((0, 0, 0.6), (0.225, 0.21, 0.2), 7, -26, (0.024, 0.024, 0.016), coal, 'spine', outline=0.6), dab_on((0, 0, 0.25), (0.31, 0.29, 0.27), 5, 38, (0.025, 0.025, 0.016), coal, 'hips', outline=0.6), dab_on((0, 0, 0.25), (0.31, 0.29, 0.27), 5, 14, (0.025, 0.025, 0.016), coal, 'hips', outline=0.6)]
    steel, dark = '#a3a9b0', '#7c838b'
    pail = [can(0, 0, 0.0, 0.23, 0.185, 0.135, steel, 'bucket', seg=36), hoop((0, 0, 0.012), 0.188, 0.014, '#bcc2c8', 'bucket', seg=32), hoop((0, 0, 0.226), 0.13, 0.011, '#bcc2c8', 'bucket', seg=28)]
    k_ = lambda z: 0.185 - 0.05 * z / 0.23
    pail += [dab((k_(z) * math.sin(a), -k_(z) * math.cos(a), z), (math.sin(a), -math.cos(a), 0.2), (w, h, 0.004), '#a9764f', 'bucket', seg=12, rows=6) for a, z, w, h in ((-0.4, 0.05, 0.022, 0.03), (0.5, 0.16, 0.026, 0.02), (0.2, 0.04, 0.014, 0.018), (2.4, 0.1, 0.03, 0.03), (-2.0, 0.17, 0.02, 0.03))]
    pail += [tube([(0.19 * math.cos(a) * 1.0, -0.19 * math.sin(a) * 0.55 - 0.03 * math.sin(a), 0.02 - 0.1 * math.sin(a), 0.008) for a in (math.pi * i / 10 for i in range(11))], dark, 'bucket', 8, steps=2, outline=0.8)]
    pail = [p.turn(-0.1, -0.16).move(0.0, 0.015, 1.0) for p in pail]
    pail[-1].move(0, 0.03, 0.02)
    scarf = [hoop((0, 0, 0.75), (0.168, 0.158), 0.046, SCARF, 'spine', flat=0.85, seg=36), hoop((0, 0, 0.717), (0.188, 0.176), 0.026, '#b93a36', 'spine', flat=0.85, seg=36)]
    fall = lambda x0, z1, bone: [tube([(x0, -0.165, 0.755, 0.04), (x0 - 0.01, -0.225, 0.69, 0.046), (x0 - 0.015, -0.24, 0.6, 0.047), (x0 - 0.02, -0.25, z1, 0.047)], SCARF, bone, 16, 0.3, round_ends=False)] + [tube([(x0 - 0.02 + d, -0.25, z1 + 0.01, 0.009), (x0 - 0.02 + d * 1.1, -0.252, z1 - 0.045, 0.008)], '#b93a36', bone, 8, steps=1, outline=0.6) for d in (-0.034, -0.011, 0.011, 0.034)]
    scarf += fall(-0.075, 0.5, 'scarf') + [blob((-0.075, -0.18, 0.75), (0.045, 0.035, 0.045), SCARF, 'spine', 2.3, 18, 12)]
    arms = []
    for k, s in SIDES:
        P = lambda t, off=(0, 0, 0): rig.along(k, t, off)
        arms.append(tube([(*P(-0.12), 0.022), (*P(0.25, (0, 0, 0.012)), 0.019), (*P(0.5, (0, 0, -0.012)), 0.019), (*P(0.98), 0.015)], wood, rig.arm_bone(k, s), 10))
        tip = Vector(P(0.96))
        arms += [tube([(*tip, 0.014), (*(tip + Vector((0.055 * math.cos(q) * k, -0.02, 0.055 * math.sin(q)))), 0.012), (*(tip + Vector((0.105 * math.cos(q + 0.2) * k, -0.045, 0.105 * math.sin(q + 0.2)))), 0.007)], wood, f'hand{s}', 8, steps=2) for q in (-1.5, -0.8, 0.0)]
        a = Vector(P(0.62))
        arms.append(tube([(*a, 0.012), (*(a + Vector((0.07 * k, 0, 0.015))), 0.006)], wood, f'armLow{s}', 8, steps=1))
    x, y, z = rig.along(1, 1.22)
    ball_ = [blob((x, y - 0.035, z), (0.085, 0.085, 0.085), SNOW, 'handL', seg=24, rows=16), dab((x - 0.02, y - 0.112, z + 0.02), (-0.2, -1, 0.2), (0.025, 0.016, 0.004), SNOW_BLUE, 'handL')]
    ready = lambda move: raised(move, 1.55, 0.35, 'L')

    def loose(base):
        def pose(t):
            out = base(t)
            out['bucket'] = {'turn': (0.05 * math.sin(2 * TAU * t), 0.05 * math.sin(TAU * t), 0), 'move': (0, 0, 0.03 * abs(math.sin(TAU * t)) if base is not blob_idle else 0)}
            out['scarf'] = {'turn': (-0.06 - 0.06 * math.sin(TAU * t), 0.05 * math.sin(TAU * t + 1), 0)}
            return out
        return pose

    def throw(t):
        wind, hit = pulse(t, 0, 0.3, 0.38, 0.5), pulse(t, 0.38, 0.5, 0.7, 1)
        rest = 1 - max(wind, hit)
        return {'hips': {'turn': (-0.12 * wind + 0.2 * hit, 0, 0), 'size': flat(0.06 * wind)}, 'spine': {'turn': (-0.1 * wind + 0.15 * hit, 0, 0.5 * wind - 0.4 * hit)},
                'armUpL': {'turn': (0.7 * wind - 1.5 * hit, -1.55 * (rest + wind) - 0.3 * hit, 0)}, 'armLowL': {'turn': (0.4 * wind, -0.35 * rest - 0.7 * wind, 0)}}
    clips = [('idle', 60, ready(loose(blob_idle))), ('walk', 24, ready(loose(blob_hop))), ('attack', 30, loose(throw)), ('hurt', 24, loose(blob_hurt)), ('jump', 36, loose(blob_jump))]
    return {'Snow': balls, 'Face': face, 'Buttons': buttons, 'Bucket': pail, 'Scarf': scarf, 'Arms': arms, 'Snowball': ball_}, rig.bones(), clips, None


# ---- ice golem ------------------------------------------------------------------------------------------------------

def golem():
    rig = Rig(hip=0.36, leg_x=0.13, ankle=0.09, shoulder=(0.25, 0.7), arm=0.5, neck=0.79, top=1.15, eyes=(-0.215, 0.965))
    body = rock((0, 0, 0.4), (0.17, 0.13, 0.085), 'hips', 1) + rock((0, 0, 0.51), (0.17, 0.135, 0.08), 'spine', 2) + rock((0, 0.03, 0.67), (0.27, 0.175, 0.15), 'spine', 3)
    body += rock((0.115, -0.1, 0.685), (0.13, 0.085, 0.105), 'spine', 4, turn=(0, 0, 0.2)) + rock((-0.115, -0.1, 0.685), (0.13, 0.085, 0.105), 'spine', 5, turn=(0, 0, -0.2))
    body += rock((0, -0.09, 0.575), (0.1, 0.06, 0.05), 'spine', 6)
    c = (0, 0.0, 0.98)
    h = rock(c, (0.2, 0.18, 0.18), 'head', 7) + rock((0, -0.09, 0.875), (0.185, 0.14, 0.075), 'head', 8, rough=0.06)
    h += shards([((0, 0.0, 1.1), (-0.02, 0.0, 1.32), 0.075), ((0.1, 0.02, 1.08), (0.15, 0.03, 1.24), 0.055), ((-0.1, 0.02, 1.08), (-0.17, 0.03, 1.22), 0.055), ((0.17, 0.05, 1.0), (0.27, 0.07, 1.1), 0.05), ((-0.17, 0.05, 1.0), (-0.27, 0.07, 1.1), 0.05), ((0, 0.13, 1.05), (0, 0.24, 1.2), 0.055)], 'head')
    for k in (1, -1):
        h += rock((0.09 * k, -0.17, 1.015), (0.1, 0.055, 0.034), 'head', 10 + k, turn=(0, -0.38 * k, 0), rough=0.08)
    h += rock((0, -0.2, 0.95), (0.035, 0.04, 0.045), 'head', 12)
    flat_ = lambda x, z: -0.2 + 0.35 * abs(x) ** 1.4
    glow = eyes(flat_, 0.088, 0.965, 0.052, 0.036, '#ffd65c', (0.022, 0.024), lid=(0.014, 0.45), look=(0.006, -0.004), white='#ff9a2e', rim=0.014, rim_color=INK, lift=0.005)
    jaw = lambda x, z: -0.232 + 0.9 * abs(x) ** 2
    mouth = [strip(curve(-0.13, 0.13, lambda u: 0.912), curve(-0.13, 0.13, lambda u: 0.872 + 0.012 * u * u), jaw, INK, 'head', 0.004)] + [fang(x, z, 0.022, t, jaw, 'head', 0.01, '#f1fbff') for x, z, t in ((-0.1, 0.87, -0.05), (0.1, 0.87, -0.05), (-0.045, 0.914, 0.034), (0.0, 0.914, 0.028), (0.045, 0.914, 0.034))]
    arms, legs = [], []
    for k, s in SIDES:
        q = 20 if k > 0 else 40
        arms += rock(rig.along(k, 0.02, (0.02, 0, 0.02)), (0.125, 0.12, 0.115), f'armUp{s}', q)
        x, y, z = rig.along(k, 0.02, (0.02, 0, 0.02))
        arms += shards([((x + 0.03 * k, y, z + 0.06), (x + 0.07 * k, y + 0.01, z + 0.25), 0.055), ((x + 0.08 * k, y, z + 0.02), (x + 0.21 * k, y + 0.02, z + 0.13), 0.045), ((x - 0.03 * k, y + 0.05, z + 0.06), (x - 0.04 * k, y + 0.1, z + 0.2), 0.042)], f'armUp{s}')
        arms += rock(rig.along(k, 0.34), (0.085, 0.085, 0.085), f'armUp{s}', q + 1) + rock(rig.along(k, 0.68), (0.115, 0.105, 0.115), f'armLow{s}', q + 2, turn=(0, 0.78 * k, 0))
        x, y, z = rig.along(k, 1.0)
        arms += rock((x, y, z), (0.115, 0.11, 0.105), f'hand{s}', q + 3)
        for i, d in enumerate((-0.066, -0.022, 0.022, 0.066)):
            arms += rock((x + d * 0.9, y - 0.1, z - 0.02), (0.03, 0.035, 0.05), f'hand{s}', q + 4 + i, rough=0.06)
        X = rig.leg_x * k
        legs += rock((X, 0, 0.31), (0.1, 0.1, 0.09), f'legUp{s}', q + 8) + rock((X, -0.01, 0.175), (0.115, 0.11, 0.1), f'legLow{s}', q + 9)
        legs += rock((X, -0.05, 0.055), (0.125, 0.165, 0.06), f'foot{s}', q + 10, rough=0.06)
    return {'Body': body, 'Head': h, 'Eyes': glow, 'Mouth': mouth, 'Arms': arms, 'Legs': legs}, rig.bones(), BIPED + JUMP, rig.hip


# ---- snow blower robot ------------------------------------------------------------------------------------------------

def snowbot():
    teal, pale, steel, dark, amber = '#8fc6c4', '#d3e6e6', '#8c97a1', '#55585f', '#f2a03d'
    wheels = {f'wheel{s}{i}': ('hips', (0.17 * k, 0.13 - 0.13 * i, 0.085), (0.17 * k, 0.13 - 0.13 * i, 0.12)) for k, s in SIDES for i in range(3)}
    puffs = {f'puff{i}': ('head', (0.1, 0.04, 1.2), (0.1, 0.04, 1.26)) for i in range(4)}
    rig = Rig(hip=0.2, shoulder=(0.2, 0.47), arm=0.36, neck=0.6, top=0.95, eyes=(-0.2, 0.79), legs=False, needle=('head', (-0.17, 0.02, 0.92), (-0.2, 0.02, 1.06)), **wheels, **puffs)
    tracks = []
    for k, s in SIDES:
        n, loop = 28, []
        for i in range(n):
            a = TAU * i / n
            loop.append((0.12 * (1 if math.cos(a) > 0.02 else -1 if math.cos(a) < -0.02 else 0) + 0.085 * math.cos(a), 0.085 + 0.082 * math.sin(a)))
        tracks.append(prism(loop, -0.062, 0.062, dark, 'hips', bevel=0.012).turn(0, 0, math.pi / 2).move(0.17 * k, 0, 0))
        length = [(y, 0.168, 0) for y in (-0.12, -0.06, 0.0, 0.06, 0.12)] + [(y, 0.002, 0) for y in (-0.12, -0.06, 0.0, 0.06, 0.12)] + [(0.12 * m + 0.086 * math.cos(a) * m, 0.085 + 0.084 * math.sin(a), a * m) for m in (1, -1) for a in (-0.9, -0.3, 0.3, 0.9)]
        for y, z, a in length:
            tracks.append(box((0, 0, 0), (0.13, 0.03, 0.014) if a == 0 else (0.13, 0.014, 0.03), '#3f4248', 'hips', bevel=0.004, outline=0.5).turn(a if a else 0).move(0.17 * k, y, max(z, 0.007)))
        for i in range(3):
            y = 0.13 - 0.13 * i
            w = f'wheel{s}{i}'
            tracks += [can(0, 0, -0.07, 0.07, 0.054, 0.054, steel, w, seg=20).turn(0, math.pi / 2).move(0.17 * k, y, 0.085), can(0, 0, -0.076, 0.076, 0.02, 0.02, '#3f4248', w, seg=12, outline=0).turn(0, math.pi / 2).move(0.17 * k, y, 0.085)]
            tracks += [blob((0.17 * k + 0.071 * k, y + 0.036 * math.cos(q), 0.085 + 0.036 * math.sin(q)), (0.004, 0.008, 0.008), '#5b6670', w, seg=8, rows=6, outline=0) for q in (0, TAU / 3, 2 * TAU / 3)]
    tracks.append(box((0, 0, 0.12), (0.24, 0.2, 0.09), steel, 'hips', bevel=0.02))
    body = [can(0, 0, 0.15, 0.24, 0.07, 0.07, steel, 'spine', seg=20), box((0, 0, 0.385), (0.37, 0.29, 0.32), teal, 'spine', bevel=0.03), box((0, -0.147, 0.385), (0.32, 0.02, 0.27), pale, 'spine', bevel=0.012, outline=0.6), can(0, 0, 0.54, 0.62, 0.065, 0.065, steel, 'spine', seg=20)]
    plate = lambda x, z: -0.158
    body += [decal([(-0.1, 0.32), (0.1, 0.32), (0.1, 0.46), (-0.1, 0.46)], plate, INK, 'spine', 0.002), decal([(-0.092, 0.328), (0.092, 0.328), (0.092, 0.452), (-0.092, 0.452)], plate, teal, 'spine', 0.004), decal([(-0.01, 0.4), (0.075, 0.4), (0.075, 0.44), (-0.01, 0.44)], plate, amber, 'spine', 0.007)]
    body += [dab((-0.055, -0.166, 0.42), (0, -1, 0), (0.018, 0.018, 0.012), '#ffc35c', 'spine', outline=0.5), dab((-0.055, -0.166, 0.36), (0, -1, 0), (0.018, 0.018, 0.012), '#e0564c', 'spine', outline=0.5)] + [line([(-0.015, z, 0.0045), (0.075, z, 0.0045)], plate, INK, 'spine', 0.005, steps=1) for z in (0.38, 0.36, 0.34)]
    body += [dab((x, -0.158, z), (0, -1, 0), (0.0085, 0.0085, 0.006), steel, 'spine', seg=10, rows=6) for x in (-0.14, 0.14) for z in (0.275, 0.495)]
    hz = 0.78
    h = [box((0, 0, hz), (0.44, 0.34, 0.31), teal, 'head', bevel=0.045), box((0, -0.165, hz), (0.4, 0.05, 0.275), pale, 'head', bevel=0.03, outline=0.7), prism([(-0.155, hz - 0.095), (0.155, hz - 0.095), (0.155, hz + 0.095), (-0.155, hz + 0.095)], -0.202, -0.18, '#2c3e4b', 'head', bevel=0.028, outline=0.5)]
    screen = lambda x, z: -0.203
    glow = []
    for x in (-0.075, 0.075):
        glow += [patch((x, hz + 0.015), oval(0.043, 0.05), screen, '#a8662a', 'eyes', 0.001, 3, 28), patch((x, hz + 0.015), oval(0.035, 0.042), screen, '#ffb648', 'eyes', 0.003, 3, 28), patch((x - 0.006, hz + 0.024), oval(0.018, 0.022), screen, '#ffe9a8', 'eyes', 0.005, 2, 18)]
    glow += [dab((0, -0.205, hz - 0.045), (0, -1, 0), (0.021, 0.02, 0.016), amber, 'head', outline=0.5), decal([(0.1, hz + 0.082), (0.125, hz + 0.082), (0.085, hz - 0.08), (0.06, hz - 0.08)], screen, '#46606f', 'head', 0.0005)]
    for k in (1, -1):
        h += [can(0, 0, 0, 0.035, 0.085, 0.08, amber, 'head', seg=26).turn(0, math.pi / 2 * k).move(0.22 * k, 0, hz), can(0, 0, 0.03, 0.055, 0.05, 0.045, '#c97a28', 'head', seg=20).turn(0, math.pi / 2 * k).move(0.22 * k, 0, hz)]
    h += [tube([(-0.17, 0.02, 0.92, 0.011), (-0.2, 0.02, 1.05, 0.01)], steel, 'needle', 8, steps=1), blob((-0.205, 0.02, 1.075), (0.03, 0.03, 0.03), amber, 'needle', seg=16, rows=12)]
    pipe = [can(0.02, 0.03, 0.925, 0.965, 0.085, 0.075, amber, 'head', seg=26), tube([(0.02, 0.03, 0.95, 0.056), (0.02, 0.03, 1.04, 0.056), (0.045, 0.03, 1.1, 0.057), (0.09, 0.03, 1.145, 0.06)], '#a7b2bc', 'head', 20, steps=4, round_ends=False), tube([(0.08, 0.03, 1.136, 0.07), (0.1, 0.03, 1.157, 0.072)], steel, 'head', 20, steps=1, round_ends=False), tube([(0.1, 0.03, 1.156, 0.054), (0.103, 0.03, 1.16, 0.054)], '#3f4a55', 'head', 18, steps=1, round_ends=False, outline=0)]
    pipe += [tube([(0.02, 0.03, 1.0, 0.0595), (0.02, 0.03, 1.012, 0.0595)], steel, 'head', 20, steps=1, round_ends=False, outline=0)]
    smoke = []
    for i in range(4):
        for a, b, q, w in ((0, 0, 0, 0.075), (0.06, 0.0, 0.03, 0.055), (-0.055, 0.01, 0.02, 0.05), (0.01, -0.04, 0.055, 0.05)):
            smoke.append(blob((0.1 + a, 0.04 + b, 1.2 + q), (w, w, w), '#eaf6fd', f'puff{i}', seg=16, rows=12, outline=0.7))
    arms = rig.arms(steel, ((0.0, 0.034), (0.4, 0.033), (0.75, 0.033)))
    for k, s in SIDES:
        arms += [blob(rig.along(k, -0.02), (0.058, 0.058, 0.058), amber, f'armUp{s}', seg=20, rows=14)]
        arms += [tube([(*rig.along(k, t - 0.012), 0.038), (*rig.along(k, t + 0.012), 0.038)], '#737e88', rig.arm_bone(k, s), 14, steps=1, round_ends=False, outline=0) for t in (0.22, 0.36, 0.5, 0.64)]
        p = Vector(rig.along(k, 0.84))
        arms.append(blob(p, (0.043, 0.043, 0.043), amber, f'hand{s}', seg=18, rows=12))
        e, g = Vector((0.7 * k, 0, -0.7)), Vector((0.7 * k, 0, 0.7))
        for m in (1, -1):
            arms.append(tube([(*(p + e * 0.03), 0.02), (*(p + e * 0.07 + g * 0.055 * m), 0.022), (*(p + e * 0.13 + g * 0.06 * m), 0.02), (*(p + e * 0.175 + g * 0.022 * m), 0.008)], pale, f'hand{s}', 12, 0.8, side=(0, 1, 0), steps=4))

    def steam(base, wheels_=0):
        def pose(t):
            out = base(t)
            for i in range(4):
                u = (t * (1 if wheels_ < 2 else 2) + i / 4) % 1
                g = max(0.001, math.sin(math.pi * u) ** 0.6 * (0.55 + 0.8 * u)) if 0 < u < 1 else 0.001
                out[f'puff{i}'] = {'move': (0.32 * u + 0.05 * math.sin(6 * u), 0.03 * u, 0.36 * u), 'size': (g, g, g)}
            for s in 'LR':
                for i in range(3):
                    out[f'wheel{s}{i}'] = {'turn': (TAU * t * wheels_ / 3, 0, 0)}
            out['needle'] = {'turn': (0, 0.2 * math.sin(2 * TAU * t), 0)}
            return out
        return pose

    def drive(t):
        s = math.sin(2 * TAU * t)
        out = {'hips': {'move': (0, 0, 0.008 * abs(s)), 'turn': (0.05, 0.012 * s, 0)}, 'spine': {'turn': (0.03, -0.03 * math.sin(TAU * t), 0)}, 'head': {'turn': (-0.05, 0.05 * math.sin(TAU * t), 0.1 * math.sin(TAU * t))}}
        for a, k in (('L', 1), ('R', -1)):
            out[f'armUp{a}'], out[f'armLow{a}'] = {'turn': (-0.45 + 0.15 * s * k, 0.2 * k, 0)}, {'turn': (-0.7, 0, 0)}
        return out
    clips = [('idle', 90, steam(people.idle)), ('walk', 60, steam(drive, 3)), ('attack', 30, steam(attack)), ('hurt', 24, steam(hurt)), ('jump', 36, steam(jump))]
    return {'Tracks': tracks, 'Body': body, 'Head': h, 'Screen': glow, 'Pipe': pipe, 'Smoke': smoke, 'Arms': arms}, rig.bones(), clips, 0.36


MODELS = {
    'frostling': monster('frostling', 'Frost slime', frostling, 0.72, 0.8, gloss=0.9),
    'imp': monster('imp', 'Snow imp', imp, 0.9),
    'fox': monster('fox', 'Arctic fox', fox, 0.9),
    'penguin': monster('penguin', 'Penguin bandit', penguin, 1.0, gloss=0.3),
    'spirit': monster('spirit', 'Frost spirit', spirit, 1.0, gloss=0.4),
    'bear': monster('bear', 'Polar bear', bear, 1.32),
    'frostking': monster('frostking', 'Frost slime king', frostking, 1.65, 0.95, gloss=0.9),
    'snowman': monster('snowman', 'Grumpy snowman', snowman, 1.75, gloss=0.15),
    'yeti': monster('yeti', 'Baby yeti', yeti, 1.75),
    'golem': monster('golem', 'Ice golem', golem, 1.7, gloss=0.8),
    'snowbot': monster('snowbot', 'Snow blower robot', snowbot, 1.75, gloss=0.6),
}
