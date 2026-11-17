"""W17 knee-fix re-point (CEILING Phase 3, follow-up to PR #221).

Same driver as W17 tools_w17.py, with ONLY the two knee children
re-pointed to the bone that actually carries the shin weights
(measured, not assumed):
  - mae-okyra knee: c_leg_fk.l (foot only, 304 verts) -> leg_stretch.l
    (865 verts, axis Z, end c_leg_twist.l, follower c_leg_fk.l).
    v2 (2026-11-17, Mae knee fix): the sign is NO LONGER the W17
    displacement-only probe — it is the toolkit v1.3.4 anatomy gate
    (forward from the feet, heel-behind / wrist-forward checks).  The
    W17 probe picked Z/-1 because its forward was 180 deg wrong (the
    nose lives on the face mesh; the body-only search found the back of
    the skull) and its +Y rotation was sign-inverted.  v2 measures
    knee Z/+1, elbow Z/-1.
    No DEF-shin exists on this rig; the shin weights hang off
    leg_stretch.l (parent c_traj, static after GLB import).
  - megami-v25 knee: shin.fk.L (0 verts) -> shin.bend.L (740 verts,
    axis X sign +1, end shin.twist.L, follower LeftLeg).
Elbows + everything else are byte-identical to the W17 driver.
The follower is shoot-only metadata (the foot chain does not follow
the shin weights, so the proof video poses it alongside the child).

W17 Tools 1+3 per-model driver (CEILING Phase 3 W17).

Runs inside Blender 5.2.3 headless:
  blender -b --factory-startup -noaudio --python tools_w17.py -- \
      <MODEL> <GLB> <TOOLKIT_DIR> <OUT_DIR>

Ports the landed Spec C Tools 1 (corrective keys, PR #215) + 3 (joints
fans, PR #219) from Adri to one other top-five model. The landed toolkit
files are NEVER edited: per-model presets are injected at runtime
(ck.preset_mod.PRESETS / jf.FAN_PRESETS), exactly as the brief requires.

Per joint (knee L + elbow L, Adri pattern):
  - parent auto-pick: among candidate weight-parents, the one with the
    most mixed-weight verts with the child (measured, not assumed);
  - bend sign measured by the toolkit v1.3.4 anatomy gate: forward
    from the feet (toe direction), end displacement along that measured
    forward, full-bend heel-behind (knee) / wrist-forward (elbow) gate.
    Displacement magnitude alone never selects a sign.
  - Tool 1: build_corrective_set with the procedural TEST sculpt
    (push 8 mm, radius scaled to the measured transition zone), staged
    drivers, ramp check at 5 deg samples, slab cross-section at full
    bend (rest / muted / live);
  - Tool 3: build_fans + apex slice-polygon volume test (rest / on / off),
    same acceptance as Adri (fans-on within 10% of rest AND closer than off).
  - the model is rotated about Z first so it faces +Y (the toolkit's
    +Y-forward assumption: test sculpt, bend_side, slab forward).

Writes <OUT_DIR>/<model>-jcm.json (jcm/v1), <model>-fans.json
(joints-fans/v1), <model>-tools.json (run log), and saves the built
<model>-tools.blend (workdir-held; never in the PR).
"""
import bpy, json, sys, math, os
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
MODEL, GLB, TOOLKIT_DIR, OUT_DIR = argv[0], argv[1], argv[2], argv[3]
sys.path.insert(0, os.path.dirname(os.path.abspath(TOOLKIT_DIR)))  # parent of the corrective_toolkit package dir
from corrective_toolkit import anatomy as anat
from corrective_toolkit import corrective_keys as ck
from corrective_toolkit import joints_fans as jf
from corrective_toolkit import presets as preset_mod

os.makedirs(OUT_DIR, exist_ok=True)
LOG = {"model": MODEL, "glb": GLB, "joints": {}}

