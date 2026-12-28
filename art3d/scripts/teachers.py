# Author: Vu Le Minh
"""The two teachers who come to help in the School Yard. They wear the clothes of the kids on a grown-up body, like Dad and Mom."""
from kit import blob, hoop, loft, oval, patch, tube
from parents import DAD, MOM, _held, brows, collar_wings, grown_eyes, loose_hem, nose
from people import *  # noqa: F403
from tailor import Cut, bow_knot, cloth, rolled_sleeves, spot

DARK, NAVY, LEATHER, SOLE = '#4a342c', '#2f4668', '#94592f', '#5d3a22'


def smile(wide=0.045, low=0.787, up=0.01):
    line = [(x * wide, low + up * x * x, r) for x, r in ((-1, 0.0016), (-0.5, 0.003), (0, 0.0034), (0.5, 0.003), (1, 0.0016))]
    return [tube([(x, face_y(x, z) - 0.001, z, r) for x, z, r in line], MOUTH, 'mouth', 8, outline=0)]


def buttons(zs, color, x=0.0, cut=None):
    y = cut.y if cut else body_y
    return [blob((x, y(x, z) - (0.02 if cut else 0.006), z), (0.0065, 0.004, 0.0065), color, waist, seg=10, rows=6, outline=0.3) for z in zs]


def lanyard(color, low, r=0.007):
    """A cord around the neck that hangs down to the height `low`."""
    out = [on_chest([(0.064 * k, 0.682, r), (0.047 * k, 0.635, r), (0.024 * k, (0.635 + low) / 2, r), (0.003 * k, low, r)], color, flat=0.6, outline=0.4, lift=0.012) for k in (1, -1)]
    return out + [tube([(0.066 * math.cos(a), 0.008 + 0.064 * math.sin(a), 0.694, r) for a in (math.pi * i / 8 for i in range(-1, 10))], color, 'spine', 8, outline=0.3)]


# ---- the teacher with the whistle -------------------------------------------------------------------------

def neat_hair(color=DARK):
    """Short hair with a side parting, combed to one side."""
    parts = [scalp(color, (1.09, 1.12, 1.12), line=0.985, nape=0.8)]
    for k in (1, -1):
        parts.append(tube([(0.15 * k, -0.045, 1.0, 0.022), (0.162 * k, -0.045, 0.945, 0.018), (0.16 * k, -0.05, 0.9, 0.004)], color, 'head', 10, 0.6, side=(0, 1, 0), outline=0.5))
    parts += fringe(color, ((-0.125, -0.25, 1.05), (-0.09, -0.7, 1.2), (-0.055, -0.85, 1.25), (-0.012, -0.75, 1.1), (0.034, -0.55, 0.95), (0.082, 0.45, 1.1), (0.125, 0.3, 1.15)), 0.034, 1.02, 0.028)
    for i, (x, z) in enumerate(((0.062, 1.056), (0.03, 1.07), (-0.006, 1.078))):  # waves over the parting
        parts.append(tube([(x + 0.02, -0.07, z - 0.02, 0.022), (x - 0.045, -0.095, z, 0.026), (x - 0.115, -0.08, z - 0.03 - 0.004 * i, 0.012)], color, 'head', 10, 0.7, outline=0.45))
    return parts


def whistle():
    y = body_y(0, 0.51) - 0.03
    silver, dark = '#c9d0d8', '#59616c'
    return [hoop((0, y, 0.546), 0.011, 0.004, silver, 'spine', axis='y', outline=0.4),
            blob((0, y, 0.503), (0.021, 0.018, 0.025), silver, 'spine', 3, 18, 12, outline=0.7),
            tube([(0, y, 0.522, 0.016), (-0.034, y - 0.002, 0.525, 0.012)], silver, 'spine', 10, 0.75, steps=2, outline=0.7),
            blob((0.003, y - 0.0165, 0.514), (0.011, 0.004, 0.006), dark, 'spine', 4, 12, 6, outline=0)]


