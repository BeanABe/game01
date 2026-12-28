# Author: Vu Le Minh
"""Puts models together in one file, to see how they fit:
blender --background --python art3d/scripts/scenes.py [-- scene ...]
Every model is loaded once and then placed as often as needed."""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
sys.dont_write_bytecode = True
import stage  # noqa: E402

LOOP = {'pond': 'swim', 'pond-snow': 'swim', 'sakura': 'sway', 'sakura-snow': 'sway', 'sprinkler': 'spin', 'tower': 'idle', 'cannon': 'idle',
        **{n: 'sway' for n in ('grass-small', 'grass-large', 'grass-tuft', 'daisy', 'buttercups', 'clover-flower', 'flower-white', 'flower-yellow', 'flower-pink', 'lawn')}}  # people: hold
for kind, move, ways in (('sprinkler', 'spin', ('splash', 'ice')), ('tower', 'idle', ('double', 'giant')), ('cannon', 'idle', ('huge', 'sneezy'))):
    LOOP.update({f'{kind}-{n}-{way}': move for n in (2, 3) for way in ways})
FRAMES = 720


def load(name):
    """'dad-1:racket' is Dad with the racket in his right hand; 'be-1/cheer' picks a movement."""
    person, _, move = name.partition('/')
    person, _, held = person.partition(':')
    source = next(ROOT.glob(f'blend/*/{person}.blend'))
    box = bpy.data.collections.new(name)
    move = move or LOOP.get(person) or ('hold' if held else 'idle')
    with bpy.data.libraries.load(str(source)) as (have, want):
        want.objects = [o for o in have.objects if o != 'sun']
        want.actions = [a for a in have.actions if a == move]
    for o in want.objects:
        box.objects.link(o)
    rig = next((o for o in want.objects if o.type == 'ARMATURE'), None)
    if rig and want.actions:
        action = want.actions[0]
        rig.animation_data_create().action = action
        rig.animation_data.action_slot = action.slots[0]
        for curve in action.layers[0].strips[0].channelbag(action.slots[0]).fcurves:
            curve.modifiers.new('CYCLES')
    if held:
        with bpy.data.libraries.load(str(ROOT / 'blend' / 'weapons' / f'{held}.blend')) as (have, want):
            want.objects = [o for o in have.objects if o != 'sun']
        for o in want.objects:
            box.objects.link(o)
            o.location = rig.data.bones['gripR'].head_local
            follow = o.constraints.new('ARMATURE').targets.new()
            follow.target, follow.subtarget = rig, 'gripR'
    return box