# model -> mesh + joint candidates (names measured in measure/*.json,
# probe/*.json; parent/child auto-picked by mixed-weight count at runtime)
MODELS = {
    "kiriko": {"mesh": "Kiriko Mesh",
               "knee": {"child": "lShin", "parents": ["lThighBend", "lThighTwist", "lThigh"],
                        "end": "lFoot", "stages": [30, 60, 90, 120], "keyed_start": 15, "full_bend": 120, "cat": "B-2", "name": "knee"},
               "elbow": {"child": "lForearmBend", "parents": ["lShldrBend", "lShldrTwist", "lUpperArm"],
                         "end": "lHand", "stages": [45, 90], "keyed_start": 0, "full_bend": 90, "cat": "B-3", "name": "elbow"}},
    "megami-served": {"mesh": "Parvati Mesh",
                      "knee": {"child": "LeftLeg", "parents": ["LeftUpLeg"],
                               "end": "LeftFoot", "stages": [30, 60, 90, 120], "keyed_start": 15, "full_bend": 120, "cat": "B-2", "name": "knee"},
                      "elbow": {"child": "LeftForeArm", "parents": ["LeftArm"],
                                "end": "LeftHand", "stages": [45, 90], "keyed_start": 0, "full_bend": 90, "cat": "B-3", "name": "elbow"}},
    "megami-v25": {"mesh": "Parvati Mesh",
                   "knee": {"child": "shin.bend.L", "parents": ["thigh.fk.L"],
                            "wchild": "shin.bend.twk.L", "wparents": ["thigh.bend.twk.L"],
                            "end": "shin.twist.L", "follower": "LeftLeg",
                            "stages": [30, 60, 90, 120], "keyed_start": 15, "full_bend": 120, "cat": "B-2", "name": "knee"},
                   "elbow": {"child": "forearm.fk.L", "parents": ["upper_arm.fk.L"],
                             "wchild": "forearm.bend.twk.L", "wparents": ["upper_arm.bend.twk.L"],
                             "end": "hand.fk.L", "stages": [45, 90], "keyed_start": 0, "full_bend": 90, "cat": "B-3", "name": "elbow"}},
    "vielra": {"mesh": "body of elf",
               "knee": {"child": "DEF-shin.L", "parents": ["DEF-thigh.L", "DEF-thigh.L.001"],
                        "end": "DEF-foot.L", "stages": [30, 60, 90, 120], "keyed_start": 15, "full_bend": 120, "cat": "B-2", "name": "knee"},
               "elbow": {"child": "DEF-forearm.L", "parents": ["DEF-upper_arm.L", "DEF-upper_arm.L.001"],
                         "end": "DEF-hand.L", "stages": [45, 90], "keyed_start": 0, "full_bend": 90, "cat": "B-3", "name": "elbow"}},
    "mae-okyra": {"mesh": "MaeOkyra_BaseModel",
                  "knee": {"child": "leg_stretch.l", "parents": ["c_thigh_fk.l"],
                           "wchild": "c_leg_stretch.l", "wparents": ["c_thigh_stretch.l", "c_thigh_twist_3.l"],
                           "end": "c_leg_twist.l", "follower": "c_leg_fk.l",
                           "stages": [30, 60, 90, 120], "keyed_start": 15, "full_bend": 120, "cat": "B-2", "name": "knee"},
                  "elbow": {"child": "forearm.l", "parents": ["arm.l"],
                            "wchild": "c_forearm_stretch.l", "wparents": ["c_arm_stretch.l", "c_arm_twist_3.l"],
                            "end": "hand.l", "stages": [45, 90], "keyed_start": 0, "full_bend": 90, "cat": "B-3", "name": "elbow"}},
    "daree": {"mesh": "Genesis8Female.005",
              "knee": {"child": "DEF-shin.L", "parents": ["DEF-thigh.L", "DEF-thigh.L.001"],
                       "end": "DEF-foot.L", "stages": [30, 60, 90, 120], "keyed_start": 15, "full_bend": 120, "cat": "B-2", "name": "knee"},
              "elbow": {"child": "DEF-forearm.L", "parents": ["DEF-upper_arm.L", "DEF-upper_arm.L.001"],
                        "end": "DEF-hand.L", "stages": [45, 90], "keyed_start": 0, "full_bend": 90, "cat": "B-3", "name": "elbow"}},
}
CFG = MODELS[MODEL]

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB)
mesh = bpy.data.objects.get(CFG["mesh"])
if mesh is None:  # fallback: largest mesh carrying the knee child group
    cands = [o for o in bpy.data.objects if o.type == 'MESH'
             and CFG["knee"]["child"] in [g.name for g in o.vertex_groups]]
    mesh = max(cands, key=lambda o: len(o.data.vertices))
# armature: the one driving this mesh (modifier target), else the one
# holding the knee child bone (a file can carry several armatures, e.g.
# Mae's FaceitRig face rig alongside the body rig)
arm = None
for mod in mesh.modifiers:
    if mod.type == 'ARMATURE' and mod.object is not None:
        arm = mod.object
        break
