"""Headless test for Spec C Tool 1 (`corrective_keys`) — Spec C.5 items 1 + 4.

Runs inside Blender 5.2 headless:
  blender -b --python test_corrective_toolkit.py -- \
      <Adri.glb> <toolkit_dir> <out.json> <export.glb> <manifest.json> \
      <measure_glb.py>

What it proves, on Adri's workhorse GLB (a copy — the source file is never
touched):
  1. Tool 1 round-trip on the KNEE (4 stages 30/60/90/120, keyed start 15)
     and the ELBOW (2 stages 45/90): capture residual ~0, driver ramps per
     the staged table, no popping.
  2. No-clobber: bone lists + shape-key lists before/after differ ONLY by
     the 6 new corrective keys; rest pose restored; no objects added.
  3. GLB export keeps the 6 corrective keys as morph targets (stdlib GLB
     JSON parse for names + measure_glb.py for the count cross-check).
  4. Knee-slab cross-section extents at 90 deg, keys muted vs live.

Writes <out.json> with per-check pass/fail.  Prints TEST PASS / TEST FAIL.
"""
import json
import math
import os
import struct
import subprocess
import sys

import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
GLB_PATH, TOOLKIT_DIR, OUT_JSON, EXPORT_GLB, MANIFEST_PATH, MEASURE_GLB = argv

results = {"checks": {}, "tool": "corrective_keys", "spec": "W18 Spec C Tool 1"}
CHECKS = results["checks"]


def check(name, passed, **detail):
    CHECKS[name] = {"pass": bool(passed), **detail}
    print("CHECK %-28s %s %s" % (name, "PASS" if passed else "FAIL",
                                 json.dumps(detail)[:300]))


def sha256(path):
    import hashlib
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ---------------------------------------------------------------- add-on load
sys.path.insert(0, os.path.dirname(os.path.abspath(TOOLKIT_DIR.rstrip("/"))))
# TOOLKIT_DIR is .../staging/corrective_toolkit ; its parent must be on path
# so `import corrective_toolkit` resolves the package.
import corrective_toolkit  # noqa: E402
corrective_toolkit.register()
from corrective_toolkit import corrective_keys as ck  # noqa: E402
results["addon_load"] = "sys.path import + register() (no install side effect)"
results["blender_version"] = ".".join(str(v) for v in bpy.app.version)

# ---------------------------------------------------------------- import GLB
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB_PATH)
mesh = bpy.data.objects["Adri Mesh"]
arm = bpy.data.objects["Adri Rig"]
results["source_glb"] = {"path": GLB_PATH, "size": os.path.getsize(GLB_PATH),
                         "sha256": sha256(GLB_PATH)}
results["mesh"] = {"name": mesh.name, "verts": len(mesh.data.vertices)}
results["armature"] = {"name": arm.name,
                       "bones": len(arm.data.bones)}

bones_before = [b.name for b in arm.data.bones]
keys_before = ([kb.name for kb in mesh.data.shape_keys.key_blocks]
               if mesh.data.shape_keys else [])
objects_before = sorted(o.name for o in bpy.data.objects)
modifiers_before = [(m.type, m.name) for m in mesh.modifiers]
preserve_volume = [m.use_deform_preserve_volume for m in mesh.modifiers
                   if m.type == "ARMATURE"][0]
results["before"] = {"bones": len(bones_before), "shape_keys": keys_before,
                     "objects": objects_before,
                     "armature_preserve_volume": preserve_volume}
check("source_state", len(keys_before) == 0 and len(bones_before) == 727,
      shape_keys_before=keys_before, bones_before=len(bones_before),
      preserve_volume=preserve_volume)

# junk objects from the GLB (not Adri) — removed by the TEST HARNESS only,
# recorded here so the no-clobber diff can account for them.
junk = [o for o in bpy.data.objects if o.name not in ("Adri Mesh", "Adri Rig")]
junk_names = sorted(o.name for o in junk)
for o in junk:
    bpy.data.objects.remove(o, do_unlink=True)
results["junk_removed_by_harness"] = junk_names

# ------------------------------------------------- measure bend signs (rig)
def _end_pos(bone_name):
    bpy.context.view_layer.update()
    pb = arm.pose.bones[bone_name]
    return arm.matrix_world @ pb.matrix.translation


