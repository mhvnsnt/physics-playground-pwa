"""Tool 1 — corrective-shape-key tool (`corrective_keys`).

Original Blender code, written clean-room for the Build-A-Bitch line
(CEILING Phase 3, Spec C of the W18 clean-room spec).  The paid reference
(Auto-Rig Pro, $50 Full / $25 Lite, proprietary — methods reference only)
publicly does "corrective shape keys with a dedicated tool supporting IK-FK
bone chains" plus a "shape-key drivers creation tool".  This module is our
own implementation of that *capability* on Rigify + Blender's own systems:

1. Pose a joint to a stage angle.
2. Capture the deformed mesh state as a relative shape key.
3. Auto-create its driver from the driving joint's rotation (staged
   multi-key support per Spec B section B.2, keyed-start support per the
   BioGearZ3D pattern).

Capture method (ours — not the paid product's, which we never saw):
the evaluated (armature-deformed) posed mesh is read from the dependency
graph, optionally sculpted by the artist, then baked into a *relative*
shape key by per-vertex inverse linear-blend skinning::

    K = M^-1 (F - t),   M = sum_i w_i R_i,   t = sum_i w_i t_i

where ``R_i`` / ``t_i`` are the i-th bone's rest-to-pose transform in mesh
space and ``w_i`` the vertex's (normalised) deform weights.  The Armature
modifier on Adri's workhorse rig uses linear blending
(``use_deform_preserve_volume == False``), so this inverse is exact up to
float precision — the capture verifies itself by re-evaluating the mesh at
the stage angle with the key at 1.0 and reporting the residual against the
captured shape.  The skinning model (normalised vs raw weights) is
auto-validated against the evaluated armature-only pose before inverting,
and the choice is recorded in the capture report.

Driver shape (ours, from Spec B section B.2): one driver per stage key.
The driver variable is the driving joint's local rotation on its bend
axis (TRANSFORMS, LOCAL_SPACE).  The driver F-curve interpolates LINEAR
between the stage angles (in radians, signed by the bend direction), so
only the two adjacent stages are active at any angle — no popping.  Below
``keyed_start_deg`` every stage is 0.  Above the last stage the last key
holds at 1 (constant extrapolation).

What this module never does: it adds ONLY shape keys and drivers.  It never
adds, removes, renames, or re-parents a bone, never edits the base rig, and
restores the rest pose when it is done.  The no-clobber test proves that.

Licence / clean-room: original code under the repo's own terms.  No
Auto-Rig Pro code, UI layout, Smart bone-placement solver, preset rigs,
Remap implementation, X-Muscle integration, or secondary-controller layout
was copied — the public feature list is the whole of the reference.
"""

import math

import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

from . import jcm_manifest as jcm
from . import layer_guard as lg
from . import presets as preset_mod

TOOL_NAME = "corrective_keys"
ADDON_LABEL = "W18 Corrective Shape Keys (Tool 1)"


# --------------------------------------------------------------------------
# small helpers
# --------------------------------------------------------------------------

def _update():
    bpy.context.view_layer.update()


def basis_positions(mesh_obj):
    """Basis (rest) vertex positions, mesh object space, as Vectors."""
    n = len(mesh_obj.data.vertices)
    flat = [0.0] * (3 * n)
    mesh_obj.data.vertices.foreach_get("co", flat)
    return [Vector((flat[3 * i], flat[3 * i + 1], flat[3 * i + 2]))
            for i in range(n)]


def evaluated_positions(mesh_obj):
    """Depsgraph-evaluated vertex positions, mesh object space."""
    _update()
    dg = bpy.context.evaluated_depsgraph_get()
    ev = mesh_obj.evaluated_get(dg)
    n = len(ev.data.vertices)
    flat = [0.0] * (3 * n)
    ev.data.vertices.foreach_get("co", flat)
    return [Vector((flat[3 * i], flat[3 * i + 1], flat[3 * i + 2]))
            for i in range(n)]


def _flat(vectors):
    flat = [0.0] * (3 * len(vectors))
    for i, v in enumerate(vectors):
        flat[3 * i] = v.x
        flat[3 * i + 1] = v.y
        flat[3 * i + 2] = v.z
    return flat


def _snapshot_pose(arm_obj, bone_names):
    saved = {}
    for name in bone_names:
        pb = arm_obj.pose.bones.get(name)
        if pb is not None:
            saved[name] = (pb.rotation_mode,
                           tuple(pb.rotation_euler),
                           tuple(pb.rotation_quaternion))
    return saved


def _restore_pose(arm_obj, saved):
    for name, (mode, euler, quat) in saved.items():
        pb = arm_obj.pose.bones.get(name)
        if pb is not None:
            pb.rotation_mode = mode
            pb.rotation_euler = euler
            pb.rotation_quaternion = quat
    _update()


def pose_joint(arm_obj, bone_name, axis, angle_deg):
    """Pose one bone's local rotation on one axis (degrees, signed).

    Returns a restore-token (call :func:`restore_pose_token` with it).
    Raises ValueError if the bone does not exist.
    """
    pb = arm_obj.pose.bones.get(bone_name)
    if pb is None:
        raise ValueError("bone %r does not exist on armature %r"
                         % (bone_name, arm_obj.name))
    saved = _snapshot_pose(arm_obj, [bone_name])
    pb.rotation_mode = "XYZ"
    rot = [0.0, 0.0, 0.0]
    rot["XYZ".index(axis)] = math.radians(angle_deg)
    pb.rotation_euler = tuple(rot)
    _update()
    return saved


def restore_pose_token(arm_obj, token):
    _restore_pose(arm_obj, token)


def bone_world_head(arm_obj, bone_name):
    """Bone head position in world space."""
    pb = arm_obj.pose.bones[bone_name]
    return arm_obj.matrix_world @ pb.matrix.translation


def bone_mesh_head(mesh_obj, arm_obj, bone_name):
    """Bone head position in mesh object space."""
    return mesh_obj.matrix_world.inverted() @ bone_world_head(arm_obj, bone_name)


def bone_mesh_direction(mesh_obj, arm_obj, bone_name):
    """Bone local-Y direction in mesh object space (unit)."""
    pb = arm_obj.pose.bones[bone_name]
    m = mesh_obj.matrix_world.inverted() @ arm_obj.matrix_world @ pb.matrix
    return (m.to_quaternion() @ Vector((0.0, 1.0, 0.0))).normalized()


def measure_joint_bend(arm_obj, parent_bone, child_bone):
    """Inter-bone angle (degrees) between parent and child bone directions.

    0 deg = straight.  Measured in armature space from the pose matrices.
    """
    pa = arm_obj.pose.bones[parent_bone]
    ch = arm_obj.pose.bones[child_bone]
    _update()
    da = (arm_obj.matrix_world @ pa.matrix).to_quaternion() @ Vector((0.0, 1.0, 0.0))
    db = (arm_obj.matrix_world @ ch.matrix).to_quaternion() @ Vector((0.0, 1.0, 0.0))
    return math.degrees(da.normalized().angle(db.normalized()))


