# Author: Vu Le Minh
"""The ordinary visitors, ver02: melted out of their first models like the bosses.
blender --background --python art3d/scripts/monsters_ver02.py -- dog jelly ..."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.dont_write_bytecode = True
import bosses_ver02  # noqa: E402
import kit  # noqa: E402
import melt  # noqa: E402
import monsters  # noqa: E402
import monsters_rain  # noqa: E402
import people  # noqa: E402
import soft  # noqa: E402
from soft_people import badge  # noqa: E402
from bosses_ver02 import *  # noqa: E402,F403
from bosses_ver02 import BOSSES, HOW, MOULDS, build, line_  # noqa: E402
from melt import *  # noqa: E402,F403
from soft import bump, egg, flat_shape, join, keep, rope, sculpt, skin_of, swell, wash  # noqa: E402

VISITORS = ('dog cat thief dizzy thug alien zombie jelly balloon balloon-blue balloon-green balloon-yellow balloon-purple '
            'frostling imp fox penguin spirit bear '
            'pencil eraser notebook chalkboard schoolbag paperplane gluestick scissors setsquare painttube '
            'donut croissant cupcake lollipop cookie macaron gummybear waffle pudding cottoncandy '
            'kappa rainboy terubozu kasa toad amabie sawagani umibozu namazu shizuku '
            'chochin getas nurikabe azuki moonface karakasa hinotama kitsunebi kodama yatai').split()
melt.Creature.welds = True


class _Person:
    """The mould of a visitor with the body of a person."""

    def __init__(self, name, title, make):
        def build_():
            m = make()
            return m.pieces, m.bones, m.clips, None
        self.recipe = {'name': name, 'title': title, 'build': build_, 'size': 1.0, 'glass': False}


for name_, title_ in (('thief', 'Masked thief'), ('dizzy', 'Dizzy man'), ('thug', 'Tough guy'), ('zombie', 'Sleepy zombie')):
    MOULDS[name_] = _Person(name_, title_, monsters.MODELS[name_])


# ---- the dizzy man and his big bottle of sake --------------------------------------------------------------------------

BOTTLE, SEAL, CORD = '#3f7d56', '#c23b35', '#d9b36a'
SAKE = [[(0.06, 0.93), (0.2, 0.82)], [(0.0, 0.66), (0.14, 0.56)], [(0.02, 0.06), (0.1, 0.2), (0.22, 0.42)],  # the three drops of water
        [(0.3, 0.93), (1.0, 0.93)], [(0.36, 0.7), (0.36, 0.03)], [(0.36, 0.7), (0.95, 0.7), (0.95, 0.03)], [(0.55, 0.93), (0.54, 0.62), (0.45, 0.42)], [(0.76, 0.93), (0.76, 0.5), (0.86, 0.46)],
        [(0.36, 0.28), (0.95, 0.28)], [(0.36, 0.07), (0.95, 0.07)]]


def sake_bottle():
    """As long as his leg, held by the neck. The label says sake."""
    x, y, z = -people.PALM[0], people.PALM[1], people.PALM[2]
    ring = lambda *rows: [(z + h, x, y, w, w) for h, w in rows]
    kit_ = dict(bone='gripR', seg=40)
    parts = [monsters.loft(ring((-0.395, 0.066), (-0.388, 0.078), (-0.37, 0.083), (-0.2, 0.083), (-0.165, 0.08), (-0.13, 0.066), (-0.1, 0.045), (-0.075, 0.031), (-0.05, 0.026), (0.06, 0.0235), (0.075, 0.024)), BOTTLE, **kit_),
             monsters.loft(ring((0.07, 0.024), (0.073, 0.0305), (0.092, 0.0305), (0.096, 0.026)), '#2c5a3e', **kit_),
             monsters.loft(ring((-0.36, 0.081), (-0.359, 0.0862), (-0.196, 0.0862), (-0.195, 0.081)), '#f8efd9', **kit_)]
    parts += [monsters.loft(ring((h, 0.082), (h + 0.001, 0.0878), (h + 0.013, 0.0878), (h + 0.014, 0.082)), SEAL, **kit_) for h in (-0.362, -0.207)]
    parts += [kit.hoop((x, y, z + h), 0.0275 + w, 0.0062, CORD, 'gripR', seg=28) for h, w in ((-0.061, 0.002), (-0.05, 0.0), (-0.072, 0.0055))]
    parts += [kit.tube([(x + 0.008 * k, y - 0.036, z - 0.064, 0.005), (x + 0.016 * k, y - 0.055, z - 0.095, 0.005), (x + 0.02 * k, y - 0.076, z - 0.13, 0.0065)], CORD, 'gripR', 10, steps=4) for k in (1, -1)]

    def around(u, v, w, r=0.0868):  # paper as wide as the front of the bottle
        a = u / 0.083
        return x + r * math.sin(a), y - r * math.cos(a), z + v, w
    size = 0.098
    for stroke in SAKE:
        fine = soft.curve([(*q, 0.0) for q in stroke], 6)
        parts.append(kit.tube([around((u - 0.5) * size, -0.329 + v * size, 0.0052 if len(stroke) > 2 else 0.0058) for u, v, _ in fine], '#2b2421', 'gripR', 8, steps=0, outline=0))
    parts += [monsters.blob((x + dx, y + dy, z + h), (w, w, w * 1.35), '#cfeaf6', 'gripR', seg=14, rows=10, outline=0.6) for dx, dy, h, w in ((0.012, -0.008, 0.125, 0.0085), (-0.022, 0.0, 0.142, 0.0065), (0.02, 0.012, 0.165, 0.0055))]
    return parts


def short_back(color=people.HAIR):
    """Short hair that ends in a clean line: from below the ears it runs down to a soft point in the neck, with skin under it."""
    def tuck(x, y, z):
        front = 0.86 + 0.14 * fade(y, -0.045, 0.0) if z < 0.965 else 1.0
        low = 0.768 + 0.052 * fade(abs(x), 0.03, 0.15) + 0.03 * fade(-y, -0.06, 0.02)
        s = front * (1 - 0.17 * fade(low - z, -0.006, 0.012))
        return x * s, y * s, max(z, 0.735)
    return people.blob((0, 0.004, 0.885), [a * b for a, b in zip(people.FACE, (1.08, 1.11, 1.1))], color, 'head', people.FP, 64, 56).bend(tuck)


def dizzy_man():
    pieces = monsters.dizzy_()
    n = len(monsters.shirt('#a5cdec')) + 1  # behind the shirt and its hem lie the two wings of the collar and its ring
    pieces['Shirt'] = pieces['Shirt'][:n] + pieces['Shirt'][n + 3:]
    pieces['Hair'] = [short_back()] + pieces['Hair'][1:]
    del pieces['Neck']
    pieces['Tie'] += [people.on_chest([(0.004 * k, 0.664, 0.006), (0.024 * k, 0.688, 0.007), (0.04 * k, 0.708, 0.007)], '#c0474f', flat=0.5, outline=0.7, lift=0.008) for k in (1, -1)]
    pieces['Bottle'] = sake_bottle()
    return pieces


def open_collar(c):
    """The skin of the neck in the open shirt, and a collar that goes all the way round and turns down into two wings."""
    form = c.form('Shirt')
    skin = keep(0.002, swell(form, 0.0028), flat_shape([(-0.06, 0.8), (0.06, 0.8), (0.044, 0.7), (0.0, 0.628), (-0.044, 0.7)]), lambda p: p[:, 1] - 0.02, lambda p: 0.6 - p[:, 2])
    skin.lo, skin.hi = np.array((-0.065, skin.lo[1], 0.62)), np.array((0.065, 0.03, skin.hi[2]))
    both_ = lambda half: flat_shape(half + [(-x, z) for x, z in reversed(half)])
    behind = both_([(0.0, 0.8), (0.1, 0.8), (0.103, 0.697), (0.095, 0.682), (0.06, 0.673), (0.0, 0.67)])
    wing = flat_shape([(0.062, 0.8), (0.101, 0.8), (0.103, 0.685), (0.068, 0.618), (0.014, 0.636), (0.052, 0.72)])  # in front, on the left and on the right

    def cut_(p):
        front = wing(np.stack([ax(p), p[:, 1], p[:, 2]], 1))
        return np.where(p[:, 1] < 0, front, behind(p))
    calm = join(0, *[l.plain for l in c.lumps if l.piece == 'Shirt'])  # without the folds of the cloth
    band = keep(0.004, skin_of(calm, -0.004, 0.0108), cut_, lambda p: 0.6 - p[:, 2])
    band = swell(band, lambda p: -0.0011 * bump(cut_(p), -0.0065, 0.0015))
    top = rope([(0.074 * math.sin(a), -0.068 * math.cos(a), 0.712 - 0.006 * math.cos(a), 0.0115) for a in np.linspace(0.8, math.tau - 0.8, 20)], 3)
    cloth = sculpt(join(0.005, band, top), 0.0024, wash('#b4d7f3', (lambda p: 0.5 * fade(p[:, 2], 0.69, 0.72), '#d6eafa')), 'spine', 1.0, share=0.4)
    return {'Neck': [sculpt(skin, 0.002, wash(people.SKIN), 'spine', 0, look='skin')], 'Collar': [cloth]}


def tipsy(base, much, beat=1):
    """The bottle swings after the hand."""
    def pose(t):
        out = base(t)
        out['gripR'] = {'look': (0.12 * math.cos(beat * math.tau * t), 0.1 + much * math.sin(beat * math.tau * t - 0.7), 0)}
        return out
    return pose


REST, BACK, FRONT = (-0.85, -0.35, 0.05), (-0.85, 0.15, -0.2), (-0.25, -0.95, 0.2)
TIPSY = [('idle', 90, tipsy(monsters.stagger(people.idle, 0.12), 0.16)), ('walk', 32, tipsy(monsters.stagger(people.walk, 0.24), 0.28)),
         ('attack', 30, monsters.strike(REST, BACK, FRONT, (0, 0.1, 0), (1.2, 0, 0), (-1.5, 0, 0))), ('hurt', 24, monsters_rain.held(monsters.hurt, R=((-0.8, -0.2, 0.3), (-0.3, 0.35, 0))))]
MOULDS['dizzy'] = _Person('dizzy', 'Dizzy man', monsters.visitor('dizzy', 'Dizzy man', dizzy_man, people.Build(size=1.08, **monsters.KID_SIZE), TIPSY))
MOULDS['rainboy'] = _Person('rainboy', 'Rain boy', lambda: people.person('rainboy', 'Rain boy', *monsters_rain.rainboy()))


# ---- stuffs --------------------------------------------------------------------------------------------------------------

def coat(light, deep, flow=(0, 0.35, -1), long=0.062, deepness=0.0021, wide=0.011, **more):
    return dict(look='cloth', k=0.012, h=0.0032, by=fur(long, wide, deepness, flow), tint=FUR_WARM(light, deep), **more)


def combed(center, light, deep, long=0.06, deepness=0.0016, wide=0.0105, **more):
    return dict(look='cloth', k=0.012, h=0.003, by=fur_from(center, long, wide, deepness), tint=FUR_WARM(light, deep), **more)


def blotched(code, much=0.35, size=0.05, seed=3):
    return lambda p, n, c: laid(c, code, much * fade(noise(p / size, seed), 0.56, 0.85))


def gel(light, deep, high=0.3):
    """Clear sweets and water: light shines through at the rim, deeper below, with a few bubbles."""
    def tint(p, n, c):
        c = laid(c, light, 0.35 * (1 - fade(np.abs(n[:, 1]), 0.0, 0.65)) + 0.18 * fade(n[:, 2], 0.2, 1.0))
        d, who = spots(p / 0.06, 8)
        c = laid(c, light, 0.4 * (1 - fade(np.abs(d - 0.17 - 0.1 * who), 0.0, 0.055)) * (who > 0.6))
        return laid(c, deep, 0.32 * fade(-p[:, 2], -high, -0.02))
    return dict(look='jelly', k=0.022, h=0.0034, tint=tint, tone=0.6, folds=0.6)


def weave(size=0.007, deep=0.0011):
    """Threads over and under each other."""
    def by(p):
        a, b = (p[:, 0] + p[:, 1] * 0.6) * math.pi / size, (p[:, 2] + p[:, 1] * 0.25) * math.pi / size
        return deep * np.sin(a) * np.sin(b)
    return by


def straw(y0=0.04, step=0.02, strands=40):
    """A plaited hat around an upright axis."""
    def by(p):
        a, r = turned(p, 0.0, y0), np.hypot(p[:, 0], p[:, 1] - y0) + 0.35 * p[:, 2]
        return 0.0021 * np.sin(strands * a + math.pi * np.floor(r / step)) * np.abs(np.sin(math.pi * r / step)) ** 0.7
    return dict(look='cloth', k=0.004, edge=0.3, h=0.0028, by=by, tint=all_of(blotched('#8f6a34', 0.35, 0.05), speckled('#f3dca0', 0.4, 0.02, 0.35)))


def twisted(step=0.0115, deep=0.0014, **more):
    return dict(look='cloth', k=0.004, by=lambda p: deep * np.sin((p @ np.array((1.0, 0.65, 1.35))) * 2 * math.pi / step), folds=0.5, shade=0.75, **more)


def rubbery(light, code='#ffffff'):
    return dict(look='rubber', k=0.014, by=rough(0.0009, 0.02), tint=shaded(0.1, 0.45, light, '#1d1f2a', 0.18))


LIMBS = dict(look='skin', k=0.016, by=rough(0.0009, 0.03))
SKIN = dict(look='skin', k=0.018)
PLASTIC = dict(look='glaze', edge=0.35, k=0.004)
PAPER = dict(look='cloth', k=0.002, edge=0.4, by=rough(0.0007, 0.012), tone=0.7)
WOOL = dict(look='cloth', k=0.006, by=knit(0.0145, 0.0125, 0.0028), all=True)
PUFF = dict(look='cloth', k=0.012, by=crumbs(0.012, 0.0042), h=0.0024, folds=0.5)
DROPS = dict(look='jelly', k=0.01, tint=lambda p, n, c: laid(c, '#ffffff', 0.45 * fade(n[:, 2] - 0.4 * n[:, 1], 0.6, 1.2)))
LEAFY = dict(look='cloth', k=0.002, edge=0.35, by=rough(0.0014, 0.012), tint=blotched('#b9d27a', 0.4, 0.035))
FUZZ = dict(look='cloth', by=rough(0.0012, 0.012), k=0.01)
HAIRY = lambda center=(0, 0.02, 0.98): dict(look='hair', k=0.005, h=0.0026, by=fur_from(center, 0.16, 0.0105, 0.0017, 1), tint=lambda p, n, c: laid(c, '#7a6a78', 0.3 * fade(n[:, 2] - 0.3 * n[:, 1], 0.55, 1.1)))
FOOD = lambda look='cloth', size=0.012, deep=0.0022: dict(look=look, k=0.012, h=0.003, by=both_of(crumbs(size, deep, 1, True), rough(0.0018, 0.03)), tint=lambda p, n, c: toasted(p, n, c))


def toasted(p, n, c):
    c = laid(c, '#b5702c', 0.4 * fade(noise(p / 0.075, 2) + 0.35 * noise(p / 0.024, 3), 0.75, 1.15))
    return laid(c, '#ffdf9e', 0.35 * fade(noise(p / 0.06, 7), 0.55, 0.85))


def crumbs_on(c, piece, count, colors, size=(0.0065, 0.017, 0.006), pick=None, apart=0.045, seed=4, look='glaze', line=0.35, lift=0.002, power=2.4):
    """Little things strewn over a piece, a few of every colour."""
    out, follow = [], c.follow(piece)
    at = c.scatter([piece], count, pick, apart, seed)
    for k, code in enumerate(colors):
        some = [pebble(p, n, size, i * 2.4 + k, lift, power) for i, (p, n) in enumerate(at) if i % len(colors) == k]
        if some:
            out.append(sculpt(join(0, *some), 0.0015, code, follow, line, look, folds=0.5, share=0.35))
    return {piece: out}


def freckles(c, piece, count, code, r=(0.006, 0.013), pick=None, apart=0.055, look='skin', high=0.3, seed=5, line=0.0):
    at = c.scatter([piece], count, pick, apart, seed)
    form = join(0, *[pebble(p, n, (q, q, q * high)) for i, (p, n) in enumerate(at) for q in [r[0] + (r[1] - r[0]) * ((i * 0.618) % 1)]])
    return {piece: [sculpt(form, 0.0017, code, c.follow(piece), line, look, folds=0.4, share=0.35)]}


def stitches(c, piece, points, code, r=0.0024, long=0.011, look='cloth'):
    """A seam along points in front of a piece (x, z), laid on its surface."""
    form, out = c.form(piece), []
    way = np.linspace(-0.6, 0.1, 1400)

    def on(x, z):
        d = form(np.stack([0 * way + x, way, 0 * way + z], 1))
        inside = np.nonzero(d < 0)[0]
        return way[inside[0]] if len(inside) else None
    for (x0, z0), (x1, z1) in zip(points, points[1:]):
        n = max(1, round(math.hypot(x1 - x0, z1 - z0) / (long * 1.7)))
        for i in range(n):
            a, b = (i + 0.2) / n, (i + 0.8) / n
            q = [(x0 + (x1 - x0) * t, z0 + (z1 - z0) * t) for t in (a, b)]
            ys = [on(*v) for v in q]
            if None not in ys:
                out.append(rope([(x, y - 0.0006, z, r) for (x, z), y in zip(q, ys)], 0))
    return {piece: [sculpt(join(0, *out), 0.0013, code, c.follow(piece), 0.0, look, folds=0.3)]} if out else {}


def eyes_out(c, far):
    """Moves the eyes a little to the front, so that they do not sink into a round head when they get narrow."""
    for s in (s for g in c.skins.values() for s in g):
        if 'eyes' in s.bones:
            s.pts = s.pts - np.outer(s.bones['eyes'], (0, far, 0))
    return {}


FRONT = lambda p, n: n[:, 1] < -0.2
BACK = lambda p, n: p[:, 1] > -0.02

# ---- the yard and the street --------------------------------------------------------------------------------------------

DOG = ('#eab377', '#7d4a22')
HOW['dog'] = dict(melt=(('Body', 'Legs'),), rules=[(('Head',), ['#4b332a'], SHINY), (('Head',), ['#9a5f37'], coat('#c58a55', '#5e3518', (0, 0, -1), 0.06, 0.0022)), (('Head',), None, combed((0, -0.4, 0.6), *DOG)), (None, None, coat(*DOG))])
GINGER = ('#ffce7c', '#b85f1a')
HOW['cat'] = dict(melt=(('Body', 'Legs'),), rules=[(('Head',), ['#e7726f'], SHINY), (('Head',), None, combed((0, -0.36, 0.58), *GINGER)), (('Tail',), None, coat(*GINGER, flow=(0.1, 0.3, 1))), (None, None, coat(*GINGER, long=0.055, deepness=0.0018))])

DENIM = dict(look='cloth', k=0.01, by=both_of(folds(0.0034, 0.045), weave(0.0065, 0.0008)))
FABRIC = dict(look='cloth', k=0.008, by=folds(0.0032, 0.05))
SACK = dict(look='cloth', k=0.014, by=both_of(folds(0.004, 0.045), weave(0.0095, 0.0014)), tint=blotched('#8a6a3c', 0.35, 0.05))
SHOE = dict(look='rubber', k=0.006, edge=0.25)
HOW['thief'] = dict(melt=(('Shirt',),), rules=[(('Head', 'Hands'), None, SKIN), (('Beanie',), None, WOOL), (('Hair',), None, HAIRY()), (('Shirt',), None, dict(FABRIC, k=0.012, by=folds(0.0026, 0.05))), (('Sack',), None, SACK), (('Trousers',), None, DENIM), (('Shoes',), None, SHOE), (None, None, SHINY)])
GLASS = dict(look='glaze', k=0.006, by=rough(0.0005, 0.05), tone=0.5,  # light runs down one side of the green glass, the other is deep
             tint=lambda p, n, c: laid(laid(laid(c * 0.8, '#1d4a33', 0.45 * fade(n[:, 0], 0.2, 0.9)), '#8fd3a2', 0.35 * fade(-n[:, 0], 0.75, 1.0)), '#e8fff0', 0.7 * (1 - fade(np.abs(n[:, 0] + 0.5), 0.05, 0.09)) * fade(-n[:, 1], 0.3, 0.6)))
HOW['dizzy'] = dict(sleeve=0.095, rules=[(('Bottle',), [BOTTLE, '#2c5a3e'], GLASS), (('Bottle',), ['#f8efd9', SEAL], PAPER), (('Bottle',), [CORD], twisted(0.009, 0.0013)), (('Bottle',), ['#cfeaf6'], DROPS), (('Head', 'Hands'), None, SKIN), (('Hair',), None, HAIRY()), (('Shirt',), None, dict(FABRIC, k=0.034)), (('Tie',), None, dict(look='cloth', h=0.002, by=weave(0.006, 0.0004))), (('Trousers',), None, DENIM), (('Shoes',), None, SHOE), (None, None, dict(look='skin'))], more=open_collar)
HOW['thug'] = dict(rules=[(('Head', 'Hands'), None, SKIN), (('Face',), ['#eda87c'], SKIN), (('Hair',), None, HAIRY()), (('Cap',), None, dict(look='cloth', k=0.006, by=weave(0.007, 0.0009), edge=0.25)), (('Hoodie',), None, dict(look='cloth', k=0.012, by=both_of(folds(0.0042, 0.055), rough(0.0008, 0.008)))), (('Trousers',), None, DENIM), (('Shoes',), None, SHOE), (None, None, SHINY)])


def rotten(p, n, c):
    c = laid(c, '#6f8f5c', 0.45 * fade(noise(p / 0.045, 2), 0.55, 0.8))
    return laid(c, '#c3d6a4', 0.35 * fade(noise(p / 0.03, 6), 0.62, 0.85))


HOW['zombie'] = dict(rules=[(('Head', 'Hands', 'Arms', 'Feet'), None, dict(look='skin', k=0.018, by=rough(0.0014, 0.022), tint=rotten)), (('Hair',), None, dict(look='hair')), (('Shirt',), None, dict(look='cloth', k=0.01, by=both_of(folds(0.0042, 0.045), weave(0.0085, 0.0013)), tint=blotched('#4f3a28', 0.5, 0.045))),
                            (('Trousers',), ['#5f7d9c'], dict(DENIM, tint=blotched('#3b536c', 0.45, 0.04))), (('Trousers',), None, dict(look='skin', by=rough(0.0014, 0.022), tint=rotten)), (None, None, dict(look='skin'))])

HOW['alien'] = dict(melt=(('Body', 'Arms', 'Legs'),), rules=[(None, ['#8ed35c'], dict(look='skin', k=0.024, h=0.0034, by=rough(0.0009, 0.04), tint=shaded(0.3, 1.1, '#c8f29a', '#4f9a3c', 0.32))), (None, None, SHINY)],
                    more=lambda c: merge(freckles(c, 'Head', 11, '#6fbb45', (0.006, 0.012), lambda p, n: (p[:, 2] > 0.86) & (p[:, 2] < 1.0), 0.05), freckles(c, 'Body', 9, '#6fbb45', (0.005, 0.01), lambda p, n: p[:, 1] > 0.0, 0.06)))
HOW['jelly'] = dict(rules=[(('Body',), None, dict(look='jelly', h=0.0036, tint=jelly_tint('#f0d0ff', '#8a4bc4'))), (None, None, SHINY)], more=lambda c: bubbles(c, '#eed4ff', 18))

for kind_ in ('', '-blue', '-green', '-yellow', '-purple'):
    HOW['balloon' + kind_] = dict(rules=[(('Balloon',), None, dict(look='glaze', h=0.003, k=0.008, tint=lambda p, n, c: warmer(c, 0.35 * fade(n[:, 2] - 0.5 * n[:, 1], 0.3, 1.2) - 0.3 * fade(-n[:, 2], 0.1, 1.0)))), (('String',), None, twisted(0.012, 0.0012, h=0.0016))])

# ---- the snow -----------------------------------------------------------------------------------------------------------------

ICE = dict(look='ice', edge=0.6, tint=lambda p, n, c: laid(c, '#ffffff', 0.5 * cracks(p, 0.07, 5, 0.04) + 0.35 * fade(n[:, 2], 0.3, 1.0)))
HOW['frostling'] = dict(rules=[(('Body',), None, dict(look='jelly', h=0.0036, tint=all_of(jelly_tint('#d0f0ff', '#3f8fce'), lambda p, n, c: laid(c, '#ffffff', 0.5 * cracks(p, 0.16, 3, 0.03) * fade(-p[:, 2], -0.4, -0.05))))), (('Ice',), None, ICE), (None, None, SHINY)],
                        more=lambda c: merge(bubbles(c, '#dcf5ff', 12), flakes_of(c, 'Body', c.scatter(['Body'], 12, lambda p, n: (p[:, 2] < 0.36) & (p[:, 2] > 0.05), 0.14, 4), 0.028, '#f4fbff')))
WHITE_FUR = ('#ffffff', '#b9cde8')
HOW['imp'] = dict(melt=(('Body', 'Arms', 'Legs'),), rules=[(('Horns',), None, ICE), (None, None, dict(coat(*WHITE_FUR, flow=(0, 0.1, -1), long=0.07, deepness=0.003, wide=0.0115), k=0.01))], more=lambda c: eyes_out(c, 0.012))
HOW['fox'] = dict(melt=(('Body', 'Legs'),), rules=[(('Head',), ['#304158'], SHINY), (('Head',), None, combed((0, -0.46, 0.64), *WHITE_FUR)), (('Tail',), None, dict(combed((0, 0.35, 0.42), *WHITE_FUR, long=0.075, deepness=0.0027), k=0.008, all=True)), (None, None, coat(*WHITE_FUR))])
HOW['penguin'] = dict(rules=[(('Body', 'Wings'), None, dict(coat('#7389ad', '#1f2a40', (0, 0.1, -1), 0.045, 0.0015, 0.0105), k=0.014)), (('Face',), None, dict(look='glaze', k=0.004)), (('Feet',), ['#f4993d'], dict(look='rubber', k=0.012, by=rough(0.0016, 0.014), tint=blotched('#d8722a', 0.4, 0.025))), (('Feet',), None, coat('#7389ad', '#1f2a40')),
                             (('Sack',), ['#c3a371'], SACK), (('Sack',), None, twisted()), (('Hat',), ['#fdfaf4'], PUFF), (('Hat',), None, WOOL)], more=lambda c: eyes_out(c, 0.004))
HOW['spirit'] = dict(melt=(('Body', 'Arms'),), rules=[(('Body',), None, dict(gel('#f2ffff', '#69c6d6', 0.45), tint=all_of(gel('#f2ffff', '#69c6d6', 0.45)['tint'], lambda p, n, c: laid(c, '#ffffff', 0.35 * fade(noise(p / np.array((0.05, 0.05, 0.2)), 3), 0.6, 0.85))))), (('Hat',), ['#f2b446'], PUFF), (('Hat',), None, WOOL)])
HOW['bear'] = dict(melt=(('Body', 'Arms', 'Legs'),), rules=[(('Head',), ['#41332f'], SHINY), (('Head',), None, combed((0, -0.27, 0.82), '#ffffff', '#d8c3a4')), (('Scarf',), None, WOOL), (None, None, coat('#ffffff', '#d8c3a4', (0, 0.1, -1)))])

# ---- the school ------------------------------------------------------------------------------------------------------------------

HOW['pencil'] = dict(rules=[(('Body',), ['#eba736'], dict(look='glaze', edge=0.4, tint=worn('#ffd98a', '#b9771c', 0.3))), (('Body', 'Nose'), ['#f2cb9c'], dict(look='cloth', by=grain(0.0012, 0.009, 0.16), tint=blotched('#d29a5e', 0.4, 0.04))), (('Body', 'Nose'), ['#47444d'], dict(look='metal', edge=0.4)),
                            (('Body',), ['#f08b91'], dict(look='rubber', by=both_of(rough(0.0024, 0.03), crumbs(0.012, 0.0008)), tint=blotched('#c95a68', 0.3, 0.05))), (('Body',), None, STEEL), (('Arms', 'Legs'), None, LIMBS), (None, None, SHINY)])
HOW['eraser'] = dict(rules=[(('Body',), ['#f5f4ef'], dict(look='rubber', by=both_of(rough(0.003, 0.05), crumbs(0.014, 0.0007)), tint=blotched('#b9b7c4', 0.4, 0.045))), (('Body',), None, dict(look='glaze', edge=0.45, by=rough(0.0012, 0.07), tint=worn('#8db5ee', '#23508f', 0.3))), (('Arms', 'Legs'), None, rubbery('#8b97b0')), (None, None, SHINY)],
                     more=lambda c: crumbs_on(c, 'Body', 16, ('#e2e0dc', '#cfcfd8'), (0.006, 0.011, 0.005), lambda p, n: (p[:, 2] > 0.62) & (n[:, 2] > 0.3), 0.045, look='rubber'))
PAGES = dict(look='cloth', edge=0.3, by=lambda p: 0.0011 * np.sin(p[:, 1] * 2 * math.pi / 0.0078), tone=0.6)
HOW['notebook'] = dict(rules=[(('Book',), ['#62b2e3', '#4181b4'], dict(look='glaze', edge=0.45, by=weave(0.009, 0.0009), tint=shaded(0.1, 0.9, '#bfe4fa', '#2f6d9f', 0.2))), (('Book',), None, PAGES), (('Rings',), None, STEEL), (('Arms', 'Legs'), None, LIMBS), (None, None, SHINY)])
OAK = dict(look='cloth', edge=0.35, k=0.003, by=grain(0.0016, 0.011, 0.24, (1, 0, 0.02)), tint=blotched('#7a4a26', 0.35, 0.06))
HOW['chalkboard'] = dict(rules=[(('Board',), ['#336b4e'], dict(look='cloth', by=rough(0.0009, 0.05), tint=lambda p, n, c: laid(c, '#a9cdb8', 0.32 * fade(noise(np.stack([(p[:, 0] + p[:, 2] * 0.7) / 0.16, (p[:, 0] * 0.7 - p[:, 2]) / 0.022, 0 * p[:, 0]], 1), 4), 0.5, 0.95)))), (('Board',), ['#ffffff'], dict(look='cloth', by=crumbs(0.007, 0.001))), (('Board',), ['#be8851', '#895a36'], OAK), (('Board',), None, FUZZ), (('Arms', 'Legs'), None, dict(TWIG, k=0.014, by=grain(0.0012, 0.012, 0.12)))])
LEATHER = dict(look='glaze', k=0.006, by=both_of(crumbs(0.0085, 0.0008), folds(0.0022, 0.09)), edge=0.3, tint=blotched('#8d1f26', 0.3, 0.06))
HOW['schoolbag'] = dict(rules=[(('Bag', 'Straps'), ['#c13734', '#db413d'], LEATHER), (('Metal',), None, BRASS), (('Straps',), None, STEEL), (('Legs',), ['#ffffff', '#dee2e9', '#c8cdd7'], dict(look='rubber', edge=0.3)), (('Arms', 'Legs'), None, LIMBS), (None, None, SHINY)])
HOW['paperplane'] = dict(rules=[(('Plane',), None, dict(PAPER, by=both_of(rough(0.0009, 0.014), rough(0.0022, 0.12)))), (('Legs',), None, LIMBS)])
HOW['gluestick'] = dict(rules=[(('Stick',), ['#58a8dd'], dict(look='glaze', by=rough(0.0008, 0.05), tint=worn('#bfe4fa', '#2f6d9f', 0.22))), (('Stick',), None, dict(PLASTIC, tint=shaded(0.1, 0.9, '#c3a0ea', '#5c3a86', 0.25))), (('Glue',), None, dict(look='glaze', k=0.014, by=rough(0.0018, 0.035))), (('Drop',), None, DROPS), (('Arms', 'Legs'), None, rubbery('#8b87a8')), (None, None, SHINY)])
HOW['scissors'] = dict(rules=[(('Blades',), None, dict(look='metal', edge=0.45, k=0.003, by=lambda p: 0.0007 * np.sin(p[:, 2] * 2 * math.pi / 0.007), tint=worn('#eef3f7', '#5d6875', 0.35))), (('Handles',), ['#4795d9'], dict(look='glaze', edge=0.25, tint=lambda p, n, c: warmer(c, 0.25 * n[:, 2]))), (('Handles', 'Arms'), None, rubbery('#8b87a8'))])
HOW['setsquare'] = dict(rules=[(('Square',), None, dict(look='jelly', edge=0.55, tint=lambda p, n, c: laid(laid(c, '#fff0b8', 0.45 * fade(np.sin((p[:, 0] - p[:, 2]) * 13 + 0.6), 0.75, 0.95)), '#cf9226', 0.3 * fade(-p[:, 2], -0.4, 0.0)))), (('Marker',), None, PLASTIC), (('Arms', 'Legs'), None, LIMBS), (None, None, SHINY)])
HOW['painttube'] = dict(rules=[(('Tube',), ['#df4741'], dict(look='metal', edge=0.35, k=0.01, by=both_of(folds(0.0042, 0.08, (0.6, 0, 1), 0.12), dents(0.004, 0.09, 2)), tint=worn('#ff9d8c', '#9a2328', 0.35))), (('Tube',), ['#5fad5b'], dict(look='glaze', edge=0.4, by=lambda p: 0.0026 * np.cos(26 * turned(p)))), (('Tube', 'Nozzle'), None, STEEL),
                               (('Paint',), None, dict(look='glaze', k=0.016, by=rough(0.002, 0.03), tint=shaded(0.1, 0.4, '#ffec9a', '#d99a1e', 0.35))), (('Arms', 'Legs'), None, rubbery('#a07a72')), (None, None, SHINY)])

# ---- the sweet shop ---------------------------------------------------------------------------------------------------------------

SUGAR = ('#ffe179', '#5cb7e7', '#ffffff', '#63d0a0', '#c53b6f')
HOW['donut'] = dict(rules=[(('Dough', 'Arms', 'Legs'), None, dict(FOOD('cloth', 0.012, 0.0018), k=0.014)), (('Icing',), ['#ed6fa2'], dict(look='glaze', k=0.01, by=rough(0.003, 0.06), tint=lambda p, n, c: laid(laid(c, '#ffc2dc', 0.4 * fade(n[:, 2], 0.3, 1.0)), '#c23f7c', 0.3 * fade(-n[:, 2], 0.2, 1.0)))), (('Icing',), None, SHINY),
                           (('Horns',), None, dict(look='glaze', by=rings(0.026, 0.0024, (0, 0, 1), 0.4), tint=shaded(0.85, 1.05, '#fffaf0', '#c39a5e', 0.45))), (None, None, SHINY)],
                    more=lambda c: crumbs_on(c, 'Icing', 40, SUGAR, pick=lambda p, n: (n[:, 1] < 0.3) & ((p[:, 2] > 0.62) | (ax(p) > 0.24)), apart=0.055))


def layers(p):
    """1 where one roll of the dough ends on the next."""
    x = np.abs(p[:, 0]) + 0.012 * np.sin(p[:, 2] * 40)
    return np.max([1 - fade(np.abs(x - at), 0.0, 0.014) for at in (0.18, 0.325, 0.435, 0.518)], 0)


def pastry(p, n, c):
    c = laid(c, '#7a3d12', 0.75 * layers(p) * (p[:, 2] < 0.62))
    c = laid(c, '#8f4d18', 0.55 * fade(noise(p / np.array((0.022, 0.1, 0.1)), 3), 0.55, 0.85))
    return laid(c, '#ffd98c', 0.4 * fade(noise(p / np.array((0.015, 0.09, 0.09)), 7), 0.6, 0.85))


HOW['croissant'] = dict(rules=[(('Croissant',), None, dict(look='glaze', k=0.004, h=0.003, by=both_of(folds(0.0026, 0.02, (0, 0.4, 1), 0.2), rough(0.0014, 0.03), lambda p: -0.006 * layers(p)), tint=pastry)), (('Claws', 'Legs'), None, dict(look='glaze', k=0.01, by=folds(0.0018, 0.018, (0, 0.4, 1), 0.12), tint=pastry)), (None, None, SHINY)],
                        more=lambda c: crumbs_on(c, 'Croissant', 24, ('#fff2d2', '#f7dca8'), (0.0065, 0.0065, 0.004), lambda p, n: n[:, 2] > 0.35, 0.05))
CREAM = lambda light, deep: dict(look='glaze', k=0.014, by=rough(0.0026, 0.045), tint=lambda p, n, c: laid(laid(c, light, 0.4 * fade(n[:, 2], 0.2, 1.0)), deep, 0.3 * fade(-n[:, 2], 0.1, 0.9)))
CHERRY = dict(look='glaze', tint=lambda p, n, c: laid(laid(c, '#7d1023', 0.4 * fade(-n[:, 2], 0.0, 0.9)), '#ff8a8a', 0.3 * fade(n[:, 2] - n[:, 0], 0.7, 1.3)))
HOW['cupcake'] = dict(rules=[(('Cup',), None, dict(look='cloth', edge=0.5, by=rough(0.0011, 0.012), tint=blotched('#6f452a', 0.35, 0.05))), (('Frosting', 'Swirl'), ['#fac3d5'], CREAM('#fff0f5', '#e486a8')), (('Frosting',), None, CREAM('#e8fff8', '#6fc2ab')), (('Cherry',), ['#d22c41'], CHERRY), (('Cherry',), None, dict(look='cloth')), (None, None, SHINY)],
                      more=lambda c: merge(crumbs_on(c, 'Frosting', 34, ('#ffe179', '#ffffff', '#7fc4f0', '#f0608f'), (0.0068, 0.0068, 0.0068), lambda p, n: (n[:, 2] > 0.1) & ((p[:, 2] > 0.62) | (p[:, 1] > -0.1)), 0.05), crumbs_on(c, 'Swirl', 12, ('#ffe179', '#7fc4f0'), (0.0062, 0.0062, 0.0062), lambda p, n: n[:, 2] > 0.1, 0.05)))
HOW['lollipop'] = dict(rules=[(('Candy',), None, dict(look='jelly', h=0.0028, tint=lambda p, n, c: warmer(c, 0.3 * fade(n[:, 2] - 0.4 * n[:, 1], 0.4, 1.2)), folds=0.6)), (('Stick',), None, dict(look='cloth', by=lambda p: 0.0012 * np.sin(p[:, 2] * 2 * math.pi / 0.018 + turned(p)))), (('Arms',), None, dict(look='glaze', k=0.014))])


def choc_more(c):
    return crumbs_on(c, 'Cookie', 44, ('#f0bd7c', '#b9722f'), (0.0075, 0.0075, 0.0045), lambda p, n: n[:, 1] < 0.6, 0.045, look='cloth', line=0.15)


HOW['cookie'] = dict(rules=[(('Cookie',), ['#5d382a'], dict(look='glaze', edge=0.4, by=rough(0.0024, 0.02))), (('Cookie',), None, dict(look='cloth', h=0.0034, by=both_of(rough(0.0044, 0.045), crumbs(0.012, 0.002, 1, True), lambda p: -0.0034 * cracks(p, 0.13, 4, 0.06)), tint=toasted)), (('Spoon',), None, STEEL), (('Arms', 'Legs'), None, dict(FOOD(), k=0.014)), (None, None, SHINY)], more=choc_more)
SHELL = lambda light, deep: dict(look='glaze', k=0.004, by=both_of(crumbs(0.009, 0.0008), rough(0.001, 0.05)), tint=shaded(0.0, 1.0, light, deep, 0.2))
HOW['macaron'] = dict(rules=[(None, ['#fdf0db', '#fffaf0', '#f7f3ce'], dict(look='glaze', by=rough(0.0036, 0.022))), (('Pink',), None, SHELL('#ffc3d2', '#d95f80')), (('Yellow',), None, SHELL('#fff0b5', '#d9a93c')), (('Mint',), None, SHELL('#c6f5e2', '#4fae8e')), (None, None, dict(look='skin', k=0.014))])
HOW['gummybear'] = dict(melt=(('Body', 'Arms', 'Legs'),), rules=[(('Face',), None, SHINY), (None, None, dict(gel('#ffd79a', '#d0560e', 0.5), all=True))], more=lambda c: merge(freckles(c, 'Body', 12, '#ffd9a4', (0.005, 0.011), lambda p, n: p[:, 1] < 0.1, 0.09, 'jelly'), freckles(c, 'Head', 6, '#ffd9a4', (0.005, 0.01), lambda p, n: p[:, 1] > -0.1, 0.09, 'jelly')))
HOW['waffle'] = dict(rules=[(('Waffle',), None, dict(look='cloth', by=both_of(crumbs(0.012, 0.0024, 1, True), rough(0.002, 0.03)), tint=toasted)), (('Grid', 'Arms', 'Legs'), None, dict(look='cloth', k=0.01, edge=0.35, by=both_of(crumbs(0.01, 0.0014, 2, True), rough(0.0018, 0.035)), tint=toasted)), (('Butter',), None, dict(look='glaze', k=0.004, by=rough(0.0016, 0.03), tint=shaded(0.8, 0.95, '#fff8d2', '#e8c14c', 0.4))),
                            (('Syrup',), None, dict(look='jelly', k=0.014, tint=lambda p, n, c: laid(laid(c, '#ffc05a', 0.45 * fade(n[:, 2] - 0.5 * n[:, 1], 0.5, 1.2)), '#7f3c0e', 0.35 * fade(-n[:, 2], 0.0, 0.9)))), (('Face',), ['#5f3829'], dict(look='hair', by=folds(0.0016, 0.012, (1, 0, 0.3), 0.09))), (None, None, SHINY)])
HOW['pudding'] = dict(rules=[(('Pudding',), ['#8e4628'], dict(look='glaze', k=0.004, by=rough(0.0018, 0.06), tint=lambda p, n, c: laid(laid(c, '#d98a4c', 0.4 * fade(n[:, 2] - 0.6 * n[:, 1], 0.6, 1.3)), '#4f1f10', 0.35 * fade(-n[:, 2], -0.1, 0.8)))), (('Pudding', 'Arms', 'Legs'), None, dict(look='glaze', k=0.014, by=lambda p: -0.0022 * (1 - fade(spots(p / 0.042, 3)[0], 0.05, 0.14)) * (spots(p / 0.042, 3)[1] > 0.55), tint=shaded(0.1, 0.7, '#fff2b8', '#dba437', 0.3))), (None, None, SHINY)])


def spun(p):
    return both_of(rough(0.0055, 0.045), fur_from((0, 0, 0.75), 0.06, 0.0075, 0.0026, 2))(p)


spun.hairy = True
HOW['cottoncandy'] = dict(rules=[(('Fluff',), None, dict(look='cloth', all=True, k=0.02, h=0.0032, by=spun, tint=lambda p, n, c: laid(laid(c, '#ffffff', 0.4 * fade(n[:, 2], 0.2, 1.0)), '#b9a2e6', 0.25 * fade(-n[:, 2], 0.1, 0.9)), folds=0.35)), (('Cone',), None, dict(PAPER, by=lambda p: 0.0012 * np.sin(p[:, 2] * 60 + turned(p) * 2))), (('Arms',), None, dict(look='cloth', k=0.014, by=rough(0.0024, 0.02)))],
                          more=lambda c: crumbs_on(c, 'Fluff', 22, ('#ffffff', '#fff0b8'), (0.0055, 0.0055, 0.0055), None, 0.09))

# ---- the rain ------------------------------------------------------------------------------------------------------------------------

WET = lambda light, deep: dict(look='rubber', k=0.02, h=0.0032, by=rough(0.0014, 0.028), tint=all_of(shaded(0.05, 0.85, light, deep, 0.25), blotched(deep, 0.3, 0.045)))
HOW['kappa'] = dict(melt=(('Body', 'Arms', 'Legs'),), rules=[(('Beak',), None, dict(look='glaze', k=0.004)), (('Dish',), None, LEAFY), (('Water',), None, DROPS), (('Shell',), ['#956441'], dict(look='glaze', by=rough(0.003, 0.035), tint=blotched('#6b3f22', 0.4, 0.04))), (('Shell',), None, dict(look='glaze', k=0.004, by=rough(0.0016, 0.03))),
                                                             (('Cucumber',), None, dict(look='rubber', by=both_of(crumbs(0.017, 0.0034), lambda p: 0.0012 * np.cos(9 * turned(p, 0.36))), tint=speckled('#a9d47c', 0.6, 0.016, 0.4))), (None, None, WET('#b8f0d4', '#3f9a78'))],
                    more=lambda c: merge(freckles(c, 'Body', 15, '#55ad8a', (0.006, 0.011), lambda p, n: (ax(p) > 0.12) | (p[:, 1] > 0.0), 0.06, 'rubber'), freckles(c, 'Head', 8, '#55ad8a', (0.005, 0.01), BACK, 0.07, 'rubber')))
KIMONO = dict(look='cloth', k=0.01, by=both_of(folds(0.0034, 0.05), weave(0.0075, 0.0008)))
HOW['rainboy'] = dict(rules=[(('Head', 'Hands', 'Legs'), None, SKIN), (('Sleeves',), ['#f6c79a'], SKIN), (('Hair',), None, HAIRY((0, 0.02, 0.9))), (('Hat',), None, straw(0.05)), (('Cord',), None, twisted(0.0095, 0.0009)), (('Kimono', 'Sleeves'), None, KIMONO), (('Geta',), ['#f6c79a'], SKIN), (('Geta',), None, dict(WOOD, by=grain(0.0012, 0.009, 0.14, (0, 1, 0)))),
                             (('Lantern',), ['#ffe58a'], dict(look='glow', by=rough(0.0014, 0.03), tint=lambda p, n, c: laid(c, '#ffb648', 0.35 * fade(noise(p / np.array((0.012, 0.012, 0.05)), 3), 0.55, 0.85)))), (('Lantern',), None, SHINY), (None, None, dict(look='skin'))])
LINEN = dict(look='cloth', k=0.012, by=both_of(folds(0.0034, 0.05), weave(0.008, 0.0007)))
HOW['terubozu'] = dict(rules=[(('Head',), None, dict(look='cloth', by=both_of(folds(0.0018, 0.06), weave(0.008, 0.0006)))), (('Skirt',), None, LINEN), (('Ribbon',), None, dict(look='cloth', k=0.004, by=folds(0.0016, 0.018))), (('Cloud',), None, dict(look='cloth', all=True, k=0.02, by=rough(0.005, 0.04), tint=lambda p, n, c: laid(laid(c, '#ffffff', 0.5 * fade(n[:, 2], 0.0, 0.9)), '#8aa8c4', 0.4 * fade(-n[:, 2], 0.1, 0.9)), folds=0.5)), (('Rain',), None, DROPS)])
OILED = lambda light, deep: dict(look='glaze', k=0.003, h=0.003, edge=0.3, by=both_of(rough(0.0012, 0.03), rough(0.0008, 0.009)), tint=lambda p, n, c: laid(laid(c, light, 0.35 * fade(noise(np.stack([turned(p) * 16, p[:, 2] * 7, 0 * p[:, 0]], 1), 3), 0.6, 0.9)), deep, 0.35 * fade(noise(p / 0.07, 6), 0.55, 0.85)))
SLAT = dict(WOOD, by=grain(0.001, 0.007, 0.15))
HOW['kasa'] = dict(rules=[(('Paper',), ['#f3dead'], OILED('#fff6da', '#d3ab68')), (('Canopy',), ['#c8433d'], OILED('#f0806c', '#8c2329')), (('Paper', 'Canopy', 'Knob'), None, SLAT), (('Leg',), ['#a7754b', '#6f4b33'], dict(WOOD, by=grain(0.0012, 0.008, 0.12, (0, 1, 0)))), (('Leg',), ['#5a3d2e'], FUZZ), (('Arms', 'Leg'), None, SKIN), (None, None, SHINY)])
HOW['karakasa'] = dict(rules=[(('Paper',), None, OILED('#b7a0d8', '#4c3a66')), (('Knob',), None, SLAT), (('Leg',), ['#a46841'], dict(WOOD, by=grain(0.0012, 0.008, 0.12, (0, 1, 0)))), (('Leg',), ['#c74a41', '#8d3336'], FUZZ), (('Leg',), None, SKIN), (None, None, SHINY)])
HOW['toad'] = dict(melt=(('Body', 'Legs'),), rules=[(('Head',), ['#becf81', '#a2c15f'], dict(WET('#dcecaa', '#5f8436'), all=True)), (('Body', 'Arms'), None, WET('#dcecaa', '#5f8436')), (('Face',), None, SHINY), (('Band',), None, dict(FABRIC, k=0.004, by=folds(0.0018, 0.022))), (('Bubbles',), None, gel('#ffffff', '#8cc6ea', 0.8))],
                   more=lambda c: merge(freckles(c, 'Body', 38, '#7fa042', (0.007, 0.017), lambda p, n: (p[:, 1] > -0.05) | (ax(p) > 0.24), 0.055, 'rubber', 0.45), freckles(c, 'Head', 12, '#7fa042', (0.006, 0.012), BACK, 0.06, 'rubber', 0.45)))
HOW['amabie'] = dict(rules=[(('Head', 'Body', 'Arms'), None, SKIN), (('Hair',), None, dict(look='hair', k=0.006, h=0.0028, by=fur_from((0, 0.02, 0.95), 0.2, 0.0085, 0.0034, 1), tint=lambda p, n, c: laid(laid(c, '#ffe0ea', 0.45 * np.exp(-((p[:, 2] - 0.85 - 0.01 * np.sin(12 * turned(p))) / 0.022) ** 2)), '#d9688c', 0.35 * fade(-p[:, 2], -0.55, -0.22)))),
                            (('Tail',), None, dict(look='glaze', k=0.014, by=scales(0.04, 0.0026), tint=all_of(shaded(0.0, 0.5, '#c8f7e4', '#3f9a86', 0.35), blotched('#a7d4f2', 0.35, 0.05)))), (('Ears',), None, dict(look='jelly', by=folds(0.0014, 0.014, (1, 0, 0.2), 0.1))), (None, None, SHINY)])
CRAB = dict(look='glaze', k=0.01, h=0.003, by=both_of(rough(0.0022, 0.035), crumbs(0.015, 0.0009)), tint=all_of(speckled('#ffb49a', 0.55, 0.024, 0.35), lambda p, n, c: laid(c, '#a52c2c', 0.35 * fade(noise(p / 0.05, 3) - 0.3 * n[:, 2], 0.45, 0.8))))
HOW['sawagani'] = dict(rules=[(('Hat',), None, straw(0.05)), (('Cord',), None, twisted(0.0095, 0.0009)), (('Face',), None, SHINY), (None, None, CRAB)], more=lambda c: freckles(c, 'Body', 14, '#f98d74', (0.006, 0.011), lambda p, n: (n[:, 2] > 0.1) | (p[:, 1] > 0), 0.06, 'glaze', 0.4))
SPRAY = dict(look='jelly', k=0.016, by=rough(0.0024, 0.04), tint=lambda p, n, c: laid(c, '#ffffff', 0.55 * fade(noise(p / np.array((0.03, 0.03, 0.09)), 3) + 0.25 * n[:, 2], 0.62, 0.9)))
HOW['umibozu'] = dict(melt=(('Body', 'Arms'),), rules=[(('Splash',), None, SPRAY), (('Body',), None, dict(gel('#8cc6f0', '#1f3f78', 0.7), by=rough(0.0022, 0.09), tint=all_of(gel('#8cc6f0', '#1f3f78', 0.7)['tint'], lambda p, n, c: laid(c, '#a9dcf7', 0.4 * line_(np.sin(p[:, 2] * 34 + 1.4 * np.sin(3 * turned(p))), 0.1))))), (None, None, SHINY)],
                      more=lambda c: freckles(c, 'Body', 20, '#bfe6fb', (0.006, 0.013), lambda p, n: (p[:, 2] > 0.2) & ((p[:, 1] > -0.1) | (ax(p) > 0.24)), 0.09, 'jelly', 0.6))
HOW['namazu'] = dict(rules=[(('Body', 'Fins', 'Whiskers'), None, dict(look='rubber', k=0.018, h=0.0032, by=rough(0.0014, 0.035), tint=lambda p, n, c: laid(laid(c, '#3f5676', 0.4 * fade(noise(p / 0.05, 2), 0.58, 0.8) * fade(n[:, 2], -0.2, 0.3)), '#d5e2f0', 0.3 * fade(n[:, 2], 0.5, 1.0)))), (('Drops',), None, DROPS), (None, None, dict(look='rubber'))],
                     more=lambda c: freckles(c, 'Body', 16, '#7189ab', (0.006, 0.012), lambda p, n: (n[:, 2] > 0.3) & (p[:, 1] > -0.25), 0.06, 'rubber'))
HOW['shizuku'] = dict(melt=(('Drop', 'Arms', 'Legs'),), rules=[(('Drop',), None, gel('#e6f8ff', '#3f9fdc', 0.5)), (('Leaf',), ['#5a9946'], TWIG), (('Leaf',), None, dict(LEAFY, by=both_of(rough(0.0012, 0.016), lambda p: 0.0012 * np.cos(40 * turned(p))))), (('Water',), None, SPRAY), (None, None, SHINY)], more=lambda c: freckles(c, 'Drop', 12, '#e4f7ff', (0.006, 0.013), lambda p, n: (p[:, 2] > 0.2) & ((p[:, 1] > -0.05) | (ax(p) > 0.2)), 0.08, 'jelly', 0.6))

# ---- the evening ------------------------------------------------------------------------------------------------------------------------

HOW['chochin'] = dict(rules=[(('Lantern',), None, dict(look='glow', h=0.003, tone=1.2, by=rough(0.0016, 0.03), tint=lambda p, n, c: laid(laid(c, '#fff0c2', 0.45 * np.exp(-((p[:, 2] - 0.5) / 0.14) ** 2) * fade(-p[:, 1], 0.0, 0.25)), '#c9556e', 0.25 * fade(noise(np.stack([turned(p) * 14, p[:, 2] * 9, 0 * p[:, 0]], 1), 3), 0.55, 0.9)))),
                             (('Tassel',), None, dict(look='cloth', by=folds(0.0026, 0.0095))), (('Cap',), None, dict(look='glaze', edge=0.3, by=grain(0.0009, 0.01, 0.2, (1, 0, 0)), tint=blotched('#8a7a94', 0.3, 0.03))), (None, None, SHINY)])
HOW['getas'] = dict(rules=[(('Sandals',), None, dict(look='cloth', k=0.006, edge=0.3, by=both_of(grain(0.0018, 0.012, 0.3, (0.1, 1, 0.05)), rough(0.0012, 0.05)), tint=blotched('#a8713c', 0.4, 0.05))), (('Straps',), None, dict(look='cloth', k=0.006, by=both_of(folds(0.0016, 0.02), weave(0.007, 0.0008)))),
                           (('Smoke',), None, dict(look='glow', k=0.02, by=rough(0.0024, 0.04), tint=shaded(0.28, 0.7, '#f3edff', '#9a8cce', 0.45))), (None, None, SHINY)])
MOSS = dict(look='cloth', k=0.002, all=True, h=0.0026, by=crumbs(0.0095, 0.0022), tint=all_of(speckled('#d6dc8a', 0.5, 0.02, 0.35), blotched('#55682c', 0.4, 0.04)))
HOW['nurikabe'] = dict(rules=[(('Stones', 'Feet'), None, dict(look='stone', k=0.004, h=0.0034, edge=0.3, by=both_of(rough(0.0042, 0.045, 0.0028), rough(0.0013, 0.011)), tint=mossy)), (('Moss',), None, MOSS), (('Sprigs',), None, LEAFY)])
HOW['azuki'] = dict(rules=[(('Body',), None, dict(look='skin', k=0.02, by=rough(0.002, 0.045), tint=blotched('#c9966a', 0.35, 0.05))), (('Hat',), None, straw(0.04)), (('Arms',), ['#f0d2ab'], SKIN), (('Jacket', 'Arms'), None, KIMONO), (('Bowl',), None, dict(look='glaze', by=lambda p: 0.0012 * np.sin(p[:, 2] * 2 * math.pi / 0.011 + 1.5 * noise(p / 0.05, 3)), tint=blotched('#7f4c22', 0.4, 0.04))), (('Beans',), None, dict(look='glaze', all=True, k=0.002)), (('Rope',), None, twisted(0.012, 0.0018))],
                    more=lambda c: crumbs_on(c, 'Beans', 16, ('#a84652', '#7a2632'), (0.012, 0.016, 0.011), lambda p, n: n[:, 2] > 0.3, 0.03, lift=0.004, line=0.6))


def moon(p, n, c):
    d, who = spots(p / 0.13, 5)
    c = laid(c, '#c3bbe2', 0.55 * (1 - fade(d, 0.2, 0.27)) * (who > 0.35))
    return laid(laid(c, '#ffffff', 0.4 * line_(d - 0.28, 0.05) * (who > 0.35)), '#d8cff2', 0.4 * fade(noise(p / 0.06, 3), 0.55, 0.85))


HOW['moonface'] = dict(rules=[(('Moon',), None, dict(look='glow', h=0.003, tone=1.2, by=both_of(rough(0.0014, 0.02), lambda p: -0.0055 * (1 - fade(spots(p / 0.13, 5)[0], 0.18, 0.28)) * (spots(p / 0.13, 5)[1] > 0.35)), tint=moon)), (('Mist',), None, dict(look='cloth', all=True, k=0.025, by=rough(0.0042, 0.05), tint=shaded(0.0, 0.6, '#f1ecff', '#9d8fd4', 0.4), folds=0.5)), (('Scarf',), None, WOOL)])
HOW['hinotama'] = dict(rules=[(None, None, dict(look='glow', k=0.02, h=0.0034, tone=0.8, by=both_of(rough(0.0016, 0.07), folds(0.003, 0.05, (0, 0.1, 1), 0.3)), tint=lambda p, n, c: laid(laid(c, '#f1fff2', 0.55 * np.exp(-((p[:, 2] - 0.32) / 0.13) ** 2) * fade(-p[:, 1], 0.05, 0.25)), '#3f9a86', 0.4 * fade(p[:, 2], 0.6, 1.1))))],
                       more=lambda c: {'Flame': [sculpt(join(0, *[egg((x, y, z), (r, r, r * 1.5)) for x, y, z, r in ((-0.27, 0.02, 0.86, 0.013), (0.24, -0.04, 0.95, 0.011), (-0.16, 0.05, 1.06, 0.009), (0.3, 0.03, 0.4, 0.01), (-0.31, 0, 0.36, 0.008))]), 0.0018, '#d6f7df', c.follow('Flame'), 0.4, 'glow')]})
FIRE = lambda p, n, c: laid(FUR_WARM('#ffc070', '#b23a16')(p, n, c), '#ffd98c', 0.3 * fade(noise(p / 0.05, 5), 0.6, 0.9))
HOW['kitsunebi'] = dict(rules=[(('Face',), None, SHINY), (('Head', 'Ears'), None, dict(combed((0, -0.22, 0.53), '#ffc070', '#b23a16'), tint=FIRE)), (('Tail', 'Brush'), None, dict(look='cloth', k=0.006, h=0.0032, by=fur_from((0.1, 0.2, 0.0), 0.08, 0.0115, 0.0028, 3, 0.4), tint=FIRE)), (None, None, dict(coat('#ffc070', '#b23a16', (0, 0.1, -1)), tint=FIRE))])


def tree_rings(p, n, c):
    r = np.hypot(p[:, 0], p[:, 1]) + 0.012 * noise(p / 0.05, 3)
    return laid(c, '#a8713c', 0.5 * fade(np.cos(r * 2 * math.pi / 0.026), 0.45, 0.95) * fade(n[:, 2], 0.6, 0.9))


BARK = dict(look='cloth', k=0.006, h=0.0032, by=both_of(folds(0.0055, 0.026, (0, 0, 1), 0.2), rough(0.0018, 0.014)), tint=blotched('#5c3a20', 0.45, 0.035))
HOW['kodama'] = dict(rules=[(('Log',), ['#895d3e'], dict(BARK, by=both_of(folds(0.005, 0.024, (1, 0, 0), 0.22), rough(0.0018, 0.014)))), (('Log',), None, dict(look='cloth', by=grain(0.0014, 0.01, 0.25, (1, 0, 0)))), (('Head',), ['#e1bc8d'], dict(look='cloth', tint=tree_rings, edge=0.3)), (('Head',), None, dict(BARK, by=both_of(folds(0.0026, 0.024, (0, 0, 1), 0.2), rough(0.0009, 0.014)))), (('Twig',), ['#7e994f'], LEAFY), (('Limbs', 'Bark', 'Twig'), None, BARK)],
                     more=lambda c: {'Log': [sculpt(join(0.006, *[pebble(p, n, (0.02 + 0.012 * ((i * 0.618) % 1), 0.014, 0.0055), i) for i, (p, n) in enumerate(c.scatter(['Log'], 9, lambda p, n: (n[:, 2] > 0.2), 0.08, 3))]), 0.0022, wash('#8fa550', (lambda p: 0.6 * (noise(p / 0.012, 2) > 0.6), '#c2cf7a')), c.follow('Log'), 0.3)]})
PLANK = dict(look='cloth', k=0.003, edge=0.35, by=grain(0.0014, 0.01, 0.24, (1, 0, 0.03)), tint=blotched('#6f4522', 0.35, 0.05))
HOW['yatai'] = dict(rules=[(('Curtains',), None, dict(look='cloth', k=0.002, by=both_of(folds(0.003, 0.03), weave(0.007, 0.0007)))), (('Roof',), None, dict(look='cloth', h=0.0034, by=both_of(folds(0.0032, 0.06, (0, 0.3, 1)), weave(0.009, 0.0008)), tint=blotched('#d8bfa0', 0.35, 0.09))), (('Lanterns',), ['#fac178'], dict(look='glow')), (('Lanterns',), None, SHINY),
                           (('Wheels',), None, dict(WOOD, by=grain(0.0011, 0.009, 0.1, (0, 0.5, 1)))), (('Posts',), ['#c8655a', '#6f8eaf', '#d8a24b', '#89a46a'], dict(look='glaze')), (None, None, PLANK)])

if __name__ == '__main__':
    for name in sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else VISITORS:
        build(name)
