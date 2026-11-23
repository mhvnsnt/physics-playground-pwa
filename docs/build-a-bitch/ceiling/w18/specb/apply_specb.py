"""L4c Spec B build — author anatomical corrective shape keys (specb/v1) on
Vielra + Mae Okyra, bake them into the meshes, export GLBs (workdir only),
write the jcm/v1 driver manifests.

Run inside Blender 5.2.3 headless:
  blender -b --factory-startup -noaudio --python apply_specb.py -- \\
      <model> <glb> <fans.json> <toolkit_dir> <workdir> [--resume]

model: vielra | mae-okyra.
Method: the Spec C toolkit (corrective_keys) does the capture (pose ->
inverse-skin bake -> verify) and the staged drivers; OUR original code
(sculpt_specb.py) supplies the anatomical sculpt displacement fields,
computed from the model's own measured joint data (W17 fans JSONs + live
mesh measurements at capture time). No paid-product deltas anywhere.

Measured facts that shape this build (pilots, 2026-11-17):
- Served GLBs carry nonzero default morph weights (Vielra 17, Mae 2);
  all non-Basis keys are zeroed before capture (residual 16.73mm -> 0.0004mm)
  and restored before export.
- Vielra: every Spec B driver works on the served GLB (Rigify DEF bones).
  Thigh-forward is -X (measured), not the toolkit preset's +X.
- Mae: the LEG does not bend by any single bone in the served GLB
  (FK c_leg_fk.l swings the foot 864mm while the shin stays 0.0mm;
  the shin is weighted to stretch/twist branches with no FK coupling;
  even the branch-root set gives only ~20% of a real bend).
  Mae B-1/B-2 are BLOCKED (recorded in the manifest with measurements);
  the W17 Mae knee JCMs are foot-swing captures, not knee correctives.
  Mae elbow/neck/shoulder drivers DO work and are built here.
- Drivers are created with the toolkit's staged F-curves (relative to rest).
"""

import json
import math
import os
import sys
import time

import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
MODEL = argv[0]
GLB_PATH = argv[1]
FANS_PATH = argv[2]
TOOLKIT_DIR = argv[3]
WORKDIR = argv[4]
RESUME = "--resume" in argv

sys.path.insert(0, os.path.dirname(os.path.abspath(TOOLKIT_DIR)))
sys.path.insert(0, os.path.join(WORKDIR, "build", "specb"))
import corrective_toolkit  # noqa: E402
from corrective_toolkit import corrective_keys as ck  # noqa: E402
from corrective_toolkit import jcm_manifest as jcm  # noqa: E402
from corrective_toolkit import layer_guard as lg  # noqa: E402
import sculpt_specb as sp  # noqa: E402

MM = 0.001
OUTDIR = os.path.join(WORKDIR, "build", "specb")
os.makedirs(OUTDIR, exist_ok=True)
LOG = []


def log(msg):
    print("SPECB", msg, flush=True)
    LOG.append(msg)


# ---------------------------------------------------------------- model config
if MODEL == "vielra":
    MESH_NAME = "body of elf"
    ARM_NAME = "rig.015"
    SIDE = ("L", "R")
    SIDE_SEP = "."
    LICENCE = ("vielra CC0 — derivative GLB may be staged. Spec B sculpts are "
               "our own original displacement fields from measured joint data.")
elif MODEL == "mae-okyra":
    MESH_NAME = "MaeOkyra_BaseModel"
    ARM_NAME = "rig"
    SIDE = ("l", "r")
    SIDE_SEP = "."
    LICENCE = ("mae-okyra CC BY-NC-ND 4.0 — derivative GLBs stay in the workdir, "
               "NEVER in the PR. Spec B sculpts are our own original fields.")
else:
    raise ValueError("unknown model %r" % MODEL)


def side_bone(template, side):
    return template.replace("{S}", side)


# ---------------------------------------------------------------- helpers
def tail_mesh(mesh_obj, arm_obj, bone_name):
    pb = arm_obj.pose.bones[bone_name]
    m = mesh_obj.matrix_world.inverted() @ arm_obj.matrix_world @ pb.matrix
    return m @ Vector((0.0, pb.bone.length, 0.0))


def pose_bone(arm_obj, bone, axis, angle_deg):
    """Pose one bone ABSOLUTE on one axis (toolkit style). Returns snapshot."""
    saved = ck._snapshot_pose(arm_obj, [bone])
    pb = arm_obj.pose.bones[bone]
    pb.rotation_mode = "XYZ"
    rot = [0.0, 0.0, 0.0]
    rot["XYZ".index(axis)] = math.radians(angle_deg)
    pb.rotation_euler = tuple(rot)
    ck._update()
    return saved


def region_displacement(mesh_obj, arm_obj, bone, axis, angle_deg, centre, radius):
    """(centroid_delta, max_delta, n) for evaluated verts near centre."""
    saved = ck._snapshot_pose(arm_obj, [bone])
    ck._update()
    before = ck.evaluated_positions(mesh_obj)
    pb = arm_obj.pose.bones[bone]
    pb.rotation_mode = "XYZ"
    rot = [0.0, 0.0, 0.0]
    rot["XYZ".index(axis)] = math.radians(angle_deg)
    pb.rotation_euler = tuple(rot)
    ck._update()
    after = ck.evaluated_positions(mesh_obj)
    ck._restore_pose(arm_obj, saved)
    sb = Vector((0.0, 0.0, 0.0))
    sa = Vector((0.0, 0.0, 0.0))
    mx = 0.0
    n = 0
    for b, a in zip(before, after):
        if (b - centre).length <= radius:
            sb += b
            sa += a
            n += 1
            d = (a - b).length
            if d > mx:
                mx = d
    if n == 0:
        return None, 0.0, 0
    return (sa - sb) / n, mx, n


