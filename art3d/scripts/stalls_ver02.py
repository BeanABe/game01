# Author: Vu Le Minh
"""The food stalls of the summer party, after their drawings in Origins/NPCs. Runs inside Blender:
blender --background --python art3d/scripts/stalls_ver02.py -- [stall-1 ...]

Their front looks to -Y; the counter is there. Left and right in the notes are those of somebody who looks at the front."""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.dont_write_bytecode = True

import kit  # noqa: E402
import things_ver02 as things  # noqa: E402
from carpentry import at, slab, thing  # noqa: E402
from stall_kit import *  # noqa: E402,F403

TITLES = kit.titles()
OAK, OAK_DARK, STONE = '#a8703f', '#7b4a31', '#857b74'
ROOF = '#5b5763'


def stand(w, x0, x1, z, y0, y1, color, panel=None, base=None, stuff='planks', wide=0.2, thick=0.07):
    """A counter from x0 to x1: its top reaches from y0 (in front) to y1; `panel` boards close it below, at y = base."""
    out = of('planks', box(((x0 + x1) / 2, (y0 + y1) / 2, z - thick / 2), (x1 - x0, y1 - y0, thick), color, bevel=0.018))
    if panel:
        out += at(boards(-w / 2, w / 2, 0.06, z - thick, panel, wide, 0.05, stuff), (x0 + x1) / 2, base)
    return out


def inside_floor(w, d, color='#6a4a34', z=0.05):
    return of('planks', box((0, 0, z), (w - 0.06, d - 0.06, 0.05), color, bevel=0.005, outline=0))


def ceiling(slope, half_x, color):
    """Dark boards under the tiles, so that nobody sees the sky through them."""
    return both(of('dark', strip(slope, -half_x, half_x, 0.02, 1.0, 0.03, color, -0.004, -0.004, 6)))


def hung(x, y, z, arm_from, arm, **more):
    """A lantern on an arm that sticks out of a post at arm_from (a y)."""
    return of('planks', beam((x, arm_from, z + 0.03), (x, y - 0.07, z + 0.03), 0.07, 0.07, arm, bevel=0.012)) + lantern(x, y, z, **more)


def rafters(slope, half_x, n, color, size=0.05):
    y, z = slope.at(0.06, -0.09)
    return both(of('planks', [box((-half_x + 2 * half_x * (i + 0.5) / n, y + 0.06, z + 0.02), (size, 0.26, size), color, bevel=0.008, outline=0.6) for i in range(n)]))


# ---- 1: takoyaki, balls of octopus -----------------------------------------------------------------------------------------------

def octopus_sign(r=0.36):
    red, deep, pale = '#dd5a3c', '#a93a2a', '#f3e2bd'
    out = of('lacquer', blob((0, 0, r * 1.0), (r * 1.02, r * 0.42, r * 0.86), red, p=2.15, seg=40, rows=24))
    out += of('lacquer', blob((0, r * 0.3, r * 0.98), (r * 1.1, r * 0.16, r * 0.93), deep, seg=36, rows=16))
    legs = [[(0.72, 0.62, 0.2), (1.1, 0.34, 0.19), (1.42, 0.5, 0.16), (1.5, 0.82, 0.13), (1.3, 0.98, 0.1), (1.16, 0.84, 0.07)], [(0.5, 0.42, 0.21), (0.82, 0.12, 0.19), (1.12, 0.0, 0.16), (1.24, 0.1, 0.11)], [(0.2, 0.36, 0.2), (0.36, 0.02, 0.18), (0.56, -0.18, 0.15), (0.72, -0.16, 0.1)]]
    for k in (1, -1):
        for i, leg in enumerate(legs):
            out += of('lacquer', tube([(x * r * k, (-0.12 - 0.05 * i) * r, z * r, w * r) for x, z, w in leg], red, seg=18, steps=5, flat=0.85, side=(0, 0, 1)))
    out += of('lacquer', hoop((0, -0.47 * r, 0.76 * r), 0.15 * r, 0.075 * r, '#ea6e4a', axis='y', outline=0.7, seg=26)) + of('dark', blob((0, -0.42 * r, 0.76 * r), (0.11 * r, 0.05 * r, 0.11 * r), '#7c2519', outline=0))
    out += of('lacquer', [blob((k * 0.42 * r, -0.39 * r, 1.06 * r), (0.095 * r, 0.05 * r, 0.14 * r), '#3a211c', outline=0.3, seg=18) for k in (1, -1)])
    n = 15  # the twisted headband
    for i in range(n):
        a = -0.62 * math.pi + 1.24 * math.pi * i / (n - 1)
        x, y = 0.97 * r * math.sin(a), -0.44 * r * math.cos(a) + 0.02
        z = 1.42 * r + 0.1 * r * math.cos(a) + 0.12 * r * math.sin(a)
        out += of('cloth', blob((0, 0, 0), (0.105 * r, 0.075 * r, 0.12 * r), pale, seg=16, rows=10, outline=0.6).turn(0, 0.7, 0).turn(0, 0, a * 0.7).move(x * (1 - 0.1 * abs(math.sin(a)) ** 4), y, z))
    out += of('cloth', [tube([(0.78 * r, -0.22 * r, 1.56 * r, 0.09 * r), (0.95 * r, -0.2 * r, (1.56 + d) * r, 0.13 * r), (1.0 * r, -0.18 * r, (1.56 + 1.9 * d) * r, 0.1 * r)], pale, seg=14, steps=4) for d in (0.2, -0.13)] + [blob((0.8 * r, -0.25 * r, 1.55 * r), (0.12 * r, 0.1 * r, 0.12 * r), pale, seg=16)])
    for k in (1, -1):  # waves on both sides
        crest = smooth([(0.1, -0.42), (1.95, -0.42), (2.05, -0.3), (1.95, 0.05), (1.65, 0.24), (1.3, 0.18), (1.05, -0.08), (0.7, -0.22), (0.3, -0.2)], 3)
        cream = prism(ccw([(x * r * k, z * r) for x, z in crest]), 0.02 * r, 0.24 * r, '#f1e4c8', bevel=0.012)
        blue = prism(ccw([(x * r * k, z * r) for x, z in smooth([(0.25, -0.34), (1.85, -0.34), (1.88, -0.12), (1.72, 0.1), (1.42, 0.06), (1.12, -0.18), (0.7, -0.29)], 3)]), -0.02 * r, 0.06 * r, '#4b86a6', bevel=0.006, outline=0.4)
        out += of('plain', cream, blue)
        curl = lambda x0, s: ('#f6ecd6', stroke([((x0 + s * (0.1 + 0.9 * t) * math.cos(5.2 * t + 0.4) * 0.3) * r * k, (-0.13 + s * (0.1 + 0.9 * t) * math.sin(5.2 * t + 0.4) * 0.3) * r) for t in np.linspace(0, 1, 18)], 0.05 * r))
        shapes = [curl(1.6, 0.75), curl(1.12, 0.45)]
        place = lambda u, v, lift: (u, -0.02 * r - lift, v)
        if k < 0:  # a mirrored line looks to the back, so its faces are turned
            shapes = [(c, (v, [f[::-1] for f in fs])) for c, (v, fs) in shapes]
        out += picture(shapes, place) if k > 0 else picture([(c, (v, [f[::-1] for f in fs])) for c, (v, fs) in shapes], place)
    return out


