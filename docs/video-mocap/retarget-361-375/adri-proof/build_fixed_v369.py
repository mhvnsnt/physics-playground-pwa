#!/usr/bin/env python3
"""Build the fixed-model v369 job GLB for the Adri GPU test.

Takes the FIXED model (Adri_motion.glb: bare base + Hair 1 + Hair 2 +
Eyelashes, no clothes, 727-joint DEF rig) and puts the baked v369
RETARGETED action onto it by action transfer — bone names match the
old retarget GLB's rig exactly (verified: 727 joints, identical order
and names), so no re-bake is needed.

Also runs the hair-follow numeric check: hair-mesh bbox centre vs the
head bone world position at action frames 1, 92, 184. Hair is parented
under head (Hair 1 Rig / Hair 2 Rig are children of the head bone) and
skinned to it, so the offset should stay near-constant.

Output: adri-proof/adri_v369_fixed.glb with exactly ONE animation
(RETARGETED_v369_whole_adri) and meshes Adri Mesh / Hair 1 /
dForce Romantic Curly Hair.001 / Eyelashes only (no clothing).

Usage: blender -b --python build_fixed_v369.py
"""
import bpy, json, os
from mathutils import Vector

MOTION = '/home/hatch/workspace/favorites-source-fix/exports/Adri_motion.glb'
OLD = '/home/hatch/workspace/video-mocap/retarget-361-375/v369_whole-adri-retarget.glb'
OUT = '/home/hatch/workspace/video-mocap/retarget-361-375/adri-proof/adri_v369_fixed.glb'

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=MOTION)
motion_arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
print('MOTION ARM:', motion_arm.name, flush=True)
print('MOTION meshes:', sorted(o.name for o in bpy.data.objects if o.type == 'MESH'), flush=True)
print('ACTIONS after motion import:', [a.name for a in bpy.data.actions], flush=True)
before = set(bpy.data.objects)

bpy.ops.import_scene.gltf(filepath=OLD)
added = [o for o in bpy.data.objects if o not in before]
print('OBJECTS added by old import:', sorted(o.name for o in added), flush=True)
print('ACTIONS after old import:', [a.name for a in bpy.data.actions], flush=True)

v369 = bpy.data.actions.get('RETARGETED_v369_whole_adri')
assert v369 is not None, 'v369 action missing after import'
print('V369 range:', tuple(round(x, 1) for x in v369.frame_range),
      'fcurves:', len(v369.fcurves), flush=True)

if not motion_arm.animation_data:
    motion_arm.animation_data_create()
motion_arm.animation_data.action = v369
print('ASSIGNED v369 to', motion_arm.name, flush=True)

# Delete everything the old import added (its armature + mesh); the
# action datablock survives because the motion armature now uses it.
for o in added:
    bpy.data.objects.remove(o, do_unlink=True)
# Delete the other actions so the job GLB has exactly one RETARGETED action.
for a in list(bpy.data.actions):
    if a.name != 'RETARGETED_v369_whole_adri':
        print('REMOVING action:', a.name, 'users:', a.users, flush=True)
        bpy.data.actions.remove(a)
print('ACTIONS left:', [a.name for a in bpy.data.actions], flush=True)
print('OBJECTS left:', sorted(o.name for o in bpy.data.objects), flush=True)

# --- Hair-follow numeric check ---
scene = bpy.context.scene
scene.frame_start = 1
scene.frame_end = 184
hair_objs = [o for o in bpy.data.objects if o.type == 'MESH' and 'Hair' in o.name]
head_pb = motion_arm.pose.bones.get('head')
assert head_pb is not None, 'head pose bone missing'
offsets = {}
for f in (1, 92, 184):
    scene.frame_set(f)
    bpy.context.view_layer.update()
    head_w = motion_arm.matrix_world @ head_pb.matrix.translation
    row = {}
    for h in hair_objs:
        corners = [h.matrix_world @ Vector(c) for c in h.bound_box]
        c = sum(corners, Vector((0, 0, 0))) / len(corners)
        off = c - head_w
        row[h.name] = [round(v, 4) for v in off]
    offsets[f] = row
    print('HAIR-FOLLOW frame', f, 'head_w', [round(v, 3) for v in head_w], 'offsets', row, flush=True)
# spread of each hair offset across frames
for h in hair_objs:
    vs = [Vector(offsets[f][h.name]) for f in (1, 92, 184)]
    spread = max((vs[i] - vs[j]).length for i in range(3) for j in range(3))
    print('HAIR-FOLLOW', h.name, 'offset spread over frames 1/92/184:', round(spread, 4), 'm', flush=True)

# --- Export job GLB ---
bpy.ops.export_scene.gltf(
    filepath=OUT, export_format='GLB',
    export_animations=True, export_frame_range=True,
    export_force_sampling=True, export_nla_strips=False,
    export_optimize_animation_size=False)
print('EXPORTED', OUT, os.path.getsize(OUT), 'bytes', flush=True)
print(json.dumps({'out': OUT, 'size': os.path.getsize(OUT),
                  'hair_offsets': offsets}, indent=1), flush=True)
