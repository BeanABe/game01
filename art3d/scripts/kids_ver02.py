# Author: Vu Le Minh
"""Bean, ver02: his five outfits once more, softer and with every seam, after the drawings.
blender --background --python art3d/scripts/kids_ver02.py [-- bean-1-ver02 ...]"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.dont_write_bytecode = True
import people  # noqa: E402
from people import ELBOW, SHOULDER, WRIST, mid  # noqa: E402
from soft import Form, bump, cut, egg, fade, join, keep, loft, mirrored, rope, sculpt, skin_of, slits, smax, spin, swell, wash  # noqa: E402
from soft_people import *  # noqa: E402,F403
from soft_people import ARM_ELBOW, ARM_WRIST, Shoe  # noqa: E402


def backpack(jacket, color='#b892e6', deep='#9a72cf', light='#d3b8f5'):
    """A school bag with a front pocket, zips, padded straps and a star on a ring."""
    way = flat_line([(0.079, 0.74, 0.0235), (0.086, 0.655, 0.0245), (0.095, 0.585, 0.0245), (0.111, 0.52, 0.023), (0.14, 0.466, 0.0175), (0.175, 0.446, 0.013)])
    flip = lambda p: np.abs(p) * (1, 0, 1) + p * (0, 1, 0)
    front = lambda p: way(flip(p))
    strap = keep(0.003, skin_of(jacket, -0.007, 0.0052), front, lambda p: p[:, 1] - 0.03, lambda p: p[:, 2] - 0.668)
    strap = swell(strap, lambda p: -0.0013 * bump(front(p), -0.0055, 0.0016))
    bag = egg((0, 0.182, 0.542), (0.119, 0.068, 0.139), 2.9, 2.9)
    seam = lambda p: -0.0028 * bump(p[:, 1], 0.196, 0.0028) * fade(p[:, 2], 0.45, 0.5)
    sag = slits([(-0.07, 0.6), (0, 0.592), (0.07, 0.6)], [(-0.09, 0.45), (-0.05, 0.437), (-0.02, 0.44)], depth=0.003, wide=0.008, front=False)
    bag = swell(bag, lambda p: seam(p) + sag(p))
    pocket = egg((0, 0.243, 0.487), (0.084, 0.029, 0.06), 2.9, 2.9)
    pocket = swell(pocket, lambda p: -0.0026 * bump(p[:, 2], 0.525, 0.0026))
    sides = mirrored(egg((0.12, 0.178, 0.468), (0.018, 0.043, 0.046), 2.6))
    zip_ = rope([(0.094, 0.196, 0.5, 0.0033), (0.1115, 0.196, 0.6, 0.0033), (0.088, 0.196, 0.667, 0.0033), (0, 0.196, 0.6815, 0.0033), (-0.088, 0.196, 0.667, 0.0033), (-0.1115, 0.196, 0.6, 0.0033), (-0.094, 0.196, 0.5, 0.0033)])
    zip2 = rope([(-0.071, 0.262, 0.525, 0.0028), (-0.03, 0.2715, 0.526, 0.0028), (0.03, 0.2715, 0.526, 0.0028), (0.071, 0.262, 0.525, 0.0028)])
    loop = rope([(-0.028, 0.14, 0.672, 0.0072), (-0.02, 0.143, 0.702, 0.0072), (0.02, 0.143, 0.702, 0.0072), (0.028, 0.14, 0.672, 0.0072)], 5, 0.6, (0, 1, 0))
    ring = rope([(0.062 + 0.008 * math.cos(a), 0.2745, 0.512 + 0.009 * math.sin(a), 0.0017) for a in np.linspace(0, 6.283, 10, endpoint=False)], 2, closed=True)
    charm = Form(lambda p, f=flat_shape(star(0.063, 0.482, 0.0215)): np.maximum(f(p), -0.02) + 0 * p[:, 0], (0.03, 0.27, 0.45), (0.095, 0.29, 0.51))
    charm = keep(0.006, charm, lambda p: np.abs(p[:, 1] - 0.279) - 0.0062)
    tag = strip_box(0.0, 0.2735, 0.478)
    paint = wash(color, (lambda p: 0.45 * fade(p[:, 2], 0.58, 0.68), light))
    return [sculpt(strap, 0.0033, wash(color, (lambda p: 0.7 * bump(front(p), -0.0215, 0.008), light)), lambda p: {'spine': fade(p[:, 2], 0.4, 0.5), 'hips': 1 - fade(p[:, 2], 0.4, 0.5)}, 0.8, crisp=False, share=0.6),
            sculpt(bag, 0.0042, paint, 'spine'), sculpt(pocket, 0.0036, wash(color, (lambda p: 0.55 + 0 * p[:, 0], deep)), 'spine', 0.9), sculpt(sides, 0.0038, deep, 'spine', 0.8),
            sculpt(join(0, zip_, zip2), 0.0019, '#f4e9ff', 'spine', 0, 'shiny'), sculpt(loop, 0.0028, deep, 'spine', 0.7), sculpt(ring, 0.0011, '#cfd4de', 'spine', 0, 'shiny'),
            sculpt(charm, 0.0017, wash('#ffd24d', (lambda p: 0.6 * fade(p[:, 2], 0.48, 0.505), '#fff0a8')), 'spine', 0.6, 'shiny'), sculpt(tag, 0.0018, '#fff6ff', 'spine', 0.3)]


def strip_box(x, y, z):
    return egg((x - 0.03, y - 0.002, z), (0.0195, 0.0035, 0.0125), 5, 5)


def runners(grey='#a9adb7', blue='#7487a6', dark='#3d4356'):
    """Bean's grey running shoes: three stripes, a strap over the laces, a soft tongue."""
    s = Shoe()
    s.slab(0.0, 0.0115, 0.0005, dark, lambda p: -0.0022 * np.abs(np.cos(p[:, 1] * math.pi / 0.0165)) ** 8 * fade(-p[:, 2], -0.011, -0.004))
    s.slab(0.0085, 0.0275, 0.0028, wash('#ffffff', (lambda p: 0.35 * fade(-p[:, 2], -0.02, -0.01), '#c9cede')), lambda p: -0.0014 * bump(p[:, 2] - 0.012 * fade(-p[:, 1], 0.09, 0.16), 0.0195, 0.0016))
    s.body(wash(grey, (lambda p: 0.7 * fade(p[:, 1], 0.02, 0.05), blue)))
    x = lambda p: np.abs(p[:, 0] - 0.088)
    s.layer([lambda p: p[:, 2] - (0.05 + 0.012 * np.cos(x(p) * 60)), lambda p: p[:, 1] + 0.062 + 0.5 * x(p)], -0.002, 0.0024, blue)
    s.layer([lambda p: p[:, 1] + 0.118 - 1.6 * x(p) ** 1.4, lambda p: p[:, 2] - 0.041], -0.001, 0.0042, dark)
    s.layer([lambda p: -(p[:, 1] - 0.022 - (0.075 - p[:, 2]) * 0.35), lambda p: p[:, 2] - 0.088], -0.002, 0.0026, blue)
    for i in range(3):
        c = -0.022 - 0.0165 * i
        s.layer([lambda p, c=c: np.abs(p[:, 1] - c - (p[:, 2] - 0.05) * 0.45) - 0.0047, lambda p: 0.022 - x(p), lambda p: p[:, 2] - 0.079], -0.001, 0.0026, '#ffffff', outline=0.15, h=0.0018)
    s.tongue('#c3c7d0', trim='#ffffff')
    s.laces((-0.064, -0.079), '#ffffff', 0.023)
    s.layer([lambda p: np.abs(p[:, 1] + 0.036 + (0.1 - p[:, 2]) * 0.22) - 0.0125, lambda p: 0.052 - p[:, 2]], -0.001, 0.0062, wash('#b9bdc8', (lambda p: 0.8 * fade(x(p), 0.027, 0.029) * (p[:, 0] > 0.088), '#8e95a6')), outline=0.7, k=0.004)
    return s.done()