def measure_radial_max(basis, centre, limb_dir, amin, amax, pct=0.95):
    """95th-percentile radial distance of basis verts in the axial window."""
    rs = []
    for b in basis:
        d = b - centre
        a = d.dot(limb_dir)
        if amin <= a <= amax:
            r = (d - limb_dir * a).length
            if r > 1e-6:
                rs.append(r)
    if not rs:
        return 0.1
    rs.sort()
    return rs[min(len(rs) - 1, int(pct * len(rs)))]


def lateral_dir(anterior):
    """Horizontal unit vector 90 deg from anterior (body-left)."""
    up = Vector((0.0, 0.0, 1.0))
    lat = up.cross(anterior)
    if lat.length < 1e-6:
        return Vector((1.0, 0.0, 0.0))
    return lat.normalized()

# ---------------------------------------------------------------- load + setup
with open(FANS_PATH) as f:
    fans = {e["joint"]: e for e in json.load(f)["entries"]}

BLEND_PATH = os.path.join(OUTDIR, "%s-specb.blend" % MODEL)
if RESUME and os.path.exists(BLEND_PATH):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    log("resumed from %s" % BLEND_PATH)
else:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=GLB_PATH)
mesh = bpy.data.objects[MESH_NAME]
arm = bpy.data.objects[ARM_NAME]
log("imported %s mesh=%s verts=%d keys=%d arm=%s bones=%d" % (
    MODEL, MESH_NAME, len(mesh.data.vertices),
    len(mesh.data.shape_keys.key_blocks) if mesh.data.shape_keys else 0,
    ARM_NAME, len(arm.data.bones)))

# snapshot + zero all non-Basis shape-key values (served defaults corrupt
# the inverse-skinning capture: residual 16.73mm -> 0.0004mm when zeroed)
saved_values = {}
if mesh.data.shape_keys:
    for kb in mesh.data.shape_keys.key_blocks:
        saved_values[kb.name] = kb.value
        if kb.name != "Basis":
            kb.value = 0.0
log("zeroed %d non-Basis key values (saved for restore before export)" %
    (len(saved_values) - (1 if "Basis" in saved_values else 0)))

basis = ck.basis_positions(mesh)

# ---- anterior (body-forward): TWO independent rigid measures.
# Method 1 (knee tail): the shin tail swings in the sagittal plane when
# the knee flexes (knee hinge axis is near-pure-lateral), so -horizontal
# tail displacement IS anterior. Method 2 (foot bone): the foot bone's
# head->tail direction is ankle->toes, i.e. forward; its horizontal part
# is anterior. The elbow-tail/centroid methods are contaminated by the
# elbow hinge tilt (Vielra elbow hinge has a 0.74 Z component) and by the
# hand's lateral offset — both measured 33-35 deg off. Trust, per model:
# Vielra -> knee tail (clean hinge); Mae -> foot bone (knee is unusable).
def _horiz_unit(v):
    h = Vector((v.x, v.y, 0.0))
    return h.normalized() if h.length > 1e-6 else None


def bone_tail_delta(mesh_obj, arm_obj, bone, axis, angle_deg):
    saved = ck._snapshot_pose(arm_obj, [bone])
    rest = tail_mesh(mesh_obj, arm_obj, bone)
    pb = arm_obj.pose.bones[bone]
    pb.rotation_mode = "XYZ"
    rot = [0.0, 0.0, 0.0]
    rot["XYZ".index(axis)] = math.radians(angle_deg)
    pb.rotation_euler = tuple(rot)
    ck._update()
    bent = tail_mesh(mesh_obj, arm_obj, bone)
    ck._restore_pose(arm_obj, saved)
    return bent - rest


elb = fans["elbow"]
elb_c = Vector(elb["centre_mm"]) * MM
elb_dir = Vector(elb["limb_dir"]).normalized()
if MODEL == "vielra":
    elbow_bone = "DEF-forearm.L"
    elbow_axis, elbow_sign = "X", 1
    foot_bone = "DEF-foot.L"
else:
    elbow_bone = "forearm.l"
    elbow_axis, elbow_sign = "Z", 1
    foot_bone = "foot.l"
kd = bone_tail_delta(mesh, arm, "DEF-shin.L" if MODEL == "vielra" else elbow_bone,
                     "X" if MODEL == "vielra" else elbow_axis,
                     60 if MODEL == "vielra" else elbow_sign * 45)
ant_tail = _horiz_unit(-kd) if MODEL == "vielra" else _horiz_unit(kd)
foot_dir = ck.bone_mesh_direction(mesh, arm, foot_bone)
ant_foot = _horiz_unit(foot_dir)
log("anterior candidates: tail=%s foot=%s" %
    (tuple(round(v, 3) for v in ant_tail) if ant_tail else None,
     tuple(round(v, 3) for v in ant_foot) if ant_foot else None))
if MODEL == "vielra":
    anterior = ant_tail
    check = ant_foot
else:
    anterior = ant_foot if ant_foot is not None else ant_tail
    check = ant_tail
if anterior is None:
    raise ValueError("could not measure anterior for %s" % MODEL)
dot = anterior.dot(check) if check is not None else 1.0
log("anterior adopted: %s (cross-check dot %.3f)" %
    (tuple(round(v, 3) for v in anterior), dot))
if dot < 0.7:
    log("WARNING: anterior cross-check dot %.3f < 0.7 — primary kept, "
        "verify in proof stills" % dot)
lat = lateral_dir(anterior)

# ---- covers for the clearance check (v1.3.0)
covers, cover_note = lg.resolve_cover_meshes(mesh, arm, None)
log("clearance covers: %s" % (", ".join(o.name for o in covers) if covers else
                              "none (%s)" % cover_note))

# ---- manifest
manifest_path = os.path.join(OUTDIR, "%s-specb.json" % MODEL)
if RESUME and os.path.exists(manifest_path):
    with open(manifest_path) as f:
        manifest = json.load(f)
    log("resuming from existing manifest (%d entries)" % len(manifest["entries"]))
