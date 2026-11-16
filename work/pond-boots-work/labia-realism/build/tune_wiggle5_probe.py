#!/usr/bin/env python3
"""Tuning probe 3: NARROW sweep across the 2500 (50 mm) -> 5000 (0.0 mm)
cliff, no collision, to find a 1-4 mm point. Read-only."""
import bpy, json
from mathutils import Vector

BLEND = "/home/hatch/workspace/models-do-top15/out/v471-pond-v10-pelvic-closed.blend"
bpy.ops.wm.open_mainfile(filepath=BLEND)
arm = [o for o in bpy.data.objects if o.type == "ARMATURE"][0]
scene = bpy.context.scene
TIP_BONES = ["WIG_Labium_L_02", "WIG_Labium_R_02", "WIG_Perianal_L_02", "WIG_Perianal_R_02"]
ALL_CHAIN = ["WIG_Labium_L_01", "WIG_Labium_L_02", "WIG_Labium_R_01", "WIG_Labium_R_02",
             "WIG_Perianal_L_01", "WIG_Perianal_L_02", "WIG_Perianal_R_01", "WIG_Perianal_R_02"]

def tip(bone_name):
    pb = arm.pose.bones[bone_name]
    return Vector(arm.matrix_world @ pb.tail)

for tr in arm.animation_data.nla_tracks:
    for st in tr.strips:
        st.mute = True
try:
    arm.wiggle_freeze = False
except Exception:
    pass
scene.wiggle_enable = True
arm.wiggle_enable = True
try:
    arm.wiggle_self_collide = False
except Exception:
    pass
for bname in ALL_CHAIN:
    try:
        arm.pose.bones[bname].wiggle_collider = None
    except Exception:
        pass

WIN = list(range(1950, 1981))

def step_and_record(frames):
    out = {}
    for fr in frames:
        scene.frame_set(fr)
        bpy.context.view_layer.update()
        out[fr] = {b: tip(b) for b in TIP_BONES}
    return out

scene.wiggle_enable = False
arm.wiggle_enable = False
scene.frame_set(1838)
bpy.context.view_layer.update()
rigid = step_and_record(WIN)
scene.wiggle_enable = True
arm.wiggle_enable = True

CANDS = [
    ("cliff s3000", 3000.0, 1500.0, 35.0, 27.0),
    ("cliff s3500", 3500.0, 1750.0, 38.0, 29.0),
    ("cliff s4000", 4000.0, 2000.0, 41.0, 31.0),
    ("cliff s4500", 4500.0, 2250.0, 43.0, 33.0),
]
for label, sr, st, dr, dt in CANDS:
    for bname in ALL_CHAIN:
        pb = arm.pose.bones[bname]
        root = bname.endswith("_01")
        pb.wiggle_stiff = sr if root else st
        pb.wiggle_damp = dr if root else dt
        pb.wiggle_mass = 0.3 if root else 0.2
        pb.wiggle_gravity = 1.0
        pb.wiggle_stretch = 0.0
    for fr in range(1838, 1950):
        scene.frame_set(fr)
        bpy.context.view_layer.update()
    sim = step_and_record(WIN)
    jig = {b: round(max((sim[f][b] - rigid[f][b]).length * 1000 for f in WIN), 2) for b in TIP_BONES}
    print("TUNE %s -> jiggle %s" % (label, jig), flush=True)
print("TUNE5_DONE")