def padded(c, deep, light, line, zip_=("#54786e", "#a9bcb6")):
    """A padded jacket with a hood on the back: its pieces, and the shape straps lie on."""
    body, arm = trunk(0.002, 0.362), sleeve((0.05, 0.057, 0.056, 0.053, 0.052, 0.049))
    arm = keep(0.012, arm, lambda p: arm_way(p) - (ARM_WRIST - 0.012))
    rows, along = np.array((0.31, 0.379, 0.438, 0.498, 0.558, 0.618, 0.69, 0.76)), np.array((-0.09, -0.02, 0.043, 0.103, 0.16, 0.222, 0.29))
    puffed = swell(body, pillows(lambda p: p[:, 2], rows, 0.0125, turned_round, 38))
    puffed_arm = swell(arm, pillows(arm_way, along, 0.0095, round_arm, 15))
    front = slits([(0.0, 0.36), (0.0, 0.66)], depth=0.007, wide=0.007)
    coat = cut(0.008, swell(join(0.02, puffed, mirrored(puffed_arm)), front), *neck_hole())
    bone = dressed(body, arm)
    paint = wash(c, (lambda p: 0.45 * fade(p[:, 2], 0.56, 0.68), light), (lambda p: 0.35 * fade(-p[:, 2], -0.44, -0.36), deep))
    jacket = lambda: [sculpt(coat, 0.0038, paint, bone, look='puffer', folds=1.15, share=0.32), *bands(deep, line)]
    slit = [strip(coat, [(0.07 * k, 0.468), (0.098 * k, 0.408)], 0.0078, -0.004, 0.0062, 0) for k in (1, -1)]
    dark = [strip(coat, [(0.0765 * k, 0.4695), (0.1035 * k, 0.4105)], 0.0017, -0.002, 0.0068, 0) for k in (1, -1)]
    pockets = lambda: [sculpt(join(0, *slit), 0.0022, c, bone, 0.6, 'puffer'), sculpt(join(0, *dark), 0.0014, line, bone, 0)]
    straps_on = join(0.02, swell(body, 0.0085), mirrored(arm))
    return {'Jacket': jacket, 'Pockets': pockets, 'Hood': lambda: hood_down(c, deep), 'Zip': lambda: zipper(coat, dressed(body), 0.336, 0.614, *zip_)}, straps_on


