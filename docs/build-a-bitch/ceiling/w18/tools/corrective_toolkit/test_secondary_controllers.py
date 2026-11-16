"""Headless test for Spec C Tool 2 (`secondary_controllers`) — Spec C.5
items 2 + 4 + 5 (Tool 2 items only).

Runs inside Blender 5.2 headless:
  blender -b --python test_secondary_controllers.py -- \
      <Adri.glb> <toolkit_dir> <out.json> <export.glb> \
      <controllers_manifest.json> <jcm_manifest.json> <measure_glb.py>

What it proves, on Adri's workhorse GLB (fresh import per phase — the
source file is never touched):
  Phase A — Twist mode + equivalence (Spec C.5 item 2):
    1. Tool 1's knee+elbow set is built first (proves composition).
    2. Twist controllers built via the OPERATORS: 8 bones (4/joint),
       heads at the joint centre, tails collinear with the limb (2 twist
       segments per limb section: parent half/full, child half/full),
       local X roll-aligned to the hinge axis, one driver per controller,
       rotation fractions exact at full bend.
    3. Weight conservation in the mixed zone (sum preserved, untouched
       verts identical).
    4. EQUIVALENCE (Tool 3's apex-polygon metric, same run, same joints):
       baseline vs corrective-only (Tool 1) vs controllers-only (Tool 2
       Twist) vs both, at knee -120 deg and elbow -90 deg.  Gate:
       controllers-only within 10% of rest AND closer to rest than
       baseline.  Which of corrective / controllers won is RECORDED, not
       gated — no forced tie.
    5. No-clobber (Spec C.5 item 4, Tool 1 half): bone diff = exactly the
       8 controller bones; Tool 1's keys + drivers identical; pose as
       found.
    6. GLB export (Spec C.5 item 5): Twist controllers + corrective keys
       export; the twist is baked to bone rotations (animation channels
       target all 8 controller joints); 6 morph targets; measure_glb
       cross-check (735 joints, 108 morph targets).
  Phase B — Additive mode: same joint, controllers parented to the child
    bone, drivers ``(f-1)*bend``; local rotations exact; the cross-section
    area matches Twist mode (the net rotation is the same).
  Phase C — Bendy-Bones mode: controller bones carry bbone_segments=3;
    the GLB export carries the joints but no bendy-bone data — recorded
    as Blender-only in the results (never silently dropped).
  Phase D — Tool 3 composition no-clobber (Spec C.5 item 4, Tool 3 half):
    Tool 1 + Tool 3 built first; Tool 2 built on top; bone diff = exactly
    the 8 controller bones; Tool 3's 10 fan bones + drivers and Tool 1's
    keys + drivers identical; fan weights untouched; the build records
    weights_applied=False / weight_owner=joints_fans (one weight-owner
    per zone — recorded, not hidden).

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
GLB_PATH, TOOLKIT_DIR, OUT_JSON, EXPORT_GLB, CTRL_MANIFEST, JCM_MANIFEST, \
    MEASURE_GLB = argv

results = {"checks": {}, "tool": "secondary_controllers",
           "spec": "W18 Spec C Tool 2"}
CHECKS = results["checks"]


def check(name, passed, **detail):
    CHECKS[name] = {"pass": bool(passed), **detail}
    print("CHECK %-28s %s %s" % (name, "PASS" if passed else "FAIL",
                                 json.dumps(detail)[:400]))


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
from corrective_toolkit import joints_fans as jf  # noqa: E402
from corrective_toolkit import controller_layout as ctrl_man  # noqa: E402
from corrective_toolkit import fan_layout as fan_man  # noqa: E402
from corrective_toolkit import secondary_controllers as sc  # noqa: E402
results["addon_load"] = "sys.path import + register() (no install side effect)"
results["blender_version"] = ".".join(str(v) for v in bpy.app.version)


def fresh_import():
    """Delete everything and import Adri's workhorse GLB fresh."""
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for coll in (bpy.data.meshes, bpy.data.armatures, bpy.data.actions,
                 bpy.data.cameras, bpy.data.lights):
        for block in list(coll):
            if block.users == 0:
                coll.remove(block)
    bpy.ops.import_scene.gltf(filepath=GLB_PATH)
    mesh = bpy.data.objects["Adri Mesh"]
    arm = bpy.data.objects["Adri Rig"]
    for o in [o for o in bpy.data.objects
              if o.name not in ("Adri Mesh", "Adri Rig")]:
        bpy.data.objects.remove(o, do_unlink=True)
    return mesh, arm


def _pose_state(arm):
    return {pb.name: tuple(pb.matrix_basis.to_quaternion())
            for pb in arm.pose.bones}


def _sk_drivers(mesh):
    sk = mesh.data.shape_keys
    if sk is None or sk.animation_data is None:
        return []
    return sorted((fc.data_path, fc.driver.expression)
                  for fc in sk.animation_data.drivers)


