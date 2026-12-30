# Author: Vu Le Minh
"""The thirty bosses, ver02: melted out of their first models, each with the stuff it is made of.
blender --background --python art3d/scripts/bosses_ver02.py -- oni slime ..."""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.dont_write_bytecode = True
import bosses_beasts  # noqa: E402
import bosses_folk  # noqa: E402
import bosses_food  # noqa: E402
import monsters  # noqa: E402
import monsters_evening  # noqa: E402
import monsters_rain  # noqa: E402
import monsters_school  # noqa: E402
import monsters_snow  # noqa: E402
import monsters_sweets  # noqa: E402
import soft  # noqa: E402
from soft_people import arm_way  # noqa: E402
from melt import *  # noqa: E402,F403
from soft import cut, egg, join, keep, rope, swell, wash  # noqa: E402

MOULDS = {}
for kind in (monsters, monsters_snow, monsters_school, monsters_sweets, monsters_rain, monsters_evening, bosses_folk, bosses_beasts, bosses_food):
    MOULDS.update(kind.MODELS)
BOSSES = ('slime trash pumpkin ufo robot frostking snowman yeti golem snowbot bellmecha cakeking aquadragon andon tokkuri tanuki kawataro yukionna daruma fuji '
          'komainu shisa takoyaki onigiri taiyaki ramen oni tengu nekomata kyubi').split()
HOW = {}
ax = lambda p: np.abs(p[:, 0])
turned = lambda p, x=0.0, y=0.0: np.arctan2(p[:, 0] - x, y - p[:, 1])
line_ = lambda d, w: 1 - fade(np.abs(d), 0, w)
GOLD_LIGHT, GOLD_DEEP = '#ffe48a', '#b8812c'


# ---- stuffs that several of them are made of ------------------------------------------------------------------------

def shaded(low, high, light, deep, much=0.35):
    """Lighter towards the top, deeper towards the ground."""
    def tint(p, n, c):
        t = fade(p[:, 2], low, high)
        return laid(laid(c, light, much * t), deep, much * (1 - t))
    return tint


def worn(light, dark, much=0.4, size=0.05, seed=4):
    """Scratches and stains on paint and metal."""
    def tint(p, n, c):
        a = noise(p / size, seed) * noise(p / (size * 0.3), seed + 1)
        q = np.stack([p @ np.array((0.7, 0.5, 0.5)) / 0.004, p @ np.array((-0.5, 0.2, 0.8)) / 0.09, p[:, 1] / 0.05], 1)
        c = laid(c, dark, much * fade(a, 0.3, 0.6))
        return laid(c, light, much * 0.8 * fade(noise(q, seed + 2), 0.86, 0.96))
    return tint


def speckled(color, much=0.5, size=0.02, share=0.3, seed=5):
    def tint(p, n, c):
        d, who = spots(p / size, seed)
        return laid(c, color, much * (1 - fade(d, 0.12, 0.3)) * (who < share))
    return tint


def all_of(*tints):
    def tint(p, n, c):
        for t in tints:
            c = t(p, n, c)
        return c
    return tint


BRASS = dict(look='metal', tint=worn(GOLD_LIGHT, GOLD_DEEP, 0.35), edge=0.35, k=0.004)
STEEL = dict(look='metal', tint=worn('#dfe7ee', '#4d5a68', 0.35), edge=0.3, k=0.004)
SHINY = dict(look='glaze')
WOOD = dict(look='cloth', by=grain(0.0016, 0.011, 0.2), edge=0.25, k=0.003)
TWIG = dict(look='cloth', by=both_of(grain(0.0016, 0.009, 0.09), rough(0.0022, 0.03)), k=0.01)
CLOTH = dict(look='cloth', by=folds(0.003, 0.05), k=0.006)
FLESH = dict(look='skin', k=0.02)
BELL = dict(look='metal', edge=0.4)


def studs(c, piece, spots_, r, color, look='metal', high=0.55, h=0.0016, line=0.4, to=None, power=2.0):
    """Rivets, pearls and seeds: (point, direction)."""
    form = join(0, *[pebble(p, n, (r, r, r * high), power=power) for p, n in spots_])
    return {to or piece: [sculpt(form, h, color, c.follow(piece), line, look, folds=0.5, share=0.35)]}


def merge(*several):
    out = {}
    for d in several:
        for k, v in d.items():
            out.setdefault(k, []).extend(v)
    return out


def ring_at(c, piece, z, count, turn=0.0, lift=0.0, y0=0.0):
    """Points around a surface at one height, with the way out."""
    form = c.form(piece)
    out = []
    for a in np.linspace(0, 2 * math.pi, count, endpoint=False) + turn:
        way = np.array((math.sin(a), -math.cos(a), 0.0))
        t = np.linspace(0.02, 0.75, 1500)
        d = form(np.array((0, y0, z)) + way * t[:, None])
        inside = np.nonzero(d < 0)[0]
        if len(inside):
            out.append((np.array((0, y0, z)) + way * (t[inside[-1]] + lift), way))
    return out


def flakes_of(c, piece, spots_, r, color, look='ice'):
    """Six-armed snow crystals lying on a surface."""
    lines = []
    for i, (p, n) in enumerate(spots_):
        m, s = upright(n, i * 0.7), r * (0.75 + 0.5 * ((i * 0.37) % 1))
        for k in range(6):
            a = math.pi / 3 * k
            way = m[:, 0] * math.cos(a) + m[:, 1] * math.sin(a)
            side = m[:, 1] * math.cos(a) - m[:, 0] * math.sin(a)
            lines.append(rope([(*(p + n * 0.001), 0.1 * s), (*(p + way * s + n * 0.001), 0.07 * s)], 0))
            for e in (1, -1):
                lines.append(rope([(*(p + way * s * 0.55), 0.07 * s), (*(p + way * s * 0.85 + side * e * s * 0.3), 0.05 * s)], 0))
    return {piece: [sculpt(join(0, *lines), 0.0014, color, c.follow(piece), 0.0, look, folds=0.2, share=0.4)]}


# ---- slimes ------------------------------------------------------------------------------------------------------------

def jelly_tint(light, deep, z=0.8):
    def tint(p, n, c):
        c = laid(c, light, 0.42 * fade(p[:, 2], z, 0.1) * 0 + 0.3 * (1 - fade(np.abs(n[:, 1]), 0.0, 0.6)))
        d, who = spots(p / 0.07, 8)
        c = laid(c, light, 0.35 * (1 - fade(np.abs(d - 0.2 - 0.1 * who), 0.0, 0.06)) * (who > 0.55))  # bubbles deep inside
        return laid(c, deep, 0.35 * fade(-p[:, 2], -0.2, -0.02))
    return tint


def bubbles(c, light, count=16, seed=3):
    where_ = c.scatter(['Body'], count, lambda p, n: (p[:, 2] > 0.2) & (p[:, 2] < 0.7) & ((p[:, 1] > -0.1) | (ax(p) > 0.3)), 0.09, seed)
    form = join(0, *[pebble(p, n, (r, r, r * 0.4)) for i, (p, n) in enumerate(where_) for r in [0.009 + 0.02 * ((i * 0.618) % 1)]])
    return {'Body': [sculpt(form, 0.0019, light, c.follow('Body'), 0.0, 'jelly', folds=0.2, share=0.3)]}


def slime_more(c):
    beads = ring_at(c, 'Crown', 0.79, 34)
    top = ring_at(c, 'Crown', 0.845, 34)
    return merge(bubbles(c, '#dcb6f8'), studs(c, 'Crown', beads, 0.0085, '#ffd75a'), studs(c, 'Crown', top, 0.0055, '#ffd75a'))


HOW['slime'] = dict(rules=[(('Body',), None, dict(look='jelly', h=0.0036, tint=jelly_tint('#e3b8ff', '#7a3bb0'))),
                           (('Crown',), ['#ebb63d'], dict(BRASS, by=both_of(rough(0.0012, 0.02), lambda p: -0.0016 * line_(p[:, 2] - 0.815, 0.004)))), (('Crown', 'Face'), None, SHINY)], more=slime_more)