# --------------------------------------------------------------------------
# skinning model: per-vertex relative bone transforms + inverse
# --------------------------------------------------------------------------

def _deform_weights(mesh_obj, arm_obj):
    """Per-vertex [(bone_name, weight)] over deform groups only.

    Returns (per_vertex, bone_names).  Weights are left raw here;
    normalisation happens in the caller so both models can be compared.
    """
    bone_names = set(b.name for b in arm_obj.data.bones)
    groups = mesh_obj.vertex_groups
    index_to_bone = {}
    for i, vg in enumerate(groups):
        if vg.name in bone_names:
            index_to_bone[i] = vg.name
    per_vertex = []
    for v in mesh_obj.data.vertices:
        items = [(index_to_bone[g.group], g.weight)
                 for g in v.groups if g.group in index_to_bone and g.weight > 0.0]
        per_vertex.append(items)
    return per_vertex, bone_names


def _relative_bone_transforms(mesh_obj, arm_obj):
    """bone_name -> (R 3x3, t) rest-to-pose transform, mesh object space."""
    m_arm_to_mesh = mesh_obj.matrix_world.inverted() @ arm_obj.matrix_world
    out = {}
    for pb in arm_obj.pose.bones:
        rest = m_arm_to_mesh @ pb.bone.matrix_local
        pose = m_arm_to_mesh @ pb.matrix
        rel = pose @ rest.inverted()
        out[pb.name] = (rel.to_3x3(), rel.translation)
    return out


def _apply_skinning(basis, per_vertex, rel, normalise):
    """Predict posed positions from the linear-blend model. Returns Vectors."""
    out = []
    for i, base in enumerate(basis):
        items = per_vertex[i]
        if not items:
            out.append(base.copy())
            continue
        if normalise:
            total = sum(w for _, w in items)
            if total <= 0.0:
                out.append(base.copy())
                continue
            items = [(b, w / total) for b, w in items]
        m = Matrix(((0.0, 0.0, 0.0), (0.0, 0.0, 0.0), (0.0, 0.0, 0.0)))
        t = Vector((0.0, 0.0, 0.0))
        for bname, w in items:
            r, tb = rel[bname]
            m += r * w
            t += tb * w
        out.append(m @ base + t)
    return out


def validate_skinning_model(mesh_obj, arm_obj, basis, posed):
    """Pick normalised vs raw weights by agreement with the evaluated pose.

    Returns (method, max_error_mm).  ``method`` is 'normalised' or 'raw'.
    """
    per_vertex, _ = _deform_weights(mesh_obj, arm_obj)
    rel = _relative_bone_transforms(mesh_obj, arm_obj)
    best = None
    for normalise in (True, False):
        pred = _apply_skinning(basis, per_vertex, rel, normalise)
        err = max((p - q).length for p, q in zip(pred, posed))
        method = "normalised" if normalise else "raw"
        if best is None or err < best[1]:
            best = (method, err)
    return best[0], best[1] * 1000.0


def inverse_skin_positions(mesh_obj, arm_obj, basis, target, method="normalised"):
    """Bake target (posed-space) positions into pre-armature key positions.

    Returns (key_positions, stats) where stats records fallbacks.
    """
    per_vertex, _ = _deform_weights(mesh_obj, arm_obj)
    rel = _relative_bone_transforms(mesh_obj, arm_obj)
    normalise = (method == "normalised")
    key_positions = []
    fallbacks_unweighted = 0
    fallbacks_singular = 0
    for i, base in enumerate(basis):
        items = per_vertex[i]
        if not items:
            key_positions.append(target[i].copy())
            fallbacks_unweighted += 1
            continue
        if normalise:
            total = sum(w for _, w in items)
            if total <= 0.0:
                key_positions.append(target[i].copy())
                fallbacks_unweighted += 1
                continue
            items = [(b, w / total) for b, w in items]
        m = Matrix(((0.0, 0.0, 0.0), (0.0, 0.0, 0.0), (0.0, 0.0, 0.0)))
        t = Vector((0.0, 0.0, 0.0))
        for bname, w in items:
            r, tb = rel[bname]
            m += r * w
            t += tb * w
        det = m.determinant()
        if abs(det) < 1e-9:
            # Degenerate blend (opposing rotations cancel).  Fall back to
            # the naive delta; the capture verification reports it.
            key_positions.append(base + (target[i] - (m @ base + t)))
            fallbacks_singular += 1
            continue
        key_positions.append(m.inverted() @ (target[i] - t))
    stats = {
        "method": method,
        "fallbacks_unweighted": fallbacks_unweighted,
        "fallbacks_singular": fallbacks_singular,
    }
    return key_positions, stats


# --------------------------------------------------------------------------
# sculpt helpers (the artist's delta — the test uses a procedural stand-in)
# --------------------------------------------------------------------------

def bone_mesh_local_axis(mesh_obj, arm_obj, bone_name, axis="X"):
    """One of the bone's local axes, in mesh object space (unit)."""
    pb = arm_obj.pose.bones[bone_name]
    m = mesh_obj.matrix_world.inverted() @ arm_obj.matrix_world @ pb.matrix
    vec = {"X": Vector((1.0, 0.0, 0.0)),
           "Y": Vector((0.0, 1.0, 0.0)),
           "Z": Vector((0.0, 0.0, 1.0))}[axis]
    return (m.to_quaternion() @ vec).normalized()


def bone_world_direction(arm_obj, bone_name):
    """Bone local-Y direction in world space (unit)."""
    pb = arm_obj.pose.bones[bone_name]
    return ((arm_obj.matrix_world @ pb.matrix).to_quaternion()
            @ Vector((0.0, 1.0, 0.0))).normalized()


def test_push_sculpt(target, centre, axis, forward, radius_mm,
                     axial_radius_mm, push_mm):
    """Procedural TEST sculpt: push the front of the joint outward.

    ``target`` is the captured posed mesh (list of Vectors, mesh space).
    ``centre`` is the joint centre, ``axis`` the hinge axis, ``forward``
    the character's forward direction (all mesh space).  Vertices within
    ``radius_mm`` of the hinge axis are pushed along ``forward`` by up to
    ``push_mm``: full strength at the front of the joint (radial direction
    aligned with forward), fading to zero at the sides/back (facing^2) and
    fading along the limb away from the joint (smoothstep over
    ``axial_radius_mm``).  This stands in for an artist's sculpt in
    automated tests ONLY — it is labelled as such in the manifest, and the
    Spec B lane authors the real per-model sculpt.  Returns a new list.
    """
    radius = radius_mm / 1000.0
    axial_radius = axial_radius_mm / 1000.0
    push = push_mm / 1000.0
    fwd = forward.normalized()
    ax = axis.normalized()
    out = []
    for v in target:
        r = v - centre
        axial = r.dot(ax)
        radial = r - ax * axial
        radial_dist = radial.length
        if radial_dist >= radius or radial_dist < 1e-6:
            out.append(v.copy())
            continue
        facing = max(0.0, (radial / radial_dist).dot(fwd))
        if facing <= 0.0:
            out.append(v.copy())
            continue
        axial_fall = 1.0 - abs(axial) / axial_radius
        if axial_fall <= 0.0:
            out.append(v.copy())
            continue
        axial_fall = axial_fall * axial_fall * (3.0 - 2.0 * axial_fall)
        out.append(v + fwd * (push * facing * facing * axial_fall))
    return out