if arm is None:
    for a in [o for o in bpy.data.objects if o.type == 'ARMATURE']:
        if CFG["knee"]["child"] in a.data.bones:
            arm = a
            break
if arm is None:
    arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
LOG["armature_source"] = "modifier" if arm else "fallback"
print("W17-TOOLS mesh=%s arm=%s" % (mesh.name, arm.name))

# --- forward + rotation are measured AFTER the bind pose + shape keys
# are zeroed (see below): the foot is measured on the true rest pose.
# (W17 measured forward first, on the as-imported pose.) ---
# Zero the pose to the BIND pose before any building: the GLB import leaves
# pose offsets (Da'Ree's file carries a 'rigAction' animation whose first
# frame is the as-found pose — forearm rest offset ~+80 deg on X, so
# absolute +/-90 deg probes are asymmetric and stage angles don't mean
# what they say). The toolkit's capture/drivers/volume all pose ABSOLUTE
# angles, so they need rest == 0. The saved .blend is left zeroed (bind
# pose); the as-found offsets are recorded, not restored.
nonzero = 0
max_off = 0.0
for pb in arm.pose.bones:
    import math as _m
    off = max(abs(v) for v in pb.rotation_euler)
    if off > 0.01:
        nonzero += 1
        max_off = max(max_off, off)
LOG["pose_offsets_at_import"] = {"bones_nonzero": nonzero,
                                 "max_offset_deg": round(math.degrees(max_off), 2)}
saved_pose = jf.zero_all_pose(arm)
LOG["pose_zeroed_to_bind"] = True
print("W17-TOOLS pose zeroed: %d bones had offsets, max %.1f deg" % (nonzero, math.degrees(max_off)))
# Zero ACTIVE shape keys on the body mesh before building: the source rigs
# carry their own correctives at import (Da'Ree ElbowCorr.L 0.501 / R 0.835,
# PuffyPuss 1.0, GoddessDress 1.0) and the toolkit's inverse-skinning model
# reads the mesh WITHOUT them (basis) vs WITH them (evaluated) — the
# mismatch is a constant 124.5 mm on Da'Ree, identical at rest and bent,
# i.e. the keys, not the capture. Zero them for the build, restore after.
sk = mesh.data.shape_keys
key_values = {}
if sk is not None:
    for kb in sk.key_blocks:
        if kb.name != "Basis":
            key_values[kb.name] = kb.value
            kb.value = 0.0
    ck._update()
LOG["shape_keys_zeroed_for_build"] = key_values
print("W17-TOOLS shape keys zeroed for build: %d keys, nonzero at import: %s"
      % (len(key_values), {k: v for k, v in key_values.items() if v != 0.0}))

# --- forward (ANATOMY GATE, toolkit v1.3.4 — the Mae knee fix) ---
# Forward is measured from the FEET (toe direction), cross-checked
# against the head/nose search over the body mesh AND face meshes.  The
# W17 body-only nose search found the BACK OF MAE'S SKULL (+Y) because
# her nose lives on the face mesh, not the body mesh; the sign probe
# then picked the forward fold as "backward".  Feet are authoritative:
# a head/feet mismatch > 90 deg trusts the feet and is logged loudly.
# The sign detection below (measure_sign) uses the mesh-space forward,
# which is rotation-invariant; the rotation that follows exists only
# for the toolkit's +Y-forward assumption (test sculpt, bend_side,
# slab forward).
face_meshes = [o for o in bpy.data.objects
               if o.type == 'MESH' and 'face' in o.name.lower()]
FWD_MESH, fwd_rep = anat.measure_forward(mesh, arm, CFG["knee"]["end"],
                                         face_meshes)
LOG["forward_foot"] = fwd_rep["foot"]
LOG["forward_head"] = fwd_rep.get("head")
LOG["forward_agreement_deg"] = fwd_rep.get("head_foot_agreement_deg")
LOG["forward_mismatch"] = fwd_rep["forward_mismatch"]
LOG["forward_source"] = fwd_rep["forward_source"]
if fwd_rep["forward_mismatch"]:
    print("W17-TOOLS WARNING: head/feet forward mismatch %.1f deg — "
          "trusting feet" % fwd_rep["head_foot_agreement_deg"])
