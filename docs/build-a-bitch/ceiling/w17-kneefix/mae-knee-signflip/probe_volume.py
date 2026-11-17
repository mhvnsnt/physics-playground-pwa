"""Probe the BUILT Mae tools.blend (new v2 vs old W17) for the volume-gate question.

Measures, per blend:
  (a) anatomy gate on the SHIPPED blend (foot behind knee at full bend?),
  (b) apex-plane polygon + ray star + windowed area at full bend with the
      JCM shape-key drivers MUTED (raw bend) vs LIVE (JCM only, fans are
      dead by the layered-all rule on both builds),
  (c) fan vertex-group weights (verts actually carried by the fans) and
      fan bone rotations at full bend (are the drivers live?).

Usage:
  blender -b --factory-startup -noaudio --python probe_volume.py --
      <blend> <fans.json> <knee_sign> <full_bend_deg> <out.json>
"""
import json
import math
import sys

import bpy

argv = sys.argv[sys.argv.index("--") + 1:]
BLEND, FANS_JSON, SIGN, FULL_BEND, OUT = (
    argv[0], argv[1], int(argv[2]), float(argv[3]), argv[4])
POSE_BONE = argv[5] if len(argv) > 5 else None  # joint child that actually bends the leg

TOOLKIT = "/home/hatch/workspace/_owner-fixes-20261117/stream-b/corrective_toolkit"
sys.path.insert(0, "/home/hatch/workspace/_owner-fixes-20261117/stream-b")
from corrective_toolkit import anatomy as anat  # noqa: E402
from corrective_toolkit import corrective_keys as ck  # noqa: E402
from corrective_toolkit import joints_fans as jf  # noqa: E402

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.open_mainfile(filepath=BLEND)
mesh = bpy.data.objects.get("MaeOkyra_BaseModel")
arm = bpy.data.objects.get("rig")
fans = json.load(open(FANS_JSON))
entry = next(e for e in fans["entries"] if e["joint"] == "knee")
# The volume entry needs the keys measure_joint_volume reads.
vol_entry = {
    "centre_mm": entry["centre_mm"],
    "limb_dir": entry["limb_dir"],
    "hinge_axis": entry["hinge_axis"],
    "bend_axis": entry["bend_axis"],
    # Pose the JOINT child (leg_stretch.l) when given: that is the bone
    # the shoot poses, the bone the JCM drivers read, and the bone the
    # anatomy gate poses.  The fans.json child_bone is the WEIGHT child
    # (c_leg_stretch.l) — posing it never fires the JCM keys, so the
    # driver-run volume test measured a configuration that never ships.
    "child_bone": POSE_BONE or entry["child_bone"],
    "slice_offset_mm": entry.get("slice_offset_mm", 0.0),
}
fwd = None
for _ in range(1):
    # mesh-space forward from the feet (same measurement as the build)
    fwd, rep = anat.measure_forward_from_foot(mesh, arm, "c_leg_twist.l")
    print("PROBE forward_mesh=%s" % [round(v, 4) for v in fwd])

out = {"blend": BLEND, "knee_sign": SIGN, "full_bend_deg": FULL_BEND,
       "pose_bone": vol_entry["child_bone"],
       "forward_mesh": [round(v, 4) for v in fwd]}

# (a) anatomy gate on the shipped blend
try:
    axis, sign, rep = anat.detect_bend_sign(
        mesh, arm, "leg_stretch.l", "c_leg_twist.l", "knee", FULL_BEND, fwd)
    gate = rep["gate"]
    out["gate_detected"] = {"axis": axis, "sign": sign,
                            "disp_along_forward_m":
                                gate["disp_along_forward_m"],
                            "end_vs_centre_along_forward_m":
                                gate["end_vs_centre_along_forward_m"],
                            "passed": gate["passed"]}
except ValueError as exc:
    out["gate_detected"] = {"passed": False, "error": str(exc)}
print("PROBE gate=%s" % out["gate_detected"])

# (c) fan weights + fan bone rotations at full bend
fan_names = [b["name"] for b in entry["fan_bones"]]
fan_w = {}
for name in fan_names:
    vg = mesh.vertex_groups.get(name)
    if vg is None:
        fan_w[name] = None
        continue
    n = 0
    total = 0.0
    for v in mesh.data.vertices:
        try:
            w = vg.weight(v.index)
        except RuntimeError:
            continue
        if w > 0.0:
            n += 1
            total += w
    fan_w[name] = {"verts": n, "total_weight": round(total, 4)}
out["fan_weights"] = fan_w
print("PROBE fan_weights=%s" % fan_w)

# pose the knee at full bend (its own sign) and read fan rotations
jf.zero_all_pose(arm)
token = jf.pose_child(arm, vol_entry["child_bone"], entry["bend_axis"],
                      SIGN * FULL_BEND)
try:
    rots = {}
    for b in entry["fan_bones"]:
        pb = arm.pose.bones.get(b["name"])
        rots[b["name"]] = round(math.degrees(pb.rotation_euler[0]), 2) \
            if pb is not None else None
    out["fan_rotations_at_full_bend_deg"] = rots
    print("PROBE fan_rotations=%s" % rots)
finally:
    jf.restore_pose_token(arm, token)

# (b) volume at full bend: JCM muted (raw) vs JCM live
def vol(angle, fans_on=True):
    return jf.measure_joint_volume(mesh, arm, vol_entry, angle,
                                   fans_on=fans_on, plane="apex")


for label, mute in (("jcm_muted_raw", True), ("jcm_live", False)):
    states = ck._mute_shape_key_drivers(mesh, mute)
    try:
        rest = jf.measure_joint_volume(mesh, arm, vol_entry, 0.0,
                                       plane="apex")
        bent = vol(SIGN * FULL_BEND)
        out[label] = {
            "rest_poly_mm2": round(rest["polygon"]["area_mm2"], 1),
            "rest_ray_mm2": round(rest["ray_star"]["area_mm2"], 1),
            "bent_poly_mm2": round(bent["polygon"]["area_mm2"], 1),
            "bent_ray_mm2": round(bent["ray_star"]["area_mm2"], 1),
            "bent_ray_winsorised_mm2":
                round(bent["ray_star"]["area_winsorised_mm2"], 1),
            "bent_poly_pct_of_rest":
                round(100.0 * bent["polygon"]["area_mm2"]
                      / rest["polygon"]["area_mm2"], 2),
            "bent_ray_pct_of_rest":
                round(100.0 * bent["ray_star"]["area_mm2"]
                      / rest["ray_star"]["area_mm2"], 2),
            "bent_poly_closed": bent["polygon"].get("closed"),
        }
    finally:
        ck._restore_driver_mute(states)
    print("PROBE %s=%s" % (label, out[label]))

json.dump(out, open(OUT, "w"), indent=1)
print("PROBE DONE -> %s" % OUT)