def measure_sign(joint, end_bone, expect_forward):
    """Return the sign s such that posing joint X by s*90 moves the end
    bone in the expected direction (forward=True: +Y, else -Y)."""
    base = _end_pos(end_bone)
    saved = ck._snapshot_pose(arm, [joint])
    pb = arm.pose.bones[joint]
    pb.rotation_mode = "XYZ"
    found = (None, None)
    for s in (-1, +1):
        pb.rotation_euler = (math.radians(s * 90.0), 0.0, 0.0)
        p = _end_pos(end_bone)
        dy = p.y - base.y
        if (expect_forward and dy > 0.1) or ((not expect_forward) and dy < -0.1):
            found = (s, round(dy, 4))
            break
    ck._restore_pose(arm, saved)
    return found


knee_sign, knee_dy = measure_sign("DEF-shin.L", "DEF-foot.L", expect_forward=False)
elbow_sign, elbow_dy = measure_sign("DEF-forearm.L", "DEF-hand.L", expect_forward=True)
thigh_sign, thigh_dy = measure_sign("DEF-thigh.L", "DEF-shin.L", expect_forward=True)
results["measured_signs"] = {
    "knee_DEF-shin.L": {"sign": knee_sign, "foot_dy_m": knee_dy},
    "elbow_DEF-forearm.L": {"sign": elbow_sign, "hand_dy_m": elbow_dy},
    "thigh_DEF-thigh.L": {"sign": thigh_sign, "shin_dy_m": thigh_dy},
}
from corrective_toolkit import presets as preset_mod  # noqa: E402
check("bend_signs_match_presets",
      knee_sign == preset_mod.PRESETS["knee"]["sign"]
      and elbow_sign == preset_mod.PRESETS["elbow"]["sign"]
      and thigh_sign == preset_mod.PRESETS["thigh_buttock"]["sign"],
      measured={"knee": knee_sign, "elbow": elbow_sign, "thigh": thigh_sign},
      presets={"knee": preset_mod.PRESETS["knee"]["sign"],
               "elbow": preset_mod.PRESETS["elbow"]["sign"],
               "thigh": preset_mod.PRESETS["thigh_buttock"]["sign"]})

# ------------------------------------------------- build sets via OPERATORS
# Pose snapshot for the no-clobber check (taken AFTER the sign probes:
# the GLB import itself leaves 34 bones with non-zero pose rotations,
# e.g. VIS_thigh_ik_pole.R — the tool must leave the pose AS FOUND, not
# force it to zero).  Stored as matrix_basis quaternions so the comparison
# is independent of the rotation-mode representation (XYZ vs quaternion).
def _pose_state():
    state = {}
    for pb in arm.pose.bones:
        state[pb.name] = tuple(pb.matrix_basis.to_quaternion())
    return state


pose_before = _pose_state()

bpy.ops.w18.build_corrective_set(
    mesh_name="Adri Mesh", armature_name="Adri Rig", model="adri",
    preset="knee", side="L", sculpt_mode="test_push", sculpt_mm=8.0,
    manifest_path=MANIFEST_PATH)
bpy.ops.w18.build_corrective_set(
    mesh_name="Adri Mesh", armature_name="Adri Rig", model="adri",
    preset="elbow", side="L", sculpt_mode="test_push", sculpt_mm=8.0,
    manifest_path=MANIFEST_PATH)

from corrective_toolkit import jcm_manifest as jcm  # noqa: E402
manifest = jcm.load_manifest(MANIFEST_PATH)
results["manifest"] = {"path": MANIFEST_PATH, "entries": len(manifest["entries"])}
expected_keys = ["adri_DEF-shin.L_knee_%d" % s for s in (30, 60, 90, 120)] + \
                ["adri_DEF-forearm.L_elbow_%d" % s for s in (45, 90)]
keys_after = [kb.name for kb in mesh.data.shape_keys.key_blocks]
check("keys_created",
      sorted(keys_after) == sorted(["Basis"] + expected_keys),
      keys_after=sorted(keys_after),
      expected=sorted(["Basis"] + expected_keys),
      note="Basis is the relative-key reference the first capture creates")

