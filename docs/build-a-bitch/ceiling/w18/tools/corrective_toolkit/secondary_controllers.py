"""Tool 2 — secondary-controller tool (`secondary_controllers`).

Original Blender code, written clean-room for the Build-A-Bitch line
(CEILING Phase 3, Spec C of the W18 clean-room spec).  The paid reference
(Auto-Rig Pro, $50 Full / $25 Lite, proprietary — methods reference only)
publicly offers "Secondary Controllers: offer a unique control over the
pose... dedicated to fine pose sculpting, cartoon effects, bending,
stretching. Three deformations mode in option: Twist (exportable to Fbx
and bendy-bones based), Additive (exportable to FBX), Bendy-Bones
(Blender only). Just use them instead of corrective shape keys, or as a
complement."  This module is our own implementation of that *capability*
on Rigify + Blender's own systems.  No ARP code, UI layout, solver,
preset rig, Remap, X-Muscle, or secondary-controller layout was copied —
the public feature list is the whole of the reference.

What a secondary controller is (ours)
--------------------------------------
One joint gets 4 controller bones = 2 twist segments per limb section.
The layout is derived from the limb's own DEF chain (measured, not
assumed):

- Every controller bone's head sits on the joint axis at the MEASURED
  joint centre (the child bone's rest head).  This is not cosmetic: a
  bone's skinning rotation turns about the line through its head along
  its local X, so a head offset along the limb rotates vertices about a
  displaced parallel axis.  Probe 1 of this lane proved it the hard way
  (heads at axial stations: knee apex polygon 57% of rest at 120 deg —
  WORSE than the 79% no-fix baseline).  Heads at the centre: 97.7%.
- The tails are collinear with the limb (that is what makes them twist
  segments, not fans — Tool 3's fans fan their tails in the bend plane):
  the parent section contributes stations 0.2 (half the parent section's
  measured length, tail up-limb) and 0.4 (full parent length); the child
  section contributes 0.6 (half the child section) and 0.8 (full child
  length), tails down-limb.  Section lengths are measured from the DEF
  bones (knee: DEF-thigh.L.001 234.4 mm, DEF-shin.L 216.2 mm).
- Controller ``i`` carries rotation fraction ``f_i`` = its station
  fraction (0.2 / 0.4 / 0.6 / 0.8) of the joint's rotation — the fraction
  IS the station's position in the transition.  A driver on each
  controller's local X rotation (the hinge axis, aligned by numeric roll)
  evaluates ``f_i * bend``, where ``bend`` is the child bone's local
  rotation on its bend axis (TRANSFORMS, LOCAL_SPACE — the same variable
  Tool 1's staged drivers and Tool 3's fan drivers read).
- Vertices are re-weighted by the HINGE-ANGLE coordinate, exactly as the
  fans are: ``f_v = angle(vertex - centre, parent_dir) / 180``,
  bracketed over the stations [0 = parent DEF bone, .2/.4/.6/.8 =
  controllers, 1 = child DEF bone].  The axial coordinate was tried in
  probe 1 and REJECTED: it shears the tube front/back (a front-crease
  vertex and a back vertex at one axial station need different
  rotations).  Total weight is preserved; every other bone's weights and
  every vertex outside the mixed zone are untouched.

Why it preserves volume (the mechanism, not a feeling)
-------------------------------------------------------
Same mechanism as the fans (Tool 3): linear-blend collapse at a hinge
loses area by ``cos^2(Delta/2)`` for two rotations ``Delta`` apart.  Four
controllers + the two DEF endpoints give 5 gaps of 0.2 * bend: at the
120 deg knee the largest gap any vertex is blended across is 24 deg —
worst-case area ratio ``cos^2(12 deg) = 0.957``, inside the 10% bar.
Elbow at 90 deg: ``cos^2(9 deg) = 0.975``.  The headless test measures
the real cross-section area before/after bend and asserts the number —
the mechanism above is the prediction, the measurement is the proof.
Probe 2 (throwaway, this lane): knee -120 deg apex polygon 97.7% of
rest with controllers on vs 79.1% off.  Tool 3's fans measured 98.9%
on the same joint — the controllers are close, slightly below; the
equivalence test in the headless test reports the honest winner, no
forced tie.

The three modes (ours — the public behaviour names, our implementation)
------------------------------------------------------------------------
- ``twist`` (default): controllers parented to the weight-parent DEF
  bone, driver ``f * bend``.  Exportable: the twist is baked to bone
  rotations in a GLB animation clip (``bake_twist_to_action`` — a bend
  sweep on the child bones, visual-baked so the driven controller
  rotations land as keyframes).
- ``additive``: controllers parented to the CHILD bone, driver
  ``(f - 1) * bend`` — the layer is additive on top of the child chain,
  and the NET rotation is still ``f * bend`` (the parent contributes the
  full bend, the driver subtracts back to the station fraction).  The
  headless test proves the net rotation and the cross-section area match
  Twist mode.  Exportable the same way (baked bone rotations).
- ``bendy``: Twist parenting + Twist driver, and each controller bone
  carries ``bbone_segments = 3`` (a bendy bone along the limb, so the
  segment itself can bend).  Blender-only: glTF has no bendy-bone
  representation, so the segments export as straight bones and the mode
  is flagged Blender-only in the export report — never silently dropped.

What this module never does: it adds ONLY controller bones (in their own
``TWIST`` bone collection), controller vertex groups, controller drivers,
and the re-weighting of mixed parent/child weights in the joint
transition zone.  It never adds, removes, renames, or re-parents a base
bone, never edits a shape key or its drivers, and restores the pose when
it is done.  The no-clobber test proves that (bone diff = exactly the
controller bones; Tool 1's keys + drivers and Tool 3's fan bones +
drivers identical).

One weight-owner per zone: Tool 2 and Tool 3 both own the mixed-weight
transition zone — only one of them can hold the weights live.  If the
zone is already owned by fan bones (Tool 3 built first), the build
SKIPS re-weighting, records ``weights_applied: False`` and
``weight_owner: "joints_fans"`` in the manifest, and still creates the
controller bones + drivers (the lists-level composition is proven; the
weight-level composition is an either/or, recorded, not hidden).  Tool 1
(shape keys) composes fully with Tool 2 — keys and weights are
independent — and the equivalence test proves it.

Licence / clean-room: original code under the repo's own terms.  No
Auto-Rig Pro code, UI layout, Smart bone-placement solver, preset rigs,
Remap implementation, X-Muscle integration, or secondary-controller
layout was copied — the public feature list is the whole of the
reference.
"""

