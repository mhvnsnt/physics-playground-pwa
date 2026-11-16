#!/usr/bin/env python3
"""Merge the donor right-arm F-curves (video 301) into the 295 v5smooth bake.

Bone-masked layered animation, F-curve merge (the NLA recipe in code form):
  - Donor action: RETARGETED_TOP15_v301_donor (from v301-pond-donor.blend)
    - same person (Miss Anjela), same rig (Pond), same v5 retarget math,
      so the bone eulers are directly transferable.
  - Target action: RETARGETED_TOP15_v295_pond_v5smooth (v295-pond-v5smooth.blend)
  - Only shoulder.R / upper_arm.R / forearm.R rotation_euler curves are
    replaced; every other bone keeps its 295-tracked values.
  - The donor window (301 frames 290-381) is a calm frontal slow-pose:
    right arm hangs at her side, hand near her thigh, gentle motion
    (upper_arm.R max 1.0 deg/frame, forearm.R max 2.1 deg/frame).
  - The merged action is renamed ..._v5smooth_donor and the blend is saved
    in place (the working bake, NOT the delivered v295-pond.mp4's bake).

Run headless: blender -b <target.blend> --python merge_donor_arm_295.py
"""
import bpy
import sys

DONOR_BLEND = "/home/hatch/workspace/models-do-top15/out/v301-pond-donor.blend"
DONOR_ACTION = "RETARGETED_TOP15_v301_donor"
TARGET_ACTION = "RETARGETED_TOP15_v295_pond_v5smooth"
MERGED_ACTION = "RETARGETED_TOP15_v295_pond_v5smooth_donor"
BONES = ["shoulder.R", "upper_arm.R", "forearm.R"]

# Link the donor action into this file
with bpy.data.libraries.load(DONOR_BLEND, link=False) as (data_from, data_to):
    data_to.actions = [DONOR_ACTION]
donor = bpy.data.actions.get(DONOR_ACTION)
if donor is None:
    raise RuntimeError("donor action not found in " + DONOR_BLEND)

target = bpy.data.actions.get(TARGET_ACTION)
if target is None:
    raise RuntimeError("target action not found: " + TARGET_ACTION)

def channelbag(action):
    # Blender 5.x layered Action API
    return action.layers[0].strips[0].channelbags[0]

def curves_for(action, bone):
    path = 'pose.bones["%s"].rotation_euler' % bone
    return {fc.array_index: fc for fc in channelbag(action).fcurves
            if fc.data_path == path}

copied = {}
for bone in BONES:
    dcurves = curves_for(donor, bone)
    tcurves = curves_for(target, bone)
    # remove the target's existing curves for this bone
    tcb = channelbag(target)
    for fc in list(tcurves.values()):
        tcb.fcurves.remove(fc)
    nkeys = 0
    for idx, dfc in sorted(dcurves.items()):
        nfc = tcb.fcurves.new(
            'pose.bones["%s"].rotation_euler' % bone, index=idx)
        for kp in dfc.keyframe_points:
            nfc.keyframe_points.insert(kp.co[0], kp.co[1],
                                       options={'FAST'})
        nfc.update()
        nkeys += len(dfc.keyframe_points)
    copied[bone] = nkeys
    print("MERGED %s: %d keys from donor" % (bone, nkeys))

target.name = MERGED_ACTION
# make the merged action the active one on the rig
rig = None
for obj in bpy.data.objects:
    if obj.type == 'ARMATURE':
        rig = obj
        break
if rig is not None:
    if rig.animation_data is None:
        rig.animation_data_create()
    rig.animation_data.action = target
    print("ACTIVE ACTION on %s: %s" % (rig.name, target.name))

bpy.ops.wm.save_mainfile()
print("SAVED merged action %s" % MERGED_ACTION)
print("MERGE REPORT:", copied)