def bean_1():
    """The padded green jacket of the first drawing, with cap and school bag."""
    jacket, straps_on = padded('#3f7d61', '#2a5a46', '#5d9c7d', '#1c4032')
    return boy('bean-1-ver02', 'Bean ver02, padded green jacket',
               {'Shirt': undershirt, **jacket, 'Hands': hands, 'Backpack': lambda: backpack(straps_on),
                'Trousers': lambda: trousers('#dcc493', '#b99c67'), 'Shoes': runners}, cap)


def tee(color, dark, sleeve_end=0.8, light=None, vee=None):
    """A shirt with short sleeves: the shape, what its bones are, and its paint."""
    body = loft([(0.338, 0, 0, 0.158, 0.126), (0.38, 0, 0, 0.1595, 0.1275), (0.44, 0, 0, 0.1585, 0.1275), (0.5, 0, 0, 0.1535, 0.1245), (0.58, 0, 0, 0.1435, 0.1165), (0.64, 0, 0, 0.13, 0.104), (0.685, 0, 0, 0.097, 0.082), (0.71, 0, 0, 0.066, 0.06)], people.BP, 0.008)
    end = float(ARM_ELBOW * sleeve_end)
    arm = rope([(*mid(SHOULDER, ELBOW, -0.2), 0.05), (*SHOULDER, 0.0585), (*mid(SHOULDER, ELBOW, 0.45), 0.0625), (*mid(SHOULDER, ELBOW, 1.2), 0.067)])
    arm = keep(0.006, arm, lambda p: arm_way(p) - end)
    inside = rope([(*mid(SHOULDER, ELBOW, 0.5), 0.053), (*mid(SHOULDER, ELBOW, 1.3), 0.06)], 0)
    arm = cut(0.003, arm, inside)
    folds = slits([(0.07, 0.6), (0.095, 0.57), (0.112, 0.53)], [(-0.07, 0.605), (-0.1, 0.57), (-0.114, 0.535)], [(0.06, 0.405), (0.1, 0.42), (0.14, 0.455)], [(-0.05, 0.4), (-0.095, 0.41), (-0.142, 0.44)],
                  [(0.09, 0.385), (0.12, 0.395), (0.15, 0.415)], depth=0.0065, wide=0.009, fading=True)
    back = slits([(-0.1, 0.56), (-0.05, 0.535), (0.02, 0.53)], [(0.1, 0.45), (0.04, 0.435), (-0.03, 0.44)], [(-0.12, 0.42), (-0.07, 0.4), (0.0, 0.398)], depth=0.006, wide=0.009, fading=True, front=False)

    def by(p):
        a, s = turned_round(p), arm_way(p)
        flow = 0.0032 * np.cos(5 * a + 0.8) * fade(-p[:, 2], -0.47, -0.36) * fade(-s, -0.06, 0.0)
        hem = -0.0014 * bump(p[:, 2], 0.351, 0.003) * fade(-s, -0.06, 0.0)
        edge = -0.0014 * bump(s, end - 0.0125, 0.003) * (np.abs(p[:, 0]) > 0.13)
        return folds(p) + back(p) + flow + hem + edge + armhole(p)
    whole, holes = swell(join(0.014, body, mirrored(arm)), by), neck_hole(*vee) if vee else neck_hole()[:1]
    shape = cut(0.005, whole, *holes)
    shape.whole = whole  # before the neck is cut out
    shape.band = neckband(whole, holes, 0.0145)
    tube = mirrored(inside)
    shape.line = lambda p: np.where(arm_way(p) > 0.05, fade(tube(p), 0.0025, 0.007), 1.0)  # none inside the sleeves
    paint = wash(color, (lambda p: 0.4 * fade(p[:, 2], 0.56, 0.69), light or color), (lambda p: 0.3 * fade(-p[:, 2], -0.44, -0.35), dark))
    return shape, dressed(body, arm, elbow=False), paint, end


