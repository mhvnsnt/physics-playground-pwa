#!/usr/bin/env python3
"""Qhala lane Phase A probe — runs inside Blender when the slot is free.

Opens ~/workspace/bare-base-work/qhala/qhala_bare.blend (NEVER saves it),
prints + writes probe.json next to this script:
- IK targets / poles / spine / pelvis / head bone presence
- every face-mapping target bone from face-tongue-wiring/mappings/qhala.json
- shapekey names on qhala_head / qhala_body / qhala_eyebrows / qhala_eyelashes
- rest-pose evaluated world positions + model scale measurements
- cameras / lights / world present in the bare file
- CSV checks for all 5 pick folders (rows, detected counts, tongue column)

Usage:
  blender -b -t 2 -noaudio --python probe_qhala.py
"""
import bpy, csv, json, os, sys
from mathutils import Vector

LANE = "/home/hatch/workspace/models-do-top15/qhala-lane"
BARE = "/home/hatch/workspace/bare-base-work/qhala/qhala_bare.blend"
MAP = "/home/hatch/workspace/face-tongue-wiring/mappings/qhala.json"
VIDS = {
    "153": "/home/hatch/workspace/video-mocap/video153",
    "052": "/home/hatch/workspace/video-mocap/video052",
    "331": "/home/hatch/workspace/video-mocap/video331",
    "160": "/home/hatch/workspace/video-mocap/video160",
    "367": "/home/hatch/workspace/video-mocap/video367",
}

bpy.ops.wm.open_mainfile(filepath=BARE)
sc = bpy.context.scene
rig = bpy.data.objects.get("qhala_rig")
out = {"file": BARE, "rig": "qhala_rig"}

# --- bone presence ---
want = [
    # IK targets / poles (body)
    "bip_hand_ik_l", "bip_hand_ik_r", "bip_foot_ik_l", "bip_foot_ik_r",
    "bip_foot_heel_ik_l", "bip_foot_heel_ik_r", "bip_foot_spin_ik_l", "bip_foot_spin_ik_r",
    "bip_UpperArm_ik_target_l", "bip_UpperArm_ik_target_r",
    "MCH-bip_UpperArm_ik_target.parent_l", "MCH-bip_UpperArm_ik_target.parent_r",
    "bip_hip_ik_l", "bip_hip_ik_r", "bip_hip_ik_target_l", "bip_hip_ik_target_r",
    # spine / pelvis / head — VERIFIED control names (bone_dump2.json).
    # bip_pelvis / bip_spine / bip_spine1 / bip_neck / bip_head DO NOT
    # EXIST in this rig. Real drivers: hips, torso, chest, neck, head.
    "hips", "root", "torso", "chest", "head", "neck",
    # FK limbs (for reference only — FK does NOT drive the mesh)
    "bip_UpperArm_fk_l", "bip_UpperArm_fk_r", "bip_hand_fk_l", "bip_hand_fk_r",
    "bip_foot_fk_l", "bip_foot_fk_r",
    # fingers / toes
    "bip_thumb_0_l", "bip_index_0_l", "bip_middle_0_l", "bip_ring_0_l", "bip_pinky_0_l",
    "bip_thumb_0_r", "bip_index_0_r", "bip_middle_0_r", "bip_ring_0_r", "bip_pinky_0_r",
    "bip_toe_l", "bip_toe_r",
    # eyes / jaw / tongue control
    "eye.l", "eye.r", "eyetarget.l", "eyetarget.r", "jaw",
    "tongue00", "tongue14", "tongue.base", "tongue00-master",
]
bones = set(rig.data.bones.keys()) if rig else set()
pbones = set(rig.pose.bones.keys()) if rig else set()
out["bone_count"] = len(bones)
out["bones_present"] = {n: (n in bones) for n in want}
out["bones_missing"] = [n for n in want if n not in bones]
print("BONE_COUNT", len(bones))
print("BONES_MISSING", out["bones_missing"])

# --- constraint audit (decides the sibling mute-IK lesson) ---
# This lane keys IK TARGET locations, not FK rotations. If the FK limb
# bones carry IK constraints aimed at those targets, the constraints are
# the mechanism that moves the mesh and must stay LIVE; muting them would
# freeze the limbs in T-pose. Recorded here, verified from the real rig.
cons = {}
if rig:
    for pbone in rig.pose.bones:
        if pbone.constraints:
            cons[pbone.name] = [(c.type, getattr(c, "target", None).name
                                 if getattr(c, "target", None) else None,
                                 getattr(c, "subtarget", None))
                                for c in pbone.constraints]
out["constraints"] = cons
out["ik_constraint_targets"] = sorted(
    {t for v in cons.values() for (_, t, _) in v if t})
print("CONSTRAINTS", len(cons), "bones with constraints")
for n in ("bip_UpperArm_fk_l", "bip_UpperArm_fk_r", "hips",
          "torso", "chest", "head", "bip_hand_ik_l", "bip_foot_ik_l"):
    print("CONS", n, cons.get(n))

# --- face mapping bones ---
mapping = json.load(open(MAP))
targets = set()
for ch, spec in mapping["mapping"].items():
    targets.update(spec["targets"])