def teacher_1():
    blue, fold, line = '#bcdff4', '#a5cfea', '#6d9dc0'
    wear = [loft([(z, 0, 0, a, b) for z, a, b in ((0.346, 0.13, 0.104), (0.358, 0.16, 0.128), (0.39, 0.17, 0.137), (0.44, 0.164, 0.131), *BODY[4:])], blue, waist, BP, 36)] + rolled_sleeves(blue, fold) + collar_wings(blue, 0.012)
    wear += [on_chest([(0.013, 0.37 + 0.052 * i, 0.0022) for i in range(6)], line, waist, lift=0.004)] + buttons((0.4, 0.45, 0.58, 0.62), '#e9f4fb')
    wear.append(tube([(x, 0.118 * (1 - (abs(x) / 0.2) ** 2.4) ** 0.42, 0.615 - 0.004 * abs(x) * 10, 0.0024) for x in (-0.1, -0.05, 0, 0.05, 0.1)], line, 'spine', 6, outline=0))
    legs = trousers(NAVY, low=0.088)
    legs += [on_chest([(0.07 * k, 0.352, 0.0026), (0.1 * k, 0.325, 0.0026)], '#1f304b', 'hips', lift=0.012, seg=6) for k in (1, -1)]
    top = {'Head': head(), 'Face': nose() + grown_eyes((0.024, 0.0185), (0.0135, 0.0165)) + brows(DARK, 0.0088, ((0.036, 0.94), (0.07, 0.95), (0.112, 0.936))) + smile(), 'Glasses': glasses('#8a4a30', 0.057, 0.041, 5), 'Hair': neat_hair()}
    return person('teacher-1', 'Teacher with a whistle', {**top, 'Shirt': wear, 'Neck': undershirt(SKIN), 'Whistle': lanyard('#3b3f47', 0.55, 0.0062) + whistle(), 'Arms': bare_arms(), 'Trousers': legs,
                  'Shoes': shoes('#a5683a', '#b5773f', SOLE, '#4a2c18'), 'Hands': hands()}, DAD, _held((-1.25, -0.3, 0)))


# ---- the teacher with the chalk pouch ----------------------------------------------------------------------

SWEPT = ((-0.13, -0.1, 1.45), (0.13, 0.1, 1.5))


def half_up(color=DARK):
    """Hair to the shoulders; the upper half is tied at the back with a bow."""
    parts = hair_long(color, low=0.705, tips=SWEPT)
    on = lambda x, z, r, out=0.012: (x, face_y(x, min(z, 1.0)) - out, z, r)
    for way in (((0.055, 1.035, 0.026), (-0.01, 1.0, 0.034), (-0.08, 0.972, 0.032), (-0.128, 0.925, 0.022), (-0.15, 0.86, 0.004)), ((0.05, 1.05, 0.026), (-0.03, 1.03, 0.034), (-0.1, 1.0, 0.032), (-0.145, 0.955, 0.02), (-0.16, 0.9, 0.004)),
                ((0.05, 1.035, 0.024), (0.085, 1.0, 0.03), (0.118, 0.955, 0.026), (0.142, 0.9, 0.016), (0.152, 0.85, 0.004))):  # combed to both sides of a parting
        parts.append(tube([on(*p) for p in way], color, 'head', 12, 0.55, outline=0.55))
    for i in range(9):  # the ends at the back
        a = math.radians(-76 + 19 * i)
        x, y = 0.168 * math.sin(a), 0.03 + 0.126 * math.cos(a)
        parts.append(tube([(x, y, 0.76, 0.026), (x * 1.02, y + 0.004, 0.715, 0.03), (x * 1.0, y + 0.006, 0.672 - 0.012 * (i % 2), 0.004)], color, 'head', 10, 0.7, side=(math.cos(a), -math.sin(a), 0), outline=0.5))
    for k in (1, -1):  # strands from the temples to the bow
        for z, r in ((0.985, 0.024), (0.95, 0.022)):
            parts.append(tube([(0.158 * k, -0.01, z, r * 0.6), (0.16 * k, 0.07, z - 0.012, r), (0.1 * k, 0.155, z - 0.03, r), (0.012 * k, 0.182, 0.93, r * 0.8)], color, 'head', 10, 0.6, side=(0, 0, 1), outline=0.6))
        parts.append(tube([(0.15 * k, 0.03, 0.75, 0.03), (0.158 * k, 0.03, 0.71, 0.026), (0.176 * k, 0.026, 0.683, 0.004)], color, 'head', 10, 0.7, outline=0.7))  # ends turn out
    parts.append(tube([(0, 0.178, 0.93, 0.02), (0.004, 0.196, 0.88, 0.032), (-0.004, 0.192, 0.82, 0.026), (0.008, 0.184, 0.76, 0.003)], color, 'head', 12, 0.6, outline=0.7))
    return parts


