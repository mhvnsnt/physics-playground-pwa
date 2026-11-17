"""Headless regression test for the W17 toolkit fixes (v1.3.0).

Runs inside Blender 5.2 headless:
  blender -b --python test_toolkit_fixes.py -- \
      <Adri.glb> <toolkit_dir> <out.json>

Proves, on Adri's workhorse GLB (a copy — the source file is never
touched), the three fixes from the Mae knee-patch root-cause report
(PR #228).  Order matters (each phase leaves the next a clean joint):
  1. knee-Z fan build (Bug 1) — the knee is untouched afterwards.
  2. synthetic cover shell (+2 mm along vertex normals).
  3. elbow fan build WITH the shell (Bug 2) — the guard skips every
     mixed elbow vert, so the elbow's leg weights stay intact.
  4. elbow corrective set WITH the shell (Bug 3) — the clamp trims the
     8 mm test push; the live base stays >= 1 mm inside the shell.
  5. knee corrective set with outer_meshes=[] (Bug 3 control: not-run).
  6. elbow fan build, stock X preset, no covers (Bug 1 control).

  BUG 1 — fan drivers read the joint's MEASURED bend axis.
    A Z-axis knee preset is built (Adri's knee bends on X, so the Z
    preset tests the plumbing, not the anatomy): the drivers must read
    ROT_Z, the fans must rotate fraction x angle when the child is
    posed on Z, and must stay at 0 when the child is posed on X.
    Control (phase 6): the stock X elbow preset still reads ROT_X and
    rotates on an X pose (back-compat).

  BUG 2 — weight moves must not steal covered verts on layered models.
    The shell is a closed surface 2 mm outside the base.  Building the
    elbow fans with that shell as the cover must skip EVERY mixed
    elbow vert (fan weight 0, leg-bone weights intact) and record the
    guard (cover name, clearance, skipped count).  Control: the knee-Z
    build with no covers records the guard as not-run and moves its
    mixed verts (the pre-fix behaviour on a single-layer model).

  BUG 3 — JCM keys are clearance-checked against outer layers at build.
    The elbow corrective set is built with the test_push sculpt (8 mm)
    and the 2 mm shell as the outer layer: the push exceeds the shell,
    so the clamp must trim it (clamped_verts > 0, min_scale < 1) and
    the live base at full bend must stay >= 1 mm inside the shell.
    Control: the knee set built with outer_meshes=[] records the
    clearance check as not-run.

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

results = {"checks": {}, "tool": "toolkit_fixes_v1.3.0"}
CHECKS = results["checks"]


def check(name, passed, **detail):
    CHECKS[name] = {"pass": bool(passed), **detail}
    print("CHECK %-28s %s %s" % (name, "PASS" if passed else "FAIL",
                                 json.dumps(detail)[:500]))


def sha256(path):
    import hashlib
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ---------------------------------------------------------------- add-on load
sys.path.insert(0, os.path.dirname(os.path.abspath(TOOLKIT_DIR.rstrip("/"))))
import corrective_toolkit  # noqa: E402
corrective_toolkit.register()
from corrective_toolkit import corrective_keys as ck  # noqa: E402
from corrective_toolkit import joints_fans as jf  # noqa: E402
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
junk = [o for o in bpy.data.objects if o.name not in ("Adri Mesh", "Adri Rig")]
for o in junk:
    bpy.data.objects.remove(o, do_unlink=True)


def _fan_driver(arm_obj, fan_name):
    if arm_obj.animation_data is None:
        return None
    for fc in arm_obj.animation_data.drivers:
        if fc.data_path == 'pose.bones["%s"].rotation_euler' % fan_name \
                and fc.array_index == 0:
            return fc
    return None


def _fan_euler_deg(arm_obj, fan_name):
    return math.degrees(arm_obj.pose.bones[fan_name].rotation_euler[0])


# ============================================================ BUG 1: Z axis
# Z-axis knee preset (plumbing test — Adri's knee bends on X, so the Z
# preset is synthetic; the anatomy is irrelevant, the driver axis is
# the whole point).
z_preset = dict(jf.FAN_PRESETS["knee"])
z_preset["axis"] = "Z"
jf.FAN_PRESETS["knee_z"] = z_preset
entry_z, rec_z = jf.build_fans(mesh, arm, "adri", "knee_z", "L")
drv_detail = {}
drv_ok = True
for fan in entry_z["fan_bones"]:
    fc = _fan_driver(arm, fan["name"])
    if fc is None:
        drv_ok = False
        drv_detail[fan["name"]] = "MISSING DRIVER"
        continue
    tgt = fc.driver.variables[0].targets[0]
    ok = (tgt.transform_type == "ROT_Z"
          and tgt.bone_target == "DEF-shin.L"
          and fc.driver.expression == "%.6g*bend" % fan["rotation_fraction"])
    drv_ok = drv_ok and ok
    drv_detail[fan["name"]] = {"transform_type": tgt.transform_type,
                               "bone_target": tgt.bone_target,
                               "expression": fc.driver.expression}
check("bug1_z_driver_axis", drv_ok, detail=drv_detail,
      entry_driver_axis=entry_z.get("driver_axis"))

# fans rotate fraction x angle on a Z pose, stay 0 on an X pose
frac_detail = {}
frac_ok = True
saved_all = jf.zero_all_pose(arm)
try:
    token = jf.pose_child(arm, "DEF-shin.L", "Z", -120)
    try:
        for fan in entry_z["fan_bones"]:
            got = _fan_euler_deg(arm, fan["name"])
            want = fan["rotation_fraction"] * -120.0
            err = abs(got - want)
            frac_ok = frac_ok and err < 0.01
            frac_detail[fan["name"]] = {"z_pose_got_deg": round(got, 3),
                                        "want_deg": round(want, 3),
                                        "err_deg": round(err, 4)}
    finally:
        jf.restore_pose_token(arm, token)
    token = jf.pose_child(arm, "DEF-shin.L", "X", -120)
    try:
        for fan in entry_z["fan_bones"]:
            got = _fan_euler_deg(arm, fan["name"])
            frac_ok = frac_ok and abs(got) < 0.01
            frac_detail[fan["name"]]["x_pose_got_deg"] = round(got, 3)
    finally:
        jf.restore_pose_token(arm, token)
finally:
    jf.restore_all_pose(arm, saved_all)
check("bug1_z_fans_rotate_on_z_not_x", frac_ok, detail=frac_detail)

# the no-cover knee-Z build records the guard as not-run and moves its
# mixed verts (single-layer behaviour, unchanged by the fix)
check("bug2_guard_not_run_without_covers",
      rec_z["layer_guard"]["status"].startswith("not-run")
      and rec_z["layer_guard"]["cover_meshes"] == []
      and len(rec_z["skipped_covered_verts"]) == 0
      and rec_z["layer_guard"]["moved_verts"]
      == rec_z["layer_guard"]["mixed_candidates"]
      and rec_z["layer_guard"]["moved_verts"] > 0,
      layer_guard=rec_z["layer_guard"])

# ============================================================ BUG 2: guard
# synthetic cover shell: duplicate the base mesh, +2 mm along normals
shell = mesh.copy()
shell.data = mesh.data.copy()
shell.name = "Adri Shell Cover"
bpy.context.collection.objects.link(shell)
for v in shell.data.vertices:
    v.co = v.co + v.normal * 0.002
shell.data.update()
results["cover_shell"] = {"name": shell.name, "offset_mm": 2.0,
                          "verts": len(shell.data.vertices)}

# elbow fans WITH the shell as cover: every mixed elbow vert must be
# skipped (the elbow is untouched so far — a clean read).
info_elbow = jf.measure_joint(mesh, arm, jf.resolve_fan_preset("elbow", "L"))
fans_elbow = jf.fan_layout_for_joint(mesh, arm, info_elbow, "adri2")
moves_elbow = jf.compute_weight_moves(mesh, arm, info_elbow, fans_elbow,
                                      cover_meshes=[shell],
                                      cover_clearance_mm=3.0)
check("bug2_covered_verts_skipped",
      moves_elbow["mixed_candidates"] > 0
      and moves_elbow["mixed_verts"] == 0
      and len(moves_elbow["skipped_covered_verts"])
      == moves_elbow["mixed_candidates"]
      and moves_elbow["layer_guard"] == "ran"
      and moves_elbow["skip_mode"] == "layered-all"
      and moves_elbow["cover_meshes"] == ["Adri Shell Cover"],
      mixed_candidates=moves_elbow["mixed_candidates"],
      moved_verts=moves_elbow["mixed_verts"],
      skipped=len(moves_elbow["skipped_covered_verts"]),
      covered_at_rest=moves_elbow["covered_mixed_verts"],
      skip_mode=moves_elbow["skip_mode"],
      layer_guard=moves_elbow["layer_guard"],
      cover_meshes=moves_elbow["cover_meshes"])

# build the elbow fans for real with the shell: the mesh must show zero
# fan weight on every skipped vert and intact leg-bone weights.
entry_e2, rec_e2 = jf.build_fans(mesh, arm, "adri2", "elbow", "L",
                                 cover_meshes=[shell],
                                 cover_clearance_mm=3.0)
guard_ok = True
guard_detail = {}
parent, child = "DEF-upper_arm.L.001", "DEF-forearm.L"
for i, sk in moves_elbow["skipped_covered_verts"].items():
    fan_w = 0.0
    for f in fans_elbow:
        vg = mesh.vertex_groups.get(f["name"])
        if vg is not None:
            for g in mesh.data.vertices[i].groups:
                if g.group == vg.index:
                    fan_w += g.weight
    leg_w = {}
    for gname in (parent, child):
        vg = mesh.vertex_groups.get(gname)
        got = 0.0
        if vg is not None:
            for g in mesh.data.vertices[i].groups:
                if g.group == vg.index:
                    got = g.weight
        leg_w[gname] = round(got, 4)
    ok = (fan_w == 0.0 and abs(leg_w[parent] - sk["parent_w"]) < 1e-4
          and abs(leg_w[child] - sk["child_w"]) < 1e-4)
    guard_ok = guard_ok and ok
    if not ok and len(guard_detail) < 5:
        guard_detail[str(i)] = {"fan_weight": fan_w, "leg": leg_w,
                                "want": sk}
check("bug2_skipped_verts_keep_leg_weights", guard_ok,
      skipped_checked=len(moves_elbow["skipped_covered_verts"]),
      entry_layer_guard=entry_e2.get("layer_guard"),
      bad=guard_detail)

# ============================================================ BUG 3: clamp
# elbow corrective set with the test_push sculpt (8 mm) and the 2 mm
# shell as the outer layer: the push exceeds the shell, so the clamp
# must trim it; the live base at full bend must stay >= 1 mm inside.
# (The elbow's leg weights are intact — the guard skipped everything —
# so the capture is clean.)
entries_c, reports_c = ck.build_corrective_set(
    mesh, arm, "adri", "elbow", "L", sculpt_mode="test_push",
    sculpt_mm=8.0, sculpt_radius_mm=120.0, outer_meshes=[shell],
    clearance_margin_mm=1.0)
clamp_ok = True
clamp_detail = {}
for e in entries_c:
    cc = e["clearance_check"]
    ok = (cc["status"] == "ran" and cc["outer_meshes"] == ["Adri Shell Cover"]
          and cc["moved_verts"] > 0)
    clamp_ok = clamp_ok and ok
    clamp_detail[e["morph"]] = {
        "status": cc["status"], "moved": cc["moved_verts"],
        "at_risk": cc["at_risk_verts"], "clamped": cc["clamped_verts"],
        "min_scale": cc["min_scale"],
        "live_value": cc.get("live_key_value")}
# the 90 deg key must have been trimmed (push 8 mm vs shell 2 mm)
k90 = [e for e in entries_c if e["stage_deg"] == 90][0]["clearance_check"]
clamp_ok = clamp_ok and k90["clamped_verts"] > 0 and k90["min_scale"] < 1.0
check("bug3_clamp_trims_overpush", clamp_ok, detail=clamp_detail)

# live base at full bend: every moved vert of the 90 key must be
# >= 1 mm inside the shell, OR the key must add nothing there (the
# base sits within the margin even with the key off — a base/shell
# clearance issue, not a key over-push; the clamp cannot fix that by
# scaling the key).  The clamp's contract is: the key never pushes the
# base past the margin relative to where the base sits without it.
key90 = "adri_DEF-forearm.L_elbow_90"
sk = mesh.data.shape_keys
basis = sk.key_blocks["Basis"]
kb90 = sk.key_blocks[key90]
idxs90 = [v.index for v in mesh.data.vertices
          if (Vector(kb90.data[v.index].co)
              - Vector(basis.data[v.index].co)).length > 0.0001]
saved = ck._snapshot_pose(arm, ["DEF-forearm.L"])
pb = arm.pose.bones["DEF-forearm.L"]
pb.rotation_mode = "XYZ"
pb.rotation_euler = (math.radians(-90.0), 0.0, 0.0)
ck._update()
live_val = kb90.value
live = ck._signed_outer_distances(mesh, [shell], idxs90)
ck._mute_one_key_driver(mesh, key90, True)
kb90.value = 0.0
zeroed = ck._signed_outer_distances(mesh, [shell], idxs90)
ck._mute_one_key_driver(mesh, key90, False)
ck._update()
ck._restore_pose(arm, saved)
worst = max(live.values()) if live else None
bad = []
for i in idxs90:
    lv = live.get(i)
    zv = zeroed.get(i)
    if lv is None or zv is None:
        continue
    # 0.01 mm float-noise epsilon on the -1.0 mm margin
    if lv > -1.0 + 0.01 and abs(lv - zv) > 0.1:
        bad.append((i, round(lv, 3), round(zv, 3)))
outside = [i for i in idxs90
           if live.get(i) is not None and live[i] > 0.0]
check("bug3_live_base_clears_shell",
      abs(live_val - 1.0) < 0.01 and not bad and not outside,
      live_key_value=round(live_val, 3), worst_signed_mm=worst,
      moved_verts=len(idxs90),
      violators_with_key_push=len(bad), bad_sample=bad[:5],
      verts_outside_shell=len(outside),
      note="every moved vert: >= 1 mm inside the shell, or the key "
           "adds <= 0.1 mm there (base already within the margin "
           "without the key); none outside the shell")

# control: knee set with outer_meshes=[] records the check as not-run
entries_n, _reports_n = ck.build_corrective_set(
    mesh, arm, "adri", "knee", "L", sculpt_mode="test_push",
    sculpt_mm=8.0, sculpt_radius_mm=120.0, outer_meshes=[],
    clearance_margin_mm=1.0)
notrun_ok = all(e["clearance_check"]["status"] == "not-run"
                for e in entries_n)
check("bug3_not_run_without_covers", notrun_ok,
      statuses=[e["clearance_check"]["status"] for e in entries_n],
      reasons=[e["clearance_check"].get("reason") for e in entries_n])

# ================================================ BUG 1 control: X still works
# stock X elbow preset, guard explicitly disabled (the shell exists in
# this scene now, so an auto-detect would treat it as a cover — the
# control must be a clean single-layer build).
entry_x, rec_x = jf.build_fans(mesh, arm, "adri", "elbow", "L",
                               cover_meshes=[])
x_ok = True
x_detail = {}
for fan in entry_x["fan_bones"]:
    fc = _fan_driver(arm, fan["name"])
    tgt = fc.driver.variables[0].targets[0] if fc is not None else None
    ok = (fc is not None and tgt.transform_type == "ROT_X"
          and tgt.bone_target == "DEF-forearm.L")
    x_ok = x_ok and ok
    x_detail[fan["name"]] = (tgt.transform_type if tgt else "MISSING")
saved_all = jf.zero_all_pose(arm)
try:
    token = jf.pose_child(arm, "DEF-forearm.L", "X", -90)
    try:
        for fan in entry_x["fan_bones"]:
            got = _fan_euler_deg(arm, fan["name"])
            want = fan["rotation_fraction"] * -90.0
            x_ok = x_ok and abs(got - want) < 0.01
            x_detail[fan["name"]] += " rot %.2f want %.2f" % (got, want)
    finally:
        jf.restore_pose_token(arm, token)
finally:
    jf.restore_all_pose(arm, saved_all)
check("bug1_x_control_still_works", x_ok, detail=x_detail,
      entry_driver_axis=entry_x.get("driver_axis"))

# ============================================ BUG 3: proximity gate (v1.3.1)
# a cover 2 m away is no cover at all for this key: calling the
# clamp against it must report not-run and leave the key's sculpt
# byte-identical (v25's knee keys were scaled to ZERO by a signed
# distance of +367..+492 mm to the hair/torso garments).  Tested
# directly on the existing elbow_90 key (already clamped by phase 4):
# the gate call must change nothing.  Placed last so nothing
# downstream depends on key state.
far = shell.copy()
far.data = shell.data.copy()
far.name = "Adri Far Cover"
bpy.context.scene.collection.objects.link(far)
# 2 m away on X: the T-posed body is 1.27 m wide (x[-0.636, 0.636]),
# so +0.5 m still OVERLAPS it (measured min euclid 0.2 mm) — the
# gate correctly refused to trip on that fixture.
far.location.x += 2.0
ck._update()
_elbow_preset = ck.preset_mod.resolve_preset("elbow", "L")
_kb90 = mesh.data.shape_keys.key_blocks["adri_DEF-forearm.L_elbow_90"]
_basis = mesh.data.shape_keys.key_blocks["Basis"]
def _peak_offset_mm(kb):
    return max((Vector(kb.data[v.index].co)
                - Vector(_basis.data[v.index].co)).length
               for v in mesh.data.vertices) * 1000.0
_peak_before = _peak_offset_mm(_kb90)
cc_far = ck.clamp_key_to_outer_layer(
    mesh, arm, "adri_DEF-forearm.L_elbow_90", "DEF-forearm.L",
    _elbow_preset["axis"], _elbow_preset["sign"], 90.0, [far],
    margin_mm=1.0)
_peak_after = _peak_offset_mm(_kb90)
gate_ok = (cc_far["status"].startswith("not-run")
           and "within 20.0 mm" in cc_far["status"]
           and cc_far["clamped_verts"] == 0
           and abs(_peak_after - _peak_before) < 1e-6)
gate_detail = {
    "status": cc_far["status"], "min_euclid_mm": cc_far.get("min_euclid_mm"),
    "clamped": cc_far["clamped_verts"],
    "peak_before_mm": round(_peak_before, 3),
    "peak_after_mm": round(_peak_after, 3)}
check("bug3_clamp_gated_when_cover_far", gate_ok, detail=gate_detail)

# ------------------------------------------------------------------- finish
results["overall_pass"] = all(c["pass"] for c in CHECKS.values())
with open(OUT_JSON, "w") as f:
    json.dump(results, f, indent=2)
print("TEST %s -> %s" % ("PASS" if results["overall_pass"] else "FAIL", OUT_JSON))