else:
    manifest = jcm.new_manifest(MODEL, ARM_NAME, MESH_NAME,
                                licence_note="specb/v1 — " + LICENCE)
    manifest["spec"] = "NATIVE-PACKS-CLEAN-ROOM-SPEC.md §B (five categories B-1..B-5)"
    manifest["sculpt"] = ("anatomical volume-restoration sculpts from measured "
                          "joint data (fans centres/axes/transition zones + live "
                          "cross-section measurement); see build/specb/sculpt_specb.py")
    manifest["static"] = []
    manifest["blocked"] = []
    manifest["build"] = {"tool": "apply_specb.py (L4c)",
                         "toolkit": "corrective_keys capture + staged drivers",
                         "blender": ".".join(str(v) for v in bpy.app.version),
                         "source_glb": GLB_PATH}

have_keys = set()
if mesh.data.shape_keys:
    have_keys = set(kb.name for kb in mesh.data.shape_keys.key_blocks)
done_morphs = set(e["morph"] for e in manifest["entries"])
for s_entry in manifest["static"]:
    done_morphs.add(s_entry["morph"])


def build_driven(morph, category, cat_name, joint, axis, sign, stage, stages,
                 keyed_start, sculpt, sculpt_note, parent_bone=None):
    """Capture + driver + clearance + manifest entry for one driven key."""
    if morph in done_morphs:
        log("skip (done): %s" % morph)
        return None
    if morph in have_keys:
        raise ValueError("key %r already exists but is not in the manifest — "
                         "refusing to double-build" % morph)
    t0 = time.time()
    cap = ck.capture_corrective_on_axis(mesh, arm, joint, axis, sign * stage,
                                        morph, sculpt=sculpt)
    measured = None
    if parent_bone is None:
        pb = arm.data.bones[joint].parent
        parent_bone = pb.name if pb is not None else None
    if parent_bone is not None:
        saved = ck._snapshot_pose(arm, [joint])
        p = arm.pose.bones[joint]
        p.rotation_mode = "XYZ"
        rot = [0.0, 0.0, 0.0]
        rot["XYZ".index(axis)] = math.radians(sign * stage)
        p.rotation_euler = tuple(rot)
        ck._update()
        measured = ck.measure_joint_bend(arm, parent_bone, joint)
        ck._restore_pose(arm, saved)
    drv = ck.create_staged_driver(mesh, arm, morph, joint, axis, sign,
                                  stage, stages, keyed_start)
    # driver verification: value at rest 0, at stage 1
    v_rest = ck.driven_key_value(mesh, morph)
    saved = pose_bone(arm, joint, axis, sign * stage)
    v_stage = ck.driven_key_value(mesh, morph)
    ck._restore_pose(arm, saved)
    if covers:
        clearance = ck.clamp_key_to_outer_layer(
            mesh, arm, morph, joint, axis, sign, stage, covers, margin_mm=1.0)
    else:
        clearance = {"status": "not-run", "reason": cover_note, "key_name": morph,
                     "outer_meshes": [], "margin_mm": 1.0, "moved_verts": 0,
                     "at_risk_verts": 0, "clamped_verts": 0, "min_scale": 1.0}
    entry = {
        "morph": morph, "category": category, "category_name": cat_name,
        "driver_joint": joint, "driver_axis": axis, "driver_sign": sign,
        "stage_deg": stage, "stage_angles_deg": list(stages),
        "keyed_start_deg": keyed_start, "strength_default": 1.0,
        "measured_bend_deg": round(measured, 2) if measured is not None else None,
        "sculpt_notes": sculpt_note,
        "inverse_residual_max_mm": cap["verify_residual_max_mm"],
        "skinning_method": cap["skinning_method"],
        "skinning_model_error_mm": cap["skinning_model_error_mm"],
        "driver_check": {"value_at_rest": round(v_rest, 4),
                         "value_at_stage": round(v_stage, 4)},
        "clearance_check": clearance,
    }
    jcm.add_entry(manifest, entry)
    done_morphs.add(morph)
    have_keys.add(morph)
    log("built %s residual=%.4fmm driver rest=%.3f stage=%.3f %.1fs" %
        (morph, cap["verify_residual_max_mm"], v_rest, v_stage, time.time() - t0))
    return entry


def _retry_wall(fn, what):
    """Retry a disk write through the quota-wall flicker (EPERM).
    The wall flips up/down on a minutes scale; a save that lands during an
    up-flip raises RuntimeError/OSError. Retry every 30s for up to 120
    attempts (60 min) instead of dying mid-build (L4h: the Mae build died
    at 36/40 in checkpoint("mae-B5") on exactly this; a later run burned
    its 40-attempt budget on a 24-min up-stretch). Logs every retry."""
    for attempt in range(1, 121):
        try:
            return fn()
        except (RuntimeError, OSError) as e:
            log("wall-retry %s attempt %d/120: %s" % (what, attempt, e))
            time.sleep(30)
    raise RuntimeError("wall-retry %s: still failing after 120 attempts" % what)


def checkpoint(tag):
    """Save .blend + manifest after each category (resume point)."""
    jcm.validate_manifest(manifest)
    _retry_wall(lambda: bpy.ops.wm.save_as_mainfile(
        filepath=os.path.join(OUTDIR, "%s-specb.blend" % MODEL)),
        "save .blend %s" % tag)

    def _write_manifest():
        with open(manifest_path, "w") as f:
            json.dump(manifest, f, indent=1)
    _retry_wall(_write_manifest, "write manifest %s" % tag)
    log("checkpoint %s: %d entries, %d static" %
        (tag, len(manifest["entries"]), len(manifest["static"])))


