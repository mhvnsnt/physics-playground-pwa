"""Probe v3 (definitive): bone-level chain + fresh depsgraph mesh check, on SOURCE blend.
Usage: blender -b -t 1 --python probe_fk3.py -- <src.blend> <out.json>
"""
import bpy, sys, json
argv = sys.argv[sys.argv.index("--") + 1:]
WORK, OUT = argv[0], argv[1]
bpy.ops.wm.open_mainfile(filepath=WORK)
arm = max((o for o in bpy.data.objects if o.type == 'ARMATURE'), key=lambda o: len(o.pose.bones))
body = next((o for o in bpy.data.objects if o.type == 'MESH' and o.name.endswith('.Body')), None)
pb = arm.pose.bones
rep = {"rig": arm.name}
def parent_of(bn):
    b = pb.get(bn)
    return b.parent.name if b and b.parent else None
for bn in ["DEF-upper_arm.L", "upper_arm_tweak.L", "ORG-upper_arm.L", "upper_arm_fk.L",
           "upper_arm_ik.L", "DEF-thigh.L", "thigh_tweak.L", "ORG-thigh.L", "thigh_fk.L",
           "DEF-spine", "hips", "torso", "chest", "root"]:
    rep["parent_" + bn] = parent_of(bn)
rep["arm_mods"] = []
for m in body.modifiers:
    if m.type == 'ARMATURE':
        rep["arm_mods"].append({"object": m.object.name if m.object else None,
                                "use_vertex_groups": m.use_vertex_groups,
                                "use_bone_envelopes": m.use_bone_envelopes,
                                "show_viewport": m.show_viewport, "show_render": m.show_render})
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode='POSE')
def bone_mats():
    bpy.context.view_layer.update()
    out = {}
    for bn in ["DEF-upper_arm.L", "upper_arm_tweak.L", "ORG-upper_arm.L", "upper_arm_fk.L", "upper_arm_ik.L"]:
        b = pb.get(bn)
        if b:
            m = b.matrix
            out[bn] = [round(m[0][3], 3), round(m[1][3], 3), round(m[2][3], 3)]
    return out
def mesh_track():
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    ev = body.evaluated_get(dg)
    mw = ev.matrix_world
    pts = [mw @ v.co for v in ev.data.vertices]
    xs = [q.x for q in pts]; ys = [q.y for q in pts]; zs = [q.z for q in pts]
    return [round(min(xs), 3), round(max(xs), 3), round(min(ys), 3),
            round(max(ys), 3), round(min(zs), 3), round(max(zs), 3)]
base_mats = bone_mats()
base_mesh = mesh_track()
rep["base_mats"] = base_mats
rep["base_mesh"] = base_mesh
tests = {}
for bn, axis, ang in [("upper_arm_fk.L", 'Z', 0.5), ("upper_arm_tweak.L", 'Z', 0.5),
                      ("DEF-upper_arm.L", 'Z', 0.5), ("thigh_fk.L", 'X', -0.5)]:
    b = pb.get(bn)
    if not b:
        tests[bn] = "no bone"; continue
    b.rotation_mode = 'XYZ'
    old = tuple(b.rotation_euler)
    e = list(old); e['XYZ'.index(axis)] += ang
    b.rotation_euler = e
    mats = bone_mats()
    mesh = mesh_track()
    tests[bn] = {"mats": mats,
                 "mesh_delta": [round(mesh[i] - base_mesh[i], 4) for i in range(6)]}
    b.rotation_euler = old
    bpy.context.view_layer.update()
rep["tests"] = tests
json.dump(rep, open(OUT, "w"), indent=1)
print("PROBE3_DONE")
print(json.dumps(rep, indent=1))