def stall_1():
    w, d, teal, wood_ = 2.3, 1.22, '#4a9488', OAK
    s = Slope(1.12, 2.02, 2.66, 0.55)
    under = lambda y: s.z(y) - 0.08
    out = {'Frame': posts(w, d, under(d / 2) + 0.02, 0.17, wood_, STONE), 'Walls': inside_floor(w, d)}
    out['Walls'] += side(boards(-w / 2, w / 2, 0.08, 2.05, teal), 'back', w, d)
    for which in ('left', 'right'):
        out['Walls'] += side(boards(-d / 2, d / 2, 0.08, 9, teal, top=under), which, w, d)
        out['Frame'] += side(rail(-d / 2, d / 2, 0.12, 0.13, teal) + rail(-d / 2, d / 2, 0.86, 0.11, teal) + rail(-d / 2, d / 2, 1.92, 0.15, teal), which, w, d)
        out.setdefault('Windows', []).extend(side(lattice(0, 1.38, 0.5, 0.58, 3, 3, wood_, line=0.07), which, w, d))
    out['Frame'] += side(rail(-w / 2, w / 2, 0.14, 0.12, teal) + rail(-w / 2, w / 2, 0.86, 0.11, teal) + rail(-w / 2 - 0.12, w / 2 + 0.12, 2.0, 0.13, wood_, 0.05), 'back', w, d)
    out['Frame'] += side(rail(-w / 2 - 0.12, w / 2 + 0.12, 2.0, 0.13, wood_, 0.06), 'front', w, d)
    base = -d / 2 - 0.36
    out['Counter'] = stand(2.06, -1.2, 1.2, 0.76, -d / 2 - 0.62, -d / 2 + 0.22, wood_, teal, base)
    out['Counter'] += at(boards(-0.18, 0.18, 0.08, 0.69, teal), -1.04, -d / 2 - 0.18, turn=-90) + at(boards(-0.18, 0.18, 0.08, 0.69, teal), 1.04, -d / 2 - 0.18, turn=90)
    out['Counter'] += bracket(-0.84, base - 0.24, base, 0.69, 0.36, wood_) + bracket(0.84, base - 0.24, base, 0.69, 0.36, wood_) + at(rail(-1.03, 1.03, 0.13, 0.12, teal), 0, base)
    out['Counter'] += of('rock', [box((k * 0.95, base + 0.02, 0.09), (0.36, 0.26, 0.18), STONE, bevel=0.025) for k in (1, -1)])
    out['Roof'] = plank_roof(s, 1.45, teal, 0.3, 2) + ceiling(s, 1.38, '#5b3e2c')
    out['Roof'] += [p for k in (1, -1) for p in verge(s, 1.32 * k, 0.11, 0.13, wood_, 0.05)] + rafters(s, 1.1, 7, wood_)
    out['Ridge'] = ridge(1.4, 2.72, 0.075, wood_, 1.55, 0.18, 'planks', sag=0.05)
    out['Curtain'] = curtain(-0.93, 0.93, 1.93, 0.36, [1] * 4, '#c94a44', [waves('#f4dcc0', 0.17, 0.016)] * 4, y=-d / 2 - 0.1, pole=None, loops=None) + of('planks', tube([(-1.05, -d / 2 - 0.1, 1.935, 0.02), (1.05, -d / 2 - 0.1, 1.935, 0.02)], wood_, seg=12, steps=1))
    out['Lanterns'] = [p for k in (1, -1) for p in hung(k * 1.17, -d / 2 - 0.36, 1.96, -d / 2, wood_, r=0.165, high=0.44, marks=octopus_mark('#cf5238', 0.09), cap=OAK_DARK)]
    out['Shelf'] = shelf(-0.98, 0.98, 1.13, 0.3, wood_, d / 2 - 0.05) + at(pile_of(lambda: bowl(0.1, 0.08, '#d8cfc2'), 4, 0.04), -0.62, d / 2 - 0.2, 1.15) + at(pile_of(lambda: bowl(0.1, 0.08, '#d8cfc2'), 3, 0.04), -0.38, d / 2 - 0.2, 1.15) + at(steamer(0.2, 2, 0.09), 0.18, d / 2 - 0.22, 1.15)
    z, y = 0.76, -d / 2 - 0.34
    food = at(tray(0.48, 0.3, 0.11, wood_), -0.8, y, z) + at(bottle(), -0.94, y + 0.02, z + 0.02) + at(bottle('#8a4a2e', '#c8674a'), -0.79, y + 0.02, z + 0.02)
    rnd = np.random.default_rng(3)
    food += of('icing', [blob((-0.63 + rnd.uniform(-0.055, 0.055), y + rnd.uniform(-0.09, 0.09), z + 0.1 + rnd.uniform(0, 0.03)), (0.02, 0.02, 0.018), ('#6fae3c', '#8cc653')[i % 2], outline=0.4, seg=10, rows=8) for i in range(26)])
    iron = '#4a4549'
    food += of('steel', box((-0.08, y + 0.03, z + 0.055), (0.78, 0.46, 0.09), iron, bevel=0.02), box((-0.08, y + 0.03, z + 0.105), (0.84, 0.5, 0.025), iron, bevel=0.01))
    for i in range(4):
        for j in range(3):
            c = (-0.08 + (i - 1.5) * 0.19, y + 0.03 + (j - 1) * 0.145)
            food += of('steel', hoop((*c, z + 0.119), 0.06, 0.008, '#6b6468', outline=0.4, seg=20)) + of('dark', can(*c, z + 0.115, z + 0.121, 0.056, 0.056, '#2b2528', outline=0, seg=20))
            if (i + j) % 3 == 0:
                food += of('baked', blob((*c, z + 0.13), (0.05, 0.05, 0.042), '#d58a3a', seg=18, outline=0.5))
    food += at(pot(0.13, 0.2, lid=False, ears=False, inside='#e9d6a8'), 0.5, y + 0.12, z) + of('planks', tube([(0.5, y + 0.12, z + 0.12, 0.012), (0.6, y + 0.07, z + 0.33, 0.014)], '#c78b4c', seg=10, steps=1))
    boat = lambda: of('planks', prism([(-0.11, 0.0), (0.11, 0.0), (0.16, 0.075), (0.12, 0.06), (-0.12, 0.06), (-0.16, 0.075)], -0.07, 0.07, '#e4bd7f', bevel=0.008))
    food += at(pile_of(boat, 3, 0.055), 0.72, y - 0.06, z) + at(chopsticks(0.06, 0.16, n=12, long=0.25), 1.02, y, z)
    out['Food'] = food
    out['Sign'] = at(octopus_sign(), 0.02, -0.52, 2.44)
    return out


# ---- 2: shaved ice ------------------------------------------------------------------------------------------------------------------

def shaver(c='#4fb3ae'):
    out = [box((0, 0, 0.02), (0.42, 0.3, 0.035), c, bevel=0.012)] + [box((k * 0.15, j * 0.1, 0.015), (0.07, 0.07, 0.05), c, bevel=0.012) for k in (1, -1) for j in (1, -1)]
    arch = [(-0.17, 0.02), (-0.12, 0.02), (-0.115, 0.3), (0.115, 0.3), (0.12, 0.02), (0.17, 0.02), (0.165, 0.4), (0.12, 0.5), (0.0, 0.535), (-0.12, 0.5), (-0.165, 0.4)]
    out.append(prism(ccw(arch), -0.06, 0.06, c, bevel=0.014))
    out += [can(0, 0, 0.52, 0.56, 0.075, 0.075, c, bevel=0.01), can(0, 0, 0.555, 0.6, 0.045, 0.05, c, bevel=0.012), can(0, 0, 0.2, 0.31, 0.018, 0.018, '#8f9aa0', bevel=0.004, seg=14)]
    wheel_ = [hoop((0.23, 0, 0.42), 0.14, 0.018, c, axis='x', seg=34), tube([(0.14, 0, 0.42, 0.018), (0.26, 0, 0.42, 0.018)], c, seg=12, steps=0), blob((0.23, 0, 0.42), (0.022, 0.032, 0.032), c, seg=14)]
    wheel_ += [tube([(0.23, 0.02 * math.cos(a), 0.42 + 0.02 * math.sin(a), 0.012), (0.23, 0.14 * math.cos(a), 0.42 + 0.14 * math.sin(a), 0.01)], c, seg=10, steps=1, outline=0.6) for a in (math.pi / 3 * i for i in range(6))]
    out = of('painted', out, wheel_) + of('planks', tube([(0.23, -0.05, 0.31, 0.012), (0.27, -0.05, 0.31, 0.022), (0.37, -0.05, 0.31, 0.024)], '#c78b4c', seg=14, steps=2))
    out += at(of('ice', bowl(0.12, 0.1, '#bfe6ec')), 0, -0.01, 0.045) + at(of('fluff', blob((0, 0, 0), (0.1, 0.1, 0.085), '#f7fbff', seg=22), blob((0.01, 0, 0.055), (0.055, 0.055, 0.05), '#f7fbff', seg=18)), 0, -0.01, 0.145)
    return out + picture(moved(snowflake('#ffffff', 0.055), 0, 0.415), lambda u, v, lift: (u, -0.06 - lift, v))