HOW['frostking'] = dict(rules=[(('Body',), None, dict(look='jelly', h=0.0036, tint=all_of(jelly_tint('#c4ecff', '#2f7fc4'), lambda p, n, c: laid(c, '#ffffff', 0.55 * cracks(p, 0.16, 3, 0.03) * fade(-p[:, 2], -0.4, -0.05))))),
                               (('Ice',), None, dict(look='ice', edge=0.6, tint=lambda p, n, c: laid(c, '#ffffff', 0.6 * fade(p[:, 2], 0.95, 1.2) + 0.5 * cracks(p, 0.07, 5, 0.04)))),
                               (('Band',), ['#f7ce56'], BRASS), (None, None, SHINY)],
                        more=lambda c: merge(bubbles(c, '#c9efff', 14), flakes_of(c, 'Body', c.scatter(['Body'], 16, lambda p, n: (p[:, 2] < 0.36) & (p[:, 2] > 0.05), 0.13, 4), 0.028, '#f4fbff'),
                                             studs(c, 'Body', [(p, n) for p, n in ring_at(c, 'Body', 0.03, 60)], 0.017, '#f3fafe', 'cloth', 0.8, 0.0026, 0.6)))


# ---- machines -----------------------------------------------------------------------------------------------------------------

def dents(deep=0.0045, wide=0.13, seed=0):
    return lambda p: -deep * fade(noise(p / wide, seed), 0.6, 0.85)


def trash_more(c):
    top = [(p, n) for p, n in ring_at(c, 'Can', 0.575, 14)if p[1] > -0.24]
    slop = c.scatter(['Slop'], 16, lambda p, n: n[:, 2] > -0.2, 0.06, 3)
    grip = [rope([(0.318 * k, y, z, 0.013) for y, z in ((-0.06, 0.43), (-0.06, 0.4), (-0.03, 0.365), (0.03, 0.365), (0.06, 0.4), (0.06, 0.43))]) for k in ()]
    bone = [rope([(-0.2, 0.0, 0.7, 0.012), (-0.27, -0.02, 0.8, 0.01), (-0.33, -0.03, 0.88, 0.009)])]
    for t, w in ((0.35, 0.05), (0.55, 0.043), (0.75, 0.034)):
        m = np.array((-0.2, 0, 0.7)) * (1 - t) + np.array((-0.33, -0.03, 0.88)) * t
        s = np.array((0.8, 0, 0.6))
        bone.append(rope([(*(m - s * w), 0.0055), (*(m + (-0.01, 0, 0.012)), 0.0075), (*(m + s * w), 0.0055)]))
    skull = cut(0.004, egg((-0.355, -0.035, 0.915), (0.045, 0.02, 0.036), rot=soft.spin(0, 0.9, 0)), egg((-0.36, -0.06, 0.925), (0.011, 0.02, 0.011)))
    return merge(studs(c, 'Can', top, 0.0095, '#c3cfda'), {'Slop': [sculpt(join(0, *[pebble(p, n, (r, r, r * 0.6)) for i, (p, n) in enumerate(slop) for r in [0.01 + 0.018 * ((i * 0.618) % 1)]]), 0.002, '#a4dc72', c.follow('Slop'), 0.4, 'jelly'),
                                                                        sculpt(join(0.006, *bone, skull), 0.0024, '#f7f0df', 'head', 0.8, 'cloth')]})


HOW['trash'] = dict(rules=[(('Can',), None, dict(STEEL, by=both_of(dents(), rough(0.0008, 0.015)), tint=all_of(worn('#e3ebf2', '#46525f', 0.5), lambda p, n, c: laid(c, '#a8643c', 0.6 * fade(noise(p / 0.05, 9) * (1.25 - 1.2 * p[:, 2]), 0.62, 0.8))))),
                           (('Lid',), None, dict(STEEL, by=both_of(dents(0.005, 0.12, 5), lambda p: -0.0018 * line_(np.sqrt(p[:, 0] ** 2 + (p[:, 1] - 0.035) ** 2) - 0.21, 0.005)))),
                           (('Slop',), ['#77ac4d'], dict(look='jelly', k=0.05, by=rough(0.005, 0.05), tint=jelly_tint('#b9e88a', '#4f8a34'))), (('Slop',), None, SHINY),
                           (('Face',), None, dict(look='glaze', by=crumbs(0.011, 0.0012))), (('Eyes',), None, SHINY),
                           (('Arms',), ['#7e8d9c'], dict(STEEL, by=lambda p: 0.0055 * np.sin((ax(p) - p[:, 2]) * 2 * math.pi / 0.03))), (('Arms',), None, dict(look='cloth', k=0.012, by=folds(0.0016, 0.04))),
                           (('Feet',), None, dict(look='rubber', by=rough(0.0014, 0.03)))], more=trash_more)


def pumpkin_more(c):
    warts = c.scatter(['Body'], 34, lambda p, n: (p[:, 1] > -0.12) & (p[:, 2] > 0.18), 0.06, 6)
    curl = rope([(0.0, -0.02, 0.8, 0.009), (-0.06, -0.09, 0.84, 0.0085), (-0.12, -0.13, 0.83, 0.008), (-0.15, -0.15, 0.79, 0.0075), (-0.125, -0.17, 0.765, 0.007), (-0.1, -0.165, 0.79, 0.0065), (-0.125, -0.17, 0.815, 0.0055), (-0.16, -0.18, 0.805, 0.004)])
    return {'Body': [sculpt(join(0, *[pebble(p, n, (r, r, r * 0.45)) for i, (p, n) in enumerate(warts) for r in [0.006 + 0.007 * ((i * 0.618) % 1)]]), 0.0018, '#ffb45a', c.follow('Body'), 0.0, 'glaze')],
            'Stem': [sculpt(curl, 0.0022, '#6fae4a', 'spine', 0.8)]}


def pumpkin_skin(p, n, c):
    a, z = turned(p), p[:, 2]
    c = laid(c, '#c4520f', 0.7 * np.abs(np.cos(5 * a + math.pi * 0)) ** 14 * 0 + 0.42 * fade(-z, -0.3, -0.12))
    c = laid(c, '#7d8f2f', 0.5 * fade(z, 0.72, 0.8) * (0.4 + 0.6 * noise(np.stack([a * 9, z * 4, 0 * a], 1), 2)))
    q = np.stack([np.cos(a) * 14, np.sin(a) * 14, z * 5], 1)
    return laid(laid(c, '#ffb04e', 0.4 * fade(noise(q, 3), 0.55, 0.9)), '#d9640f', 0.35 * fade(noise(q * 1.7, 5), 0.6, 0.95))


HOW['pumpkin'] = dict(rules=[(('Body',), None, dict(look='glaze', h=0.0034, by=both_of(rough(0.0014, 0.035), lambda p: 0.004 * (np.abs(np.sin(5 * turned(p) + math.pi / 2)) ** 0.5 - 0.8)), tint=pumpkin_skin)),
                             (('Stem',), None, dict(look='cloth', k=0.02, by=lambda p: where(lambda q: fade(-q[:, 0], -0.06, -0.03), lambda q: 0.0045 * np.cos(7 * np.arctan2(q[:, 0] + 0.03 * fade(q[:, 2], 0.8, 0.95), -q[:, 1]) + 14 * q[:, 2]))(p) + rough(0.0016, 0.02)(p), tint=shaded(0.76, 1.0, '#a9c86a', '#4c7a2e', 0.4))),
                             (('Vines',), None, dict(look='cloth', by=rough(0.0024, 0.018))), (('Feet',), None, dict(look='rubber', by=rough(0.0012, 0.03), k=0.01))], more=pumpkin_more)


