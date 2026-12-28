# Author: Vu Le Minh
"""The road to the gate: slabs on gravel between curved rows of stones, in the weather of every place.

blender -b --python art3d/scripts/road.py -- garden rain ...       draws the pictures for the game (all without names)
blender -b --python art3d/scripts/road.py -- title                 draws the gravel of the first page from above; its stones are models (path-slab, path-row)
blender -b --python art3d/scripts/road.py -- pieces garden ...     makes one piece of each a model of the library: road-garden, road-rain ...
blender -b --python art3d/scripts/road.py -- show                  puts one piece of each into art3d/blend/showcase/roads.blend

The pictures are taken from where the camera of the game stands, so they fit onto the ground without any change.
Along the road runs v (0 at the gate), across it u; both in metres."""
import math
import random
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector, noise

ART = Path(__file__).resolve().parents[1]
PICTURES = ART.parent / 'public' / 'assets' / 'roads'

WIDE = 2.2          # of the road, and the length of one repeat
BOW = 0.71          # radius of the curved rows
SLABS = 4           # in one repeat
GATE = (2.3, 7.5)   # where the road begins, in tiles of the yard
LONG = 13.6
FADE = 0.36         # how far the gravel strays into the lawn

# The view of the game: see src/entities/iso.ts. CUT is the part of the sheet that the picture shows, SHARP its points for a point of the sheet.
ISO = {'x': 640, 'y': 158, 'w': 56, 'h': 29}
CUT = (-264, 366, 512, 890)
SHARP = 2
TITLE = (-1.75, 2.5, 1.75, 19.0)  # the piece of road (u, v) in the picture of the first page: see src/three/HomeYard.ts

LOOKS = {
    'garden': {'title': 'Home Garden', 'gravel': ['#cbbda7', '#b9aa95', '#ddd2bf', '#a59783', '#c4b8a8'], 'bed': '#a89a84', 'slab': ('#7b838b', '#98a0a6'), 'curb': ('#828a90', '#a0a7aa'),
               'moss': ['#7aad34', '#8fbf40', '#679a2a'], 'grass': ['#5fa52c', '#7cc03e'], 'petals': 26,
               'blades': ['#93c15c', '#a0cc6a', '#86b650', '#a9d374'], 'soil': '#8d8850', 'lawn': '#a9d478', 'pale': '#9ac86a'},
    'rain': {'title': 'Rainy Day', 'gravel': ['#958b7d', '#847a6d', '#a79c8c', '#746b60', '#8c8579'], 'bed': '#6f6558', 'slab': ('#4c5a68', '#66788a'), 'curb': ('#566471', '#71818d'),
             'moss': ['#5fa03a', '#78b848', '#4a8a30'], 'grass': ['#458f38', '#60aa4a'], 'wet': 0.24, 'puddles': True,
             'blades': ['#74a868', '#82b676', '#669c5a', '#8cc080'], 'soil': '#5d5a40', 'under': '#4f5c3c', 'lawn': '#8fbf86', 'pale': '#82b07a'},
    'snow': {'title': 'Snowy Day', 'gravel': ['#a9adb4', '#969ba4', '#bcc1c8', '#8b9099'], 'bed': '#a4abb6', 'slab': ('#78889c', '#93a3b6'), 'curb': ('#8293a6', '#9fafbf'),
             'moss': [], 'grass': ['#7f9c8c', '#9db7aa'], 'snow': True, 'lawn': '#e4edf5'},
    'school': {'title': 'School Yard', 'gravel': ['#d8c4a0', '#c7b18c', '#e6d6b8', '#b39d79', '#cdbb9b'], 'bed': '#b29a74', 'slab': ('#85868a', '#a3a29f'), 'curb': ('#8f8f90', '#b0ada6'),
               'moss': ['#a5ae3e', '#bcc250', '#8d9a34'], 'grass': ['#8fa038', '#aab64a'], 'leaves': (30, ['#f2c230', '#f7d356', '#e9ac22', '#ee8b2c', '#d9502c']),
               'blades': ['#a9b560', '#b7c270', '#9aa852', '#c3cf7c'], 'soil': '#a0935a', 'under': '#a98a58', 'lawn': '#c3cf84', 'pale': '#b2bd76'},
    'sweets': {'title': 'Sweet Shop', 'gravel': ['#ffc4d6', '#ffdde7', '#f7d58c', '#a9dfc8', '#ffcbb0', '#ffb3ca'], 'bed': '#ee9fb6', 'slab': ('#d49a55', '#e9b871'), 'curb': None,
               'moss': ['#ffc4d8', '#ffdbe7', '#ffb0cb'], 'grass': ['#6cc48c', '#8cdaa4'], 'sweet': True,
               'blades': ['#94c682', '#a4d292', '#86ba76', '#b0dca0'], 'under': '#d99bb0', 'lawn': '#b4dba0', 'pale': '#a4c990'},
    'park': {'title': 'Evening Park', 'gravel': ['#bb9a74', '#a58460', '#cfb08a', '#8f7050', '#b3946f'], 'bed': '#8f6f4c', 'slab': ('#7d7672', '#9c938b'), 'curb': ('#877f79', '#a69c92'),
             'moss': ['#93903a', '#a9a34a', '#7c7a2e'], 'grass': ['#a88a30', '#c2a244'], 'leaves': (75, ['#d9402a', '#e4572e', '#c8321f', '#f28c28', '#f2b134']),
             'blades': ['#b79e4c', '#c6ae5c', '#a68c3e', '#d2bc6a'], 'soil': '#94773f', 'under': '#94773f', 'lawn': '#d3bd6c', 'pale': '#c0aa5e'},
}


# ---- paint --------------------------------------------------------------------------------------

