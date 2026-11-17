"""Headless regression test for the anatomy direction gate (v1.3.4).

Runs inside Blender 5.2 headless:
  blender -b --python test_anatomy.py -- \\
      <MaeOkyra-main.glb> <toolkit_dir> <out.json>

Proves, on Mae Okyra's GLB (a copy — the source file is never touched),
the fix for the 2026-11-17 owner-verified defect: Mae's knee was built
with sign Z/-1 (shin folds FORWARD, foot ~0.5 m in front of the knee at
120 deg) and her elbow with Z/+1 (forearm folds BACKWARD, behind the
back).  Both passed the old displacement-only probe because the forward
it measured against was 180 deg wrong (the nose lives on the face mesh;
the body-only search found the back of the skull).

Checks:
  1. forward_from_foot measures the true forward (~ -Y at import):
     the toe is definitionally forward.
  2. forward_from_head over body + face meshes AGREES with the feet
     (the nose is on the face mesh); the body-only search does NOT
     (it finds the back of the skull — the original failure, recorded
     here as a check so it can never regress silently).
  3. detect_bend_sign returns knee (Z, +1) and elbow (Z, -1).
  4. validate_bend_sign REJECTS the old shipped signs (knee -1,
     elbow +1) and ACCEPTS the corrected signs (knee +1, elbow -1).
  5. The old displacement-only rule, run against the WRONG forward
     (+Y), picks the wrong signs — i.e. this test would have caught
     the original defect, and the gate is what catches it now.

Writes <out.json> with per-check pass/fail.  Prints TEST PASS / TEST FAIL.
"""
import json
import math
import os
import sys

import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
GLB_PATH, TOOLKIT_DIR, OUT_JSON = argv

sys.path.insert(0, os.path.dirname(os.path.abspath(TOOLKIT_DIR)))
from corrective_toolkit import anatomy as an
from corrective_toolkit import corrective_keys as ck

results = {"checks": {}, "tool": "anatomy_v1.3.4"}
CHECKS = results["checks"]


def check(name, passed, **detail):
    CHECKS[name] = {"pass": bool(passed), **detail}
    print("CHECK %-34s %s %s" % (name, "PASS" if passed else "FAIL",
                                 json.dumps(detail)[:300]))


bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB_PATH)

mesh = max((o for o in bpy.data.objects if o.type == 'MESH'
            and 'c_leg_stretch.l' in [g.name for g in o.vertex_groups]),
           key=lambda o: len(o.data.vertices))
arm = None
for mod in mesh.modifiers:
    if mod.type == 'ARMATURE' and mod.object is not None:
        arm = mod.object
        break
if arm is None:
    arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')

# Bind pose + zeroed shape keys (the driver's preconditions).
if arm.animation_data is not None:
    arm.animation_data.action = None
for pb in arm.pose.bones:
    pb.rotation_euler = (0.0, 0.0, 0.0)
    try:
        pb.rotation_quaternion = (1.0, 0.0, 0.0, 0.0)
    except Exception:
        pass
    pb.location = (0.0, 0.0, 0.0)
sk = mesh.data.shape_keys
if sk is not None:
    for kb in sk.key_blocks:
        if kb.name != "Basis":
            kb.value = 0.0
ck._update()

face_meshes = [o for o in bpy.data.objects
               if o.type == 'MESH' and 'face' in o.name.lower()]
# (name match only: the face mesh may hang off the FaceitRig, not the
# body armature, so no modifier check here)
print("ANATOMY-TEST mesh=%s arm=%s face_meshes=%s"
      % (mesh.name, arm.name, [o.name for o in face_meshes]))

# 1. forward from feet is ~ -Y (Mae faces -Y at import).
foot_fwd, foot_rep = an.measure_forward_from_foot(mesh, arm,
                                                  "c_leg_twist.l")
ang_y = math.degrees(foot_fwd.angle(Vector((0.0, -1.0, 0.0))))
check("forward_from_foot_is_minus_Y", ang_y < 10.0,
      detail={"forward": foot_rep["forward"],
              "angle_to_minus_Y_deg": round(ang_y, 2),
              "toe_ankle_m": foot_rep["toe_ankle_horizontal_m"]})

# 2. head search over body + face meshes agrees with feet; body-only does not.
head_fwd, head_rep = an.measure_forward_from_head(mesh, arm, face_meshes)
agree = math.degrees(foot_fwd.angle(head_fwd))
check("head_with_face_mesh_agrees_with_feet", agree < 20.0,
      detail={"agreement_deg": round(agree, 2),
              "nose_mesh": head_rep["nose_mesh"],
              "nose_distance_m": head_rep["nose_distance_m"]})
body_fwd, body_rep = an.measure_forward_from_head(mesh, arm, ())
body_disagree = math.degrees(foot_fwd.angle(body_fwd))
check("body_only_head_search_is_the_old_failure", body_disagree > 90.0,
      detail={"body_only_vs_feet_deg": round(body_disagree, 2),
              "body_only_nose_mesh": body_rep["nose_mesh"],
              "note": "body mesh has no nose; its farthest midline vert "
                      "is the back of the skull (+Y). This is the exact "
                      "2026-11-17 failure mode."})
