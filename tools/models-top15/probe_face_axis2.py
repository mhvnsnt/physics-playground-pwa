#!/usr/bin/env python3
"""Face-axis probe v2 (models-do-top15). RUNS INSIDE BLENDER ONLY, NO RENDER.
Measures REAL MESH movement: for each named pose bone, rotates it +/-0.35
rad on each local axis and reports the weighted mean displacement of the
mesh verts in that bone's vertex group (world space).
Blink = upper-lid verts move DOWN (-Z); jaw open = jaw verts move DOWN.
Usage:
  blender --background <blend> --python probe_face_axis2.py -- \
    --mesh tsuyu --bones "Head_eyelid_left_upper_1b,Head_eyelid_left_lower_1b,Jaw,Head_lip_corner_left"
"""
import argparse, json, sys

import bpy
import mathutils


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
    # Mask modifiers (Pond: body verts hidden under the suit) are
    # DRIVER-controlled by the rig's "[Hero] Suit/Gloves/Boots" props, and
    # in a probe context (no render) the drivers do not re-evaluate after
    # the props change — so REMOVE the show_viewport/show_render drivers
    # on the Mask modifiers in this throwaway session (file never saved)
    # and disable the masks directly, so the evaluated mesh keeps all
    # its verts and indices line up with the original mesh.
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
    bpy.context.view_layer.update()
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="POSE")
    pb = arm.pose.bones
    out = {}
    for name in [x.strip() for x in a.bones.split(",") if x.strip()]:
        b = pb.get(name)
        grp = mesh_ob.vertex_groups.get(name)
        if b is None or grp is None:
            out[name] = "MISSING bone=%s group=%s" % (b is not None,
                                                      grp is not None)
            continue
        # rest positions of group verts (world space), with weights
        idx_w = []
        for v in mesh_ob.data.vertices:
            for g in v.groups:
                if g.group == grp.index and g.weight > 0.1:
                    idx_w.append((v.index, g.weight))
        if not idx_w:
            out[name] = "NO GROUP VERTS"
            continue
        mw = mesh_ob.matrix_world

        def mean_pos():
            deps = bpy.context.evaluated_depsgraph_get()
            ev = mesh_ob.evaluated_get(deps)
            md = ev.data
            tot = [0.0, 0.0, 0.0]
            wsum = 0.0
            for i, w in idx_w:
                p = mw @ md.vertices[i].co
                for k in range(3):
                    tot[k] += p[k] * w
                wsum += w
            return [t / wsum for t in tot] if wsum else [0, 0, 0]

        base = mean_pos()
        b.rotation_mode = "XYZ"
        res = {}
        for axis in range(3):
            for sign in (1, -1):
                b.rotation_euler = (0, 0, 0)
                b.rotation_euler[axis] = sign * a.scale
                bpy.context.view_layer.update()
                p = mean_pos()
                res["axis%d%s" % (axis, "+" if sign > 0 else "-")] = [
                    round(p[k] - base[k], 4) for k in range(3)]
        b.rotation_euler = (0, 0, 0)
        out[name] = res
    bpy.ops.object.mode_set(mode="OBJECT")
    print("FACE_AXIS2_PROBE " + json.dumps(out))


main()
