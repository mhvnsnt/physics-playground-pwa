"""Tool 3 — joints-fan tool (`joints_fans`).

Original Blender code, written clean-room for the Build-A-Bitch line
(CEILING Phase 3, Spec C of the W18 clean-room spec).  The paid reference
(Auto-Rig Pro, $50 Full / $25 Lite, proprietary — methods reference only)
publicly offers "Joints Fans: helper bones in option, allowing correct
volume preservation in tricky areas such as elbow, wrist, thigh, knee,
even if 'Preserve Volume' skinning (Dual Quaternions) is disabled".  This
module is our own implementation of that *capability* on Rigify +
Blender's own systems.  No ARP code, UI layout, solver, preset rig, or
secondary-controller layout was copied — the public feature list is the
whole of the reference.

What a fan is (ours)
--------------------
One joint gets N fan bones (default 5).  Every fan bone's head sits on the
joint axis at the MEASURED joint centre (the child bone's rest head); the
tails fan out in the bend plane (the plane through the centre
perpendicular to the hinge axis) at angles 0/45/90/135/180 deg from the
parent-limb direction.  Fan ``i`` carries rotation fraction ``f_i =
angle_i / 180`` of the joint's rotation — the fraction IS the fan's
angular position around the hinge axis.  A driver on each fan's local X
rotation (the hinge axis, aligned by numeric roll) evaluates
``f_i * bend``, where ``bend`` is the child bone's local rotation on its
bend axis (TRANSFORMS, LOCAL_SPACE — the same variable Tool 1's staged
drivers read).

Why the hinge-axis angle — and not front/back around the limb axis — sets
the fraction: a joint-region vertex's ideal rotation is set by its
position along the parent-to-child transition, and in the bend plane that
position IS the angle around the hinge axis (0 deg = parent side, 180 deg
= child side).  A front/back fraction would shear the cross-section; the
hinge-axis angle does not.  Vertices are re-weighted by exactly that
angle: ``f_v = angle(vertex - centre, parent_dir) / 180``.

Why it preserves volume (the mechanism, not a feeling)
-------------------------------------------------------
Linear-blend collapse at a hinge: a vertex blended across two rotations
``Delta`` apart loses area by ``det = cos^2(Delta/2)`` in the bend plane.
With 5 fans the largest angular gap any vertex is blended across is
``120 deg / 4 = 30 deg`` (knee at full bend) — worst-case area ratio
``cos^2(15 deg) = 0.933``, inside the 10% bar.  Elbow/thigh at 90 deg:
``cos^2(11.25 deg) = 0.962``.  Wrist at 60 deg: ``cos^2(7.5 deg) = 0.983``.
The headless test measures the real cross-section area before/after bend
and asserts the number — the mechanism above is the prediction, the
measurement is the proof.

Measured on Adri (not assumed)
-------------------------------
The deform chain is found BY WEIGHTS, not by bone hierarchy — on Adri's
workhorse rig the hierarchy lies: the limb segments are two DEF bones
(main = proximal half, ``.001`` = distal half), and the joint-side flesh
is carried by the ``.001`` bones.  Measured pairs (probe lanes, 2026-11-16):
knee (DEF-thigh.L.001, DEF-shin.L), elbow (DEF-upper_arm.L.001,
DEF-forearm.L), wrist (DEF-forearm.L.001, DEF-hand.L), thigh (DEF-spine,
DEF-thigh.L — the pelvis flesh is weighted to the spine bone, not
DEF-pelvis.L).  The fan parent is the WEIGHT-parent (the bone carrying the
parent-side flesh); the driver reads the CHILD bone's local rotation.

Cross-section area (the acceptance metric) — the APEX plane
------------------------------------------------------------
A fixed plane is only a cross-section while the child stays aligned: at
120 deg knee bend the folded shin crosses a fixed plane lengthwise and
the "area" explodes to 265% of rest (test run 1 — the metric was wrong,
not the tool).  The slice plane is therefore the APEX plane: through the
joint centre, normal = the bent tube's centreline tangent at the apex,
``normalize(rest limb dir + current child dir)``.  At rest the tangent
IS the limb direction, so rest numbers are unchanged; at full bend the
plane cuts the joint tube squarely and the folded limb's oblique sections
fall into separate loops further away.  Validated fans-off (probes 5-8,
2026-11-16): knee 120 deg apex polygon 79.1% of rest (a REAL collapse,
the discriminating test), elbow 90 deg 94.6%, wrist ray 90.8% at -60 deg.
A child-frame plane (+10 mm along the child) was tried and REJECTED: at
120 deg it cuts the folded parent tube too and the sections merge into
one envelope (307% of rest).  A parent-frame plane was tried and REJECTED
for the wrist: in flexion the curled hand crosses it (201% of rest).
PRIMARY per joint (the plane that ISOLATES the joint's tube — chosen by
ring-closure validity in probes 5-9, never by the area value):
knee/elbow = APEX slice-polygon, nearest CLOSED loop (validated against
the ray-star to <1% where both close; fans-off knee 79.1% of rest at 120
deg — the discriminating test); wrist flexion (-60 deg) = APEX ray-star
WINSORISED; wrist extension (+60 deg) = PARENT-plane slice-polygon (15
mm up the forearm — the hand clears it in extension; fans-off 95.3%);
thigh = CHILD-plane ray-star at +120 mm along the thigh (the first offset
where the tube separates from the pelvic blob — fans-off 75.2%, fans-on
92.3%).  The apex ray-star is NOT the thigh metric: the blob sums a
collapsed tube + uncollapsed pelvis, so the fans' restoration overshoots
it to 122%.  All metrics are measured fans-off AND fans-on in the SAME
run, at the SAME plane, so the comparison is exact.
WINSORISED ray-star (wrist): the hand sits millimetres from the wrist
joint, and in extension a wedge of apex-plane rays runs inside the hand
(8 of 36 rays, 40-75 mm vs a 21-39 mm rest ring) and inflates the raw
area to 144% — that is hand bulk, not joint volume, and the fans
correctly do not move it.  Each bent ray is therefore capped at 1.4x the
REST radius in the SAME direction and replaced by linear interpolation
between its nearest clean neighbours (circular).  The cap is
per-direction because the ring is elliptical (21-39 mm at rest) — and the
ray directions are anchored to the HINGE axis (which the bend rotation
leaves invariant), so rest and bent ray i point the same way and the cap
compares like with like.  Legitimate bulge is <= ~1.2x; hand rays are
1.5-2.5x; the 1.4x threshold sits between them.  Both the raw and the
winsorised area are recorded in the manifest.

What this module never does: it adds ONLY fan bones (in their own ``FAN``
bone collection), fan vertex groups, fan drivers, and the re-weighting of
mixed parent/child weights in the joint transition zone.  It never adds,
removes, renames, or re-parents a base bone, never edits a shape key or
its drivers, and restores the pose when it is done.  The no-clobber test
proves that (bone diff = exactly the fan bones; shape-key + driver lists
identical).

Licence / clean-room: original code under the repo's own terms.  No
Auto-Rig Pro code, UI layout, Smart bone-placement solver, preset rigs,
Remap implementation, X-Muscle integration, or secondary-controller layout
was copied — the public feature list is the whole of the reference.
"""

import math
from collections import defaultdict

import bpy
from mathutils import Vector

from . import fan_layout as fan_man
from . import layer_guard as lg

TOOL_NAME = "joints_fans"
ADDON_LABEL = "W18 Joints Fans (Tool 3)"

FAN_COUNT_DEFAULT = 5