def rgb(code):
    """The colour as light, the way Blender counts it."""
    v = [int(code[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in v) + (1.0,)


class Paint:
    def __init__(self, name):
        self.mat = bpy.data.materials.new(name)
        self.mat.use_nodes = True
        self.tree = self.mat.node_tree
        self.skin = self.tree.nodes['Principled BSDF']

    def new(self, kind, **values):
        n = self.tree.nodes.new(f'ShaderNode{kind}')
        for k, v in values.items():
            if k in n.inputs:
                n.inputs[k].default_value = v
            else:
                setattr(n, k, v)
        return n

    def link(self, a, b):
        self.tree.links.new(a, b)


def plain(name, color=None, rough=0.75, bump=0.0, size=30.0, glow=0.0, fade=False):
    """One colour, or the colours painted on the corners. `fade`: how clear it is stands there too."""
    p = Paint(name)
    if color:
        p.skin.inputs['Base Color'].default_value = rgb(color)
    else:
        own = p.new('Attribute', attribute_name='Col')
        p.link(own.outputs['Color'], p.skin.inputs['Base Color'])
        if fade:
            p.link(own.outputs['Alpha'], p.skin.inputs['Alpha'])
    p.skin.inputs['Roughness'].default_value = rough
    if glow:
        p.skin.inputs['Emission Color'].default_value, p.skin.inputs['Emission Strength'].default_value = rgb(color), glow
    if bump:
        where, grain, b = p.new('TexCoord'), p.new('TexNoise', Scale=size, Detail=3.0), p.new('Bump', Strength=bump, Distance=0.02)
        for a, c in ((where.outputs['Object'], grain.inputs['Vector']), (grain.outputs[0], b.inputs['Height']), (b.outputs[0], p.skin.inputs['Normal'])):
            p.link(a, c)
    return p.mat


def stone(name, dark, light, rough=0.7):
    """Cloudy stone with fine grain and a few cracks. Every stone has its own shade."""
    p = Paint(name)
    where, own = p.new('TexCoord'), p.new('Attribute', attribute_name='Col')
    clouds, grain = p.new('TexNoise', Scale=5.0, Detail=4.0), p.new('TexNoise', Scale=60.0, Detail=2.0)
    bend = p.new('TexNoise', Scale=3.0, Detail=2.0)
    cells, crack = p.new('TexVoronoi', Scale=2.4, feature='DISTANCE_TO_EDGE'), p.new('ValToRGB')
    crack.color_ramp.elements[0].color, crack.color_ramp.elements[1].position = (0.42, 0.42, 0.45, 1), 0.016
    shade = p.new('ValToRGB')
    a, b = shade.color_ramp.elements
    a.position, a.color, b.position, b.color = 0.32, rgb(dark), 0.68, rgb(light)
    warp = p.new('MixRGB', blend_type='ADD', Fac=0.35)
    lines, tone = p.new('MixRGB', blend_type='MULTIPLY', Fac=0.55), p.new('MixRGB', blend_type='MULTIPLY', Fac=1.0)
    bump = p.new('Bump', Strength=0.22 if rough > 0.3 else 0.03, Distance=0.02)
    for q, r in ((where.outputs['Object'], clouds.inputs['Vector']), (where.outputs['Object'], grain.inputs['Vector']), (where.outputs['Object'], bend.inputs['Vector']), (where.outputs['Object'], warp.inputs[1]),
                 (bend.outputs['Color'], warp.inputs[2]), (warp.outputs[0], cells.inputs['Vector']), (cells.outputs['Distance'], crack.inputs[0]), (clouds.outputs[0], shade.inputs[0]),
                 (shade.outputs[0], lines.inputs[1]), (crack.outputs[0], lines.inputs[2]), (lines.outputs[0], tone.inputs[1]), (own.outputs['Color'], tone.inputs[2]), (tone.outputs[0], p.skin.inputs['Base Color']),
                 (grain.outputs[0], bump.inputs['Height']), (bump.outputs[0], p.skin.inputs['Normal'])):
        p.link(q, r)
    p.skin.inputs['Roughness'].default_value = rough
    return p.mat


def ink():
    """The dark line around things, as on the figures. Only the camera sees it, so it throws no shadow."""
    p = Paint('ink')
    p.tree.nodes.remove(p.skin)
    line, clear, mix = p.new('Emission', Color=rgb('#2f2624')), p.new('BsdfTransparent'), p.new('MixShader')
    side, ray, off, both = p.new('NewGeometry'), p.new('LightPath'), p.new('Math', operation='SUBTRACT'), p.new('Math', operation='MAXIMUM')
    off.inputs[0].default_value = 1.0
    for a, b in ((ray.outputs['Is Camera Ray'], off.inputs[1]), (side.outputs['Backfacing'], both.inputs[0]), (off.outputs[0], both.inputs[1]), (both.outputs[0], mix.inputs[0]), (line.outputs[0], mix.inputs[1]),
                 (clear.outputs[0], mix.inputs[2]), (mix.outputs[0], p.tree.nodes['Material Output'].inputs['Surface'])):
        p.link(a, b)
    p.mat.surface_render_method = 'BLENDED'
    return p.mat


# ---- shapes -------------------------------------------------------------------------------------

class Heap:
    """Collects many small things with a colour each, and makes one mesh of them."""

    def __init__(self):
        self.verts, self.faces, self.colors, self.n = [], [], [], 0

    def add(self, verts, faces, color):
        verts = np.asarray(verts, float)
        self.verts.append(verts)
        self.faces += [tuple(self.n + i for i in f) for f in faces]
        color = np.asarray(rgb(color) if isinstance(color, str) else color, float)
        self.colors.append(color if color.ndim == 2 else np.tile(color, (len(verts), 1)))
        self.n += len(verts)

    def mesh(self, name, material, root, smooth=True, line=0.0, bevel=0.0):
        if not self.n:
            return None
        me = bpy.data.meshes.new(name)
        me.from_pydata(np.concatenate(self.verts).tolist(), [], self.faces)
        me.attributes.new('Col', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', np.concatenate(self.colors).ravel())
        me.polygons.foreach_set('use_smooth', [smooth] * len(me.polygons))
        me.materials.append(material)
        o = bpy.data.objects.new(name, me)
        o.parent = root
        bpy.context.scene.collection.objects.link(o)
        if bevel:
            m = o.modifiers.new('soft edges', 'BEVEL')
            m.width, m.segments, m.limit_method, m.angle_limit = bevel, 2, 'ANGLE', math.radians(28)
        if line:
            me.materials.append(INK)
            m = o.modifiers.new('line', 'SOLIDIFY')
            m.thickness, m.offset, m.use_flip_normals, m.material_offset, m.use_rim = line, 1, True, 1, False
        return o


def ball(steps=0):
    """Corners and faces of a round pebble."""
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=steps + 1, radius=1)
    out = np.array([v.co for v in bm.verts]), [tuple(v.index for v in f.verts) for f in bm.faces]
    bm.free()
    return out


PEBBLE, ROUND = ball(0), ball(1)
gray = lambda v: (v, v, v, 1.0)


class Slab:
    """A big flat stone: an uneven outline, a sloping rim and a top with a few facets."""

    def __init__(self, rnd, u, v, wide, deep, even=False):
        self.u, self.v, self.r = u, v, max(wide, deep)
        n = 26 if even else rnd.choice((8, 9))
        self.rim = []
        for i in range(n):
            a = (i + (0 if even else rnd.uniform(-0.25, 0.25))) / n * 2 * math.pi
            k = (abs(math.cos(a)) ** 2.6 + abs(math.sin(a)) ** 2.6) ** (-1 / 2.6) if not even else 1 + 0.03 * math.sin(a * 3 + u * 9)
            k *= rnd.uniform(0.985, 1.015) if even else rnd.uniform(0.9, 1.06)
            self.rim.append((math.cos(a) * wide * k, math.sin(a) * deep * k))
        self.rnd, self.even = rnd, even

    def holds(self, u, v, more=0.0):
        """Whether a point lies on it."""
        x, y = u - self.u, v - self.v
        if math.hypot(x, y) > self.r * 1.5 + more:
            return False
        a, n = math.atan2(y, x), len(self.rim)
        best = min(range(n), key=lambda i: abs((math.atan2(self.rim[i][1], self.rim[i][0]) - a + math.pi) % (2 * math.pi) - math.pi))
        return math.hypot(x, y) < math.hypot(*self.rim[best]) * 0.98 + more

    def into(self, heap, high=0.075):
        rnd, n = self.rnd, len(self.rim)
        ring = lambda k, z, wob=0.0: [(self.u + x * k, -(self.v + y * k), z + rnd.uniform(-wob, wob)) for x, y in self.rim]
        wob = 0.0 if self.even else 0.007
        verts = ring(1.0, -0.02) + ring(1.0, high * 0.55) + ring(0.86, high, wob)
        loops = 3
        if not self.even:
            verts += ring(0.48, high + 0.006, 0.017)
            loops = 4
        verts.append((self.u, -self.v, high + (0.006 if self.even else 0.0)))
        # Along v the picture is mirrored, so the faces turn the other way round.
        faces = [(k * n + (i + 1) % n, k * n + i, (k + 1) * n + i, (k + 1) * n + (i + 1) % n) for k in range(loops - 1) for i in range(n)]
        faces += [((loops - 1) * n + (i + 1) % n, (loops - 1) * n + i, len(verts) - 1) for i in range(n)]
        heap.add(verts, faces, gray(rnd.uniform(0.88, 1.08)))


def block(u, v, turn, wide, deep, high, rnd):
    """One stone of the curved rows."""
    c, s = math.cos(turn), math.sin(turn)
    verts = []
    for z, k in ((-0.02, 1.0), (high * 0.75, 1.0), (high, 0.86)):
        for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            x, y = x * wide / 2 * k * rnd.uniform(0.93, 1.05), y * deep / 2 * k * rnd.uniform(0.93, 1.05)
            verts.append((u + x * c - y * s, -(v + x * s + y * c), z + (rnd.uniform(-0.006, 0.006) if z == high else 0)))
    faces = [(k * 4 + (i + 1) % 4, k * 4 + i, k * 4 + 4 + i, k * 4 + 4 + (i + 1) % 4) for k in (0, 1) for i in range(4)] + [(11, 10, 9, 8)]
    return verts, faces


def tuft(heap, rnd, u, v, high, colors, tip=None):
    for _ in range(rnd.randint(5, 8)):
        a, lean, h, w = rnd.uniform(0, 2 * math.pi), rnd.uniform(0.25, 0.75), high * rnd.uniform(0.6, 1.1), rnd.uniform(0.011, 0.017)
        x, y = math.cos(a), math.sin(a)
        verts = []
        for k, t in enumerate((0, 0.4, 0.75)):
            out, z, half = lean * h * t * t, h * t * (1 - 0.18 * t), w * (1, 0.85, 0.5)[k]
            verts += [(u + x * out - y * half, -(v + y * out + x * half), z), (u + x * out + y * half, -(v + y * out - x * half), z)]
        verts.append((u + x * lean * h, -(v + y * lean * h), h * 0.82))
        heap.add(verts, [(0, 1, 3, 2), (2, 3, 5, 4), (4, 5, 6)], tip if tip and rnd.random() < 0.6 else rnd.choice(colors))


MAPLE = [(0, 0.5), (0.09, 0.3), (0.17, 0.33), (0.15, 0.14), (0.3, 0.27), (0.33, 0.17), (0.47, 0.17), (0.38, 0.03), (0.43, -0.03), (0.16, -0.2), (0.18, -0.29), (0.02, -0.25), (0.02, -0.48)]
MAPLE = MAPLE + [(-x, y) for x, y in reversed(MAPLE[1:])]
GINKGO = [(0.02, -0.5), (0.05, -0.18)] + [(0.5 * math.sin(a), -0.18 + (0.6 if abs(a) > 0.12 else 0.42) * math.cos(a)) for a in (1.25, 1.0, 0.75, 0.5, 0.25, 0.0, -0.25, -0.5, -0.75, -1.0, -1.25)] + [(-0.05, -0.18), (-0.02, -0.5)]
PETAL = [(0.32 * math.sin(a) * (1 - 0.3 * math.cos(a)), 0.45 * math.cos(a)) for a in (2 * math.pi * i / 12 for i in range(12))]


def leaf(heap, rnd, shape, u, v, z, size, color):
    a, roll = rnd.uniform(0, 2 * math.pi), rnd.uniform(0.1, 0.5)
    c, s = math.cos(a), math.sin(a)
    at = lambda x, y: (u + (x * c - y * s) * size, -(v + (x * s + y * c) * size), z + 0.012 + size * (roll * x * x + 0.25 * y * y))
    n = len(shape)
    heap.add([at(x, y) for x, y in shape] + [at(0, 0)], [((i + 1) % n, i, n) for i in range(n)], color)


# ---- where the road ends ------------------------------------------------------------------------

smooth = lambda t: (lambda k: k * k * (3 - 2 * k))(max(0.0, min(1.0, t)))


class Border:
    """The gravel ends at the curved rows, and between them it strays into the lawn."""

    def __init__(self, rnd, seed, even=False):
        self.seed, self.half = seed, WIDE / 2
        if even:  # the first page is seen from low down, where many rows would hide the gravel
            self.bays = {(k, side): (k * WIDE + self.half, BOW if k in (1, 3, 5, 7) else 0) for k in range(-2, 9) for side in (-1, 1)}
            return
        self.bays = {(k, side): (k * WIDE + self.half + rnd.uniform(-0.09, 0.09), BOW * rnd.uniform(0.86, 1.04)) for k in range(-2, 9) for side in (-1, 1)}

    def bay(self, v, side):
        return self.bays[max(-2, min(8, math.floor(v / WIDE))), side]

    def inside(self, u, v):
        """Metres to the border (less than 0 in the lawn), and how freely the gravel strays there."""
        side = 1 if u > 0 else -1
        x, (m, r) = abs(u), self.bay(v, side)
        if x < self.half:
            free = smooth((x - self.half + 0.2) / 0.25)
            return min(self.half - x + 0.05, math.hypot(x - self.half, v - m) - r), free
        return -math.hypot(x - self.half, max(0.0, r - abs(v - m))), 1.0

    def gravel(self, u, v):
        """How much of the ground is gravel: 1 on the road, 0 in the lawn, in uneven tongues between."""
        s, free = self.inside(u, v)
        if s > 0.3:
            return 1.0
        rough = noise.noise(Vector((u * 2.6, v * 2.6, self.seed))) * 0.75 + noise.noise(Vector((u * 7, v * 7, self.seed + 4))) * 0.4
        return smooth(0.92 + (s - 0.06 * free) / (0.07 + (FADE - 0.07) * free) + rough * free)


    def cream(self, u, v):
        """Metres to the edge of the icing under the sugar, which has run into the lawn in round tongues."""
        s, free = self.inside(u, v)
        return s + 0.02 + free * (0.2 + 0.26 * noise.noise(Vector((u * 2.2, v * 2.6, self.seed + 9))))


def unseen(o):
    """Something thin that fades out throws no shadow on the lawn, or a dark seam would show."""
    o.visible_shadow = o.visible_diffuse = False


def mixed(a, b, t, clear):
    a, b = rgb(a), rgb(b)
    return (*(p + (q - p) * t for p, q in zip(a[:3], b[:3])), clear)


def sheet(us, vs, at):
    """A net of corners; at(u, v) gives the height and the colour of each."""
    verts, colors = [], []
    for v in vs:
        for u in us:
            z, color = at(u, v)
            verts.append((u, -v, z))
            colors.append(color)
    m = len(us)
    faces = [(k * m + i, (k + 1) * m + i, (k + 1) * m + i + 1, k * m + i + 1) for k in range(len(vs) - 1) for i in range(m - 1)]
    return verts, [f for f in faces if max(colors[i][3] for i in f) > 0.004], np.array(colors)


# ---- the road -----------------------------------------------------------------------------------

def road(place, v0, v1, at=(0, 0), seed=7, inner=False, earth=False, bare=False):
    """Everything between v0 and v1. `inner`: the slabs behind the gate too; `earth`: a slice of the ground under it;
    `bare`: without the stones."""
    look, rnd = LOOKS[place], random.Random(seed)
    root = bpy.data.objects.new(f'road-{place}', None)
    root.location = (*at, 0)
    root.empty_display_size = 0.2
    bpy.context.scene.collection.objects.link(root)
    snow, sweet, wet = look.get('snow'), look.get('sweet'), look.get('wet')
    half = WIDE / 2
    wave = lambda v, side: 0 if earth else 0.05 * noise.noise(Vector((v * 2.3, side * 7.7, seed)))
    edge = lambda v, side: half + wave(v, side)
    border = None if earth else Border(random.Random(seed + 1), seed, bare)
    rows = [(k * WIDE + half, BOW, side) for k in range(-2, 9) for side in (-1, 1)] if earth else [(*b, side) for (_, side), b in border.bays.items()]  # the curved rows

    # ---- slabs
    slabs = []
    step = WIDE / SLABS
    for i in range(math.ceil(v0 / step - 0.5), math.floor(v1 / step + 0.5)):
        v = (i + 0.5) * step
        slabs.append(Slab(rnd, 0.1 * (1 if i % 2 else -1) * rnd.uniform(0.6, 1.2), v, rnd.uniform(0.33, 0.38), rnd.uniform(0.225, 0.25), sweet))
    if bare:
        slabs = []
    if inner:
        slabs += [Slab(rnd, u, v, 0.33, 0.225, sweet) for u, v in ((-0.02, -0.42), (-0.2, -0.98), (-0.12, -1.52))]
    stones = Heap()
    for s in slabs:
        s.into(stones)
    skin = stone('slab', *look['slab'], wet or (0.45 if snow else 0.72))
    stones.mesh('slabs', skin, root, smooth=False, line=0.011, bevel=0.012)
    if inner:  # the slabs in the yard lie in a little soil
        soil, color = Heap(), '#9fb0c4' if snow else look.get('under', '#6f6a34')
        for s in slabs[-3:]:
            def at(x, y):
                far = math.hypot(x / 0.36, y / 0.25) + 0.3 * noise.noise(Vector((x * 7 + s.v, y * 7, 1)))
                return 0.003, mixed(color, color, 0, 0.75 * (1 - smooth((far - 0.95) / 0.45)))
            verts, faces, colors = sheet(np.arange(-0.65, 0.651, 0.03), np.arange(-0.5, 0.501, 0.03), at)
            soil.add(np.array(verts) + (s.u, -s.v, 0), faces, colors)
        unseen(soil.mesh('soil under slabs', plain('under', None, 0.95, fade=True), root, smooth=False))
    on_slab = lambda u, v, more=0.0: next((s for s in slabs if s.holds(u, v, more)), None)

    # ---- curved rows
    curb, curb_spots = Heap(), []
    count = 11
    for m, bow, side in rows:
        if not bow:
            continue
        for i in range(count):
            a = (i + 0.5) / count * math.pi - math.pi / 2
            u, v = side * (half - bow * math.cos(a)), m + bow * math.sin(a)
            if not v0 + 0.04 < v < v1 - 0.04:
                continue
            sunk = 0 if earth else 0.03 * rnd.random() * (i in (0, count - 1))  # the ends sink into the lawn
            color = rgb(('#ff9fbf', '#fffaf5', '#a8e6cf', '#fffaf5')[i % 4]) if sweet else gray(rnd.uniform(0.86, 1.1))
            curb.add(*block(u, v, -side * a + (math.pi / 2), 0.185 * bow / BOW, 0.15, 0.085 * rnd.uniform(0.92, 1.12) - sunk, rnd), color)
            curb_spots.append((u, v, a, side, bow))
    curb = Heap() if bare else curb
    curb.mesh('curved rows', plain('candy', None, 0.22) if sweet else stone('curb', *look['curb'], wet or 0.75), root, smooth=False, line=0.01, bevel=0.022)

    # ---- the bed and its gravel
    bed, n = Heap(), max(4, round((v1 - v0) * 12))
    lines = [v0 + (v1 - v0) * i / n for i in range(n + 1)]
    reach = 0.8 if snow else half + 0.7
    if earth:
        bed.add([p for v in lines for p in ((-edge(v, -1), -v, 0.004), (edge(v, 1), -v, 0.004))], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)], look['bed'])
    else:  # towards the lawn it turns into soil and fades away
        def icing(u, v):
            d = border.cream(u, v)
            return 0.004 + 0.03 * math.sqrt(smooth(d / 0.09)), mixed('#f0a3bd', '#f7bccd', smooth(d / 0.12), smooth(d / 0.02 + 0.5))

        def at(u, v):
            g = 1.0 if snow else border.gravel(u, v)
            return 0.004, mixed(look.get('soil', look['bed']), look['bed'], smooth(g * 1.4 - 0.3), smooth(g * 1.25))
        fine = 0.02 if sweet else 0.04
        bed.add(*sheet(np.arange(-reach, reach + 0.01, fine), np.arange(v0, v1 + 0.01, fine), icing if sweet else at))
    iced = bool(sweet) and not earth
    bed = bed.mesh('bed', plain('bed', None, 0.3 if iced else (wet or 0) * 2 + 0.3 if wet else 0.9, 0 if iced else 0.5, 40, fade=not earth), root, smooth=iced)
    if not earth:
        unseen(bed)
    puddles = []
    if look.get('puddles'):
        if not earth:  # in the mouths between the rows they reach into the lawn
            for k in range(1, 7):
                side = 1 if k % 2 else -1
                puddles += [(side * rnd.uniform(1.12, 1.24), k * WIDE + rnd.uniform(-0.08, 0.08), 0.36, 0.31, rnd.uniform(0, 9)), (-side * 0.76, k * WIDE + rnd.uniform(-0.06, 0.06), 0.2, 0.19, rnd.uniform(0, 9))]
        for k in range(-1, 9) if earth else ():  # where the road is wide, and in some of the bays
            for u, v, size in ((0.74, k * WIDE + rnd.uniform(-0.1, 0.1), 1), (-0.76, k * WIDE + rnd.uniform(-0.1, 0.1), 0.85), (rnd.choice((-0.86, 0.86)), (k + 0.5) * WIDE, 0.7)):
                if v0 + 0.25 < v < v1 - 0.25:
                    puddles.append((u, v, 0.25 * size, 0.24 * size, rnd.uniform(0, 9)))
    in_puddle = lambda u, v: any(((u - a) / b) ** 2 + ((v - c) / d) ** 2 < 0.9 for a, c, b, d, _ in puddles)
    gravel = Heap()
    broad = half + 0.03 if earth else reach
    for _ in range(round((v1 - v0) * broad * 2 * 1150)):
        u, v = rnd.uniform(-broad, broad), rnd.uniform(v0, v1)
        if (abs(u) > half + 0.01 if earth else rnd.random() > border.gravel(u, v) ** 1.6 + 0.012) or on_slab(u, v) or in_puddle(u, v):
            continue
        r = rnd.uniform(0.013, 0.03) * (1.25 if sweet else 1)
        a = rnd.uniform(0, math.pi)
        c, s, flat = math.cos(a), math.sin(a), 1 if sweet else rnd.uniform(0.65, 1)
        p = PEBBLE[0] * (r, r * flat, r * (0.9 if sweet else 0.6))
        up = 0.027 if sweet and not earth and border.cream(u, v) > 0.06 else 0
        gravel.add(np.column_stack([p[:, 0] * c - p[:, 1] * s + u, p[:, 0] * s + p[:, 1] * c - v, p[:, 2] + 0.007 + up]), PEBBLE[1], rnd.choice(look['gravel']))
    gravel.mesh('gravel', plain('gravel', None, 0.35 if wet or sweet else 0.85), root)

    # ---- moss behind the rows, and grass
    moss, grass = Heap(), Heap()
    for u, v, a, side, bow in curb_spots:
        out = lambda d: (side * (half - (bow - d) * math.cos(a)), v + (-d) * math.sin(a))
        if look['moss'] and noise.noise(Vector((u * 2, v * 1.3, 3))) > -0.28:
            for _ in range(rnd.randint(22, 32)):
                x, y = out(0.07 + 0.15 * rnd.random() ** 1.5 if not sweet else rnd.uniform(0.08, 0.15))
                x, y = x + rnd.uniform(-0.06, 0.06), y + rnd.uniform(-0.09, 0.09)
                if v0 + 0.02 < y < v1 - 0.02 and abs(x) < half:
                    r = rnd.uniform(0.018, 0.036)
                    moss.add(ROUND[0] * (r, r, r * 0.75) + (x, -y, 0.012), ROUND[1], rnd.choice(look['moss']))
        if rnd.random() < 0.3:
            x, y = out(rnd.choice((-0.1, 0.13)))
            if v0 + 0.05 < y < v1 - 0.05 and abs(x) < half + 0.05 and not on_slab(x, y):
                tuft(grass, rnd, x, y, rnd.uniform(0.13, 0.2), look['grass'], '#f4f8fd' if snow else None)
    if not earth:
        verge(root, rnd, look, v0, v1, border, grass, [s for s in slabs if s.v < 0] if place in ('garden', 'rain', 'park') else [], in_puddle)
    moss.mesh('moss', plain('moss', None, 0.8 if not sweet else 0.35, 0.4 if not sweet else 0, 90), root)
    grass = Heap() if bare else grass
    grass.mesh('grass', plain('grass', None, 0.7), root, line=0)

    # ---- the weather
    if puddles:
        water, shore = Heap(), Heap()
        for u, v, a, b, turn in puddles:
            blot = lambda k: [(u + math.cos(t) * a * k * (1 + 0.12 * math.sin(3 * t + turn)), v + math.sin(t) * b * k * (1 + 0.12 * math.sin(2 * t + turn))) for t in (2 * math.pi * i / 40 for i in range(40))]
            for heap, k, z, color in ((shore, 1.12, 0.009, '#5a5348'), (water, 1.0, 0.012, '#6fa9c8'), (water, 0.72, 0.013, '#86bdd8')):
                heap.add([(x, -y, z) for x, y in blot(k)] + [(u, -v, z)], [((i + 1) % 40, i, 40) for i in range(40)], color)
            for r in (0.35, 0.62):  # where drops have fallen
                ring = [(u + 0.2 * a + math.cos(t) * a * r, -(v + math.sin(t) * a * r * 0.7), 0.015) for t in (2 * math.pi * i / 32 for i in range(32))]
                inner_ring = [(u + 0.2 * a + (x - u - 0.2 * a) * 0.9, -v + (y + v) * 0.9, z) for x, y, z in ring]
                if r * a < b * 0.8:
                    water.add(ring + inner_ring, [(i, (i + 1) % 32, 32 + (i + 1) % 32, 32 + i) for i in range(32)], '#d6eef9')
        shore.mesh('shore', plain('shore', None, 0.4), root, smooth=False)
        water.mesh('water', plain('water', None, 0.08), root, smooth=False)
    if snow:
        blanket(root, rnd, v0, v1, edge, slabs, border, curb_spots, earth)
    if look.get('petals'):
        petals = Heap()
        for _ in range(round((v1 - v0) / WIDE * look['petals'] / (3 if earth else 2))):
            u, v = rnd.uniform(-half, half) if earth else rnd.uniform(-1.9, 1.9), rnd.uniform(v0 + 0.1, v1 - 0.1)
            leaf(petals, rnd, PETAL, u, v, 0.08 if on_slab(u, v) else 0.02, rnd.uniform(0.075, 0.1), rnd.choice(['#ffb7cf', '#ffd3e1', '#ff9fbe']))
        petals.mesh('petals', plain('petal', None, 0.6), root, smooth=False)
    if look.get('leaves'):
        many, colors = look['leaves']
        leaves = Heap()
        for _ in range(round((v1 - v0) / WIDE * many * (1 if earth else 1.15))):
            v = rnd.uniform(v0 + 0.1, v1 - 0.1)
            u = rnd.choice((-1, 1)) * half * (1 - rnd.random() ** 1.6) if rnd.random() < 0.75 else rnd.uniform(-half, half)  # the wind sweeps them to the sides
            if not earth and rnd.random() < 0.72:  # most of them against the rows and in the grass, ever fewer further out
                u = rnd.choice((-1, 1)) * (half * 0.86 + abs(rnd.gauss(0, 0.42)) - 0.12)
            color = rnd.choice(colors)
            shape = GINKGO if place == 'school' and color in colors[:3] else MAPLE
            low = rnd.uniform(0.025, 0.05) if earth else rnd.uniform(0.0, 0.012) + 0.012 * border.gravel(u, v)
            leaf(leaves, rnd, shape, u, v, 0.085 if on_slab(u, v, 0.03) else low, rnd.uniform(0.15, 0.21) if earth else rnd.uniform(0.24, 0.33), color)
        leaves.mesh('leaves', plain('leaf', None, 0.65), root, smooth=False, line=0.004 if earth else 0.007)
    if sweet:
        chips = Heap()
        for s in slabs:
            for _ in range(9):
                a, k = rnd.uniform(0, 2 * math.pi), rnd.uniform(0.1, 0.78)
                r = rnd.uniform(0.024, 0.038)
                chips.add(ROUND[0] * (r, r * 0.85, r * 0.7) + (s.u + math.cos(a) * 0.35 * k, -(s.v + math.sin(a) * 0.235 * k), 0.082), ROUND[1], rnd.choice(['#5a3322', '#6b3d28']))
        chips.mesh('chocolate chips', plain('chocolate', None, 0.35), root)
    if earth:
        ground(root, look, v0, v1, rnd)
    return root