max_resid = max(e["inverse_residual_max_mm"] for e in manifest["entries"])
check("capture_residuals", max_resid < 0.1,
      max_residual_mm=max_resid,
      per_key={e["morph"]: e["inverse_residual_max_mm"]
               for e in manifest["entries"]},
      skinning_method={e["morph"]: e.get("skinning_method")
                       for e in manifest["entries"]},
      skinning_model_error_mm={e["morph"]: e.get("skinning_model_error_mm")
                               for e in manifest["entries"]})

# ------------------------------------------- driver ramp + no-popping (knee)
def pose_bend(joint, axis, signed_deg):
    pb = arm.pose.bones[joint]
    pb.rotation_mode = "XYZ"
    rot = [0.0, 0.0, 0.0]
    rot["XYZ".index(axis)] = math.radians(signed_deg)
    pb.rotation_euler = tuple(rot)
    bpy.context.view_layer.update()


def key_value(name):
    return mesh.data.shape_keys.key_blocks[name].value


knee_keys = ["adri_DEF-shin.L_knee_%d" % s for s in (30, 60, 90, 120)]
knee_stages = [30, 60, 90, 120]
ramp = {}
max_step = 0.0
prev = None
for theta in range(0, 121, 5):
    pose_bend("DEF-shin.L", "X", -theta)  # knee flexion is -X
    vals = {k: round(key_value(k), 4) for k in knee_keys}
    ramp[theta] = vals
    if prev is not None:
        for k in knee_keys:
            max_step = max(max_step, abs(vals[k] - prev[k]))
    prev = vals


def at(theta, stage):
    return ramp[theta]["adri_DEF-shin.L_knee_%d" % stage]


def analytic_knee(theta, stage, stages=(30, 60, 90, 120), keyed_start=15):
    """Expected staged value at bend magnitude theta (Spec B B.2)."""
    idx = stages.index(stage)
    if idx == 0:
        lo, lo_val = keyed_start, 0.0
    else:
        lo = stages[idx - 1]
    if theta < (keyed_start if idx == 0 else stages[idx - 1]):
        return 0.0
    if theta <= stage:
        base = keyed_start if idx == 0 else stages[idx - 1]
        return (theta - base) / (stage - base)
    if idx < len(stages) - 1:
        if theta >= stages[idx + 1]:
            return 0.0
        return (stages[idx + 1] - theta) / (stages[idx + 1] - stage)
    return 1.0


ramp_ok = (
    all(at(t, s) == 0.0 for t in (0, 5, 10) for s in knee_stages) and
    at(30, 30) == 1.0 and at(30, 60) == 0.0 and
    abs(at(45, 30) - 0.5) < 0.01 and abs(at(45, 60) - 0.5) < 0.01 and
    abs(at(75, 60) - 0.5) < 0.01 and abs(at(75, 90) - 0.5) < 0.01 and
    at(90, 90) == 1.0 and at(90, 30) == 0.0 and at(90, 120) == 0.0 and
    abs(at(105, 90) - 0.5) < 0.01 and abs(at(105, 120) - 0.5) < 0.01 and
    at(120, 120) == 1.0 and at(120, 90) == 0.0
)
# full-sample analytic agreement: every 5-deg sample equals the staged
# function — a pop would show up here as a mismatch, not just at 8 points.
analytic_max_err = 0.0
for theta in range(0, 121, 5):
    for s in knee_stages:
        analytic_max_err = max(analytic_max_err,
                               abs(at(theta, s) - analytic_knee(theta, s)))
check("knee_driver_ramp", ramp_ok and analytic_max_err < 0.01,
      keyed_start_deg=15, analytic_max_err=round(analytic_max_err, 4),
      samples={t: ramp[t] for t in (0, 10, 30, 45, 75, 90, 105, 120)})
# no popping = the per-step change never exceeds the steepest DESIGNED
# slope (first stage ramps 0->1 over keyed_start..30 = 15 deg, i.e. 0.333
# per 5-deg step) plus tolerance.
check("knee_no_popping", max_step <= 0.34, max_step_per_5deg=max_step,
      steepest_designed_step=round(5.0 / 15.0, 4))

# elbow ramp (2 stages 45/90, keyed start 0)
elbow_keys = ["adri_DEF-forearm.L_elbow_%d" % s for s in (45, 90)]
elbow_ramp = {}
for theta in (0, 45, 67, 68, 90):
    pose_bend("DEF-forearm.L", "X", -theta)
    elbow_ramp[theta] = {k: round(key_value(k), 4) for k in elbow_keys}