# Rotate everything about Z so forward becomes +Y.
# ROTATION SIGN (v1.3.4 fix): ang = atan2(fwd.x, fwd.y) is the angle
# FROM +Y TO fwd; rotating by +ang brings fwd onto +Y.  The W17 code
# rotated by -ang, which DOUBLES the error (Mae: 13 deg -> 26 deg off).
fwd_world = (mesh.matrix_world.to_3x3() @ FWD_MESH).normalized()
LOG["face_forward_world"] = [round(v, 4) for v in fwd_world]
ang = math.atan2(fwd_world.x, fwd_world.y)
if abs(ang) > 0.01:
    import mathutils
    Rz = mathutils.Matrix.Rotation(ang, 4, 'Z')
    # Parents BEFORE children: matrix_world's setter accounts for the
    # CURRENT parent matrix, so setting a child before its parent
    # double-rotates it (the Vielra/Da'Ree run-2 bug: rest polygon
    # 14,411 -> 23,364, sign probes failing). Sort by parent depth.
    def depth(ob):
        d = 0
        p = ob.parent
        while p is not None:
            d += 1
            p = p.parent
        return d
    for ob in sorted(bpy.data.objects, key=depth):
        ob.matrix_world = Rz @ ob.matrix_world
    bpy.context.view_layer.update()
LOG["rotated_to_plus_Y_deg"] = round(math.degrees(ang), 2)
# VERIFY the rotation: re-measure the foot forward in world space — it
# must now be +Y within 15 deg, or the build is BLOCKED.  The absence
# of this check is what let the 180-deg error ship in PR #223.
chk_fwd, _ = anat.measure_forward_from_foot(mesh, arm,
                                            CFG["knee"]["end"], "world")
chk_ang = math.degrees(chk_fwd.angle(Vector((0.0, 1.0, 0.0))))
LOG["forward_after_rotation_deg_from_plus_Y"] = round(chk_ang, 2)
print("W17-TOOLS forward=%s rotated %.1f deg to +Y; post-rotation "
      "check %.1f deg from +Y"
      % (LOG["face_forward_world"], LOG["rotated_to_plus_Y_deg"], chk_ang))
if chk_ang > 15.0:
    raise RuntimeError(
        "forward rotation verification FAILED: foot forward is %.1f deg "
        "from +Y after rotation (must be <= 15 deg) — refusing to build "
        "on a flipped forward" % chk_ang)


def end_pos(bone):
    pb = arm.pose.bones[bone]
    return arm.matrix_world @ pb.head


def measure_sign(joint, end_bone, joint_kind, full_bend_deg):
    """(axis, sign, dy, trials) via the toolkit's anatomy-gated detection.

    v2 (Mae knee fix): the old displacement-only probe is GONE — it
    picked Mae's knee backwards because the forward it measured against
    was 180 deg wrong.  ``anatomy.detect_bend_sign`` measures the end
    displacement ALONG THE MEASURED FORWARD (mesh space, from the feet)
    and requires the winner to pass the anatomy gate at full bend
    (knee: foot behind the joint; elbow: wrist forward of the joint).
    ``dy`` here is the winner's displacement along that measured
    forward (not world Y), and ``trials`` uses the same keys as the W17
    run logs.  Returns (None, None, 0.0, {}) when the detection is
    BLOCKED (no sign passes the gate) — the caller records BLOCKED.
    """
    try:
        axis, sign, rep = anat.detect_bend_sign(
            mesh, arm, joint, end_bone, joint_kind, full_bend_deg, FWD_MESH)
    except ValueError as exc:
        print("W17-TOOLS %s sign BLOCKED: %s" % (joint_kind, exc))
        LOG.setdefault("anatomy_sign_blocked", {})[joint_kind] = str(exc)
        return None, None, 0.0, {}
    LOG.setdefault("anatomy_sign", {})[joint_kind] = rep
    return (axis, sign, rep["sign_disp_along_forward_m"],
            rep["trials_disp_along_forward_m"])


def pick_parent(jcfg, wchild=None):
    """Weight-parent with the most mixed verts with the (weight) child."""
    child = wchild or jcfg["child"]
    parents = jcfg.get("wparents") or jcfg["parents"]
    best = None
    cands = {}
    for p in parents:
        if p not in arm.data.bones:
            continue
        try:
            info = jf.measure_joint(mesh, arm, {"joint": "x", "parent": p,
                                                "child": child, "axis": "X",
                                                "sign": -1, "full_bend_deg": 90,
                                                "slice_offset_mm": 0.0})
        except ValueError:
            continue
        m = info["transition_zone"]["mixed_verts"]
        cands[p] = {"mixed_verts": m, "zone": info["transition_zone"]}
        if best is None or m > best[1]:
            best = (p, m, info)
    return best, cands