# Fan presets — the WEIGHT-parent is the bone carrying the parent-side
# flesh (measured by weights on Adri's workhorse rig, 2026-11-16 — the
# bone hierarchy lies, see the module docstring).  ``{side}`` = L/R.
# full_bend_deg is the acceptance bend angle per joint.  The wrist's
# flexion sign is not anatomically pinned on this rig, so the test bends
# it BOTH ways and requires the fans to hold within 10% in both.
FAN_PRESETS = {
    "knee": {
        "joint": "knee",
        "parent": "DEF-thigh.{side}.001",
        "child": "DEF-shin.{side}",
        "axis": "X",
        "sign": -1,
        "full_bend_deg": 120,
        "slice_offset_mm": 0.0,
        "notes": "Knee. Weight-parent DEF-thigh.L.001 (distal thigh); "
                 "257 mixed verts, axial -112..+51 mm. Primary metric: "
                 "apex-plane slice-polygon (fans-off 79.1% of rest at "
                 "120 deg — the discriminating test).",
    },
    "elbow": {
        "joint": "elbow",
        "parent": "DEF-upper_arm.{side}.001",
        "child": "DEF-forearm.{side}",
        "axis": "X",
        "sign": -1,
        "full_bend_deg": 90,
        "slice_offset_mm": 0.0,
        "notes": "Elbow. Weight-parent DEF-upper_arm.L.001; 166 mixed "
                 "verts, axial -63..+36 mm. Primary metric: apex-plane "
                 "slice-polygon (fans-off 94.6% of rest at 90 deg).",
    },
    "wrist": {
        "joint": "wrist",
        "parent": "DEF-forearm.{side}.001",
        "child": "DEF-hand.{side}",
        "axis": "X",
        "sign": -1,
        "full_bend_deg": 60,
        "slice_offset_mm": 0.0,
        "notes": "Wrist. Weight-parent DEF-forearm.L.001; 106 mixed "
                 "verts, axial -25..+32 mm. Flexion sign tested both ways. "
                 "Primary metric: flexion (-60 deg) = apex-plane ray-star "
                 "WINSORISED (the hand's bulk inflates the raw star to "
                 "144% in extension; the polygon merges wrist + hand and "
                 "is not gated); extension (+60 deg) = PARENT-plane "
                 "slice-polygon (15 mm up the forearm — the hand clears "
                 "it in extension; fans-off 95.3% of rest, clean ring).",
        "parent_plane_offset_mm": -15.0,
    },
    "thigh": {
        "joint": "thigh",
        "parent": "DEF-spine",
        "child": "DEF-thigh.{side}",
        "axis": "X",
        "sign": +1,
        "full_bend_deg": 90,
        "slice_offset_mm": 0.0,
        "notes": "Hip/thigh. Weight-parent DEF-spine (pelvis flesh is "
                 "weighted to the spine bone, not DEF-pelvis.L); mixed "
                 "zone wide, axial -100..+150 mm. Primary metric: "
                 "CHILD-plane ray-star at +120 mm along the thigh (the "
                 "first offset where the tube separates from the pelvic "
                 "blob — fans-off 75.2% of rest, fans-on 92.3%). The "
                 "apex ray-star is NOT the thigh metric: the blob sums a "
                 "collapsed tube + uncollapsed pelvis, so the fans' "
                 "restoration overshoots it to 122%.",
        "child_plane_offset_mm": 120.0,
    },
}


def resolve_fan_preset(name, side="L"):
    """Return a copy of a fan preset with bone names resolved for a side.

    Raises KeyError for an unknown preset, ValueError for a bad side.
    """
    if name not in FAN_PRESETS:
        raise KeyError("unknown fan preset %r (want one of %s)"
                       % (name, sorted(FAN_PRESETS)))
    if side not in ("L", "R"):
        raise ValueError("side must be 'L' or 'R', got %r" % side)
    preset = dict(FAN_PRESETS[name])
    preset["parent"] = preset["parent"].format(side=side)
    preset["child"] = preset["child"].format(side=side)
    return preset


def fan_bone_name(model, child_bone, angle_deg):
    """Fan bone naming: <model>_fan_<child>_<angle03d>, e.g. adri_fan_DEF-shin.L_090."""
    return "%s_fan_%s_%03d" % (model, child_bone, int(angle_deg))


# --------------------------------------------------------------------------
# small helpers
# --------------------------------------------------------------------------

def _update():
    bpy.context.view_layer.update()


def _arm_to_mesh_matrix(mesh_obj, arm_obj):
    return mesh_obj.matrix_world.inverted() @ arm_obj.matrix_world


def _arm_to_mesh_dir(mesh_obj, arm_obj):
    return _arm_to_mesh_matrix(mesh_obj, arm_obj).to_3x3()


def snapshot_all_pose(arm_obj):
    """Snapshot every pose bone's rotation (mode + euler + quaternion)."""
    saved = {}
    for pb in arm_obj.pose.bones:
        saved[pb.name] = (pb.rotation_mode,
                          tuple(pb.rotation_euler),
                          tuple(pb.rotation_quaternion))
    return saved


def restore_all_pose(arm_obj, saved):
    """Restore a snapshot from :func:`snapshot_all_pose`."""
    for name, (mode, euler, quat) in saved.items():
        pb = arm_obj.pose.bones.get(name)
        if pb is not None:
            pb.rotation_mode = mode
            pb.rotation_euler = euler
            pb.rotation_quaternion = quat
    _update()


def zero_all_pose(arm_obj):
    """Zero every pose bone's rotation. Returns the restore snapshot."""
    saved = snapshot_all_pose(arm_obj)
    for pb in arm_obj.pose.bones:
        pb.rotation_mode = "XYZ"
        pb.rotation_euler = (0.0, 0.0, 0.0)
    _update()
    return saved


def pose_child(arm_obj, child_bone, axis, angle_deg):
    """Pose one bone's local rotation on one axis (degrees, signed).

    Returns a restore-token (call :func:`restore_pose_token` with it).
    Raises ValueError if the bone does not exist.
    """
    pb = arm_obj.pose.bones.get(child_bone)
    if pb is None:
        raise ValueError("bone %r does not exist on armature %r"
                         % (child_bone, arm_obj.name))
    saved = {child_bone: (pb.rotation_mode, tuple(pb.rotation_euler),
                          tuple(pb.rotation_quaternion))}
    pb.rotation_mode = "XYZ"
    rot = [0.0, 0.0, 0.0]
    rot["XYZ".index(axis)] = math.radians(angle_deg)
    pb.rotation_euler = tuple(rot)
    _update()
    return saved


def restore_pose_token(arm_obj, token):
    restore_all_pose(arm_obj, token)


# --------------------------------------------------------------------------
# joint measurement (rest frames, from bone.matrix_local — pose-independent)
# --------------------------------------------------------------------------