def _arm_drivers(arm):
    if arm.animation_data is None:
        return []
    return sorted((fc.data_path, fc.array_index, fc.driver.expression)
                  for fc in arm.animation_data.drivers)


def _snapshot_weights(mesh, group_names):
    snap = {g: {} for g in group_names}
    for v in mesh.data.vertices:
        for g in v.groups:
            name = mesh.vertex_groups[g.group].name
            if name in snap and g.weight > 0.0:
                snap[name][v.index] = g.weight
    return snap


def _set_sk_drivers_muted(mesh, mute):
    sk = mesh.data.shape_keys
    states = []
    if sk is not None and sk.animation_data is not None:
        for fc in sk.animation_data.drivers:
            states.append((fc, fc.mute))
            fc.mute = mute
    bpy.context.view_layer.update()
    return states


def _restore_sk_mute(states):
    for fc, was in states:
        fc.mute = was
    bpy.context.view_layer.update()


def _pct(area, rest):
    return round(100.0 * area / rest, 2) if area and rest else None


JOINTS = ("knee", "elbow")
PRESETS = {j: jf.resolve_fan_preset(j, "L") for j in JOINTS}
EXPECTED_KEYS = ["adri_DEF-shin.L_knee_%d" % s for s in (30, 60, 90, 120)] + \
                ["adri_DEF-forearm.L_elbow_%d" % s for s in (45, 90)]


def build_tool1(mesh, arm, jcm_manifest):
    """Build Tool 1's knee+elbow set (proves composition)."""
    if os.path.exists(jcm_manifest):
        os.remove(jcm_manifest)
    bpy.ops.w18.build_corrective_set(
        mesh_name=mesh.name, armature_name=arm.name, model="adri",
        preset="knee", side="L", sculpt_mode="test_push", sculpt_mm=8.0,
        manifest_path=jcm_manifest)
    bpy.ops.w18.build_corrective_set(
        mesh_name=mesh.name, armature_name=arm.name, model="adri",
        preset="elbow", side="L", sculpt_mode="test_push", sculpt_mm=8.0,
        manifest_path=jcm_manifest)
    keys = [kb.name for kb in mesh.data.shape_keys.key_blocks]
    return keys


# ================================================================ PHASE A
print("=== PHASE A: Twist mode + equivalence ===", flush=True)
mesh, arm = fresh_import()
results["source_glb"] = {"path": GLB_PATH, "size": os.path.getsize(GLB_PATH),
                         "sha256": sha256(GLB_PATH)}
bones_before = [b.name for b in arm.data.bones]
keys_before = ([kb.name for kb in mesh.data.shape_keys.key_blocks]
               if mesh.data.shape_keys else [])
check("source_state", len(keys_before) == 0 and len(bones_before) == 727,
      shape_keys_before=keys_before, bones_before=len(bones_before))

keys_tool1 = build_tool1(mesh, arm, JCM_MANIFEST)
check("tool1_set_built",
      sorted(keys_tool1) == sorted(["Basis"] + EXPECTED_KEYS),
      keys_after=sorted(keys_tool1))

# pre-compute layouts + moves (pure measurement — no mesh edits — so the
# operator build below can be verified against an independent
# computation of the same layout).
precomputed = {}
for j in JOINTS:
    info = jf.measure_joint(mesh, arm, PRESETS[j])
    ctrls = sc.controller_layout_for_joint(mesh, arm, info, "adri")
    moves = sc.compute_weight_moves(mesh, arm, info, ctrls)
    precomputed[j] = {"info": info, "ctrls": ctrls,
                      "moves": moves["moves"]}
    print("PRECOMPUTE %s centre=%s mixed=%d ctrls=%d"
          % (j, info["centre_mm"], moves["mixed_verts"], len(ctrls)),
          flush=True)

INVOLVED_GROUPS = sorted({PRESETS[j]["parent"] for j in JOINTS}
                         | {PRESETS[j]["child"] for j in JOINTS})
weights_before = _snapshot_weights(mesh, INVOLVED_GROUPS)
bones_tool2_before = [b.name for b in arm.data.bones]
keys_tool2_before = list(keys_tool1)
sk_drivers_before = _sk_drivers(mesh)
arm_drivers_before = _arm_drivers(arm)
pose_tool2_before = _pose_state(arm)
objects_before = sorted(o.name for o in bpy.data.objects)
modifiers_before = [(m.type, m.name) for m in mesh.modifiers]

if os.path.exists(CTRL_MANIFEST):
    os.remove(CTRL_MANIFEST)
for j in JOINTS:
    bpy.ops.w18.build_controllers(
        mesh_name="Adri Mesh", armature_name="Adri Rig", model="adri",
        preset=j, side="L", mode="twist", manifest_path=CTRL_MANIFEST)
manifest = ctrl_man.load_manifest(CTRL_MANIFEST)
results["manifest"] = {"path": CTRL_MANIFEST,
                       "entries": len(manifest["entries"])}