def ufo_more(c):
    disc = [(p, n) for p, n in ring_at(c, 'Disc', 0.39, 24)]
    disc = [(p, np.array((n[0] * 0.35, n[1] * 0.35, 0.93))) for p, n in disc]
    knobs = [(p, n) for p, n in ring_at(c, 'Disc', 0.462, 18)]
    freckles = c.scatter(['Pilot'], 9, lambda p, n: (p[:, 2] > 0.62) & (n[:, 2] > 0.2) & (p[:, 2] < 0.75), 0.035, 2)
    return merge(studs(c, 'Disc', disc, 0.0085, '#c9bff8'), studs(c, 'Disc', knobs, 0.007, '#ffe48a', 'glow'), studs(c, 'Pilot', freckles, 0.0085, '#74bb45', 'skin', 0.25, line=0))


def saucer(p):
    r, a = np.sqrt(p[:, 0] ** 2 + p[:, 1] ** 2), turned(p)
    up = p[:, 2] > 0.345
    seam = np.where(up, line_(r - 0.44, 0.0045) + line_(np.sin(4 * a) * r / 4, 0.004) * (r > 0.3) * (r < 0.54), line_(r - 0.36, 0.0045))
    return -0.0026 * np.clip(seam, 0, 1)


HOW['ufo'] = dict(rules=[(('Disc',), ['#8172cd'], dict(look='metal', h=0.0032, by=saucer, tint=worn('#c9bff8', '#5a48a8', 0.3), edge=0.2)), (('Disc',), ['#fff2a7'], dict(look='glow')), (('Disc', 'Legs'), None, STEEL), (('Lights',), None, dict(look='glow', tone=0.4)),
                         (('Pilot',), None, dict(look='skin', k=0.014, all=True, tint=shaded(0.5, 0.85, '#b5ec83', '#5da63a', 0.3)))], more=ufo_more)


def robot_more(c):
    seams = []
    for x in (-0.12, 0.0, 0.12):
        seams.append(rope([(x - 0.018, -0.268, 0.59, 0.0045), (x + 0.018, -0.268, 0.59, 0.0045)], 0))
    bolts = [(p, n) for p, n in ring_at(c, 'Body', 0.59, 26)]
    lamp = [((x, -0.183, 0.215), (0, -1, 0)) for x in (-0.06, 0.0, 0.06)]
    out = studs(c, 'Body', bolts, 0.0085, '#c6d0da')
    for (p, n), code in zip(lamp, ('#ff6b60', '#ffe14d', '#7be08a')):
        out['Body'].append(sculpt(pebble(p, n, (0.0135, 0.0135, 0.009)), 0.0016, code, 'spine', 0.5, 'glow'))
    return out


HOW['robot'] = dict(rules=[(('Body',), ['#f5aa47'], dict(look='metal', edge=0.4, smooth=3, by=lambda p: -0.0026 * line_(p[:, 2] - 0.445, 0.004) - 0.0026 * line_(p[:, 2] - 0.235, 0.004) + dents(0.003, 0.12)(p), tint=worn('#ffd28a', '#b9691c', 0.45))),
                           (('Body', 'Ears'), ['#8492a1'], STEEL), (('Body',), None, dict(look='glaze', edge=0.2)), (('Ears',), None, dict(look='metal', edge=0.4, tint=worn('#ffd28a', '#b9691c', 0.4))),
                           (('Pilot',), ['#f29d42', '#fff0d7'], dict(look='cloth', k=0.012, by=fur_from((0, 0.1, 0.72), 0.05, 0.0085, 0.0014), folds=0.45, all=True)),
                           (('Antenna',), ['#ed5a51'], dict(look='glow')), (('Arms',), ['#b6c0cb'], dict(STEEL, by=lambda p: 0.005 * np.sin((ax(p) - p[:, 2]) * 2 * math.pi / 0.028))),
                           (('Arms',), ['#ed5a51'], dict(look='puffer', k=0.016, by=folds(0.0024, 0.05), tint=shaded(0.05, 0.25, '#ff8d80', '#b52f33', 0.35))), (('Legs',), ['#8492a1'], STEEL),
                           (('Legs',), None, dict(look='metal', edge=0.2, by=lambda p: -0.0026 * line_(p[:, 1] + 0.085, 0.004), tint=worn('#ffd28a', '#b9691c', 0.35)))], more=robot_more)


def snowbot_more(c):
    bolts = [((x, -0.142, z), (0, -1, 0)) for x in (-0.175, 0.175) for z in (0.245, 0.525)]
    heads = [((x * 0.2, -0.172, z), (0, -1, 0)) for x in (-1, 1) for z in (0.65, 0.915)]
    snow = [egg((x, y, z), (w, d, 0.022)) for x, y, z, w, d in ((-0.05, 0.03, 0.945, 0.12, 0.1), (0.03, 0.09, 0.945, 0.13, 0.07), (-0.12, -0.03, 0.943, 0.075, 0.09), (0.12, -0.1, 0.943, 0.07, 0.05), (-0.13, 0.03, 0.555, 0.055, 0.09), (0.14, 0.02, 0.555, 0.045, 0.08))]
    drip = [rope([(x, -0.17, 0.945, 0.016), (x, -0.176, 0.935 - d, 0.011)], 2) for x, d in ((-0.15, 0.03), (-0.11, 0.045), (0.1, 0.03), (0.14, 0.05))]
    return merge(studs(c, 'Body', bolts, 0.0095, '#c9d6da'), studs(c, 'Head', heads, 0.0095, '#c9d6da'),
                 {'Head': [sculpt(grained(join(0.02, *snow, *drip), rough(0.003, 0.03)), 0.0028, '#fbfdff', c.follow('Head', 'Body'), 0.8, 'cloth')]})


PAINT_ = dict(look='metal', edge=0.4, smooth=3, by=dents(0.0028, 0.12, 2), tint=worn('#c5ebe8', '#4b8583', 0.4))
HOW['snowbot'] = dict(rules=[(('Tracks',), ['#41444a', '#56595f'], dict(look='rubber', edge=0.35, by=rough(0.0012, 0.02))), (('Body', 'Head'), ['#8ec5c3'], PAINT_), (('Body', 'Head'), ['#d2e5e5'], dict(look='metal', edge=0.35)),
                             (('Head',), ['#30404c'], dict(look='glaze')), (('Screen',), None, dict(look='glow')), (('Body',), ['#ffc25c', '#df574d'], dict(look='glow')),
                             (('Smoke',), None, dict(look='cloth', k=0.03, by=rough(0.003, 0.05), folds=0.35)), (('Head', 'Pipe', 'Arms'), ['#f29f3f', '#c8792c'], dict(look='metal', edge=0.35, k=0.004, tint=worn('#ffd08a', '#a85d18', 0.4))),
                             (('Arms',), ['#8b96a0'], dict(STEEL, by=lambda p: 0.0045 * np.sin((ax(p) - p[:, 2]) * 2 * math.pi / 0.026))), (None, None, STEEL)], more=snowbot_more)


def bellmecha_more(c):
    rim = [(p, np.array((0, -1.0, 0))) for p in (np.array((0.315 * math.sin(a), -0.168, 0.54 + 0.297 * math.cos(a))) for a in np.linspace(0, 2 * math.pi, 36, endpoint=False))]
    t = np.linspace(0, 1, 60)
    cord = np.stack([-0.676 + 0.0265 * np.cos(9 * math.pi * t), 0.0205 * np.sin(9 * math.pi * t), 0.112 + 0.05 * t, 0 * t + 0.0055], 1)
    return merge(studs(c, 'Clock', rim, 0.0068, '#ffe28a'), {'Sword': [sculpt(rope([tuple(q) for q in cord], 1), 0.0016, '#7c4a28', 'gripR', 0.4)]})