def measure_joint(mesh_obj, arm_obj, preset):
    """Measure a joint's rest frame + transition zone from its own weights.

    Returns a dict with the centre, hinge axis, limb direction, bend-side
    direction (all in mesh space), and the mixed-weight transition zone.
    Raises ValueError on a missing bone.
    """
    parent = preset["parent"]
    child = preset["child"]
    for name in (parent, child):
        if name not in arm_obj.data.bones:
            raise ValueError("bone %r does not exist on armature %r"
                             % (name, arm_obj.name))
    cb = arm_obj.data.bones[child]
    to_mesh = _arm_to_mesh_matrix(mesh_obj, arm_obj)
    to_mesh_dir = _arm_to_mesh_dir(mesh_obj, arm_obj)
    centre_m = to_mesh @ Vector(cb.head_local)
    m_local = cb.matrix_local.to_3x3()
    axis_index = "XYZ".index(preset["axis"])
    hinge_a = m_local.col[axis_index]
    hinge_m = (to_mesh_dir @ hinge_a).normalized()
    limb_m = (to_mesh_dir @ m_local.col[1]).normalized()
    parent_dir = -limb_m
    # The PARENT bone's own axis (its local Y, mesh space) — NOT the
    # child's axis reversed: on Adri the wrist has a slight natural angle
    # at rest, so the hand's local Y and the forearm's local Y differ by
    # enough to tilt a plane 6% at rest and 2.2x at 60 deg bend (test run
    # 3 — the parent plane must use the parent bone's axis, probe 8).
    pbone = arm_obj.data.bones[parent]
    parent_axis_m = (to_mesh_dir
                     @ pbone.matrix_local.to_3x3().col[1]).normalized()
    # bend side: the character's forward (+Y world, in mesh space),
    # projected out of the hinge axis and the limb direction.
    fwd_m = (mesh_obj.matrix_world.inverted().to_3x3()
             @ Vector((0.0, 1.0, 0.0))).normalized()
    bend_side = (fwd_m - hinge_m * fwd_m.dot(hinge_m)
                 - limb_m * fwd_m.dot(limb_m))
    if bend_side.length < 1e-6:
        # forward is (near-)parallel to the hinge/limb plane — fall back
        # to any perpendicular in the bend plane.
        bend_side = hinge_m.cross(limb_m)
    bend_side = bend_side.normalized()

    # transition zone: vertices with mixed parent/child weights (> 0.01).
    n = len(mesh_obj.data.vertices)
    flat = [0.0] * (3 * n)
    mesh_obj.data.vertices.foreach_get("co", flat)
    pos = [Vector((flat[3 * i], flat[3 * i + 1], flat[3 * i + 2]))
           for i in range(n)]
    bone_names = set(b.name for b in arm_obj.data.bones)
    vg_index = {}
    for i, vg in enumerate(mesh_obj.vertex_groups):
        if vg.name in bone_names:
            vg_index[i] = vg.name
    axials = []
    radials = []
    mixed = 0
    for i, v in enumerate(mesh_obj.data.vertices):
        w = {vg_index[g.group]: g.weight for g in v.groups
             if g.group in vg_index and g.weight > 0.0}
        wp = w.get(parent, 0.0)
        wc = w.get(child, 0.0)
        if wp > 0.01 and wc > 0.01:
            mixed += 1
            rel = pos[i] - centre_m
            axial = rel.dot(limb_m) * 1000.0
            radial = (rel - limb_m * rel.dot(limb_m)).length * 1000.0
            axials.append(axial)
            radials.append(radial)
    return {
        "joint": preset["joint"],
        "parent_bone": parent,
        "child_bone": child,
        "hierarchy_parent": (cb.parent.name if cb.parent else None),
        "bend_axis": preset["axis"],
        "bend_sign": preset["sign"],
        "full_bend_deg": preset["full_bend_deg"],
        "slice_offset_mm": preset["slice_offset_mm"],
        "centre_mm": [round(v * 1000.0, 2) for v in centre_m],
        "centre_m": centre_m,
        "hinge_axis": [round(v, 4) for v in hinge_m],
        "hinge_m": hinge_m,
        "limb_dir": [round(v, 4) for v in limb_m],
        "limb_m": limb_m,
        "parent_axis": [round(v, 4) for v in parent_axis_m],
        "parent_axis_m": parent_axis_m,
        "parent_dir_m": parent_dir,
        "bend_side_m": bend_side,
        "transition_zone": {
            "axial_min_mm": round(min(axials), 1) if axials else None,
            "axial_max_mm": round(max(axials), 1) if axials else None,
            "radial_max_mm": round(max(radials), 1) if radials else None,
            "mixed_verts": mixed,
        },
    }


# --------------------------------------------------------------------------
# cross-section area metrics (slice plane fixed in the parent frame)
# --------------------------------------------------------------------------

def _slice_basis(normal_m, u_hint=None):
    """Orthonormal (normal, u, v) basis for a slice plane.

    ``u_hint`` (e.g. the hinge axis) anchors the ray directions: u is the
    component of the hint perpendicular to the normal, so ray i points the
    same way at rest and at bend — the bend rotation about the hinge axis
    leaves the hinge axis invariant, which is what makes the winsorised
    ray-star's per-direction cap compare like with like.  Without a hint
    the old behaviour (u from world X/Y) is kept.
    """
    nrm = normal_m.normalized()
    if u_hint is not None:
        hint = Vector(u_hint).normalized()
        u = hint - nrm * hint.dot(nrm)
        if u.length > 1e-6:
            u = u.normalized()
            return nrm, u, nrm.cross(u)
    u = Vector((1.0, 0.0, 0.0)) if abs(nrm.x) < 0.9 else Vector((0.0, 1.0, 0.0))
    u = (u - nrm * u.dot(nrm)).normalized()
    return nrm, u, nrm.cross(u)


def _star_area_from_dists(dists_mm, centre_m, normal_m, u_hint=None):
    """Shoelace area (mm^2) of a ray-star polygon from its distances.

    The star points are rebuilt from the distances in the slice-plane
    basis, so the same function serves the raw star and the winsorised
    one.  Returns None if any distance is missing.
    """
    if any(d is None for d in dists_mm):
        return None
    nrm, u, v = _slice_basis(normal_m, u_hint)
    total = 0.0
    n = len(dists_mm)
    for i in range(n):
        a0 = 2.0 * math.pi * i / n
        a1 = 2.0 * math.pi * ((i + 1) % n) / n
        p0 = (u * math.cos(a0) + v * math.sin(a0)) * (dists_mm[i] / 1000.0)
        p1 = (u * math.cos(a1) + v * math.sin(a1)) * (dists_mm[(i + 1) % n]
                                                      / 1000.0)
        total += 0.5 * (p0.cross(p1)).dot(nrm)
    return round(abs(total) * 1e6, 1)


def winsorise_ray_dists(dists_mm, ref_dists_mm, cap=1.4):
    """Cap contaminant rays and interpolate across them (circular).

    A ray is a contaminant when it runs further than ``cap`` x the REST
    radius in the SAME direction (same index — the ray directions are
    hinge-anchored, so index i is the same direction at rest and bent).
    Contaminant runs are replaced by linear interpolation between the
    nearest clean neighbours on either side, wrapping around the ring.
    Returns (new_dists, capped_indices).  If every ray is capped (never
    observed), the originals are returned unchanged.
    """
    n = len(dists_mm)
    capped = []
    for i in range(n):
        d = dists_mm[i]
        r = ref_dists_mm[i] if i < len(ref_dists_mm) else None
        if d is not None and r is not None and d > cap * r:
            capped.append(i)
    if not capped or len(capped) == n:
        return list(dists_mm), []
    capped_set = set(capped)
    out = list(dists_mm)
    for i in capped:
        # nearest clean neighbours, circular
        prev_i = next(j % n for j in range(i - 1, i - n - 1, -1)
                      if j % n not in capped_set)
        next_i = next(j % n for j in range(i + 1, i + n + 1)
                      if j % n not in capped_set)
        # distance along the ring from prev to next through i
        span = (next_i - prev_i) % n
        step = (i - prev_i) % n
        t = step / span if span else 0.5
        d0 = dists_mm[prev_i]
        d1 = dists_mm[next_i]
        out[i] = round(d0 + (d1 - d0) * t, 2) if d0 is not None \
            and d1 is not None else d0
    return out, capped


def ray_star_area(mesh_obj, centre_m, normal_m, n_rays=36, u_hint=None,
                  ref_dists_mm=None):
    """Ray-star cross-section area (mm^2) in the slice plane.

    36 rays from the centre in the plane; the first hit in each direction
    is the exit surface; the shoelace area of the star polygon is the
    cross-section.  Returns {"area_mm2", "hits", "dists_mm", ...}.  A ray
    that misses (open mesh in that direction) reports None.  When
    ``ref_dists_mm`` (the REST star's distances) is given, the winsorised
    area is also computed — contaminant rays capped at 1.4x the rest
    radius in the same direction, interpolated across (see
    :func:`winsorise_ray_dists`) — and returned as
    ``area_winsorised_mm2`` with the ``capped_rays`` indices.
    """
    _update()
    dg = bpy.context.evaluated_depsgraph_get()
    ev = mesh_obj.evaluated_get(dg)
    nrm, u, v = _slice_basis(normal_m, u_hint)
    pts, dists = [], []
    for i in range(n_rays):
        a = 2.0 * math.pi * i / n_rays
        d = (u * math.cos(a) + v * math.sin(a)).normalized()
        hit, loc, *_ = ev.ray_cast(centre_m, d)
        if hit:
            dists.append(round((loc - centre_m).length * 1000.0, 2))
            pts.append(loc)
        else:
            dists.append(None)
    area = _star_area_from_dists(dists, centre_m, nrm, u_hint)
    hit_d = [d for d in dists if d is not None]
    result = {
        "area_mm2": area,
        "hits": len(hit_d),
        "rays": n_rays,
        "dists_mm": dists,
        "mean_r_mm": round(sum(hit_d) / len(hit_d), 2) if hit_d else None,
        "max_r_mm": max(hit_d) if hit_d else None,
    }
    if ref_dists_mm is not None:
        win_dists, capped = winsorise_ray_dists(dists, ref_dists_mm)
        result["area_winsorised_mm2"] = _star_area_from_dists(
            win_dists, centre_m, nrm, u_hint)
        result["capped_rays"] = capped
    return result


