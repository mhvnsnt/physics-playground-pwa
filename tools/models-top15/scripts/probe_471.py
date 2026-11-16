#!/usr/bin/env python3
"""Aliveness probe for a baked Pond retarget — RUNS INSIDE BLENDER ONLY.
Opens a baked .blend, samples the action, reports the meters Jay's
motion-validation rules require. No rendering.
Usage:
  blender --background <baked.blend> --python probe_471.py -- \
    --action RETARGETED_TOP15_v471_pond --start 1868 --end 2103
Meters:
  - arm angle from vertical (upper-arm bone Y vs world Z): median, max,
    % frames >60 deg. REJECT if arms stay >60 deg for seconds.
  - knee bend (thigh vs shin Y angle): range — must actually bend.
  - hip drive: hips_loc Z range (thrusts must show big vertical drive).
  - spine twist vs limb motion: which parts move (range per bone).
  - fcurve health: channels with zero variation (dead), max per-frame
    euler jump (flip if >170 deg in one frame).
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
    # armature-space Y axis of the bone (long axis), in world space.
    # (Blender 5.x: matrix_world is 4x4, so use its 3x3 rotation part.)
    return (arm.matrix_world.to_3x3() @ b.matrix.to_3x3()
            @ Vector((0, 1, 0))).normalized()

def action_fcurves(act):
    """All fcurves of an action. Blender 4.4+ layered actions keep them
    in layers[].strips[].channelbag.fcurves; legacy actions have
    .fcurves directly. (channelbag may be a callable in 5.2.)"""
    fcs = []
    if hasattr(act, "layers"):
        for layer in act.layers:
            for strip in layer.strips:
                cb = getattr(strip, "channelbag", None)
                if cb is None:
                    continue
                if callable(cb):
                    try:
                        cb = cb()
                    except Exception:
                        continue
                try:
                    fcs.extend(cb.fcurves)
                except Exception:
                    pass
    if not fcs and hasattr(act, "fcurves"):
        try:
            fcs.extend(act.fcurves)
        except Exception:
            pass
    return fcs

def angle_deg(v1, v2):
    if v1 is None or v2 is None:
        return None
    d = max(-1.0, min(1.0, v1.dot(v2)))
    return math.degrees(math.acos(d))

frames = list(range(a.start, a.end + 1, 2))  # every 2nd frame
arm_L, arm_R, knee_L, knee_R, hipz = [], [], [], [], []
spine_twist = []
for f in frames:
    scene.frame_set(f)
    bpy.context.view_layer.update()
    al = angle_deg(bone_y("upper_arm.L"), Z)
    ar = angle_deg(bone_y("upper_arm.R"), Z)
    if al is not None: arm_L.append(al)
    if ar is not None: arm_R.append(ar)
    th_l, sh_l = bone_y("thigh.L"), bone_y("shin.L")
    th_r, sh_r = bone_y("thigh.R"), bone_y("shin.R")
    kl = angle_deg(th_l, sh_l); kr = angle_deg(th_r, sh_r)
    if kl is not None: knee_L.append(kl)
    if kr is not None: knee_R.append(kr)
    hips = pb.get("Root")
    if hips is not None:
        hipz.append(hips.location.z)
    sp = pb.get("spine.001")
    if sp is not None:
        spine_twist.append(math.degrees(sp.rotation_euler[1]))

def stats(vals):
    if not vals: return {"n": 0}
    s = sorted(vals)
    return {"n": len(s), "min": round(s[0], 1), "median": round(s[len(s)//2], 1),
            "max": round(s[-1], 1),
            "pct_gt60": round(100.0*sum(1 for v in vals if v > 60)/len(vals), 1)}

# fcurve health on the action
dead, flips = [], []
all_fcs = action_fcurves(act)
for fc in all_fcs:
    pts = [(kp.co[0], kp.co[1]) for kp in fc.keyframe_points]
    if not pts: continue
    vals = [v for _, v in pts]
    if max(vals) - min(vals) < 1e-6:
        dead.append(fc.data_path)
    for (f0, v0), (f1, v1) in zip(pts, pts[1:]):
        if abs(v1 - v0) > math.radians(170) and (f1 - f0) <= 2:
            flips.append((fc.data_path, round(f0), round(math.degrees(v1-v0), 1)))
            break

out = {
  "action": a.action, "frames_sampled": f"{a.start}..{a.end} step 2 ({len(frames)} samples)",
  "arm_angle_L_deg": stats(arm_L), "arm_angle_R_deg": stats(arm_R),
  "knee_bend_L_deg": stats(knee_L), "knee_bend_R_deg": stats(knee_R),
  "hip_loc_z_range": round(max(hipz)-min(hipz), 4) if hipz else None,
  "spine_twist_Y_deg": stats(spine_twist),
  "dead_fcurves": len(dead), "dead_fcurve_paths": dead[:10],
  "euler_flips": flips[:10],
  "face_channels_keyed": sum(1 for fc in all_fcs if "key_blocks" in fc.data_path),
}
print("PROBE471 " + json.dumps(out))
