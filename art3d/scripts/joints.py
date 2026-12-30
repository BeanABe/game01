# Author: Vu Le Minh
"""Joints that bend far without being pressed flat.

A point that follows two bones lies between the two places they want it at. When one of them is turned far away, this place
in the middle comes close to the axis: a raised arm turns flat at the shoulder, a bent elbow thin. `halve` looks for such
joints in the finished movements and gives them helper bones (`armUpLHalf`), which turn by a part of the angle; the points
between the two bones follow the helper. It works in every game, as the helpers are ordinary bones with ordinary keys."""
import math

import bpy
import numpy as np
from mathutils import Quaternion

FAR = math.radians(80)  # a joint that never bends more stays as it is
STEP = math.radians(80)  # the most that two neighbours in a chain of helpers may differ


def keys(action, bone):
    """[(frame, turn, move, size)] of one bone."""
    out = {}
    for layer in action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for c in bag.fcurves:
                    if c.data_path.startswith(f'pose.bones["{bone}"].'):
                        for k in c.keyframe_points:
                            out.setdefault(round(k.co[0], 3), {})[c.data_path.rsplit('.', 1)[1], c.array_index] = k.co[1]
    take = lambda v, what, start: [v.get((what, i), s) for i, s in enumerate(start)]
    return [(f, Quaternion(take(v, 'rotation_quaternion', (1, 0, 0, 0))), take(v, 'location', (0, 0, 0)), take(v, 'scale', (1, 1, 1))) for f, v in sorted(out.items())]


def angle(q):
    """0 to 360 degrees; a turn that goes on past half a circle keeps its way round."""
    return 2 * math.acos(max(-1, min(1, q.normalized().w)))


def relax(o, table, jump=0.2, rings=14, rounds=60):
    """Where body and arm are one skin, two neighbours in the armpit may follow two different bones, and the skin tears when
    the arm goes up. Looks for such places and lets the shares run softly into each other around them."""
    mesh = o.data
    ends = np.empty(len(mesh.edges) * 2, np.int32)
    mesh.edges.foreach_get('vertices', ends)
    a, b = ends.reshape(-1, 2).T
    names = sorted({n for w in table for n in w})
    column = {n: i for i, n in enumerate(names)}
    share = np.zeros((len(table), len(names)), np.float32)
    for i, w in enumerate(table):
        for n, x in w.items():
            share[i, column[n]] = x
    share /= np.maximum(share.sum(1, keepdims=True), 1e-9)
    torn = np.abs(share[a] - share[b]).max(1) > jump
    if torn.sum() < 20:
        return set()
    near = np.zeros(len(table), bool)
    near[a[torn]] = near[b[torn]] = True
    for _ in range(rings):
        on = near[a] | near[b]
        near[a[on]] = near[b[on]] = True
    on = near[a] & near[b]
    a, b, points = a[on], b[on], np.flatnonzero(near)
    count = np.maximum(np.bincount(a, minlength=len(table)) + np.bincount(b, minlength=len(table)), 1)[points, None]
    used = np.flatnonzero(share[points].max(0) > 0)
    for _ in range(rounds):
        around = np.stack([np.bincount(a, share[b, c], len(table)) + np.bincount(b, share[a, c], len(table)) for c in used], 1)[points]
        share[np.ix_(points, used)] = 0.4 * share[np.ix_(points, used)] + 0.6 * around / count
    for i in points:
        table[i] = {names[c]: float(share[i, c]) for c in used if share[i, c] > 0.004}
    return set(points.tolist())


