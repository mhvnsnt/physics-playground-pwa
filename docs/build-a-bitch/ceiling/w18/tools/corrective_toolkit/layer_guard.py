"""Shared outer-layer helpers for the W18 corrective toolkit (v1.3.0).

Added by the W17 toolkit-fix lane (2026-11-17) for two measured defects
on layered models (Mae Okyra, PR #228 root-cause report):

- The fan build re-weighted the base mesh's fold verts onto fan bones
  while the outer layers (TightUndie, boot) kept leg-bone skinning.
  The fan scheme holds crease verts near rest while the leg-bone-skinned
  cover folds away — 25.6 mm separation at 120 deg on Mae's knee — so
  the volume-preserving base pokes through the collapsing cover and
  shows as a glossy black wedge.  On a layered model, volume
  preservation on the INNER layer is actively harmful: the inner layer
  must collapse WITH its cover (same skinning) or it pokes through.
- Corrective (JCM) keys were never clearance-checked against outer
  layers at build time: Mae's knee_120 key pushed 4 verts 1.4-3.7 mm
  outside the boot (clearance there is only 2.4-3.9 mm).

This module holds the shared cover machinery both fixes use:

- :func:`detect_cover_meshes` — sibling meshes on the same armature.
- :func:`cover_bvhs_at_rest` — world-space BVHs of the covers at the
  rest pose (the pose is snapshotted, zeroed, and restored here, so the
  caller never has to be in the rest pose already).
- :func:`signed_cover_distance` — signed distance from a world point to
  the nearest cover surface (negative = inside the cover).

A vertex is COVERED when it lies inside a cover surface within
``cover_clearance_mm`` of it (signed distance in [-clearance, 0]).
Covered vertices are the ones the fan build must not steal and the key
clamp must protect.  A single-layer model has no cover meshes, so the
guard is a no-op there — and every build records whether the guard ran,
on which meshes, and why not, so a layered build can never silently
ship unchecked.
"""

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree


def detect_cover_meshes(mesh_obj, arm_obj):
    """Sibling meshes deformed by the same armature (excluding the mesh).

    A mesh counts as a cover candidate when it carries an Armature
    modifier targeting ``arm_obj``.  Face rigs, hair rigs, and other
    armatures are excluded by the modifier target, not by name.
    Returns a list of mesh objects (possibly empty).
    """
    out = []
    for ob in bpy.data.objects:
        if ob.type != "MESH" or ob is mesh_obj:
            continue
        for mod in ob.modifiers:
            if mod.type == "ARMATURE" and mod.object is arm_obj:
                out.append(ob)
                break
    return out


def resolve_cover_meshes(mesh_obj, arm_obj, cover_meshes):
    """Normalise the ``cover_meshes`` argument to (meshes, source_note).

    ``None``  -> auto-detect siblings on the same armature (used, and
                 recorded by name — never silent).
    ``[]``    -> the guard is explicitly disabled (recorded as disabled).
    ``list``  -> used exactly as given.
    """
    if cover_meshes is None:
        found = detect_cover_meshes(mesh_obj, arm_obj)
        return found, ("auto-detected siblings on armature %r"
                       % arm_obj.name)
    if len(cover_meshes) == 0:
        return [], "explicitly disabled (cover_meshes=[])"
    return list(cover_meshes), "explicitly given"


def _snapshot_pose(arm_obj):
    saved = {}
    for pb in arm_obj.pose.bones:
        saved[pb.name] = (pb.rotation_mode,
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
    bpy.context.view_layer.update()


def cover_bvhs_at_rest(arm_obj, cover_meshes):
    """World-space BVHs of the covers, evaluated at the rest pose.

    The pose is snapshotted, zeroed, and restored inside this call, so
    the BVHs always describe the covers at rest regardless of the pose
    the caller is in.  Returns [(mesh_obj, BVHTree)].  An empty cover
    list returns [].
    """
    if not cover_meshes:
        return []
    saved = _snapshot_pose(arm_obj)
    try:
        for pb in arm_obj.pose.bones:
            pb.rotation_mode = "XYZ"
            pb.rotation_euler = (0.0, 0.0, 0.0)
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        out = []
        for ob in cover_meshes:
            bvh = BVHTree.FromObject(ob, dg)
            out.append((ob, bvh))
        return out
    finally:
        _restore_pose(arm_obj, saved)


def signed_cover_distance(bvhs, world_co):
    """Signed distance (mm) from a world point to the nearest cover.

    ``bvhs`` is the list from :func:`cover_bvhs_at_rest`.  Returns
    (signed_mm, cover_name) for the nearest cover surface, or
    (None, None) when there is no cover.  Negative = the point is
    INSIDE the cover (behind its outward-facing surface); positive =
    outside it.  The magnitude is the distance to the nearest point on
    the cover surface.
    """
    best = None
    best_name = None
    for ob, bvh in bvhs:
        loc, nrm, _idx, _dist = bvh.find_nearest(world_co)
        if loc is None:
            continue
        sd = (world_co - Vector(loc)).dot(Vector(nrm)) * 1000.0
        if best is None or abs(sd) < abs(best):
            best = sd
            best_name = ob.name
    if best is None:
        return None, None
    return best, best_name


def is_covered(bvhs, world_co, clearance_mm):
    """True when the point is inside a cover within ``clearance_mm``.

    Covered = signed distance in [-clearance, 0]: the cover surface
    sits just outside the point.  A point deeper inside than the
    clearance, or outside the cover entirely, is not covered — the
    cover is not the surface that hides it.
    """
    sd, _name = signed_cover_distance(bvhs, world_co)
    if sd is None:
        return False
    return -clearance_mm <= sd <= 0.0