def trainers(color, dark, sole='#ffffff', cap_=None, laces='#ffffff', studs=None, stripes=None, line=None, bow=True):
    """Canvas shoes with a rubber sole; with `studs` they are football boots."""
    s = Shoe(0.112 if studs is None else 0.106)
    x = lambda p: np.abs(p[:, 0] - 0.088)
    up = 0.0
    if studs:
        for sx, sy in ((-0.028, -0.105), (0.028, -0.105), (-0.032, -0.062), (0.032, -0.062), (0, -0.128), (-0.024, 0.03), (0.024, 0.03)):
            s.add(rope([(0.088 + sx, sy, 0.0035 + (0.008 if sy < -0.12 else 0.0), 0.0062), (0.088 + sx, sy, 0.02, 0.0085)], 0), 0.0022, studs, 0.6)
        up = 0.009
        s.slab(0.0095, 0.0235, 0.0012, wash(sole, (lambda p: 0.3 * fade(-p[:, 2], -0.018, -0.011), '#c9cede')))
    else:
        s.slab(0.0, 0.0285, 0.0026, wash(sole, (lambda p: 0.35 * fade(-p[:, 2], -0.014, -0.003), '#c4c8d8')), lambda p: -0.0013 * bump(p[:, 2] - 0.012 * fade(-p[:, 1], 0.09, 0.16), 0.0215, 0.0015))
        if line:
            rail = lambda p: np.abs(p[:, 2] - 0.012 * fade(-p[:, 1], 0.09, 0.16) - 0.0125) - 0.0024
            shape = Form(lambda p: np.maximum(np.abs(s.plan(p) - 0.0024) - 0.0019, rail(p)), (0.01, -0.17, 0.005), (0.17, 0.09, 0.035))
            s.add(shape, 0.0021, line, 0)

    def stitch(p):
        side = x(p)
        return -0.0012 * bump(p[:, 1] + 0.052 + 0.3 * side, 0, 0.0017) - 0.0012 * bump(p[:, 1], 0.03 + (0.06 - p[:, 2]) * 0.3, 0.0017)
    s.body(wash(color, (lambda p: 0.4 * fade(p[:, 1], 0.03, 0.06), dark), (lambda p: 0.25 * fade(-p[:, 2], -0.05, -0.025), dark)), stitch)
    if cap_:
        s.layer([lambda p: p[:, 1] + 0.091 - 1.5 * x(p) ** 1.35], -0.002, 0.0026, cap_, k=0.003)
    s.layer([lambda p: np.abs(x(p) - 0.0245 - 0.1 * np.maximum(0, p[:, 1] + 0.05)) - 0.0062, lambda p: p[:, 1] - 0.004, lambda p: -0.079 - p[:, 1], lambda p: 0.055 - p[:, 2]], -0.001, 0.0024, dark, outline=0.3)
    if stripes:
        for i in range(3):
            c = -0.02 - 0.0165 * i
            s.layer([lambda p, c=c: np.abs(p[:, 1] - c - (p[:, 2] - 0.05) * 0.45) - 0.0045, lambda p: 0.024 - x(p), lambda p: p[:, 2] - 0.076], -0.001, 0.0024, stripes, outline=0.1, h=0.0018)
    s.layer([lambda p: np.abs(p[:, 1] - 0.062) - 0.02, lambda p: x(p) - 0.0085, lambda p: 0.04 - p[:, 2]], -0.001, 0.0026, sole if studs is None else dark, outline=0.3)
    s.tongue(color, 0.021)
    s.laces((-0.036, -0.05, -0.064, -0.077), laces, 0.0245)
    if bow:
        s.bow(laces, -0.027)
    return s.done()


def bean_2():
    """The football kit: a blue shirt with white panels and a ten on the back."""
    c, dark, navy = '#3484e0', '#2163b4', '#27468a'
    shape, bone, paint, end = tee(c, dark, light='#5aa2f0', vee=(0.632, 0.055))
    ax = lambda p: np.abs(p[:, 0])
    sides = keep(0.002, skin_of(shape, -0.004, 0.0027), lambda p: 0.128 + 0.12 * np.maximum(0, p[:, 2] - 0.42) - ax(p), lambda p: p[:, 2] - 0.565, lambda p: 1.4 * (in_sleeve(p) - 0.5) * 0.02)
    trims = keep(0.002, skin_of(shape, -0.004, 0.0029), lambda p: end - 0.017 - arm_way(p), lambda p: 0.14 - ax(p))
    piping = keep(0.0015, skin_of(shape, -0.004, 0.0027), lambda p: np.abs(p[:, 1] + 0.004) - 0.0052, lambda p: 0.07 - ax(p), lambda p: 0.6 - p[:, 2] - 0.8 * np.maximum(0, ax(p) - 0.12), lambda p: arm_way(p) - end + 0.02)
    shield = [(0.064 + a, 0.572 + b) for a, b in ((-0.018, 0.02), (0, 0.024), (0.018, 0.02), (0.0175, 0.002), (0.012, -0.012), (0, -0.0235), (-0.012, -0.012), (-0.0175, 0.002))]
    one = strip(shape, [(0.052, 0.578), (0.036, 0.6), (0.036, 0.478)], 0.0088, -0.002, 0.0018, 0, front=False)
    zero = [(-0.03 + 0.025 * math.cos(a) * (abs(math.cos(a)) ** 2.6 + abs(math.sin(a)) ** 2.6) ** (-1 / 2.6), 0.539 + 0.0525 * math.sin(a) * (abs(math.cos(a)) ** 2.6 + abs(math.sin(a)) ** 2.6) ** (-1 / 2.6)) for a in np.linspace(0, 2 * math.pi, 20)]
    zero = strip(shape, zero, 0.0088, -0.002, 0.0018, 0, front=False)
    shirt = lambda: [sculpt(shape, 0.0033, paint, bone, shape.line), sculpt(join(0, sides, trims, piping), 0.0027, wash('#ffffff', (lambda p: 0.25 * fade(-p[:, 2], -0.45, -0.35), '#c5cfe6')), bone, 0.15, share=0.4),
                     sculpt(shape.band, 0.0026, '#ffffff', bone, 0.4, share=0.4), sculpt(badge(shape, shield, -0.002, 0.0026), 0.0016, '#ffffff', bone, 0.4),
                     sculpt(badge(shape, star(0.064, 0.5735, 0.0095), -0.002, 0.0036), 0.0011, '#f6b73c', bone, 0), sculpt(join(0, one, zero), 0.002, '#ffffff', bone, 0.25, share=0.4)]
    return boy('bean-2-ver02', 'Bean ver02, football kit',
               {'Shirt': shirt, 'Hands': lambda: hands(1.0), 'Shorts': lambda: shorts(navy, '#1c3468', trim='#ffffff'), 'Legs': legs, 'Socks': lambda: socks('#fbfcff', ((0.1265, 0.1415, c),), 0.17),
                'Shoes': lambda: trainers('#2f78d6', '#1f57a6', studs='#f4f6fb', stripes='#ffffff')})