def halve(rig, objs, say=print):
    bones = {b.name: b.parent.name for b in rig.data.bones if b.parent}
    bend = {}
    for name in bones:
        bend[name] = max((angle(q) for a in bpy.data.actions for _, q, _, _ in keys(a, name)), default=0)
    done = {}
    tables = {}
    for o in objs:
        index = {g.index: g.name for g in o.vertex_groups if g.name in rig.data.bones}
        tables[o] = [{index[g.group]: g.weight for g in v.groups if g.group in index and g.weight > 0} for v in o.data.vertices]
    changed = {o: relax(o, t) if o.name == 'Body' else set() for o, t in tables.items()}  # clothes and fingers keep their edges
    if any(changed.values()):
        say('RELAXED', ', '.join(f'{o.name} {len(c)}' for o, c in changed.items() if c))
    for name, parent in bones.items():
        if not FAR < bend[name] < math.radians(300):
            continue
        shared = {o: [i for i, w in enumerate(t) if name in w and parent in w] for o, t in tables.items()}
        if sum(map(len, shared.values())) < 40:
            continue
        n = max(1, math.ceil(bend[name] / STEP) - 1)
        chain = [parent, *[f'{name}Half{i + 1 if n > 1 else ""}' for i in range(n)], name]
        done[name] = chain[1:-1]
        for o, points in shared.items():
            for i in points:
                w = tables[o][i]
                both = w[parent] + w[name]
                at = w[name] / both * (n + 1)
                k = min(int(at), n)
                del w[parent], w[name]
                for bone, share in ((chain[k], both * (k + 1 - at)), (chain[k + 1], both * (at - k))):
                    if share > 0:
                        w[bone] = w.get(bone, 0) + share
                changed[o].add(i)
    if not done and not any(changed.values()):
        return done
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode='EDIT')
    for name, helpers in done.items():
        old = rig.data.edit_bones[name]
        for h in helpers:
            b = rig.data.edit_bones.new(h)
            b.head, b.tail, b.roll, b.parent = old.head, old.tail, old.roll, old.parent
            b.inherit_scale = old.inherit_scale
    bpy.ops.object.mode_set(mode='OBJECT')
    for o, points in changed.items():
        groups = {}
        for i in points:
            w = tables[o][i]
            for bone in sorted(w, key=w.get)[:-4]:  # four bones for a point at most
                del w[bone]
            total = sum(w.values())
            for g in o.data.vertices[i].groups:
                if o.vertex_groups[g.group].name in rig.data.bones and o.vertex_groups[g.group].name not in w:
                    groups.setdefault((o.vertex_groups[g.group].name, 0.0), []).append(i)
            for bone, share in w.items():
                groups.setdefault((bone, round(share / total, 3)), []).append(i)  # 0.01 is a step of 4 mm on a raised arm, it shows on shiny skin
        for (bone, share), some in groups.items():
            group = o.vertex_groups.get(bone) or o.vertex_groups.new(name=bone)
            if share > 0.002:
                group.add(some, share, 'REPLACE')
            else:
                group.remove(some)
    rig.animation_data_create()
    for action in list(bpy.data.actions):
        found = {name: keys(action, name) for name in done}
        rig.animation_data.action = action
        if action.slots and rig.animation_data.action_slot is None:
            rig.animation_data.action_slot = action.slots[0]
        for name, helpers in done.items():
            for i, h in enumerate(helpers, 1):
                part, b = i / (len(helpers) + 1), rig.pose.bones[h]
                b.rotation_mode = 'QUATERNION'
                for frame, q, move, size in found[name]:
                    a = angle(q)
                    axis = np.array(q.normalized())[1:]
                    axis = axis / max(np.linalg.norm(axis), 1e-9)
                    b.rotation_quaternion = (math.cos(a * part / 2), *(axis * math.sin(a * part / 2)))
                    b.location = [part * m for m in move]
                    b.scale = [1 + part * (s - 1) for s in size]
                    for what in ('rotation_quaternion', 'location', 'scale'):
                        b.keyframe_insert(what, frame=frame)
    rig.animation_data.action = None
    for b in rig.pose.bones:
        b.matrix_basis.identity()
    if done:
        say('HELPERS', ', '.join(f'{n} {math.degrees(bend[n]):.0f}' for n in done))
    return done