fwd, fwd_rep = an.measure_forward(mesh, arm, "c_leg_twist.l", face_meshes)
check("measure_forward_no_mismatch_with_face_mesh",
      fwd_rep["forward_mismatch"] is False
      and fwd_rep["forward_source"] == "foot",
      detail={"agreement_deg": fwd_rep.get("head_foot_agreement_deg")})

# 3. anatomy-gated detection returns the corrected signs.
k_axis, k_sign, k_rep = an.detect_bend_sign(
    mesh, arm, "leg_stretch.l", "c_leg_twist.l", "knee", 120, fwd)
check("detect_knee_sign_is_Z_plus_1",
      (k_axis, k_sign) == ("Z", 1),
      detail={"axis": k_axis, "sign": k_sign,
              "trials": k_rep["trials_disp_along_forward_m"],
              "gate": k_rep["gate"]})
e_axis, e_sign, e_rep = an.detect_bend_sign(
    mesh, arm, "forearm.l", "hand.l", "elbow", 90, fwd)
check("detect_elbow_sign_is_Z_minus_1",
      (e_axis, e_sign) == ("Z", -1),
      detail={"axis": e_axis, "sign": e_sign,
              "trials": e_rep["trials_disp_along_forward_m"],
              "gate": e_rep["gate"]})

# 4. validation rejects the old shipped signs, accepts the corrected ones.
ok_old_knee, _ = an.validate_bend_sign(
    mesh, arm, "leg_stretch.l", "c_leg_twist.l", "Z", -1, "knee", 120, fwd)
ok_new_knee, _ = an.validate_bend_sign(
    mesh, arm, "leg_stretch.l", "c_leg_twist.l", "Z", 1, "knee", 120, fwd)
check("validate_rejects_old_knee_sign", ok_old_knee is False,
      detail={"old_sign": -1, "passed": ok_old_knee})
check("validate_accepts_new_knee_sign", ok_new_knee is True,
      detail={"new_sign": 1, "passed": ok_new_knee})
ok_old_elbow, _ = an.validate_bend_sign(
    mesh, arm, "forearm.l", "hand.l", "Z", 1, "elbow", 90, fwd)
ok_new_elbow, _ = an.validate_bend_sign(
    mesh, arm, "forearm.l", "hand.l", "Z", -1, "elbow", 90, fwd)
check("validate_rejects_old_elbow_sign", ok_old_elbow is False,
      detail={"old_sign": 1, "passed": ok_old_elbow})
check("validate_accepts_new_elbow_sign", ok_new_elbow is True,
      detail={"new_sign": -1, "passed": ok_new_elbow})


# 5. The old rule, run against the WRONG forward (+Y), picks the wrong
#    signs — reproducing the original defect's selection exactly.
def _old_measure_sign(joint, end_bone, expect_forward, wrong_forward):
    base = ck.bone_mesh_head(mesh, arm, end_bone)
    saved = ck._snapshot_pose(arm, [joint])
    pb = arm.pose.bones[joint]
    pb.rotation_mode = "XYZ"
    best = (None, None, 0.0)
    try:
        for axis in ("X", "Y", "Z"):
            for s in (-1, +1):
                rot = [0.0, 0.0, 0.0]
                rot["XYZ".index(axis)] = math.radians(s * 90.0)
                pb.rotation_euler = tuple(rot)
                ck._update()
                d = (ck.bone_mesh_head(mesh, arm, end_bone)
                     - base).dot(wrong_forward)
                if ((expect_forward and d > 0.03)
                        or ((not expect_forward) and d < -0.03)) \
                        and abs(d) > abs(best[2]):
                    best = (axis, s, round(d, 4))
    finally:
        ck._restore_pose(arm, saved)
    return best


wrong_fwd = Vector((0.0, 1.0, 0.0))  # the 2026-11-17 "forward"
old_knee = _old_measure_sign("leg_stretch.l", "c_leg_twist.l", False,
                             wrong_fwd)
old_elbow = _old_measure_sign("forearm.l", "hand.l", True, wrong_fwd)
check("old_rule_with_wrong_forward_picks_wrong_signs",
      (old_knee[0], old_knee[1]) == ("Z", -1)
      and (old_elbow[0], old_elbow[1]) == ("Z", 1),
      detail={"old_knee": old_knee, "old_elbow": old_elbow,
              "note": "displacement-only selection against a flipped "
                      "forward reproduces PR #223's shipped signs."})

results["overall_pass"] = all(c["pass"] for c in CHECKS.values())
with open(OUT_JSON, "w") as f:
    json.dump(results, f, indent=2)
print("TEST %s -> %s" % ("PASS" if results["overall_pass"] else "FAIL",
                         OUT_JSON))