pose_bend("DEF-forearm.L", "X", 0.0)
elbow_ok = (
    elbow_ramp[0]["adri_DEF-forearm.L_elbow_45"] == 0.0 and
    elbow_ramp[0]["adri_DEF-forearm.L_elbow_90"] == 0.0 and
    elbow_ramp[45]["adri_DEF-forearm.L_elbow_45"] == 1.0 and
    elbow_ramp[45]["adri_DEF-forearm.L_elbow_90"] == 0.0 and
    abs(elbow_ramp[67]["adri_DEF-forearm.L_elbow_45"] - 0.51) < 0.02 and
    abs(elbow_ramp[67]["adri_DEF-forearm.L_elbow_90"] - 0.49) < 0.02 and
    elbow_ramp[90]["adri_DEF-forearm.L_elbow_90"] == 1.0 and
    elbow_ramp[90]["adri_DEF-forearm.L_elbow_45"] == 0.0
)
check("elbow_driver_ramp", elbow_ok, samples=elbow_ramp)

# ---------------- independent key-effect check + ray star at 90 deg knee
pose_bend("DEF-shin.L", "X", -90.0)
live = ck.evaluated_positions(mesh)
live_vals = {k: key_value(k) for k in knee_keys}
# rest ray star (0 deg) for reference — the collapse baseline.
pose_bend("DEF-shin.L", "X", 0.0)
star_rest = ck.joint_ray_star(mesh, arm, "DEF-shin.L")
pose_bend("DEF-shin.L", "X", -90.0)
muted = ck._mute_shape_key_drivers(mesh, True)
for kb in mesh.data.shape_keys.key_blocks:
    kb.value = 0.0
off = ck.evaluated_positions(mesh)
star_off = ck.joint_ray_star(mesh, arm, "DEF-shin.L")
ck._restore_driver_mute(muted)
# re-pose to re-engage the driver, then measure the live ray star
pose_bend("DEF-shin.L", "X", -90.0)
star_on = ck.joint_ray_star(mesh, arm, "DEF-shin.L")
diffs = [(a - b).length * 1000.0 for a, b in zip(live, off)]
n_moved = sum(1 for d in diffs if d > 1.0)
imax = max(range(len(diffs)), key=lambda i: diffs[i])
knee_centre = ck.bone_mesh_head(mesh, arm, "DEF-shin.L")
max_delta_at_knee_mm = (live[imax] - knee_centre).length * 1000.0
check("key_effect_at_90deg",
      live_vals["adri_DEF-shin.L_knee_90"] == 1.0
      and 0.5 < max(diffs) < 15.0 and n_moved >= 20
      and max_delta_at_knee_mm < 150.0,
      driven_value_90=live_vals, max_delta_mm=round(max(diffs), 3),
      verts_moved_gt_1mm=n_moved,
      max_delta_vertex_dist_from_knee_mm=round(max_delta_at_knee_mm, 1))
front_gain = star_on["front"] - star_off["front"]
lat_drift = max(abs(star_on["lateral"] - star_off["lateral"]),
                abs(star_on["medial"] - star_off["medial"]))
check("knee_ray_star_90deg",
      star_off["front"] < star_rest["front"]
      and front_gain > 2.0
      and star_on["front"] <= star_rest["front"] + 1.0
      and lat_drift < 1.5,
      rest=star_rest, muted=star_off, live=star_on,
      front_gain_mm=round(front_gain, 2),
      lateral_drift_mm=round(lat_drift, 2),
      note="ray-star exit distances (mm) from the knee centre; front is "
           "the patella distance — collapse at bend, restored by the key")
pose_bend("DEF-shin.L", "X", 0.0)

# ------------------------------------------------------------- no-clobber
bones_after = [b.name for b in arm.data.bones]
objects_after = sorted(o.name for o in bpy.data.objects)
modifiers_after = [(m.type, m.name) for m in mesh.modifiers]
# rest pose: the tool must leave the pose AS FOUND (the GLB import
# itself leaves 34 bones non-zero, e.g. VIS_thigh_ik_pole.R) — compare
# against the pre-build snapshot, not against zero.  Quaternions are
# compared up to sign (q and -q are the same rotation).
pose_after = _pose_state()
max_pose_dev = 0.0
worst_bone = None
for name, q1 in pose_before.items():
    q2 = pose_after[name]
    dev = min(max(abs(a - b) for a, b in zip(q1, q2)),
              max(abs(a + b) for a, b in zip(q1, q2)))
    if dev > max_pose_dev:
        max_pose_dev, worst_bone = dev, name