def slice_polygon_area(mesh_obj, centre_m, normal_m, u_hint=None):
    """Exact slice-polygon cross-section area (mm^2) — cross-check metric.

    Intersects the evaluated mesh's triangles with the slice plane, chains
    the segments into loops, and returns the nearest CLOSED loop to the
    centre (shoelace area).  Segment endpoints are keyed at 5 decimals
    (0.01 mm) — a 6-decimal key split one real point across a rounding
    boundary on Adri's knee and broke the ring (probe 4) — with a
    nearest-endpoint jump (<= 1 mm) as fallback when a walk dead-ends.
    Returns {"area_mm2" (nearest closed loop or None), "loops": [...],
    "segments", "jumps"}.
    """
    _update()
    dg = bpy.context.evaluated_depsgraph_get()
    ev = mesh_obj.evaluated_get(dg)
    ev.data.calc_loop_triangles()
    nrm, u, v = _slice_basis(normal_m, u_hint)
    segs = []
    for tri in ev.data.loop_triangles:
        idx = tri.vertices
        p = [Vector(ev.data.vertices[i].co) for i in idx]
        d = [(q - centre_m).dot(nrm) for q in p]
        pts = []
        for a in range(3):
            b = (a + 1) % 3
            if d[a] == 0.0:
                pts.append(p[a])
            elif d[a] * d[b] < 0.0:
                t = d[a] / (d[a] - d[b])
                pts.append(p[a] + (p[b] - p[a]) * t)
        if len(pts) == 2 and (pts[0] - pts[1]).length > 1e-9:
            segs.append((pts[0], pts[1]))

    def key(q):
        return (round(q.x, 5), round(q.y, 5), round(q.z, 5))

    adj = defaultdict(list)
    for i, (a, b) in enumerate(segs):
        adj[key(a)].append(i)
        adj[key(b)].append(i)
    used = [False] * len(segs)
    loops = []
    jumps = 0
    for i, (a, b) in enumerate(segs):
        if used[i]:
            continue
        loop = [a, b]
        used[i] = True
        cur = key(b)
        cur_pt = b
        closed = False
        while True:
            nxt = None
            for j in adj[cur]:
                if not used[j]:
                    nxt = j
                    break
            if nxt is None:
                # dead end: jump to the nearest unused endpoint (<= 1 mm)
                best = None
                best_d = 1e-3
                for j, (sa, sb) in enumerate(segs):
                    if used[j]:
                        continue
                    for ep in (sa, sb):
                        dd = (ep - cur_pt).length
                        if dd < best_d:
                            best_d = dd
                            best = (j, ep)
                if best is None:
                    break
                nxt, jump_pt = best
                jumps += 1
                loop.append(jump_pt)
                cur_pt = jump_pt
                cur = key(jump_pt)
                sa, sb = segs[nxt]
                used[nxt] = True
                if key(sa) == cur:
                    loop.append(sb)
                    cur_pt = sb
                    cur = key(sb)
                else:
                    loop.append(sa)
                    cur_pt = sa
                    cur = key(sa)
                if cur == key(loop[0]):
                    closed = True
                    break
                continue
            sa, sb = segs[nxt]
            used[nxt] = True
            if key(sa) == cur:
                loop.append(sb)
                cur_pt = sb
                cur = key(sb)
            else:
                loop.append(sa)
                cur_pt = sa
                cur = key(sa)
            if cur == key(loop[0]):
                closed = True
                break
        loops.append((loop, closed))
    out_loops = []
    for loop, closed in loops:
        if len(loop) < 3:
            continue
        pts2 = [((q - centre_m).dot(u), (q - centre_m).dot(v)) for q in loop]
        area = 0.0
        for k in range(len(pts2)):
            x0, y0 = pts2[k]
            x1, y1 = pts2[(k + 1) % len(pts2)]
            area += x0 * y1 - x1 * y0
        area = abs(area) * 0.5 * 1e6
        cen = sum((Vector(q) for q in loop), Vector((0, 0, 0))) / len(loop)
        out_loops.append({
            "verts": len(loop),
            "closed": closed,
            "area_mm2": round(area, 1),
            "centroid_dist_mm": round((cen - centre_m).length * 1000.0, 1),
        })
    near = [lp for lp in out_loops
            if lp["area_mm2"] > 100.0 and lp["verts"] >= 8 and lp["closed"]]
    near.sort(key=lambda lp: lp["centroid_dist_mm"])
    return {
        "area_mm2": near[0]["area_mm2"] if near else None,
        "nearest_closed": near[0] if near else None,
        "loops": sorted(out_loops, key=lambda lp: lp["centroid_dist_mm"])[:6],
        "segments": len(segs),
        "jumps": jumps,
    }


# --------------------------------------------------------------------------
# fan layout (angles + fractions + tail lengths, all measured)
# --------------------------------------------------------------------------

def fan_layout_for_joint(mesh_obj, arm_obj, joint_info, model,
                         fan_count=FAN_COUNT_DEFAULT):
    """Compute the fan-bone layout for one measured joint.

    Fan ``i`` sits at angle ``i * 180 / (fan_count - 1)`` around the hinge
    axis from the parent-limb direction, sweeping through the bend side;
    its rotation fraction is ``angle / 180``.  Tail length is the measured
    ray exit from the centre in the tail direction, x 0.9 (tails sit just
    inside the surface).  Returns a list of fan dicts.
    """
    centre_m = joint_info["centre_m"]
    parent_dir = joint_info["parent_dir_m"]
    bend_side = joint_info["bend_side_m"]
    child = joint_info["child_bone"]
    fans = []
    for i in range(fan_count):
        angle = i * 180.0 / (fan_count - 1)
        frac = angle / 180.0
        phi = math.radians(angle)
        tail_dir_m = (parent_dir * math.cos(phi)
                      + bend_side * math.sin(phi)).normalized()
        # measured tail length: ray exit in the tail direction, x 0.9
        _update()
        dg = bpy.context.evaluated_depsgraph_get()
        ev = mesh_obj.evaluated_get(dg)
        hit, loc, *_ = ev.ray_cast(centre_m, tail_dir_m)
        if hit:
            tail_mm = (loc - centre_m).length * 1000.0 * 0.9
        else:
            # no exit in this direction (open mesh) — fall back to the
            # mean ray-star radius, recorded as an estimate.
            star = ray_star_area(mesh_obj, centre_m,
                                 joint_info["limb_m"])
            tail_mm = (star["mean_r_mm"] or 50.0) * 0.9
        fans.append({
            "name": fan_bone_name(model, child, angle),
            "angle_deg": round(angle, 2),
            "rotation_fraction": round(frac, 4),
            "tail_length_mm": round(tail_mm, 2),
            "tail_dir_m": tail_dir_m,
        })
    return fans


# --------------------------------------------------------------------------
# roll alignment (fan local X onto the hinge axis, verified numerically)
# --------------------------------------------------------------------------