out["face_targets_total"] = len(targets)
out["face_targets_present"] = sorted(t for t in targets if t in bones)
out["face_targets_missing"] = sorted(t for t in targets if t not in bones)
print("FACE_TARGETS", len(targets), "present", len(out["face_targets_present"]),
      "missing", out["face_targets_missing"])

# --- shapekeys ---
sk = {}
for name in ("qhala_head", "qhala_body", "qhala_eyebrows", "qhala_eyelashes"):
    o = bpy.data.objects.get(name)
    if o and o.data.shape_keys:
        sk[name] = [kb.name for kb in o.data.shape_keys.key_blocks]
    else:
        sk[name] = []
out["shapekeys"] = sk
for k, v in sk.items():
    print("SHAPEKEYS", k, len(v), v)

# --- rest-pose evaluated world positions ---
sc.frame_set(1)
deps = bpy.context.evaluated_depsgraph_get()
deps.update()
er = rig.evaluated_get(deps)
rig_mw = rig.matrix_world

def wpos(bname):
    pb = er.pose.bones.get(bname)
    if not pb:
        return None
    return [round(v, 4) for v in (rig_mw @ pb.matrix).translation]

meas_names = ["hips", "torso", "chest", "head", "neck",
              "bip_hand_ik_l", "bip_hand_ik_r", "bip_foot_ik_l", "bip_foot_ik_r",
              "bip_UpperArm_ik_target_l", "bip_UpperArm_ik_target_r",
              "ORG-bip_UpperArm_l", "ORG-bip_UpperArm_r",
              "bip_hip_ik_target_l", "bip_hip_ik_target_r"]
out["rest_world"] = {n: wpos(n) for n in meas_names}
for n, v in out["rest_world"].items():
    print("REST", n, v)

# model scale: shoulder width + hip width + height from rest positions
try:
    ls = Vector(out["rest_world"]["ORG-bip_UpperArm_l"])
    rs = Vector(out["rest_world"]["ORG-bip_UpperArm_r"])
    lh = Vector(out["rest_world"]["bip_hip_ik_target_l"])
    rh = Vector(out["rest_world"]["bip_hip_ik_target_r"])
    head = Vector(out["rest_world"]["head"])
    out["rest_measurements"] = {
        "shoulder_width_m": round((ls - rs).length, 4),
        "hip_width_m": round((lh - rh).length, 4),
        "head_height_m": round(head.z, 4),
        "pelvis_height_m": round(out["rest_world"]["hips"][2], 4),
    }
except Exception as e:
    out["rest_measurements"] = {"error": repr(e)}
print("REST_MEASUREMENTS", out["rest_measurements"])

# --- cameras / lights / world in the bare file ---
out["cameras"] = [o.name for o in bpy.data.objects if o.type == 'CAMERA']
out["lights"] = [(o.name, o.data.type if o.data else None) for o in bpy.data.objects if o.type == 'LIGHT']
out["world"] = sc.world.name if sc.world else None
out["scene_camera"] = sc.camera.name if sc.camera else None
out["render_engine"] = sc.render.engine
out["fps"] = sc.render.fps
print("CAMERAS", out["cameras"], "LIGHTS", out["lights"], "WORLD", out["world"],
      "SCENE_CAM", out["scene_camera"], "ENGINE", out["render_engine"])

# --- CSV checks ---
def csv_check(folder, fname, alt=None):
    p = os.path.join(folder, fname)
    if not os.path.exists(p) and alt:
        p = os.path.join(folder, alt)
    if not os.path.exists(p):
        return {"exists": False}
    with open(p, newline="") as f:
        r = list(csv.DictReader(f))
    # body_params CSVs use pose_detected, not detected — count either.
    det = sum(1 for row in r if row.get("detected") == "1"
              or row.get("pose_detected") == "1")
    cols = list(r[0].keys()) if r else []
    return {"exists": True, "rows": len(r), "detected": det,
            "ncols": len(cols), "has_tongue": any("tongue" in c.lower() for c in cols)}

csv_out = {}
for vid, folder in VIDS.items():
    csv_out[vid] = {
        "pose": csv_check(folder, f"v{vid}_pose.csv", "vpose.csv"),
        "face_bs": csv_check(folder, f"v{vid}_face_blendshapes.csv", "vface_blendshapes.csv"),
        "face_mesh": csv_check(folder, f"v{vid}_face_mesh.csv", "vface_mesh.csv"),
        "hands": csv_check(folder, f"v{vid}_hands.csv", "vhands.csv"),
        "body_params": csv_check(folder, f"v{vid}_body_params.csv", "vbody_params.csv"),
    }
out["csv"] = csv_out
for vid, c in csv_out.items():
    print("CSV", vid, {k: (v.get("rows"), v.get("detected")) for k, v in c.items()},
          "tongue_in_bs:", c["face_bs"].get("has_tongue"))

with open(os.path.join(LANE, "probe.json"), "w") as f:
    json.dump(out, f, indent=1)
print("PROBE_DONE", os.path.join(LANE, "probe.json"))
