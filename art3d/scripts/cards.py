# Author: Vu Le Minh
"""Reward cards: a thick card with a raised frame and puffy stars, and in front of it the mascot as a piece of its own.
card_art.py has to run first. Unlike the other models a card has a picture of its own instead of the palette:
the front, the back and the mascot side by side.

A drawing is 350 x 508 points; x goes right and y goes down. Heights use the same unit.
COLOR_0 of the GLB: the colour is the soft shade next to raised things, alpha is how much a spot may glitter.
The mascot also says how it may move. TEXCOORD_1 is the point that every part turns around: the feet of the mascot,
or the middle of a flower beside it, in metres (x + 0.5, y). TEXCOORD_2.x is 1 for the mascot and 0 for what floats
around it, TEXCOORD_2.y is another number between 0 and 1 for each part."""
import json
import math

import bpy
import numpy as np
from kit import ROOT
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

ART = ROOT / 'cards'
W, H = 350, 508
MIDDLE, FOOT = 174.5, 497.0
UNIT = 1 / 485.5  # so a card is one metre tall
CARD, WINDOW, PLATE = (3, 11.5, 346, 497, 31), (31, 59, 317, 449.5, 19), (62.5, 426, 287.5, 474, 24)  # left, top, right, bottom, corner
STARS = {'common': (174.5,), 'rare': (146, 203), 'legendary': (118, 174.7, 231)}
STAR_Y, STAR_R, STAR_ROUND = 57, 23.5, 3.2
FRONT, BACK, ROLL = 6.0, 5.0, 4.0  # height of the picture, thickness behind the middle, roundness of the rim
PUFF, CHARACTER = 26, 17
LIFTED = 1.0  # the mascot stands a little in front of its card
GLITTER = {'common': 0.12, 'rare': 0.6, 'legendary': 1.0}


def ease(v):
    v = np.clip(v, 0, 1)
    return v * v * (3 - 2 * v)


def box(x, y, shape):
    """Distance to a box with round corners, negative inside."""
    l, t, r, b, c = shape
    qx, qy = np.abs(x - (l + r) / 2) - (r - l) / 2 + c, np.abs(y - (t + b) / 2) - (b - t) / 2 + c
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - c


