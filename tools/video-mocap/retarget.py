#!/usr/bin/env python3
"""2D-plane proxy retarget, labelled RETARGETED_2D_PROXY.
Reads a filtered MediaPipe pose CSV (track.py output), maps 21-job universal jobs
to the skinned armature bones of the imported phone GLB (the bones that actually
move the mesh in the GLB — Genesis for Kiriko, BG3 for Lae'zel, DEF for Adri;
DEF-only applies to .blend Rigify rigs, not to GLB skins), inserts keyframes:
  - location: hips/root bone only (x from hip_cx, z from hip_cy, scaled, relative to median)
  - rotations: spine/chest/neck/head from torso lean, limbs from segment-angle
    deviation from median in the image plane (one axis, 0.5 scale, clamped).
Outliers (hip outside 0-1) are dropped first, as in video 3.
Usage (inside Blender): blender --background --python retarget.py -- <glb> <csv> <model> <out_glb> <action_name>
Models: kiriko, laezel, adri
"""
import bpy, csv, math, sys, os, json

MAPS = {
 "kiriko": {"hips": "hip", "spine": "abdomenLower", "chest": "chestUpper", "neck": "neckLower", "head": "head",
   "shoulder_L": "lCollar", "shoulder_R": "rCollar", "upperArm_L": "lShldrBend", "upperArm_R": "rShldrBend",
   "lowerArm_L": "lForearmBend", "lowerArm_R": "rForearmBend",
   "upperLeg_L": "lThighBend", "upperLeg_R": "rThighBend", "lowerLeg_L": "lShin", "lowerLeg_R": "rShin",
   "foot_L": "lFoot", "foot_R": "rFoot"},
 "laezel": {"hips": "pelvis", "spine": "abdomenLower", "chest": "chestUpper", "neck": "neckLower", "head": "head",
   "shoulder_L": "Collar.L", "shoulder_R": "Collar.R", "upperArm_L": "ShldrBend.L", "upperArm_R": "ShldrBend.R",
   "lowerArm_L": "ForearmBend.L", "lowerArm_R": "ForearmBend.R",
   "upperLeg_L": "ThighBend.L", "upperLeg_R": "ThighBend.R", "lowerLeg_L": "Shin.L", "lowerLeg_R": "Shin.R",
   "foot_L": "Foot.L", "foot_R": "Foot.R"},
 "adri": {"hips": "hips", "spine": "DEF-spine.001", "chest": "DEF-spine.003", "neck": "neck", "head": "head",
   "shoulder_L": "DEF-shoulder.L", "shoulder_R": "DEF-shoulder.R",
   "upperArm_L": "DEF-upper_arm.L", "upperArm_R": "DEF-upper_arm.R",
   "lowerArm_L": "DEF-forearm.L", "lowerArm_R": "DEF-forearm.R",
   "upperLeg_L": "DEF-thigh.L", "upperLeg_R": "DEF-thigh.R", "lowerLeg_L": "DEF-shin.L", "lowerLeg_R": "DEF-shin.R",
   "foot_L": "DEF-foot.L", "foot_R": "DEF-foot.R"},
}

def seg_angle(p1, p2):
    # angle of segment in image plane, 0 = straight down, + = leaning right
    dx = p2[0] - p1[0]; dy = p2[1] - p1[1]
    return math.atan2(dx, dy)

