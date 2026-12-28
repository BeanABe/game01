# Author: Vu Le Minh
"""The light and the floor for looking at models in Blender. Nothing of this goes into a game."""
import math

import bpy
from mathutils import Vector


def sun(scene, direction=(0.45, 0.95, -1.05)):
    """A low sun from the front left; its shadows are soft at the edge."""
    lamp = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN'))
    lamp.data.energy, lamp.data.angle = math.pi, math.radians(3)
    lamp.rotation_euler = Vector(direction).to_track_quat('-Z', 'Y').to_euler()
    scene.collection.objects.link(lamp)
    return lamp


def floor(scene, x=0.0, y=0.0, radius=4.0, z=-0.004, color=(0.36, 0.6, 0.21), dark=(0.13, 0.3, 0.12)):
    """A round patch of ground that catches shadows and fades out at its edge."""
    n = 64
    mesh = bpy.data.meshes.new('floor')
    mesh.from_pydata([(0, 0, 0)] + [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n), 0) for i in range(n)], [], [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)])
    o = bpy.data.objects.new('floor', mesh)
    o.location, o.scale, o.hide_select = (x, y, z), (radius, radius, 1), True
    scene.collection.objects.link(o)
    mat = bpy.data.materials.new('floor')
    mat.use_nodes = True
    mat.surface_render_method = 'BLENDED'
    t = mat.node_tree
    t.nodes.clear()
    new = lambda kind: t.nodes.new(f'ShaderNode{kind}')
    light, rgb, ramp, glow, clear, mix, out = (new(k) for k in ('BsdfDiffuse', 'ShaderToRGB', 'ValToRGB', 'Emission', 'BsdfTransparent', 'MixShader', 'OutputMaterial'))
    ramp.color_ramp.interpolation = 'EASE'
    a, b = ramp.color_ramp.elements
    a.position, a.color, b.position, b.color = 0.05, (*dark, 1), 0.5, (*color, 1)
    where, far, edge = new('TexCoord'), new('VectorMath'), new('ValToRGB')
    far.operation = 'LENGTH'
    edge.color_ramp.interpolation = 'EASE'
    c, d = edge.color_ramp.elements
    c.position, c.color, d.position, d.color = 0.7, (1, 1, 1, 1), 1.0, (0, 0, 0, 1)
    for p, q in ((light.outputs[0], rgb.inputs[0]), (rgb.outputs[0], ramp.inputs[0]), (ramp.outputs[0], glow.inputs[0]), (where.outputs['Object'], far.inputs[0]), (far.outputs['Value'], edge.inputs[0]),
                 (edge.outputs[0], mix.inputs[0]), (clear.outputs[0], mix.inputs[1]), (glow.outputs[0], mix.inputs[2]), (mix.outputs[0], out.inputs[0])):
        t.links.new(p, q)
    mesh.materials.append(mat)
    return o
