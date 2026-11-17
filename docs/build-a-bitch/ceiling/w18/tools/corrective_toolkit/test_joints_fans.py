"""Headless test for Spec C Tool 3 (`joints_fans`) — Spec C.5 items 3 + 4.

Runs inside Blender 5.2 headless:
  blender -b --python test_joints_fans.py -- \
      <Adri.glb> <toolkit_dir> <out.json> <export.glb> <fans_manifest.json> \
      <jcm_manifest.json> <measure_glb.py>

What it proves, on Adri's workhorse GLB (a copy — the source file is never
touched):
  1. Tool 3 builds all four joints' fans (knee, elbow, wrist, thigh) via
     the OPERATORS: 20 fan bones, roll-aligned local X onto the hinge
     axis, one driver per fan, rotation fractions exact at full bend.
  2. Weight conservation: the mixed parent/child weight of every moved
     vertex is redistributed over its two bracketing fans (sum preserved);
     every vertex outside the mixed zone is untouched.
  3. VOLUME TEST (Spec C.5 item 3): elbow/wrist/thigh/knee cross-section
     area at full bend stays within 10% of rest with fans on, vs the
     without-fans baseline recorded in the SAME run.  The slice plane is
     the one that ISOLATES the joint's tube, per joint/direction (probes
     5-9): knee/elbow = apex slice-polygon, wrist flexion = apex ray-star
     WINSORISED, wrist extension = parent-plane slice-polygon (15 mm up
     the forearm), thigh = child-plane ray-star (+120 mm along the
     thigh).  The wrist is bent BOTH ways.
  4. No-clobber (Spec C.5 item 4): running Tool 3 on a copy of Adri's rig
     that already carries Tool 1's 6 corrective keys + drivers leaves the
     base Rigify layers (ORG/DEF/MCH/tweak), the GNM face, the hook-fix v3
     corr, AND Tool 1's keys + drivers untouched — bone diff = exactly the
     20 fan bones, shape-key + driver lists identical, pose as found.
  5. GLB export keeps the 20 fan joints + Tool 1's 6 morph targets
     (stdlib GLB JSON parse for names + measure_glb.py count cross-check).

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
GLB_PATH, TOOLKIT_DIR, OUT_JSON, EXPORT_GLB, FANS_MANIFEST, JCM_MANIFEST, \
    MEASURE_GLB = argv

results = {"checks": {}, "tool": "joints_fans", "spec": "W18 Spec C Tool 3"}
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
from corrective_toolkit import fan_layout as fan_man  # noqa: E402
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
check("source_state", len(keys_before) == 0 and len(bones_before) == 727,
      shape_keys_before=keys_before, bones_before=len(bones_before),
      preserve_volume=preserve_volume)

junk = [o for o in bpy.data.objects if o.name not in ("Adri Mesh", "Adri Rig")]
junk_names = sorted(o.name for o in junk)
for o in junk:
    bpy.data.objects.remove(o, do_unlink=True)
results["junk_removed_by_harness"] = junk_names


def _pose_state():
    state = {}
    for pb in arm.pose.bones:
        state[pb.name] = tuple(pb.matrix_basis.to_quaternion())
    return state


def _sk_drivers():
    sk = mesh.data.shape_keys
    if sk is None or sk.animation_data is None:
        return []
    return sorted((fc.data_path, fc.driver.expression)
                  for fc in sk.animation_data.drivers)


def _arm_drivers():
    if arm.animation_data is None:
        return []
    return sorted((fc.data_path, fc.array_index, fc.driver.expression)
                  for fc in arm.animation_data.drivers)


def _snapshot_weights(group_names):
    """{group: {vert_idx: weight}} for the named vertex groups."""
    snap = {g: {} for g in group_names}
    for v in mesh.data.vertices:
        for g in v.groups:
            name = mesh.vertex_groups[g.group].name
            if name in snap and g.weight > 0.0:
                snap[name][v.index] = g.weight
    return snap


JOINTS = ("knee", "elbow", "wrist", "thigh")
PRESETS = {j: jf.resolve_fan_preset(j, "L") for j in JOINTS}
INVOLVED_GROUPS = sorted({PRESETS[j]["parent"] for j in JOINTS}
                         | {PRESETS[j]["child"] for j in JOINTS})
weights_before = _snapshot_weights(INVOLVED_GROUPS)
results["involved_groups"] = INVOLVED_GROUPS

# ------------------------------------------------- pre-compute layouts+moves
# (pure measurement — no mesh edits — so the operator build below can be
# verified against an independent computation of the same layout.)
precomputed = {}
for j in JOINTS:
    info = jf.measure_joint(mesh, arm, PRESETS[j])
    fans = jf.fan_layout_for_joint(mesh, arm, info, "adri")
    moves = jf.compute_weight_moves(mesh, arm, info, fans)
    precomputed[j] = {"info": info, "fans": fans, "moves": moves["moves"]}
    print("PRECOMPUTE %s centre=%s mixed=%d fans=%d" %
          (j, info["centre_mm"], moves["mixed_verts"], len(fans)))

# ------------------------------------------------- build Tool 1's set first
# (proves the tools compose: Tool 3 must leave these 6 keys + drivers
# untouched — the no-clobber baseline is taken AFTER this build.)
for manifest_path in (JCM_MANIFEST,):
    if os.path.exists(manifest_path):
        os.remove(manifest_path)
bpy.ops.w18.build_corrective_set(
    mesh_name="Adri Mesh", armature_name="Adri Rig", model="adri",
    preset="knee", side="L", sculpt_mode="test_push", sculpt_mm=8.0,
    manifest_path=JCM_MANIFEST)
bpy.ops.w18.build_corrective_set(
    mesh_name="Adri Mesh", armature_name="Adri Rig", model="adri",
    preset="elbow", side="L", sculpt_mode="test_push", sculpt_mm=8.0,
    manifest_path=JCM_MANIFEST)
expected_keys = ["adri_DEF-shin.L_knee_%d" % s for s in (30, 60, 90, 120)] + \
                ["adri_DEF-forearm.L_elbow_%d" % s for s in (45, 90)]
keys_tool1 = [kb.name for kb in mesh.data.shape_keys.key_blocks]
check("tool1_set_built",
      sorted(keys_tool1) == sorted(["Basis"] + expected_keys),
      keys_after=sorted(keys_tool1))

# Tool 3 baseline: everything Tool 3 must leave untouched.
bones_tool3_before = [b.name for b in arm.data.bones]
keys_tool3_before = list(keys_tool1)
sk_drivers_before = _sk_drivers()
arm_drivers_before = _arm_drivers()
pose_tool3_before = _pose_state()
collections_before = [c.name for c in arm.data.collections]

# ------------------------------------------------- build fans via OPERATORS
if os.path.exists(FANS_MANIFEST):
    os.remove(FANS_MANIFEST)
for j in JOINTS:
    bpy.ops.w18.build_fans(
        mesh_name="Adri Mesh", armature_name="Adri Rig", model="adri",
        preset=j, side="L", fan_count=5, manifest_path=FANS_MANIFEST)
manifest = fan_man.load_manifest(FANS_MANIFEST)
results["manifest"] = {"path": FANS_MANIFEST,
                       "entries": len(manifest["entries"])}
expected_fans = {}
for j in JOINTS:
    for fan in precomputed[j]["fans"]:
        expected_fans[fan["name"]] = (j, fan)
check("fan_bones_created",
      sorted(e["joint"] for e in manifest["entries"]) == sorted(JOINTS)
      and len(expected_fans) == 20,
      joints=[e["joint"] for e in manifest["entries"]],
      fan_bones_total=len(expected_fans))

# ---- fan bones: parents, deform flag, collection, roll alignment, tails --
fan_detail = {}
fan_ok = True
for name, (j, fan) in expected_fans.items():
    b = arm.data.bones.get(name)
    if b is None:
        fan_ok = False
        fan_detail[name] = "MISSING"
        continue
    preset = PRESETS[j]
    child = arm.data.bones[preset["child"]]
    hinge = (child.matrix_local.to_3x3()
             @ Vector((1.0, 0.0, 0.0))).normalized()
    x_axis = (b.matrix_local.to_3x3()
              @ Vector((1.0, 0.0, 0.0))).normalized()
    dot = x_axis.dot(hinge)
    tail_dir = (Vector(b.tail_local) - Vector(b.head_local)).normalized()
    parent_dir = -((child.matrix_local.to_3x3()
                    @ Vector((0.0, 1.0, 0.0))).normalized())
    info = precomputed[j]["info"]
    # tail angle: angle between the tail and the parent-limb direction,
    # measured in the bend plane (project out the hinge axis first).
    t_proj = (tail_dir - hinge * tail_dir.dot(hinge)).normalized()
    p_proj = (parent_dir - hinge * parent_dir.dot(hinge)).normalized()
    tail_angle = math.degrees(math.acos(max(-1.0, min(1.0,
                                                     t_proj.dot(p_proj)))))
    head_err_mm = (Vector(b.head_local)
                   - Vector(child.head_local)).length * 1000.0
    ok = (b.parent is not None and b.parent.name == preset["parent"]
          and b.use_deform
          and dot > 0.9999
          and abs(tail_angle - fan["angle_deg"]) < 1.0
          and head_err_mm < 0.01)
    fan_ok = fan_ok and ok
    fan_detail[name] = {
        "parent_ok": b.parent.name if b.parent else None,
        "use_deform": b.use_deform,
        "x_dot_hinge": round(dot, 6),
        "tail_angle_deg": round(tail_angle, 2),
        "want_angle_deg": fan["angle_deg"],
        "head_err_mm": round(head_err_mm, 4),
    }
fan_in_collection = [b.name for b in arm.data.bones
                     if "FAN" in [c.name for c in b.collections]]
check("fan_bones_layout", fan_ok,
      fan_bones_in_FAN_collection=len(fan_in_collection),
      collections_after=[c.name for c in arm.data.collections],
      detail=fan_detail)

# ---- fan drivers: expression + variable + evaluated fractions -----------
drv_detail = {}
drv_ok = True
arm_driver_map = {}
if arm.animation_data is not None:
    for fc in arm.animation_data.drivers:
        arm_driver_map[(fc.data_path, fc.array_index)] = fc
for name, (j, fan) in expected_fans.items():
    key = ('pose.bones["%s"].rotation_euler' % name, 0)
    fc = arm_driver_map.get(key)
    if fc is None:
        drv_ok = False
        drv_detail[name] = "MISSING DRIVER"
        continue
    var = fc.driver.variables[0]
    tgt = var.targets[0]
    ok = (fc.driver.expression == "%.6g*bend" % fan["rotation_fraction"]
          and var.type == "TRANSFORMS"
          and tgt.id == arm
          and tgt.bone_target == PRESETS[j]["child"]
          and tgt.transform_type == "ROT_" + PRESETS[j]["axis"]
          and tgt.transform_space == "LOCAL_SPACE")
    drv_ok = drv_ok and ok
    drv_detail[name] = {"expression": fc.driver.expression,
                        "var_type": var.type,
                        "bone_target": tgt.bone_target,
                        "transform_type": tgt.transform_type}
check("fan_drivers", drv_ok, detail=drv_detail)


def _fan_rotation(fan_name):
    pb = arm.pose.bones[fan_name]
    return pb.rotation_euler[0]


frac_detail = {}
frac_ok = True
saved_all = jf.zero_all_pose(arm)
try:
    for j in JOINTS:
        preset = PRESETS[j]
        angle = preset["sign"] * preset["full_bend_deg"]
        token = jf.pose_child(arm, preset["child"], preset["axis"], angle)
        try:
            for fan in precomputed[j]["fans"]:
                got_deg = math.degrees(_fan_rotation(fan["name"]))
                want_deg = fan["rotation_fraction"] * angle
                err = abs(got_deg - want_deg)
                frac_ok = frac_ok and err < 0.01
                frac_detail[fan["name"]] = {
                    "got_deg": round(got_deg, 3),
                    "want_deg": round(want_deg, 3),
                    "err_deg": round(err, 4)}
        finally:
            jf.restore_pose_token(arm, token)
finally:
    jf.restore_all_pose(arm, saved_all)
check("fan_rotation_fractions", frac_ok,
      note="fan rotation at full bend = fraction x joint angle, exact",
      detail=frac_detail)

# ---- weight conservation -----------------------------------------------
weight_detail = {}
weight_ok = True
for j in JOINTS:
    preset = PRESETS[j]
    parent, child = preset["parent"], preset["child"]
    moves = precomputed[j]["moves"]
    # (a) every moved vert: fan weights on the mesh == the computed move,
    #     parent/child weights removed, sum preserved.
    max_sum_err = 0.0
    n_checked = 0
    for i, mv in moves.items():
        fan_sum = 0.0
        for fan_name, w in mv["fans"]:
            vg = mesh.vertex_groups.get(fan_name)
            got = 0.0
            if vg is not None:
                for g in mesh.data.vertices[i].groups:
                    if g.group == vg.index:
                        got = g.weight
            if abs(got - w) > 1e-4:
                weight_ok = False
            fan_sum += got
        max_sum_err = max(max_sum_err,
                          abs(fan_sum - (mv["parent_w"] + mv["child_w"])))
        n_checked += 1
        # parent/child entries must be gone for this vertex
        for gname in (parent, child):
            vg = mesh.vertex_groups.get(gname)
            if vg is not None:
                for g in mesh.data.vertices[i].groups:
                    if g.group == vg.index and g.weight > 0.0:
                        weight_ok = False
    # (b) every vertex NOT moved: parent/child weights identical to before.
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
        "max_fan_sum_err": round(max_sum_err, 6),
        "untouched_verts_checked": n_untouched_checked,
        "max_untouched_err": round(max_untouched_err, 6)}
check("weight_conservation", weight_ok, detail=weight_detail)

# ---- volume test (Spec C.5 item 3) --------------------------------------
# Per-joint/per-direction primary metric (probes 5-9, 2026-11-16 — the
# plane that ISOLATES the joint's tube, chosen by ring-closure validity,
# never by the area value; a fixed plane is NOT a cross-section at large
# bends: 265% of rest at 120 deg knee):
#   knee/elbow   -> apex slice-polygon (nearest closed loop)
#   wrist -60    -> apex ray-star WINSORISED (flexion; the polygon merges
#                   wrist + hand and is reported, not gated)
#   wrist +60    -> parent-plane slice-polygon, 15 mm up the forearm
#                   (extension; the hand clears it there)
#   thigh        -> child-plane ray-star, +120 mm along the thigh (first
#                   offset where the tube separates from the pelvic
#                   blob; the apex ray sums collapsed tube + uncollapsed
#                   pelvis and overshoots to 122% fans-on)
# Gate, per direction: the primary metric fans-on within 10% of rest AND
# closer to rest than fans-off (the fans must HELP, not just pass).  Rest
# is measured in the SAME plane as its bent direction.  Build records for
# set_fans_active, from the precomputed moves + manifest.
build_records = {}
for e in manifest["entries"]:
    j = e["joint"]
    build_records[j] = {
        "entry": e,
        "fan_names": [f["name"] for f in e["fan_bones"]],
        "weight_moves": precomputed[j]["moves"],
    }

# (getter, metric name, plane) per (joint, angle-sign) — the wrist bends
# both ways and each direction has its own isolating plane.
PRIMARY = {
    ("knee", -1): ("polygon", "slice_polygon", "apex"),
    ("elbow", -1): ("polygon", "slice_polygon", "apex"),
    ("wrist", -1): ("ray_star_winsorised", "ray_star_winsorised", "apex"),
    ("wrist", +1): ("polygon", "slice_polygon", "parent"),
    ("thigh", +1): ("ray_star", "ray_star", "child"),
}


def _primary_spec(joint, angle):
    return PRIMARY[(joint, 1 if angle > 0 else -1)]


def _primary_value(meas, getter):
    if getter == "polygon":
        return meas["polygon"]["area_mm2"]
    if getter == "ray_star_winsorised":
        return meas["ray_star"]["area_winsorised_mm2"]
    return meas["ray_star"]["area_mm2"]


def _pct(area, rest):
    return round(100.0 * area / rest, 2) if area and rest else None


volume = {}
volume_ok = True
saved_all = jf.zero_all_pose(arm)
try:
    for j in JOINTS:
        preset = PRESETS[j]
        entry = [e for e in manifest["entries"] if e["joint"] == j][0]
        rec = build_records[j]
        angles = [preset["sign"] * preset["full_bend_deg"]]
        if j == "wrist":
            angles = [-60, +60]  # both directions (flexion sign unpinned)
        volume[j] = {"directions": {}}
        rest_by_plane = {}
        for angle in angles:
            getter, metric_name, plane = _primary_spec(j, angle)
            if plane not in rest_by_plane:
                rest = jf.measure_joint_volume(mesh, arm, entry, 0.0,
                                               plane=plane)
                rest_by_plane[plane] = rest
            else:
                rest = rest_by_plane[plane]
            rest_primary = _primary_value(rest, getter)
            # fans ON (as built)
            on = jf.measure_joint_volume(
                mesh, arm, entry, angle, True,
                ref_ray_dists=rest["ray_star"]["dists_mm"], plane=plane)
            # fans OFF (baseline, same run): restore orig weights + mute
            jf.set_fans_active(mesh, arm, rec, False)
            try:
                off = jf.measure_joint_volume(
                    mesh, arm, entry, angle, False,
                    ref_ray_dists=rest["ray_star"]["dists_mm"], plane=plane)
            finally:
                jf.set_fans_active(mesh, arm, rec, True)
            on_primary = _primary_value(on, getter)
            off_primary = _primary_value(off, getter)
            on_pct = _pct(on_primary, rest_primary)
            off_pct = _pct(off_primary, rest_primary)
            # fans-on must hold within 10% of rest AND be closer to rest
            # than fans-off (the fans must HELP, not just pass).
            closer = (off_pct is None
                      or abs(on_pct - 100.0) <= abs(off_pct - 100.0)) \
                if on_pct is not None else False
            ok = (on_pct is not None and abs(on_pct - 100.0) <= 10.0
                  and closer)
            volume_ok = volume_ok and ok
            volume[j]["directions"][angle] = {
                "plane": plane, "primary_metric": metric_name,
                "rest_primary_mm2": rest_primary,
                "on_primary_mm2": on_primary,
                "off_primary_mm2": off_primary,
                "on_pct_of_rest": on_pct, "off_pct_of_rest": off_pct,
                "closer_than_off": closer,
                "rest_ray_mm2": rest["ray_star"]["area_mm2"],
                "rest_ray_winsorised_mm2":
                    rest["ray_star"]["area_winsorised_mm2"],
                "rest_poly_mm2": rest["polygon"]["area_mm2"],
                "on_ray_mm2": on["ray_star"]["area_mm2"],
                "off_ray_mm2": off["ray_star"]["area_mm2"],
                "on_ray_winsorised_mm2":
                    on["ray_star"]["area_winsorised_mm2"],
                "off_ray_winsorised_mm2":
                    off["ray_star"]["area_winsorised_mm2"],
                "on_capped_rays": on["ray_star"]["capped_rays"],
                "off_capped_rays": off["ray_star"]["capped_rays"],
                "on_poly_mm2": on["polygon"]["area_mm2"],
                "off_poly_mm2": off["polygon"]["area_mm2"],
                "poly_closed_on": on["polygon"]["nearest_closed"] is not None,
                "pass": ok}
            # record the numbers into the manifest entry (primary
            # direction; all directions are kept under "directions")
            if angle == preset["sign"] * preset["full_bend_deg"]:
                entry["cross_section"] = {
                    "plane": plane,
                    "metric": metric_name,
                    "rest_mm2": rest_primary,
                    "bent_fans_off_mm2": off_primary,
                    "bent_fans_on_mm2": on_primary,
                    "bent_fans_on_pct_of_rest": on_pct,
                    "bent_fans_off_pct_of_rest": off_pct,
                    "closer_than_off": closer,
                    "ray_star_rest_mm2": rest["ray_star"]["area_mm2"],
                    "ray_star_bent_fans_on_mm2":
                        on["ray_star"]["area_mm2"],
                    "ray_star_bent_fans_off_mm2":
                        off["ray_star"]["area_mm2"],
                    "ray_star_winsorised_rest_mm2":
                        rest["ray_star"]["area_winsorised_mm2"],
                    "ray_star_winsorised_bent_fans_on_mm2":
                        on["ray_star"]["area_winsorised_mm2"],
                    "ray_star_winsorised_bent_fans_off_mm2":
                        off["ray_star"]["area_winsorised_mm2"],
                    "polygon_rest_mm2": rest["polygon"]["area_mm2"],
                    "polygon_bent_fans_on_mm2":
                        on["polygon"]["area_mm2"],
                    "polygon_bent_fans_off_mm2":
                        off["polygon"]["area_mm2"],
                    "polygon_closed": on["polygon"]["nearest_closed"]
                                     is not None,
                    "directions": volume[j]["directions"],
                }
finally:
    jf.restore_all_pose(arm, saved_all)
fan_man.save_manifest(manifest, FANS_MANIFEST)
results["volume"] = volume
check("volume_test", volume_ok,
      note="cross-section at full bend, fans-on within 10% of rest and "
           "closer to rest than fans-off, per joint (wrist both ways; "
           "plane per joint/direction — apex polygon knee/elbow, apex "
           "winsorised ray wrist flexion, parent polygon wrist "
           "extension, child ray thigh +120 mm)",
      volume=volume)

# ------------------------------------------------------------- no-clobber
bones_after = [b.name for b in arm.data.bones]
keys_after = [kb.name for kb in mesh.data.shape_keys.key_blocks]
sk_drivers_after = _sk_drivers()
arm_drivers_after = _arm_drivers()
objects_after = sorted(o.name for o in bpy.data.objects)
modifiers_after = [(m.type, m.name) for m in mesh.modifiers]
pose_after = _pose_state()
max_pose_dev = 0.0
worst_bone = None
for name, q1 in pose_tool3_before.items():
    q2 = pose_after[name]
    dev = min(max(abs(a - b) for a, b in zip(q1, q2)),
              max(abs(a + b) for a, b in zip(q1, q2)))
    if dev > max_pose_dev:
        max_pose_dev, worst_bone = dev, name
bone_delta = sorted(set(bones_after) - set(bones_tool3_before))
arm_driver_delta = sorted(set(arm_drivers_after) - set(arm_drivers_before))
collections_after = [c.name for c in arm.data.collections]
check("no_clobber",
      sorted(bone_delta) == sorted(expected_fans)
      and keys_after == keys_tool3_before
      and sk_drivers_after == sk_drivers_before
      and len(arm_driver_delta) == 20
      and all(d[0].startswith('pose.bones["adri_fan_')
              for d in arm_driver_delta)
      and objects_after == ["Adri Mesh", "Adri Rig"]
      and modifiers_after == modifiers_before
      and max_pose_dev < 1e-6
      and collections_before == []
      and collections_after == ["FAN"],
      bone_delta=bone_delta,
      shape_keys_same=keys_after == keys_tool3_before,
      shape_key_drivers_same=sk_drivers_after == sk_drivers_before,
      armature_driver_delta_count=len(arm_driver_delta),
      objects_after=objects_after,
      modifiers_same=modifiers_after == modifiers_before,
      max_pose_deviation_from_prebuild=max_pose_dev,
      worst_bone=worst_bone,
      collections_before=collections_before,
      collections_after=collections_after,
      note="GNM face + hook-fix v3 corr are not in the workhorse GLB "
           "(0 shape keys before Tool 1); Tool 1's 6 keys + drivers "
           "survive Tool 3 untouched.")

# ---------------------------------------------------------------- GLB export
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
missing_fans = [n for n in expected_fans if n not in node_names]
check("glb_export_fans_and_morphs",
      not missing_fans and sorted(named_morphs) == sorted(expected_keys),
      fan_joints_missing=missing_fans,
      fan_joints_present=20 - len(missing_fans),
      morph_target_names=sorted(named_morphs),
      expected_morphs=sorted(expected_keys),
      node_count=len(node_names), primitives=n_prims)

import shutil
measure_out = None
try:
    system_python = shutil.which("python3") or "python3"
    proc = subprocess.run([system_python, MEASURE_GLB, EXPORT_GLB],
                          capture_output=True, text=True, timeout=300)
    measure_out = json.loads(proc.stdout)
    morph_count = sum(m["morph_targets"] for m in measure_out[0]["meshes"])
    check("measure_glb_crosscheck",
          morph_count == len(expected_keys) * n_prims
          and measure_out[0]["n_joints"] == 727 + 20,
          morph_targets_total=morph_count, primitives=n_prims,
          per_primitive=len(expected_keys),
          verts=measure_out[0]["verts"],
          joints=measure_out[0]["n_joints"],
          note="727 base joints + 20 fan joints; 6 morph targets x prims")
except Exception as exc:  # noqa: BLE001
    check("measure_glb_crosscheck", False, error=str(exc))
results["measure_glb"] = measure_out

# ------------------------------------------------------------------- finish
results["overall_pass"] = all(c["pass"] for c in CHECKS.values())
with open(OUT_JSON, "w") as f:
    json.dump(results, f, indent=2)
print("TEST %s -> %s" % ("PASS" if results["overall_pass"] else "FAIL", OUT_JSON))
