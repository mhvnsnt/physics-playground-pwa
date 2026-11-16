#!/usr/bin/env python3
"""Face calibration probe (models-do-top15). RUNS INSIDE BLENDER ONLY.
Rotates a SET of bones together (e.g. all upper-eyelid bones) at several
scales on axes 0 and 2, and reports the mean displacement of their
vertex-group verts (world space), plus the rest eye-opening height
(upper-lid mean Z minus lower-lid mean Z) for the blink target.
Usage:
  blender --background <blend> --python probe_face_cal.py -- \
    --mesh tsuyu \
    --bones "Head_eyelid_left_upper_1a,Head_eyelid_left_upper_1b,Head_eyelid_left_upper_1c,Head_eyelid_left_upper_1d,Head_eyelid_left_inner,Head_eyelid_left_outer" \
    --ref-bones "Head_eyelid_left_lower_1a,Head_eyelid_left_lower_1b,Head_eyelid_left_lower_1c,Head_eyelid_left_lower_1d" \
    --scales "0.35,0.7,1.0,1.4"
"""
import argparse, json, sys

import bpy


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:]
    p = argparse.ArgumentParser()
    p.add_argument("--mesh", required=True)
    p.add_argument("--bones", required=True)
    p.add_argument("--ref-bones", default="")
    p.add_argument("--scales", default="0.35,0.7,1.0,1.4")
    return p.parse_args(argv)


def main():
    a = parse_args()
    arm = next((o for o in bpy.data.objects if o.type == "ARMATURE"), None)
    mesh_ob = bpy.data.objects.get(a.mesh)
    if arm is None or mesh_ob is None:
        raise SystemExit("armature or mesh not found")
    # remove driver-controlled Mask modifiers (probe context; never saved)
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

    def group_verts(names):
        out = {}
        for name in names:
            grp = mesh_ob.vertex_groups.get(name)
            if grp is None:
                continue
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

    bones = [x.strip() for x in a.bones.split(",") if x.strip()]
    idx_w = group_verts(bones)
    ref_w = group_verts([x.strip() for x in a.ref_bones.split(",")
                         if x.strip()]) if a.ref_bones else {}
    base = mean_pos(idx_w)
    eye_h = None
    if ref_w:
        eye_h = round(base[2] - mean_pos(ref_w)[2], 4)
    pbs = [pb[n] for n in bones if n in pb]
    for b in pbs:
        b.rotation_mode = "XYZ"
    res = {"rest_eye_height_m": eye_h, "verts": len(idx_w)}
    for axis in (0, 2):
        for sc in [float(x) for x in a.scales.split(",")]:
            for b in pbs:
                b.rotation_euler = (0, 0, 0)
                b.rotation_euler[axis] = sc
            bpy.context.view_layer.update()
            p = mean_pos(idx_w)
            res["axis%d_%.2f" % (axis, sc)] = [
                round(p[k] - base[k], 4) for k in range(3)]
    for b in pbs:
        b.rotation_euler = (0, 0, 0)
    bpy.ops.object.mode_set(mode="OBJECT")
    print("FACE_CAL_PROBE " + json.dumps(res))


main()