def hinge_spec(centre, limb_dir, amin_mm, amax_mm, rmax_mm, stage, full,
               bulge_mm, crease_mm, bulge_dir, crease_dir, cap=12.0):
    return sp.hinge_restore_sculpt(
        basis, centre=centre, limb_dir=limb_dir, bulge_dir=bulge_dir,
        crease_dir=crease_dir, axial_min_mm=amin_mm, axial_max_mm=amax_mm,
        radial_max_mm=rmax_mm, stage_deg=stage, full_deg=full,
        bulge_mm=bulge_mm, crease_mm=crease_mm, cap_mm=cap, pull_in_mm=6.0)


def twist_spec(centre, long_dir, amin_mm, amax_mm, rmax_mm, stage, full, shear=2.5):
    return sp.twist_read_sculpt(
        basis, centre=centre, long_dir=long_dir, ref_dir=tuple(anterior),
        axial_min_mm=amin_mm, axial_max_mm=amax_mm, radial_max_mm=rmax_mm,
        stage_deg=stage, full_deg=full, shear_mm=shear)

# ---------------------------------------------------------------- direction gate
def verify_sign(joint, axis, sign, centre, radius, expect_dir, test_deg=30):
    """Pose the joint; return the sign whose distal region moves along
    expect_dir (unit). Flips the sign if the measured move is opposite.
    Anatomy gate: knee must fold posterior, elbow anterior, thigh forward.
    L4i fix: measure the joint bone TAIL displacement, not the mesh
    centroid near a probe centre. The old mesh probe returned dot 0.00
    for Mae's elbow (the distal verts near the probe centre are
    hand-weighted and barely move), so it defaulted to +1 — which flexes
    Mae's LEFT elbow backward (measured tail dot_ant -0.866) while +1 is
    correct for the right (+0.411). The bone tail always moves with the
    hinge, immune to skinning weights."""
    for s in (sign, -sign):
        saved = ck._snapshot_pose(arm, [joint])
        ck._update()
        pb = arm.pose.bones[joint]
        to_mesh = mesh.matrix_world.inverted() @ arm.matrix_world
        t0 = to_mesh @ pb.tail
        pb.rotation_mode = "XYZ"
        rot = [0.0, 0.0, 0.0]
        rot["XYZ".index(axis)] = math.radians(s * test_deg)
        pb.rotation_euler = tuple(rot)
        ck._update()
        t1 = to_mesh @ pb.tail
        ck._restore_pose(arm, saved)
        d = t1 - t0
        dot = d.normalized().dot(expect_dir) if d.length > 1e-6 else 0.0
        log("direction probe %s %s %+d: tail dot %.2f (|disp|=%.1fmm)" % (
            joint, axis, s * test_deg, dot, d.length * 1000.0))
        if dot > 0.5:
            return s, dot
    return sign, 0.0


def joint_parent(joint):
    pb = arm.data.bones.get(joint)
    return pb.parent.name if pb is not None and pb.parent is not None else None