def align_bone_x_to(edit_bone, target_x):
    """Rotate an edit bone's roll so its local X aligns to ``target_x``.

    ``target_x`` is in armature space.  The roll is corrected iteratively
    against the bone's actual matrix (no convention guessing): apply the
    signed angle about the bone's Y axis, measure, and flip the sign if
    the alignment got worse.  Raises RuntimeError if it cannot align.
    """
    target = target_x.normalized()
    for _ in range(5):
        m = edit_bone.matrix.to_3x3()
        x = (m @ Vector((1.0, 0.0, 0.0))).normalized()
        y = (m @ Vector((0.0, 1.0, 0.0))).normalized()
        dot = max(-1.0, min(1.0, x.dot(target)))
        if dot > 0.999999:
            return {"aligned": True, "dot": round(dot, 6),
                    "roll_deg": round(math.degrees(edit_bone.roll), 3)}
        ang = math.atan2(x.cross(target).dot(y), dot)
        before = dot
        edit_bone.roll += ang
        m2 = edit_bone.matrix.to_3x3()
        x2 = (m2 @ Vector((1.0, 0.0, 0.0))).normalized()
        if x2.dot(target) < before:
            edit_bone.roll -= 2.0 * ang
    m = edit_bone.matrix.to_3x3()
    x = (m @ Vector((1.0, 0.0, 0.0))).normalized()
    dot = x.dot(target)
    if dot <= 0.9999:
        raise RuntimeError("could not align fan bone %r local X to the "
                           "hinge axis (dot %.6f)"
                           % (edit_bone.name, dot))
    return {"aligned": True, "dot": round(dot, 6),
            "roll_deg": round(math.degrees(edit_bone.roll), 3)}


# --------------------------------------------------------------------------
# fan drivers + weight moves
# --------------------------------------------------------------------------

def _fan_driver_fcurves(arm_obj, fan_names):
    """F-curves driving the named fan bones' rotation_euler[0]."""
    out = []
    if arm_obj.animation_data is None:
        return out
    for fc in arm_obj.animation_data.drivers:
        for name in fan_names:
            if fc.data_path == 'pose.bones["%s"].rotation_euler' % name \
                    and fc.array_index == 0:
                out.append(fc)
    return out


def set_fan_drivers_muted(arm_obj, fan_names, mute):
    """Mute/unmute the fan drivers. Returns prior mute states."""
    states = []
    for fc in _fan_driver_fcurves(arm_obj, fan_names):
        states.append((fc, fc.mute))
        fc.mute = mute
    _update()
    return states


def restore_driver_mute(states):
    for fc, was_muted in states:
        fc.mute = was_muted
    _update()


def create_fan_driver(arm_obj, fan_name, child_bone, fraction, axis="X"):
    """Drive one fan bone's local X rotation as ``fraction * bend``.

    ``bend`` is the child bone's local rotation on its bend axis
    (TRANSFORMS, LOCAL_SPACE) — the same variable Tool 1's staged
    drivers read.  The fan bone's local X IS the hinge axis (roll-aligned
    at build), so this rotates the fan about the hinge axis.

    ``axis`` is the joint's MEASURED bend axis ("X"/"Y"/"Z", from the
    preset — see ``build_fans``).  v1.2.0 hard-coded ROT_X here, so
    every Z-bend joint's fans were dead in a fresh build (Mae's knee
    and elbow bend about Z; both W17 lanes had to hand-retarget the
    drivers at runtime after the build).  v1.3.0 reads the measured
    axis, so a fresh build is correct with no retarget step.
    Returns a report dict.
    """
    if axis not in ("X", "Y", "Z"):
        raise ValueError("axis must be X/Y/Z, got %r" % axis)
    pb = arm_obj.pose.bones.get(fan_name)
    if pb is None:
        raise ValueError("fan pose bone %r does not exist" % fan_name)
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
    tgt.transform_type = "ROT_" + axis
    tgt.transform_space = "LOCAL_SPACE"
    drv.expression = "%.6g*bend" % fraction
    _update()
    return {
        "fan_bone": fan_name,
        "driver_joint": child_bone,
        "driver_axis": axis,
        "rotation_fraction": fraction,
        "expression": drv.expression,
    }


def _deform_weights(mesh_obj, arm_obj):
    """Per-vertex [(bone_name, weight)] over deform groups only."""
    bone_names = set(b.name for b in arm_obj.data.bones)
    groups = mesh_obj.vertex_groups
    index_to_bone = {}
    for i, vg in enumerate(groups):
        if vg.name in bone_names:
            index_to_bone[i] = vg.name
    per_vertex = []
    for v in mesh_obj.data.vertices:
        items = [(index_to_bone[g.group], g.weight)
                 for g in v.groups
                 if g.group in index_to_bone and g.weight > 0.0]
        per_vertex.append(items)
    return per_vertex


def compute_weight_moves(mesh_obj, arm_obj, joint_info, fans,
                         cover_meshes=None, cover_clearance_mm=3.0):
    """Work out the re-weighting for one joint (no mesh edits yet).

    Only vertices with MIXED parent/child weights (> 0.01) move: their
    parent+child weight W is redistributed over the two bracketing fans
    by f_v, the unsigned angle of (vertex - centre) vs the parent-limb
    direction / 180 deg.  Total weight is preserved; every other bone's
    weights and every vertex outside the zone are untouched.

    LAYER GUARD (v1.3.0 — Mae Okyra knee, PR #228): on a layered model
    a covered mixed vertex is NEVER moved.  A covered vertex is one
    that lies inside an outer-layer (cover) surface within
    ``cover_clearance_mm`` of it at rest (signed distance in
    [-clearance, 0], measured by BVH against the covers' rest pose).
    The fan scheme holds crease verts near rest while the leg-bone-
    skinned cover folds away — 25.6 mm separation at 120 deg on Mae's
    knee — so the volume-preserving base pokes through the collapsing
    cover and shows as a glossy black wedge.  On a layered model the
    inner layer must collapse WITH its cover (same skinning).

    LAYERED-ALL RULE (v1.3.1 — measured on the Mae re-run): rest-
    coverage UNDERSTATES the verts that must fold with the cover.
    The front-knee verts are bare at rest, but the cover closes over
    them at bend — the guard's first version skipped only 178/365
    mixed knee verts, and the fresh build still showed 108 base-first
    rays at 120 deg (probe9) with a 6.9 mm mean gap to the tight
    (probe6), vs 0 rays / 1.1 mm for the patch lane's manual restore
    of the whole 381-vert fold region.  So once ANY mixed vertex is
    covered at rest (the joint IS layered), ALL mixed vertices keep
    their leg-bone weights — the inner layer folds with its cover
    everywhere in the fold, and volume restoration on a layered joint
    belongs on the OUTER layer, not the base.  Skipped verts are
    listed in ``skipped_covered_verts`` (index -> cover name + signed
    distance, or the layered-all reason for verts bare at rest).
    ``cover_meshes``: None = auto-detect siblings on the same
    armature, [] = guard explicitly disabled.  With no cover meshes
    the guard is a no-op and the return records it as not-run — never
    silent.
    Returns {"moves": {vert: {"parent_w", "child_w", "fans": [(name, w)]}},
    "mixed_verts": n_moved, "mixed_candidates": n_candidates,
    "skipped_covered_verts": {...}, "cover_meshes": [names],
    "cover_clearance_mm": ..., "covered_mixed_verts": n_covered_at_rest,
    "skip_mode": "layered-all"|"none",
    "layer_guard": "ran"|"not-run"|"disabled"}.
    """
    parent = joint_info["parent_bone"]
    child = joint_info["child_bone"]
    centre_m = joint_info["centre_m"]
    limb_m = joint_info["limb_m"]
    parent_dir = joint_info["parent_dir_m"]
    n = len(mesh_obj.data.vertices)
    flat = [0.0] * (3 * n)
    mesh_obj.data.vertices.foreach_get("co", flat)
    pos = [Vector((flat[3 * i], flat[3 * i + 1], flat[3 * i + 2]))
           for i in range(n)]
    per_vertex = _deform_weights(mesh_obj, arm_obj)
    fracs = [f["rotation_fraction"] for f in fans]
    # --- layer guard: resolve covers + rest-pose BVHs (once per call) ---
    covers, cover_note = lg.resolve_cover_meshes(mesh_obj, arm_obj,
                                                 cover_meshes)
    if covers:
        bvhs = lg.cover_bvhs_at_rest(arm_obj, covers)
        guard_status = "ran"
        mw = mesh_obj.matrix_world
    else:
        bvhs = []
        guard_status = ("disabled" if cover_meshes is not None
                        else "not-run (no cover meshes)")
        mw = None
    moves = {}
    skipped = {}
    candidates = 0
    # pass 1: collect the mixed candidates + their rest coverage
    mixed = []  # (index, parent_w, child_w, signed_dist_mm|None, cover|None)
    for i, items in enumerate(per_vertex):
        w = dict(items)
        wp = w.get(parent, 0.0)
        wc = w.get(child, 0.0)
        if wp <= 0.01 or wc <= 0.01:
            continue
        candidates += 1
        sd = None
        cover_name = None
        if bvhs:
            sd, cover_name = lg.signed_cover_distance(bvhs, mw @ pos[i])
        mixed.append((i, wp, wc, sd, cover_name))
    covered = [m for m in mixed
               if m[3] is not None and -cover_clearance_mm <= m[3] <= 0.0]
    layered = bool(covered)
    # pass 2: layered joint -> skip ALL mixed verts (see docstring);
    # otherwise redistribute every mixed vert over its bracketing fans
    for (i, wp, wc, sd, cover_name) in mixed:
        if layered:
            if sd is not None and -cover_clearance_mm <= sd <= 0.0:
                skipped[i] = {"cover": cover_name,
                              "signed_dist_mm": round(sd, 3),
                              "parent_w": wp, "child_w": wc}
            else:
                skipped[i] = {"cover": None,
                              "signed_dist_mm": (round(sd, 3)
                                                 if sd is not None else None),
                              "reason": "layered joint: all mixed verts "
                                        "keep leg weights (cover closes "
                                        "over the fold at bend)",
                              "parent_w": wp, "child_w": wc}
            continue
        rel = pos[i] - centre_m
        if rel.length < 1e-9:
            f_v = 0.5
        else:
            cos_a = max(-1.0, min(1.0,
                                  rel.normalized().dot(parent_dir)))
            f_v = math.degrees(math.acos(cos_a)) / 180.0
        # bracketing fans (fractions are sorted ascending)
        if f_v <= fracs[0]:
            brackets = [(0, 1.0)]
        elif f_v >= fracs[-1]:
            brackets = [(len(fracs) - 1, 1.0)]
        else:
            k = max(j for j in range(len(fracs) - 1)
                    if fracs[j] <= f_v <= fracs[j + 1])
            span = fracs[k + 1] - fracs[k]
            wa = (fracs[k + 1] - f_v) / span
            brackets = [(k, wa), (k + 1, 1.0 - wa)]
        total_w = wp + wc
        fan_ws = [(fans[k]["name"], round(share * total_w, 6))
                  for k, share in brackets]
        moves[i] = {"parent_w": wp, "child_w": wc, "fans": fan_ws,
                    "f_v": round(f_v, 4)}
    return {"moves": moves, "mixed_verts": len(moves),
            "mixed_candidates": candidates,
            "skipped_covered_verts": skipped,
            "cover_meshes": [o.name for o in covers],
            "cover_clearance_mm": cover_clearance_mm,
            "cover_source": cover_note,
            "covered_mixed_verts": len(covered),
            "skip_mode": "layered-all" if layered else "none",
            "layer_guard": guard_status}