NAVY = dict(look='metal', edge=0.3, by=dents(0.0022, 0.1, 3), tint=worn('#6f93bd', '#1f3148', 0.4))
HOW['bellmecha'] = dict(rules=[(('Sword',), None, dict(WOOD, edge=0.35)), (('Cap',), ['#43424b', '#38373f'], dict(look='cloth', edge=0.25, by=folds(0.0016, 0.05))), (('Glasses', 'Face', 'Hands'), ['#362924', '#3d3538', '#4b4448'], dict(look='glaze')),
                               (('Clock',), ['#fbf0d4'], dict(still=True)), (('Clock',), ['#36567e'], dict(NAVY, by=where(lambda p: fade(p[:, 1], -0.12, -0.08), NAVY['by']))),
                               (None, ['#36567e'], NAVY), (None, ['#a9b1bb', '#828b97'], STEEL), (None, None, BRASS)], more=bellmecha_more)


# ---- snow and ice -----------------------------------------------------------------------------------------------------------------

def snowman_more(c):
    rim = c.scatter(['Snow'], 26, lambda p, n: (n[:, 2] > -0.3) & (p[:, 1] > -0.22), 0.1, 4)
    fringe = [rope([(x, -0.25, 0.468, 0.0045), (x + 0.004 * ((i * 7) % 3 - 1), -0.252, 0.44 - 0.006 * (i % 3), 0.0035)], 3) for i, x in enumerate(np.linspace(-0.138, -0.05, 9))]
    leaf = [rope([(0.2 + 0.0, -0.09, 1.0, 0.004), (0.235, -0.1, 1.03, 0.02), (0.27, -0.1, 1.045, 0.003)], 4, 0.25, (0, 0, 1))] if False else []
    return merge(flakes_of(c, 'Snow', rim[:9], 0.022, '#d5ebfa', 'cloth'), {'Scarf': [sculpt(join(0, *fringe), 0.0016, '#b83d39', c.follow('Scarf'), 0.6)] + leaf})


HOW['snowman'] = dict(rules=[(('Snow', 'Snowball'), None, dict(look='cloth', k=0.03, h=0.0034, by=both_of(rough(0.005, 0.07), crumbs(0.02, 0.0018)), tint=lambda p, n, c: laid(c, '#c9dcf2', 0.5 * fade(-n[:, 2], 0.0, 0.9) + 0.25 * (noise(p / 0.05, 3) > 0.72)))),
                             (('Bucket',), None, dict(STEEL, by=both_of(dents(0.006, 0.1, 1), lambda p: -0.0022 * line_(((p[:, 2] + 0.3 * p[:, 0]) % 0.075) - 0.037, 0.004)), tint=all_of(worn('#e6ecf1', '#59636e', 0.45), lambda p, n, c: laid(c, '#a8623a', 0.55 * fade(noise(p / 0.045, 6), 0.66, 0.85))))),
                             (('Scarf',), None, dict(look='cloth', k=0.006, by=knit(0.015, 0.013, 0.003), all=True)), (('Arms',), None, TWIG),
                             (('Face',), ['#f4993d'], dict(look='cloth', by=both_of(rings(0.035, 0.0024, (0, 1, 0.2), 1.2), rough(0.0014, 0.02)), tint=lambda p, n, c: laid(c, '#c9661b', 0.4 * fade(noise(p / 0.02, 4), 0.55, 0.8)))),
                             (('Buttons', 'Face'), None, dict(look='stone', by=rough(0.003, 0.016), edge=0.3))], more=snowman_more)


def claw_marks(p, n, c):
    return laid(c, '#5b86ab', 0.35 * fade(-p[:, 2], -0.8, -0.65))


HOW['yeti'] = dict(melt=(('Body', 'Arms', 'Legs'),), rules=[(None, ['#f6fafe'], dict(look='cloth', k=0.012, h=0.0036, by=fur(0.075, 0.011, 0.0055, (0, 0.1, -1)), tint=lambda p, n, c: laid(laid(c, '#bcd3ee', 0.45 * noise(np.stack([p[:, 0] / 0.012, p[:, 1] / 0.012, p[:, 2] / 0.09], 1), 2) ** 2), '#a9c5e6', 0.4 * fade(-n[:, 2], 0.1, 0.9)))),
                          (('Head',), ['#d8c3a4'], dict(look='glaze', by=rings(0.026, 0.0032, (0.0, 0, 1), 0.5), tint=shaded(0.93, 1.16, '#fff3dc', '#8f7350', 0.55))),
                          (('Body', 'Head', 'Face', 'Arms', 'Legs'), ['#85b1d2', '#6393b8'], dict(look='skin', k=0.014, by=rough(0.0016, 0.02), tint=claw_marks)), (('Face',), None, SHINY)])


def golem_ice(p, n, c):
    c = laid(c, '#ffffff', 0.7 * cracks(p, 0.12, 7, 0.028))
    c = laid(c, '#5fb1dd', 0.4 * fade(-n[:, 2], 0.1, 0.9))
    return laid(c, '#fdfeff', 0.85 * fade(n[:, 2] + 0.35 * noise(p / 0.03, 3), 0.95, 1.12))


HOW['golem'] = dict(rules=[(None, None, dict(look='ice', k=0.004, edge=0.7, all=True, h=0.0032, smooth=2, by=rough(0.0016, 0.03), tint=golem_ice))],
                    more=lambda c: merge(*[flakes_of(c, piece, c.scatter([piece], k, lambda p, n: p[:, 1] < 0.05, 0.1, 5), 0.02, '#ffffff') for piece, k in (('Body', 5), ('Arms', 7), ('Legs', 5))]))


# ---- sweets and water ------------------------------------------------------------------------------------------------------------------

def cakeking_more(c):
    pearls = c.scatter(['Cream'], 46, lambda p, n: (n[:, 2] > 0.05) | (p[:, 1] < -0.2), 0.045, 5)
    out = {}
    follow = c.follow('Cream')
    for i, code in enumerate(('#f7a9bd', '#ffe08a', '#a8dcf0')):
        out.setdefault('Cream', []).append(sculpt(join(0, *[pebble(p, n, (0.0065, 0.0065, 0.0065), lift=0.003) for p, n in pearls[i::3]]), 0.0014, code, follow, 0.3, 'glaze'))
    beads = ring_at(c, 'Crown', 0.795, 26, y0=-0.01)
    return merge(out, studs(c, 'Crown', beads, 0.0065, '#ffe79a'))


BERRY = dict(look='glaze', by=lambda p: -0.0028 * (1 - fade(spots(p / 0.022, 2, 0.35)[0], 0.1, 0.3)), tint=lambda p, n, c: laid(c, '#ffd98a', 0.9 * (1 - fade(spots(p / 0.022, 2, 0.35)[0], 0.08, 0.17))))
HOW['cakeking'] = dict(rules=[(('Cake', 'Arms'), ['#f3ce85'], dict(look='cloth', by=both_of(crumbs(0.013, 0.0028, 1, True), rough(0.0016, 0.02)), tint=speckled('#d79c4c', 0.5, 0.016, 0.35))), (('Berries', 'Strawberry'), ['#de4146'], BERRY), (('Strawberry',), None, dict(look='cloth', by=grain(0.001, 0.008, 0.06, (1, 0.3, 0.2)))),
                              (('Cake', 'Cream', 'Arms', 'Face', 'Staff'), ['#fbf5e5', '#fdf8ed'], dict(look='glaze', k=0.012, by=rough(0.0024, 0.045), tint=lambda p, n, c: laid(c, '#f3d9c4', 0.35 * fade(-n[:, 2], 0.0, 0.9)))), (('Crown',), None, BRASS), (('Staff',), ['#efb63f'], BRASS), (None, None, SHINY)], more=cakeking_more)


def dragon_tint(p, n, c):
    back = fade(p[:, 1], -0.02, 0.12) * fade(c[:, 2] - c[:, 0], 0.15, 0.3)
    d, who = spots(p / 0.05, 6)
    return laid(laid(c, '#4f97dd', 0.4 * back), '#b9e3ff', 0.55 * (1 - fade(d, 0.12, 0.3)) * (who > 0.6) * back)