# --------------------------------------------------------------------------
# cross-section metric: ray star from the joint centre (proof overlay)
# --------------------------------------------------------------------------

RAY_STAR_DIRECTIONS = (
    ("front", (0.0, 1.0, 0.0)),
    ("back", (0.0, -1.0, 0.0)),
    ("lateral", (1.0, 0.0, 0.0)),
    ("medial", (-1.0, 0.0, 0.0)),
    ("front_up", (0.0, 0.70710678, 0.70710678)),
    ("front_down", (0.0, 0.70710678, -0.70710678)),
)


def joint_ray_star(mesh_obj, arm_obj, joint_bone):
    """Radial exit distances (mm) from the joint centre — a cross-section
    star, measured in WORLD space on the evaluated (posed) mesh.

    Rays are cast from the joint centre (inside the mesh) outward; each
    hit is the exit surface in that direction.  The ``front`` ray is the
    knee-front / patella distance: at 90 deg bend it collapses (Adri:
    76.7 mm at rest -> 62.9 mm bent, armature-only), and a corrective
    that restores front volume grows it back.  The lateral/medial rays are
    the control (a forward push leaves them ~unchanged).  Rays that run
    along the limb (up/down) are NOT cross-section and are not reported
    here.  Returns ``{name: distance_mm or None}``.
    """
    _update()
    dg = bpy.context.evaluated_depsgraph_get()
    ev = mesh_obj.evaluated_get(dg)
    centre_w = bone_world_head(arm_obj, joint_bone)
    centre_m = mesh_obj.matrix_world.inverted() @ centre_w
    to_mesh = mesh_obj.matrix_world.inverted().to_3x3()
    out = {}
    for name, d in RAY_STAR_DIRECTIONS:
        dm = (to_mesh @ Vector(d)).normalized()
        hit, loc, *_ = ev.ray_cast(centre_m, dm)
        out[name] = round((loc - centre_m).length * 1000.0, 2) if hit else None
    return out


# --------------------------------------------------------------------------
# cross-section proxy metric (knee-slab extents, for the proof overlay)
# --------------------------------------------------------------------------

def joint_slab_extents(mesh_obj, arm_obj, joint_bone, normal_bone=None,
                       slab_half_mm=20.0, offset_mm=0.0):
    """Front-back + lateral extents of the mesh slab around a joint centre.

    Computed in WORLD space.  The slice is the set of evaluated vertices
    within ``slab_half_mm`` of the plane through the slice centre whose
    normal is the ``normal_bone`` direction (the parent bone — e.g. the
    thigh for a knee slice, so the slice stays put while the shin bends —
    or the joint bone itself for a slice that travels with the bent
    segment), offset ``offset_mm`` along the normal from the joint head,
    restricted to the joint's own side of the body.  Extents are measured
    in mm along the character's forward (+Y world) and lateral (+X world)
    directions.  A corrective that restores front volume grows the
    front-back extent.  This is a slab-extent proxy, labelled as such —
    not a true cross-section area.
    """
    centre_w = bone_world_head(arm_obj, joint_bone)
    normal_w = bone_world_direction(arm_obj, normal_bone or joint_bone)
    centre_w = centre_w + normal_w * (offset_mm / 1000.0)
    half = slab_half_mm / 1000.0
    fwd = Vector((0.0, 1.0, 0.0))
    lat = Vector((1.0, 0.0, 0.0))
    side = 1.0 if centre_w.x >= 0.0 else -1.0
    pos = evaluated_positions(mesh_obj)
    mw = mesh_obj.matrix_world
    fwd_vals, lat_vals = [], []
    for v in pos:
        w = mw @ v
        if abs((w - centre_w).dot(normal_w)) > half:
            continue
        if (w.x * side) <= 0.02:
            continue
        fwd_vals.append((w - centre_w).dot(fwd))
        lat_vals.append((w - centre_w).dot(lat))
    if not fwd_vals:
        return {"count": 0, "forward_mm": 0.0, "lateral_mm": 0.0}
    return {
        "count": len(fwd_vals),
        "forward_mm": (max(fwd_vals) - min(fwd_vals)) * 1000.0,
        "lateral_mm": (max(lat_vals) - min(lat_vals)) * 1000.0,
    }


# --------------------------------------------------------------------------
# capture
# --------------------------------------------------------------------------

def _mute_shape_key_drivers(mesh_obj, mute):
    """Mute/unmute every driver on the mesh's shape keys. Returns prior states."""
    sk = mesh_obj.data.shape_keys
    states = []
    if sk is None or sk.animation_data is None:
        return states
    for fc in sk.animation_data.drivers:
        states.append((fc, fc.mute))
        fc.mute = mute
    _update()
    return states


def _restore_driver_mute(states):
    for fc, was_muted in states:
        fc.mute = was_muted
    _update()


def key_name_for(model, joint_bone, category_name, stage_deg):
    """Driver/key naming: <model>_<joint>_<category>_<stage> (Spec C.3)."""
    return "%s_%s_%s_%d" % (model, joint_bone, category_name, stage_deg)