import math

import bpy
from mathutils import Vector

from . import controller_layout as ctrl_man
from . import joints_fans as jf

TOOL_NAME = "secondary_controllers"
ADDON_LABEL = "W18 Secondary Controllers (Tool 2)"

# 2 twist segments per limb section: parent section 0.2/0.4, child 0.6/0.8.
STATION_FRACTIONS = (0.2, 0.4, 0.6, 0.8)
STATIONS = (0.0,) + STATION_FRACTIONS + (1.0,)
MODES = ("twist", "additive", "bendy")
BENDY_SEGMENTS = 3


def controller_bone_name(model, child_bone, station_fraction):
    """Controller naming: <model>_twist_<child>_<station03d>,
    e.g. adri_twist_DEF-shin.L_020."""
    return "%s_twist_%s_%03d" % (model, child_bone,
                                 int(round(station_fraction * 100)))


def _section_lengths(arm_obj, parent, child):
    """Measured DEF-section lengths in mm (head->tail, rest pose)."""
    out = {}
    for name in (parent, child):
        b = arm_obj.data.bones[name]
        out[name] = (Vector(b.tail_local) - Vector(b.head_local)).length \
            * 1000.0
    return out


def controller_layout_for_joint(mesh_obj, arm_obj, joint_info, model):
    """Compute the controller layout for one measured joint.

    Heads all at the joint centre; tails collinear with the limb —
    parent section: 0.2 = half the parent section, 0.4 = full parent
    section, tails up-limb; child section: 0.6 = half the child section,
    0.8 = full child section, tails down-limb.  Rotation fraction =
    station fraction.  Returns a list of controller dicts.
    """
    parent = joint_info["parent_bone"]
    child = joint_info["child_bone"]
    lengths = _section_lengths(arm_obj, parent, child)
    parent_dir = joint_info["parent_dir_m"]
    limb_m = joint_info["limb_m"]
    ctrls = []
    for frac in STATION_FRACTIONS:
        if frac < 0.5:
            section = "parent"
            tail_dir_m = parent_dir
            tail_mm = (0.5 if frac < 0.3 else 1.0) * lengths[parent]
        else:
            section = "child"
            tail_dir_m = limb_m
            tail_mm = (0.5 if frac < 0.7 else 1.0) * lengths[child]
        ctrls.append({
            "name": controller_bone_name(model, child, frac),
            "station_fraction": frac,
            "rotation_fraction": frac,
            "section": section,
            "tail_direction": ("parent" if section == "parent"
                               else "child"),
            "tail_length_mm": round(tail_mm, 2),
            "tail_dir_m": tail_dir_m,
        })
    return ctrls