def garden(snow=False):
    """The family yard, 7.5 m wide, with everything around it."""
    s = '-snow' if snow else ''
    things = [(f'ground{s}', 1.0, -1.0, 0, 1.62)]
    for i in (-3, -1.5, 0, 1.5, 3):  # the back is stone with lanterns, as after an upgrade
        things += [(f'fence-stone{s}', i, 3.75, 180), (f'fence-stone{s}', -3.75, i, -90), (f'fence-stone{s}', 3.75, i, 90)]
        things.append(('gate-blue', i, -3.75, 0) if i == -1.5 else (f'fence-stone{s}', i, -3.75, 0))
    for i in range(6):
        p = -3.75 + 1.5 * i
        lit = f'post-lantern{s}' if i in (0, 1, 2, 5) else f'post-stone{s}'
        things += [(lit, p, -3.75, 0), (f'post-stone{s}', p, 3.75, 0)]
        if 0 < i < 5:
            things += [(f'post-stone{s}', -3.75, p, 0), (f'post-stone{s}', 3.75, p, 0)]
    things += [(f'house{s}' if snow else 'house-star', -1.55, 1.15, 0), (f'stepping-stones{s}', -1.7, -2.75, 0), (f'stepping-stones{s}', -1.5, -4.6, 0), (f'stepping-stones{s}', -1.5, -6.1, 0)]
    things += [(f'flower-box{s}', 0.75, -4.02, 0), (f'flower-box{s}', 2.2, -4.02, 0), (f'flower-box{s}', 4.02, -2.2, 90), (f'flower-box{s}', 4.02, 0.8, 90), (f'mailbox{s}', -2.75, -4.35, 0), (f'bush{s}', -3.1, -1.95, 0), (f'bush{s}', 1.05, 2.9, 0)]
    things += [('lamp', -3.15, -3.15, 0), ('lamp', 3.15, -3.15, 0), ('sprinkler', 0.35, -2.85, 0), ('tower', 2.75, 2.1, 25), ('cannon', 2.75, -0.75, 40)]
    things += [(f'pond{s}', 1.0, -5.7, 0), (f'kennel{s}', -4.6, -5.6, 25), (f'rocket{s}', 4.2, -5.6, 0), (f'shrine{s}', 6.3, 0.3, 20), (f'stone-lantern{s}', 5.3, -2.7, 0), (f'sakura{s}', 6.1, 3.9, 0)]
    if snow:
        things += [('bean-3:blaster', 0.75, -1.5, 14), ('be-1:bubble', 1.75, -2.45, 18), ('dad-3:laser-lamp', 1.75, 0.6, 16), ('mom-3:ice-staff', -0.75, -2.15, 12)]
    else:
        things += [('bean-1:blaster', 0.75, -1.5, 14), ('be-3:bubble', 1.75, -2.45, 18), ('dad-1:racket', 1.75, 0.6, 16), ('mom-1:pan', -0.75, -2.15, 12)]
    return things


def raid(snow=False):
    """The same yard with visitors on every side."""
    s = '-snow' if snow else ''
    away = {f'{n}{s}' for n in ('pond', 'kennel', 'rocket', 'shrine', 'stone-lantern')}
    things = [t for t in garden(snow) if t[0] not in away]
    front = ('fox', 'imp', 'snowman', 'penguin', 'frostling') if snow else ('dog', 'thief', 'slime', 'alien', 'jelly')
    right = ('bear', 'golem', 'spirit') if snow else ('zombie', 'pumpkin', 'balloon-blue')
    left = ('yeti', 'frostking') if snow else ('trash', 'thug')
    back = ('snowbot', 'imp') if snow else ('ufo', 'cat')
    things += [(f'{front[0]}/walk', -4.7, -5.6, 118), (f'{front[1]}/walk', -2.9, -5.3, 105), (f'{front[2]}/walk', 0.4, -5.7, 60), (f'{front[3]}/attack', 2.2, -4.95, 150), (f'{front[4]}/walk', 4.0, -5.4, -100)]
    things += [(f'{right[0]}/walk', 5.2, -2.6, -20), (f'{right[1]}/walk', 5.7, -0.2, -60), (f'{right[2]}/walk', 5.2, 1.8, -30)]
    things += [(f'{left[0]}/walk', -5.4, -2.6, 75), (f'{left[1]}/walk', -5.8, 0.1, 80), (f'{back[0]}/walk', 2.2, 5.6, 10), (f'{back[1]}/walk', 0.1, 5.0, 20)]
    return things


def fortress():
    """The yard with every upgrade there is."""
    new = {'house-star': 'house-3', 'fence-stone': 'fence-steel', 'post-stone': 'post-steel', 'post-lantern': 'post-steel', 'gate-blue': 'gate-steel', 'lamp': 'lamp-3-wide', 'sprinkler': 'sprinkler-3-splash', 'tower': 'tower-3-double', 'cannon': 'cannon-3-huge',
           'bean-1:blaster': 'bean-1:blaster-4', 'be-3:bubble': 'be-3:bubble-4', 'dad-1:racket': 'dad-1:racket-3', 'mom-1:pan': 'mom-1:pan-3'}
    return [(new.get(name, name), *rest) for name, *rest in garden()]