expected_ctrls = {}
for j in JOINTS:
    for ctrl in precomputed[j]["ctrls"]:
        expected_ctrls[ctrl["name"]] = (j, ctrl)
check("controllers_built",
      sorted(e["joint"] for e in manifest["entries"]) == sorted(JOINTS)
      and len(expected_ctrls) == 8
      and all(e["mode"] == "twist" for e in manifest["entries"])
      and all(e["weights_applied"] for e in manifest["entries"]),
      joints=[e["joint"] for e in manifest["entries"]],
      controllers_total=len(expected_ctrls),
      modes=[e["mode"] for e in manifest["entries"]])

# ---- controller bones: parent, deform, collection, roll, head, tails ---
ctrl_detail = {}
ctrl_ok = True
for name, (j, ctrl) in expected_ctrls.items():
    b = arm.data.bones.get(name)
    if b is None:
        ctrl_ok = False
        ctrl_detail[name] = "MISSING"
        continue
    preset = PRESETS[j]
    child = arm.data.bones[preset["child"]]
    parent_b = arm.data.bones[preset["parent"]]
    hinge = (child.matrix_local.to_3x3()
             @ Vector((1.0, 0.0, 0.0))).normalized()
    x_axis = (b.matrix_local.to_3x3()
              @ Vector((1.0, 0.0, 0.0))).normalized()
    dot = x_axis.dot(hinge)
    head_err_mm = (Vector(b.head_local)
                   - Vector(child.head_local)).length * 1000.0
    # tail: direction along the limb (parent_dir for parent section,
    # limb dir for child section) and length = half/full section length.
    tail_dir = (Vector(b.tail_local) - Vector(b.head_local)).normalized()
    info = precomputed[j]["info"]
    want_dir = info["parent_dir_m"] if ctrl["section"] == "parent" \
        else info["limb_m"]
    tail_dir_m = (jf._arm_to_mesh_dir(mesh, arm) @ tail_dir).normalized()
    dir_dot = tail_dir_m.dot(Vector(want_dir).normalized())
    tail_len_mm = (Vector(b.tail_local)
                   - Vector(b.head_local)).length * 1000.0
    ok = (b.parent is not None and b.parent.name == preset["parent"]
          and b.use_deform
          and dot > 0.9999
          and head_err_mm < 0.01
          and dir_dot > 0.9999
          and abs(tail_len_mm - ctrl["tail_length_mm"]) < 1.0)
    ctrl_ok = ctrl_ok and ok
    ctrl_detail[name] = {
        "parent_ok": b.parent.name if b.parent else None,
        "use_deform": b.use_deform,
        "x_dot_hinge": round(dot, 6),
        "head_err_mm": round(head_err_mm, 4),
        "tail_dir_dot": round(dir_dot, 6),
        "tail_length_mm": round(tail_len_mm, 2),
        "want_tail_length_mm": ctrl["tail_length_mm"],
        "section": ctrl["section"],
    }
ctrl_in_collection = [b.name for b in arm.data.bones
                      if "TWIST" in [c.name for c in b.collections]]
check("controllers_layout", ctrl_ok,
      controllers_in_TWIST_collection=len(ctrl_in_collection),
      collections_after=[c.name for c in arm.data.collections],
      detail=ctrl_detail)

# ---- controller drivers: expression + variable -------------------------
drv_detail = {}
drv_ok = True
arm_driver_map = {}
if arm.animation_data is not None:
    for fc in arm.animation_data.drivers:
        arm_driver_map[(fc.data_path, fc.array_index)] = fc
for name, (j, ctrl) in expected_ctrls.items():
    key = ('pose.bones["%s"].rotation_euler' % name, 0)
    fc = arm_driver_map.get(key)
    if fc is None:
        drv_ok = False
        drv_detail[name] = "MISSING DRIVER"
        continue
    var = fc.driver.variables[0]
    tgt = var.targets[0]
    ok = (fc.driver.expression == "%.6g*bend" % ctrl["rotation_fraction"]
          and var.type == "TRANSFORMS"
          and tgt.id == arm
          and tgt.bone_target == PRESETS[j]["child"]
          and tgt.transform_type == "ROT_X"
          and tgt.transform_space == "LOCAL_SPACE")
    drv_ok = drv_ok and ok
    drv_detail[name] = {"expression": fc.driver.expression,
                        "var_type": var.type,
                        "bone_target": tgt.bone_target,
                        "transform_type": tgt.transform_type}
check("controller_drivers", drv_ok, detail=drv_detail)


def _ctrl_rotation(name):
    return arm.pose.bones[name].rotation_euler[0]