def star(x, y, cx, cy, r, inner=0.52, soft=STAR_ROUND):
    pts = [(cx + math.sin(i * math.pi / 5) * r * (1, inner)[i % 2], cy - math.cos(i * math.pi / 5) * r * (1, inner)[i % 2]) for i in range(10)]
    near, inside = np.full(np.shape(x), 1e9), np.zeros(np.shape(x), bool)
    for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]):
        k = np.clip(((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2), 0, 1)
        near = np.minimum(near, np.hypot(x - ax - k * (bx - ax), y - ay - k * (by - ay)))
        inside ^= ((ay > y) != (by > y)) & (x < (bx - ax) * (y - ay) / (by - ay + 1e-12) + ax)
    return np.where(inside, -near, near) - soft


def rim(x, y):
    """How far the edge of the card has rolled back."""
    t = np.clip(box(x, y, CARD) / ROLL + 1, 0, 1)
    return ROLL * (1 - np.sqrt(1 - t * t * 0.998))


def level(shape, inset, step=5.0):
    """The line that runs `inset` inside the edge of a round box."""
    l, t, r, b, c = shape
    l, t, r, b, c = l + inset, t + inset, r - inset, b - inset, max(c - inset, 0.5)
    out = []
    n = max(3, round(c * math.pi / 2 / step) + 1)
    for cx, cy, a in ((r - c, t + c, -90), (r - c, b - c, 0), (l + c, b - c, 90), (l + c, t + c, 180)):
        out += [(cx + c * math.cos(math.radians(a + 90 * i / n)), cy + c * math.sin(math.radians(a + 90 * i / n))) for i in range(n + 1)]
    return out


def around(center, far, value, n=70):
    """The line where a distance that grows away from the centre has this value."""
    out = []
    for i in range(n):
        dx, dy = math.sin(2 * math.pi * i / n), -math.cos(2 * math.pi * i / n)
        a, b = 0.0, 60.0
        for _ in range(26):
            m = (a + b) / 2
            a, b = (m, b) if far(np.array(center[0] + dx * m), np.array(center[1] + dy * m)) < value else (a, m)
        out.append((center[0] + dx * a, center[1] + dy * a))
    return out


def sampled(field, x, y):
    x, y = np.clip(x, 0, W - 1.001), np.clip(y, 0, H - 1.001)
    i, j = np.floor(x).astype(int), np.floor(y).astype(int)
    u, v = x - i, y - j
    return (field[j, i] * (1 - u) + field[j, i + 1] * u) * (1 - v) + (field[j + 1, i] * (1 - u) + field[j + 1, i + 1] * u) * v


def blurred(field, times):
    for _ in range(times):
        for axis in (0, 1):
            field = (np.roll(field, 1, axis) + 2 * field + np.roll(field, -1, axis)) / 4
    return field


def crossings(field, value, step):
    """Points on the line where the field has this value."""
    out = []
    for f, flip in ((field, False), (field.T, True)):
        for row in range(0, f.shape[0], step):
            line = f[row] - value
            for i in np.nonzero(line[:-1] * line[1:] < 0)[0]:
                p = (i + line[i] / (line[i] - line[i + 1]), float(row))
                out.append(p[::-1] if flip else p)
    return out


class Side:
    """One face of the card: lines that have to be edges, loose points, and the height everywhere."""

    def __init__(self, loops, points, height):
        coords, edges = [], []
        for loop in loops:
            n = len(coords)
            coords += loop
            edges += [(n + i, n + (i + 1) % len(loop)) for i in range(len(loop))]
        self.border = len(loops[0])
        fixed = np.array(coords)
        for p in points:
            if np.abs(fixed - p).sum(1).min() > 1.6:
                coords.append(p)
        verts, _, faces, came, *_ = delaunay_2d_cdt([Vector(c) for c in coords], edges, [], 1, 1e-4)
        self.at = np.array([tuple(v) for v in verts])
        self.faces = [tuple(f) for f in faces]
        self.rim = [next(i for i, c in enumerate(came) if k in c) for k in range(self.border)]
        x, y = self.at.T
        e = 0.35
        self.z = height(x, y)
        slope = np.stack([(height(x + e, y) - height(x - e, y)) / (2 * e), (height(x, y + e) - height(x, y - e)) / (2 * e)], -1)
        n = np.concatenate([-slope, np.ones((len(x), 1))], 1)
        self.normal = n / np.linalg.norm(n, axis=1, keepdims=True)


def front(name, rarity):
    """The card behind the mascot."""
    far, _ = np.load(ART / f'{name}-{rarity}.npy').astype(float)
    stars = lambda x, y: np.min([star(x, y, cx, STAR_Y, STAR_R) for cx in STARS[rarity]], 0)

    def height(x, y):
        h = np.maximum(6 * ease(box(x, y, WINDOW) / 3.5), 11 * ease(-box(x, y, PLATE) / 4))
        s = stars(x, y)
        h = np.maximum(h, np.where(s < 0, 9 * ease(-s / 3) + 7 * np.sqrt(np.clip(-s / 14, 0, 1)), 0))
        return FRONT + h - rim(x, y)

    loops = [level(CARD, i) for i in (0, 0.5, 1.6, ROLL)] + [level(WINDOW, i, 4) for i in (0, -1.75, -3.5)] + [level(PLATE, i, 4) for i in (0, 2, 4)]
    for cx in STARS[rarity]:
        loops += [around((cx, STAR_Y), lambda x, y, c=cx: star(x, y, c, STAR_Y, STAR_R), v) for v in (0, -1.5, -3, -6)]
    points = [(x, y) for x in np.arange(8.0, W, 9) for y in np.arange(20.0, H, 9) if box(x, y, CARD) < -6]
    points += [(cx, STAR_Y) for cx in STARS[rarity]]
    side = Side(loops, points, height)
    x, y = side.at.T
    # Soft shade on the picture next to the frame and behind the mascot.
    near = blurred((far > 0.4).astype(float), 24)
    walls = np.minimum(np.maximum(-box(x, y, WINDOW), 0), 40)
    side.shade = 1 - (box(x, y, WINDOW) < 0) * np.maximum(0.3 * np.exp(-walls / 5), 0.26 * sampled(near, x, y))
    side.glitter = GLITTER[rarity] * np.where(box(x, y, PLATE) < 0, 0.1, np.where(stars(x, y) < 0, 0.35, 1.0))
    side.uv = np.stack([x / W / 3, 1 - y / H], -1)
    return side


class Mascot:
    """The mascot and what floats around it: puffy stickers whose edge is in the alpha of the picture."""

    def __init__(self, name, rarity):
        far, part = np.load(ART / f'{name}-{rarity}.npy').astype(float)
        body = blurred((far > 0.3).astype(float), 5)
        far = blurred(far, 2)
        # A steep start and a round top.
        puffy = blurred(np.where(far > 0.3, 1.5 + CHARACTER * np.sqrt(np.clip(1 - (1 - np.clip(far / PUFF, 0, 1)) ** 2, 0, 1)), 0), 3)
        height = lambda x, y: FRONT + LIFTED + sampled(puffy, x, y)
        points = [p for v, step in ((0.4, 2), (1.6, 3), (3.5, 4), (7, 5), (12, 6), (18, 7)) for p in crossings(far, v, step)] + crossings(body, 0.03, 3)
        points += [(x, y) for x in np.arange(5.0, W, 8) for y in np.arange(5.0, H, 8) if far[int(y), int(x)] > 3]
        points = list(dict.fromkeys((round(x), round(y)) for x, y in points))
        verts, _, faces, *_ = delaunay_2d_cdt([Vector(p) for p in points], [], [], 0, 1e-4)
        at = np.array([tuple(v) for v in verts])
        near = part.copy()  # which part is closest, also a little outside of it
        for _ in range(8):
            for axis in (0, 1):
                for way in (-1, 1):
                    near = np.where(near > 0, near, np.roll(near, way, axis))
        whose = near[at[:, 1].astype(int), at[:, 0].astype(int)].astype(int)
        inside = lambda p: body[int(p[1]), int(p[0])] > 0.02
        keep = [f for f in faces if len({whose[i] for i in f}) == 1 and whose[f[0]] > 0 and all(inside((at[f[i]] + at[f[i - 1]]) / 2) for i in range(3))]
        used = sorted({i for f in keep for i in f})
        new = {old: i for i, old in enumerate(used)}
        self.at, whose = at[used], whose[used]
        self.faces = [tuple(new[i] for i in f) for f in keep]
        x, y = self.at.T
        self.z = height(x, y)
        e = 0.35
        slope = np.stack([(height(x + e, y) - height(x - e, y)) / (2 * e), (height(x, y + e) - height(x, y - e)) / (2 * e)], -1)
        n = np.concatenate([-slope, np.ones((len(x), 1))], 1)
        self.normal = n / np.linalg.norm(n, axis=1, keepdims=True)
        self.uv = np.stack([(2 + x / W) / 3, 1 - y / H], -1)
        self.pivot, self.role = np.zeros((len(x), 2)), np.zeros((len(x), 2))
        for k in set(whose):
            mine = whose == k
            foot = y[mine].max()
            low = mine & (y > foot - 30)  # the mascot turns around the middle of its feet
            px = (x[low].min() + x[low].max()) / 2 if k == 1 else x[mine].mean()
            py = foot - 3 if k == 1 else y[mine].mean()
            self.pivot[mine] = ((px - MIDDLE) * UNIT + 0.5, (FOOT - py) * UNIT)
            self.role[mine] = (float(k == 1), k * 0.618 % 1)


def back(rarity):
    circle = lambda x, y: np.hypot(x - 174.5, y - 220)
    plate = (60, 370, 289, 434, 19)
    stars = lambda x, y: np.min([star(x, y, *s, 0.53, 1.0) for s in ((174.5, 75, 23), (131, 86, 15), (218, 86, 15))], 0)

    def height(x, y):
        h = 4 * ease((box(x, y, (28, 37, 321, 471, 17)) + 4) / 3)
        c = circle(x, y)
        h = np.maximum(h, 6 * ease((116 - c) / 3.5) * ease((c - 99) / 3.5))
        h = np.maximum(h, 7 * ease(-box(x, y, plate) / 4))
        return BACK + np.maximum(h, 6 * ease(-stars(x, y) / 3.5)) - rim(x, y)

    ring = lambda r, n: [(174.5 + r * math.cos(2 * math.pi * i / n), 220 + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
    loops = [level(CARD, i) for i in (0, 0.5, 1.6, ROLL)] + [level((28, 37, 321, 471, 17), i, 4) for i in (1, 4)] + [ring(r, 72) for r in (116, 112.5, 102.5, 99)] + [level(plate, i, 4) for i in (0, 4)]
    for x, y, r in ((174.5, 75, 23), (131, 86, 15), (218, 86, 15)):
        loops += [around((x, y), lambda a, b, s=(x, y, r): star(a, b, *s, 0.53, 1.0), v, 50) for v in (0, -3.5)]
    side = Side(loops, [(x, y) for x in np.arange(12.0, W, 24) for y in np.arange(22.0, H, 24) if box(x, y, CARD) < -6], height)
    x, y = side.at.T
    side.shade = np.ones(len(x))
    side.glitter = np.full(len(x), 0.25)
    side.uv = np.stack([(1 + x / W) / 3, 1 - y / H], -1)
    return side


def picture(name, rarity):
    """Front, back and mascot side by side in one picture."""
    px = []
    for file in (f'{name}-{rarity}.png', 'back.png', f'{name}-{rarity}-mascot.png'):
        img = bpy.data.images.load(str(ART / file))
        a = np.empty(img.size[0] * img.size[1] * 4, np.float32)
        img.pixels.foreach_get(a)
        px.append(a.reshape(img.size[1], img.size[0], 4))
        bpy.data.images.remove(img)
    both = np.concatenate(px, 1)
    img = bpy.data.images.new(f'card-{name}-{rarity}', both.shape[1], both.shape[0], alpha=True)
    img.pixels.foreach_set(both.ravel())
    img.pack()
    return img


def paint(img, rarity):
    """What goes into the GLB, and the same with the glitter for pictures made in Blender."""
    mats = []
    for shiny in (False, True):
        mat = bpy.data.materials.new('glitter' if shiny else 'card')
        mat.use_nodes = True
        t = mat.node_tree
        t.nodes.clear()
        new = lambda kind, **v: _set(t.nodes.new(f'ShaderNode{kind}'), v)
        link = t.links.new
        tex, body, out = new('TexImage', image=img), new('BsdfPrincipled'), new('OutputMaterial')
        body.inputs['Roughness'].default_value = 0.38
        link(body.outputs[0], out.inputs[0])
        color = tex.outputs[0]
        if shiny:
            share, mix = new('VertexColor', layer_name='shade'), new('Mix', data_type='RGBA', blend_type='MULTIPLY')
            mix.inputs['Factor'].default_value = 1
            link(color, mix.inputs['A'])
            link(share.outputs[0], mix.inputs['B'])
            color = mix.outputs['Result']
            body.inputs['Coat Weight'].default_value, body.inputs['Coat Roughness'].default_value = 0.3, 0.12
            body.inputs['Specular IOR Level'].default_value = 0.25
            if rarity != 'common':
                # Colours of the rainbow that move with the point of view.
                where, wave, view, add, ramp, amount, screen = new('TexCoord'), new('SeparateXYZ'), new('SeparateXYZ'), new('Math', operation='ADD'), new('ValToRGB'), new('Math', operation='MULTIPLY'), new('Mix', data_type='RGBA', blend_type='SCREEN')
                link(where.outputs['Object'], wave.inputs[0])
                link(where.outputs['Reflection'], view.inputs[0])
                slope = new('Math', operation='MULTIPLY_ADD')
                link(wave.outputs['X'], slope.inputs[0])
                slope.inputs[1].default_value = 0.62
                link(wave.outputs['Z'], slope.inputs[2])
                link(slope.outputs[0], add.inputs[0])
                link(view.outputs['Z'], add.inputs[1])
                turn = new('Math', operation='FRACT')
                more = new('Math', operation='MULTIPLY')
                more.inputs[1].default_value = 1.7
                link(add.outputs[0], more.inputs[0])
                link(more.outputs[0], turn.inputs[0])
                link(turn.outputs[0], ramp.inputs[0])
                colors = ((1, .35, .5), (1, .85, .3), (.35, 1, .6), (.3, .7, 1), (.8, .4, 1), (1, .35, .5)) if rarity == 'legendary' else ((.1, .3, .6), (.6, .9, 1), (.1, .3, .7), (.8, 1, 1), (.1, .3, .6))
                e = ramp.color_ramp.elements
                while len(e) < len(colors):
                    e.new(0.5)
                for i, c in enumerate(colors):
                    e[i].position, e[i].color = i / (len(colors) - 1), (*c, 1)
                link(share.outputs['Alpha'], amount.inputs[0])
                amount.inputs[1].default_value = 0.3
                link(amount.outputs[0], screen.inputs['Factor'])
                link(color, screen.inputs['A'])
                link(ramp.outputs[0], screen.inputs['B'])
                color = screen.outputs['Result']
        link(color, body.inputs['Base Color'])
        mats.append(mat)
    cut = bpy.data.materials.new('mascot')
    cut.use_nodes = True
    t = cut.node_tree
    body = t.nodes['Principled BSDF']
    body.inputs['Roughness'].default_value = 0.38
    body.inputs['Specular IOR Level'].default_value = 0.25
    tex = t.nodes.new('ShaderNodeTexImage')
    tex.image = img
    t.links.new(tex.outputs[0], body.inputs['Base Color'])
    t.links.new(tex.outputs[1], body.inputs['Alpha'])
    return *mats, cut


def _set(node, values):
    for k, v in values.items():
        setattr(node, k, v)
    return node


class Card:
    def __init__(self, name, title, rarity):
        self.id, self.rarity, self.name, self.title = name, rarity, f'card-{name}-{rarity}', f'{title} card, {rarity}'

    def save(self):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        scene = bpy.context.scene
        scene.view_settings.view_transform = 'Standard'
        a, b = front(self.id, self.rarity), back(self.rarity)
        # The front looks to -Y. The back is seen from behind, so its left is on the other side.
        verts = [((x - MIDDLE) * UNIT, -z * UNIT, (FOOT - y) * UNIT) for (x, y), z in zip(a.at, a.z)]
        verts += [((MIDDLE - x) * UNIT, z * UNIT, (FOOT - y) * UNIT) for (x, y), z in zip(b.at, b.z)]
        normals = [(n[0], -n[2], -n[1]) for n in a.normal] + [(-n[0], n[2], -n[1]) for n in b.normal]
        uvs = np.concatenate([a.uv, b.uv])
        shade = np.concatenate([np.stack([s.shade] * 3 + [s.glitter], -1) for s in (a, b)])
        n = len(a.at)
        faces = [self._facing(f, verts, -1) for f in a.faces] + [self._facing(tuple(n + i for i in f), verts, 1) for f in b.faces]
        # The band between the two rims. Left and right are swapped on the back.
        twin = [min(range(b.border), key=lambda k: (b.at[b.rim[k]][0] - (2 * MIDDLE - a.at[i][0])) ** 2 + (b.at[b.rim[k]][1] - a.at[i][1]) ** 2) for i in a.rim]
        for k in range(a.border):
            m = (k + 1) % a.border
            f = (a.rim[k], n + b.rim[twin[k]], n + b.rim[twin[m]], a.rim[m])
            p, q, r = (Vector(verts[i]) for i in f[:3])
            out = p - Vector((0, p.y, 0.5))
            faces.append(f if (q - p).cross(r - p).dot(out) > 0 else f[::-1])
        assert len(set(twin)) == a.border, 'every corner of the front rim needs its own on the back'
        mesh = bpy.data.meshes.new(self.name)
        mesh.from_pydata(verts, [], faces)
        uv = mesh.uv_layers.new(name='picture')
        color = mesh.color_attributes.new('shade', 'FLOAT_COLOR', 'POINT')
        color.data.foreach_set('color', shade.astype(np.float32).ravel())
        band = len(faces) - a.border
        for poly in mesh.polygons:
            poly.use_smooth = True
            for i, v in zip(poly.loop_indices, poly.vertices):
                # The band takes its colour from the edge of the front.
                uv.data[i].uv = uvs[v] if poly.index < band or v < n else (2 / 3 - uvs[v][0], uvs[v][1])
        mesh.normals_split_custom_set_from_vertices(normals)
        plain, shiny, cut = paint(picture(self.id, self.rarity), self.rarity)
        mesh.materials.append(shiny)
        card = bpy.data.objects.new(self.name, mesh)
        scene.collection.objects.link(card)
        mascot = self._mascot(cut)
        mascot.parent = card
        scene['title'] = self.title
        plain.use_fake_user = True
        self._light(scene)
        blend, glb = (ROOT / kind / 'cards' / f'{self.name}.{kind}' for kind in ('blend', 'glb'))
        for f in (blend, glb):
            f.parent.mkdir(parents=True, exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=str(blend), compress=True)
        backup = blend.with_suffix('.blend1')
        if backup.exists():
            backup.unlink()  # made a moment ago by the line above
        mesh.materials[0] = plain
        card.select_set(True)
        mascot.select_set(True)
        bpy.context.view_layer.objects.active = card
        bpy.ops.export_scene.gltf(filepath=str(glb), export_format='GLB', use_selection=True, export_yup=True, export_vertex_color='ACTIVE', export_image_format='WEBP', export_image_quality=88, export_animations=False, export_copyright='Vu Le Minh')
        size = np.ptp(np.array(verts), 0)
        return {'name': self.name, 'category': 'cards', 'title': self.title, 'size': [round(float(v), 2) for v in size], 'triangles': len(faces) + a.border + len(mascot.data.polygons), 'pieces': ['card', 'mascot'], 'clips': []}

    def _mascot(self, material):
        m = Mascot(self.id, self.rarity)
        verts = [((x - MIDDLE) * UNIT, -z * UNIT, (FOOT - y) * UNIT) for (x, y), z in zip(m.at, m.z)]
        mesh = bpy.data.meshes.new('mascot')
        mesh.from_pydata(verts, [], [self._facing(f, verts, -1) for f in m.faces])
        for name, values in (('picture', m.uv), ('pivot', m.pivot), ('role', m.role)):
            uv = mesh.uv_layers.new(name=name)
            uv.data.foreach_set('uv', np.array([values[loop.vertex_index] for loop in mesh.loops], np.float32).ravel())
        mesh.uv_layers[0].active_render = True
        color = mesh.color_attributes.new('shade', 'FLOAT_COLOR', 'POINT')
        color.data.foreach_set('color', np.tile(np.array([1, 1, 1, GLITTER[self.rarity] * 0.12], np.float32), len(verts)))
        for poly in mesh.polygons:
            poly.use_smooth = True
        mesh.normals_split_custom_set_from_vertices([(n[0], -n[2], -n[1]) for n in m.normal])
        mesh.materials.append(material)
        mascot = bpy.data.objects.new('mascot', mesh)
        bpy.context.scene.collection.objects.link(mascot)
        return mascot

    @staticmethod
    def _facing(f, verts, way):
        p, q, r = (Vector(verts[i]) for i in f[:3])
        return f if (q - p).cross(r - p).y * way > 0 else f[::-1]

    @staticmethod
    def _light(scene):
        """Soft light from the front left, and a pale room to shine in the gloss."""
        world = bpy.data.worlds.new('room')
        world.use_nodes = True
        world.node_tree.nodes['Background'].inputs[0].default_value = (0.86, 0.92, 1, 1)
        world.node_tree.nodes['Background'].inputs[1].default_value = 0.62
        scene.world = world
        for name, direction, power in (('sun', (0.5, 0.95, -0.75), 1.95), ('side', (-0.9, 0.5, -0.1), 0.35)):
            lamp = bpy.data.objects.new(name, bpy.data.lights.new(name, 'SUN'))
            lamp.data.energy, lamp.data.angle = power, math.radians(8)
            lamp.rotation_euler = Vector(direction).to_track_quat('-Z', 'Y').to_euler()
            scene.collection.objects.link(lamp)


_list = json.loads((ART / 'cards.json').read_text(encoding='utf8')) if (ART / 'cards.json').exists() else []
MODELS = {f'card-{c["id"]}-{r}': (lambda c=c, r=r: Card(c['id'], c['name'], r)) for c in _list for r in STARS}