# --------------------------------------------------------------------------
# drivers + weight moves
# --------------------------------------------------------------------------

def create_controller_driver(arm_obj, ctrl_name, child_bone, fraction,
                             mode):
    """Drive one controller bone's local X rotation.

    Twist / bendy: ``fraction * bend`` (parented to the weight-parent,
    so the local rotation IS the station rotation).  Additive: parented
    to the child bone, so the driver is ``(fraction - 1) * bend`` and the
    NET rotation is still ``fraction * bend``.  ``bend`` is the child
    bone's local rotation on its bend axis (TRANSFORMS, LOCAL_SPACE) —
    the same variable Tool 1's staged drivers and Tool 3's fan drivers
    read.  The controller bone's local X IS the hinge axis (roll-aligned
    at build), so this rotates the controller about the hinge axis.
    Returns a report dict.
    """
    pb = arm_obj.pose.bones.get(ctrl_name)
    if pb is None:
        raise ValueError("controller pose bone %r does not exist"
                         % ctrl_name)
    pb.rotation_mode = "XYZ"
    try:
        pb.driver_remove("rotation_euler", 0)
    except (RuntimeError, TypeError):
        pass  # no driver yet — nothing to remove
    fcurve = pb.driver_add("rotation_euler", 0)
    drv = fcurve.driver
    drv.type = "SCRIPTED"
    var = drv.variables.new()
    var.name = "bend"
    var.type = "TRANSFORMS"
    tgt = var.targets[0]
    tgt.id = arm_obj
    tgt.bone_target = child_bone
    tgt.transform_type = "ROT_X"
    tgt.transform_space = "LOCAL_SPACE"
    coeff = fraction if mode in ("twist", "bendy") else fraction - 1.0
    drv.expression = "%.6g*bend" % coeff
    jf._update()
    return {
        "controller_bone": ctrl_name,
        "driver_joint": child_bone,
        "driver_axis": "X",
        "rotation_fraction": fraction,
        "mode": mode,
        "expression": drv.expression,
    }


def compute_weight_moves(mesh_obj, arm_obj, joint_info, ctrls):
    """Work out the re-weighting for one joint (no mesh edits yet).

    Only vertices with MIXED parent/child weights (> 0.01) move: their
    parent+child weight W is redistributed over the two bracketing
    stations by f_v, the hinge-angle coordinate
    ``angle(vertex - centre, parent_dir) / 180`` — the same coordinate
    Tool 3's fans use (the axial coordinate was tried in probe 1 and
    REJECTED: it shears the tube front/back).  Stations are
    [0 = parent DEF bone, .2/.4/.6/.8 = controllers, 1 = child DEF
    bone].  Total weight is preserved; every other bone's weights and
    every vertex outside the zone are untouched.
    Returns {"moves": {vert: {"parent_w", "child_w",
    "bones": [(bone_name, w)]}}, "mixed_verts": n}.
    """
    parent = joint_info["parent_bone"]
    child = joint_info["child_bone"]
    centre_m = joint_info["centre_m"]
    parent_dir = joint_info["parent_dir_m"]
    station_bones = [parent] + [c["name"] for c in ctrls] + [child]
    n = len(mesh_obj.data.vertices)
    flat = [0.0] * (3 * n)
    mesh_obj.data.vertices.foreach_get("co", flat)
    pos = [Vector((flat[3 * i], flat[3 * i + 1], flat[3 * i + 2]))
           for i in range(n)]
    per_vertex = jf._deform_weights(mesh_obj, arm_obj)
    moves = {}
    for i, items in enumerate(per_vertex):
        w = dict(items)
        wp = w.get(parent, 0.0)
        wc = w.get(child, 0.0)
        if wp <= 0.01 or wc <= 0.01:
            continue
        rel = pos[i] - centre_m
        if rel.length < 1e-9:
            f_v = 0.5
        else:
            cos_a = max(-1.0, min(1.0,
                                  rel.normalized().dot(parent_dir)))
            f_v = math.degrees(math.acos(cos_a)) / 180.0
        if f_v <= STATIONS[0]:
            brackets = [(0, 1.0)]
        elif f_v >= STATIONS[-1]:
            brackets = [(len(STATIONS) - 1, 1.0)]
        else:
            k = max(j for j in range(len(STATIONS) - 1)
                    if STATIONS[j] <= f_v <= STATIONS[j + 1])
            span = STATIONS[k + 1] - STATIONS[k]
            wa = (STATIONS[k + 1] - f_v) / span
            brackets = [(k, wa), (k + 1, 1.0 - wa)]
        total_w = wp + wc
        bone_ws = [(station_bones[k], round(share * total_w, 6))
                   for k, share in brackets]
        moves[i] = {"parent_w": wp, "child_w": wc, "bones": bone_ws,
                    "f_v": round(f_v, 4)}
    return {"moves": moves, "mixed_verts": len(moves)}


