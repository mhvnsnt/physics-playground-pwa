#!/usr/bin/env python3
"""Which-way-up probe for the 471 W1 re-bake (v3 global orientation).
RUNS INSIDE BLENDER ONLY. Opens a baked .blend, samples the W1 window,
and reports whether the body is LYING DOWN (hip thrust) or still
standing/bent-double. No rendering.
Usage:
  blender --background <baked.blend> --python probe_471_wayup.py -- \
    --action RETARGETED_TOP15_v471_pond_v3 --start 1868 --end 2103
Meters (all sampled every 2nd frame):
  - spine_angle_from_vertical_deg: spine.001 Y axis vs world Z.
    LYING = ~70-100 deg (spine near-horizontal). WRONG (bent double)
    = ~60-70 deg with pelvis at standing height. UPRIGHT = ~0-20 deg.
  - pelvis_z: spine bone head world Z (pelvis height). LYING = low
    (< 1.0; the pelvis rests near the floor). WRONG = standing height
    (~2.05 in this blend's scale).
  - foot_z_L / foot_z_R: foot bone head world Z. LYING = on the floor
    (< 0.5). WRONG = in the air (~1.75-2.0).
  - root_rot_Y_deg: Root rotation_euler[1] (local Y). W1 should be
    ~ -66 deg (lying, head to image left). Standing clips ~ 0 deg.
  - root_loc_z: Root location Z (should be ~0, pelvis on the floor).
PASS = spine ~horizontal AND pelvis low AND feet on floor.
"""
import argparse, json, math, sys
import bpy
from mathutils import Vector

def parse():
    argv = sys.argv[sys.argv.index("--") + 1:]
    p = argparse.ArgumentParser()
    p.add_argument("--action", required=True)
    p.add_argument("--start", type=int, default=1)
    p.add_argument("--end", type=int, required=True)
    p.add_argument("--armature", default="tsuyu rig")
    return p.parse_args(argv)

a = parse()
arm = bpy.data.objects.get(a.armature)
if arm is None or arm.type != "ARMATURE":
    raise SystemExit("no armature %s" % a.armature)
act = bpy.data.actions.get(a.action)
if act is None:
    raise SystemExit("no action %s" % a.action)
arm.animation_data_create()
arm.animation_data.action = act
scene = bpy.context.scene
scene.render.fps = 30
pb = arm.pose.bones
Z = Vector((0, 0, 1))

def bone_y(name):
    b = pb.get(name)
    if b is None:
        return None
    return (arm.matrix_world.to_3x3() @ b.matrix.to_3x3()
            @ Vector((0, 1, 0))).normalized()

def bone_head_world(name):
    b = pb.get(name)
    if b is None:
        return None
    return arm.matrix_world @ b.head

def angle_deg(v1, v2):
    if v1 is None or v2 is None:
        return None
    d = max(-1.0, min(1.0, v1.dot(v2)))
    return math.degrees(math.acos(d))

frames = list(range(a.start, a.end + 1, 2))
spine_ang, pelvis_z, foot_zl, foot_zr, root_rot, root_locz = [], [], [], [], [], []
for f in frames:
    scene.frame_set(f)
    bpy.context.view_layer.update()
    sa = angle_deg(bone_y("spine.001"), Z)
    if sa is not None:
        spine_ang.append(sa)
    sh = bone_head_world("spine")
    if sh is not None:
        pelvis_z.append(round(sh.z, 3))
    fl = bone_head_world("foot.L")
    fr = bone_head_world("foot.R")
    if fl is not None:
        foot_zl.append(round(fl.z, 3))
    if fr is not None:
        foot_zr.append(round(fr.z, 3))
    rt = pb.get("Root")
    if rt is not None:
        root_rot.append(round(math.degrees(rt.rotation_euler[1]), 1))
        root_locz.append(round(rt.location.z, 3))

def stats(vals):
    if not vals:
        return {"n": 0}
    s = sorted(vals)
    return {"n": len(s), "min": round(s[0], 2), "median": round(s[len(s)//2], 2),
            "max": round(s[-1], 2)}

out = {
    "action": a.action,
    "frames_sampled": "%d..%d step 2 (%d samples)" % (a.start, a.end, len(frames)),
    "spine_angle_from_vertical_deg": stats(spine_ang),
    "pelvis_z": stats(pelvis_z),
    "foot_z_L": stats(foot_zl),
    "foot_z_R": stats(foot_zr),
    "root_rot_Y_deg": stats(root_rot),
    "root_loc_z": stats(root_locz),
}
print("WAYUP " + json.dumps(out))