# ---------------------------------------------------------------- plan: Vielra
def build_vielra():
    knee = fans["knee"]
    elb = fans["elbow"]
    kc = Vector(knee["centre_mm"]) * MM
    kdir = Vector(knee["limb_dir"]).normalized()
    ktz = knee["transition_zone"]
    ec = Vector(elb["centre_mm"]) * MM
    edir = Vector(elb["limb_dir"]).normalized()
    etz = elb["transition_zone"]

    # --- B-2 knee (both sides) ---
    for s in SIDE:
        joint = side_bone("DEF-shin.{S}", s)
        # side-specific joint centre + limb dir from the rig itself (the
        # fans values are L-side; the R limb dir is mirrored in X)
        chead = ck.bone_mesh_head(mesh, arm, joint)
        kdir_s = ck.bone_mesh_direction(mesh, arm, joint)
        if kdir_s.z > 0:
            kdir_s = -kdir_s
        if s == "L":
            log("knee limb-dir check: bone dir dot fans = %.3f" %
                kdir_s.dot(kdir))
        sgn, dot = verify_sign(joint, "X", 1, chead + kdir_s * 0.30, 0.12,
                               -anterior, test_deg=30)
        log("knee %s sign=%+d (posterior dot %.2f)" % (s, sgn, dot))
        for stage in (30, 60, 90, 120):
            morph = "vielra_DEF-shin.%s_knee_%d" % (s, stage)
            build_driven(morph, "B-2", "knee", joint, "X", sgn, stage,
                         [30, 60, 90, 120], 15,
                         hinge_spec(chead, kdir_s, ktz["axial_min_mm"],
                                    ktz["axial_max_mm"], ktz["radial_max_mm"],
                                    stage, 120, 8.0, 6.0, tuple(anterior),
                                    tuple(-anterior)),
                         "Spec B anatomical knee sculpt: volume restoration "
                         "toward rest cross-section (measured live) + patella "
                         "bulge + popliteal crease; supersedes W17 test push.",
                         parent_bone="DEF-thigh.%s.001" % s)
    checkpoint("vielra-B2")

    # --- B-3 elbow + carpal (both sides) ---
    for s in SIDE:
        joint = side_bone("DEF-forearm.{S}", s)
        ehead = ck.bone_mesh_head(mesh, arm, joint)
        edir_s = ck.bone_mesh_direction(mesh, arm, joint)
        if edir_s.z > 0:
            edir_s = -edir_s
        if s == "L":
            log("elbow limb-dir check: bone dir dot fans = %.3f" %
                edir_s.dot(edir))
        sgn, dot = verify_sign(joint, "X", 1, ehead + edir_s * 0.25, 0.12,
                               anterior, test_deg=45)
        log("elbow %s sign=%+d (anterior dot %.2f)" % (s, sgn, dot))
        for stage in (45, 90):
            morph = "vielra_DEF-forearm.%s_elbow_%d" % (s, stage)
            build_driven(morph, "B-3", "elbow", joint, "X", sgn, stage,
                         [45, 90], 0,
                         hinge_spec(ehead, edir_s, etz["axial_min_mm"],
                                    etz["axial_max_mm"], etz["radial_max_mm"],
                                    stage, 90, 6.0, 4.0, tuple(anterior),
                                    tuple(-anterior)),
                         "Spec B anatomical elbow sculpt: volume restoration "
                         "+ flexor-mass bulge + antecubital crease; "
                         "supersedes W17 test push.",
                         parent_bone="DEF-upper_arm.%s.001" % s)
        for stage in (30, 60):
            for dsgn, dname in ((1, "pos"), (-1, "neg")):
                morph = "vielra_DEF-forearm.%s_carpal_%s_%d" % (s, dname, stage)
                build_driven(morph, "B-3", "carpal", joint, "Y", dsgn, stage,
                             [30, 60], 0,
                             twist_spec(ehead, edir_s, etz["axial_min_mm"],
                                        etz["axial_max_mm"],
                                        etz["radial_max_mm"], stage, 60,
                                        shear=2.5 * dsgn),
                             "Spec B carpal/forearm-twist read: axial shear "
                             "around the forearm long axis (%s)." % dname,
                             parent_bone="DEF-upper_arm.%s.001" % s)
    checkpoint("vielra-B3")

    # --- B-1 thigh / buttock (both sides) ---
    for s in SIDE:
        th = side_bone("DEF-thigh.{S}", s)
        th_head = ck.bone_mesh_head(mesh, arm, th)
        th_dir = ck.bone_mesh_direction(mesh, arm, th)
        if th_dir.z > 0:
            th_dir = -th_dir
        th_len = arm.data.bones[th].length
        rmax = measure_radial_max(basis, th_head, th_dir, -0.05, th_len) * 1000.0
        sgn, dot = verify_sign(th, "X", -1, th_head + th_dir * th_len, 0.12,
                               anterior, test_deg=30)
        log("thigh %s sign=%+d (forward dot %.2f)" % (s, sgn, dot))
        for stage in (30, 60, 90):
            morph = "vielra_DEF-thigh.%s_thigh_buttock_%d" % (s, stage)
            build_driven(morph, "B-1", "thigh_buttock", th, "X", sgn, stage,
                         [30, 60, 90], 0,
                         hinge_spec(th_head, th_dir, -50, th_len * 1000.0,
                                    rmax, stage, 90, 6.0, 8.0, tuple(anterior),
                                    tuple(-anterior)),
                         "Spec B thigh/buttock on forward bend: thigh volume "
                         "restoration + quadriceps bulge + gluteal/hamstring "
                         "compression.",
                         parent_bone="DEF-pelvis.%s" % s)
        morph = "vielra_DEF-thigh.%s_buttock_compression_60" % s
        build_driven(morph, "B-1", "thigh_buttock", th, "X", sgn, 60,
                     [60], 0,
                     hinge_spec(th_head, th_dir, -50, th_len * 1000.0, rmax,
                                60, 90, 0.0, 10.0, None, tuple(-anterior)),
                     "Spec B buttock compression at 60 deg thigh-forward: "
                     "posterior compression only (no anterior bulge).",
                     parent_bone="DEF-pelvis.%s" % s)
        morph = "vielra_DEF-thigh.%s_pelvis_crease_30" % s
        build_driven(morph, "B-1", "thigh_buttock", th, "X", sgn, 30,
                     [30], 0,
                     hinge_spec(th_head, th_dir, -50, th_len * 1000.0, rmax,
                                30, 90, 0.0, 4.0, None, tuple(anterior)),
                     "Spec B pelvis (inguinal) crease at 30 deg thigh-forward.",
                     parent_bone="DEF-pelvis.%s" % s)
        for stage in (30, 60):
            for dsgn, dname in ((1, "pos"), (-1, "neg")):
                morph = "vielra_DEF-thigh.%s_hip_twist_%s_%d" % (s, dname, stage)
                build_driven(morph, "B-1", "thigh_buttock", th, "Y", dsgn,
                             stage, [30, 60], 0,
                             twist_spec(th_head, th_dir, -50,
                                        th_len * 1000.0, rmax, stage, 60,
                                        shear=3.0 * dsgn),
                             "Spec B multi-rotational hip-twist companion: "
                             "thigh twist read (%s)." % dname,
                             parent_bone="DEF-pelvis.%s" % s)
    checkpoint("vielra-B1")

    # --- B-4 neck (DEF-spine.004 carries the neck verts) ---
    neck_head = ck.bone_mesh_head(mesh, arm, "neck")
    neck_dir = ck.bone_mesh_direction(mesh, arm, "DEF-spine.004")
    if neck_dir.z < 0:
        neck_dir = -neck_dir
    nrmax = measure_radial_max(basis, neck_head, neck_dir, -0.03, 0.20) * 1000.0
    # up-down (X), two-sided
    for dsgn, dname in ((1, "pos"), (-1, "neg")):
        for stage in (15, 30):
            morph = "vielra_DEF-spine.004_neck_updown_%s_%d" % (dname, stage)
            bd = tuple(anterior) if dsgn > 0 else tuple(-anterior)
            cd2 = tuple(-anterior) if dsgn > 0 else tuple(anterior)
            build_driven(morph, "B-4", "neck", "DEF-spine.004", "X", dsgn,
                         stage, [15, 30], 0,
                         hinge_spec(neck_head, neck_dir, -30, 200, nrmax,
                                    stage, 30, 2.0, 2.0, bd, cd2, cap=6.0),
                         "Spec B neck up-down (%s): SCM/trapezius read." % dname)
    # side-side (Z): stretched side measured from the head tilt
    cd, mx, n = region_displacement(mesh, arm, "DEF-spine.004", "Z", 15,
                                    neck_head + Vector((0, 0, 0.15)), 0.15)
    tilt = Vector((cd.x, cd.y, 0.0)).normalized() if cd and cd.length > 1e-6 else lat
    for dsgn, dname in ((1, "pos"), (-1, "neg")):
        stretch = -tilt if dsgn > 0 else tilt
        for stage in (15, 30):
            morph = "vielra_DEF-spine.004_neck_sideside_%s_%d" % (dname, stage)
            build_driven(morph, "B-4", "neck", "DEF-spine.004", "Z", dsgn,
                         stage, [15, 30], 0,
                         hinge_spec(neck_head, neck_dir, -30, 200, nrmax,
                                    stage, 30, 2.0, 2.0, tuple(stretch),
                                    tuple(-stretch), cap=6.0),
                         "Spec B neck side-side (%s): stretched-side read." % dname)
    # twist (Y), two-sided
    for dsgn, dname in ((1, "pos"), (-1, "neg")):
        for stage in (15, 30):
            morph = "vielra_DEF-spine.004_neck_twist_%s_%d" % (dname, stage)
            build_driven(morph, "B-4", "neck", "DEF-spine.004", "Y", dsgn,
                         stage, [15, 30], 0,
                         twist_spec(neck_head, neck_dir, -30, 200, nrmax,
                                    stage, 30, shear=2.0 * dsgn),
                         "Spec B neck twist (%s): helical SCM read." % dname)
    checkpoint("vielra-B4")

    # --- B-5 scapula / armpit (both sides, single 30-deg stage, two-sided) ---
    for s in SIDE:
        sh = side_bone("DEF-shoulder.{S}", s)
        sh_head = ck.bone_mesh_head(mesh, arm, sh)
        ua = side_bone("DEF-upper_arm.{S}", s)
        ua_dir = ck.bone_mesh_direction(mesh, arm, ua)
        srmax = measure_radial_max(basis, sh_head, ua_dir, -0.08, 0.12) * 1000.0
        for axis, aname in (("X", "frontback"), ("Z", "updown"), ("Y", "twist")):
            for dsgn, dname in ((1, "pos"), (-1, "neg")):
                morph = "vielra_DEF-shoulder.%s_scapula_%s_%s_30" % (s, aname, dname)
                if axis == "Y":
                    sc = twist_spec(sh_head, ua_dir, -80, 120, srmax, 30, 30,
                                    shear=2.5 * dsgn)
                    note = ("Spec B scapula twist (%s): helical read." % dname)
                else:
                    sc = hinge_spec(sh_head, ua_dir, -80, 120, srmax, 30, 30,
                                    4.0, 3.0, tuple(-anterior), tuple(anterior),
                                    cap=6.0)
                    note = ("Spec B scapula %s (%s): scapular bulge + "
                            "armpit fold." % (aname, dname))
                build_driven(morph, "B-5", "scapula", sh, axis, dsgn, 30,
                             [30], 0, sc, note,
                             parent_bone="ORG-shoulder.%s" % s)
    checkpoint("vielra-B5")
    return {"neck_head": neck_head}