def apply_weight_moves_for_joint(mesh_obj, parent_bone, child_bone, moves,
                                 direction):
    """Apply ("controllers") or revert ("orig") one joint's weight moves."""
    vg_parent = mesh_obj.vertex_groups.get(parent_bone)
    vg_child = mesh_obj.vertex_groups.get(child_bone)
    if direction == "controllers":
        for i, mv in moves.items():
            if vg_parent is not None:
                vg_parent.remove([i])
            if vg_child is not None:
                vg_child.remove([i])
            for bone_name, w in mv["bones"]:
                vg = mesh_obj.vertex_groups.get(bone_name)
                if vg is None:
                    vg = mesh_obj.vertex_groups.new(name=bone_name)
                vg.add([i], w, "REPLACE")
    elif direction == "orig":
        for i, mv in moves.items():
            for bone_name, _w in mv["bones"]:
                vg = mesh_obj.vertex_groups.get(bone_name)
                if vg is not None:
                    vg.remove([i])
            if vg_parent is not None:
                vg_parent.add([i], mv["parent_w"], "REPLACE")
            if vg_child is not None:
                vg_child.add([i], mv["child_w"], "REPLACE")
    else:
        raise ValueError("direction must be 'controllers' or 'orig', "
                         "got %r" % direction)
    jf._update()


def _fan_groups_own_zone(mesh_obj, model, child_bone):
    """True when Tool 3 fan vertex groups for this joint hold weight.

    The fan naming is <model>_fan_<child>_<angle03d>.  Only one tool can
    own the mixed-weight zone live — when this is true the build skips
    re-weighting and records weight_owner=joints_fans.
    """
    prefix = "%s_fan_%s_" % (model, child_bone)
    for vg in mesh_obj.vertex_groups:
        if not vg.name.startswith(prefix):
            continue
        for v in mesh_obj.data.vertices:
            for g in v.groups:
                if g.group == vg.index and g.weight > 0.0:
                    return True
    return False


# --------------------------------------------------------------------------
# build one joint's controllers (core entry point)
# --------------------------------------------------------------------------