def capture_corrective_on_axis(mesh_obj, arm_obj, joint_bone, axis,
                               stage_angle_deg, key_name, sculpt=None):
    """Capture the posed mesh state at a stage angle as a relative shape key.

    Method: pose the joint, read the evaluated (armature-deformed) mesh,
    optionally sculpt the target shape, bake it into a relative key by
    per-vertex inverse linear-blend skinning, restore the rest pose, and
    verify by re-posing with the key at 1.0 and comparing to the captured
    shape.  ``stage_angle_deg`` is the SIGNED driver rotation on ``axis``.
    ``sculpt`` is ``None`` or a callable ``(target, ctx) -> target``.
    Returns a report dict.  Raises ValueError on a missing bone / key clash.
    """
    if axis not in ("X", "Y", "Z"):
        raise ValueError("axis must be X/Y/Z, got %r" % axis)
    if arm_obj.pose.bones.get(joint_bone) is None:
        raise ValueError("bone %r does not exist on armature %r"
                         % (joint_bone, arm_obj.name))
    sk = mesh_obj.data.shape_keys
    if sk is not None and key_name in sk.key_blocks:
        raise ValueError("shape key %r already exists on %r"
                         % (key_name, mesh_obj.name))
    # Relative shape keys need a reference: the first capture creates the
    # Basis key (the rest shape) if the mesh has none.  Without this, the
    # first corrective would BECOME key_blocks[0] — the basis itself —
    # corrupting the rest shape and dropping out of the glTF export.
    if mesh_obj.data.shape_keys is None:
        mesh_obj.shape_key_add(name="Basis", from_mix=False)

    basis = basis_positions(mesh_obj)
    muted = _mute_shape_key_drivers(mesh_obj, True)
    try:
        # --- pose + read the armature-only deformed state (F0) ---
        saved = _snapshot_pose(arm_obj, [joint_bone])
        pb = arm_obj.pose.bones[joint_bone]
        pb.rotation_mode = "XYZ"
        rot = [0.0, 0.0, 0.0]
        rot["XYZ".index(axis)] = math.radians(stage_angle_deg)
        pb.rotation_euler = tuple(rot)
        _update()
        posed_only = evaluated_positions(mesh_obj)

        # --- validate the skinning model against the real deformation ---
        method, model_err_mm = validate_skinning_model(
            mesh_obj, arm_obj, basis, posed_only)

        # --- artist sculpt (or none): target shape F in posed space ---
        target = posed_only
        sculpt_label = "none"
        if sculpt is not None:
            ctx = {"mesh_obj": mesh_obj, "arm_obj": arm_obj,
                   "joint_bone": joint_bone, "axis": axis,
                   "stage_angle_deg": stage_angle_deg}
            target = sculpt(posed_only, ctx)
            sculpt_label = getattr(sculpt, "__name__", "callable")

        # --- bake into a relative shape key by inverse skinning ---
        key_pos, inv_stats = inverse_skin_positions(
            mesh_obj, arm_obj, basis, target, method=method)
        kb = mesh_obj.shape_key_add(name=key_name, from_mix=False)
        kb.data.foreach_set("co", _flat(key_pos))
        kb.slider_min = 0.0
        kb.slider_max = 1.0
        kb.value = 0.0

        # --- verify: pose + key at 1.0 must reproduce the captured shape ---
        kb.value = 1.0
        _update()
        check = evaluated_positions(mesh_obj)
        resid = max((c - t).length for c, t in zip(check, target))
        resid_rms = (sum((c - t).length ** 2
                         for c, t in zip(check, target)) / len(target)) ** 0.5
        kb.value = 0.0
        _restore_pose(arm_obj, saved)
    finally:
        _restore_driver_mute(muted)

    return {
        "key_name": key_name,
        "joint_bone": joint_bone,
        "axis": axis,
        "stage_angle_deg": stage_angle_deg,
        "skinning_method": method,
        "skinning_model_error_mm": round(model_err_mm, 6),
        "inverse_stats": inv_stats,
        "sculpt": sculpt_label,
        "verify_residual_max_mm": round(resid * 1000.0, 6),
        "verify_residual_rms_mm": round(resid_rms * 1000.0, 6),
    }


# --------------------------------------------------------------------------
# staged drivers
# --------------------------------------------------------------------------

def staged_driver_points(stage_deg, stage_angles_deg, keyed_start_deg, sign):
    """F-curve keyframe points (x = driver radians, y = key value).

    Semantics (Spec B section B.2): only the two adjacent stages are
    active at any angle; the first stage ramps from ``keyed_start_deg``;
    the last stage holds at 1 above its angle (constant extrapolation).
    Points are returned sorted by x ascending (required by Blender when
    the bend sign is negative).
    """
    stages = sorted(stage_angles_deg)
    pts = []
    idx = stages.index(stage_deg)
    if idx == 0:
        pts.append((math.radians(sign * keyed_start_deg), 0.0))
    else:
        pts.append((math.radians(sign * stages[idx - 1]), 0.0))
    pts.append((math.radians(sign * stage_deg), 1.0))
    if idx < len(stages) - 1:
        pts.append((math.radians(sign * stages[idx + 1]), 0.0))
    pts.sort(key=lambda p: p[0])
    return pts


def create_staged_driver(mesh_obj, arm_obj, key_name, joint_bone, axis, sign,
                         stage_deg, stage_angles_deg, keyed_start_deg):
    """Create (or replace) the staged driver on one corrective shape key.

    Driver variable: the joint's local rotation on ``axis`` (TRANSFORMS,
    LOCAL_SPACE, radians).  F-curve: LINEAR between the staged points.
    Returns a report dict.
    """
    if axis not in ("X", "Y", "Z"):
        raise ValueError("axis must be X/Y/Z, got %r" % axis)
    if arm_obj.pose.bones.get(joint_bone) is None:
        raise ValueError("bone %r does not exist on armature %r"
                         % (joint_bone, arm_obj.name))
    sk = mesh_obj.data.shape_keys
    if sk is None or key_name not in sk.key_blocks:
        raise ValueError("shape key %r does not exist on %r"
                         % (key_name, mesh_obj.name))
    kb = sk.key_blocks[key_name]
    try:
        kb.driver_remove("value")
    except (RuntimeError, TypeError):
        pass  # no driver yet — nothing to remove

    fcurve = kb.driver_add("value")
    drv = fcurve.driver
    drv.type = "SCRIPTED"
    var = drv.variables.new()
    var.name = "bend"
    var.type = "TRANSFORMS"
    tgt = var.targets[0]
    tgt.id = arm_obj
    tgt.bone_target = joint_bone
    tgt.transform_type = "ROT_" + axis
    tgt.transform_space = "LOCAL_SPACE"
    drv.expression = "bend"
    fcurve.extrapolation = "CONSTANT"

    points = staged_driver_points(stage_deg, stage_angles_deg,
                                  keyed_start_deg, sign)
    fcurve.keyframe_points.add(len(points))
    for kp, (x, y) in zip(fcurve.keyframe_points, points):
        kp.co = (x, y)
        kp.interpolation = "LINEAR"
    fcurve.update()
    _update()
    return {
        "key_name": key_name,
        "driver_joint": joint_bone,
        "driver_axis": axis,
        "driver_sign": sign,
        "stage_deg": stage_deg,
        "stage_angles_deg": sorted(stage_angles_deg),
        "keyed_start_deg": keyed_start_deg,
        "driver_points_rad": [[round(x, 6), y] for x, y in points],
    }


def driven_key_value(mesh_obj, key_name):
    """Current (driver-evaluated) value of a shape key after an update."""
    _update()
    return mesh_obj.data.shape_keys.key_blocks[key_name].value


# --------------------------------------------------------------------------
# build-time clearance check (v1.3.0 — Mae Okyra knee_120, PR #228)
# --------------------------------------------------------------------------

def _mute_one_key_driver(mesh_obj, key_name, mute):
    """Mute/unmute the driver of one shape key. Returns True if found."""
    sk = mesh_obj.data.shape_keys
    if sk is None or sk.animation_data is None:
        return False
    for fc in sk.animation_data.drivers:
        if fc.data_path == 'key_blocks["%s"].value' % key_name:
            fc.mute = mute
            _update()
            return True
    return False