def raincoat(c, dark, light, lining, button=("#fff3c4", "#d9a83a"), bead="#e3a92b"):
    """A long oilskin coat with its hood up, a row of snaps, pockets and strings."""
    long = loft([(0.232, 0, 0, 0.206, 0.166), (0.26, 0, 0, 0.2, 0.161), (0.32, 0, 0, 0.184, 0.148), (0.42, 0, 0, 0.168, 0.136), (0.5, 0, 0, 0.158, 0.128), (0.58, 0, 0, 0.147, 0.119), (0.64, 0, 0, 0.133, 0.107), (0.685, 0, 0, 0.1, 0.085), (0.71, 0, 0, 0.066, 0.06)], people.BP, 0.008)
    inner = loft([(0.2, 0, 0, 0.198, 0.158), (0.26, 0, 0, 0.19, 0.151), (0.33, 0, 0, 0.165, 0.13)], people.BP, 0.01)
    end = ARM_WRIST - 0.012
    arm = keep(0.006, rope([(*mid(SHOULDER, ELBOW, -0.2), 0.052), (*SHOULDER, 0.061), (*mid(SHOULDER, ELBOW, 0.5), 0.062), (*ELBOW, 0.0625), (*mid(ELBOW, WRIST, 0.6), 0.066), (*mid(ELBOW, WRIST, 1.3), 0.069)]), lambda p: arm_way(p) - end)
    arm = cut(0.003, arm, rope([(*mid(ELBOW, WRIST, 0.45), 0.05), (*mid(ELBOW, WRIST, 1.6), 0.0625)], 0))
    folds = slits([(0.09, 0.6), (0.112, 0.565), (0.122, 0.52)], [(-0.09, 0.602), (-0.113, 0.565), (-0.124, 0.525)], depth=0.0065, wide=0.0085, fading=True)
    bends = lambda p: -0.005 * (bump(arm_way(p), ARM_ELBOW + 0.006 * np.sin(2 * round_arm(p)), 0.0075) + 0.7 * bump(arm_way(p), ARM_ELBOW - 0.03 + 0.008 * np.cos(round_arm(p)), 0.007)) * fade(np.cos(round_arm(p) + 0.9), -0.2, 0.8)

    def by(p):
        a, s, z = turned_round(p), arm_way(p), p[:, 2]
        low = 1 - in_sleeve(p, 0.09)
        return folds(p) + bends(p) * (1 - low) - 0.0015 * bump(z, 0.249, 0.0018) * low - 0.0016 * bump(s, end - 0.026, 0.002) * (1 - low) + armhole(p)
    wave = lambda p: (0.0062 * np.cos(6 * turned_round(p) + 0.5) + 0.0025 * np.cos(11 * turned_round(p))) * fade(-p[:, 2], -0.44, -0.27)
    coat = cut(0.006, swell(cut(0.004, join(0.016, swell(long, wave), mirrored(arm)), swell(inner, wave)), by), *neck_hole(0.64, 0.045))
    bone = dressed(long, arm, 0.6)
    paint = wash(c, (lambda p: 0.55 * fade(p[:, 2], 0.52, 0.68), light), (lambda p: 0.4 * fade(-p[:, 2], -0.36, -0.24), dark))
    placket = strip(coat, [(0.012, 0.2), (0.012, 0.655)], 0.019, -0.003, 0.0034, 0)
    placket = swell(placket, lambda p: -0.0012 * bump(np.abs(p[:, 0] - 0.012), 0.0145, 0.0014))
    y = front_of(coat)
    snaps = [egg((0.012, float(y(0.012, z)[0]) - 0.0036, z), (0.0072, 0.0032, 0.0072), 2, 2.4) for z in (0.3, 0.375, 0.45, 0.525, 0.6)]
    dots = [egg((0.012, float(y(0.012, z)[0]) - 0.0062, z), (0.0032, 0.0016, 0.0032)) for z in (0.3, 0.375, 0.45, 0.525, 0.6)]
    bags = [badge(coat, boxy(0.103 * k, 0.318, 0.041, 0.041, 0.35), -0.004, 0.0066, 0.004) for k in (1, -1)]
    flaps = [badge(coat, boxy(0.103 * k, 0.352, 0.0445, 0.0145, 0.4), -0.004, 0.0112, 0.004) for k in (1, -1)]
    studs = [egg((0.103 * k, float(y(0.103 * k, 0.346)[0]) - 0.0115, 0.346), (0.0055, 0.0028, 0.0055), 2, 2.4) for k in (1, -1)]
    jacket = lambda: [sculpt(coat, 0.0041, paint, bone, look='rubber', folds=1.1), sculpt(placket, 0.0028, wash(c, (lambda p: 0.35 + 0 * p[:, 0], light)), bone, 0.5, 'rubber', share=0.4), sculpt(join(0, *bags), 0.0029, c, bone, 0.7, 'rubber'), sculpt(join(0, *flaps), 0.0027, wash(c, (lambda p: 0.4 + 0 * p[:, 0], light)), bone, 0.7, 'rubber'),
                      sculpt(join(0, *snaps, *studs), 0.0014, button[0], bone, 0.4, 'shiny'), sculpt(join(0, *dots), 0.0009, button[1], bone, 0, 'shiny')]

    def hood():
        shell = egg((0, 0.022, 0.892), (0.212, 0.196, 0.222), 2.15)
        peak = egg((0, 0.03, 1.06), (0.12, 0.13, 0.06))
        hollow = egg((0, 0.019, 0.896), (0.198, 0.176, 0.202), 2.15)
        opening = lambda p: np.sqrt((p[:, 0] / 0.172) ** 2 + ((p[:, 2] - 0.88) / np.where(p[:, 2] > 0.88, 0.171, 0.205)) ** 2) * 0.172 - 0.172
        face = Form(lambda p: smax(opening(p), p[:, 1] + 0.02, 0.01), (-0.18, -0.25, 0.68), (0.18, -0.02, 1.07))
        rim_y = lambda p: p[:, 1] + 0.106 + 0.25 * np.maximum(0, p[:, 2] - 0.95)  # cut straight in front, a little further out on top
        form = keep(0.008, cut(0.008, join(0.05, shell, peak), hollow, face), lambda p: -rim_y(p))

        def seams(p):
            return -0.0024 * bump(p[:, 0], 0, 0.0026) * fade(p[:, 2], 0.98, 1.02) - 0.0015 * bump(rim_y(p), 0.021, 0.002) + 0.003 * np.sin(p[:, 2] * 62 + 14 * np.abs(p[:, 0])) * fade(-p[:, 2], -0.9, -0.8) * fade(p[:, 1], 0.05, 0.12)
        form = swell(form, seams)
        return [sculpt(form, 0.0042, wash(c, (lambda p: 0.6 * fade(p[:, 2], 0.98, 1.1), light), (lambda p: fade(-hollow(p), -0.0055, 0.0), lining)), 'head', look='rubber', folds=0.9)]
    cords = []
    for k in (1, -1):
        line = [(0.04 * k, 0.664), (0.044 * k, 0.632), (0.043 * k, 0.6), (0.045 * k, 0.566)]
        pts = [(x, float(y(x, z)[0]) - 0.0062, z, 0.0042) for x, z in line]
        cords.append((rope(pts, 4), egg((pts[-1][0], pts[-1][1] - 0.002, 0.574), (0.0085, 0.0075, 0.0095), 2.6), rope([(pts[-1][0], pts[-1][1], 0.558, 0.0046), (pts[-1][0], pts[-1][1], 0.545, 0.0052)], 0)))
    strings = lambda: [sculpt(join(0, *[a for g in cords for a in (g[0], g[2])]), 0.0018, '#fffaf0', 'spine', 0.5), sculpt(join(0, *[g[1] for g in cords]), 0.0018, bead, 'spine', 0.6, 'shiny')]
    return {'Raincoat': jacket, 'Hood': lambda: on_head(hood()), 'Strings': strings}, coat, bone