def apply_weight_moves_for_joint(mesh_obj, parent_bone, child_bone, moves,
                                 direction):
    """Apply ("fans") or revert ("orig") one joint's weight moves."""
    vg_parent = mesh_obj.vertex_groups.get(parent_bone)
    vg_child = mesh_obj.vertex_groups.get(child_bone)
    if direction == "fans":
        for i, mv in moves.items():
            if vg_parent is not None:
                vg_parent.remove([i])
            if vg_child is not None:
                vg_child.remove([i])
            for fan_name, w in mv["fans"]:
                vg = mesh_obj.vertex_groups.get(fan_name)
                if vg is None:
                    vg = mesh_obj.vertex_groups.new(name=fan_name)
                vg.add([i], w, "REPLACE")
    elif direction == "orig":
        for i, mv in moves.items():
            for fan_name, _w in mv["fans"]:
                vg = mesh_obj.vertex_groups.get(fan_name)
                if vg is not None:
                    vg.remove([i])
            if vg_parent is not None:
                vg_parent.add([i], mv["parent_w"], "REPLACE")
            if vg_child is not None:
                vg_child.add([i], mv["child_w"], "REPLACE")
    else:
        raise ValueError("direction must be 'fans' or 'orig', got %r"
                         % direction)
    _update()


# --------------------------------------------------------------------------
# build one joint's fans (core entry point)
# --------------------------------------------------------------------------