def stall_2():
    w, d, t, white = 2.05, 1.5, '#3f9f97', '#efe5da'
    s = Slope(1.3, 1.9, 2.58, 0.5)
    under = lambda x: s.z(x) - 0.12
    out = {'Frame': posts(w, d, 2.02, 0.17, t, t, 0.26, 0.2, 'planks')}
    out['Walls'] = inside_floor(w, d) + side(boards(-w / 2, w / 2, 0.08, 9, white, 0.26, top=under), 'back', w, d) + side(boards(-w / 2, w / 2, 1.9, 9, white, 0.26, top=under), 'front', w, d) + side(boards(-w / 2, w / 2, 0.1, 0.68, white, 0.2), 'front', w, d)
    dark = at(boards(-w / 2 + 0.08, w / 2 - 0.08, 0.12, 2.0, '#6b4430', 0.24, 0.03), 0, d / 2 - 0.12)
    out['Walls'] += dark
    for which, k in (('left', 1), ('right', -1)):  # k: where the back is on this wall
        out['Walls'] += side(boards(-d / 2, d / 2, 0.1, 0.72, white, 0.21) + boards(*sorted((0.12 * -k, -k * d / 2)), 0.72, 1.98, white, 0.21) + boards(-d / 2, d / 2, 1.82, 2.0, white, 0.8), which, w, d)
        out['Frame'] += side(rail(-d / 2, d / 2, 0.14, 0.15, t) + rail(-d / 2, d / 2, 0.76, 0.12, t) + rail(-d / 2, d / 2, 1.78, 0.12, t) + of('planks', box((-0.1 * k, 0.0, 1.0), (0.13, 0.1, 1.9), t, bevel=0.012)), which, w, d)
    for which in ('front', 'back'):
        out['Frame'] += side(rail(-w / 2, w / 2, 0.14, 0.15, t) + rail(-w / 2 - 0.05, w / 2 + 0.05, 1.93, 0.17, t, 0.05), which, w, d)
    out['Frame'] += side(rail(-w / 2, w / 2, 0.78, 0.13, t), 'back', w, d) + side(of('planks', box((0, -0.02, 2.2), (0.14, 0.1, 0.42), t, bevel=0.012)) + of('planks', box((-0.08, -0.005, 0.4), (0.13, 0.08, 0.5), t, bevel=0.012)), 'front', w, d)
    out['Counter'] = stand(0, -1.12, 1.12, 0.78, -d / 2 - 0.2, -d / 2 + 0.36, '#d9ab7e', thick=0.09)
    out['Roof'] = at(plank_roof(s, 0.98, t, 0.32, 1, 0.07) + ceiling(s, 0.92, '#5b3e2c') + [p for k in (1, -1) for p in verge(s, 0.95 * k, 0.2, 0.14, t, -0.07, ends=None)], turn=90)
    caps = [p for k in (1, -1) for p in both(of('planks', strip(s, 0.95 * k - 0.115, 0.95 * k + 0.115, -0.03, 0.24, 0.17, white, 0.085, 0.085, 4)))]
    out['Roof'] += at(caps, turn=90)
    out['Ridge'] = at(ridge(0.98, 2.68, 0.085, t, 1.75, 0.26, 'planks', square=True, cap_color=white), turn=90)
    out['Curtain'] = curtain(-0.74, 0.74, 1.79, 0.42, [1, 1, 1], '#f1e9df', [waves('#5fb0ab', 0.165, 0.02)] * 3, y=-d / 2 - 0.12, pole='#a8703f', pole_r=0.03, loops='#f1e9df', over=0.24)
    out['Lanterns'] = [p for k in (1, -1) for p in lantern(k * 0.9, -d / 2 - 0.26, 1.8, r=0.165, high=0.33, color='#fff0c4', cap=OAK_DARK, hang=0.09)] + of('planks', [beam((k * 0.9, -d / 2, 1.82), (k * 0.9, -d / 2 - 0.34, 1.82), 0.06, 0.06, '#a8703f') for k in (1, -1)])
    z, y = 0.78, -d / 2 + 0.02
    food = at(tray(0.66, 0.2, 0.07, '#c98f54'), -0.55, y, z) + of('planks', beam((-0.87, y - 0.1, z + 0.13), (-0.23, y - 0.1, z + 0.13), 0.02, 0.035, '#c98f54'), [box((-0.55 + k * 0.32, y - 0.1, z + 0.09), (0.03, 0.02, 0.13), '#c98f54') for k in (1, -1)])
    for i, c in enumerate(('#d5202c', '#f3b21d', '#3f9a2f', '#2869b4')):
        x = -0.79 + 0.16 * i
        food += at(of('glass', loft([(0.24, 0, 0, 0.058, 0.058), (0.3, 0, 0, 0.05, 0.05), (0.34, 0, 0, 0.024, 0.024), (0.41, 0, 0, 0.022, 0.022)], '#cfe0dd', seg=22)) + of('icing', loft([(0, 0, 0, 0.054, 0.054), (0.012, 0, 0, 0.06, 0.06), (0.245, 0, 0, 0.06, 0.06)], c, seg=24)) + of('steel', can(0, 0, 0.4, 0.44, 0.026, 0.026, '#8f9499', seg=16), can(0, 0, 0.43, 0.49, 0.011, 0.011, '#8f9499', seg=10, bevel=0.003)), x, y, z + 0.015)
    food += at(shaver(), 0.22, y + 0.06, z)
    dish = lambda: bowl(0.12, 0.085, '#f6f4ee', {0.95: '#5b8cc0', 0.72: '#7fa9d2', 0.5: '#5b8cc0'})
    food += at(pile_of(dish, 3, 0.07), 0.72, y + 0.0, z)
    out['Food'] = food
    x, y = w / 2 + 0.14, -d / 2 + 0.3
    pole = [tube([(x - 0.02, y - 0.02, 0.62, 0.032), (x + 0.01, y, 1.85, 0.032)], '#b97a3e', seg=14, steps=1, round_ends=False), tube([(x - 0.05, y, 1.79, 0.03), (x + 0.62, y, 1.77, 0.03)], '#b97a3e', seg=14, steps=1, round_ends=False)]
    out['Banner'] = of('planks', pole) + curtain(x + 0.06, x + 0.55, 1.775, 0.82, [1], '#f3ede3', [written('氷', '#2a5fa8', 0.42)], y=y - 0.02, pole=None, wave=0.03, thick=0.016)
    out['Banner'] += of('cloth', [box((x + 0.1 + 0.135 * i, y, 1.772), (0.05, 0.085, 0.09), '#f3ede3', bevel=0.012, outline=0.6) for i in range(4)] + [box((x + 0.0, y - 0.01, q), (0.1, 0.09, 0.045), '#f3ede3', bevel=0.012, outline=0.6) for q in (1.55, 1.1)])
    return out


# ---- 3: rice balls --------------------------------------------------------------------------------------------------------------------

def stall_3():
    w, d, indigo, cream, wood_ = 2.2, 1.25, '#3d4a7a', '#ecd6ae', '#b5713a'
    s = Slope(1.12, 2.0, 2.7, 0.25)
    under = lambda y: s.z(y) - 0.07
    out = {'Frame': posts(w, d, under(d / 2) + 0.03, 0.18, indigo, STONE), 'Walls': inside_floor(w, d)}
    out['Walls'] += side(boards(-w / 2, w / 2, 0.1, 0.8, indigo, 0.25) + wall(-w / 2, w / 2, 0.8, 2.05, cream), 'back', w, d) + side(boards(-w / 2, w / 2, 0.1, 0.64, cream, 0.28), 'front', w, d)
    for which in ('left', 'right'):
        out['Walls'] += side(boards(-d / 2, d / 2, 0.1, 0.84, cream, 0.27) + wall(-d / 2, d / 2, 0.84, 1.95, cream) + wall(-d / 2, d / 2, 1.95, 9, cream, top=under), which, w, d)
        out['Frame'] += side(rail(-d / 2, d / 2, 0.12, 0.13, indigo) + rail(-d / 2, d / 2, 0.87, 0.13, indigo) + rail(-d / 2, d / 2, 1.68, 0.1, indigo) + rail(-d / 2, d / 2, 1.99, 0.16, indigo) + of('planks', box((0, -0.0, 2.3), (0.11, 0.1, 0.55), indigo, bevel=0.012)), which, w, d)
        out.setdefault('Windows', []).extend(side(lattice(0, 1.28, 0.98, 0.64, 6, 3, '#a4673a', line=0.045, bar=0.026), which, w, d))
    out['Frame'] += side(rail(-w / 2, w / 2, 0.13, 0.14, indigo) + rail(-w / 2, w / 2, 0.83, 0.13, indigo) + rail(-w / 2, w / 2, 1.62, 0.11, indigo) + rail(-w / 2, w / 2, 2.0, 0.13, indigo), 'back', w, d) + side(rail(-w / 2, w / 2, 0.13, 0.13, indigo) + rail(-w / 2 - 0.1, w / 2 + 0.1, 2.0, 0.14, indigo, 0.05), 'front', w, d)
    y0 = -d / 2 - 0.38
    out['Counter'] = stand(0, -1.18, 1.18, 0.74, y0, -d / 2 + 0.25, wood_, thick=0.1)
    for x in (-0.72, 0.72):
        out['Counter'] += of('planks', beam((x, -d / 2 + 0.02, 0.3), (x, y0 + 0.08, 0.62), 0.11, 0.1, indigo))
    out['Roof'] = tile_roof(s, 1.36, ROOF, 6, 3, 0.06, 1.75) + ceiling(s, 1.3, '#3a3f5e') + [p for k in (1, -1) for p in verge(s, 1.18 * k, 0.12, 0.14, indigo, 0.05)]
    out['Ridge'] = ridge(1.24, 2.78, 0.1, ROOF, 1.45, 0.22)
    fan = waves('#f3e8d2', 0.21, 0.015)
    out['Curtain'] = curtain(-0.92, 0.92, 1.92, 0.44, [0.9, 1.2, 0.9], '#3b4682', [moved(fan, 0, -0.02), moved(rice_ball(0.16), 0, 0.0), moved(fan, 0, -0.02)], y=-d / 2 - 0.13, pole=wood_, pole_r=0.03, loops='#8a5532', over=0.09)
    out['Lantern'] = hung(-1.13, -d / 2 - 0.27, 1.88, -d / 2, wood_, r=0.155, high=0.42, color='#ffe6a0', cap='#4a3a34')
    out['Shelf'] = shelf(-0.98, 0.98, 1.16, 0.32, '#8a5532', d / 2 - 0.05) + at(boards(-1.0, 1.0, 0.75, 1.98, '#7a4a2e', 0.3, 0.03), 0, d / 2 - 0.09) + of('planks', box((0.12, d / 2 - 0.18, 1.45), (0.07, 0.26, 0.6), '#8a5532'))
    y = d / 2 - 0.21
    out['Shelf'] += at(jar(0.1, 0.2, '#d9d5cb', marks=flower_mark('#4a6fae', 0.055)), -0.42, y, 1.18) + at(steamer(0.13, 2, 0.08), -0.12, y, 1.18) + at(pot(0.19, 0.17, '#8d8f93'), 0.46, y, 1.18)
    z, y = 0.74, -d / 2 - 0.1
    food = at(chopsticks(0.075, 0.17, n=9, long=0.27), -0.98, y - 0.05, z) + at(case(1.2, 0.42, 0.36, '#7a4a35', 0.14), -0.2, y, z) + at(tray(1.12, 0.34, 0.03, '#b98446'), -0.2, y - 0.02, z + 0.03)
    kinds = (dict(plum=True), dict(white='#b9cf8a', specks='#6d8f43'), {}, dict(white='#eccf9d', specks='#a8683a'), dict(specks='#d9a05e'))
    for i, how in enumerate(kinds):
        food += at(onigiri(0.085, seed=i, **how), -0.62 + 0.21 * i, y - 0.08, z + 0.05)
    food += at(tub(0.2, 0.2, '#cf9652', '#a8703a'), 0.78, y - 0.02, z)
    hang = plate(lambda u, v: (0.52 + 0.5 * u, y0 - 0.022 - 0.006 * math.sin(7 * u), z + 0.012 - 0.27 * (1 - v)), 10, 6, 0.014, '#3b4682')
    lie = plate(lambda u, v: (0.52 + 0.5 * u, y0 - 0.024 + 0.3 * v, z + 0.014), 6, 4, 0.012, '#3b4682')
    food += of('cloth', hang, lie) + picture(moved(waves('#f3e8d2', 0.2, 0.014), 0.77, z - 0.17), lambda u, v, lift: (u, y0 - 0.026 - 0.006 * math.sin(7 * (u - 0.52) / 0.5) - lift, v))
    out['Food'] = food
    return out


