# Author: Vu Le Minh
"""A kind, shy version of the red oni: no club, worried brows, and two faces to choose from.
The shy face is eyes + shyMouth, the happy one joyEyes + joyMouth. The happy one is hidden at first: its bones
have the scale 0.001. For a happy oni give those two the scale 1, and eyes and shyMouth 0.001.
blender --background --python art3d/scripts/oni_kind.py            builds it
blender --background --python art3d/scripts/oni_kind.py -- face    only hides the happy face in the finished files"""
import inspect
import json
import struct
import sys
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[1]
JOY = ('joyMouth', 'joyEyes')
sys.path.insert(0, str(ROOT / 'scripts'))
sys.dont_write_bytecode = True
import bosses_folk  # noqa: E402
import bosses_ver02 as b2  # noqa: E402
import kit  # noqa: E402



def hide_joy():
    """Hides the happy face in the blend and the glb, and takes its size out of the movements."""
    path = kit.ROOT / 'blend/monsters/oni-kind-ver02.blend'
    bpy.ops.wm.open_mainfile(filepath=str(path))
    for o in bpy.data.objects:
        if o.type == 'ARMATURE':
            for n in JOY:
                o.pose.bones[n].scale = (0.001,) * 3
    for action in bpy.data.actions:
        for bag in (b for l in action.layers for s in l.strips for b in s.channelbags):
            for curve in [c for c in bag.fcurves if c.data_path.endswith('scale') and any(f'"{n}"' in c.data_path for n in JOY)]:
                bag.fcurves.remove(curve)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_mainfile(compress=True)
    path = kit.ROOT / 'glb/monsters/oni-kind-ver02.glb'
    data = path.read_bytes()
    long = struct.unpack('<I', data[12:16])[0]
    book, rest = json.loads(data[20:20 + long]), data[20 + long:]
    joy = [i for i, n in enumerate(book['nodes']) if n.get('name') in JOY]
    for i in joy:
        book['nodes'][i]['scale'] = [0.001] * 3
    for a in book['animations']:
        a['channels'] = [c for c in a['channels'] if not (c['target']['node'] in joy and c['target']['path'] == 'scale')]
    text = json.dumps(book, separators=(',', ':')).encode()
    text += b' ' * (-len(text) % 4)
    path.write_bytes(struct.pack('<4sII', b'glTF', 2, 20 + len(text) + len(rest)) + struct.pack('<I4s', len(text), b'JSON') + text + rest)


if sys.argv[-1] == 'face':
    hide_joy()
    sys.exit()
src = inspect.getsource(bosses_folk.oni)


def swap(old, new, many=1):
    global src
    assert src.count(old) == many, (old, src.count(old))
    src = src.replace(old, new)


swap("dots(F, 0.103, 0.662, 0.0225, 0.0345, color='#33232c')", "dots(F, 0.103, 0.66, 0.0275, 0.041, color='#33232c')")
swap("line([(0.055 * k, 0.708, 0.0135), (0.095 * k, 0.724, 0.0165), (0.142 * k, 0.741, 0.0125)]", "line([(0.062 * k, 0.746, 0.0095), (0.1 * k, 0.741, 0.0135), (0.146 * k, 0.722, 0.0085)]")
swap("blush(F, 0.18, 0.608, '#c94a4a', 0.036, 0.036)", "blush(F, 0.172, 0.606, '#f79a90', 0.036, 0.025)")
mouth = "    face.append(line([(-0.066, 0.596, 0.005)"
at = src.index(mouth)
end = src.index('\n', at)
src = src[:at] + """    # a small wavy mouth for shy moments, a wide open one and closed eyes for happy ones
    face.append(line([(-0.036, 0.594, 0.0045), (-0.018, 0.6, 0.0062), (0, 0.593, 0.0064), (0.018, 0.6, 0.0062), (0.036, 0.594, 0.0045)], F, '#4a2430', 'shyMouth', 0.004))
    d_shape = lambda w, h: (lambda a: (w * math.cos(a), h * math.sin(a) if math.sin(a) < 0 else 0.13 * h * math.sin(a)))
    face += [patch((0, 0.603), d_shape(0.061, 0.052), F, '#4a1c2a', 'joyMouth', 0.004, 5, 40), patch((0, 0.569), oval(0.03, 0.0145), F, '#f08a86', 'joyMouth', 0.0062, 3, 26)]
    face += [line([(0.066 * k, 0.65, 0.006), (0.084 * k, 0.672, 0.0095), (0.104 * k, 0.681, 0.0105), (0.124 * k, 0.672, 0.0095), (0.142 * k, 0.65, 0.006)], F, '#33232c', 'joyEyes', 0.004) for k in (1, -1)]""" + src[end:]
swap("bow=('hips', (0, by, 0.32), (0, by, 0.23)))", "bow=('hips', (0, by, 0.32), (0, by, 0.23)), shyMouth=('head', (0, -0.2, 0.596), (0, -0.2, 0.63)), joyMouth=('head', (0, -0.2, 0.596), (0, -0.2, 0.63)), joyEyes=('head', (0, -0.2, 0.66), (0, -0.2, 0.7)))")
swap("clips = [(n_, f, held(m, R=(grip, look))) for n_, f, m in base + JUMP]", "clips = base + JUMP")
at = src.index("    clips = swapped(clips, attack=")
src = src[:at] + src[src.index('\n', at) + 1:]
swap(", 'Club': club}", "}")
space = vars(bosses_folk)
for name in ('oval', 'patch'):
    if name not in space:
        import creatures
        space[name] = getattr(creatures, name)
exec(src.replace('def oni():', 'def oni_kind():'), space)

b2.MOULDS['oni-kind'] = bosses_folk.monster('oni-kind', 'Kind red oni', space['oni_kind'], 2.25, 0.62)
how = dict(b2.HOW['oni'])
how.pop('more')
b2.HOW['oni-kind'] = how


def build(name='oni-kind'):
    b2.build(name)
    hide_joy()


if __name__ == '__main__':
    build()