# ---------------------------------------------------------------- plan: Mae
def build_mae():
    elb = fans["elbow"]
    ec = Vector(elb["centre_mm"]) * MM
    edir = Vector(elb["limb_dir"]).normalized()
    etz = elb["transition_zone"]

    # BLOCKED: B-1 thigh + B-2 knee (measured, see manifest["blocked"])
    manifest["blocked"].append({
        "categories": ["B-1", "B-2"],
        "model": "mae-okyra",
        "reason": "No single driver bone bends Mae's leg in the served GLB: "
                  "posing c_leg_fk.l Z-60 swings the foot 864mm while the "
                  "shin bands (z 0.2-0.85) move 0.0mm; the shin is weighted "
                  "to stretch/twist branches (c_leg_twist_3.l 33.0, "
                  "c_leg_twist_2.l 14.8, c_leg_stretch.l 2.0) with no FK "
                  "coupling in the GLB or the W17 .blend (no constraints on "
                  "any leg bone). Even the branch-root set gives only ~20% "
                  "of a real bend. The W17 Mae knee JCMs are foot-swing "
                  "captures, not knee correctives.",
        "measurements": {
            "fk_z-60_foot_band_max_mm": 864.4,
            "fk_z-60_shin_bands_max_mm": 0.0,
            "branch_roots_z-60_shin_max_mm": 140.2,
            "true_60deg_bend_expected_mm": 250.0,
        },
        "unblock_path": "Rigging lane: restore the FK->stretch/twist leg "
                        "coupling in the served GLB (drivers or re-parented "
                        "hierarchy) so one driver rotation bends the shin; "
                        "then author B-1/B-2 from the real bend.",
    })
    log("Mae B-1/B-2 BLOCKED (recorded in manifest)")

    # --- B-3 elbow + carpal (both sides) ---
    for s in SIDE:
        joint = "forearm.%s" % s
        ehead = ck.bone_mesh_head(mesh, arm, joint)
        edir_s = ck.bone_mesh_direction(mesh, arm, joint)
        if edir_s.z > 0:
            edir_s = -edir_s
        if s == "l":
            log("mae elbow limb-dir check: bone dir dot fans = %.3f" %
                edir_s.dot(edir))
        sgn, dot = verify_sign(joint, "Z", 1, ehead + edir_s * 0.25, 0.12,
                               anterior, test_deg=45)
        log("mae elbow %s sign=%+d (anterior dot %.2f)" % (s, sgn, dot))
        for stage in (45, 90):
            morph = "mae-okyra_forearm.%s_elbow_%d" % (s, stage)
            build_driven(morph, "B-3", "elbow", joint, "Z", sgn, stage,
                         [45, 90], 0,
                         hinge_spec(ehead, edir_s, etz["axial_min_mm"],
                                    etz["axial_max_mm"], etz["radial_max_mm"],
                                    stage, 90, 6.0, 4.0, tuple(anterior),
                                    tuple(-anterior)),
                         "Spec B anatomical elbow sculpt: volume restoration "
                         "+ flexor-mass bulge + antecubital crease; "
                         "supersedes W17 test push.",
                         parent_bone="arm.%s" % s)
        tw = "c_forearm_twist.%s" % s
        for stage in (30, 60):
            for dsgn, dname in ((1, "pos"), (-1, "neg")):
                morph = "mae-okyra_c_forearm_twist.%s_carpal_%s_%d" % (s, dname, stage)
                build_driven(morph, "B-3", "carpal", tw, "Y", dsgn, stage,
                             [30, 60], 0,
                             twist_spec(ehead, edir_s, etz["axial_min_mm"],
                                        etz["axial_max_mm"],
                                        etz["radial_max_mm"], stage, 60,
                                        shear=2.5 * dsgn),
                             "Spec B carpal/forearm-twist read (%s)." % dname,
                             parent_bone="forearm_twt_offset.%s" % s)
    checkpoint("mae-B3")

    # --- B-4 neck (c_neck.x control) ---
    neck_head = ck.bone_mesh_head(mesh, arm, "neck.x")
    neck_dir = ck.bone_mesh_direction(mesh, arm, "neck.x")
    if neck_dir.z < 0:
        neck_dir = -neck_dir
    nrmax = measure_radial_max(basis, neck_head, neck_dir, -0.03, 0.20) * 1000.0
    for dsgn, dname in ((1, "pos"), (-1, "neg")):
        for stage in (15, 30):
            morph = "mae-okyra_c_neck.x_neck_updown_%s_%d" % (dname, stage)
            bd = tuple(anterior) if dsgn > 0 else tuple(-anterior)
            cd2 = tuple(-anterior) if dsgn > 0 else tuple(anterior)
            build_driven(morph, "B-4", "neck", "c_neck.x", "X", dsgn,
                         stage, [15, 30], 0,
                         hinge_spec(neck_head, neck_dir, -30, 200, nrmax,
                                    stage, 30, 2.0, 2.0, bd, cd2, cap=6.0),
                         "Spec B neck up-down (%s): SCM/trapezius read." % dname)
    cd, mx, n = region_displacement(mesh, arm, "c_neck.x", "Z", 15,
                                    neck_head + Vector((0, 0, 0.15)), 0.15)
    tilt = Vector((cd.x, cd.y, 0.0)).normalized() if cd and cd.length > 1e-6 else lat
    for dsgn, dname in ((1, "pos"), (-1, "neg")):
        stretch = -tilt if dsgn > 0 else tilt
        for stage in (15, 30):
            morph = "mae-okyra_c_neck.x_neck_sideside_%s_%d" % (dname, stage)
            build_driven(morph, "B-4", "neck", "c_neck.x", "Z", dsgn,
                         stage, [15, 30], 0,
                         hinge_spec(neck_head, neck_dir, -30, 200, nrmax,
                                    stage, 30, 2.0, 2.0, tuple(stretch),
                                    tuple(-stretch), cap=6.0),
                         "Spec B neck side-side (%s): stretched-side read." % dname)
    for dsgn, dname in ((1, "pos"), (-1, "neg")):
        for stage in (15, 30):
            morph = "mae-okyra_c_neck.x_neck_twist_%s_%d" % (dname, stage)
            build_driven(morph, "B-4", "neck", "c_neck.x", "Y", dsgn,
                         stage, [15, 30], 0,
                         twist_spec(neck_head, neck_dir, -30, 200, nrmax,
                                    stage, 30, shear=2.0 * dsgn),
                         "Spec B neck twist (%s): helical SCM read." % dname)
    checkpoint("mae-B4")

    # --- B-5 scapula / armpit (both sides) ---
    for s in SIDE:
        sh = "c_shoulder.%s" % s
        sh_head = ck.bone_mesh_head(mesh, arm, sh)
        ua_dir = ck.bone_mesh_direction(mesh, arm, "shoulder.%s" % s)
        srmax = measure_radial_max(basis, sh_head, ua_dir, -0.08, 0.12) * 1000.0
        for axis, aname in (("X", "frontback"), ("Z", "updown"), ("Y", "twist")):
            for dsgn, dname in ((1, "pos"), (-1, "neg")):
                morph = "mae-okyra_c_shoulder.%s_scapula_%s_%s_30" % (s, aname, dname)
                if axis == "Y":
                    sc = twist_spec(sh_head, ua_dir, -80, 120, srmax, 30, 30,
                                    shear=2.5 * dsgn)
                    note = ("Spec B scapula twist (%s): helical read." % dname)
                else:
                    sc = hinge_spec(sh_head, ua_dir, -80, 120, srmax, 30, 30,
                                    4.0, 3.0, tuple(-anterior), tuple(anterior),
                                    cap=6.0)
                    note = ("Spec B scapula %s (%s): scapular bulge + "
                            "armpit fold." % (aname, dname))
                build_driven(morph, "B-5", "scapula", sh, axis, dsgn, 30,
                             [30], 0, sc, note,
                             parent_bone="spine_04.x")
    checkpoint("mae-B5")
    return {"neck_head": neck_head}