def boots(green='#4fa653', deep='#357a3b', pale='#62b862', welt='#6cc067', rim='#7ecb78', band=None):
    """Rubber boots with a rolled edge and a loop at the back."""
    s = Shoe(0.092, 1.08, 0.045)
    s.hole = None
    s.slab(0.0, 0.021, 0.0036, deep, lambda p: -0.0026 * np.abs(np.cos(p[:, 1] * math.pi / 0.0175)) ** 8 * fade(-p[:, 2], -0.014, -0.006))
    s.slab(0.018, 0.0275, 0.0018, welt)
    s.body(wash(green, (lambda p: 0.35 * fade(p[:, 2], 0.05, 0.1), pale)), look='rubber')
    feet = s.done()
    leg = rope([(0.0868, 0.006, 0.08, 0.0535), (0.086, 0.004, 0.12, 0.0565), (0.0855, 0.003, 0.2, 0.0635)], 4)
    leg = cut(0.004, keep(0.005, leg, lambda p: p[:, 2] - 0.178), rope([(0.0855, 0.003, 0.215, 0.053), (0.0855, 0.003, 0.26, 0.055)], 0))
    leg = swell(leg, lambda p: -0.003 * bump(p[:, 2], 0.112 + 0.007 * np.cos(leg_round(p)), 0.006) - 0.0022 * bump(p[:, 2], 0.131 - 0.006 * np.cos(leg_round(p)), 0.006))
    edge = rope([(0.0855 + 0.0605 * math.cos(a), 0.003 + 0.0605 * math.sin(a), 0.174, 0.0056) for a in np.linspace(0, 6.283, 16, endpoint=False)], 3, closed=True)
    pull = rope([(0.0855, 0.068, 0.158, 0.008), (0.0855, 0.0705, 0.175, 0.008), (0.0855, 0.0705, 0.19, 0.0075)], 4, 0.4, (1, 0, 0))
    return feet + both(sculpt(leg, 0.0033, wash(green, (lambda p: 0.4 * fade(p[:, 2], 0.12, 0.17), pale), (lambda p: (fade(p[:, 2], 0.146, 0.148) - fade(p[:, 2], 0.158, 0.16)) if band else 0 * p[:, 0], band or pale)), 'legLowL', look='rubber'), sculpt(edge, 0.0025, rim, 'legLowL', 0.6, 'rubber'), sculpt(pull, 0.002, deep, 'legLowL', 0.5))