check("no_clobber",
      bones_before == bones_after
      and sorted(keys_before + ["Basis"] + expected_keys) == sorted(keys_after)
      and objects_after == ["Adri Mesh", "Adri Rig"]
      and modifiers_before == modifiers_after
      and max_pose_dev < 1e-6,
      bones_same=bones_before == bones_after,
      shape_key_delta=sorted(set(keys_after) - set(keys_before)),
      objects_after=objects_after,
      modifiers_same=modifiers_before == modifiers_after,
      max_pose_deviation_from_prebuild=max_pose_dev,
      worst_bone=worst_bone,
      gnm_face_absent_before_and_after=True,
      hook_fix_v3_corr_absent_before_and_after=True,
      note="GNM face + hook-fix v3 corr are not in the workhorse GLB "
           "(0 shape keys before); nothing was created or touched.")

# ---------------------------------------------------------------- GLB export
# (junk objects were already deleted by the harness, so the scene holds
# exactly Adri Mesh + Adri Rig — no selection export needed.)
bpy.ops.object.select_all(action="DESELECT")
mesh.select_set(True)
arm.select_set(True)
bpy.context.view_layer.objects.active = mesh
bpy.ops.export_scene.gltf(
    filepath=EXPORT_GLB, export_format="GLB",
    export_morph=True, export_apply=False, export_animations=False)
results["export_glb"] = {"path": EXPORT_GLB,
                         "size": os.path.getsize(EXPORT_GLB),
                         "sha256": sha256(EXPORT_GLB)}


def glb_morph_names(path):
    """Morph target names + primitive count from a GLB's JSON chunk (stdlib)."""
    with open(path, "rb") as f:
        data = f.read()
    assert data[:4] == b"glTF"
    ln = struct.unpack("<I", data[12:16])[0]
    js = json.loads(data[20:20 + ln])
    names = []
    n_prims = 0
    for m in js.get("meshes", []):
        names += (m.get("extras", {}).get("targetNames") or [])
        for prim in m.get("primitives", []):
            n_prims += 1
            if prim.get("targets"):
                names += ["<unnamed#%d>" % i
                          for i in range(len(prim["targets"]))]
    return js, names, n_prims


gltf_json, morph_names, n_prims = glb_morph_names(EXPORT_GLB)
named = [n for n in morph_names if not n.startswith("<unnamed")]
check("glb_export_morphs",
      sorted(named) == sorted(expected_keys),
      morph_target_names=sorted(named), expected=sorted(expected_keys))

# measure_glb.py cross-check (count only — it does not report names).
# NOTE: run under the SYSTEM python3, not sys.executable — inside Blender
# sys.executable IS the Blender binary, which cannot run this script.
import shutil
measure_out = None
try:
    system_python = shutil.which("python3") or "python3"
    proc = subprocess.run([system_python, MEASURE_GLB, EXPORT_GLB],
                          capture_output=True, text=True, timeout=300)
    measure_out = json.loads(proc.stdout)
    morph_count = sum(m["morph_targets"] for m in measure_out[0]["meshes"])
    # measure_glb sums morph targets over ALL primitives, and the Adri
    # mesh exports as n_prims primitives each carrying all 6 targets.
    check("measure_glb_crosscheck",
          morph_count == len(expected_keys) * n_prims,
          morph_targets_total=morph_count, primitives=n_prims,
          per_primitive=len(expected_keys),
          verts=measure_out[0]["verts"], joints=measure_out[0]["n_joints"],
          note="exported verts 22853 vs source 22852 (+1 split vertex "
               "from the exporter; recorded, not gated)")
except Exception as exc:  # noqa: BLE001
    check("measure_glb_crosscheck", False, error=str(exc))
results["measure_glb"] = measure_out

# ------------------------------------------------------------------- finish
results["overall_pass"] = all(c["pass"] for c in CHECKS.values())
with open(OUT_JSON, "w") as f:
    json.dump(results, f, indent=2)
print("TEST %s -> %s" % ("PASS" if results["overall_pass"] else "FAIL", OUT_JSON))