frac_detail = {}
frac_ok = True
saved_all = jf.zero_all_pose(arm)
try:
    for j in JOINTS:
        preset = PRESETS[j]
        angle = preset["sign"] * preset["full_bend_deg"]
        token = jf.pose_child(arm, preset["child"], preset["axis"], angle)
        try:
            for ctrl in precomputed[j]["ctrls"]:
                got_deg = math.degrees(_ctrl_rotation(ctrl["name"]))
                want_deg = ctrl["rotation_fraction"] * angle
                err = abs(got_deg - want_deg)
                frac_ok = frac_ok and err < 0.01
                frac_detail[ctrl["name"]] = {
                    "got_deg": round(got_deg, 3),
                    "want_deg": round(want_deg, 3),
                    "err_deg": round(err, 4)}
        finally:
            jf.restore_pose_token(arm, token)
finally:
    jf.restore_all_pose(arm, saved_all)
check("controller_rotation_fractions", frac_ok,
      note="controller rotation at full bend = fraction x joint angle",
      detail=frac_detail)

# ---- weight conservation -----------------------------------------------
weight_detail = {}
weight_ok = True
for j in JOINTS:
    preset = PRESETS[j]
    parent, child = preset["parent"], preset["child"]
    moves = precomputed[j]["moves"]
    max_sum_err = 0.0
    n_checked = 0
    for i, mv in moves.items():
        ctrl_sum = 0.0
        expected = dict(mv["bones"])
        for bone_name, w in mv["bones"]:
            vg = mesh.vertex_groups.get(bone_name)
            got = 0.0
            if vg is not None:
                for g in mesh.data.vertices[i].groups:
                    if g.group == vg.index:
                        got = g.weight
            if abs(got - w) > 1e-4:
                weight_ok = False
            ctrl_sum += got
        max_sum_err = max(max_sum_err,
                          abs(ctrl_sum - (mv["parent_w"] + mv["child_w"])))
        n_checked += 1
        # Parent/child may LEGITIMATELY carry weight here: the stations
        # include the endpoints (0 = parent DEF bone, 1 = child DEF
        # bone), so a vertex bracketed to an endpoint keeps that bone's
        # weight.  The check is actual == bracket weight (0 when the
        # bone is not a bracket), not "parent/child must be gone"
        # (that was the Tool 3 fans' rule — fans never bracket the
        # endpoints — and it is wrong for controllers).
        for gname in (parent, child):
            vg = mesh.vertex_groups.get(gname)
            got = 0.0
            if vg is not None:
                for g in mesh.data.vertices[i].groups:
                    if g.group == vg.index:
                        got = g.weight
            if abs(got - expected.get(gname, 0.0)) > 1e-4:
                weight_ok = False
    moved_set = set(moves)
    n_untouched_checked = 0
    max_untouched_err = 0.0
    for gname in (parent, child):
        for vi, w_before in weights_before[gname].items():
            if vi in moved_set:
                continue
            got = 0.0
            vg = mesh.vertex_groups.get(gname)
            if vg is not None:
                for g in mesh.data.vertices[vi].groups:
                    if g.group == vg.index:
                        got = g.weight
            max_untouched_err = max(max_untouched_err, abs(got - w_before))
            n_untouched_checked += 1
    if max_sum_err > 1e-4 or max_untouched_err > 1e-6:
        weight_ok = False
    weight_detail[j] = {
        "moved_verts": n_checked,
        "max_ctrl_sum_err": round(max_sum_err, 6),
        "untouched_verts_checked": n_untouched_checked,
        "max_untouched_err": round(max_untouched_err, 6)}
check("weight_conservation", weight_ok, detail=weight_detail)

# ---- equivalence volume (Spec C.5 item 2) -------------------------------
# Same run, same joints, Tool 3's apex-polygon metric: baseline (both
# off) vs corrective-only (Tool 1) vs controllers-only (Tool 2 Twist)
# vs both.  Gate: controllers-only within 10% of rest AND closer to
# rest than baseline.  Which of corrective / controllers won is
# RECORDED, not gated — no forced tie.
build_records = {}
for e in manifest["entries"]:
    j = e["joint"]
    build_records[j] = {
        "entry": e,
        "controller_names": [c["name"] for c in e["controllers"]],
        "weight_moves": precomputed[j]["moves"],
        "weights_applied": e["weights_applied"],
        "weight_owner": e["weight_owner"],
    }