def _signed_outer_distances(mesh_obj, outer_meshes, vert_idxs, near_mm=None):
    """Signed base->outer distance (mm) for the given base vert indices.

    Measured on the depsgraph-EVALUATED base mesh (current pose, keys
    as currently valued) against BVHs of the EVALUATED outer meshes
    (same pose).  Negative = the base vert is inside the outer layer
    (behind its outward-facing surface); positive = outside it.  The
    outer layer is what the camera sees — a base vert outside it, or
    within the margin of it, is a poke-through.

    When ``near_mm`` is given, only covers within that EUCLIDEAN
    distance of the vertex contribute, and the returned distance is
    the largest signed distance among THOSE (the base must clear every
    NEAR outer layer); a vertex with no cover within ``near_mm``
    returns None.  Without the filter the largest signed distance
    across ALL covers is returned — which a far-away cover dominates
    (v25 knee: the hair reads +400 mm and swamps the skirt's -2 mm),
    so the clamp must always pass ``near_mm``.
    """
    _update()
    dg = bpy.context.evaluated_depsgraph_get()
    ev_base = mesh_obj.evaluated_get(dg)
    me_base = ev_base.to_mesh()
    mw = mesh_obj.matrix_world
    bvhs = []
    for ob in outer_meshes:
        ev_ob = ob.evaluated_get(dg)
        me_ob = ev_ob.to_mesh()
        bvh = BVHTree.FromPolygons(
            [ob.matrix_world @ v.co for v in me_ob.vertices],
            [tuple(p.vertices) for p in me_ob.polygons])
        bvhs.append((ob, bvh, ev_ob, me_ob))
    out = {}
    try:
        for i in vert_idxs:
            bp = mw @ me_base.vertices[i].co
            best = None
            for _ob, bvh, _ev, _me in bvhs:
                loc, nrm, _pi, _d = bvh.find_nearest(bp)
                if loc is None:
                    continue
                if near_mm is not None and _d * 1000.0 > near_mm:
                    continue  # too far away to be the layer this pokes
                sd = (bp - Vector(loc)).dot(Vector(nrm)) * 1000.0
                if best is None or sd > best:
                    # nearest cover = the LEAST inside (most outside):
                    # the base must clear EVERY outer layer.
                    best = sd
            out[i] = best
    finally:
        ev_base.to_mesh_clear()
        for _ob, _bvh, ev_ob, me_ob in bvhs:
            ev_ob.to_mesh_clear()
    return out


def _min_euclid_to_covers(mesh_obj, outer_meshes, vert_idxs):
    """Minimum EUCLIDEAN base->cover distance (mm) over the given verts.

    Unlike the signed distance, this is a true proximity measure: the
    signed distance is the displacement ALONG the cover normal at the
    nearest point, so a vertex far away sideways can still read sd ~ 0
    (its displacement is perpendicular to the normal).  The proximity
    gate must use the Euclidean distance, or a far-away cover reads as
    "near".  Returns None when no cover yields a hit.
    """
    _update()
    dg = bpy.context.evaluated_depsgraph_get()
    ev_base = mesh_obj.evaluated_get(dg)
    me_base = ev_base.to_mesh()
    mw = mesh_obj.matrix_world
    bvhs = []
    for ob in outer_meshes:
        ev_ob = ob.evaluated_get(dg)
        me_ob = ev_ob.to_mesh()
        bvh = BVHTree.FromPolygons(
            [ob.matrix_world @ v.co for v in me_ob.vertices],
            [tuple(p.vertices) for p in me_ob.polygons])
        bvhs.append((ob, bvh, ev_ob, me_ob))
    best = None
    try:
        for i in vert_idxs:
            bp = mw @ me_base.vertices[i].co
            for _ob, bvh, _ev, _me in bvhs:
                loc, _nrm, _pi, d = bvh.find_nearest(bp)
                if loc is None or d is None:
                    continue
                dd = d * 1000.0
                if best is None or dd < best:
                    best = dd
    finally:
        ev_base.to_mesh_clear()
        for _ob, _bvh, ev_ob, me_ob in bvhs:
            ev_ob.to_mesh_clear()
    return best


