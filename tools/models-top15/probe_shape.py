#!/usr/bin/env python3
"""Shape-key effect probe (models-do-top15). RUNS INSIDE BLENDER ONLY.
Sets each named shape key to 1.0 in turn and reports the mean displacement
of a vertex-group's verts (world space) — measures whether a morph
actually moves the face (e.g. does 'eye-blink-left' close the eye?).
Usage:
  blender --background <blend> --python probe_shape.py -- \
    --mesh tsuyu \
    --keys "Blink,eye-blink-left,eye-blink-right,eyes-blink-happy" \
    --bones "Head_eyelid_left_upper_1a,Head_eyelid_left_upper_1b,Head_eyelid_left_upper_1c,Head_eyelid_left_upper_1d,Head_eyelid_left_inner,Head_eyelid_left_outer"
"""
import argparse, json, sys

import bpy


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:]
    p = argparse.ArgumentParser()
    p.add_argument("--mesh", required=True)
    p.add_argument("--keys", required=True)
    p.add_argument("--bones", required=True)
    return p.parse_args(argv)


def main():
    a = parse_args()
    mesh_ob = bpy.data.objects.get(a.mesh)
    if mesh_ob is None or not mesh_ob.data.shape_keys:
        raise SystemExit("mesh or shape keys not found")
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
    mw = mesh_ob.matrix_world
    idx_w = {}
    for name in [x.strip() for x in a.bones.split(",") if x.strip()]:
        grp = mesh_ob.vertex_groups.get(name)
        if grp is None:
            continue
        for v in mesh_ob.data.vertices:
            for g in v.groups:
                if g.group == grp.index and g.weight > 0.1:
                    idx_w[v.index] = max(idx_w.get(v.index, 0), g.weight)

    def mean_pos():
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

    base = mean_pos()
    res = {}
    sk = mesh_ob.data.shape_keys
    for key in [x.strip() for x in a.keys.split(",") if x.strip()]:
        kb = sk.key_blocks.get(key)
        if kb is None:
            res[key] = "MISSING"
            continue
        kb.value = 1.0
        bpy.context.view_layer.update()
        p = mean_pos()
        res[key] = [round(p[k] - base[k], 4) for k in range(3)]
        kb.value = 0.0
    print("SHAPE_PROBE " + json.dumps(res))


main()