equivalence = {}
equiv_ok = True
saved_all = jf.zero_all_pose(arm)
try:
    for j in JOINTS:
        preset = PRESETS[j]
        entry = [e for e in manifest["entries"] if e["joint"] == j][0]
        rec = build_records[j]
        angle = preset["sign"] * preset["full_bend_deg"]
        rest = jf.measure_joint_volume(mesh, arm, entry, 0.0)
        rest_poly = rest["polygon"]["area_mm2"]
        conds = {}
        # baseline: controllers off + corrective drivers muted
        sc.set_controllers_active(mesh, arm, rec, False)
        sk_states = _set_sk_drivers_muted(mesh, True)
        try:
            base = jf.measure_joint_volume(
                mesh, arm, entry, angle, False,
                ref_ray_dists=rest["ray_star"]["dists_mm"])
        finally:
            _restore_sk_mute(sk_states)
        conds["baseline"] = base
        # corrective-only: controllers off, keys live
        sc.set_controllers_active(mesh, arm, rec, False)
        corr = jf.measure_joint_volume(
            mesh, arm, entry, angle, False,
            ref_ray_dists=rest["ray_star"]["dists_mm"])
        conds["corrective_only"] = corr
        # controllers-only: controllers on, keys muted
        sc.set_controllers_active(mesh, arm, rec, True)
        sk_states = _set_sk_drivers_muted(mesh, True)
        try:
            ctrl = jf.measure_joint_volume(
                mesh, arm, entry, angle, True,
                ref_ray_dists=rest["ray_star"]["dists_mm"])
        finally:
            _restore_sk_mute(sk_states)
        conds["controllers_only"] = ctrl
        # both on
        both = jf.measure_joint_volume(
            mesh, arm, entry, angle, True,
            ref_ray_dists=rest["ray_star"]["dists_mm"])
        conds["both"] = both
        sc.set_controllers_active(mesh, arm, rec, True)
        pcts = {k: _pct(v["polygon"]["area_mm2"], rest_poly)
                for k, v in conds.items()}
        winner = min(("corrective_only", "controllers_only", "both"),
                     key=lambda k: abs(pcts[k] - 100.0))
        ctrl_pct = pcts["controllers_only"]
        ok = (ctrl_pct is not None and abs(ctrl_pct - 100.0) <= 10.0
              and abs(ctrl_pct - 100.0)
              <= abs(pcts["baseline"] - 100.0))
        equiv_ok = equiv_ok and ok
        equivalence[j] = {
            "angle_deg": angle,
            "metric": "slice_polygon",
            "plane": "apex",
            "rest_mm2": rest_poly,
            "baseline_mm2": conds["baseline"]["polygon"]["area_mm2"],
            "baseline_pct": pcts["baseline"],
            "corrective_only_mm2":
                conds["corrective_only"]["polygon"]["area_mm2"],
            "corrective_only_pct": pcts["corrective_only"],
            "controllers_only_mm2":
                conds["controllers_only"]["polygon"]["area_mm2"],
            "controllers_only_pct": ctrl_pct,
            "both_mm2": conds["both"]["polygon"]["area_mm2"],
            "both_pct": pcts["both"],
            "winner": winner,
            "winner_margin_pp": round(abs(pcts["corrective_only"]
                                          - ctrl_pct), 2),
            "pass": ok}
        entry["cross_section"] = {
            "plane": "apex", "metric": "slice_polygon",
            "rest_mm2": rest_poly,
            "baseline_mm2": conds["baseline"]["polygon"]["area_mm2"],
            "baseline_pct_of_rest": pcts["baseline"],
            "corrective_only_mm2":
                conds["corrective_only"]["polygon"]["area_mm2"],
            "corrective_only_pct_of_rest": pcts["corrective_only"],
            "controllers_only_mm2":
                conds["controllers_only"]["polygon"]["area_mm2"],
            "controllers_only_pct_of_rest": ctrl_pct,
            "both_mm2": conds["both"]["polygon"]["area_mm2"],
            "both_pct_of_rest": pcts["both"],
            "winner": winner,
        }
finally:
    jf.restore_all_pose(arm, saved_all)
ctrl_man.save_manifest(manifest, CTRL_MANIFEST)
results["equivalence"] = equivalence
check("equivalence_volume", equiv_ok,
      note="controllers-only within 10% of rest and closer than baseline; "
           "winner recorded, not gated (no forced tie)",
      equivalence=equivalence)

# ---- no-clobber (Phase A: Tool 1 half) ----------------------------------
bones_after = [b.name for b in arm.data.bones]
keys_after = [kb.name for kb in mesh.data.shape_keys.key_blocks]
sk_drivers_after = _sk_drivers(mesh)
arm_drivers_after = _arm_drivers(arm)
objects_after = sorted(o.name for o in bpy.data.objects)
modifiers_after = [(m.type, m.name) for m in mesh.modifiers]
pose_after = _pose_state(arm)
max_pose_dev = 0.0
worst_bone = None
for name, q1 in pose_tool2_before.items():
    q2 = pose_after[name]
    dev = min(max(abs(a - b) for a, b in zip(q1, q2)),
              max(abs(a + b) for a, b in zip(q1, q2)))
    if dev > max_pose_dev:
        max_pose_dev, worst_bone = dev, name