def clamp_key_to_outer_layer(mesh_obj, arm_obj, key_name, joint_bone, axis,
                             sign, stage_angle_deg, outer_meshes,
                             margin_mm=1.0, max_iterations=3,
                             near_mm=20.0):
    """Clamp one corrective key's sculpt so the base stays inside its cover.

    Ports the Mae knee-patch lane's post-process clamp (PR #228,
    apply_key_clamp.py) into the toolkit as a BUILD-TIME check.  For
    each vertex the key moves: pose the joint to the stage angle with
    the key live (its driver must already exist — the caller creates it
    first), measure the signed base->outer distance; re-measure with
    the key muted + zeroed.  Where the live base is outside the outer
    layer or within ``margin_mm`` of it, scale that vertex's key offset
    by ``s = (clearance - margin_mm) / push`` (clamped [0, 1]), where
    ``clearance`` is the inside depth with the key off and ``push`` the
    key's outward movement.  The deformation is linear in the rest
    position, so scaling the rest-space offset scales the deformed push
    by exactly s — but the SIGNED DISTANCE to a curved cover is not
    linear in the offset (the nearest cover point moves), so the
    measure/scale step ITERATES (up to ``max_iterations``) until no
    vertex violates the margin or nothing changes.  The clamp aims
    0.05 mm inside the stated margin (``target_mm = margin_mm + 0.05``)
    so the final state clears the margin with room rather than landing
    exactly on the boundary where measurement noise flips the verdict.
    A vertex whose key-off position is already within the margin cannot
    be fixed by scaling the key — it is listed as unfixable (a
    base/cover clearance issue, not a key over-push) rather than
    silently passed.

    PROXIMITY GATE (v1.3.1 — v25 knee): the signed distance is only
    meaningful NEAR a cover surface.  Far from every cover it is just
    "distance to the closest thing in the scene" (v25's knee keys
    measured +367..+492 mm to the nearest auto-detected mesh — the
    hair and torso garments, nowhere near the knee) and the old code
    read that as "outside the cover" and scaled all four knee keys
    to ZERO.  The clamp therefore runs ONLY when at least one moved
    vertex is within ``near_mm`` (EUCLIDEAN distance — the signed
    distance can read ~0 for a far-away vertex whose displacement is
    perpendicular to the cover normal) of a cover surface; otherwise
    it reports not-run and leaves the key untouched.  AND the signed
    distance itself is measured only against covers within
    ``near_mm`` of each vertex: the old max-across-ALL-covers rule
    let a far cover (+400 mm hair) swamp a real near cover (the
    skirt at -2 mm), zeroing keys the gate had correctly let
    through — measured on v25's knee, where the Bottom skirt is
    0.3 mm from the knee verts while the hair is 450+ mm away.
    The key keeps its corrective purpose; only the overreach past the
    outer layer is trimmed.
    Returns a report dict.  Raises ValueError on a missing key/bone.
    """
    if axis not in ("X", "Y", "Z"):
        raise ValueError("axis must be X/Y/Z, got %r" % axis)
    if arm_obj.pose.bones.get(joint_bone) is None:
        raise ValueError("bone %r does not exist on armature %r"
                         % (joint_bone, arm_obj.name))
    sk = mesh_obj.data.shape_keys
    if sk is None or key_name not in sk.key_blocks:
        raise ValueError("shape key %r does not exist on %r"
                         % (key_name, mesh_obj.name))
    kb = sk.key_blocks[key_name]
    basis = sk.key_blocks["Basis"]
    # verts this key moves (> 0.1 mm offset from Basis)
    idxs = [v.index for v in mesh_obj.data.vertices
            if (Vector(kb.data[v.index].co)
                - Vector(basis.data[v.index].co)).length > 0.0001]
    saved = _snapshot_pose(arm_obj, [joint_bone])
    live_value = 0.0
    iterations = []
    total_clamped = {}
    try:
        pb = arm_obj.pose.bones[joint_bone]
        pb.rotation_mode = "XYZ"
        rot = [0.0, 0.0, 0.0]
        rot["XYZ".index(axis)] = math.radians(sign * stage_angle_deg)
        pb.rotation_euler = tuple(rot)
        _update()
        live_value = kb.value
        target_mm = margin_mm + 0.05  # numerical guard: aim inside the
        # stated margin so the final state clears it with room
        gate = None  # set when the proximity gate trips (key untouched)
        for _it in range(max_iterations):
            live = _signed_outer_distances(mesh_obj, outer_meshes, idxs, near_mm=near_mm)
            # mute the key driver + zero the value, re-measure
            _mute_one_key_driver(mesh_obj, key_name, True)
            kb.value = 0.0
            zeroed = _signed_outer_distances(mesh_obj, outer_meshes, idxs, near_mm=near_mm)
            _mute_one_key_driver(mesh_obj, key_name, False)
            _update()
            if _it == 0:
                # proximity gate: the signed distance is meaningless
                # far from every cover — use the EUCLIDEAN distance
                # (a far vertex can read sd ~ 0 when its displacement
                # is perpendicular to the cover normal).  Only run when
                # some moved vert is within near_mm of a cover surface.
                _min_euclid = _min_euclid_to_covers(mesh_obj, outer_meshes,
                                                    idxs)
                if _min_euclid is None or _min_euclid > near_mm:
                    gate = {"min_euclid_mm":
                            (round(_min_euclid, 3)
                             if _min_euclid is not None else None),
                            "near_mm": near_mm}
                    break
            scales = {}
            n_out = 0
            for i in idxs:
                lv = live.get(i)
                zv = zeroed.get(i)
                if lv is None or zv is None:
                    continue
                if lv > -target_mm:  # outside, or within the target
                    n_out += 1
                    push = lv - zv  # outward movement due to the key
                    clearance = -zv  # inside depth with the key off
                    if push > 1e-6:
                        s = (clearance - target_mm) / push
                    else:
                        s = 0.0
                    scales[i] = max(0.0, min(1.0, s))
            iterations.append({"at_risk_verts": n_out,
                               "clamped_verts": len(scales),
                               "min_scale": round(min(scales.values()), 3)
                               if scales else 1.0})
            if not scales:
                break
            for i, s in scales.items():
                if s < 1.0:
                    off = Vector(kb.data[i].co) - Vector(basis.data[i].co)
                    kb.data[i].co = Vector(basis.data[i].co) + off * s
                    total_clamped[i] = total_clamped.get(i, 1.0) * s
            # re-measure on the next iteration; stop when clean
        if gate is not None:
            # proximity gate tripped on iteration 0: no scales were
            # applied, the key is untouched — report not-run, not "ran"
            # (the finally block restores the pose on return)
            return {
                "key_name": key_name,
                "status": "not-run (no outer-layer mesh within %.1f mm "
                          "of this key's moved verts)" % near_mm,
                "outer_meshes": [o.name for o in outer_meshes],
                "margin_mm": margin_mm,
                "target_mm": target_mm,
                "near_mm": near_mm,
                "min_euclid_mm": gate["min_euclid_mm"],
                "live_key_value": round(live_value, 3),
                "moved_verts": len(idxs),
                "at_risk_verts": 0,
                "clamped_verts": 0,
                "min_scale": 1.0,
                "iterations": [],
                "final_violators": {},
                "scales": {},
            }
        # final live measurement (key live via its driver)
        _update()
        final_live = _signed_outer_distances(mesh_obj, outer_meshes, idxs, near_mm=near_mm)
        _mute_one_key_driver(mesh_obj, key_name, True)
        kb.value = 0.0
        final_zeroed = _signed_outer_distances(mesh_obj, outer_meshes, idxs, near_mm=near_mm)
        _mute_one_key_driver(mesh_obj, key_name, False)
        _update()
        violators = {}
        for i in idxs:
            lv = final_live.get(i)
            zv = final_zeroed.get(i)
            if lv is not None and lv > -margin_mm:
                violators[i] = {"live_mm": round(lv, 3),
                                "zeroed_mm": round(zv, 3)
                                if zv is not None else None,
                                "key_push_mm": (round(lv - zv, 3)
                                                if zv is not None else None)}
    finally:
        _restore_pose(arm_obj, saved)
    return {
        "key_name": key_name,
        "status": "ran",
        "outer_meshes": [o.name for o in outer_meshes],
        "margin_mm": margin_mm,
        "target_mm": target_mm,
        "live_key_value": round(live_value, 3),
        "moved_verts": len(idxs),
        "at_risk_verts": iterations[0]["at_risk_verts"] if iterations else 0,
        "clamped_verts": len(total_clamped),
        "min_scale": (round(min(total_clamped.values()), 3)
                      if total_clamped else 1.0),
        "iterations": iterations,
        "final_violators": violators,
        "scales": {str(i): round(s, 3) for i, s in total_clamped.items()
                   if s < 0.999},
    }


# --------------------------------------------------------------------------
# build a whole staged set from a preset (Tool 1's main entry point)
# --------------------------------------------------------------------------

def _knee_test_sculpt_factory(radius_mm, push_mm):
    """Procedural TEST sculpt for the knee/elbow proof joints.

    Pushes the front of the joint outward in the posed mesh.  Labelled a
    test sculpt everywhere it is recorded — the Spec B lane authors the
    real per-model sculpt.
    """
    def sculpt(target, ctx):
        mesh_obj = ctx["mesh_obj"]
        arm_obj = ctx["arm_obj"]
        centre = bone_mesh_head(mesh_obj, arm_obj, ctx["joint_bone"])
        axis = bone_mesh_local_axis(mesh_obj, arm_obj, ctx["joint_bone"],
                                    ctx["axis"])
        fwd = (mesh_obj.matrix_world.inverted().to_3x3()
               @ Vector((0.0, 1.0, 0.0))).normalized()
        return test_push_sculpt(target, centre, axis, fwd,
                                radius_mm, 80.0, push_mm)
    sculpt.__name__ = "test_push_sculpt_%dmm_r%dmm_axial80mm" % (push_mm,
                                                                radius_mm)
    return sculpt