def bean_3():
    """The yellow raincoat with its hood up, and green rubber boots."""
    return boy('bean-3-ver02', 'Bean ver02, yellow raincoat',
               {'Shirt': lambda: undershirt('#5d8d92', '#44727a'), **raincoat('#fbcf33', '#dfa31f', '#ffe684', '#e9b32a')[0], 'Hands': hands, 'Shorts': lambda: shorts('#435071', '#303a55', 0.2), 'Legs': legs, 'Boots': boots}, covered=True)


def hoodie(c, dark, light, line, sign):
    """A soft hoodie with a pouch, strings and a star (x, z, size); without its hood."""
    body, arm = trunk(0.004, 0.362), sleeve((0.05, 0.0585, 0.0575, 0.055, 0.054, 0.051))
    arm = keep(0.012, arm, lambda p: arm_way(p) - (ARM_WRIST - 0.012))
    folds = slits([(0.08, 0.602), (0.103, 0.572), (0.116, 0.53)], [(-0.08, 0.604), (-0.105, 0.57), (-0.117, 0.53)], [(0.1, 0.398), (0.125, 0.402), (0.15, 0.42)], [(-0.1, 0.4), (-0.127, 0.404), (-0.15, 0.418)], depth=0.006, wide=0.0095, fading=True)

    def by(p):
        a, s, z = turned_round(p), arm_way(p), p[:, 2]
        low = 1 - in_sleeve(p)
        r = round_arm(p)
        bend = -0.0055 * (bump(s, ARM_ELBOW + 0.006 * np.sin(2 * r), 0.0075) + 0.7 * bump(s, ARM_ELBOW - 0.028 + 0.008 * np.cos(r), 0.007)) * fade(np.cos(r + 0.9), -0.3, 0.7)
        bunch = 0.0042 * np.sin(s * 2 * math.pi / 0.027 + 1.4 * np.cos(r)) * fade(s, ARM_WRIST - 0.075, ARM_WRIST - 0.035)
        blouse = (0.004 + 0.0028 * np.cos(9 * a)) * fade(-z, -0.45, -0.395) * low
        return folds(p) + (bend + bunch) * (1 - low) + blouse + armhole(p)
    coat = cut(0.008, swell(join(0.018, body, mirrored(arm)), by), *neck_hole(0.645, 0.05))
    bone = dressed(body, arm)
    paint = wash(c, (lambda p: 0.45 * fade(p[:, 2], 0.56, 0.68), light), (lambda p: 0.3 * fade(-p[:, 2], -0.44, -0.36), dark))
    pouch = [(-0.098, 0.387), (0.098, 0.387), (0.1, 0.402), (0.092, 0.425), (0.068, 0.468), (0.06, 0.4735), (-0.06, 0.4735), (-0.068, 0.468), (-0.092, 0.425), (-0.1, 0.402)]
    edge = flat_shape(pouch)
    pocket = swell(badge(coat, pouch, -0.004, 0.0062, 0.004), lambda p: -0.0013 * bump(edge(p), -0.0055, 0.0015))
    y = front_of(coat)
    cords = [rope([(x * k, float(y(x * k, z)[0]) - 0.0055, z, r) for x, z, r in ((0.036, 0.64, 0.0043), (0.041, 0.612, 0.0043), (0.039, 0.585, 0.0043), (0.041, 0.558, 0.0043))], 4) for k in (1, -1)]
    ends = [rope([(0.041 * k, float(y(0.041 * k, 0.55)[0]) - 0.0055, 0.558, 0.005), (0.0415 * k, float(y(0.041 * k, 0.54)[0]) - 0.0055, 0.541, 0.0052)], 0) for k in (1, -1)]
    top = lambda: [sculpt(coat, 0.0039, paint, bone, folds=1.1), sculpt(pocket, 0.003, wash(c, (lambda p: 0.25 + 0 * p[:, 0], light)), bone, 0.6, share=0.4), *bands(dark, line),
                      sculpt(join(0, *cords), 0.0018, '#fffaf0', 'spine', 0.5), sculpt(join(0, *ends), 0.0016, '#cfd5e2', 'spine', 0.4, 'shiny'),
                      sculpt(badge(coat, star(*sign), -0.004, 0.0052, 0.003), 0.0018, wash('#ffcb3d', (lambda p: 0.7 * fade(p[:, 2], sign[1] - 0.1 * sign[2], sign[1] + 0.9 * sign[2]), '#ffe98f')), bone, 0.6)]
    return top