bone_delta = sorted(set(bones_after) - set(bones_tool2_before))
arm_driver_delta = sorted(set(arm_drivers_after) - set(arm_drivers_before))
collections_after = [c.name for c in arm.data.collections]
check("no_clobber_tool1",
      sorted(bone_delta) == sorted(expected_ctrls)
      and keys_after == keys_tool2_before
      and sk_drivers_after == sk_drivers_before
      and len(arm_driver_delta) == 8
      and all(d[0].startswith('pose.bones["adri_twist_')
              for d in arm_driver_delta)
      and objects_after == ["Adri Mesh", "Adri Rig"]
      and modifiers_after == modifiers_before
      and max_pose_dev < 1e-6
      and collections_after == ["TWIST"],
      bone_delta=bone_delta,
      shape_keys_same=keys_after == keys_tool2_before,
      shape_key_drivers_same=sk_drivers_after == sk_drivers_before,
      armature_driver_delta_count=len(arm_driver_delta),
      objects_after=objects_after,
      modifiers_same=modifiers_after == modifiers_before,
      max_pose_deviation_from_prebuild=max_pose_dev,
      worst_bone=worst_bone,
      collections_after=collections_after,
      note="GNM face + hook-fix v3 corr are not in the workhorse GLB "
           "(0 shape keys before Tool 1); Tool 1's 6 keys + drivers "
           "survive Tool 2 untouched.")

# ---- GLB export: Twist bake + morphs (Spec C.5 item 5) -----------------
bake = sc.bake_twist_to_action(arm, [build_records["knee"],
                                     build_records["elbow"]])
results["twist_bake"] = bake
bpy.ops.object.select_all(action="DESELECT")
mesh.select_set(True)
arm.select_set(True)
bpy.context.view_layer.objects.active = mesh
bpy.ops.export_scene.gltf(
    filepath=EXPORT_GLB, export_format="GLB",
    export_morph=True, export_apply=False, export_animations=True)
results["export_glb"] = {"path": EXPORT_GLB,
                         "size": os.path.getsize(EXPORT_GLB),
                         "sha256": sha256(EXPORT_GLB)}


def glb_json(path):
    """Parse a GLB's JSON chunk (stdlib)."""
    with open(path, "rb") as f:
        data = f.read()
    assert data[:4] == b"glTF"
    ln = struct.unpack("<I", data[12:16])[0]
    return json.loads(data[20:20 + ln])


gltf_json = glb_json(EXPORT_GLB)
node_names = [n.get("name") for n in gltf_json.get("nodes", [])]
morph_names = []
n_prims = 0
for m in gltf_json.get("meshes", []):
    morph_names += (m.get("extras", {}).get("targetNames") or [])
    for prim in m.get("primitives", []):
        n_prims += 1
        if prim.get("targets"):
            morph_names += ["<unnamed#%d>" % i
                            for i in range(len(prim["targets"]))]
named_morphs = [n for n in morph_names if not n.startswith("<unnamed")]
missing_ctrls = [n for n in expected_ctrls if n not in node_names]
# animation channels targeting the controller joints (the Twist bake)
anim_ctrls = set()
for anim in gltf_json.get("animations", []):
    for ch in anim.get("channels", []):
        node_idx = ch.get("target", {}).get("node")
        if node_idx is not None and node_idx < len(node_names):
            anim_ctrls.add(node_names[node_idx])
anim_missing = [n for n in expected_ctrls if n not in anim_ctrls]
check("glb_export_twist_bake_and_morphs",
      not missing_ctrls
      and sorted(named_morphs) == sorted(EXPECTED_KEYS)
      and not anim_missing,
      controller_joints_missing=missing_ctrls,
      controller_joints_present=8 - len(missing_ctrls),
      morph_target_names=sorted(named_morphs),
      expected_morphs=sorted(EXPECTED_KEYS),
      animations=len(gltf_json.get("animations", [])),
      animated_controllers=sorted(anim_ctrls & set(expected_ctrls)),
      animated_controllers_missing=anim_missing,
      bake=bake,
      node_count=len(node_names), primitives=n_prims)

measure_out = None
try:
    system_python = __import__("shutil").which("python3") or "python3"
    proc = subprocess.run([system_python, MEASURE_GLB, EXPORT_GLB],
                          capture_output=True, text=True, timeout=300)
    measure_out = json.loads(proc.stdout)
    morph_count = sum(m["morph_targets"] for m in measure_out[0]["meshes"])
    check("measure_glb_crosscheck",
          morph_count == len(EXPECTED_KEYS) * n_prims
          and measure_out[0]["n_joints"] == 727 + 8,
          morph_targets_total=morph_count, primitives=n_prims,
          per_primitive=len(EXPECTED_KEYS),
          verts=measure_out[0]["verts"],
          joints=measure_out[0]["n_joints"],
          note="727 base joints + 8 controller joints; 6 morph targets "
               "x prims")
except Exception as exc:  # noqa: BLE001
    check("measure_glb_crosscheck", False, error=str(exc))
results["measure_glb"] = measure_out

# ================================================================ PHASE B
print("=== PHASE B: Additive mode ===", flush=True)
mesh, arm = fresh_import()
add_manifest = CTRL_MANIFEST.replace(".json", "_additive.json")
if os.path.exists(add_manifest):
    os.remove(add_manifest)
bpy.ops.w18.build_controllers(
    mesh_name="Adri Mesh", armature_name="Adri Rig", model="adri",
    preset="knee", side="L", mode="additive", manifest_path=add_manifest)