def street():
    """The sweet shop, with its visitors in front."""
    who = [('donut', -3.4, -4.6, 25), ('cookie', -1.9, -5.4, 20), ('cupcake', -0.5, -4.5, 20), ('gummybear', 0.9, -5.5, 25), ('pudding', 2.2, -4.6, 30), ('macaron', 3.7, -5.2, 35),
           ('lollipop', -4.6, -2.6, 20), ('croissant', 4.6, -3.2, 40), ('cottoncandy', 4.9, -1.2, 45), ('waffle', -4.9, -0.7, 15), ('cakeking', 5.4, 1.8, 45)]
    return [('sweet-shop', 0, 0, 0), *who]


def rows(*shelves, turn=0):
    """Straight rows as seen from the front left corner."""
    out, back = [], 0
    for depth, *names in shelves:
        back += depth
        x = -sum(w for _, w in names) / 2
        for name, w in names:
            a, b = x + w / 2, back
            out.append((name, (a - b) * math.sqrt(0.5), (a + b) * math.sqrt(0.5), turn))
            x += w
    return out


steps = lambda name, top, w: [(name if n == 1 else f'{name}-{n}', w) for n in range(1, top + 1)]
pair = lambda name, w: [(name, w), (f'{name}-snow', w)]
SCENES = {
    'garden': garden(),
    'garden-snow': garden(True),
    'raid': raid(),
    'raid-snow': raid(True),
    'monsters': rows((0, *[(f'balloon{c}', 0.6) for c in ('', '-blue', '-green', '-yellow', '-purple')]),
                     (2.5, ('jelly', 1.2), ('cat', 1.1), ('dog', 1.2), ('alien', 1.0), ('thief', 1.1), ('dizzy', 1.1), ('zombie', 1.1), ('thug', 1.2)),
                     (3.0, ('slime', 2.6), ('trash', 2.6), ('pumpkin', 2.6), ('robot', 2.8), ('ufo', 3.2)), turn=20),
    'monsters-snow': rows((0, ('frostling', 1.3), ('imp', 1.4), ('fox', 1.4), ('penguin', 1.4), ('spirit', 1.4), ('bear', 1.8)),
                          (3.0, ('frostking', 2.6), ('snowman', 2.5), ('yeti', 2.6), ('golem', 3.0), ('snowbot', 2.4)), turn=20),
    'monsters-school': rows((0, ('pencil', 1.2), ('eraser', 1.3), ('notebook', 1.5), ('gluestick', 1.3), ('scissors', 1.3)),
                            (2.8, ('paperplane', 1.4), ('schoolbag', 1.6), ('painttube', 1.6), ('setsquare', 1.7), ('chalkboard', 1.7)),
                            (3.0, ('bellmecha', 3.0)), turn=20),
    'monsters-sweets': rows((0, ('donut', 1.4), ('cookie', 1.4), ('cupcake', 1.2), ('gummybear', 1.3), ('pudding', 1.3)),
                            (2.8, ('macaron', 1.4), ('lollipop', 1.5), ('croissant', 1.7), ('cottoncandy', 1.5), ('waffle', 1.5)),
                            (3.0, ('cakeking', 3.0)), turn=20),
    'plants': rows((0, ('grass-small', 0.75), ('grass-large', 0.8), ('grass-tuft', 0.75), ('daisy', 0.65), ('buttercups', 0.7), ('clover-flower', 0.6)),
                   (0.9, ('bean-1', 1.2), ('flower-white', 0.7), ('flower-yellow', 0.7), ('flower-pink', 0.7), ('be-1', 1.2)), turn=30) + rows((4.7, ('lawn', 0))),
    'sweets-street': street(),
    'fortress': fortress(),
    'upgrades-house': rows((0, ('gate-wood', 2.0), ('fence-wood', 1.9), ('post-wood', 0.7), ('gate-blue', 2.0), ('fence-stone', 1.9), ('post-stone', 0.7), ('gate-steel', 2.0), ('fence-steel', 1.9), ('post-steel', 0.7)),
                           (6.5, ('house', 6.6), ('house-2', 6.6), ('house-3', 6.6))),
    'upgrades-helpers': rows(*[((0, 3.4, 2.6, 2.9)[i], (kind, w), *[(f'{kind}-{n}-{way}', w) for way in ways for n in (2, 3)]) for i, (kind, w, ways) in enumerate((
        ('lamp', 1.8, ('wide', 'cozy')), ('sprinkler', 1.8, ('splash', 'ice')), ('cannon', 1.8, ('huge', 'sneezy')), ('tower', 1.8, ('double', 'giant'))))]),
    'upgrades-weapons-kids': rows((0, *steps('tomato', 4, 0.36), ('bat', 0.95), *steps('bat', 4, 0.78)[1:]), (0.85, *steps('radish', 4, 0.9)), (0.85, *steps('blaster', 4, 0.55), *steps('marble', 4, 0.55)), (0.9, *steps('bubble', 4, 0.55), *steps('bow', 4, 0.45)), turn=-28),
    'upgrades-weapons-parents': rows((0, *steps('pan', 3, 0.75), ('katana', 1.15), *steps('katana', 3, 0.98)[1:]), (1.0, *steps('laser-lamp', 3, 0.65), ('racket', 1.05), *steps('racket', 3, 0.95)[1:]), turn=-28) + rows((1.9, *steps('fire-staff', 3, 0.85), *steps('ice-staff', 3, 0.85)), turn=30),
    'buildings': rows((0, ('house', 6.2), ('house-snow', 6.2)), (12.5, ('school', 6.2), ('kiosk', 5.6))),
    'pieces': rows((0, *pair('fence-wood', 1.9), *pair('post-wood', 0.6), ('gate-wood', 1.9), ('mailbox', 0.8), ('mailbox-snow', 0.8)),
                   (2.0, *pair('fence-stone', 1.9), *pair('post-stone', 0.7), *pair('post-lantern', 0.7), ('gate-blue', 1.9), ('roof-star', 0.9)),
                   (2.5, *pair('flower-box', 1.1), *pair('bush', 1.2), *pair('stepping-stones', 1.3), ('lamp', 0.9), ('sprinkler', 1.1), ('tower', 1.5), ('cannon', 1.5)),
                   (3.4, *pair('kennel', 1.8), *pair('rocket', 1.2), *pair('stone-lantern', 1.3)),
                   (4.6, *pair('pond', 3.1), *pair('shrine', 3.4)), (5.0, *pair('sakura', 3.4))),
}


