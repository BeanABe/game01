# Author: Vu Le Minh
"""Opens a model or a showcase in Blender the way it is meant to look:
blender art3d/blend/characters/bean-1.blend --python art3d/scripts/show.py [-- movement|- turn-in-degrees [tilt-in-degrees [check.png]]]"""
import math
import sys

import bpy
from mathutils import Euler

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
move, turn, tilt = (args + ['idle', '0', '5'][len(args):])[:3]


def ready():
    window = bpy.context.window_manager.windows[0]
    scene = window.scene
    scene.render.film_transparent = True
    moving = bool(scene.get('moving'))
    for rig in (o for o in scene.objects if o.type == 'ARMATURE'):
        own = rig.animation_data and rig.animation_data.action  # on a shelf everyone has their own version of a movement
        keep = move == '-' or (own and own.name.split('.')[0] == move)
        action = None if keep else bpy.data.actions.get(move)
        if action:
            rig.animation_data_create().action = action
            rig.animation_data.action_slot = action.slots[0]
            scene.frame_start, scene.frame_end = 0, int(action.frame_range[1]) - 1
        moving = moving or bool(rig.animation_data and rig.animation_data.action)
        rig.hide_set(True)  # turn it on in the outliner to pose
    moving = moving and sum(len(o.data.polygons) for o in scene.objects if o.type == 'MESH') < 600000  # a crowd of ver02 figures stands still; the space bar starts it
    for area in window.screen.areas:
        if area.type != 'VIEW_3D':
            continue
        space = area.spaces.active
        space.shading.type = 'RENDERED'
        space.shading.use_scene_lights_render = space.shading.use_scene_world_render = True
        space.overlay.show_relationship_lines = space.overlay.show_extras = False
        space.overlay.show_bones = False  # Viewport Overlays > Bones brings them back
        view = space.region_3d
        view.view_perspective = 'PERSP'
        view.view_rotation = Euler((math.radians(90 - float(tilt)), 0, math.radians(float(turn)))).to_quaternion()
        region = next(r for r in area.regions if r.type == 'WINDOW')
        with bpy.context.temp_override(window=window, area=area, region=region):
            for o in scene.objects:
                if o.type == 'MESH' or o.instance_collection:
                    o.select_set(True)
            bpy.ops.view3d.view_selected()
            view.view_distance *= 0.7 if any(o.instance_collection for o in scene.objects) else 1  # view_selected leaves a wide edge around scenes
            bpy.ops.object.select_all(action='DESELECT')
            if moving and not window.screen.is_animation_playing:
                bpy.ops.screen.animation_play()
    if len(args) > 3:
        bpy.app.timers.register(lambda: bpy.ops.screen.screenshot(filepath=args[3]) and None, first_interval=4)


bpy.app.timers.register(ready, first_interval=0.5)