def verge(root, rnd, look, v0, v1, border, grass, inner, in_puddle):
    """The lawn along the road: short grass that thins out, taller tufts at the stones, and a few stones that lie in it."""
    half, snow = WIDE / 2, look.get('snow')
    if snow:
        for _ in range(round((v1 - v0) * 1.6)):  # dry grass that looks out of the snow, in bunches
            side, v = rnd.choice((-1, 1)), rnd.uniform(v0 + 0.4, v1)
            for _ in range(rnd.randint(1, 3)):
                tuft(grass, rnd, side * (half + rnd.uniform(-0.25, 0.45)), v + rnd.uniform(-0.12, 0.12), rnd.uniform(0.1, 0.17), look['grass'], '#f4f8fd')
    else:
        lawn = Heap()
        blades = look.get('blades', look['grass'])
        for _ in range(round((v1 - v0) * 2 * 1.75 * 520)):
            u, v = rnd.choice((-1, 1)) * rnd.uniform(0.35, 2.1), rnd.uniform(v0 + 0.03, v1)
            s, free = border.inside(u, v)
            if s > 0.1 or in_puddle(u, v) or (look.get('sweet') and border.cream(u, v) > -0.02):
                continue
            patch = noise.noise(Vector((u * 1.7, v * 1.7, 21)))
            thick = (1 - smooth((-s - 0.12) / 0.75) + 0.02) * smooth(0.75 + patch * 1.3)
            if rnd.random() < thick * (1 - 0.85 * border.gravel(u, v)):
                far = smooth((-s - 0.1) / 0.8)  # further out it is shorter and has the colour of the lawn
                tuft(lawn, rnd, u, v, rnd.uniform(0.055, 0.1) * (1 - 0.35 * far), [mixed(c, look.get('pale', c), 0.8 * far, 1) for c in blades])
        for s in inner:
            for _ in range(46):
                a, k = rnd.uniform(0, 2 * math.pi), 1.08 + 0.4 * rnd.random() ** 1.6
                u, v = s.u + math.cos(a) * 0.35 * k, s.v + math.sin(a) * 0.25 * k
                if v < -0.12 and not any(q.holds(u, v, 0.02) for q in inner):
                    tuft(lawn, rnd, u, v, rnd.uniform(0.04, 0.075), blades)
        unseen(lawn.mesh('lawn', plain('blade', None, 0.8), root))
        for _ in range(round((v1 - v0) * 4)):
            u, v = rnd.choice((-1, 1)) * (half + rnd.uniform(-0.3, 0.25)), rnd.uniform(v0 + 0.3, v1)
            if border.gravel(u, v) < 0.6 and not in_puddle(u, v):
                tuft(grass, rnd, u, v, rnd.uniform(0.1, 0.16), look['grass'])
    stray = Heap()
    for _ in range(round((v1 - v0) * 1.5)):
        u, v = rnd.choice((-1, 1)) * (half + rnd.uniform(0.05, 0.6)), rnd.uniform(v0 + 0.5, v1)
        size = rnd.uniform(0.05, 0.11)
        if in_puddle(u, v):
            continue
        if look.get('sweet'):  # gumdrops
            stray.add(ROUND[0] * (size * 0.75, size * 0.75, size * 0.8) + (u, -v, size * 0.3), ROUND[1], rnd.choice(['#ff9fbf', '#a8e6cf', '#ffd98a', '#c9b3f2']))
            continue
        n = Slab(rnd, u, v, size, size * rnd.uniform(0.65, 0.85))
        n.into(stray, size * 0.75)
        if not snow:
            for _ in range(5):
                a = rnd.uniform(0, 2 * math.pi)
                tuft(grass, rnd, u + math.cos(a) * size * 1.1, v + math.sin(a) * size, rnd.uniform(0.05, 0.09), look.get('blades', look['grass']))
    if border.bays[6, 1][1] == 0:  # the first page has plants and stones of its own
        return
    if look.get('sweet'):
        stray.mesh('gumdrops', plain('gum', None, 0.25), root, line=0.009)
    else:
        stray.mesh('stray stones', stone('stray', *look['curb'], 0.75), root, smooth=False, line=0.009, bevel=0.012)