def build_controllers(mesh_obj, arm_obj, model, preset_name, side="L",
                      mode="twist", manifest=None):
    """Build every controller bone + driver + weight move for one joint.

    Steps: measure the joint (rest frame + transition zone, via Tool 3's
    measurement — same joint, same centre) -> compute the controller
    layout (stations, measured section lengths) -> create the edit bones
    (heads at the joint centre, tails collinear with the limb, local X
    roll-aligned to the hinge axis, own TWIST bone collection; parented
    to the weight-parent in twist/bendy mode, to the child bone in
    additive mode; bbone_segments=3 on the controllers in bendy mode) ->
    re-weight the mixed zone onto the controllers (skipped, and recorded,
    when Tool 3's fans already own the zone) -> create one driver per
    controller.  The pose is restored as found.  Returns (entry,
    build_record).  Raises ValueError on a missing bone, a bad mode, or
    an existing controller bone.
    """
    if mode not in MODES:
        raise ValueError("mode must be one of %s, got %r" % (MODES, mode))
    preset = jf.resolve_fan_preset(preset_name, side)
    parent = preset["parent"]
    child = preset["child"]
    for name in (parent, child):
        if name not in arm_obj.data.bones:
            raise ValueError("preset %r needs bone %r, which does not "
                             "exist on armature %r"
                             % (preset_name, name, arm_obj.name))
    joint_info = jf.measure_joint(mesh_obj, arm_obj, preset)
    ctrls = controller_layout_for_joint(mesh_obj, arm_obj, joint_info,
                                        model)
    for ctrl in ctrls:
        if ctrl["name"] in arm_obj.data.bones:
            raise ValueError("controller bone %r already exists on "
                             "armature %r — re-running the build must not "
                             "silently double the controller set"
                             % (ctrl["name"], arm_obj.name))
    to_mesh_dir = jf._arm_to_mesh_dir(mesh_obj, arm_obj)
    to_arm_dir = to_mesh_dir.inverted()
    centre_a = Vector(arm_obj.data.bones[child].head_local)
    axis_vec = {"X": Vector((1.0, 0.0, 0.0)),
                "Y": Vector((0.0, 1.0, 0.0)),
                "Z": Vector((0.0, 0.0, 1.0))}[preset["axis"]]
    hinge_a = (arm_obj.data.bones[child].matrix_local.to_3x3()
               @ axis_vec).normalized()
    # Parenting: twist/bendy -> weight-parent; additive -> child bone.
    edit_parent = parent if mode in ("twist", "bendy") else child

    saved_pose = jf.snapshot_all_pose(arm_obj)
    roll_reports = []
    try:
        bpy.context.view_layer.objects.active = arm_obj
        bpy.ops.object.mode_set(mode="EDIT")
        try:
            eb_parent = arm_obj.data.edit_bones[edit_parent]
            for ctrl in ctrls:
                tail_dir_a = (to_arm_dir
                              @ ctrl["tail_dir_m"]).normalized()
                eb = arm_obj.data.edit_bones.new(ctrl["name"])
                eb.head = centre_a
                eb.tail = centre_a + tail_dir_a * (
                    ctrl["tail_length_mm"] / 1000.0)
                eb.parent = eb_parent
                eb.use_deform = True
                roll_reports.append(jf.align_bone_x_to(eb, hinge_a))
        finally:
            bpy.ops.object.mode_set(mode="OBJECT")
    finally:
        jf.restore_all_pose(arm_obj, saved_pose)
    # Own bone collection — the base Rigify layers/collections are
    # untouched (the GLB import carries no collections at all).  The new
    # bones only exist in data.bones AFTER leaving edit mode, so the
    # assignment happens here, not inside the edit-mode block.
    coll = arm_obj.data.collections.get("TWIST")
    if coll is None:
        coll = arm_obj.data.collections.new("TWIST")
    for ctrl in ctrls:
        coll.assign(arm_obj.data.bones[ctrl["name"]])
    if mode == "bendy":
        for ctrl in ctrls:
            arm_obj.data.bones[ctrl["name"]].bbone_segments = \
                BENDY_SEGMENTS

    # --- re-weight the mixed zone onto the controllers (or skip) ---
    weights_applied = True
    weight_owner = "controllers"
    weight_moves = {"moves": {}, "mixed_verts": 0}
    if _fan_groups_own_zone(mesh_obj, model, child):
        # Tool 3 owns this zone live.  Only one weight-owner per zone:
        # skip the re-weighting, record it, keep the bones + drivers.
        weights_applied = False
        weight_owner = "joints_fans"
    else:
        weight_moves = compute_weight_moves(mesh_obj, arm_obj, joint_info,
                                            ctrls)
        if weight_moves["mixed_verts"] == 0:
            raise ValueError("no mixed parent/child weights for joint "
                             "%r — cannot weight the controllers"
                             % preset_name)
        for ctrl in ctrls:
            if ctrl["name"] not in mesh_obj.vertex_groups:
                mesh_obj.vertex_groups.new(name=ctrl["name"])
        apply_weight_moves_for_joint(mesh_obj, parent, child,
                                     weight_moves["moves"], "controllers")

    # --- one driver per controller ---
    driver_reports = []
    for ctrl in ctrls:
        driver_reports.append(create_controller_driver(
            arm_obj, ctrl["name"], child, ctrl["rotation_fraction"],
            mode))

    entry = {
        "joint": preset["joint"],
        "parent_bone": parent,
        "child_bone": child,
        "hierarchy_parent": joint_info["hierarchy_parent"],
        "bend_axis": preset["axis"],
        "bend_sign": preset["sign"],
        "full_bend_deg": preset["full_bend_deg"],
        "centre_mm": joint_info["centre_mm"],
        "hinge_axis": joint_info["hinge_axis"],
        "limb_dir": joint_info["limb_dir"],
        "parent_axis": joint_info["parent_axis"],
        "slice_offset_mm": preset["slice_offset_mm"],
        "parent_plane_offset_mm": preset.get("parent_plane_offset_mm"),
        "child_plane_offset_mm": preset.get("child_plane_offset_mm"),
        "mode": mode,
        "controller_count": len(ctrls),
        "controllers": [{"name": c["name"],
                         "station_fraction": c["station_fraction"],
                         "rotation_fraction": c["rotation_fraction"],
                         "section": c["section"],
                         "tail_direction": c["tail_direction"],
                         "tail_length_mm": c["tail_length_mm"]}
                        for c in ctrls],
        "transition_zone": joint_info["transition_zone"],
        "weights_applied": weights_applied,
        "weight_owner": weight_owner,
    }
    if manifest is not None:
        ctrl_man.add_entry(manifest, entry)
    build_record = {
        "entry": entry,
        "joint_info": {k: v for k, v in joint_info.items()
                       if k not in ("centre_m", "hinge_m", "limb_m",
                                    "parent_dir_m", "bend_side_m")},
        "controllers": ctrls,
        "roll_reports": roll_reports,
        "driver_reports": driver_reports,
        "weight_moves": weight_moves["moves"],
        "controller_names": [c["name"] for c in ctrls],
        "mode": mode,
        "weights_applied": weights_applied,
        "weight_owner": weight_owner,
    }
    return entry, build_record