# ---- 4: ramen --------------------------------------------------------------------------------------------------------------------------------

def stall_4():
    w, d, ochre, beam_, light = 2.3, 1.5, '#dda545', '#8b4f36', '#cf8b47'
    s = Slope(1.28, 2.06, 2.76, 0.0)
    under = lambda y: s.z(y) - 0.07
    out = {'Frame': posts(w, d, under(d / 2) + 0.02, 0.18, beam_, '#8f8a80'), 'Walls': inside_floor(w, d)}
    out['Walls'] += side(wall(-w / 2, w / 2, 0.1, 2.1, ochre), 'back', w, d) + side(boards(-w / 2, w / 2, 0.08, 0.7, '#7b4630', 0.28), 'front', w, d)
    for which in ('left', 'right'):
        out['Walls'] += side(wall(-d / 2, d / 2, 0.1, 1.9, ochre) + wall(-d / 2, d / 2, 1.9, 9, ochre, top=under), which, w, d)
        out['Frame'] += side(rail(-d / 2, d / 2, 0.12, 0.17, beam_) + rail(-d / 2, d / 2, 0.68, 0.11, beam_) + rail(-d / 2, d / 2, 1.88, 0.14, beam_) + of('planks', box((0, 0, 2.22), (0.13, 0.1, 0.62), beam_, bevel=0.012)), which, w, d)
        out.setdefault('Windows', []).extend(side(lattice(0, 1.14, 0.6, 0.6, 4, 3, beam_, '#ffeaa8', line=0.075, bar=0.026), which, w, d))
        eave = Slope(0.24, 1.55, 1.7)
        out.setdefault('Eaves', []).extend(side([p for p in at(tile_roof(eave, 0.44, ROOF, 5, 1, 0.032, 1.2)[:11], 0, 0.02)], which, w, d))
    out['Frame'] += side(rail(-w / 2, w / 2, 0.12, 0.17, beam_) + rail(-w / 2, w / 2, 0.68, 0.11, beam_) + rail(-w / 2, w / 2, 2.02, 0.14, beam_), 'back', w, d) + side(rail(-w / 2 - 0.2, w / 2 + 0.2, 2.0, 0.13, light, 0.2, 0.2) + rail(-w / 2, w / 2, 0.12, 0.1, '#6d3d2b'), 'front', w, d)
    pipe = [(w / 2 + 0.14, d / 2 + 0.16, 1.98, 0.05), (w / 2 + 0.14, d / 2 + 0.16, 1.84, 0.05), (w / 2 + 0.1, d / 2 + 0.02, 1.72, 0.05), (w / 2 + 0.1, d / 2 + 0.0, 1.55, 0.05)]
    out['Gutter'] = of('plain', tube([(-w / 2 - 0.3, d / 2 + 0.44, 1.97, 0.045), (w / 2 + 0.3, d / 2 + 0.44, 1.97, 0.045)], '#8a5145', seg=16, steps=1, round_ends=False), tube([(w / 2 + 0.16, d / 2 + 0.44, 1.97, 0.045), *pipe, (w / 2 + 0.12, d / 2 + 0.06, 0.4, 0.05), (w / 2 + 0.13, d / 2 + 0.16, 0.24, 0.05), (w / 2 + 0.13, d / 2 + 0.2, 0.03, 0.055)], '#8a5145', seg=16, steps=4, round_ends=False), [hoop((w / 2 + 0.1 + 0.02 * i, d / 2 + 0.02 * (1 + i), z), 0.052, 0.014, '#8a5145', seg=20) for i, z in enumerate((1.55, 0.45))])
    y0 = -d / 2 - 0.16
    out['Counter'] = stand(0, -w / 2 + 0.08, w / 2 - 0.08, 0.82, y0, -d / 2 + 0.42, '#d9954a', thick=0.09)
    for i in range(3):
        out.setdefault('Stools', []).extend(at(stool(0.48, r=0.18), -0.62 + 0.62 * i, y0 - 0.22, turn=12 * i))
    out['Roof'] = tile_roof(s, 1.33, ROOF, 6, 4, 0.058, 1.3) + ceiling(s, 1.28, '#5a3527') + [p for k in (1, -1) for p in verge(s, 1.18 * k, 0.12, 0.14, beam_, 0.04)]
    out['Ridge'] = ridge(1.2, 2.86, 0.1, ROOF, 1.5, 0.24, bands=5)
    out['Curtain'] = curtain(-0.85, 0.93, 1.88, 0.44, [1] * 5, '#cd4344', y=-d / 2 - 0.1, pole=light, pole_r=0.026, loops='#cd4344', over=0.14)
    out['Lantern'] = hung(-1.13, -d / 2 - 0.27, 1.87, -d / 2, light, r=0.19, high=0.52, color='#ee4a34', cap='#3d2f2c')
    out['Shelf'] = at(wall(-1.05, 1.05, 0.8, 2.0, '#6f5140', 'plain', 0.03), 0, d / 2 - 0.1) + shelf(-0.62, -0.12, 1.24, 0.26, '#a8653c', d / 2 - 0.1) + of('planks', box((-0.68, d / 2 - 0.2, 1.4), (0.1, 0.16, 0.5), beam_))
    cup = lambda: bowl(0.105, 0.08, '#f4ead9', {0.93: '#b2463a', 0.6: '#d99a80'})
    out['Shelf'] += at(pile_of(cup, 3, 0.045), -0.48, d / 2 - 0.23, 1.26) + at(pile_of(cup, 3, 0.045), -0.25, d / 2 - 0.23, 1.26) + at(ladle(0.36), 0.16, d / 2 - 0.24, 1.72)
    z, y = 0.82, -d / 2 + 0.1
    food = at(chopsticks(0.075, 0.17, '#efe3d0', 9, 0.29, stuff='plain'), -0.88, y - 0.08, z) + at(pile_of(lambda: bowl(0.14, 0.1, '#f4ead9', {0.93: '#b2463a', 0.6: '#d99a80'}), 4, 0.055), -0.55, y - 0.04, z)
    food += at(jar(0.062, 0.14, '#7b3b28', '#5c2a1f'), -0.2, y - 0.06, z) + at(jar(0.058, 0.13, '#efe0c2', '#c88f54'), 0.0, y - 0.1, z)
    food += of('steel', box((0.68, y + 0.12, z + 0.025), (0.5, 0.42, 0.045), '#6a686c', bevel=0.012), hoop((0.68, y + 0.12, z + 0.055), 0.17, 0.012, '#3f3c40', seg=30)) + of('lamp', hoop((0.68, y + 0.12, z + 0.06), 0.13, 0.01, '#62a8ff', outline=0, seg=24)) + at(pot(0.235, 0.32), 0.68, y + 0.12, z + 0.07)
    out['Food'] = food
    return out


# ---- 5: dango --------------------------------------------------------------------------------------------------------------------------------------

PINK, CREAM, MATCHA = '#f0a3ab', '#f6e7c6', '#86a23f'