SNOW = '#c3ccd5'  # looks like the snow of the game (field in src/entities/themes.ts) in this light


def blanket(root, rnd, v0, v1, edge, slabs, border, curb_spots, earth):
    """Fresh snow: over the gravel, in caps on the stones, trodden down where people walk."""
    white = plain('snow', '#d9e4f0', 0.7, 0.3, 14)
    drift = white if earth else plain('drift', None, 0.8, 0.25, 9, fade=True)
    fine = 0.035
    us, vs = np.arange(-1.16, 1.161, fine) if earth else np.arange(-2.4, 2.41, fine * 1.2), np.arange(v0, v1 + fine / 2, fine)
    cover = Heap()
    verts, high, colors = [], [], []
    for v in vs:
        v = min(v, v1)
        for u in us:
            lim = edge(v, 1 if u > 0 else -1)
            x = max(-lim, min(lim, u)) if earth else u
            soft = noise.noise(Vector((x * 2.1, v * 2.1, 5.0))) * 0.6 + noise.noise(Vector((x * 6, v * 6, 9.0))) * 0.3
            h = 0.036 + 0.06 * soft + 0.03 * max(0, min(abs(x), 1.1) - 0.45)
            near = min((math.hypot((x - s.u) / 0.36, (v - s.v) / 0.24) for s in slabs), default=9)
            h -= 0.075 * max(0, 1 - max(0, near - 1.02) / 0.42)  # melted and trodden around the slabs
            if not earth:
                h += 0.03 * smooth(-border.inside(x, v)[0] / 0.3) * (1 - smooth((abs(x) - 1.0) / 0.6))  # it lies deeper behind the rows
            verts.append((x, -v, h))
            high.append(h)
            colors.append((*rgb(SNOW)[:3], 1 - smooth((abs(x) - 1.05 + 0.35 * soft) / 1.0)))
    m = len(us)
    faces = [(k * m + i, (k + 1) * m + i, (k + 1) * m + i + 1, k * m + i + 1) for k in range(len(vs) - 1) for i in range(m - 1)]
    cover.add(verts, [f for f in faces if max(high[i] for i in f) > -0.01], '#ffffff' if earth else np.array(colors))
    cover = cover.mesh('snow', drift, root)
    if not earth:
        unseen(cover)
    caps = Heap()

    def cap(u, v, a, b, z, tall):
        n, turn = 22, rnd.uniform(0, 9)
        rim = [(math.cos(t) * a * (1 + 0.13 * math.sin(3 * t + turn)), math.sin(t) * b * (1 + 0.13 * math.sin(2 * t + turn))) for t in (2 * math.pi * i / n for i in range(n))]
        verts = [(u + x * k, -(v + y * k), z + tall * h) for k, h in ((1.0, -0.25), (1.03, 0.25), (0.85, 0.72), (0.5, 0.96)) for x, y in rim] + [(u, -v, z + tall)]
        caps.add(verts, [(k * n + (i + 1) % n, k * n + i, (k + 1) * n + i, (k + 1) * n + (i + 1) % n) for k in range(3) for i in range(n)] + [(3 * n + (i + 1) % n, 3 * n + i, 4 * n) for i in range(n)], '#ffffff')
    for i, s in enumerate(slabs):
        if i % 4 != 3:
            cap(s.u + rnd.choice((-1, 1)) * 0.13, s.v - 0.07 * rnd.random(), rnd.uniform(0.13, 0.19), rnd.uniform(0.09, 0.13), 0.072, 0.045)
    for u, v, *_ in curb_spots:
        if rnd.random() < 0.8:
            cap(u, v, rnd.uniform(0.07, 0.095), rnd.uniform(0.07, 0.09), 0.08, 0.042)
    caps.mesh('caps', white, root)


