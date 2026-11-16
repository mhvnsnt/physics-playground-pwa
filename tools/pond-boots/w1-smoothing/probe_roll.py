"""Probe the Pond W1 bake: measure the body's FRONT (belly) direction from the
bones, the body's long axis, and the mesh-vs-armature transforms.

Answers: is the RIG rolled onto its side (belly facing the camera, not up),
or is the MESH offset from a correct rig?  Also prints rest-pose bone axes
so the roll axis can be identified.

Run: blender -t 4 --background <blend> --python probe_roll.py --
Writes JSON to stdout.
"""
import bpy
import json
from mathutils import Vector

scene = bpy.context.scene
arm = None
for ob in bpy.data.objects:
    if ob.type == 'ARMATURE':
        arm = ob
        break
print("ARMATURE:", arm.name if arm else None)
print("ARMATURE object transform: loc=%s rot_euler=%s scale=%s" % (
    tuple(round(v, 4) for v in arm.location),
    tuple(round(v, 4) for v in arm.rotation_euler),
    tuple(round(v, 4) for v in arm.scale)))

# mesh objects + their Armature modifiers
for ob in bpy.data.objects:
    if ob.type == 'MESH':
        mods = [(m.type, getattr(m, 'object', None).name if getattr(m, 'object', None) else None)
                for m in ob.modifiers if m.type == 'ARMATURE']
        print("MESH %r parent=%r loc=%s rot=%s scale=%s armature_mods=%s" % (
            ob.name, ob.parent.name if ob.parent else None,
            tuple(round(v, 4) for v in ob.location),
            tuple(round(v, 4) for v in ob.rotation_euler),
            tuple(round(v, 4) for v in ob.scale), mods))

# rest-pose bone axes: which local axis points where in world space.
# For a bone, matrix_local columns are the local X/Y/Z axes in armature space.
# Armature space == world here if the armature object has identity transform.
def axes_world(bone, matrix):
    # matrix is the bone's world matrix (rest: matrix_local, posed: matrix)
    # columns 0,1,2 are local X, Y, Z in world space
    m = matrix
    return {
        'X': [round(v, 3) for v in (m[0][0], m[1][0], m[2][0])],
        'Y': [round(v, 3) for v in (m[0][1], m[1][1], m[2][1])],
        'Z': [round(v, 3) for v in (m[0][2], m[1][2], m[2][2])],
        'head': [round(v, 3) for v in (m[0][3], m[1][3], m[2][3])],
    }

bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode='POSE')
pb = arm.pose.bones
# rest pose: go to frame 1 and clear pose? Instead use bone.matrix_local via edit bones.
bpy.ops.object.mode_set(mode='EDIT')
eb = arm.data.edit_bones
for name in ('Root', 'pelvis', 'spine', 'spine.001', 'thigh.L', 'thigh.R'):
    if name in eb:
        b = eb[name]
        print("REST bone %r axes(world): %s" % (name, axes_world(b, b.matrix)))
bpy.ops.object.mode_set(mode='POSE')

# posed frames: belly direction + long axis.
# Belly direction: the pelvis bone's local axis that points at the camera (-Y)
# in the rest pose. Determine it from the rest matrix above (print), then
# track it. We report ALL THREE local axes in world space at each frame so
# the belly direction can be read off without assuming which axis it is.
out = {}
for fr in (1867, 1868, 1985, 2041, 2102):
    scene.frame_set(fr)
    bpy.context.view_layer.update()
    fdata = {}
    for name in ('Root', 'pelvis', 'spine', 'spine.001', 'head', 'thigh.L', 'thigh.R', 'upper_arm.L'):
        if name in pb:
            b = pb[name]
            fdata[name] = axes_world(b, b.matrix)
    # body long axis: head bone head-pos minus pelvis head-pos, normalized
    if 'head' in pb and 'pelvis' in pb:
        hp = Vector(pb['head'].matrix.translation)
        pp = Vector(pb['pelvis'].matrix.translation)
        long_ax = (hp - pp)
        long_ax.normalize()
        fdata['long_axis_head_dir'] = [round(v, 3) for v in long_ax]
        fdata['pelvis_pos'] = [round(v, 3) for v in pp]
        fdata['head_pos'] = [round(v, 3) for v in hp]
    out[fr] = fdata
print("POSED_JSON_BEGIN")
print(json.dumps(out, indent=1))
print("POSED_JSON_END")
