#!/usr/bin/env python3
"""Limb-axis probe (models-do-top15). RUNS INSIDE BLENDER ONLY, NO RENDER.
Clears the armature's own action first (otherwise it overrides manual
rotations), then rotates each named bone +/-0.35 rad on each local axis
and reports the weighted mean displacement of its vertex-group verts
(world space). The axis with the biggest vertical (Z) move is the swing
axis; an axis that moves nothing is the bone's long axis (twist).
Usage:
  blender --background <blend> --python probe_limbs.py -- \
    --mesh tsuyu --bones "upper_arm.L,forearm.L,thigh.L,shin.L,spine.001,spine.003,Face"
"""
import argparse, json, sys

import bpy


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:]
    p = argparse.ArgumentParser()
    p.add_argument("--mesh", required=True)
    p.add_argument("--bones", required=True)
    p.add_argument("--scale", type=float, default=0.35)
    return p.parse_args(argv)


def main():
    a = parse_args()
    arm = next((o for o in bpy.data.objects if o.type == "ARMATURE"), None)
    mesh_ob = bpy.data.objects.get(a.mesh)
    if arm is None or mesh_ob is None:
        raise SystemExit("armature or mesh not found")
    # the file's own action (e.g. PondStep) would override manual rotations
    if arm.animation_data and arm.animation_data.action:
        arm.animation_data.action = None
    # IK constraints (Pond: forearm/shin/hand/foot IK, chain 3) override
    # FK rotations on the whole limb chain — mute them in this throwaway
    # session (file never saved) so the FK swing axis can be measured.
    # Kiriko Genesis: deform bones carry COPY_TRANSFORMS (+COPY_LOCATION)
    # from the Rigify DEF bones — same override problem, same fix: mute
    # them in the probe session so manual FK rotation reaches the mesh.
    # Kiriko shins add STRETCH_TO (target DEF-shin.L.001) which pins the
    # bone's direction — mute it too or the shin measures dead on every
    # axis (axis 1 twist is the only move that survives STRETCH_TO).
    for b in arm.pose.bones:
        for c in b.constraints:
            if c.type in ("IK", "COPY_TRANSFORMS", "COPY_LOCATION",
                          "COPY_ROTATION", "STRETCH_TO", "DAMPED_TRACK",
                          "TRACK_TO"):
                c.mute = True
    if mesh_ob.animation_data:
        for d in list(mesh_ob.animation_data.drivers):
            if d.data_path.startswith('modifiers[') and (
                    d.data_path.endswith('show_render') or
                    d.data_path.endswith('show_viewport')):
                mesh_ob.animation_data.drivers.remove(d)
    for m in mesh_ob.modifiers:
        if m.type == "MASK":
            m.show_viewport = False
            m.show_render = False
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="POSE")
    pb = arm.pose.bones
    mw = mesh_ob.matrix_world

    def group_verts(name):
        grp = mesh_ob.vertex_groups.get(name)
        out = {}
        if grp is None:
            return out
        for v in mesh_ob.data.vertices:
            for g in v.groups:
                if g.group == grp.index and g.weight > 0.1:
                    out[v.index] = max(out.get(v.index, 0), g.weight)
        return out

    def mean_pos(idx_w):
        deps = bpy.context.evaluated_depsgraph_get()
        md = mesh_ob.evaluated_get(deps).data
        tot = [0.0, 0.0, 0.0]
        wsum = 0.0
        for i, w in idx_w.items():
            p = mw @ md.vertices[i].co
            for k in range(3):
                tot[k] += p[k] * w
            wsum += w
        return [t / wsum for t in tot] if wsum else [0, 0, 0]

    out = {}
    for name in [x.strip() for x in a.bones.split(",") if x.strip()]:
        b = pb.get(name)
        idx_w = group_verts(name)
        if b is None or not idx_w:
            out[name] = "MISSING bone=%s verts=%d" % (b is not None,
                                                      len(idx_w))
            continue
        base = mean_pos(idx_w)
        b.rotation_mode = "XYZ"
        res = {}
        for axis in range(3):
            for sign in (1, -1):
                b.rotation_euler = (0, 0, 0)
                b.rotation_euler[axis] = sign * a.scale
                bpy.context.view_layer.update()
                p = mean_pos(idx_w)
                res["axis%d%s" % (axis, "+" if sign > 0 else "-")] = [
                    round(p[k] - base[k], 4) for k in range(3)]
        b.rotation_euler = (0, 0, 0)
        out[name] = res
    bpy.ops.object.mode_set(mode="OBJECT")
    print("LIMB_PROBE " + json.dumps(out))


main()