def hair_bow():
    bow = bow_knot((0, 0.212, 0.932), '#a9e4d6', 'head', 0.95, 0.045)
    bow[-1].colors = ['#f3a6c0'] * len(bow[-1].faces)
    return bow


def pouch(cut):
    red, dark, pale = '#d8464f', '#a92f3b', '#fbe9e6'
    x = 0.118
    at = lambda px, z, out, *r: (px, cut.y(x, 0.35) - out, z, *r)
    parts = [blob(at(x, 0.35, 0.034), (0.052, 0.03, 0.05), red, 'hips', 5, 28, 16),
             blob(at(x, 0.366, 0.052), (0.045, 0.016, 0.028), dark, 'hips', 5, 24, 12, outline=0.6)]
    for i in range(4):  # chalks look out of the window
        parts.append(tube([at(x - 0.0255 + 0.017 * i, 0.352, 0.066, 0.0075), at(x - 0.0255 + 0.017 * i, 0.384, 0.066, 0.0075)], ('#ffffff', '#fdf6d8', '#ffffff', '#ffd9e2')[i], 'hips', 10, steps=2, outline=0.45))
    for k in (1, -1):
        parts.append(tube([at(x + 0.04 * k, 0.334, 0.0635, 0.006), at(x + 0.004 * k, 0.314, 0.0655, 0.006)], pale, 'hips', 8, 0.6, steps=2, outline=0))
    return [p.turn(0, 0, 0.62, about=at(x, 0.35, 0.02)) for p in parts]


def card(cut):
    y = body_y(0, 0.49)
    f = lambda x, z: y - 0.012
    parts = [patch((0, 0.487), oval(0.05, 0.034, 8), f, '#f2a3b0', 'spine', 0.006, 4, 32), patch((0, 0.485), oval(0.043, 0.026, 8), f, '#fffdf8', 'spine', 0.0095, 4, 32),
             patch((-0.021, 0.485), oval(0.014, 0.017, 6), f, '#8fbfe0', 'spine', 0.012, 3, 20), patch((-0.021, 0.482), oval(0.0075, 0.01), f, DARK, 'spine', 0.0145, 3, 14)]
    parts += [tube([(0.004, y - 0.0225, z, 0.0025), (0.034, y - 0.0225, z, 0.0025)], '#8a93a0', 'spine', 6, steps=1, outline=0) for z in (0.497, 0.486, 0.475)]
    return parts + [blob((0, y - 0.018, 0.525), (0.009, 0.007, 0.012), '#b6bcc6', 'spine', 3, 12, 8, outline=0.5)]


