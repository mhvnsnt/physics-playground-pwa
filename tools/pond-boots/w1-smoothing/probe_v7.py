#!/usr/bin/env python3
"""Verify a v7 bake: bone world directions vs source segment directions.

Opens a baked blend, sets its action, and for each probe frame measures:
  - each limb bone's long-axis (local Y) world direction vs the source
    segment direction from the (smoothed) pose CSV (angle between them
    must be ~0 deg if the aim solve works),
  - each limb bone's swing-axis (lax) world direction vs the camera axis
    Y (must be ~0 deg — the limb bends in the image plane),
  - the belly direction (spine local Z) angle from up (supine check).
Run inside Blender (background) on a baked blend (never saved).
Usage: blender --background <blend> --python probe_v7.py -- --csv <pose.csv>
"""
import argparse, csv, json, math, sys
import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
p = argparse.ArgumentParser()
p.add_argument("--csv", required=True)
p.add_argument("--frames", default="1868,1986,2042,2103")
a = p.parse_args(argv)

MAP = {"upperArm_L": "upper_arm.L", "upperArm_R": "upper_arm.R",
       "lowerArm_L": "forearm.L", "lowerArm_R": "forearm.R",
       "upperLeg_L": "thigh.L", "upperLeg_R": "thigh.R",
       "lowerLeg_L": "shin.L", "lowerLeg_R": "shin.R",
       "foot_L": "foot.L", "foot_R": "foot.R"}
LAX = {"upperArm_L": 0, "upperArm_R": 0, "lowerArm_L": 0, "lowerArm_R": 0,
       "upperLeg_L": 2, "upperLeg_R": 2, "lowerLeg_L": 2, "lowerLeg_R": 2,
       "foot_L": 0, "foot_R": 0}
SEG = {"upperArm_L": ("l_shoulder", "l_elbow"),
       "upperArm_R": ("r_shoulder", "r_elbow"),
       "lowerArm_L": ("l_elbow", "l_wrist"),
       "lowerArm_R": ("r_elbow", "r_wrist"),
       "upperLeg_L": ("l_hip", "l_knee"),
       "upperLeg_R": ("r_hip", "r_knee"),
       "lowerLeg_L": ("l_knee", "l_ankle"),
       "lowerLeg_R": ("r_knee", "r_ankle"),
       "foot_L": ("l_ankle", "l_foot"),
       "foot_R": ("r_ankle", "r_foot")}

rows = {int(float(r["frame"])): r for r in csv.DictReader(open(a.csv))}

def src_dir(frame_src, job):
    x, y = SEG[job]
    r = rows[frame_src]
    dx = float(r[y + "_x"]) - float(r[x + "_x"])
    dy = float(r[y + "_y"]) - float(r[x + "_y"])
    v = Vector((dx, 0.0, -dy))
    return v.normalized()

arm = next((o for o in bpy.data.objects if o.type == "ARMATURE"), None)
pb = arm.pose.bones
scene = bpy.context.scene
out = {}
for frame in [int(x) for x in a.frames.split(",")]:
    scene.frame_set(frame)
    bpy.context.view_layer.update()
    fsrc = frame - 1
    entry = {}
    for job, bname in MAP.items():
        b = pb[bname]
        R = b.matrix.to_3x3()
        long_axis = (R @ Vector((0, 1, 0))).normalized()
        lax_axis = (R @ Vector((1, 0, 0)) if LAX[job] == 0 else
                    R @ Vector((0, 0, 1))).normalized()
        tgt = src_dir(fsrc, job)
        ang = math.degrees(long_axis.angle(tgt))
        hinge = math.degrees(lax_axis.angle(Vector((0, 1, 0))))
        hinge = min(hinge, 180.0 - hinge)  # axis: sign-free
        entry[job] = {"long": [round(v, 3) for v in long_axis],
                      "target": [round(v, 3) for v in tgt],
                      "err_deg": round(ang, 2),
                      "hinge_from_Y_deg": round(hinge, 2)}
    # belly: spine local Z in world (spine bone = pelvis "spine")
    spine = pb["spine"]
    belly = (spine.matrix.to_3x3() @ Vector((0, 0, 1))).normalized()
    entry["belly"] = {"dir": [round(v, 3) for v in belly],
                      "from_up_deg": round(math.degrees(
                          belly.angle(Vector((0, 0, 1)))), 2)}
    # Root rotation mode + euler
    root = pb["Root"]
    entry["root"] = {"mode": root.rotation_mode,
                     "euler_deg": [round(math.degrees(v), 1)
                                   for v in root.rotation_euler]}
    out[frame] = entry

print("PROBE_V7_JSON_BEGIN")
print(json.dumps(out, indent=1))
print("PROBE_V7_JSON_END")