def build_corrective_set(mesh_obj, arm_obj, model, preset_name, side="L",
                         sculpt_mode="test_push", sculpt_mm=8.0,
                         sculpt_radius_mm=120.0, manifest=None,
                         outer_meshes=None, clearance_margin_mm=1.0):
    """Build every stage key + driver for one preset, on one side.

    ``sculpt_mode``: ``"test_push"`` (procedural stand-in sculpt, recorded
    as such) or ``"none"`` (capture the armature-only shape — a no-op delta
    that still proves the machinery).  The artist's real sculpt is applied
    in the UI flow between Capture and Create Driver; this builder is the
    headless / batch path.

    CLEARANCE CHECK (v1.3.0 — Mae Okyra knee_120, PR #228): after each
    stage key's driver is created, the key's sculpt is clamped against
    the outer layers (see :func:`clamp_key_to_outer_layer`) so the base
    stays at least ``clearance_margin_mm`` inside the outermost cover
    at that stage angle.  ``outer_meshes``: None = auto-detect siblings
    on the same armature, [] = check explicitly disabled.  With no outer
    meshes the check is recorded as not-run — never silent.  Each
    manifest entry carries its ``clearance_check`` report.

    Returns (entries, reports): manifest entries + per-stage reports.
    Raises ValueError if the preset's joint does not exist on the rig.
    """
    preset = preset_mod.resolve_preset(preset_name, side)
    joint = preset["joint"]
    if arm_obj.pose.bones.get(joint) is None:
        raise ValueError("preset %r needs bone %r, which does not exist on "
                         "armature %r" % (preset_name, joint, arm_obj.name))
    axis = preset["axis"]
    sign = preset["sign"]
    stages = preset["stages_deg"]
    keyed_start = preset["keyed_start_deg"]

    # --- outer layers for the build-time clearance check (once) ---
    covers, cover_note = lg.resolve_cover_meshes(mesh_obj, arm_obj,
                                                 outer_meshes)
    clearance_note = (("ran against %s" % ", ".join(o.name for o in covers))
                      if covers else
                      ("not-run (no outer-layer meshes — %s)"
                       % cover_note))

    sculpt = None
    sculpt_notes = "none — captured armature-only shape (no sculpt applied)"
    if sculpt_mode == "test_push":
        sculpt = _knee_test_sculpt_factory(sculpt_radius_mm, sculpt_mm)
        sculpt_notes = ("PROCEDURAL TEST SCULPT — front-of-joint push "
                        "<=%g mm, hinge-axis radius %g mm, axial falloff "
                        "80 mm. NOT an anatomical sculpt; the Spec B lane "
                        "authors the real per-model sculpt."
                        % (sculpt_mm, sculpt_radius_mm))
    elif sculpt_mode != "none":
        raise ValueError("sculpt_mode must be 'test_push' or 'none', got %r"
                         % sculpt_mode)

    entries = []
    reports = []
    parent = arm_obj.pose.bones[joint].bone.parent
    for stage in stages:
        key_name = key_name_for(model, joint, preset["name"], stage)
        signed = sign * stage
        cap = capture_corrective_on_axis(
            mesh_obj, arm_obj, joint, axis, signed, key_name, sculpt=sculpt)
        # measured inter-bone bend at this stage (pose still rest here, so
        # re-pose briefly to measure, then restore)
        saved = _snapshot_pose(arm_obj, [joint])
        pb = arm_obj.pose.bones[joint]
        pb.rotation_mode = "XYZ"
        rot = [0.0, 0.0, 0.0]
        rot["XYZ".index(axis)] = math.radians(signed)
        pb.rotation_euler = tuple(rot)
        _update()
        measured = None
        if parent is not None:
            measured = measure_joint_bend(arm_obj, parent.name, joint)
        _restore_pose(arm_obj, saved)
        drv = create_staged_driver(
            mesh_obj, arm_obj, key_name, joint, axis, sign,
            stage, stages, keyed_start)
        # --- build-time clearance check (v1.3.0): clamp the key's sculpt
        # against the outer layers at this stage angle, so the base never
        # ships poking past its cover.  Runs after the driver exists, so
        # the live measurement sees the key at 1.0 via its own driver.
        if covers:
            clearance = clamp_key_to_outer_layer(
                mesh_obj, arm_obj, key_name, joint, axis, sign, stage,
                covers, margin_mm=clearance_margin_mm)
        else:
            clearance = {"status": "not-run",
                         "reason": clearance_note,
                         "key_name": key_name,
                         "outer_meshes": [],
                         "margin_mm": clearance_margin_mm,
                         "moved_verts": 0, "at_risk_verts": 0,
                         "clamped_verts": 0, "min_scale": 1.0}
        entry = {
            "morph": key_name,
            "category": preset["category"],
            "category_name": preset["name"],
            "driver_joint": joint,
            "driver_axis": axis,
            "driver_sign": sign,
            "stage_deg": stage,
            "stage_angles_deg": stages,
            "keyed_start_deg": keyed_start,
            "strength_default": 1.0,
            "measured_bend_deg": (round(measured, 2)
                                  if measured is not None else None),
            "sculpt_notes": sculpt_notes,
            "inverse_residual_max_mm": cap["verify_residual_max_mm"],
            "skinning_method": cap["skinning_method"],
            "skinning_model_error_mm": cap["skinning_model_error_mm"],
            "clearance_check": clearance,
        }
        if manifest is not None:
            jcm.add_entry(manifest, entry)
        entries.append(entry)
        reports.append({"capture": cap, "driver": drv, "entry": entry,
                        "clearance": clearance})
    return entries, reports


# --------------------------------------------------------------------------
# operators + panel (thin wrappers over the core above)
# --------------------------------------------------------------------------

class W18_OT_capture_corrective(bpy.types.Operator):
    """Capture the posed mesh state as a relative corrective shape key"""
    bl_idname = "w18.capture_corrective"
    bl_label = "Capture Corrective"
    bl_options = {"REGISTER", "UNDO"}

    mesh_name: bpy.props.StringProperty(name="Mesh", default="Adri Mesh")
    armature_name: bpy.props.StringProperty(name="Armature", default="Adri Rig")
    joint_bone: bpy.props.StringProperty(name="Joint Bone", default="DEF-shin.L")
    axis: bpy.props.EnumProperty(
        name="Axis",
        items=[("X", "X", "Local X (bend)"),
               ("Y", "Y", "Local Y (twist)"),
               ("Z", "Z", "Local Z (side)")],
        default="X")
    stage_angle: bpy.props.FloatProperty(
        name="Stage Angle (deg, signed)", default=-90.0)
    key_name: bpy.props.StringProperty(
        name="Key Name", default="adri_DEF-shin.L_knee_90")
    sculpt_mode: bpy.props.EnumProperty(
        name="Sculpt",
        items=[("none", "None (capture as posed)", ""),
               ("test_push", "Test push (procedural stand-in)", "")],
        default="none")
    sculpt_mm: bpy.props.FloatProperty(name="Test Push (mm)", default=8.0)

    def execute(self, context):
        mesh_obj = bpy.data.objects.get(self.mesh_name)
        arm_obj = bpy.data.objects.get(self.armature_name)
        if mesh_obj is None or arm_obj is None:
            self.report({"ERROR"}, "mesh or armature not found")
            return {"CANCELLED"}
        sculpt = None
        if self.sculpt_mode == "test_push":
            sculpt = _knee_test_sculpt_factory(120.0, self.sculpt_mm)
        try:
            report = capture_corrective_on_axis(
                mesh_obj, arm_obj, self.joint_bone, self.axis,
                self.stage_angle, self.key_name, sculpt=sculpt)
        except ValueError as exc:
            self.report({"ERROR"}, str(exc))
            return {"CANCELLED"}
        self.report({"INFO"},
                    "captured %s residual %.4f mm"
                    % (self.key_name, report["verify_residual_max_mm"]))
        return {"FINISHED"}