def aquadragon_more(c):
    spine = []
    form = c.form('Body', 'Head')
    for z in np.linspace(0.32, 0.86, 7):
        t = np.linspace(0.05, 0.4, 900)
        d = form(np.stack([0 * t, t, 0 * t + z], 1))
        y = t[np.nonzero(d < 0)[0][-1]]
        r = 0.02 + 0.018 * math.sin(math.pi * (z - 0.28) / 0.62)
        spine.append(rope([(0, y - 0.02, z - 0.01, r), (0, y + r * 0.8, z + r * 0.5, r * 0.7), (0, y + r * 1.9, z + r * 1.3, r * 0.12)], 4, 0.45, (0, 0.5, 1)))
    drops = c.scatter(['Head', 'Body'], 14, lambda p, n: (p[:, 1] > -0.1) & (n[:, 2] > -0.3), 0.09, 8)
    return merge({'Body': [sculpt(join(0, *spine), 0.0022, wash('#8ee5e5', (lambda p: 0.5 * fade(p[:, 1], 0.2, 0.3), '#d5fbf6')), c.follow('Body', 'Head'), 0.9, 'jelly')]}, studs(c, 'Head', drops, 0.0095, '#d8f3ff', 'jelly', 0.7, line=0.3))


HOW['aquadragon'] = dict(melt=(('Body', 'Arms', 'Legs'),), rules=[(('Body', 'Head', 'Tail'), None, dict(look='skin', k=0.026, h=0.0034, all=True, by=where(lambda p: fade(p[:, 1], -0.03, 0.1), scales(0.045, 0.0032)), tint=dragon_tint)), (('Ears',), ['#83c3f3'], dict(look='skin', k=0.008)),
                                (('Horn', 'Ears', 'Wave', 'Puddle'), None, dict(look='jelly', k=0.02, tint=lambda p, n, c: laid(c, '#ffffff', 0.4 * fade(noise(p / np.array((0.03, 0.03, 0.12)), 3), 0.62, 0.85))))], more=aquadragon_more)


# ---- the blue lantern --------------------------------------------------------------------------------------------------------------------

def washi(p, n, c):
    a = turned(p)
    q = np.stack([np.sin(a) * 60 + p[:, 2] * 90, np.cos(a) * 60, p[:, 2] * 14], 1)
    c = laid(c, '#f2fcff', 0.45 * fade(noise(q, 2), 0.72, 0.9))
    c = laid(c, '#e9ffff', 0.5 * np.exp(-((p[:, 2] - 0.3) / 0.16) ** 2) * fade(-p[:, 1], 0.0, 0.25))
    return laid(c, '#4f9fd0', 0.35 * fade(p[:, 2], 0.72, 0.88))


HOW['andon'] = dict(rules=[(('Paper',), None, dict(look='glow', h=0.0034, tone=1.5, by=rough(0.0024, 0.05), tint=washi)), (('Frame',), None, dict(WOOD, all=True, k=0.004)), (('Horns',), None, dict(look='glaze', by=rings(0.024, 0.0026, (0, 0, 1), 0.4), tint=shaded(0.72, 0.98, '#6f86d8', '#26264a', 0.5))),
                           (('Rope',), ['#c8994f', '#d8b35c'], BELL), (('Rope',), None, dict(look='cloth', k=0.004, by=lambda p: 0.0016 * np.sin((p @ np.array((1.0, 0.6, 1.4))) * 2 * math.pi / 0.011))),
                           (('Cloak',), None, dict(look='cloth', k=0.002, by=folds(0.0022, 0.035), h=0.0026)), (None, None, dict(look='glaze', k=0.01))],
                    more=lambda c: studs(c, 'Frame', [(p, n) for p, n in ring_at(c, 'Frame', 0.8, 18)], 0.0075, '#d8b35c'))


# ---- folk -----------------------------------------------------------------------------------------------------------------------------------

def oni_more(c):
    chest = [rope([(x * k, y, z, r) for x, y, z, r in ((0.02, -0.196, 0.472, 0.003), (0.07, -0.203, 0.456, 0.0045), (0.125, -0.178, 0.474, 0.003))]) for k in (1, -1)]
    studs_ = c.scatter(['Club'], 15, lambda p, n: (p[:, 2] > 0.36) & (p[:, 2] < 0.7), 0.07, 2)
    spikes = [rope([(*(p - n * 0.01), 0.017), (*(p + n * 0.012), 0.011), (*(p + n * 0.03), 0.0025)], 3) for p, n in studs_]
    return {'Club': [sculpt(join(0, *spikes), 0.0024, wash('#7f7690', (lambda p: 0 * p[:, 0], '#ffffff')), 'gripR', 0.8, 'metal')]}


HOW['oni'] = dict(melt=(('Body', 'Arms', 'Legs'),), rules=[(('Body', 'Head'), None, dict(slit=0.39, look='skin', k=0.026, h=0.0036, by=rough(0.0014, 0.05), tint=lambda p, n, c: laid(c, '#f0998a', 0.35 * fade(noise(p / 0.07, 2) + 0.4 * n[:, 2], 0.62, 0.95)))),
                         (('Shorts',), ['#9365a7'], dict(look='cloth', by=fur(0.045, 0.0085, 0.0035))), (('Shorts',), None, dict(look='cloth', k=0.004, by=lambda p: 0.0012 * np.sin((p @ np.array((1.1, 0.7, 1.3))) * 2 * math.pi / 0.012), folds=0.4, shade=0.7)),
                         (('Hair',), None, dict(look='hair', k=0.014, by=fur_from((0, 0.05, 0.76), 0.07, 0.013, 0.0028), tint=lambda p, n, c: laid(c, '#8583ad', 0.35 * fade(n[:, 2], 0.45, 1.0)))),
                         (('Horns',), None, dict(look='glaze', by=rings(0.028, 0.002, (0, 0, 1), 0.3), tint=shaded(0.84, 1.03, '#fffaf0', '#b08a58', 0.5))),
                         (('Club',), None, dict(look='stone', k=0.016, by=both_of(rough(0.004, 0.04, 0.0025), rough(0.0012, 0.012)), edge=0.3)), (('Face',), ['#302e4a'], dict(look='hair', by=grain(0.0016, 0.008, 0.08, (1, 0, 0.3)))), (('Face',), None, SHINY)], more=oni_more)


def feather(p):
    u = p @ np.array((0.8, 0, -0.6)) * 1.0
    side = np.where(p[:, 0] > 0, 1, -1) * p[:, 0] + p[:, 2] * 0.45
    return 0.0014 * np.sin(side * 2 * math.pi / 0.0085) + 0 * u


HOW['tengu'] = dict(rules=[(('Trousers',), ['#564977'], dict(CLOTH, by=folds(0.0035, 0.04, (0, 0, 1), 0.3), k=0.03)), (('Trousers',), ['#dbb17b', '#bf8f5c'], dict(WOOD, by=grain(0.0016, 0.011, 0.2, (0, 1, 0)))), (('Trousers', 'Hands', 'Head', 'Face'), ['#d7605a', '#d6625c', '#dc665e'], dict(FLESH, k=0.012, by=rough(0.0012, 0.03), tint=lambda p, n, c: laid(c, '#a8323a', 0.35 * fade(-p[:, 1], 0.25, 0.46)))),
                           (('Jacket',), ['#f7ead7'], dict(look='cloth', k=0.01, by=crumbs(0.011, 0.002))), (('Jacket', 'Sleeves'), None, dict(CLOTH, k=0.005)), (('Beard', 'Face'), None, dict(look='hair', k=0.006, by=fur(0.05, 0.007, 0.0026), tint=shaded(0.5, 0.68, '#fffaf0', '#cbb394', 0.35))),
                           (('Hat',), ['#363341', '#3f3c49'], dict(look='hair', edge=0.3, by=folds(0.0014, 0.03))), (('Hat',), None, dict(look='cloth', k=0.004)),
                           (('Wings',), None, dict(look='hair', k=0.002, all=True, h=0.0026, by=feather, edge=0.35, tint=lambda p, n, c: laid(c, '#5b6aa8', 0.45 * fade(noise(p / 0.05, 3), 0.5, 0.8)))),
                           (('Fan',), ['#7e9866'], dict(look='cloth', edge=0.4, by=lambda p: 0.0016 * np.sin(np.arctan2(p[:, 0] + 0.385, p[:, 2] - 0.36) * 30), tint=shaded(0.36, 0.58, '#b7cf8e', '#4f6b3c', 0.4))), (('Fan',), None, WOOD)])