def ground(root, look, v0, v1, rnd):
    """The slice of earth under a piece: dark soil, clay and a footing of field stones."""
    half, long = WIDE / 2, v1 - v0
    mid = -(v0 + v1) / 2
    for name, z0, z1, k, color in (('soil', -0.13, 0.002, 1.0, '#6b4a30'), ('clay', -0.27, -0.13, 0.997, '#9a7146'), ('footing', -0.46, -0.27, 0.994, '#5c4530')):
        h, x, y = Heap(), half * k, long / 2 * k
        h.add([(sx * x, mid + sy * y, z) for z in (z0, z1) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (3, 2, 1, 0)], color)
        h.mesh(name, plain(name, None, 0.95, 0.9, 14), root, smooth=False)
    field, grit = Heap(), Heap()
    for side in range(4):
        reach = WIDE if side % 2 == 0 else long
        t = -reach / 2 + 0.1
        while t < reach / 2 - 0.05:
            r = rnd.uniform(0.07, 0.13)
            place = lambda s, d: ((s, mid - long / 2 - d), (half + d, mid + s), (s, mid + long / 2 + d), (-half - d, mid + s))[side]
            x, y = place(min(t + r * 0.7, reach / 2 - r * 0.8), -0.035)
            a, b = (r, 0.06) if side % 2 == 0 else (0.06, r)
            field.add(ROUND[0] * (a, b, r * 0.62) + (x, y, -0.365 + rnd.uniform(-0.02, 0.02)), ROUND[1], gray(rnd.uniform(0.85, 1.1)))
            t += 2 * r * 0.93
        for _ in range(16):
            x, y = place(rnd.uniform(-reach / 2 + 0.05, reach / 2 - 0.05), 0.0)
            r = rnd.uniform(0.012, 0.026)
            grit.add(PEBBLE[0] * r + (x, y, rnd.uniform(-0.25, -0.04)), PEBBLE[1], rnd.choice(['#b8a083', '#8b6f50', '#c9b79c']))
    field.mesh('field stones', stone('field stone', '#77787a', '#9b9a96', 0.8), root, line=0.008)
    grit.mesh('grit', plain('grit', None, 0.9), root)