def cape(red='#dd4444', deep='#a92a35', pale='#f27368', trim=None, top=0.69):
    """A long cape in folds; `trim` is the colour of a border, `top` where it begins, lower if something covers it."""
    wide = lambda z: np.interp(z, (0.15, 0.3, 0.5, 0.64, 0.7), (0.245, 0.215, 0.17, 0.142, 0.112))
    middle = lambda x, z: np.interp(z, (0.15, 0.32, 0.5, 0.62, 0.7), (0.232, 0.202, 0.166, 0.14, 0.098)) - 1.1 * np.maximum(0, np.abs(x) - 0.05) ** 2

    def fold(p):
        u, down = p[:, 0] / wide(p[:, 2]), fade(-p[:, 2], -0.64, -0.2)
        return (0.021 * np.cos(u * 10.5 + 0.35 * np.sin(p[:, 2] * 9)) + 0.006 * np.cos(u * 21 + 1)) * down

    def fn(p):
        x, z = p[:, 0], p[:, 2]
        sheet = np.abs(p[:, 1] - middle(x, z) - fold(p)) * 0.72 - 0.0052
        hem = 0.168 + 0.012 * np.cos(x / 0.245 * 10.5 + 0.4) - z
        return smax(sheet, np.maximum(np.maximum(np.abs(x) - wide(z), hem), z - top), 0.005)
    form = Form(fn, (-0.26, 0.02, 0.14), (0.26, 0.29, 0.7))
    ride = lambda p: {'cape': 1 - fade(p[:, 2], 0.5, 0.67), 'spine': fade(p[:, 2], 0.5, 0.67)}
    hollow = lambda p: fade(-np.cos(p[:, 0] / wide(p[:, 2]) * 10.5), -0.2, 1) * fade(-p[:, 2], -0.6, -0.3)
    edge = lambda p: np.maximum(np.abs(p[:, 0]) - wide(p[:, 2]), 0.168 - p[:, 2]) + 0.022
    return [sculpt(form, 0.0043, wash(red, (lambda p: 0.45 * hollow(p), deep), (lambda p: 0.35 * (1 - hollow(p)) * fade(p[:, 1] - middle(p[:, 0], p[:, 2]), 0, 0.02), pale), (lambda p: 0.55 * fade(middle(p[:, 0], p[:, 2]) + fold(p) - p[:, 1], 0.001, 0.004), deep), (lambda p: fade(edge(p), 0, 0.0015) if trim else 0 * p[:, 0], trim or red)), ride)]


def bean_4():
    """The hero: a navy hoodie with a star, a red hood and cape, red canvas shoes."""
    return boy('bean-4-ver02', 'Bean ver02, hero cape',
               {'Shirt': undershirt, 'Hoodie': hoodie('#365794', '#24407a', '#5077b8', '#182c58', (0.079, 0.578, 0.031)), 'Hood': lambda: hood_down('#dd4444', '#a92a35'), 'Cape': cape, 'Hands': hands, 'Trousers': lambda: trousers('#cdab77', '#a98652'),
                'Shoes': lambda: trainers('#de4646', '#ad2f36', cap_='#ffffff', line='#de4646', bow=False)})


def bean_5():
    """Summer: a sky blue shirt, shorts with pockets on the sides, cap and grey canvas shoes."""
    c, dark = '#62b3e6', '#3f8cc0'
    shape, bone, paint, _ = tee(c, dark, 0.84, light='#93d2f7')
    pocket = [(0.066 + a, 0.545 + b) for a, b in ((-0.0255, 0.028), (0.0255, 0.028), (0.0255, -0.02), (0.018, -0.028), (0, -0.0325), (-0.018, -0.028), (-0.0255, -0.02))]
    edge = flat_shape(pocket)
    chest = swell(badge(shape, pocket, -0.003, 0.0028, 0.002), lambda p: -0.0011 * bump(edge(p), -0.0042, 0.0013) - 0.0012 * bump(p[:, 2], 0.5625, 0.0014))
    shirt = lambda: [sculpt(shape, 0.0033, paint, bone, shape.line), sculpt(shape.band, 0.0026, '#4798cb', bone, 0.4, share=0.4), sculpt(chest, 0.002, wash(c, (lambda p: 0.45 + 0 * p[:, 0], '#7cc6f2')), bone, 0.35, share=0.4)]
    return boy('bean-5-ver02', 'Bean ver02, summer',
               {'Shirt': shirt, 'Hands': lambda: hands(1.0), 'Shorts': lambda: shorts('#cbab74', '#b5935b', 0.205, wide=1.03, pockets=True), 'Legs': legs, 'Socks': lambda: socks('#fbfbf8', ((0.108, 0.1165, '#8fa3bd'),), 0.142),
                'Shoes': lambda: trainers('#8f98ab', '#6b7488', line='#6b7488')}, cap)


MODELS = {f'bean-{i}-ver02': f for i, f in enumerate((bean_1, bean_2, bean_3, bean_4, bean_5), 1)}


def build_all(models):
    """Builds what is named after -- on the command line, or everything."""
    import time
    from soft import track
    for name in sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else models:
        start = time.time()
        track(name, 'characters')
        info = models[name]().save()
        print('BUILT', info['name'], 'size', *info['size'], 'triangles', info['triangles'], 'seconds', round(time.time() - start))


def build(name):
    """One of them, for the batches of BlenderBud."""
    from soft import track
    track(f'{name}-ver02', 'characters')
    info = MODELS[f'{name}-ver02']().save()
    print('BUILT', info['name'], 'size', *info['size'], 'triangles', info['triangles'])


if __name__ == '__main__':
    build_all(MODELS)