def stall_5():
    w, d, red, rim, dark = 2.2, 1.25, '#a4563f', '#b8683f', '#5f4c4a'
    s = Slope(1.06, 2.0, 2.68, 0.15)
    under = lambda y: s.z(y) - 0.07
    out = {'Frame': posts(w, d, under(d / 2) + 0.02, 0.18, rim, dark), 'Walls': inside_floor(w, d)}
    out['Walls'] += side(boards(-w / 2, w / 2, 0.1, 0.84, red, 0.17), 'back', w, d) + side(boards(-w / 2, w / 2, 0.1, 0.72, red, 0.17), 'front', w, d)
    out['Walls'] += side(boards(-d / 2, d / 2, 0.1, 9, red, 0.17, top=under), 'left', w, d) + side(boards(-d / 2, d / 2, 0.1, 0.9, red, 0.17) + boards(-d / 2, d / 2, 1.8, 9, red, 0.17, top=under), 'right', w, d)
    for which in ('left', 'right'):
        out['Frame'] += side(rail(-d / 2, d / 2, 0.13, 0.15, red) + rail(-d / 2, d / 2, 0.92, 0.13, red) + rail(-d / 2, d / 2, 1.92 if which == 'left' else 2.02, 0.12, rim) + of('planks', box((0, 0, 2.32), (0.13, 0.1, 0.5), rim, bevel=0.012)), which, w, d)
    out['Windows'] = side(lattice(0, 1.4, 0.9, 0.86, 3, 3, '#8d4a35', '#ffe9b8', line=0.06, bar=0.03), 'right', w, d)
    out['Eaves'] = side(at(shingle_roof(Slope(0.26, 1.88, 2.06), 0.62, dark, 1, 0.22)[:6], 0, 0.02), 'right', w, d)
    out['Frame'] += side(rail(-w / 2, w / 2, 0.13, 0.15, red) + rail(-w / 2, w / 2, 0.88, 0.13, rim, 0.05, 0.14) + rail(-w / 2, w / 2, 2.0, 0.13, rim), 'back', w, d) + side(rail(-w / 2, w / 2, 0.13, 0.15, red) + rail(-w / 2 - 0.08, w / 2 + 0.08, 2.0, 0.12, rim, 0.05), 'front', w, d)
    y0 = -d / 2 - 0.3
    out['Counter'] = stand(0, -1.16, 1.16, 0.8, y0, -d / 2 + 0.3, '#b86a45', thick=0.1)
    seat = [box((0, y0 - 0.3, 0.47), (1.42, 0.34, 0.09), '#c07a4d', bevel=0.02)] + [beam((k * 0.6, y0 - 0.3 + j * 0.16, 0.0), (k * 0.55, y0 - 0.3 + j * 0.1, 0.43), 0.12, 0.1, '#b56c43') for k in (1, -1) for j in (1, -1)] + [box((k * 0.58, y0 - 0.3, 0.14), (0.07, 0.24, 0.06), '#b56c43') for k in (1, -1)]
    out['Bench'] = of('planks', seat)
    out['Roof'] = shingle_roof(s, 1.32, dark, 3, 0.42) + ceiling(s, 1.24, '#5b3427') + [p for k in (1, -1) for p in verge(s, 1.33 * k, 0.16, 0.12, '#7d5c50', -0.09)] + [p for k in (1, -1) for p in verge(s, 1.14 * k, 0.1, 0.13, rim, 0.05)] + rafters(s, 1.05, 5, '#c98046', 0.06)
    out['Ridge'] = ridge(1.24, 2.77, 0.085, '#6a5450', 1.6, 0.2, 'planks', 4, sag=0.03)
    out['Curtain'] = curtain(-0.95, 0.95, 1.92, 0.46, [0.56, 1.0, 0.56], '#a8434c', [blossom('#f3b3a6', 0.105, '#d98a7e'), skewer_mark([PINK, '#f8ecd2', '#93a84a'], 0.085, '#e8b878', 0.22), blossom('#f3b3a6', 0.105, '#d98a7e')], y=-d / 2 - 0.12, pole=None)
    out['Lanterns'] = [p for k in (1, -1) for p in hung(k * 1.12, -d / 2 - 0.3, 1.93, -d / 2, rim, r=0.165, high=0.44, marks=blossom('#e8776d', 0.1, '#f7d9a8'), cap='#3d332f')]
    z, y = 0.8, -d / 2 - 0.02
    tilt = lambda parts: [p.turn(rx=0.75) for p in parts]
    tray_ = tray(0.72, 0.44, 0.07, '#c98247')
    for i in range(4):
        tray_ += [p.move(-0.24 + 0.16 * i, 0, 0.075) for p in at(ball_stick([MATCHA, CREAM, PINK], 0.066, 1.72, long=0.05), turn=90)]
    food = at(tilt(tray_), -0.62, y + 0.02, z + 0.2) + of('planks', [prism(ccw([(-0.16, 0.0), (0.2, 0.0), (0.2, 0.36)]), -0.01, 0.01, '#a8653c').turn(rz=math.pi / 2).move(-0.62 + k * 0.33, y + 0.02, z) for k in (1, -1)])
    food += at(grill(0.56, 0.36, 0.22, '#6d6468'), 0.17, y - 0.02, z)
    for i, c in enumerate((PINK, CREAM, '#9db04c')):
        food += at([p.turn(rx=0.15) for p in at(ball_stick([c] * 3 if i else [PINK] * 3, 0.052, 1.75, long=0.06), turn=62)], 0.05 + 0.13 * i, y - 0.02, z + 0.27)
    food += at(steam(0.34, 3), 0.2, y + 0.08, z + 0.34) + at(sauce_pot(0.14, 0.22, '#7a3724', '#c9a15a'), 0.74, y - 0.06, z)
    out['Food'] = food
    return out


# ---- 6: taiyaki -------------------------------------------------------------------------------------------------------------------------------------------

def stall_6():
    w, d, red, foot = 1.95, 1.3, '#b8453f', '#70504a'
    s = Slope(1.24, 1.9, 2.72, 0.0)
    under = lambda x: s.z(x) - 0.07
    out = {'Frame': posts(w, d, 2.0, 0.18, red, foot), 'Walls': inside_floor(w, d)}
    out['Walls'] += side(boards(-w / 2, w / 2, 0.1, 9, red, 0.17, top=under), 'back', w, d) + side(boards(-w / 2, w / 2, 1.8, 9, red, 0.17, top=under) + boards(-w / 2, w / 2, 0.08, 0.62, red, 0.17), 'front', w, d)
    for which in ('left', 'right'):
        out['Walls'] += side(boards(-d / 2, d / 2, 0.1, 2.0, red, 0.17), which, w, d)
        out['Frame'] += side(rail(-d / 2, d / 2, 0.13, 0.14, red) + rail(-d / 2, d / 2, 0.66, 0.12, red) + rail(-d / 2, d / 2, 1.96, 0.14, red), which, w, d)
        out.setdefault('Windows', []).extend(side(lattice(0, 1.1, 0.66, 0.62, 4, 3, '#8a3c36', '#fbefd2', line=0.05, bar=0.026), which, w, d))
        blind = plate(lambda u, v: (-0.4 + 0.8 * u, -0.075, 1.36 + 0.3 * v), 2, 12, 0.02, '#cf9445')
        roll = [tube([(-0.41, -0.09, 1.66 + 0.035 * j, 0.05), (0.41, -0.09, 1.66 + 0.035 * j, 0.05)], '#d8a050', seg=16, steps=1, round_ends=False) for j in (0,)] + [tube([(-0.4, -0.082, 1.37 + 0.03 * j, 0.0135), (0.4, -0.082, 1.37 + 0.03 * j, 0.0135)], '#d8a050', seg=8, steps=1, round_ends=False, outline=0.5) for j in range(9)]
        out.setdefault('Blinds', []).extend(side(of('planks', blind, roll) + of('plain', [hoop((x, -0.09, 1.66), 0.054, 0.008, '#4a3a34', axis='x', seg=16) for x in (-0.24, 0.24)]), which, w, d))
    for which in ('front', 'back'):
        out['Frame'] += side(rail(-w / 2, w / 2, 0.13, 0.14, red) + rail(-w / 2 - 0.06, w / 2 + 0.06, 1.95, 0.14, red, 0.05), which, w, d)
    out['Frame'] += side(rail(-w / 2, w / 2, 0.66, 0.12, red), 'back', w, d) + side(of('planks', box((0, -0.05, 2.5), (0.13, 0.12, 0.3), red, bevel=0.012)), 'front', w, d) + side(of('planks', box((0, -0.03, 2.5), (0.13, 0.12, 0.3), red, bevel=0.012)), 'back', w, d)
    y0 = -d / 2 - 0.24
    out['Counter'] = stand(1.66, -0.97, 0.97, 0.7, y0 - 0.06, -d / 2 + 0.28, '#b9763c', red, y0 + 0.04, wide=0.17) + of('planks', [box((k * 0.83, y0 + 0.14, 0.32), (0.05, 0.22, 0.6), red) for k in (1, -1)])
    roof = tile_roof(s, 0.86, ROOF, 6, 4, 0.052, 1.35) + ceiling(s, 0.82, '#5a2f2a') + [p for k in (1, -1) for p in verge(s, 0.76 * k, 0.1, 0.13, red, 0.04)]
    out['Roof'] = at(roof, turn=90)
    out['Ridge'] = at(ridge(0.84, 2.82, 0.085, ROOF, 1.55, 0.2, bands=5), turn=90)
    n = len(tile_roof(Slope(0.52, 1.84, 2.06), 1.0, ROOF, 8, 1, 0.042, 1.2)) // 2
    out['Eaves'] = at(tile_roof(Slope(0.52, 1.84, 2.06), 1.0, ROOF, 8, 1, 0.042, 1.2)[:n], 0, -d / 2 + 0.04) + of('planks', [beam((k * 0.93, -d / 2, 1.96), (k * 0.93, -d / 2 - 0.44, 1.8), 0.09, 0.08, red) for k in (1, -1)], box((0, -d / 2 - 0.4, 1.79), (1.9, 0.06, 0.05), red))
    out['Sign'] = at(taiyaki(0.44, '#d8923c', 0.17, wide=0.014), 0.0, -d / 2 - 0.2, 2.24)
    out['Curtain'] = curtain(-0.76, 0.76, 1.74, 0.42, [0.9, 1.15, 0.9], '#c23c3b', [moved(waves('#f0c79a', 0.19, 0.014), 0, -0.03), fish_mark('#f8e6cc', '#c23c3b', 0.19), moved(waves('#f0c79a', 0.19, 0.014), 0, -0.03)], y=-d / 2 - 0.18, pole='#c99a58', pole_r=0.024, loops='#c23c3b', over=0.09)
    out['Lanterns'] = [p for k in (1, -1) for p in hung(k * 0.95, -d / 2 - 0.3, 1.74, -d / 2, red, r=0.15, high=0.34, color='#fbe9b0', bands='#e2583a', cap='#3d332f')]
    out['Shelf'] = at(boards(-w / 2 + 0.1, w / 2 - 0.1, 0.7, 1.95, '#93502f', 0.24, 0.03), 0, d / 2 - 0.1)
    z, y = 0.7, -d / 2 - 0.02
    food = at(case(0.98, 0.46, 0.5, '#7a4638', 0.16, 1), -0.4, y, z)
    for j, zz in enumerate((0.055, 0.275)):
        for i in range(3):
            food += at([p.turn(rx=-0.25) for p in taiyaki(0.135, '#e0a044', 0.055)], -0.7 + 0.29 * i, y - 0.1 + 0.05 * j, z + zz + 0.075)
            food += at([p.turn(rx=-0.25) for p in taiyaki(0.13, '#d8963c', 0.055, False)], -0.68 + 0.29 * i, y + 0.02 + 0.03 * j, z + zz + 0.09)
    food += of('planks', box((0.5, y + 0.12, z + 0.07), (0.5, 0.36, 0.14), '#7a4638', bevel=0.012))
    iron = of('steel', box((0, 0, 0), (0.54, 0.4, 0.05), '#4b474c', bevel=0.014), tube([(0.2, 0.18, 0.02, 0.014), (0.25, 0.3, 0.04, 0.014)], '#4b474c', seg=10, steps=1)) + of('planks', tube([(0.25, 0.3, 0.04, 0.024), (0.31, 0.44, 0.07, 0.026)], '#c78b4c', seg=12, steps=1))
    for i in (-1, 1):
        for j in (-1, 1):
            iron += of('dark', [p.turn(rx=-math.pi / 2).move(i * 0.125, j * 0.09, 0.024) for p in taiyaki(0.1, '#29262b', 0.012, False)])
    food += at([p.turn(rx=0.42) for p in iron], 0.5, y + 0.1, z + 0.24)
    food += at(chopsticks(0.06, 0.13, n=9, long=0.2), 0.46, y - 0.18, z) + at(tub(0.095, 0.17, '#c98f4e', '#a8703a', False), 0.74, y - 0.16, z)
    out['Food'] = food
    return out


