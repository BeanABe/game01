# Author: Vu Le Minh
"""One picture of each finished model, for the progress page:
blender --background --python art3d/scripts/snapshot.py -- name name    (into art3d/pictures/<category>/<name>.png)"""
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
for name in sys.argv[sys.argv.index('--') + 1:]:
    source = next(ROOT.glob(f'blend/*/{name}.blend'), None)
    if not source:
        continue
    kind = source.parent.name
    bpy.ops.wm.open_mainfile(filepath=str(source))
    scene = bpy.context.scene
    scene.render.engine, scene.render.film_transparent = 'BLENDER_EEVEE', True
    scene.render.resolution_x = scene.render.resolution_y = 520
    box = np.concatenate([np.array([o.matrix_world @ v.co for v in o.data.vertices]) for o in bpy.data.objects if o.type == 'MESH'])
    a, e = math.radians(-55 if kind == 'weapons' else -18), math.radians(18 if kind == 'weapons' else 9)
    look = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    turn = look.to_track_quat('Z', 'Y').to_matrix()
    seen = box @ np.array(turn)[:, :2]
    low, high = seen.min(0), seen.max(0)
    lens = bpy.data.cameras.new('snapshot')
    lens.type, lens.ortho_scale = 'ORTHO', float((high - low).max()) * 1.06
    cam = bpy.data.objects.new('snapshot', lens)
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.location = turn @ Vector((*((low + high) / 2), 0)) + look * 40
    cam.rotation_euler = turn.to_euler()
    sun = bpy.data.objects['sun']
    sun.rotation_euler.z += a
    scene.render.filepath = str(ROOT / 'pictures' / kind / f'{name}.png')
    bpy.ops.render.render(write_still=True)
    print('PICTURE', name)