def set_controllers_active(mesh_obj, arm_obj, build_record, active):
    """Switch one joint's controllers on or off.

    On = controller weights applied, drivers live.  Off = the true
    without-controllers baseline on the SAME rig: original parent/child
    weights restored, controller weights removed, drivers muted.  When
    the zone is owned by Tool 3's fans (weights_applied False), only the
    drivers are muted/unmuted — the fan weights are never touched.  The
    mesh pose is untouched; the caller poses the joint.
    """
    entry = build_record["entry"]
    parent = entry["parent_bone"]
    child = entry["child_bone"]
    ctrl_names = build_record["controller_names"]
    if active:
        if build_record["weights_applied"]:
            apply_weight_moves_for_joint(
                mesh_obj, parent, child, build_record["weight_moves"],
                "controllers")
        jf.set_fan_drivers_muted(arm_obj, ctrl_names, False)
    else:
        if build_record["weights_applied"]:
            apply_weight_moves_for_joint(
                mesh_obj, parent, child, build_record["weight_moves"],
                "orig")
        jf.set_fan_drivers_muted(arm_obj, ctrl_names, True)
    jf._update()


# --------------------------------------------------------------------------
# Twist bake: bend sweep -> visual-baked action (Twist/Additive export)
# --------------------------------------------------------------------------