# ---- the two carts ------------------------------------------------------------------------------------------------------------------------------------------------

def yakitori():
    out = of('planks', tube([(0, -0.27, 0, 0.0065), (0, 0.17, 0, 0.0065)], '#e4bd7c', seg=8, steps=1))
    for i in range(5):
        y = -0.15 + 0.07 * i
        out += of('icing', blob((0, y, 0), (0.043, 0.034, 0.036), '#7fa04a', p=2.6, seg=14, outline=0.6) if i in (1, 3) else blob((0, y, 0), (0.05, 0.043, 0.043), ('#c2662c', '#b4521f')[i % 4 // 2], p=2.5, seg=18, outline=0.7))
    return out


def stall_7():
    wine, dark, wood_, light = '#7c1f33', '#6d453c', '#7a4c37', '#b8752f'
    x0, x1, d, top = -0.98, 0.98, 0.92, 1.02
    w, mid = x1 - x0, 0.0
    out = {'Frame': posts(w, d, 2.12, 0.13, wood_, None)}
    out['Frame'] += of('plain', [box((k * w / 2, j * d / 2, 0.42), (0.17, 0.17, 0.15), '#5d4e50', bevel=0.02) for k in (1, -1) for j in (1, -1)])
    for which, n in (('front', w), ('back', w), ('left', d), ('right', d)):
        out['Frame'] += side(rail(-n / 2, n / 2, 0.41, 0.12, '#67494a') + rail(-n / 2 - 0.07, n / 2 + 0.07, top - 0.06, 0.13, wood_, 0.05, 0.13), which, w, d)
        k = 3 if n > 1.5 else 1
        out.setdefault('Walls', []).extend(side(of('planks', [box((0, 0.045, z), (n, 0.05, 0.165), light, bevel=0.012, outline=0.6) for z in (0.55, 0.722, 0.88)]), which, w, d))
        if k == 3:
            out['Frame'] += side(of('planks', [box((x, 0.01, 0.7), (0.11, 0.07, 0.5), wood_, bevel=0.01) for x in (-0.36, 0.36)]), which, w, d)
    out['Walls'] += of('planks', box((0, 0, top - 0.02), (w - 0.05, d - 0.05, 0.05), wood_, bevel=0.01))
    s = Slope(0.64, 2.2, 2.52, 0.35)
    out['Roof'] = cloth_roof(s, 1.12, wine) + both(of('planks', [strip(s, k * 1.02 - 0.045, k * 1.02 + 0.045, 0.0, 1.0, 0.08, dark, -0.01, -0.01, 6) for k in (1, -1)]))
    y, z = s.at(0.0, 0.0)
    out['Beams'] = of('planks', [tube([(-1.24, j * y, z - 0.02, 0.062), (1.24, j * y, z - 0.02, 0.062)], '#84503a', seg=18, steps=1, round_ends=False) for j in (1, -1)], tube([(-1.24, 0, 2.55, 0.07), (1.24, 0, 2.55, 0.07)], '#84503a', seg=20, steps=1, round_ends=False), [tube([(k * (1.2), 0, 2.55, 0.095), (k * 1.32, 0, 2.55, 0.095)], '#84503a', seg=20, steps=0, round_ends=False) for k in (1, -1)])
    out['Beams'] += of('planks', [beam((k * 0.98, y, z - 0.06), (k * 0.98, -y, z - 0.06), 0.09, 0.11, wood_) for k in (1, -1)], [box((k * 0.98, 0, 2.34), (0.09, 0.09, 0.34), wood_) for k in (1, -1)])
    out['Ropes'] = [p for k in (1, -1) for j in (1, -1) for p in ropes((k * 1.09, j * y, z - 0.02), (k * 1.17, j * y, z - 0.02), 0.072)] + [p for k in (1, -1) for p in ropes((k * 1.11, 0, 2.55), (k * 1.18, 0, 2.55), 0.085)]
    pale = '#f0d3c0'
    out['Curtain'] = curtain(-0.88, 0.88, 2.1, 0.44, [0.8, 1.15, 0.8], wine, [skewer_mark([pale] * 3, 0.045, pale, 1.1, 1.75, 2.4), hen(pale, 0.17), skewer_mark([pale] * 3, 0.045, pale, 1.1, 1.75, 2.4)], y=-d / 2 - 0.02, pole=None) + at(curtain(-0.88, 0.88, 2.1, 0.3, [1, 1, 1], wine, y=0, pole=None), 0, d / 2 + 0.03, turn=180)
    out['Curtain'] += [p for k in (1, -1) for p in at(curtain(-0.32, 0.32, 2.1, 0.34, [1], wine, y=0, pole=None), k * (w / 2 + 0.0), 0, turn=90 * k)]
    out['Lanterns'] = [p for k in (1, -1) for p in lantern(k * 1.03, -d / 2 - 0.19, 2.12, r=0.16, high=0.42, color='#fbe9bd', marks=hen('#a8362f', 0.09), cap='#3d332f')]
    out['Wheels'] = [p for j in (1, -1) for p in at(wheel(0.42, 0.1, '#a5642f'), 0.44, j * (d / 2 + 0.14), 0.42)] + of('steel', tube([(0.44, -d / 2 - 0.1, 0.42, 0.04), (0.44, d / 2 + 0.1, 0.42, 0.04)], '#5a4a48', seg=12, steps=1))
    for j in (1, -1):
        out['Wheels'] += of('plain', tube([(-0.92, j * 0.3 - 0.035, 0.13, 0.13), (-0.92, j * 0.3 + 0.035, 0.13, 0.13)], '#4a4348', seg=24, steps=0, round_ends=False)) + of('steel', tube([(-0.92, j * 0.3 - 0.05, 0.13, 0.05), (-0.92, j * 0.3 + 0.05, 0.13, 0.05)], '#8b8486', seg=16, steps=0, round_ends=False), [beam((-0.92, j * 0.3 + q * 0.06, 0.13), (-0.86, j * 0.3 + q * 0.06, 0.38), 0.05, 0.018, '#6f686b') for q in (1, -1)])
    grip = [(-0.98, -0.3, 0.98, 0.036), (-1.3, -0.3, 0.98, 0.036), (-1.5, -0.27, 0.98, 0.036), (-1.52, 0.0, 0.98, 0.036), (-1.5, 0.27, 0.98, 0.036), (-1.3, 0.3, 0.98, 0.036), (-0.98, 0.3, 0.98, 0.036)]
    out['Handle'] = of('planks', tube(grip, wood_, seg=16, steps=5)) + ropes((-1.52, -0.17, 0.98), (-1.52, 0.17, 0.98), 0.04, n=13, w=0.0135)
    towel = plate(lambda u, v: (-1.3 + 0.24 * u, -0.342 - 0.004 * math.sin(6 * u), 0.52 + 0.47 * v), 8, 8, 0.014, '#f0e2cb')
    back = plate(lambda u, v: (-1.3 + 0.24 * u, -0.26 + 0.002 * math.sin(6 * u), 0.66 + 0.33 * v), 6, 6, 0.014, '#f0e2cb')
    out['Towel'] = of('cloth', towel, back, box((-1.18, -0.3, 1.018), (0.24, 0.09, 0.018), '#f0e2cb', bevel=0.006)) + picture(moved(hen('#a8362f', 0.07), -1.18, 0.78) + [('#a8362f', fill([(-1.295, a), (-1.065, a), (-1.065, a + 0.018), (-1.295, a + 0.018)])) for a in (0.56, 0.6)], lambda u, v, lift: (u, -0.346 - 0.004 * math.sin(6 * (u + 1.3) / 0.24) - lift, v))
    out['Counter'] = of('planks', box((0.02, -d / 2 - 0.2, 0.83), (1.66, 0.36, 0.05), '#c98b48', bevel=0.014), [beam((x, -d / 2, 0.62), (x, -d / 2 - 0.28, 0.79), 0.06, 0.06, wood_) for x in (-0.62, 0.1)]) + of('planks', box((-0.72, d / 2 + 0.16, 0.92), (0.5, 0.3, 0.05), '#c98b48', bevel=0.014))
    z = top
    food = at(grill(1.22, 0.66, 0.16, '#544c52', 11, False), 0.08, -0.06, z - 0.02)
    for i in range(8):
        food += at(yakitori(), -0.41 + 0.14 * i, -0.06, z + 0.175)
    food += of('planks', [box((-0.76, 0.18, z + 0.075 + 0.125 * i), (0.36, 0.42, 0.115), '#a5692f', bevel=0.012) for i in range(3)], [box((-0.76, -0.035, z + 0.09 + 0.125 * i), (0.1, 0.012, 0.03), '#6d432a', bevel=0.004, outline=0) for i in range(3)])
    steelbox = lambda: of('steel', box((0, 0, 0.09), (0.17, 0.17, 0.18), '#8a878c', bevel=0.012), box((0, 0, 0.185), (0.19, 0.19, 0.03), '#8a878c', bevel=0.01))
    food += at(steelbox(), 0.84, 0.05, z) + at(steelbox(), 0.84, 0.28, z)
    fan = [(0.0, -0.02), (0.06, 0.05)] + [(0.17 * math.sin(a), 0.2 + 0.17 * math.cos(a)) for a in np.linspace(2.4, -2.4, 16)] + [(-0.06, 0.05)]
    food += at(of('planks', prism(ccw(fan), -0.006, 0.006, '#cf9c62', bevel=0.004), tube([(0, 0, 0.12, 0.016), (0, 0, -0.12, 0.018)], '#b07a45', seg=10, steps=1), [tube([(0.02 * math.sin(a), -0.009, 0.05, 0.004), (0.16 * math.sin(a), -0.009, 0.2 + 0.15 * math.cos(a), 0.004)], '#b07a45', seg=6, steps=1, outline=0) for a in np.linspace(-1.5, 1.5, 9)]), 0.66, 0.36, z + 0.13)
    y = -d / 2 - 0.22
    food += at(sauce_pot(0.125, 0.17, '#4d4247', '#c98b52'), -0.52, y, 0.855) + at(jar(0.062, 0.12, '#a34a3a', '#8a3a2c'), 0.22, y, 0.855) + at(chopsticks(0.07, 0.18, n=12, long=0.27), 0.41, y, 0.855) + at(jar(0.07, 0.12, '#4d4a52', '#b8894a', drip='#c9a35c'), 0.62, y, 0.855)
    food += at(tub(0.13, 0.2, '#a8683a', '#77716f', False), -0.72, d / 2 + 0.16, 0.945)
    out['Food'] = food
    return out


def stall_8():
    cloth_, wood_, dark, cream = '#ecd2a0', '#9d5b38', '#7d4a33', '#e8cfa0'
    w, d, top = 1.84, 0.9, 1.0
    out = {'Frame': posts(w - 0.12, d, 2.0, 0.12, wood_, None)}
    for p in out['Frame']:
        p.verts[:, 2] = np.maximum(p.verts[:, 2], 0.42)
    out['Frame'] += of('planks', box((0, 0, top - 0.05), (w + 0.12, d + 0.16, 0.1), '#ad6a3f', bevel=0.02))
    out['Walls'] = of('planks', box((0, 0, 0.44), (w - 0.1, d - 0.06, 0.06), dark))
    out['Walls'] += side(wall(-w / 2 + 0.05, w / 2 - 0.05, 0.45, 0.92, cream, 'plain'), 'front', w, d) + side(boards(-w / 2 + 0.05, w / 2 - 0.05, 0.45, 0.92, wood_, 0.17), 'back', w, d)
    for which in ('left', 'right'):
        out['Walls'] += side(wall(-d / 2, d / 2, 0.45, 0.92, cream, 'plain') if which == 'left' else boards(-d / 2, d / 2, 0.45, 0.92, wood_, 0.17), which, w - 0.1, d)
        out['Frame'] += side(rail(-d / 2, d / 2, 0.46, 0.13, wood_) + (of('planks', box((0, 0, 0.68), (0.09, 0.07, 0.48), wood_)) if which == 'left' else []), which, w - 0.1, d)
        out['Frame'] += side(rail(-d / 2, d / 2, 1.99, 0.09, wood_, 0.04, 0.08), which, w - 0.12, d)
    for which in ('front', 'back'):
        out['Frame'] += side(rail(-w / 2 + 0.05, w / 2 - 0.05, 0.46, 0.13, wood_), which, w, d)
    out['Frame'] += side(of('planks', [box((x, 0, 0.68), (0.09, 0.07, 0.48), wood_) for x in (-0.74, -0.42, -0.1, 0.22, 0.5, 0.78)]), 'front', w, d) + of('planks', [box((0.62, j * 0.33, 0.22), (0.12, 0.12, 0.44), wood_, bevel=0.014) for j in (1, -1)])
    s = Slope(0.72, 2.0, 2.42, 0.35)
    out['Roof'] = cloth_roof(s, 0.98, cloth_, flap=0.2, tongues=5)
    out['Beams'] = of('planks', tube([(-1.12, 0, 2.49, 0.055), (1.1, 0, 2.49, 0.055)], '#8e5138', seg=18, steps=1, round_ends=False), [tube([(k * 1.03, 0, 2.49, 0.09), (k * 1.17, 0, 2.49, 0.095)], '#8e5138', seg=20, steps=0, round_ends=False) for k in (1, -1)], [tube([(-1.02, j * 0.63, 1.985, 0.034), (1.02, j * 0.63, 1.985, 0.034)], '#8e5138', seg=14, steps=1) for j in (1, -1)], [box((k * 0.86, 0, 2.22), (0.08, 0.08, 0.44), wood_) for k in (1, -1)])
    out['Beams'] += both(of('planks', [strip(s, k * 0.86 - 0.04, k * 0.86 + 0.04, 0.05, 1.0, 0.07, wood_, -0.02, -0.02, 6) for k in (1, -1)]))
    out['Ropes'] = of('cloth', [tube([(x, 0.075 * math.cos(a), 2.49 + 0.075 * math.sin(a), 0.018) for a in np.linspace(-0.6, math.pi + 0.6, 12)], '#dcb878', seg=10, flat=0.6, side=(1, 0, 0), steps=1) for x in (-0.66, -0.22, 0.24, 0.66)])
    out['Lantern'] = of('planks', beam((-0.86, -0.02, 2.2), (-1.12, -0.12, 2.2), 0.06, 0.06, wood_)) + lantern(-1.12, -0.12, 2.2, r=0.21, high=0.5, color='#e8442f', cap='#3d2f2c', hang=0.13)
    out['Wheels'] = [p for j in (1, -1) for p in at(wheel(0.42, 0.1, '#a5602f', '#4a4146'), -0.14, j * (d / 2 + 0.14), 0.42)] + of('steel', tube([(-0.14, -d / 2 - 0.1, 0.42, 0.04), (-0.14, d / 2 + 0.1, 0.42, 0.04)], '#5a4a48', seg=12, steps=1))
    for j in (1, -1):
        out.setdefault('Handle', []).extend(of('planks', beam((0.86, j * 0.3, 0.9), (1.62, j * 0.3, 0.93), 0.08, 0.08, wood_), beam((0.9, j * 0.3, 0.6), (1.24, j * 0.3, 0.88), 0.06, 0.06, wood_)) + ropes((1.42, j * 0.3, 0.922), (1.66, j * 0.3, 0.932), 0.052, n=10, w=0.014))
    out['Handle'] += of('planks', beam((1.36, -0.3, 0.92), (1.36, 0.3, 0.92), 0.06, 0.06, wood_))
    z = top
    grey = '#94929a'
    pan = of('steel', box((0, 0, 0.012), (0.98, 0.62, 0.024), grey), [box((0, j * 0.31, 0.15), (1.02, 0.03, 0.3), grey, bevel=0.01) for j in (1, -1)], [box((k * 0.5, 0, 0.15), (0.03, 0.6, 0.3), grey, bevel=0.01) for k in (1, -1)], [box((x, 0, 0.17), (0.02, 0.6, 0.24), grey, bevel=0.006) for x in (-0.165, 0.165)], box((0, 0, 0.17), (0.98, 0.02, 0.24), grey, bevel=0.006))
    pan += of('steel', [tube([(k * 0.51, -0.1, 0.25, 0.014), (k * 0.59, -0.09, 0.29, 0.014), (k * 0.59, 0.09, 0.29, 0.014), (k * 0.51, 0.1, 0.25, 0.014)], grey, seg=10, steps=4) for k in (1, -1)]) + of('jelly' if 'jelly' in STUFFS else 'icing', box((0, 0, 0.2), (0.96, 0.58, 0.02), '#a8703a', bevel=0.002, outline=0))
    eggs = lambda c, r, n: [blob((dx, dy, 0), (r, r, r * 0.85), c, seg=18, outline=0.6) for dx, dy in ((-0.07, 0.0), (0.07, 0.01), (0.0, 0.08), (0.02, -0.07))[:n]]
    lay = lambda parts, i, j: at(parts, -0.33 + 0.33 * i, -0.15 + 0.3 * j, 0.235)
    pan += lay(of('icing', eggs('#f3e6cb', 0.068, 3)), 0, 0) + lay(of('icing', eggs('#eadcc0', 0.066, 2)) + of('baked', eggs('#d79a4a', 0.055, 4)[2:]), 0, 1) + lay(of('baked', blob((0, 0.02, 0.02), (0.075, 0.07, 0.07), '#dda34e'), blob((0.08, -0.05, 0), (0.05, 0.05, 0.04), '#c98a3c')), 1, 1)
    pan += lay(of('plain', [prism([(-0.075, -0.03), (0.075, -0.03), (0.0, 0.085)], -0.02, 0.02, '#8b8386', bevel=0.008).turn(rx=-0.6, rz=0.3 * i).move(0.02 * i, 0.055 * i - 0.05, 0.0) for i in range(3)]), 1, 0) + lay(of('baked', [box((0.05 * i - 0.06, 0.03 * (-1) ** i, 0.01 * i), (0.12, 0.09, 0.03), '#b87a34', bevel=0.01).turn(ry=0.25 * (-1) ** i) for i in range(4)]), 2, 1)
    for dx, dy in ((-0.07, 0.0), (0.07, 0.0), (0.0, 0.08)):
        pan += lay(of('baked', blob((dx, dy, 0), (0.06, 0.058, 0.05), '#e0a24a', seg=18), blob((dx, dy, 0.065), (0.035, 0.035, 0.025), '#e0a24a', seg=14)) + of('cloth', hoop((dx, dy, 0.05), 0.022, 0.007, '#f0dcae', outline=0.4, seg=12)), 2, 0)
    food = at(pan, 0.08, 0.02, z) + at(steam(0.3, 3), 0.0, 0.1, z + 0.32)
    food += at(tub(0.2, 0.19, '#a8653a', '#cfa562', True), -0.66, -0.22, z)
    towel = [plate(lambda u, v: (-0.77 + 0.24 * u, -0.446 - 0.003 * math.sin(7 * u), z + 0.03 + 0.21 * v), 8, 4, 0.012, '#f5efe6'), plate(lambda u, v: (-0.77 + 0.24 * u, -0.446 + 0.28 * v, z + 0.246 + 0.006 * math.sin(9 * v)), 6, 6, 0.012, '#f5efe6')]
    food += of('cloth', towel) + picture(moved(waves('#4a74b4', 0.105, 0.012), -0.65, z + 0.13), lambda u, v, lift: (u, -0.45 - lift, v))
    food += at(chopsticks(0.08, 0.2, '#8a4f32', 8, 0.34), 0.74, 0.0, z) + at(jar(0.105, 0.19, '#f1ece2', '#a8653a', marks=flower_mark('#4a74b4', 0.06)), 0.76, -0.28, z)
    out['Food'] = food
    return out


# ---- 10: soba ---------------------------------------------------------------------------------------------------------------------------------------------------------

def stall_10():
    w, d, indigo, beam_, light, tile_ = 1.86, 1.25, '#424a73', '#8a5a40', '#a96c3f', '#5a5672'
    s = Slope(1.22, 1.98, 2.66, 0.05)
    under = lambda x: s.z(x) - 0.07
    out = {'Frame': posts(w, d, 2.02, 0.17, beam_, '#8d6350', stuff='planks', foot_size=0.24, foot_high=0.17), 'Walls': inside_floor(w, d)}
    out['Walls'] += side(boards(-w / 2, w / 2, 0.1, 9, indigo, 0.21, top=under), 'back', w, d) + side(boards(-w / 2, w / 2, 1.95, 9, indigo, 0.21, top=under) + boards(-w / 2, w / 2, 0.1, 0.72, indigo, 0.21), 'front', w, d)
    for which in ('left', 'right'):
        out['Walls'] += side(boards(-d / 2, d / 2, 0.1, 1.98, indigo, 0.2), which, w, d)
        out['Frame'] += side(rail(-d / 2, d / 2, 0.11, 0.1, '#5a4a5c') + rail(-d / 2, d / 2, 0.66, 0.12, beam_) + rail(-d / 2, d / 2, 1.06, 0.11, beam_) + rail(-d / 2, d / 2, 1.7, 0.11, beam_) + rail(-d / 2 - 0.06, d / 2 + 0.06, 1.99, 0.12, beam_, 0.05), which, w, d)
        bars = of('dark', box((0, 0.01, 1.38), (0.6, 0.03, 0.52), '#4a2f22', outline=0)) + of('planks', [box((x, -0.02, 1.38), (0.07, 0.07, 0.54), beam_) for x in (-0.31, 0.31)], [box((-0.18 + 0.09 * i, -0.02, 1.38), (0.032, 0.04, 0.54), '#c98a4c', bevel=0.006) for i in range(5)])
        out.setdefault('Windows', []).extend(side(bars, which, w, d))
    for which in ('front', 'back'):
        out['Frame'] += side(rail(-w / 2, w / 2, 0.11, 0.1, '#5a4a5c') + rail(-w / 2 - 0.05, w / 2 + 0.05, 2.06 if which == 'front' else 1.86, 0.14, beam_, 0.05), which, w, d)
    out['Frame'] += side(rail(-w / 2, w / 2, 0.76, 0.15, beam_), 'back', w, d) + side(of('planks', box((0, -0.03, 2.32), (0.12, 0.1, 0.4), beam_), box((0, -0.05, 2.52), (0.16, 0.13, 0.1), light, bevel=0.03)), 'front', w, d)
    y0 = -d / 2 - 0.4
    out['Counter'] = stand(0, -1.02, 1.02, 0.8, y0, -d / 2 + 0.26, light, thick=0.09)
    out['Counter'] += bracket(-0.76, y0 + 0.1, -d / 2, 0.72, 0.34, light, 0.12) + bracket(0.76, y0 + 0.1, -d / 2, 0.72, 0.34, light, 0.12)
    roof = tile_roof(s, 1.0, tile_, 6, 4, 0.054, 1.25) + ceiling(s, 0.94, '#5a3a2c') + [p for k in (1, -1) for p in verge(s, 0.82 * k, 0.11, 0.13, light, 0.04)]
    out['Roof'] = at(roof, turn=90)
    out['Ridge'] = at(ridge(0.92, 2.77, 0.09, tile_, 1.55, 0.22), turn=90)
    out['Curtain'] = curtain(-0.68, 0.72, 1.95, 0.4, [1] * 4, '#f3dfbf', y=-d / 2 - 0.12, pole='#8d5634', pole_r=0.028, loops='#f3dfbf', over=0.12)
    out['Lantern'] = hung(-0.93, -d / 2 - 0.27, 1.9, -d / 2, beam_, r=0.165, high=0.42, color='#ffe6a0', cap='#4a3a34')
    y = d / 2 - 0.22
    out['Shelf'] = at(boards(-w / 2 + 0.1, w / 2 - 0.1, 0.75, 1.98, '#9d6238', 0.24, 0.03), 0, d / 2 - 0.08) + of('planks', box((0.1, d / 2 - 0.18, 1.35), (0.07, 0.24, 1.2), '#8d5634')) + shelf(0.12, 0.84, 1.3, 0.28, '#8d5634', d / 2 - 0.08)
    blue = lambda k=1.0: (lambda: bowl(0.13 * k, 0.11 * k, '#efe9dc', {0.95: '#54719f', 0.8: '#54719f', 0.62: '#6d88b2', 0.42: '#54719f'}))
    out['Shelf'] += [p for x in (0.27, 0.5, 0.71) for p in at(blue(0.85)(), x, y, 1.32)]
    z, y = 0.8, -d / 2 + 0.1
    food = of('steel', can(-0.55, y + 0.16, z, z + 0.05, 0.2, 0.18, '#4c474c', seg=28)) + at(pot(0.185, 0.24, '#7f7d7f', False), -0.55, y + 0.16, z + 0.05) + at(steam(0.32, 3), -0.55, y + 0.16, z + 0.32) + at(steamer(0.135, 2, 0.085), -0.18, y + 0.15, z)
    food += at(tray(0.66, 0.34, 0.03, '#7a4a30'), -0.1, y - 0.24, z)
    for x in (-0.26, 0.06):
        c = (x, y - 0.24, z + 0.02)
        food += at(blue()(), *c) + at(of('plain', can(0, 0, 0.075, 0.1, 0.115, 0.118, '#6d4228', seg=28, outline=0)), *c)
        rnd = np.random.default_rng(int(9 + 10 * x))
        for i in range(9):  # noodles
            a0, r0 = rnd.uniform(0, 6.28), rnd.uniform(0.03, 0.085)
            food += at(of('plain', tube([(r0 * math.cos(a0 + t) * (1 + 0.15 * math.sin(3 * t)), r0 * math.sin(a0 + t), 0.112 + 0.012 * math.sin(2 * t + i), 0.0085) for t in np.linspace(0, 3.4, 8)], ('#8a5c3a', '#7a4e30')[i % 2], seg=8, steps=2, outline=0.4)), *c)
        food += at(of('icing', [blob((rnd.uniform(-0.035, 0.035), rnd.uniform(-0.035, 0.035), 0.135 + rnd.uniform(0, 0.02)), (0.014, 0.014, 0.012), ('#6fae3c', '#8cc653')[i % 2], seg=10, rows=8, outline=0.4) for i in range(14)]), *c)
    food += at(chopsticks(0.08, 0.2, n=11, long=0.31), 0.4, y - 0.2, z) + at(jar(0.066, 0.13, '#6d3a2b', '#5a2d22'), 0.59, y - 0.2, z) + at(jar(0.064, 0.13, '#e6dccb', '#cfc0a6'), 0.75, y - 0.22, z) + at(jar(0.062, 0.12, '#9d6238', '#8a5532'), 0.68, y - 0.03, z)
    out['Food'] = food
    return out


MODELS = {f'stall-{i}': thing('stalls', f'stall-{i}', TITLES[f'stall-{i}'], globals()[f'stall_{i}']) for i in range(1, 11) if i != 9}  # 9 is a truck: vehicles_ver02.py
things.MOULDS.update(MODELS)
things.SIZE['stalls'] = 2.0


def build(name):
    things.build(name.replace('-ver02', ''))


if __name__ == '__main__':
    for name in sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else MODELS:
        build(name)
