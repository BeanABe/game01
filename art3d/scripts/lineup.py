# Author: Vu Le Minh
"""Puts several models on shelves in one file, to look at them together:
blender --background --python art3d/scripts/lineup.py -- file-name movement name name + name name    (a plus starts a new shelf, dad-1:racket puts the racket in the right hand)"""
import math
import re
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parents[1]
target, move, *names = sys.argv[sys.argv.index('--') + 1:]

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.view_settings.view_transform = 'Standard'
scene.render.fps = 30
SIDE = Matrix.Rotation(-1.2, 3, 'Z')  # weapons show their side
FLAT = Matrix.Rotation(-math.pi / 2, 3, 'Y')  # tall things lie down
SHOW = {'racket': SIDE @ Matrix.Rotation(-1.1, 3, 'Y'), 'pan': SIDE @ Matrix.Rotation(0.8, 3, 'Y'), 'fire-staff': FLAT, 'ice-staff': FLAT}
shelves, end = [[]], 0
for n in names:
    shelves.append([]) if n == '+' else shelves[-1].append(n)

floor = 0
for shelf in reversed(shelves):
    things = []
    for name, _, held in (n.partition(':') for n in shelf):
        source = next(ROOT.glob(f'blend/*/{name}.blend'))
        with bpy.data.libraries.load(str(source)) as (have, want):
            want.objects = [o for o in have.objects if o != 'sun']
            want.actions = [a for a in have.actions if a == move]
        objs = [o for o in want.objects if o]
        box = bpy.data.collections.new(name)
        scene.collection.children.link(box)
        root = bpy.data.objects.new(f'{name} place', None)
        root.empty_display_size = 0.05
        box.objects.link(root)
        turn = SHOW.get(re.sub(r'(-\d)?(-ver\d+)?$', '', name), SIDE) if source.parent.name == 'weapons' else Matrix.Identity(3)
        for o in objs:
            box.objects.link(o)
            if o.parent is None:
                o.parent = root
            if o.type == 'ARMATURE' and want.actions:
                o.animation_data_create().action = want.actions[0]
                o.animation_data.action_slot = want.actions[0].slots[0]
                end = int(want.actions[0].frame_range[1])
        root.rotation_euler = turn.to_euler()
        corners = [turn @ v.co for o in objs if o.type == 'MESH' for v in o.data.vertices]
        if held:
            rig = next(o for o in objs if o.type == 'ARMATURE')
            with bpy.data.libraries.load(str(next(ROOT.glob(f'blend/weapons/{held}.blend')))) as (have, want):
                want.objects = [o for o in have.objects if o != 'sun']
            for o in want.objects:
                box.objects.link(o)
                o.parent, o.location = root, rig.data.bones['gripR'].head_local
                follow = o.constraints.new('ARMATURE').targets.new()
                follow.target, follow.subtarget = rig, 'gripR'
        things.append((root, *(f(c[k] for c in corners) for k in (0, 2) for f in (min, max))))
    gap = 0.12
    x = -(sum(t[2] - t[1] for t in things) + gap * (len(things) - 1)) / 2
    for root, left, right, low, high in things:
        root.location = (x - left, 0, floor - low)
        x += right - left + gap
    floor += max(t[4] - t[3] for t in things) * 1.12 + 0.05
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN'))
sun.data.energy, sun.data.use_shadow = math.pi, False
sun.rotation_euler = Vector((0.55, 0.95, -0.9)).to_track_quat('-Z', 'Y').to_euler()
scene.collection.objects.link(sun)
scene.frame_start, scene.frame_end = 0, max(1, end - 1)
bpy.ops.outliner.orphans_purge(do_recursive=True)
out = ROOT / 'blend' / 'showcase' / f'{target}.blend'
out.parent.mkdir(exist_ok=True)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(out), compress=True)
print('BUILT', out)