# ---------------------------------------------------------------- static keys
def build_static(neck_head):
    """Manual corrections + centerline smoother + projection helper (no driver)."""
    if mesh.data.shape_keys is None:
        mesh.shape_key_add(name="Basis", from_mix=False)
    if MODEL == "vielra":
        thigh_bone = "DEF-thigh.%s"
        hip_of = lambda s: ck.bone_mesh_head(mesh, arm, thigh_bone % s)
        thigh_dir_of = lambda s: ck.bone_mesh_direction(mesh, arm, thigh_bone % s)
    else:
        thigh_bone = "c_thigh_stretch.%s"
        hip_of = lambda s: ck.bone_mesh_head(mesh, arm, thigh_bone % s)
        thigh_dir_of = lambda s: ck.bone_mesh_direction(mesh, arm, thigh_bone % s)

    for s in SIDE:
        side_sign = 1 if s in ("L", "l") else -1
        centre = hip_of(s)
        tdir = thigh_dir_of(s)
        if tdir.z > 0:
            tdir = -tdir
        inner_dir = -lat * side_sign  # toward the body midline

        def manual_fn(i, b, nrm, centre=centre, tdir=tdir,
                      inner_dir=inner_dir):
            d = b - centre
            a = d.dot(tdir)
            if a < -0.05 or a > 0.25:
                return Vector((0.0, 0.0, 0.0))
            rvec = d - tdir * a
            rho = rvec.length
            if rho < 1e-6:
                return Vector((0.0, 0.0, 0.0))
            u = rvec / rho
            w = sp.axial_window_weight(a, -0.05, 0.25)
            delta = Vector((0.0, 0.0, 0.0))
            f = u.dot(anterior)
            if f < -0.4:
                # gluteal-fold deepen: pull the posterior fold inward
                delta += -u * (0.003 * w * (-f))
            g = u.dot(inner_dir)
            if g > 0.6 and a > 0.05:
                # inner-thigh silhouette smooth: fill outward 2mm
                delta += u * (0.002 * w)
            return delta

        name = "%s_manual_hip_thigh_%s" % (MODEL, s)
        if name not in done_morphs and name not in have_keys:
            kn, mx, nm = sp.static_field_key(mesh, name, manual_fn)
            manifest["static"].append({
                "morph": kn, "category": "B-1", "category_name": "manual",
                "driver_joint": None, "driven": False,
                "strength_default": 1.0,
                "sculpt_notes": "Spec B manual hip/thigh correction "
                                "(Riley pattern: artist-dialled, non-driven): "
                                "gluteal-fold deepen + inner-thigh smooth.",
                "max_disp_mm": mx, "moved_verts": nm})
            done_morphs.add(kn)
            log("static %s max_disp=%.2fmm verts=%d" % (kn, mx, nm))

    # centerline smoother: 1mm flatten along the posterior midline
    nz = neck_head.z

    def centerline_fn(i, b, nrm, nz=nz):
        if abs(b.x) > 0.03 or b.z < nz - 0.55 or b.z > nz - 0.05:
            return Vector((0.0, 0.0, 0.0))
        if (b - neck_head).dot(anterior) >= -0.02:
            return Vector((0.0, 0.0, 0.0))
        return -nrm * 0.001

    name = "%s_centerline_smoother" % MODEL
    if name not in done_morphs and name not in have_keys:
        kn, mx, nm = sp.static_field_key(mesh, name, centerline_fn)
        manifest["static"].append({
            "morph": kn, "category": "B-1", "category_name": "centerline",
            "driver_joint": None, "driven": False, "strength_default": 1.0,
            "sculpt_notes": "Spec B centerline smoother (Riley pattern): "
                            "1mm posterior-midline flatten.",
            "max_disp_mm": mx, "moved_verts": nm})
        done_morphs.add(kn)
        log("static %s max_disp=%.2fmm verts=%d" % (kn, mx, nm))

    # projection / clothing helper: 2mm outward, dialled only when fitting
    def projection_fn(i, b, nrm, nz=nz):
        if b.z > nz + 0.05:
            return Vector((0.0, 0.0, 0.0))
        return nrm * 0.002

    name = "%s_projection_helper" % MODEL
    if name not in done_morphs and name not in have_keys:
        kn, mx, nm = sp.static_field_key(mesh, name, projection_fn)
        manifest["static"].append({
            "morph": kn, "category": "B-1", "category_name": "projection",
            "driver_joint": None, "driven": False, "strength_default": 0.0,
            "sculpt_notes": "Spec B projection/clothing helper (Riley "
                            "pattern): 2mm outward offset; default 0, "
                            "dialled up only when fitting clothes.",
            "max_disp_mm": mx, "moved_verts": nm})
        done_morphs.add(kn)
        log("static %s max_disp=%.2fmm verts=%d" % (kn, mx, nm))
    checkpoint("static")