def build_fans(mesh_obj, arm_obj, model, preset_name, side="L",
               fan_count=FAN_COUNT_DEFAULT, manifest=None,
               cover_meshes=None, cover_clearance_mm=3.0):
    """Build every fan bone + driver + weight move for one joint preset.

    Steps: measure the joint (rest frame + transition zone) -> compute the
    fan layout (angles, fractions, measured tail lengths) -> create the
    edit bones (children of the weight-parent, local X roll-aligned to the
    hinge axis, own FAN bone collection) -> create the fan vertex groups
    and re-weight the mixed zone -> create one driver per fan.
    The pose is restored as found.  Returns (entry, build_record).
    Raises ValueError on a missing bone or an existing fan bone.

    ``cover_meshes`` / ``cover_clearance_mm`` are the layer guard (see
    :func:`compute_weight_moves`): outer-layer meshes whose covered
    mixed verts keep their leg-bone weights.  ``None`` auto-detects
    sibling meshes on the same armature; ``[]`` disables the guard.
    The fan drivers read the preset's measured bend axis (v1.3.0 fix —
    no lane-level retarget is needed any more).
    """
    preset = resolve_fan_preset(preset_name, side)
    parent = preset["parent"]
    child = preset["child"]
    for name in (parent, child):
        if name not in arm_obj.data.bones:
            raise ValueError("preset %r needs bone %r, which does not exist "
                             "on armature %r"
                             % (preset_name, name, arm_obj.name))
    joint_info = measure_joint(mesh_obj, arm_obj, preset)
    fans = fan_layout_for_joint(mesh_obj, arm_obj, joint_info, model,
                                fan_count)
    for fan in fans:
        if fan["name"] in arm_obj.data.bones:
            raise ValueError("fan bone %r already exists on armature %r — "
                             "re-running the build must not silently double "
                             "the fan set" % (fan["name"], arm_obj.name))
    to_mesh_dir = _arm_to_mesh_dir(mesh_obj, arm_obj)
    to_arm_dir = to_mesh_dir.inverted()
    centre_a = Vector(arm_obj.data.bones[child].head_local)
    axis_vec = {"X": Vector((1.0, 0.0, 0.0)),
                "Y": Vector((0.0, 1.0, 0.0)),
                "Z": Vector((0.0, 0.0, 1.0))}[preset["axis"]]
    hinge_a = (arm_obj.data.bones[child].matrix_local.to_3x3()
               @ axis_vec).normalized()

    # --- create the edit bones (children of the weight-parent) ---
    saved_pose = snapshot_all_pose(arm_obj)
    roll_reports = []
    try:
        bpy.context.view_layer.objects.active = arm_obj
        bpy.ops.object.mode_set(mode="EDIT")
        try:
            eb_parent = arm_obj.data.edit_bones[parent]
            for fan in fans:
                tail_dir_a = (to_arm_dir @ fan["tail_dir_m"]).normalized()
                eb = arm_obj.data.edit_bones.new(fan["name"])
                eb.head = centre_a
                eb.tail = centre_a + tail_dir_a * (fan["tail_length_mm"]
                                                   / 1000.0)
                eb.parent = eb_parent
                eb.use_deform = True
                roll_reports.append(align_bone_x_to(eb, hinge_a))
        finally:
            bpy.ops.object.mode_set(mode="OBJECT")
    finally:
        restore_all_pose(arm_obj, saved_pose)
    # Own bone collection — the base Rigify layers/collections are
    # untouched (the GLB import carries no collections at all).  The new
    # bones only exist in data.bones AFTER leaving edit mode, so the
    # assignment happens here, not inside the edit-mode block.
    coll = arm_obj.data.collections.get("FAN")
    if coll is None:
        coll = arm_obj.data.collections.new("FAN")
    for fan in fans:
        coll.assign(arm_obj.data.bones[fan["name"]])

    # --- re-weight the mixed zone onto the fans (layer-guarded) ---
    weight_moves = compute_weight_moves(mesh_obj, arm_obj, joint_info, fans,
                                        cover_meshes=cover_meshes,
                                        cover_clearance_mm=cover_clearance_mm)
    for fan in fans:
        if fan["name"] not in mesh_obj.vertex_groups:
            mesh_obj.vertex_groups.new(name=fan["name"])
    apply_weight_moves_for_joint(mesh_obj, parent, child,
                                 weight_moves["moves"], "fans")

    # --- one driver per fan (measured bend axis, v1.3.0) ---
    driver_reports = []
    for fan in fans:
        driver_reports.append(create_fan_driver(
            arm_obj, fan["name"], child, fan["rotation_fraction"],
            axis=preset["axis"]))

    entry = {
        "joint": preset["joint"],
        "parent_bone": parent,
        "child_bone": child,
        "hierarchy_parent": joint_info["hierarchy_parent"],
        "bend_axis": preset["axis"],
        "bend_sign": preset["sign"],
        "driver_axis": preset["axis"],
        "full_bend_deg": preset["full_bend_deg"],
        "centre_mm": joint_info["centre_mm"],
        "hinge_axis": joint_info["hinge_axis"],
        "limb_dir": joint_info["limb_dir"],
        "parent_axis": joint_info["parent_axis"],
        "slice_offset_mm": preset["slice_offset_mm"],
        "parent_plane_offset_mm": preset.get("parent_plane_offset_mm"),
        "child_plane_offset_mm": preset.get("child_plane_offset_mm"),
        "layer_guard": {
            "status": weight_moves["layer_guard"],
            "cover_meshes": weight_moves["cover_meshes"],
            "cover_source": weight_moves["cover_source"],
            "cover_clearance_mm": weight_moves["cover_clearance_mm"],
            "mixed_candidates": weight_moves["mixed_candidates"],
            "moved_verts": weight_moves["mixed_verts"],
            "skipped_covered_verts": len(
                weight_moves["skipped_covered_verts"]),
            "covered_mixed_verts": weight_moves["covered_mixed_verts"],
            "skip_mode": weight_moves["skip_mode"],
        },
        "fan_count": fan_count,
        "fan_bones": [{"name": f["name"], "angle_deg": f["angle_deg"],
                       "rotation_fraction": f["rotation_fraction"],
                       "tail_length_mm": f["tail_length_mm"]}
                      for f in fans],
        "transition_zone": joint_info["transition_zone"],
    }
    if manifest is not None:
        fan_man.add_entry(manifest, entry)
    build_record = {
        "entry": entry,
        "joint_info": {k: v for k, v in joint_info.items()
                       if k not in ("centre_m", "hinge_m", "limb_m",
                                    "parent_dir_m", "bend_side_m")},
        "fans": fans,
        "roll_reports": roll_reports,
        "driver_reports": driver_reports,
        "weight_moves": weight_moves["moves"],
        "skipped_covered_verts": weight_moves["skipped_covered_verts"],
        "layer_guard": {
            "status": weight_moves["layer_guard"],
            "cover_meshes": weight_moves["cover_meshes"],
            "cover_source": weight_moves["cover_source"],
            "cover_clearance_mm": weight_moves["cover_clearance_mm"],
            "mixed_candidates": weight_moves["mixed_candidates"],
            "moved_verts": weight_moves["mixed_verts"],
        },
        "fan_names": [f["name"] for f in fans],
    }
    return entry, build_record


def set_fans_active(mesh_obj, arm_obj, build_record, active):
    """Switch one joint's fans on (fan weights + live drivers) or off.

    Off = the true without-fans baseline on the SAME rig: original
    parent/child weights restored, fan weights removed, fan drivers
    muted.  On = fan weights applied, drivers live.  The mesh pose is
    untouched; the caller poses the joint.
    """
    entry = build_record["entry"]
    parent = entry["parent_bone"]
    child = entry["child_bone"]
    fan_names = build_record["fan_names"]
    if active:
        apply_weight_moves_for_joint(mesh_obj, parent, child,
                                     build_record["weight_moves"], "fans")
        set_fan_drivers_muted(arm_obj, fan_names, False)
    else:
        apply_weight_moves_for_joint(mesh_obj, parent, child,
                                     build_record["weight_moves"], "orig")
        set_fan_drivers_muted(arm_obj, fan_names, True)
    _update()


# --------------------------------------------------------------------------
# volume measurement (one joint, one angle, fans on or off)
# --------------------------------------------------------------------------

def measure_joint_volume(mesh_obj, arm_obj, entry, angle_deg, fans_on=True,
                         ref_ray_dists=None, plane="apex"):
    """Cross-section area of one joint at one bend angle (signed degrees).

    The slice plane is chosen per joint (the plane that ISOLATES the
    joint's tube — validated in probes 5-9, 2026-11-16, by the ring
    closing cleanly and ray<->polygon agreement, never by the area value):
      "apex"   — through the joint centre, normal = the bent tube's
                 centreline tangent at the apex, ``normalize(rest limb
                 dir + current child dir)`` (computed from the CURRENT
                 pose, after posing the child).  At rest the tangent IS
                 the limb direction.  Knee + elbow (polygon primary),
                 wrist flexion (winsorised ray primary).
      "parent" — FIXED in space: normal = the PARENT bone's own axis
                 (its local Y, mesh space — NOT the child's axis
                 reversed; on Adri the wrist's rest angle tilts the
                 child's axis off the parent's, and the child's axis
                 reads 189% where the parent's reads 95%), centre =
                 joint centre + parent axis x ``parent_plane_offset_mm``
                 (wrist extension: -15 mm up the forearm, where the hand
                 clears it).
      "child"  — travels with the child: normal = the CURRENT child
                 direction, centre = joint centre + child dir x
                 ``child_plane_offset_mm`` (thigh: +120 mm — the first
                 offset where the tube separates from the pelvic blob).
    A fixed plane is NOT a cross-section at large bends (265% of rest at
    120 deg knee bend — the folded shin crosses it lengthwise), and the
    child plane at small offsets is contaminated by the folded parent
    (307% at +10 mm).  Poses ONLY the child bone, measures, and restores
    it.  The ray directions are anchored to the hinge axis (invariant
    under the bend), so the winsorised ray-star (when ``ref_ray_dists`` —
    the REST star's distances — is given) caps contaminant rays against
    the rest radius in the SAME direction.
    Returns {"angle_deg", "fans_on", "plane", "tangent",
    "ray_star", "polygon"}.
    """
    centre_m = Vector((entry["centre_mm"][0] / 1000.0,
                       entry["centre_mm"][1] / 1000.0,
                       entry["centre_mm"][2] / 1000.0))
    limb_m = Vector(entry["limb_dir"]).normalized()
    hinge_m = Vector(entry["hinge_axis"]).normalized()
    token = pose_child(arm_obj, entry["child_bone"],
                       entry["bend_axis"], angle_deg)
    try:
        # current child direction in mesh space (from the posed bone)
        pb = arm_obj.pose.bones[entry["child_bone"]]
        q = (arm_obj.matrix_world @ pb.matrix).to_quaternion()
        child_dir_w = q @ Vector((0.0, 1.0, 0.0))
        child_dir_m = (mesh_obj.matrix_world.inverted().to_3x3()
                       @ child_dir_w).normalized()
        if plane == "apex":
            normal_m = (limb_m + child_dir_m).normalized()
            plane_centre_m = centre_m + limb_m * (
                entry.get("slice_offset_mm", 0.0) / 1000.0)
        elif plane == "parent":
            # the PARENT bone's own axis (NOT the child's axis reversed —
            # on Adri the wrist's rest angle tilts the child's axis off
            # the parent's; the child's axis reads 189% here, the
            # parent's 95% — probe 8 / test run 3).
            parent_axis_m = Vector(entry["parent_axis"]) \
                if entry.get("parent_axis") else limb_m
            normal_m = parent_axis_m.normalized()
            plane_centre_m = centre_m + normal_m * (
                entry.get("parent_plane_offset_mm", 0.0) / 1000.0)
        elif plane == "child":
            normal_m = child_dir_m
            plane_centre_m = centre_m + child_dir_m * (
                entry.get("child_plane_offset_mm", 0.0) / 1000.0)
        else:
            raise ValueError("plane must be 'apex'/'parent'/'child', "
                             "got %r" % plane)
        ray = ray_star_area(mesh_obj, plane_centre_m, normal_m,
                            u_hint=hinge_m)
        # winsorised star: contaminant rays capped against the REST
        # radius in the same direction; without a rest reference the star
        # is winsorised against itself (a no-op — nothing exceeds 1.4x
        # itself), so the key is always present.
        ref = ref_ray_dists if ref_ray_dists is not None \
            else ray["dists_mm"]
        win_dists, capped = winsorise_ray_dists(ray["dists_mm"], ref)
        ray["area_winsorised_mm2"] = _star_area_from_dists(
            win_dists, plane_centre_m, normal_m, hinge_m)
        ray["capped_rays"] = capped
        poly = slice_polygon_area(mesh_obj, plane_centre_m, normal_m,
                                  u_hint=hinge_m)
    finally:
        restore_pose_token(arm_obj, token)
    return {"angle_deg": angle_deg, "fans_on": fans_on,
            "plane": plane,
            "tangent": [round(v, 4) for v in normal_m],
            "plane_centre_mm": [round(v * 1000.0, 2)
                                for v in plane_centre_m],
            "ray_star": ray, "polygon": poly}