def bake_twist_to_action(arm_obj, build_records, frame_start=1,
                         frame_end=25):
    """Bake the controllers' driven rotations to bone rotations.

    Builds a bend sweep on each joint's child bone (rest at frame_start,
    full bend at frame_end), then visual-bakes the pose so the DRIVEN
    controller rotations land as keyframes in a new action — that is the
    Twist/Additive export path: GLB/FBX carry bone rotations, not
    Blender drivers.  Returns {"action_name", "baked", "frames"}.
    If the visual bake is unavailable the sweep action itself is kept
    (the glTF exporter samples the evaluated pose per frame, so driven
    rotations still land in the export) and ``baked`` is False.
    """
    scene = bpy.context.scene
    if arm_obj.animation_data is None:
        arm_obj.animation_data_create()
    sweep = bpy.data.actions.new("adri_twist_sweep")
    arm_obj.animation_data.action = sweep
    scene.frame_start = frame_start
    scene.frame_end = frame_end
    for rec in build_records:
        entry = rec["entry"]
        pb = arm_obj.pose.bones[entry["child_bone"]]
        pb.rotation_mode = "XYZ"
        axis_idx = "XYZ".index(entry["bend_axis"])
        for frame, angle in ((frame_start, 0.0),
                             (frame_end, entry["bend_sign"]
                              * entry["full_bend_deg"])):
            scene.frame_set(frame)
            rot = [0.0, 0.0, 0.0]
            rot[axis_idx] = math.radians(angle)
            pb.rotation_euler = tuple(rot)
            pb.keyframe_insert(data_path="rotation_euler", frame=frame)
    scene.frame_set(frame_start)
    baked = False
    try:
        bpy.context.view_layer.objects.active = arm_obj
        arm_obj.select_set(True)
        bpy.ops.nla.bake(frame_start=frame_start, frame_end=frame_end,
                         step=1, only_selected=True, visual_keying=True,
                         clear_constraints=False, clear_parents=False,
                         use_current_action=True, bake_types={"POSE"})
        baked = True
    except (RuntimeError, TypeError):
        pass  # sweep action stays active; exporter samples it evaluated
    action = arm_obj.animation_data.action
    scene.frame_set(frame_start)
    return {"action_name": action.name if action else None,
            "baked": baked,
            "frames": [frame_start, frame_end]}


# --------------------------------------------------------------------------
# operators + panel (thin wrappers over the core above)
# --------------------------------------------------------------------------

class W18_OT_build_controllers(bpy.types.Operator):
    """Build every twist controller bone + driver + weight move for one joint preset"""
    bl_idname = "w18.build_controllers"
    bl_label = "Build Secondary Controllers (Preset)"
    bl_options = {"REGISTER", "UNDO"}

    mesh_name: bpy.props.StringProperty(name="Mesh", default="Adri Mesh")
    armature_name: bpy.props.StringProperty(name="Armature", default="Adri Rig")
    model: bpy.props.StringProperty(name="Model", default="adri")
    preset: bpy.props.EnumProperty(
        name="Joint (Spec C Tool 2)",
        items=[(k, k, v["notes"]) for k, v in jf.FAN_PRESETS.items()],
        default="knee")
    side: bpy.props.EnumProperty(
        name="Side",
        items=[("L", "Left", ""), ("R", "Right", "")],
        default="L")
    mode: bpy.props.EnumProperty(
        name="Mode",
        items=[("twist", "Twist (exportable)", "Controllers parented to "
                "the weight-parent; driver f*bend; bake to bone "
                "rotations for FBX/GLTF"),
               ("additive", "Additive (exportable)", "Controllers parented "
                "to the child bone; driver (f-1)*bend; net rotation "
                "still f*bend"),
               ("bendy", "Bendy-Bones (Blender only)", "Twist parenting "
                "and driver, controller bones carry bbone_segments; "
                "GLTF cannot carry bendy bones")],
        default="twist")
    manifest_path: bpy.props.StringProperty(
        name="Manifest Path (secondary-controllers/v1, optional)",
        default="",
        description="If set, the controller layout is appended to this "
                    "secondary-controllers/v1 manifest (created if "
                    "missing)")

    def execute(self, context):
        mesh_obj = bpy.data.objects.get(self.mesh_name)
        arm_obj = bpy.data.objects.get(self.armature_name)
        if mesh_obj is None or arm_obj is None:
            self.report({"ERROR"}, "mesh or armature not found")
            return {"CANCELLED"}
        manifest = None
        if self.manifest_path:
            import os
            if os.path.exists(self.manifest_path):
                manifest = ctrl_man.load_manifest(self.manifest_path)
            else:
                manifest = ctrl_man.new_manifest(
                    self.model, self.armature_name, self.mesh_name,
                    licence_note="secondary-controllers/v1 — original "
                    "measurements on our own models; the "
                    "secondary-controller idea is public behaviour of "
                    "the paid reference (methods reference only).")
        try:
            entry, _ = build_controllers(
                mesh_obj, arm_obj, self.model, self.preset, self.side,
                mode=self.mode, manifest=manifest)
        except (ValueError, RuntimeError) as exc:
            self.report({"ERROR"}, str(exc))
            return {"CANCELLED"}
        if manifest is not None:
            ctrl_man.save_manifest(manifest, self.manifest_path)
        self.report({"INFO"}, "built %d controller bones for %s (%s, %s)"
                    % (entry["controller_count"], self.preset, self.side,
                       self.mode))
        return {"FINISHED"}