def daruma_more(c):
    form = c.form('Doll')
    dust = c.scatter(['Doll'], 30, lambda p, n: (p[:, 1] > 0.05), 0.07, 3)
    return studs(c, 'Doll', dust, 0.0085, '#e8b04a', 'metal', 0.18, line=0)


HOW['daruma'] = dict(rules=[(('Doll',), None, dict(look='glaze', h=0.0034, by=both_of(rough(0.0036, 0.075), rough(0.0008, 0.012)), tint=lambda p, n, c: laid(laid(c, '#8a1f2a', 0.4 * fade(-p[:, 2], -0.2, -0.05) * (c[:, 0] > 2.2 * c[:, 2])), '#f07a5c', 0.3 * fade(p[:, 2], 0.75, 0.95) * (c[:, 0] > 2.2 * c[:, 2])))),
                            (('Hands',), None, dict(look='skin', by=folds(0.0016, 0.05))), (('Feet',), None, dict(look='rubber'))], more=daruma_more)


FUR_WARM = lambda light, deep, seed=2: lambda p, n, c: laid(laid(c, light, 0.38 * noise(np.stack([p[:, 0] / 0.01, p[:, 1] / 0.01, p[:, 2] / 0.07], 1), seed) ** 2), deep, 0.3 * noise(np.stack([p[:, 0] / 0.009, p[:, 1] / 0.009, p[:, 2] / 0.06], 1), seed + 3) ** 2)
HOW['tanuki'] = dict(rules=[(('Head',), ['#b98a6d', '#f3d5b2'], dict(look='cloth', k=0.012, h=0.0034, by=fur_from((0, -0.12, 0.62), 0.06, 0.0085, 0.0042), tint=FUR_WARM('#e8c39c', '#74503c'))), (('Body',), None, dict(look='cloth', k=0.012, h=0.0034, by=fur(0.065, 0.0095, 0.0042), tint=FUR_WARM('#e8c39c', '#74503c'))),
                            (('Tail',), None, dict(look='cloth', all=True, k=0.006, mix=0.004, h=0.0034, by=fur_from((0.05, 0.1, 0.0), 0.07, 0.0095, 0.0045, 2, 0.4), tint=FUR_WARM('#f0d2a8', '#5a4038'))), (('Leaf',), None, dict(look='cloth', edge=0.35, by=rough(0.0014, 0.02), tint=shaded(0.77, 0.9, '#ff9a4d', '#a82f2a', 0.4))),
                            (('Head', 'Arms', 'Feet'), ['#5f4a4a'], dict(look='cloth', by=fur(0.045, 0.008, 0.003), tint=FUR_WARM('#8f7472', '#33262a'))), (('Face',), None, SHINY)])


def kawataro_more(c):
    warts = c.scatter(['Body', 'Head'], 26, lambda p, n: (p[:, 1] > -0.06) & (p[:, 2] < 0.75), 0.06, 4)
    drops = c.scatter(['Head'], 7, lambda p, n: (p[:, 1] < 0) & (p[:, 2] > 0.68), 0.08, 9)
    weed = []
    for i, (a, z) in enumerate(((0.9, 0.9), (-1.2, 0.9), (2.4, 0.9))):
        x, y = 0.2 * math.sin(a), -0.17 * math.cos(a)
        weed.append(rope([(x, y, z + 0.035, 0.007), (x * 1.18, y * 1.18, z + 0.01, 0.0095), (x * 1.3, y * 1.3, z - 0.07, 0.0085), (x * 1.27, y * 1.3, z - 0.13, 0.003)], 5, 0.4, (1, 0, 0)))
    return merge(studs(c, 'Body', warts, 0.0095, '#8aa05c', 'skin', 0.35, line=0), studs(c, 'Head', drops, 0.008, '#d3efff', 'jelly', 0.7, line=0.3), {'Leaves': [sculpt(join(0, *weed), 0.0022, '#4f7a3f', c.follow('Bowl'), 0.8, 'rubber')]})


HOW['kawataro'] = dict(melt=(('Body', 'Arms', 'Legs'),), rules=[(('Body', 'Head'), None, dict(look='rubber', k=0.022, h=0.0034, by=both_of(rough(0.0018, 0.03), where(lambda p: fade(ax(p), 0.27, 0.33) * fade(-p[:, 2], -0.55, -0.4), scales(0.03, 0.0016))), tint=lambda p, n, c: laid(c, '#6d8a48', 0.45 * fade(noise(p / 0.045, 2) + 0.35 * fade(p[:, 1], -0.05, 0.1), 0.62, 0.9) * (c[:, 1] < 0.6)))),
                              (('Beak',), None, dict(look='glaze', k=0.004, tint=shaded(0.6, 0.7, '#ffd47c', '#b9772a', 0.35))), (('Leaves',), None, dict(look='cloth', k=0.002, by=both_of(rough(0.0016, 0.014), lambda p: 0.001 * np.sin(turned(p) * 90)), tint=shaded(0.75, 0.9, '#94ad72', '#3f5a34', 0.35))),
                              (('Bowl',), None, dict(look='glaze', k=0.006, by=rings(0.018, 0.0012))), (('Shell',), ['#5e7550'], dict(look='glaze', k=0.004, by=rough(0.0034, 0.035), tint=lambda p, n, c: laid(c, '#93a567', 0.4 * fade(noise(p / 0.04, 5), 0.55, 0.85)))),
                              (('Shell',), None, dict(look='glaze', by=rough(0.002, 0.03))), (('Sash',), None, dict(CLOTH, k=0.008))], more=kawataro_more)


# ---- beasts ----------------------------------------------------------------------------------------------------------------------------------------

NIGHT = FUR_WARM('#7f77a0', '#2b2536')
HOW['nekomata'] = dict(rules=[(('Body', 'Legs', 'Arms'), None, dict(look='cloth', k=0.01, h=0.0032, by=fur(0.05, 0.008, 0.0036), tint=NIGHT)), (('Head', 'Ears'), None, dict(look='cloth', k=0.01, by=fur_from((0, -0.05, 0.66), 0.045, 0.007, 0.0024), tint=NIGHT)),
                              (('Hair',), None, dict(look='hair', k=0.005, h=0.0028, by=fur_from((0, 0.03, 0.88), 0.16, 0.0085, 0.0028, 1), tint=lambda p, n, c: laid(c, '#a79fd0', 0.35 * np.exp(-((p[:, 2] - 0.86) / 0.022) ** 2)))),
                              (('Tails',), None, dict(look='cloth', k=0.008, all=True, mix=0.005, h=0.0032, by=fur_from((0, 0.2, -0.05), 0.075, 0.009, 0.005, 4, 0.45), tint=NIGHT)), (('Scarf',), None, dict(CLOTH, by=both_of(folds(0.0032, 0.04), lambda p: 0.0007 * np.sin(p[:, 0] * 900) * np.sin(p[:, 2] * 900)), k=0.012)), (('Bell',), None, BELL)])