# --------------------------------------------------------------------------
# operators + panel (thin wrappers over the core above)
# --------------------------------------------------------------------------

class W18_OT_build_fans(bpy.types.Operator):
    """Build every fan bone + driver + weight move for one joint preset"""
    bl_idname = "w18.build_fans"
    bl_label = "Build Joints Fans (Preset)"
    bl_options = {"REGISTER", "UNDO"}

    mesh_name: bpy.props.StringProperty(name="Mesh", default="Adri Mesh")
    armature_name: bpy.props.StringProperty(name="Armature", default="Adri Rig")
    model: bpy.props.StringProperty(name="Model", default="adri")
    preset: bpy.props.EnumProperty(
        name="Joint (Spec C Tool 3)",
        items=[(k, k, v["notes"]) for k, v in FAN_PRESETS.items()],
        default="knee")
    side: bpy.props.EnumProperty(
        name="Side",
        items=[("L", "Left", ""), ("R", "Right", "")],
        default="L")
    fan_count: bpy.props.IntProperty(name="Fan Bones Per Joint",
                                     default=FAN_COUNT_DEFAULT,
                                     min=3, max=9)
    manifest_path: bpy.props.StringProperty(
        name="Manifest Path (joints-fans/v1, optional)",
        default="",
        description="If set, the fan layout is appended to this "
                    "joints-fans/v1 manifest (created if missing)")

    def execute(self, context):
        mesh_obj = bpy.data.objects.get(self.mesh_name)
        arm_obj = bpy.data.objects.get(self.armature_name)
        if mesh_obj is None or arm_obj is None:
            self.report({"ERROR"}, "mesh or armature not found")
            return {"CANCELLED"}
        manifest = None
        if self.manifest_path:
            import os
            from . import fan_layout as fan_man
            if os.path.exists(self.manifest_path):
                manifest = fan_man.load_manifest(self.manifest_path)
            else:
                manifest = fan_man.new_manifest(
                    self.model, self.armature_name, self.mesh_name,
                    licence_note="joints-fans/v1 — original measurements on "
                    "our own models; the joints-fan idea is public "
                    "behaviour of the paid reference (methods reference "
                    "only).")
        try:
            entry, rec = build_fans(
                mesh_obj, arm_obj, self.model, self.preset, self.side,
                fan_count=self.fan_count, manifest=manifest)
        except (ValueError, RuntimeError) as exc:
            self.report({"ERROR"}, str(exc))
            return {"CANCELLED"}
        if manifest is not None:
            from . import fan_layout as fan_man
            fan_man.save_manifest(manifest, self.manifest_path)
        self.report({"INFO"},
                    "built %d fan bones for %s (%s); layer guard %s: "
                    "%d moved / %d skipped covered (covers: %s)"
                    % (entry["fan_count"], self.preset, self.side,
                       rec["layer_guard"]["status"],
                       rec["layer_guard"]["moved_verts"],
                       len(rec["skipped_covered_verts"]),
                       ", ".join(rec["layer_guard"]["cover_meshes"])
                       or "none"))
        return {"FINISHED"}


class W18_OT_measure_fans(bpy.types.Operator):
    """Measure one joint's cross-section area at rest and at full bend"""
    bl_idname = "w18.measure_fans"
    bl_label = "Measure Joint Volume"
    bl_options = {"REGISTER", "UNDO"}

    mesh_name: bpy.props.StringProperty(name="Mesh", default="Adri Mesh")
    armature_name: bpy.props.StringProperty(name="Armature", default="Adri Rig")
    preset: bpy.props.EnumProperty(
        name="Joint (Spec C Tool 3)",
        items=[(k, k, v["notes"]) for k, v in FAN_PRESETS.items()],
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
            preset = resolve_fan_preset(self.preset, self.side)
            info = measure_joint(mesh_obj, arm_obj, preset)
            entry = {
                "child_bone": preset["child"],
                "bend_axis": preset["axis"],
                "bend_sign": preset["sign"],
                "centre_mm": info["centre_mm"],
                "limb_dir": info["limb_dir"],
                "slice_offset_mm": preset["slice_offset_mm"],
            }
            saved = zero_all_pose(arm_obj)
            try:
                rest = measure_joint_volume(mesh_obj, arm_obj, entry, 0.0)
                bent = measure_joint_volume(
                    mesh_obj, arm_obj, entry,
                    preset["sign"] * preset["full_bend_deg"],
                    ref_ray_dists=rest["ray_star"]["dists_mm"])
            finally:
                restore_all_pose(arm_obj, saved)
        except (ValueError, RuntimeError) as exc:
            self.report({"ERROR"}, str(exc))
            return {"CANCELLED"}
        self.report({"INFO"},
                    "%s rest %.1f mm2 (poly) | bent %d deg %.1f mm2 (poly, "
                    "apex plane) — ray-star %.1f mm2"
                    % (self.preset, rest["polygon"]["area_mm2"] or -1,
                       preset["sign"] * preset["full_bend_deg"],
                       bent["polygon"]["area_mm2"] or -1,
                       bent["ray_star"]["area_mm2"] or -1))
        return {"FINISHED"}


class W18_PT_joints_fans(bpy.types.Panel):
    """Sidebar panel: build fan bones, measure joint volume."""
    bl_label = "W18 Joints Fans (Tool 3)"
    bl_idname = "W18_PT_joints_fans"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "W18 Correctives"

    def draw(self, context):
        layout = self.layout
        layout.label(text="Joints fans — Tool 3 (volume preservation)")
        layout.label(text="Fan fractions follow the angle around the")
        layout.label(text="hinge axis; the area is measured, not felt.")
        layout.operator("w18.build_fans", text="Build Fans From Preset")
        layout.operator("w18.measure_fans", text="Measure Joint Volume")


_CLASSES = (
    W18_OT_build_fans,
    W18_OT_measure_fans,
    W18_PT_joints_fans,
)


def register():
    for cls in _CLASSES:
        bpy.utils.register_class(cls)


def unregister():
    for cls in reversed(_CLASSES):
        bpy.utils.unregister_class(cls)
