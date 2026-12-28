# Author: Vu Le Minh
"""Pictures of a model from several sides:
blender --background art3d/blend/characters/bean.blend --python art3d/scripts/preview.py -- out_folder [height-angle] [turn ...]"""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

out, tilt, *turns = sys.argv[sys.argv.index('--') + 1:]
turns = [float(t) for t in turns] or [30, 0, 90, 180]
scene = bpy.context.scene
scene.render.engine = 'BLENDER_EEVEE'
scene.render.film_transparent = True
scene.render.resolution_x = scene.render.resolution_y = 600
box = [o.matrix_world @ v.co for o in bpy.data.objects if o.type == 'MESH' for v in o.data.vertices]
lens = bpy.data.cameras.new('preview')
lens.type = 'ORTHO'
cam = bpy.data.objects.new('preview', lens)
scene.collection.objects.link(cam)
scene.camera = cam
sun = bpy.data.objects['sun']
light = sun.rotation_euler.copy()
for t in turns:
    a, e = math.radians(t), math.radians(float(tilt))
    look = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    turn = look.to_track_quat('Z', 'Y').to_matrix()
    seen = [turn.inverted() @ v for v in box]
    (left, right), (down, up) = ((min(v[k] for v in seen), max(v[k] for v in seen)) for k in (0, 1))
    lens.ortho_scale = max(right - left, up - down) * 1.06
    cam.location = turn @ Vector(((left + right) / 2, (down + up) / 2, 0)) + look * 40
    cam.rotation_euler = turn.to_euler()
    sun.rotation_euler = (light.x, light.y, light.z + a)  # the light moves with the viewer, as in the game
    scene.render.filepath = str(Path(out) / f'{Path(bpy.data.filepath).stem}_{int(t) % 360:03d}.png')
    bpy.ops.render.render(write_still=True)
