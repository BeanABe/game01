# Author: Vu Le Minh
"""Pictures of finished cards.
blender -b --python art3d/scripts/card_pictures.py -- <folder> <card> ...    turned a little (for the library) and straight (for the sticker book, into art3d/cards)
blender -b --python art3d/scripts/card_pictures.py -- <folder>               every card in one scene, also saved as blend/showcase/mascot-cards.blend"""
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Euler, Vector

ROOT = Path(__file__).resolve().parents[1]
out, *names = sys.argv[sys.argv.index('--') + 1:]
out = Path(out).resolve()  # Blender would take a short path from somewhere else
out.mkdir(parents=True, exist_ok=True)


def shoot(path, w, h, turn=0.0, tilt=0.0, middle=(0, 0, 0.5), tall=None, away=3.2, lens=85, clear=True):
    s = bpy.context.scene
    s.render.engine, s.render.film_transparent, s.eevee.taa_render_samples = 'BLENDER_EEVEE', clear, 32
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = w, h, 100
    cam = bpy.data.objects.new('camera', bpy.data.cameras.new('camera'))
    s.collection.objects.link(cam)
    s.camera, cam.data.lens = cam, lens
    if tall:
        cam.data.type, cam.data.ortho_scale = 'ORTHO', tall
    cam.rotation_euler = Euler((math.radians(90 - tilt), 0, math.radians(turn)))
    cam.location = Vector(middle) + cam.rotation_euler.to_matrix() @ Vector((0, 0, away))
    s.render.filepath = str(out / path)
    bpy.ops.render.render(write_still=True)
    return cam


if names:
    for name in names:
        bpy.ops.wm.open_mainfile(filepath=str(ROOT / f'blend/cards/{name}.blend'))
        bpy.data.objects.remove(shoot(f'{name}.png', 320, 320, 24, 7, away=2.9))
        bpy.context.scene.render.image_settings.file_format, bpy.context.scene.render.image_settings.quality = 'WEBP', 90
        shoot(ROOT / f'cards/{name[5:]}.webp', 240, 340, tall=1.004)
        if name == names[0]:
            bpy.data.objects[name].rotation_euler.z = math.pi
            shoot(ROOT / 'cards/back.webp', 240, 340, tall=1.004)
else:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.view_settings.view_transform = 'Standard'
    ids = [c['id'] for c in json.loads((ROOT / 'cards/cards.json').read_text(encoding='utf8'))]
    wide = 10  # two blocks of ten mascots, the rarest on top
    for n, i in enumerate(ids):
        for row, rarity in enumerate(('legendary', 'rare', 'common')):
            with bpy.data.libraries.load(str(ROOT / f'blend/cards/card-{i}-{rarity}.blend')) as (have, want):
                want.objects = [f'card-{i}-{rarity}', 'mascot']
                want.worlds = have.worlds[:1] if not s.world else []
            card, mascot = want.objects
            for o in (card, mascot):
                s.collection.objects.link(o)
            s.world = s.world or want.worlds[0]
            bend = (n % wide - 4.5) / 4.5
            card.location = ((n % wide - 4.5) * 0.8, -0.4 * bend * bend, (5 - row - n // wide * 3) * 1.09 - n // wide * 0.16)
            card.rotation_euler.z = -0.24 * bend
    for name, direction, power in (('sun', (0.5, 0.95, -0.75), 1.95), ('side', (-0.9, 0.5, -0.1), 0.35)):
        lamp = bpy.data.objects.new(name, bpy.data.lights.new(name, 'SUN'))
        lamp.data.energy, lamp.data.angle = power, math.radians(8)
        lamp.rotation_euler = Vector(direction).to_track_quat('-Z', 'Y').to_euler()
        s.collection.objects.link(lamp)
    shoot('mascot-cards.png', 2100, 1760, middle=(0, 0, 3.15), away=24.5, lens=106)
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / 'blend/showcase/mascot-cards.blend'), compress=True)
    (ROOT / 'blend/showcase/mascot-cards.blend1').unlink(missing_ok=True)