add_man = ctrl_man.load_manifest(add_manifest)
add_entry = add_man["entries"][0]
add_detail = {}
add_ok = True
saved_all = jf.zero_all_pose(arm)
try:
    token = jf.pose_child(arm, "DEF-shin.L", "X", -120)
    try:
        for ctrl in add_entry["controllers"]:
            name = ctrl["name"]
            b = arm.data.bones.get(name)
            pb = arm.pose.bones[name]
            got_local = math.degrees(pb.rotation_euler[0])
            want_local = (ctrl["rotation_fraction"] - 1.0) * -120
            ok = (b.parent is not None
                  and b.parent.name == "DEF-shin.L"
                  and abs(got_local - want_local) < 0.01)
            add_ok = add_ok and ok
            add_detail[name] = {
                "parent": b.parent.name if b.parent else None,
                "local_deg": round(got_local, 3),
                "want_local_deg": round(want_local, 3)}
    finally:
        jf.restore_pose_token(arm, token)
finally:
    jf.restore_all_pose(arm, saved_all)
# driver expressions
add_drv_ok = True
# (re-read drivers from the fresh armature)
add_map = {}
if arm.animation_data is not None:
    for fc in arm.animation_data.drivers:
        add_map[(fc.data_path, fc.array_index)] = fc
for ctrl in add_entry["controllers"]:
    key = ('pose.bones["%s"].rotation_euler' % ctrl["name"], 0)
    fc = add_map.get(key)
    want_expr = "%.6g*bend" % (ctrl["rotation_fraction"] - 1.0)
    ok = fc is not None and fc.driver.expression == want_expr
    add_drv_ok = add_drv_ok and ok
    add_detail[ctrl["name"]]["expression"] = (
        fc.driver.expression if fc else None)
    add_detail[ctrl["name"]]["want_expression"] = want_expr
# area equivalence with Twist mode (Phase A knee controllers-only)
saved_all = jf.zero_all_pose(arm)
try:
    rest = jf.measure_joint_volume(mesh, arm, add_entry, 0.0)
    bent = jf.measure_joint_volume(
        mesh, arm, add_entry, -120, True,
        ref_ray_dists=rest["ray_star"]["dists_mm"])
finally:
    jf.restore_all_pose(arm, saved_all)
add_pct = _pct(bent["polygon"]["area_mm2"], rest["polygon"]["area_mm2"])
twist_pct = equivalence["knee"]["controllers_only_pct"]
add_area_ok = (add_pct is not None
               and abs(add_pct - twist_pct) <= 2.0)
check("additive_mode",
      add_ok and add_drv_ok and add_area_ok,
      detail=add_detail,
      drivers_ok=add_drv_ok,
      additive_pct_of_rest=add_pct,
      twist_pct_of_rest=twist_pct,
      note="Additive nets the same rotation as Twist (parent adds the "
           "full bend, the driver subtracts back); the area matches "
           "Twist within 2 points.")

# ================================================================ PHASE C
print("=== PHASE C: Bendy-Bones mode (Blender-only flag) ===", flush=True)
mesh, arm = fresh_import()
bendy_manifest = CTRL_MANIFEST.replace(".json", "_bendy.json")
if os.path.exists(bendy_manifest):
    os.remove(bendy_manifest)
bpy.ops.w18.build_controllers(
    mesh_name="Adri Mesh", armature_name="Adri Rig", model="adri",
    preset="knee", side="L", mode="bendy", manifest_path=bendy_manifest)
bendy_man = ctrl_man.load_manifest(bendy_manifest)
bendy_entry = bendy_man["entries"][0]
segs_ok = all(
    arm.data.bones[c["name"]].bbone_segments == sc.BENDY_SEGMENTS
    for c in bendy_entry["controllers"])
bendy_glb = EXPORT_GLB.replace(".glb", "-bendy.glb")
bpy.ops.object.select_all(action="DESELECT")
mesh.select_set(True)
arm.select_set(True)
bpy.context.view_layer.objects.active = mesh
bpy.ops.export_scene.gltf(
    filepath=bendy_glb, export_format="GLB",
    export_morph=True, export_apply=False, export_animations=False)
bendy_json = glb_json(bendy_glb)
bendy_nodes = [n.get("name") for n in bendy_json.get("nodes", [])]
bendy_present = [c["name"] in bendy_nodes
                 for c in bendy_entry["controllers"]]
# glTF has no bendy-bone representation: the JSON must not carry any
# bbone data for the controllers — the mode is Blender-only by format.
bendy_json_text = json.dumps(bendy_json)
no_bbone_data = "bbone" not in bendy_json_text.lower()
check("bendy_mode_blender_only",
      segs_ok and all(bendy_present) and no_bbone_data,
      bbone_segments_ok=segs_ok,
      controller_joints_in_glb=sum(bendy_present),
      glb_carries_bbone_data=not no_bbone_data,
      note="Bendy-Bones mode is Blender-only: the joints export as "
           "straight bones and the bendy segments do not survive glTF — "
           "flagged in the export report, never silently dropped.")