class W18_OT_measure_controllers(bpy.types.Operator):
    """Measure one joint's cross-section area at rest and at full bend (controllers as built)"""
    bl_idname = "w18.measure_controllers"
    bl_label = "Measure Joint Volume (Controllers)"
    bl_options = {"REGISTER", "UNDO"}

    mesh_name: bpy.props.StringProperty(name="Mesh", default="Adri Mesh")
    armature_name: bpy.props.StringProperty(name="Armature", default="Adri Rig")
    preset: bpy.props.EnumProperty(
        name="Joint (Spec C Tool 2)",
        items=[(k, k, v["notes"]) for k, v in jf.FAN_PRESETS.items()],
        default="knee")
    side: bpy.props.EnumProperty(
        name="Side",
        items=[("L", "Left", ""), ("R", "Right", "")],
        default="L")

    def execute(self, context):
        mesh_obj = bpy.data.objects.get(self.mesh_name)
        arm_obj = bpy.data.objects.get(self.armature_name)
        if mesh_obj is None or arm_obj is None:
            self.report({"ERROR"}, "mesh or armature not found")
            return {"CANCELLED"}
        try:
            preset = jf.resolve_fan_preset(self.preset, self.side)
            info = jf.measure_joint(mesh_obj, arm_obj, preset)
            entry = {
                "child_bone": preset["child"],
                "bend_axis": preset["axis"],
                "bend_sign": preset["sign"],
                "centre_mm": info["centre_mm"],
                "limb_dir": info["limb_dir"],
                "hinge_axis": info["hinge_axis"],
                "parent_axis": info["parent_axis"],
                "slice_offset_mm": preset["slice_offset_mm"],
            }
            saved = jf.zero_all_pose(arm_obj)
            try:
                rest = jf.measure_joint_volume(mesh_obj, arm_obj, entry,
                                               0.0)
                bent = jf.measure_joint_volume(
                    mesh_obj, arm_obj, entry,
                    preset["sign"] * preset["full_bend_deg"],
                    ref_ray_dists=rest["ray_star"]["dists_mm"])
            finally:
                jf.restore_all_pose(arm_obj, saved)
        except (ValueError, RuntimeError) as exc:
            self.report({"ERROR"}, str(exc))
            return {"CANCELLED"}
        self.report({"INFO"},
                    "%s rest %.1f mm2 (poly) | bent %d deg %.1f mm2 (poly, "
                    "apex plane) — %.1f pct of rest"
                    % (self.preset, rest["polygon"]["area_mm2"] or -1,
                       preset["sign"] * preset["full_bend_deg"],
                       bent["polygon"]["area_mm2"] or -1,
                       100.0 * (bent["polygon"]["area_mm2"] or 0)
                       / (rest["polygon"]["area_mm2"] or 1)))
        return {"FINISHED"}


class W18_PT_secondary_controllers(bpy.types.Panel):
    """Sidebar panel: build twist controllers, measure joint volume."""
    bl_label = "W18 Secondary Controllers (Tool 2)"
    bl_idname = "W18_PT_secondary_controllers"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "W18 Correctives"

    def draw(self, context):
        layout = self.layout
        layout.label(text="Secondary controllers — Tool 2 (fine-pose)")
        layout.label(text="Twist segments along the limb; never a")
        layout.label(text="replacement for a measured corrective fix.")
        layout.operator("w18.build_controllers",
                        text="Build Controllers From Preset")
        layout.operator("w18.measure_controllers",
                        text="Measure Joint Volume")


_CLASSES = (
    W18_OT_build_controllers,
    W18_OT_measure_controllers,
    W18_PT_secondary_controllers,
)


def register():
    for cls in _CLASSES:
        bpy.utils.register_class(cls)


def unregister():
    for cls in reversed(_CLASSES):
        bpy.utils.unregister_class(cls)