def pose_child(child, axis, angle_deg):
    saved = ck._snapshot_pose(arm, [child])
    pb = arm.pose.bones[child]
    pb.rotation_mode = "XYZ"
    rot = [0.0, 0.0, 0.0]
    rot["XYZ".index(axis)] = math.radians(angle_deg)
    pb.rotation_euler = tuple(rot)
    ck._update()
    return saved


def key_value(key_name):
    return mesh.data.shape_keys.key_blocks[key_name].value


LIC = ("jcm/v1 — original measurements on our own models; Spec B categories + "
       "staged/keyed driver ideas are public behaviour of the paid reference "
       "(methods reference only).")
LICF = ("joints-fans/v1 — original measurements on our own models; the "
        "joints-fan idea is public behaviour of the paid reference "
        "(methods reference only).")
def r1(x):
    return None if x is None else round(x, 1)


def r2(x):
    return None if x is None else round(x, 2)


JCM_ENTRIES = []
FAN_ENTRIES = []
for jname in ("knee", "elbow"):
    jcfg = CFG[jname]
    child = jcfg["child"]
    wchild = jcfg.get("wchild", child)
    jlog = {"joint": jname, "child": child}
    LOG["joints"][jname] = jlog
    # --- parent auto-pick (pose chain + weight chain separately for v25) ---
    picked, cands = pick_parent(jcfg, wchild=None if "wchild" not in jcfg else jcfg["wchild"])
    if picked is None:
        jlog["status"] = "BLOCKED: no weight-parent found among %s" % (jcfg.get("wparents") or jcfg["parents"])
        print("W17-TOOLS %s BLOCKED parent" % jname)
        continue
    parent, mixed, info = picked
    jlog["parent_candidates"] = cands
    wparent = parent
    # pose parent: the parent bone of the driver joint in the hierarchy
    pose_parent = arm.pose.bones[child].bone.parent.name if arm.pose.bones[child].bone.parent else None
    jlog["weight_parent"] = wparent
    jlog["weight_child"] = wchild
    jlog["follower"] = jcfg.get("follower")
    jlog["pose_parent"] = pose_parent
    jlog["mixed_verts"] = mixed
    jlog["transition_zone"] = info["transition_zone"]
    jlog["centre_mm"] = info["centre_mm"]
    print("W17-TOOLS %s parent=%s child=%s mixed=%d" % (jname, wparent, wchild, mixed))
    # --- bend sign (ANATOMY GATE v2 — see measure_sign) ---
    axis, sign, dy, trials = measure_sign(child, jcfg["end"], jname,
                                          jcfg["full_bend"])
    jlog["sign_trials_dy_m"] = trials
    if sign is None:
        jlog["status"] = ("BLOCKED: sign probe found no +/-90 deg response on any "
                          "axis (end %s, need |dy|>0.03 m)" % jcfg["end"])
        print("W17-TOOLS %s BLOCKED sign" % jname)
        continue
    jlog["bend_axis"] = axis
    jlog["bend_sign"] = sign
    jlog["sign_end_dy_m"] = dy
    # --- Tool 1: inject preset + build set ---
    radius = max(60.0, min(150.0, round(info["transition_zone"]["radial_max_mm"] * 0.9, 1))) \
        if info["transition_zone"]["radial_max_mm"] else 120.0
    jlog["sculpt_radius_mm"] = radius
    preset_mod.PRESETS[jname] = {"category": jcfg["cat"], "name": jname,
                                 "joint": child, "axis": axis, "sign": sign,
                                 "stages_deg": jcfg["stages"],
                                 "keyed_start_deg": jcfg["keyed_start"],
                                 "notes": "W17 measured on %s" % MODEL}
    muted_t1 = ck._mute_shape_key_drivers(mesh, True)
    try:
        entries, reports = ck.build_corrective_set(
            mesh, arm, MODEL, jname, "L", sculpt_mode="test_push",
            sculpt_mm=8.0, sculpt_radius_mm=radius)
    except Exception as exc:
        ck._restore_driver_mute(muted_t1)
        jlog["status"] = "BLOCKED Tool 1: %s" % exc
        print("W17-TOOLS %s Tool1 BLOCKED: %s" % (jname, exc))
        continue
    ck._restore_driver_mute(muted_t1)
    for e in entries:
        if abs(e["inverse_residual_max_mm"] - e["skinning_model_error_mm"]) < 0.05:
            e["w17_note"] = ("residual == skinning-model error of this rig "
                             "(linear-blend model vs evaluated mesh), not a "
                             "sculpt-bake error; the key reproduces its "
                             "target to within the rig's own model error.")
    JCM_ENTRIES.extend(entries)
    jlog["tool1_entries"] = len(entries)
    jlog["tool1_max_residual_mm"] = max(e["inverse_residual_max_mm"] for e in entries)
    # --- driver ramp check at 5 deg samples (no popping) ---
    key_names = [e["morph"] for e in entries]
    max_step = 0.0
    for theta in range(0, jcfg["full_bend"] + 1, 5):
        saved = pose_child(child, axis, sign * theta)
        vals = {k: round(key_value(k), 4) for k in key_names}
        ck._restore_pose(arm, saved)
        if theta > 0:
            for k in key_names:
                max_step = max(max_step, abs(vals[k] - prev[k]))
        prev = vals
    jlog["driver_ramp_max_step_per_5deg"] = round(max_step, 4)
    jlog["driver_ramp_no_pop"] = max_step <= 0.34
    # --- Tool 1 cross-section: slab extents at full bend ---
    fb = sign * jcfg["full_bend"]
    slab = {}
    slab["rest"] = ck.joint_slab_extents(mesh, arm, child, normal_bone=pose_parent)
    saved = pose_child(child, axis, fb)
    muted = ck._mute_shape_key_drivers(mesh, True)
    for kb in mesh.data.shape_keys.key_blocks:
        kb.value = 0.0
    slab["bent_muted"] = ck.joint_slab_extents(mesh, arm, child, normal_bone=pose_parent)
    ck._restore_driver_mute(muted)
    slab["bent_live"] = ck.joint_slab_extents(mesh, arm, child, normal_bone=pose_parent)
    ck._restore_pose(arm, saved)
    jlog["slab_cross_section_mm"] = {k: {"forward_mm": round(v["forward_mm"], 2),
                                         "lateral_mm": round(v["lateral_mm"], 2),
                                         "count": v["count"]} for k, v in slab.items()}
    jlog["slab_front_restored_mm"] = round(slab["bent_live"]["forward_mm"] - slab["bent_muted"]["forward_mm"], 2)
    # --- Tool 3: inject fan preset + build ---
    jf.FAN_PRESETS[jname] = {"joint": jname, "parent": wparent, "child": wchild,
                             "axis": axis, "sign": sign,
                             "full_bend_deg": jcfg["full_bend"],
                             "slice_offset_mm": 0.0,
                             "notes": "W17 measured on %s" % MODEL}
    try:
        entry, rec = jf.build_fans(mesh, arm, MODEL, jname, "L")
    except Exception as exc:
        jlog["status"] = "BLOCKED Tool 3: %s" % exc
        print("W17-TOOLS %s Tool3 BLOCKED: %s" % (jname, exc))
        continue
    # The landed create_fan_driver hardcodes ROT_X; if this rig bends on
    # another axis, retarget the fan drivers' transform channel at runtime
    # (our driver file only — the landed toolkit is untouched).
    if axis != "X":
        fixed = 0
        for fan in entry["fan_bones"]:
            pb = arm.pose.bones.get(fan["name"])
            if pb is None:
                continue
            for fc in arm.animation_data.drivers:
                if fc.data_path.startswith('pose.bones["%s"].rotation_euler' % fan["name"]):
                    for var in fc.driver.variables:
                        for tgt in var.targets:
                            if tgt.transform_type == "ROT_X":
                                tgt.transform_type = "ROT_" + axis
                                fixed += 1
        jlog["fan_driver_axis_fix"] = {"axis": axis, "drivers_retargeted": fixed}
        print("W17-TOOLS %s fan drivers retargeted to ROT_%s (%d)" % (jname, axis, fixed))
    # --- Tool 3 volume test (apex slice-polygon, Adri acceptance) ---
    saved_all = jf.zero_all_pose(arm)
    try:
        rest = jf.measure_joint_volume(mesh, arm, entry, 0.0, plane="apex")
        on = jf.measure_joint_volume(mesh, arm, entry, fb, True,
                                     ref_ray_dists=rest["ray_star"]["dists_mm"], plane="apex")
        jf.set_fans_active(mesh, arm, rec, False)
        try:
            off = jf.measure_joint_volume(mesh, arm, entry, fb, False,
                                          ref_ray_dists=rest["ray_star"]["dists_mm"], plane="apex")
        finally:
            jf.set_fans_active(mesh, arm, rec, True)
    finally:
        jf.restore_all_pose(arm, saved_all)
    def prim(m):
        a = m["polygon"]["area_mm2"]
        return a
    rest_p, on_p, off_p = prim(rest), prim(on), prim(off)
    print("W17-TOOLS %s volume rest=%s on=%s off=%s closed_on=%s" % (
        jname, rest_p, on_p, off_p, on["polygon"].get("closed")))
    if rest_p is None or on_p is None or off_p is None:
        jlog["status"] = "BLOCKED Tool 3 volume: polygon area None (rest=%s on=%s off=%s)" % (rest_p, on_p, off_p)
        print("W17-TOOLS %s BLOCKED volume None" % jname)
        with open(os.path.join(OUT_DIR, "%s-tools.json" % MODEL), "w") as f:
            json.dump(LOG, f, indent=1)
        continue
    on_pct = round(100.0 * on_p / rest_p, 2) if rest_p else None
    off_pct = round(100.0 * off_p / rest_p, 2) if rest_p else None
    closer = (off_pct is None or abs(on_pct - 100.0) <= abs(off_pct - 100.0)) if on_pct is not None else False
    # --- volume sweep at 30/60/90 deg (fold-contamination curve: the
    # full-bend apex polygon can merge the folded tubes on some rigs) ---
    sweep = {}
    for ang in (30, 60, 90):
        a = sign * ang
        try:
            on_a = jf.measure_joint_volume(mesh, arm, entry, a, True,
                                           ref_ray_dists=rest["ray_star"]["dists_mm"], plane="apex")
            jf.set_fans_active(mesh, arm, rec, False)
            try:
                off_a = jf.measure_joint_volume(mesh, arm, entry, a, False,
                                                ref_ray_dists=rest["ray_star"]["dists_mm"], plane="apex")
            finally:
                jf.set_fans_active(mesh, arm, rec, True)
            sweep[str(a)] = {
                "poly_on_mm2": r1(on_a["polygon"]["area_mm2"]),
                "poly_off_mm2": r1(off_a["polygon"]["area_mm2"]),
                "poly_on_pct": (round(100.0 * on_a["polygon"]["area_mm2"] / rest_p, 2)
                                if on_a["polygon"]["area_mm2"] and rest_p else None),
                "poly_off_pct": (round(100.0 * off_a["polygon"]["area_mm2"] / rest_p, 2)
                                 if off_a["polygon"]["area_mm2"] and rest_p else None),
                "win_on_mm2": r1(on_a["ray_star"].get("area_winsorised_mm2")),
                "win_off_mm2": r1(off_a["ray_star"].get("area_winsorised_mm2"))}
        except Exception as exc:
            sweep[str(a)] = {"error": str(exc)}
    jlog["volume_sweep"] = sweep
    print("W17-TOOLS %s sweep: %s" % (jname, json.dumps(sweep)))
    entry["cross_section"] = {
        "plane": "apex", "metric": "slice_polygon",
        "rest_mm2": r1(rest_p), "bent_fans_off_mm2": r1(off_p),
        "bent_fans_on_mm2": r1(on_p),
        "bent_fans_on_pct_of_rest": on_pct, "bent_fans_off_pct_of_rest": off_pct,
        "closer_than_off": closer,
        "ray_star_rest_mm2": r1(rest["ray_star"]["area_mm2"]),
        "ray_star_bent_fans_on_mm2": r1(on["ray_star"]["area_mm2"]),
        "ray_star_bent_fans_off_mm2": r1(off["ray_star"]["area_mm2"]),
        "ray_star_winsorised_rest_mm2": r1(rest["ray_star"].get("area_winsorised_mm2")),
        "ray_star_winsorised_bent_fans_on_mm2": r1(on["ray_star"].get("area_winsorised_mm2")),
        "ray_star_winsorised_bent_fans_off_mm2": r1(off["ray_star"].get("area_winsorised_mm2")),
        "polygon_rest_mm2": r1(rest_p), "polygon_bent_fans_on_mm2": r1(on_p),
        "polygon_bent_fans_off_mm2": r1(off_p),
        "polygon_closed": bool(on["polygon"].get("closed", True)),
        "directions": {str(fb): {"plane": "apex", "primary_metric": "slice_polygon",
                                  "rest_primary_mm2": r1(rest_p),
                                  "on_primary_mm2": r1(on_p),
                                  "off_primary_mm2": r1(off_p),
                                  "on_pct_of_rest": on_pct, "off_pct_of_rest": off_pct,
                                  "closer_than_off": closer,
                                  "rest_ray_mm2": r1(rest["ray_star"]["area_mm2"]),
                                  "rest_ray_winsorised_mm2": r1(rest["ray_star"].get("area_winsorised_mm2")),
                                  "rest_poly_mm2": r1(rest_p),
                                  "on_ray_mm2": r1(on["ray_star"]["area_mm2"]),
                                  "off_ray_mm2": r1(off["ray_star"]["area_mm2"]),
                                  "on_ray_winsorised_mm2": r1(on["ray_star"].get("area_winsorised_mm2")),
                                  "off_ray_winsorised_mm2": r1(off["ray_star"].get("area_winsorised_mm2")),
                                  "on_capped_rays": on["ray_star"].get("capped_rays", []),
                                  "off_capped_rays": off["ray_star"].get("capped_rays", []),
                                  "on_poly_mm2": r1(on_p), "off_poly_mm2": r1(off_p),
                                  "poly_closed_on": bool(on["polygon"].get("closed", True)),
                                  "pass": bool(on_pct is not None and abs(on_pct - 100.0) <= 10.0 and closer)}}}
    entry["transition_zone"] = info["transition_zone"]
    FAN_ENTRIES.append(entry)
    jlog["tool3_fans"] = entry["fan_count"]
    jlog["tool3_on_pct_of_rest"] = on_pct
    jlog["tool3_off_pct_of_rest"] = off_pct
    jlog["tool3_pass"] = bool(on_pct is not None and abs(on_pct - 100.0) <= 10.0 and closer)
    jlog["status"] = "done"
    print("W17-TOOLS %s done: fans-on %.2f%% off %.2f%% pass=%s" % (jname, on_pct, off_pct, jlog["tool3_pass"]))
    # incremental save: a later joint's failure must not lose this one
    with open(os.path.join(OUT_DIR, "%s-jcm.json" % MODEL), "w") as f:
        json.dump({"schema": "jcm/v1", "model": MODEL, "armature": arm.name,
                   "mesh": mesh.name, "licence_note": LIC, "entries": JCM_ENTRIES}, f, indent=1)
    with open(os.path.join(OUT_DIR, "%s-fans.json" % MODEL), "w") as f:
        json.dump({"schema": "joints-fans/v1", "model": MODEL, "armature": arm.name,
                   "mesh": mesh.name, "licence_note": LICF, "entries": FAN_ENTRIES}, f, indent=1)
    with open(os.path.join(OUT_DIR, "%s-tools.json" % MODEL), "w") as f:
        json.dump(LOG, f, indent=1)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT_DIR, "%s-tools.blend" % MODEL))

# restore the as-found shape-key values (the saved .blend matches the import)
if sk is not None:
    for kb in sk.key_blocks:
        if kb.name in key_values:
            kb.value = key_values[kb.name]
    ck._update()
with open(os.path.join(OUT_DIR, "%s-jcm.json" % MODEL), "w") as f:
    json.dump({"schema": "jcm/v1", "model": MODEL, "armature": arm.name,
               "mesh": mesh.name, "licence_note": LIC, "entries": JCM_ENTRIES}, f, indent=1)
with open(os.path.join(OUT_DIR, "%s-fans.json" % MODEL), "w") as f:
    json.dump({"schema": "joints-fans/v1", "model": MODEL, "armature": arm.name,
               "mesh": mesh.name, "licence_note": LICF, "entries": FAN_ENTRIES}, f, indent=1)
with open(os.path.join(OUT_DIR, "%s-tools.json" % MODEL), "w") as f:
    json.dump(LOG, f, indent=1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT_DIR, "%s-tools.blend" % MODEL))
print("W17-TOOLS-DONE", MODEL, "jcm", len(JCM_ENTRIES), "fans", len(FAN_ENTRIES))