results["bendy_export_glb"] = {"path": bendy_glb,
                               "size": os.path.getsize(bendy_glb),
                               "sha256": sha256(bendy_glb),
                               "blender_only": True}

# ================================================================ PHASE D
print("=== PHASE D: Tool 3 composition no-clobber ===", flush=True)
mesh, arm = fresh_import()
keys_tool1 = build_tool1(mesh, arm, JCM_MANIFEST)
fans_manifest = CTRL_MANIFEST.replace(".json", "_fans.json")
if os.path.exists(fans_manifest):
    os.remove(fans_manifest)
for j in JOINTS:
    bpy.ops.w18.build_fans(
        mesh_name="Adri Mesh", armature_name="Adri Rig", model="adri",
        preset=j, side="L", fan_count=5, manifest_path=fans_manifest)
fans_manifest_data = fan_man.load_manifest(fans_manifest)
expected_fans = set()
for e in fans_manifest_data["entries"]:
    for f in e["fan_bones"]:
        expected_fans.add(f["name"])
check("tool3_set_built_phaseD",
      len(expected_fans) == 10,
      fan_bones_total=len(expected_fans))

# Tool 2 baseline: everything Tool 2 must leave untouched.
bones_d_before = [b.name for b in arm.data.bones]
keys_d_before = [kb.name for kb in mesh.data.shape_keys.key_blocks]
sk_drivers_d_before = _sk_drivers(mesh)
arm_drivers_d_before = _arm_drivers(arm)
pose_d_before = _pose_state(arm)
fan_groups = sorted(expected_fans)
fan_weights_before = _snapshot_weights(mesh, fan_groups)

ctrl_manifest_d = CTRL_MANIFEST.replace(".json", "_phaseD.json")
if os.path.exists(ctrl_manifest_d):
    os.remove(ctrl_manifest_d)
for j in JOINTS:
    bpy.ops.w18.build_controllers(
        mesh_name="Adri Mesh", armature_name="Adri Rig", model="adri",
        preset=j, side="L", mode="twist", manifest_path=ctrl_manifest_d)
man_d = ctrl_man.load_manifest(ctrl_manifest_d)
bones_d_after = [b.name for b in arm.data.bones]
keys_d_after = [kb.name for kb in mesh.data.shape_keys.key_blocks]
sk_drivers_d_after = _sk_drivers(mesh)
arm_drivers_d_after = _arm_drivers(arm)
pose_d_after = _pose_state(arm)
fan_weights_after = _snapshot_weights(mesh, fan_groups)
max_pose_dev_d = 0.0
for name, q1 in pose_d_before.items():
    q2 = pose_d_after[name]
    dev = min(max(abs(a - b) for a, b in zip(q1, q2)),
              max(abs(a + b) for a, b in zip(q1, q2)))
    max_pose_dev_d = max(max_pose_dev_d, dev)
bone_delta_d = sorted(set(bones_d_after) - set(bones_d_before))
arm_driver_delta_d = sorted(set(arm_drivers_d_after)
                            - set(arm_drivers_d_before))
fan_weights_same = fan_weights_before == fan_weights_after
weights_skipped = all((not e["weights_applied"])
                      and e["weight_owner"] == "joints_fans"
                      for e in man_d["entries"])
check("no_clobber_tool3",
      sorted(bone_delta_d) == sorted(
          "%s_twist_%s_%03d" % ("adri",
                                "DEF-shin.L" if j == "knee"
                                else "DEF-forearm.L",
                                int(f * 100))
          for j in JOINTS for f in (0.2, 0.4, 0.6, 0.8))
      and keys_d_after == keys_d_before
      and sk_drivers_d_after == sk_drivers_d_before
      and len(arm_driver_delta_d) == 8
      and all(d[0].startswith('pose.bones["adri_twist_')
              for d in arm_driver_delta_d)
      and max_pose_dev_d < 1e-6
      and fan_weights_same
      and weights_skipped,
      bone_delta=bone_delta_d,
      shape_keys_same=keys_d_after == keys_d_before,
      shape_key_drivers_same=sk_drivers_d_after == sk_drivers_d_before,
      armature_driver_delta_count=len(arm_driver_delta_d),
      fan_weights_unchanged=fan_weights_same,
      weights_skipped_recorded=weights_skipped,
      max_pose_deviation_from_prebuild=max_pose_dev_d,
      note="Tool 3's 10 fan bones + drivers and Tool 1's 6 keys + "
           "drivers survive Tool 2 untouched; the mixed-zone weights "
           "stay with the fans (one weight-owner per zone — recorded in "
           "the manifest, not hidden).")

# ------------------------------------------------------------------- finish
results["overall_pass"] = all(c["pass"] for c in CHECKS.values())
with open(OUT_JSON, "w") as f:
    json.dump(results, f, indent=2)
print("TEST %s -> %s" % ("PASS" if results["overall_pass"] else "FAIL", OUT_JSON))