HOW['yukionna'] = dict(rules=[(('Robe',), ['#c2cee5'], dict(CLOTH, h=0.0032, by=lambda p: 0.0035 * (1.2 + np.cos(11 * turned(p) + 0.7)) * fade(-p[:, 2], -0.44, -0.24) + folds(0.0016, 0.05)(p), tint=lambda p, n, c: laid(c, '#ffffff', 0.55 * (1 - fade(spots(p / 0.05, 3)[0], 0.05, 0.13)) * (spots(p / 0.05, 3)[1] > 0.5)))),
                              (('Robe', 'Boots'), ['#f8f7fb'], dict(look='cloth', k=0.008, by=crumbs(0.019, 0.0034), h=0.0026, folds=0.35, shade=0.6)), (('Robe', 'Bow'), None, dict(CLOTH, k=0.004)), (('Sleeves',), None, dict(CLOTH, k=0.004, by=folds(0.0034, 0.045, (0.7, 0, -0.7)))), (('Hands', 'Head'), None, dict(look='skin', k=0.012)), (('Boots',), None, dict(look='cloth', k=0.014, by=folds(0.0022, 0.04))),
                              (('Hair',), ['#d8d4e4'], dict(look='hair', k=0.006, h=0.0026, by=fur_from((0, 0.02, 0.93), 0.2, 0.0075, 0.003, 1), tint=lambda p, n, c: laid(laid(c, '#ffffff', 0.45 * np.exp(-((p[:, 2] - 0.9 - 0.01 * np.sin(12 * turned(p))) / 0.02) ** 2)), '#a9a6d0', 0.3 * fade(-p[:, 2], -0.8, -0.62)))), (('Hair',), None, dict(look='hair', k=0.001))],
                       more=lambda c: flakes_of(c, 'Robe', c.scatter(['Robe'], 12, lambda p, n: (p[:, 2] < 0.36) & (p[:, 2] > 0.2) & (np.abs(n[:, 2]) < 0.5), 0.075, 6), 0.017, '#ffffff', 'cloth'))

SNOWY = FUR_WARM('#ffffff', '#d9b98f')
HOW['kyubi'] = dict(rules=[(('Body',), None, dict(look='cloth', k=0.01, h=0.0032, by=fur(0.06, 0.011, 0.0024, (0, 0.2, -1)), tint=SNOWY)), (('Head',), None, dict(look='cloth', k=0.01, h=0.003, by=fur_from((0, -0.2, 0.6), 0.06, 0.011, 0.0017), tint=SNOWY)), (('Face',), None, SHINY),
                           (('Cords',), ['#d8b35c'], BELL), (('Cords',), None, dict(look='cloth', k=0.004, by=lambda p: 0.0012 * np.sin((p @ np.array((1.1, 0.7, 1.3))) * 2 * math.pi / 0.012), folds=0.4, shade=0.7)),
                           (('Tails',), ['#f9eedb'], dict(look='cloth', k=0.002, h=0.0034, by=fur_from((0, 0.36, 0.1), 0.085, 0.0095, 0.005, 3, 0.45), tint=SNOWY)), (('Tails',), None, dict(look='cloth', k=0.002, h=0.0034, by=fur_from((0, 0.36, 0.1), 0.085, 0.0095, 0.005, 3, 0.45), tint=FUR_WARM('#f2856a', '#a02c34')))])


def mossy(p, n, c):
    c = laid(c, '#8a8794', 0.4 * fade(noise(p / 0.03, 3), 0.62, 0.8))
    return laid(c, '#8fa267', 0.75 * fade(noise(p / 0.07, 8) + 0.3 * n[:, 2] + 0.35 * fade(-p[:, 2], -0.25, -0.02), 0.92, 1.12))


STONE = dict(look='stone', k=0.012, h=0.0034, by=both_of(rough(0.0036, 0.04, 0.003), rough(0.0012, 0.011)), edge=0.25, tint=mossy)
CLAY = lambda light, deep: dict(look='glaze', k=0.012, h=0.0034, by=rough(0.0026, 0.04), edge=0.2, tint=lambda p, n, c: laid(laid(c, light, 0.4 * fade(noise(p / 0.05, 2), 0.55, 0.85)), deep, 0.45 * cracks(p, 0.055, 4, 0.03)))
HOW['komainu'] = dict(rules=[(('Body', 'Head', 'Mane', 'Tail', 'Face'), None, STONE), (('Bib',), None, dict(CLOTH, by=folds(0.0024, 0.04), k=0.004)), (('Bell',), None, BELL)])
HOW['shisa'] = dict(rules=[(('Body', 'Head', 'Tail'), None, CLAY('#f0bd8c', '#8a4a2c')), (('Mane',), None, CLAY('#ef9a86', '#8f3630')), (('Bib',), None, dict(CLOTH, by=folds(0.0024, 0.04), k=0.004)), (None, None, SHINY)])


# ---- food ------------------------------------------------------------------------------------------------------------------------------------------

def takoyaki_more(c):
    out = []
    for i, (p, n) in enumerate(c.scatter(['Sauce'], 13, lambda p, n: (n[:, 2] > 0.35) & (p[:, 2] < 0.95), 0.13, 11)):
        m, s = upright(n, i * 1.3), 0.045 + 0.02 * ((i * 0.37) % 1)
        line = [p + m[:, 0] * s * t + n * (0.012 + 0.03 * abs(t) ** 1.5 * (1 if (i + (t > 0)) % 2 else 0.35)) for t in (-1, -0.4, 0.2, 0.8)]
        out.append(rope([(*q, w) for q, w in zip(line, (0.008, 0.021, 0.023, 0.007))], 6, 0.1, tuple(m[:, 1] + n * 0.35)))
    return {'Sauce': [sculpt(swell(join(0, *out), 0.0006), 0.0021, wash('#e8b48c', (lambda p: 0.7 * fade(noise(p / np.array((0.02, 0.02, 0.02)), 2), 0.4, 0.8), '#f8dcc0')), c.follow('Sauce'), 0.5, 'skin', folds=0.4)]}


HOW['takoyaki'] = dict(rules=[(('Ball',), None, dict(look='cloth', h=0.0034, by=both_of(rough(0.004, 0.05), crumbs(0.016, 0.0018, 2, True)), tint=lambda p, n, c: laid(laid(c, '#b5702c', 0.6 * fade(noise(p / 0.06, 3) + 0.5 * noise(p / 0.02, 4), 0.85, 1.15)), '#ffe0a0', 0.35 * fade(noise(p / 0.05, 9), 0.6, 0.85)))),
                              (('Sauce',), ['#506c41'], dict(look='cloth', by=rough(0.0012, 0.01), h=0.0019)), (('Sauce',), None, dict(look='glaze', k=0.01, by=rough(0.0024, 0.05))), (('Pick',), None, dict(WOOD, by=grain(0.0012, 0.008, 0.15, (0.4, 0, 1)))),
                              (('Arms',), None, dict(look='glaze', k=0.006, h=0.003, by=rough(0.0018, 0.03), tint=speckled('#b84a52', 0.45, 0.02, 0.4)))], more=takoyaki_more)

HOW['tokkuri'] = dict(rules=[(('Bottle',), None, dict(look='glaze', h=0.0034, by=both_of(rings(0.026, 0.0011, (0, 0, 1), 0.6), rough(0.0018, 0.06)), tint=all_of(speckled('#a8825c', 0.55, 0.026, 0.3), lambda p, n, c: laid(c, '#c9a987', 0.35 * cracks(p, 0.06, 6, 0.02) * (c.min(1) > 0.4))))),
                             (('Cord',), None, dict(look='cloth', k=0.004, by=lambda p: 0.0016 * np.sin((p @ np.array((1.0, 0.7, 1.4))) * 2 * math.pi / 0.0105))), (('Feet',), None, dict(look='glaze'))],
                      more=lambda c: {'Bottle': [sculpt(join(0.008, *[rope([(x, y, z, r) for x, y, z, r in ((dx, -0.03 + dy, 0.985, 0.006), (dx + 0.01, -0.03 + dy, 1.03, 0.0095), (dx - 0.012, -0.03 + dy, 1.075, 0.011), (dx + 0.006, -0.03 + dy, 1.12, 0.008), (dx - 0.004, -0.03 + dy, 1.15, 0.0025))]) for dx, dy in ((-0.055, 0.01), (0.0, 0.05), (0.055, 0.0))]), 0.0024, '#fffaf4', 'spine', 0.35, 'glow')]})


def ridges(p):
    a = turned(p)
    q = np.stack([np.sin(a) * 5.5, np.cos(a) * 5.5, p[:, 2] * 1.6], 1)
    return 0.009 * (np.abs(2 * noise(q, 3) - 1) - 0.45) * fade(p[:, 2], 0.12, 0.3) * fade(np.abs(a), 0.75, 1.1)