# ---------------------------------------------------------------- main
def main():
    t_start = time.time()
    checkpoint("init")
    if MODEL == "vielra":
        info = build_vielra()
    else:
        info = build_mae()
    build_static(info["neck_head"])

    # restore served default morph weights, then export (workdir only)
    if mesh.data.shape_keys:
        for kb in mesh.data.shape_keys.key_blocks:
            if kb.name in saved_values:
                kb.value = saved_values[kb.name]
    for o in bpy.data.objects:
        o.select_set(False)
    mesh.select_set(True)
    bpy.context.view_layer.objects.active = mesh
    export_path = os.path.join(OUTDIR, "%s-specb.glb" % MODEL)

    def _export_glb():
        bpy.ops.export_scene.gltf(
            filepath=export_path, export_format="GLB", export_apply=False,
            export_morph=True, export_morph_normal=True, export_morph_tangent=False,
            export_skins=True, export_animations=False,
            export_cameras=False, export_lights=False)
    _retry_wall(_export_glb, "export GLB %s" % MODEL)
    log("exported %s (%d bytes)" % (export_path, os.path.getsize(export_path)))

    manifest["build"]["elapsed_s"] = round(time.time() - t_start, 1)
    manifest["build"]["export_glb"] = export_path
    manifest["build"]["export_bytes"] = os.path.getsize(export_path)
    manifest["counts"] = {}
    for e in manifest["entries"]:
        manifest["counts"][e["category"]] = manifest["counts"].get(e["category"], 0) + 1
    manifest["counts"]["static"] = len(manifest["static"])
    manifest["counts"]["total"] = len(manifest["entries"]) + len(manifest["static"])
    checkpoint("final")

    def _write_build_log():
        with open(os.path.join(OUTDIR, "%s-specb-build.log" % MODEL), "w") as f:
            f.write("\n".join(LOG) + "\n")
    _retry_wall(_write_build_log, "write build log %s" % MODEL)
    log("DONE %s: %d driven + %d static = %d morphs in %.1fs" % (
        MODEL, len(manifest["entries"]), len(manifest["static"]),
        manifest["counts"]["total"], time.time() - t_start))


main()