class W18_OT_create_driver(bpy.types.Operator):
    """Create the staged driver for a corrective shape key"""
    bl_idname = "w18.create_driver"
    bl_label = "Create Driver"
    bl_options = {"REGISTER", "UNDO"}

    mesh_name: bpy.props.StringProperty(name="Mesh", default="Adri Mesh")
    armature_name: bpy.props.StringProperty(name="Armature", default="Adri Rig")
    key_name: bpy.props.StringProperty(
        name="Key Name", default="adri_DEF-shin.L_knee_90")
    joint_bone: bpy.props.StringProperty(name="Joint Bone", default="DEF-shin.L")
    axis: bpy.props.EnumProperty(
        name="Axis",
        items=[("X", "X", "Local X (bend)"),
               ("Y", "Y", "Local Y (twist)"),
               ("Z", "Z", "Local Z (side)")],
        default="X")
    sign: bpy.props.FloatProperty(name="Bend Sign (+1/-1)", default=-1.0)
    stage_deg: bpy.props.FloatProperty(name="Stage (deg)", default=90.0)
    stage_angles: bpy.props.StringProperty(
        name="Stage Table (deg, comma-sep)", default="30,60,90,120")
    keyed_start: bpy.props.FloatProperty(name="Keyed Start (deg)", default=15.0)

    def execute(self, context):
        mesh_obj = bpy.data.objects.get(self.mesh_name)
        arm_obj = bpy.data.objects.get(self.armature_name)
        if mesh_obj is None or arm_obj is None:
            self.report({"ERROR"}, "mesh or armature not found")
            return {"CANCELLED"}
        try:
            stages = [float(s) for s in self.stage_angles.split(",")]
            create_staged_driver(
                mesh_obj, arm_obj, self.key_name, self.joint_bone, self.axis,
                int(self.sign), self.stage_deg, stages, self.keyed_start)
        except (ValueError, RuntimeError) as exc:
            self.report({"ERROR"}, str(exc))
            return {"CANCELLED"}
        self.report({"INFO"}, "driver created on %s" % self.key_name)
        return {"FINISHED"}


class W18_OT_build_corrective_set(bpy.types.Operator):
    """Build every stage key + driver for one Spec B preset"""
    bl_idname = "w18.build_corrective_set"
    bl_label = "Build Corrective Set (Preset)"
    bl_options = {"REGISTER", "UNDO"}

    mesh_name: bpy.props.StringProperty(name="Mesh", default="Adri Mesh")
    armature_name: bpy.props.StringProperty(name="Armature", default="Adri Rig")
    model: bpy.props.StringProperty(name="Model", default="adri")
    preset: bpy.props.EnumProperty(
        name="Preset (Spec B category)",
        items=[(k, k, v["notes"]) for k, v in preset_mod.PRESETS.items()],
        default="knee")
    side: bpy.props.EnumProperty(
        name="Side",
        items=[("L", "Left", ""), ("R", "Right", "")],
        default="L")
    sculpt_mode: bpy.props.EnumProperty(
        name="Sculpt",
        items=[("test_push", "Test push (procedural stand-in)", ""),
               ("none", "None (capture as posed)", "")],
        default="test_push")
    sculpt_mm: bpy.props.FloatProperty(name="Test Push (mm)", default=8.0)
    clearance_margin: bpy.props.FloatProperty(
        name="Clearance Margin (mm)", default=1.0,
        description="Build-time JCM clearance check: the base must stay "
                    "at least this far inside its outer layers at each "
                    "stage angle (v1.3.0 — auto-detected sibling meshes "
                    "are the covers; single-layer models record not-run)")
    manifest_path: bpy.props.StringProperty(
        name="Manifest Path (jcm/v1, optional)",
        default="",
        description="If set, the staged set is appended to this jcm/v1 "
                    "manifest (created if missing)")

    def execute(self, context):
        mesh_obj = bpy.data.objects.get(self.mesh_name)
        arm_obj = bpy.data.objects.get(self.armature_name)
        if mesh_obj is None or arm_obj is None:
            self.report({"ERROR"}, "mesh or armature not found")
            return {"CANCELLED"}
        manifest = None
        if self.manifest_path:
            import os
            from . import jcm_manifest as jcm
            if os.path.exists(self.manifest_path):
                manifest = jcm.load_manifest(self.manifest_path)
            else:
                manifest = jcm.new_manifest(
                    self.model, self.armature_name, self.mesh_name,
                    licence_note="jcm/v1 — original measurements on our own "
                    "models; Spec B categories + staged/keyed driver ideas "
                    "are public behaviour of the paid reference "
                    "(methods reference only).")
        try:
            entries, _ = build_corrective_set(
                mesh_obj, arm_obj, self.model, self.preset, self.side,
                sculpt_mode=self.sculpt_mode, sculpt_mm=self.sculpt_mm,
                manifest=manifest,
                clearance_margin_mm=self.clearance_margin)
        except (ValueError, KeyError) as exc:
            self.report({"ERROR"}, str(exc))
            return {"CANCELLED"}
        if manifest is not None:
            from . import jcm_manifest as jcm
            jcm.save_manifest(manifest, self.manifest_path)
        self.report({"INFO"}, "built %d keys for preset %s (%s)"
                    % (len(entries), self.preset, self.side))
        return {"FINISHED"}


class W18_PT_corrective_toolkit(bpy.types.Panel):
    """Sidebar panel: pose a joint, capture, sculpt, drive."""
    bl_label = "W18 Correctives (Tool 1)"
    bl_idname = "W18_PT_corrective_toolkit"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "W18 Correctives"

    def draw(self, context):
        layout = self.layout
        layout.label(text="Corrective shape keys — Tool 1")
        layout.label(text="Presets fill in the driver shape only;")
        layout.label(text="the sculpted delta is always yours.")
        op = layout.operator("w18.build_corrective_set",
                             text="Build Set From Preset")
        op.mesh_name = "Adri Mesh"
        op.armature_name = "Adri Rig"
        layout.separator()
        layout.label(text="Single key:")
        layout.operator("w18.capture_corrective", text="1. Capture Corrective")
        layout.operator("w18.create_driver", text="2. Create Driver")


_CLASSES = (
    W18_OT_capture_corrective,
    W18_OT_create_driver,
    W18_OT_build_corrective_set,
    W18_PT_corrective_toolkit,
)


def register():
    for cls in _CLASSES:
        bpy.utils.register_class(cls)


def unregister():
    for cls in reversed(_CLASSES):
        bpy.utils.unregister_class(cls)