def fuji_more(c):
    trees, follow = [], c.follow('Mountain')
    for i, (p, n) in enumerate(c.scatter(['Mountain'], 22, lambda p, n: (p[:, 2] > 0.17) & (p[:, 2] < 0.3) & (np.abs(turned(p)) > 0.95), 0.07, 5)):
        s = 0.75 + 0.5 * ((i * 0.618) % 1)
        q = p + n * 0.006
        trees.append(join(0.004, *[rope([(*(q + np.array((0, 0, z)) * s), r * s), (*(q + np.array((0, 0, z + 0.035)) * s), 0.003)], 0) for z, r in ((0.0, 0.026), (0.024, 0.021), (0.046, 0.015))]))
    return {'Mountain': [sculpt(join(0, *trees), 0.0026, wash('#4f7a62', (lambda p: 0 * p[:, 0], '#ffffff')), follow, 0.7)]}


HOW['fuji'] = dict(rules=[(('Mountain',), None, dict(look='cloth', h=0.0036, by=both_of(ridges, rough(0.0022, 0.03)), tint=lambda p, n, c: laid(c, '#97a3d6', 0.4 * fade(noise(p / 0.04, 4), 0.6, 0.85)))), (('Snow',), None, dict(look='cloth', h=0.0034, by=both_of(ridges, crumbs(0.018, 0.0018)), tint=lambda p, n, c: laid(c, '#c5d3ee', 0.45 * fade(-n[:, 2] + 0.5 * noise(p / 0.05, 5), 0.0, 0.6)))),
                          (('Cloud',), None, dict(look='cloth', k=0.02, by=rough(0.004, 0.05), tint=shaded(0.15, 0.42, '#f1e6f8', '#a894bd', 0.4))), (None, None, dict(look='cloth', k=0.02, by=rough(0.0018, 0.03)))], more=fuji_more)


def ramen_more(c):
    corn, follow = [], c.follow('Noodles')
    pts = c.scatter(['Noodles'], 17, lambda p, n: (n[:, 2] > 0.5) & (p[:, 2] > 0.6), 0.055, 7)
    corn = [pebble(p, n, (0.014, 0.0115, 0.0105), i, 0.004, 2.6) for i, (p, n) in enumerate(pts)]
    steam = [rope([(x, y, 0.93, 0.004), (x + 0.02, y, 0.99, 0.012), (x - 0.02, y, 1.06, 0.015), (x + 0.015, y, 1.13, 0.01), (x, y, 1.18, 0.002)], 6) for x, y in ((-0.02, -0.1), (0.08, -0.06))]
    return {'Topping': [sculpt(join(0, *corn), 0.0021, wash('#ffd24d', (lambda p: 0 * p[:, 0], '#ffffff')), follow, 0.6, 'glaze')], 'Noodles': [sculpt(join(0.004, *steam), 0.0026, '#fffaf2', 'top', 0.25, 'glow')]}


HOW['ramen'] = dict(rules=[(('Bowl',), None, dict(look='glaze', h=0.0034, by=rough(0.0014, 0.06), tint=lambda p, n, c: laid(c, '#46507f', 0.3 * fade(noise(p / 0.05, 3), 0.6, 0.85) * (c[:, 0] < 0.4)))), (('Noodles',), None, dict(look='glaze', k=0.002, h=0.0026, tint=lambda p, n, c: laid(c, '#d79a45', 0.35 * fade(noise(p / 0.03, 4), 0.6, 0.85)))),
                           (('Topping',), ['#48584d'], dict(look='cloth', edge=0.3, by=both_of(rough(0.0018, 0.012), grain(0.0012, 0.009, 0.05)))), (('Topping',), ['#8e4642', '#f3dbb4'], dict(look='glaze', by=grain(0.001, 0.01, 0.2, (0.3, 0, 1)))), (None, None, dict(look='glaze', k=0.008))], more=ramen_more)


def baked(p, n, c):
    c = laid(c, '#a85f1e', 0.62 * fade(noise(p / 0.07, 2) + 0.45 * noise(p / 0.022, 3), 0.8, 1.12))
    c = laid(c, '#ffd98c', 0.35 * fade(noise(p / 0.06, 7), 0.58, 0.85))
    return laid(c, '#8f4d18', 0.35 * fade(np.abs(p[:, 2] - 0.46), 0.3, 0.42))


HOW['taiyaki'] = dict(rules=[(('Fish', 'Fins', 'Lips', 'Feet'), None, dict(look='glaze', k=0.012, h=0.0034, by=both_of(rough(0.0026, 0.045), crumbs(0.013, 0.0013, 3, True)), tint=baked)), (('Beans',), None, dict(look='glaze', k=0.004, by=folds(0.0014, 0.012), tint=shaded(0.6, 0.9, '#a85c58', '#4a1f26', 0.4)))])


def rice(p):
    """Grain by grain: long soft kernels lying every which way."""
    best = np.full(len(p), 9.0)
    for seed, flow in ((1, (1, 0.2, 0.5)), (5, (-0.6, 0.3, 1)), (9, (0.2, -0.2, 1))):
        u, v, w = frame(flow)
        best = np.minimum(best, spots(np.stack([p @ u / 0.03, p @ v / 0.03, p @ w / 0.055], 1), seed)[0])
    return 0.0075 * (1 - fade(best, 0.0, 0.62)) - 0.004


def onigiri_more(c):
    seeds = c.scatter(['Rice'], 26, lambda p, n: (p[:, 2] > 0.62) & (n[:, 2] > 0.1), 0.05, 5)
    form = join(0, *[pebble(p, n, (0.006, 0.011, 0.0055), i * 1.9, 0.003) for i, (p, n) in enumerate(seeds)])
    return {'Rice': [sculpt(form, 0.0014, '#4a3a38', c.follow('Rice'), 0.3, 'glaze')]}


HOW['onigiri'] = dict(rules=[(('Rice',), None, dict(look='glaze', k=0.004, h=0.0034, by=where(lambda p: 1 - 0.9 * fade(-p[:, 1], 0.12, 0.2) * (1 - fade(ax(p), 0.17, 0.26)) * (1 - fade(p[:, 2], 0.68, 0.76)), rice), tint=lambda p, n, c: laid(c, '#e6cdb0', 0.3 * fade(noise(p / 0.04, 3), 0.6, 0.85)))),
                             (('Nori',), None, dict(look='cloth', h=0.0034, by=both_of(rough(0.0026, 0.02), grain(0.0022, 0.012, 0.08)), tint=all_of(speckled('#7f9564', 0.6, 0.02, 0.35), lambda p, n, c: laid(c, '#202a22', 0.4 * fade(noise(p / 0.03, 6), 0.55, 0.8))))),
                             (('Plum',), None, dict(look='glaze', k=0.012, by=folds(0.0045, 0.03))), (('Arms', 'Feet'), None, dict(look='glaze', k=0.014, by=lambda p: 0.55 * rice(p)))], more=onigiri_more)


def build(name):
    start = time.time()
    soft.track(f'{name}-ver02', 'monsters')
    how = dict(HOW.get(name, {}))
    more, sleeve = how.pop('more', None), how.pop('sleeve', 0)  # `sleeve`: metres from the shoulder; the arm above would come through the cloth
    c = Creature(MOULDS[name], **how)
    skins = c.build()
    if more:
        for piece, extra in more(c).items():
            skins.setdefault(piece, []).extend(extra)
    for s in skins['Arms'] if sleeve else ():
        soft.only(s, arm_way(np.asarray(s.pts)) > sleeve)
    info = figure(c, skins, c.recipe['title'] + ', ver02').save()
    print('BUILT', info['name'], 'size', *info['size'], 'triangles', info['triangles'], 'seconds', round(time.time() - start))


if __name__ == '__main__':
    for name in sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else BOSSES:
        build(name)