LIFTED = {'lawn', *(p.stem for p in (ROOT / 'blend' / 'weapons').glob('*.blend'))}  # their origin is at the grass or at the grip


def lift(box):
    """How far to raise a model so that its lowest point is just above the floor."""
    return 0.01 - min((o.matrix_world @ Vector(c)).z for o in box.objects if o.type == 'MESH' for c in o.bound_box)


def build(name):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.view_settings.view_transform = 'Standard'
    scene.render.fps, scene.frame_start, scene.frame_end = 30, 0, FRAMES - 1
    scene['moving'] = True
    boxes = {}
    for i, (thing, x, y, turn, *size) in enumerate(SCENES[name]):
        boxes[thing] = boxes.get(thing) or load(thing)
        o = bpy.data.objects.new(f'{thing} {i}', None)
        o.instance_type, o.instance_collection = 'COLLECTION', boxes[thing]
        o.empty_display_size = 0.05
        o.location, o.rotation_euler = (x, y, lift(boxes[thing]) if thing in LIFTED else 0), (0, 0, math.radians(turn))
        if size:
            o.scale = (size[0], size[0], 1)
        scene.collection.objects.link(o)
    stage.sun(scene)
    if not any(t[0].startswith('ground') for t in SCENES[name]):
        xs, ys = ([t[k] for t in SCENES[name]] for k in (1, 2))
        x, y = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
        stage.floor(scene, x, y, max(math.dist((x, y), t[1:3]) for t in SCENES[name]) * 1.25 + 2)
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    out = ROOT / 'blend' / 'showcase' / f'{name}.blend'
    out.parent.mkdir(exist_ok=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(out), compress=True)
    print('BUILT', out)


for wanted in sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else SCENES:
    build(wanted)