# ---- light, camera, pictures --------------------------------------------------------------------

def light(scene, strength=3.9, sky=0.5):
    lamp = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN'))
    lamp.data.energy, lamp.data.angle = strength, math.radians(4)
    lamp.rotation_euler = Vector((0.5, 0.85, -1.05)).to_track_quat('-Z', 'Y').to_euler()  # the morning sun of the game
    scene.collection.objects.link(lamp)
    world = scene.world = bpy.data.worlds.new('sky')
    world.use_nodes = True
    back = world.node_tree.nodes['Background']
    back.inputs[0].default_value, back.inputs[1].default_value = (0.93, 0.96, 1.0, 1), sky
    scene.view_settings.view_transform = 'Standard'
    scene.render.film_transparent = True


def fresh():
    global INK
    bpy.ops.wm.read_factory_settings(use_empty=True)
    INK = ink()
    return bpy.context.scene


def picture(place):
    """The road in this weather, seen from where the game looks at it."""
    scene = fresh()
    road(place, 0.0, LONG, at=(GATE[0], -GATE[1]), inner=True)
    light(scene)
    lawn = Heap()  # only the shadows on it are in the picture
    lawn.add([(-9, -8, 0), (9, -8, 0), (9, 30, 0), (-9, 30, 0)], [(0, 1, 2, 3)], LOOKS[place].get('lawn', '#a9d478'))
    lawn = lawn.mesh('lawn', plain('ground', None, 1.0), None)
    lawn.location, lawn.is_shadow_catcher = (GATE[0], -GATE[1] - 22, 0), True
    x0, y0, x1, y1 = CUT
    a, b = ((x0 + x1) / 2 - ISO['x']) / ISO['w'], ((y0 + y1) / 2 - ISO['y']) / ISO['h']
    rise = math.asin(ISO['h'] / ISO['w'])
    eye = Vector((math.cos(rise) * math.sqrt(0.5), -math.cos(rise) * math.sqrt(0.5), math.sin(rise)))
    cam = scene.camera = bpy.data.objects.new('camera', bpy.data.cameras.new('camera'))
    cam.data.type, cam.data.ortho_scale = 'ORTHO', (x1 - x0) / (ISO['w'] * math.sqrt(2))
    cam.location = Vector(((a + b) / 2, -(b - a) / 2, 0)) + eye * 40
    cam.rotation_euler = (-eye).to_track_quat('-Z', 'Y').to_euler()
    scene.collection.objects.link(cam)
    scene.render.resolution_x, scene.render.resolution_y = (x1 - x0) * SHARP, (y1 - y0) * SHARP
    draw(scene, place, 82)