def teacher_2():
    green, rib, seam, cream = '#93c7a0', '#7db28c', '#5f9672', '#fbf1dc'
    cut = Cut((0.24, 0.185, 0.15), (0.32, 0.176, 0.142), (0.42, 0.163, 0.13))
    edge = lambda z: 20 + 5 * fade(z, 0.3, 0.45) + 8 * fade(z, 0.56, 0.69)
    knit = [cut.wrap(0.3, 0.688, edge, lambda z: 360 - edge(z), green, cloth(0.7), lift=0.013, thick=0.016, seg=44, rows=16)] + sleeves(green, rib)
    for k in (1, -1):
        knit.append(cut.wrap(0.288, 0.324, lambda z: (edge(z) - 1) * k, 181 * k, rib, cloth(0.7), lift=0.0165, thick=0.016, seg=24, rows=2, outline=0.8))
        knit.append(cut.wrap(0.292, 0.69, lambda z: (edge(z) - 1) * k, lambda z: (edge(z) + 7) * k, rib, cloth(0.7), lift=0.017, thick=0.018, seg=3, rows=16, outline=0.6))
        knit += [tube([(*spot_on(cut, (24 + 12 * i) * k, z, 0.018), z, 0.0022) for z in (0.294, 0.318)], seam, cloth(0.7), 6, steps=1, outline=0) for i in range(12)]
    knit.append(tube([(-x, cut.y(x, 0.352) - 0.017, 0.352, 0.0065) for x in (0.085, 0.108, 0.13)], rib, 'hips', 8, 0.6, side=(0, 0, 1), outline=0.5))
    knit += [blob((x, cut.y(x, z) - 0.02, z), (0.0085, 0.005, 0.0085), '#d8c39a', waist, seg=12, rows=6, outline=0.5) for x, z in ((0.074, 0.545), (0.07, 0.49), (0.067, 0.44))]
    blouse = shirt(cream) + loose_hem(cream, 0.36, 0.15) + collar_wings(cream, 0.012) + buttons((0.43, 0.56, 0.6), '#d9c9a4') + [on_chest([(0.012, 0.385 + 0.05 * i, 0.002) for i in range(6)], '#d9c9a4', waist, lift=0.004)]
    belt = [tube([(*spot_on(cut, 15 * i, 0.385, 0.02), 0.385 - 0.008 * math.cos(math.radians(15 * i - 60)), 0.0125) for i in range(24)], '#8a5a3a', 'hips', 10, 0.45, side=(0, 0, 1), steps=0, closed=True, outline=0.7)]
    loafers = shoes('#a5683a', SKIN, SOLE, None)
    for k, s in SIDES:
        loafers.append(tube([(0.088 * k - 0.05, -0.05, 0.062, 0.011), (0.088 * k, -0.06, 0.106, 0.0125), (0.088 * k + 0.05, -0.05, 0.062, 0.011)], '#7a4523', f'foot{s}', 10, 0.5, outline=0.6).turn(0, 0, 0.16 * k, about=(0.088 * k, 0, 0)))
    cheeks = [patch((0.098 * k, 0.828), oval(0.028, 0.018), face_y, CHEEK, 'head', 0.0025) for k in (1, -1)]
    top = {'Head': head(), 'Face': nose() + grown_eyes((0.0245, 0.0225), (0.0158, 0.0202), lashes=0.006) + brows(DARK, 0.0046, ((0.042, 0.945), (0.074, 0.95), (0.108, 0.937))) + cheeks + smile(0.04, 0.79, 0.011), 'Hair': half_up(), 'Bow': hair_bow()}
    return person('teacher-2', 'Teacher with a chalk pouch', {**top, 'Blouse': blouse, 'Neck': undershirt(SKIN), 'Cardigan': knit, 'Card': lanyard('#d9606e', 0.53) + card(cut), 'Belt': belt, 'Pouch': pouch(cut),
                  'Trousers': trousers('#3a5379', slim=0.9, low=0.135), 'Ankles': bare_legs(), 'Shoes': loafers, 'Hands': hands()}, MOM, _held((-1.25, -0.3, 0)))


def spot_on(cut, deg, z, lift=0.0):
    a, b = cut.at(z)
    return spot(a + lift, b + lift, deg)


MODELS = {'teacher-1': teacher_1, 'teacher-2': teacher_2}