def main():
    argv = sys.argv[sys.argv.index("--") + 1:]
    glb, csv_path, model, out_glb, action_name = argv
    mp = MAPS[model]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=glb)
    arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='POSE')
    rows = []
    with open(csv_path) as f:
        for r in csv.DictReader(f):
            if r.get("detected") != "1":
                continue
            try:
                hx, hy = float(r["hip_cx"]), float(r["hip_cy"])
            except Exception:
                continue
            if not (0 <= hx <= 1 and 0 <= hy <= 1):
                continue
            rows.append(r)
    if not rows:
        raise SystemExit("no filtered pose rows")
    def med(vals):
        s = sorted(vals); n = len(s)
        return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2
    def col(k):
        out = []
        for r in rows:
            try: out.append(float(r[k]))
            except Exception: pass
        return out
    med_hx, med_hy = med(col("hip_cx")), med(col("hip_cy"))
    med_shdy = med(col("sh_hip_dy"))
    med_lean = med(col("torso_lean_deg"))
    # segment angle medians
    def seg_med(a, b):
        vals = []
        for r in rows:
            try:
                vals.append(seg_angle((float(r[a + "_x"]), float(r[a + "_y"])),
                                      (float(r[b + "_x"]), float(r[b + "_y"]))))
            except Exception: pass
        return med(vals) if vals else 0.0
    meds = {
        "upperArm_L": seg_med("l_shoulder", "l_elbow"), "upperArm_R": seg_med("r_shoulder", "r_elbow"),
        "lowerArm_L": seg_med("l_elbow", "l_wrist"), "lowerArm_R": seg_med("r_elbow", "r_wrist"),
        "upperLeg_L": seg_med("l_hip", "l_knee"), "upperLeg_R": seg_med("r_hip", "r_knee"),
        "lowerLeg_L": seg_med("l_knee", "l_ankle"), "lowerLeg_R": seg_med("r_knee", "r_ankle"),
    }
    action = bpy.data.actions.new(name=action_name)
    arm.animation_data_create()
    arm.animation_data.action = action
    scene = bpy.context.scene
    scene.render.fps = 15
    n_keys = 0
    for _i, r in enumerate(rows):
        frame = _i + 1
        scene.frame_set(frame)
        pb = arm.pose.bones
        def set_rot(job, val, axis=1):
            name = mp.get(job)
            if name and name in pb:
                b = pb[name]
                b.rotation_mode = 'XYZ'
                b.rotation_euler[axis] = max(-1.2, min(1.2, val))
        def set_loc(job, x, z):
            name = mp.get(job)
            if name and name in pb:
                b = pb[name]
                b.location[0] = x; b.location[2] = z
        # hips location only
        set_loc("hips", (float(r["hip_cx"]) - med_hx) * 1.0, -(float(r["hip_cy"]) - med_hy) * 1.0)
        # spine lean from torso_lean_deg
        try: lean = math.radians(float(r["torso_lean_deg"]) - med_lean)
        except Exception: lean = 0.0
        try: bend = max(-1.0, min(1.0, (float(r["sh_hip_dy"]) - med_shdy) * 2.0))
        except Exception: bend = 0.0
        set_rot("spine", lean * 1.0, axis=1); set_rot("chest", lean * 1.0, axis=1)
        set_rot("spine", bend, axis=0); set_rot("chest", bend, axis=0)
        set_rot("neck", lean * 0.6, axis=1); set_rot("head", lean * 0.6, axis=1)
        # limbs: segment deviation * 0.5
        pairs = [("upperArm_L", "l_shoulder", "l_elbow"), ("upperArm_R", "r_shoulder", "r_elbow"),
                 ("lowerArm_L", "l_elbow", "l_wrist"), ("lowerArm_R", "r_elbow", "r_wrist"),
                 ("upperLeg_L", "l_hip", "l_knee"), ("upperLeg_R", "r_hip", "r_knee"),
                 ("lowerLeg_L", "l_knee", "l_ankle"), ("lowerLeg_R", "r_knee", "r_ankle")]
        for job, a, b in pairs:
            try:
                ang = seg_angle((float(r[a + "_x"]), float(r[a + "_y"])), (float(r[b + "_x"]), float(r[b + "_y"])))
                set_rot(job, (ang - meds[job]) * 1.0, axis=1)
            except Exception:
                pass
        for job in mp:
            name = mp[job]
            if name in pb:
                pb[name].keyframe_insert(data_path="rotation_euler", frame=frame)
                if job == "hips":
                    pb[name].keyframe_insert(data_path="location", frame=frame)
        n_keys += 1
    scene.frame_start = 1
    scene.frame_end = len(rows)
    bpy.ops.object.mode_set(mode='OBJECT')
    # export GLB with this action only
    bpy.ops.export_scene.gltf(filepath=out_glb, export_format='GLB',
        export_animations=True, export_frame_range=True, export_force_sampling=True,
        export_nla_strips=False, export_optimize_animation_size=False)
    print(json.dumps({"action": action_name, "model": model, "frames_keyed": n_keys,
                      "frame_start": scene.frame_start, "frame_end": scene.frame_end,
                      "armature": arm.name, "out": out_glb}))

main()