def draw(scene, name, quality):
    r = scene.render
    r.engine, r.resolution_percentage = 'CYCLES', 100
    prefs = bpy.context.preferences.addons['cycles'].preferences
    for kind in ('OPTIX', 'CUDA', 'HIP', 'ONEAPI'):
        try:
            prefs.compute_device_type = kind
            prefs.get_devices()
            if any(d.type == kind for d in prefs.devices):
                for d in prefs.devices:
                    d.use = d.type == kind
                scene.cycles.device = 'GPU'
                break
        except TypeError:
            continue
    scene.cycles.samples, scene.cycles.use_denoising, scene.cycles.max_bounces, scene.cycles.transparent_max_bounces = 96, True, 4, 16
    r.image_settings.file_format, r.image_settings.color_mode, r.image_settings.quality = 'WEBP', 'RGBA', quality
    PICTURES.mkdir(parents=True, exist_ok=True)
    r.filepath = str(PICTURES / f'{name}.webp')
    bpy.ops.render.render(write_still=True)
    print('ROAD', name, scene.cycles.device, Path(r.filepath).stat().st_size // 1024, 'KB')


def title():
    """The road of the first page from straight above. The view there is low, so along the road it needs fewer points."""
    scene = fresh()
    u0, v0, u1, v1 = TITLE
    road('garden', v0, v1, bare=True)
    light(scene)
    cam = scene.camera = bpy.data.objects.new('camera', bpy.data.cameras.new('camera'))
    cam.data.type, cam.data.sensor_fit, cam.data.ortho_scale = 'ORTHO', 'HORIZONTAL', u1 - u0
    cam.location = ((u0 + u1) / 2, -(v0 + v1) / 2, 10)
    scene.collection.objects.link(cam)
    r = scene.render
    r.resolution_x, r.resolution_y = 1120, 2048
    r.pixel_aspect_y = (v1 - v0) / (u1 - u0) * r.resolution_x / r.resolution_y
    draw(scene, 'title', 58)


def piece(place):
    """One repeat of the road on its slice of earth as a model like all others: one mesh, colours from the palette."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    sys.dont_write_bytecode = True
    import kit
    fresh()
    look = LOOKS[place]
    road(place, WIDE / 2, WIDE * 1.5, at=(0, WIDE), earth=True, seed=11)
    bpy.context.view_layer.update()
    stones = {'slabs': look['slab'], 'curved rows': look['curb'], 'field stones': ('#77787a', '#9b9a96')}
    line = {'slabs': 1.0, 'curved rows': 0.9, 'field stones': 0.7, 'leaves': 0.4}
    screen = lambda v: 12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055
    model = kit.Model('roads', f'road-{place}', f"{look['title']}: a piece of road", line=0.009)
    model.depth = 0.6
    parts = {}
    for o in [o for o in bpy.context.scene.objects if o.type == 'MESH']:
        if 'line' in o.modifiers:
            o.modifiers.remove(o.modifiers['line'])
        me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
        name = o.name.split('.')[0]
        own = me.attributes['Col'].data
        base = stones.get(name)
        if name in ('snow', 'caps'):
            tint = lambda c: (0.93, 0.96, 1.0)
        elif base:  # between the dark and the light of this stone, in a few steps
            a, b = (np.array([int(k[i:i + 2], 16) / 255 for i in (1, 3, 5)]) for k in base)
            tint = lambda c: a + (b - a) * (round(max(0.0, min(1.0, (c[0] - 0.86) / 0.24)) * 4) / 4 * 0.8 + 0.2)
        else:
            tint = lambda c: [screen(k) for k in c[:3]]
        faces, colors = [], []
        for f in me.polygons:
            if f.normal.z < -0.25 and name in ('gravel', 'moss', 'chocolate chips', 'caps', 'grit'):
                continue  # nobody sees the bottom of a pebble
            faces.append(tuple(f.vertices))
            colors.append('#%02x%02x%02x' % tuple(round(max(0, min(1, k)) * 255) for k in tint(own[f.vertices[0]].color)))
        used = sorted({i for f in faces for i in f})
        place_of = {i: k for k, i in enumerate(used)}
        part = kit.Part([tuple(o.matrix_world @ me.vertices[i].co) for i in used], [tuple(place_of[i] for i in f) for f in faces], '#ffffff', outline=line.get(name, 0.0))
        part.colors, part.open = colors, True
        parts[name] = part
    for name, part in parts.items():
        model.add(name, part)
    info = model.save()
    print('PIECE', info['name'], info['size'], info['triangles'], 'triangles', len({c for p in parts.values() for c in p.colors}), 'colours')


def showcase():
    """One piece for every weather side by side, each on its slice of earth."""
    scene = fresh()
    ink_text = plain('letters', '#4a3528', 0.6)
    for i, (place, look) in enumerate(LOOKS.items()):
        x, y = (i % 3 - 1) * 3.1, -(i // 3) * 3.3
        root = road(place, WIDE / 2, WIDE * 1.5, at=(x, y + WIDE), earth=True, seed=11)
        words = bpy.data.objects.new(f'name-{place}', bpy.data.curves.new(f'name-{place}', 'FONT'))
        words.data.body, words.data.align_x, words.data.size, words.data.extrude = look['title'], 'CENTER', 0.27, 0.012
        words.data.materials.append(ink_text)
        words.location = (x, y - WIDE / 2 - 0.42, -0.45)
        words.rotation_euler = (math.radians(35), 0, 0)
        scene.collection.objects.link(words)
        root.name = look['title']
    light(scene)
    scene.world.node_tree.nodes['Background'].inputs[0].default_value = (0.93, 0.95, 0.97, 1)
    cam = scene.camera = bpy.data.objects.new('camera', bpy.data.cameras.new('camera'))
    cam.data.type, cam.data.ortho_scale = 'ORTHO', 10.4
    eye = Vector((0.0, -0.72, 0.7)).normalized()
    cam.location = Vector((0, -1.75, 0)) + eye * 30
    cam.rotation_euler = (-eye).to_track_quat('-Z', 'Y').to_euler()
    scene.collection.objects.link(cam)
    r = scene.render
    r.engine, r.resolution_x, r.resolution_y = 'BLENDER_EEVEE', 1600, 1000
    to = ART / 'blend' / 'showcase' / 'roads.blend'
    bpy.ops.wm.save_as_mainfile(filepath=str(to), compress=True)
    print('SAVED', to)


wanted = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
if wanted == ['show']:
    showcase()
elif wanted == ['title']:
    title()
elif wanted[:1] == ['pieces']:
    for name in wanted[1:] or LOOKS:
        piece(name)
else:
    for name in wanted or LOOKS:
        picture(name)
