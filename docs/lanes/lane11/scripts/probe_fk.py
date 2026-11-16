"""Probe how Jessy-style Rigify FK bones drive the mesh (working copy, no save).
Usage: blender -b -t 1 --python probe_fk.py -- <work.blend> <out.json>
Reports: vertex groups on the body mesh; constraints on arm chain bones;
rig custom properties (IK/FK switches); and measured mesh movement when
rotating FK, IK, ORG and DEF arm bones on each local axis.
"""
import bpy, sys, json, mathutils
argv = sys.argv[sys.argv.index("--") + 1:]
WORK, OUT = argv[0], argv[1]
bpy.ops.wm.open_mainfile(filepath=WORK)
arm = max((o for o in bpy.data.objects if o.type == 'ARMATURE'), key=lambda o: len(o.pose.bones))
body = next((o for o in bpy.data.objects if o.type == 'MESH' and o.name.endswith('.Body')), None)
rep = {"rig": arm.name}
rep["body_vertex_groups"] = []
# vertex groups actually used by body mesh (sample all verts cheaply via groups on first verts + full set)
if body:
    used = set()
    for v in body.data.vertices:
        for g in v.groups:
            used.add(body.vertex_groups[g.group].name)
    rep["body_vertex_groups"] = sorted(used)
pb = arm.pose.bones
def cons(bn):
    b = pb.get(bn)
    if not b: return None
    return [{"type": c.type, "target": c.target.name if getattr(c, 'target', None) else None,
             "subtarget": getattr(c, 'subtarget', ''), "influence": round(c.influence, 3)}
            for c in b.constraints]
for bn in ["upper_arm_fk.L", "upper_arm_ik.L", "ORG-upper_arm.L", "DEF-upper_arm.L",
           "forearm_fk.L", "DEF-forearm.L", "hand_fk.L", "DEF-hand.L",
           "thigh_fk.L", "DEF-thigh.L", "shin_fk.L", "DEF-shin.L"]:
    rep["constraints_" + bn] = cons(bn)
rep["rig_custom_props"] = {k: str(v)[:80] for k, v in arm.items()} if hasattr(arm, 'items') else {}
# also pose-bone custom props on a few bones (IK/FK switches often live on rig or bone)
rep["bone_custom_props"] = {}
for bn in ["upper_arm_fk.L", "upper_arm_ik.L", "hand_ik.L"]:
    b = pb.get(bn)
    if b:
        rep["bone_custom_props"][bn] = {k: str(v)[:60] for k, v in b.items()}
# movement test: pick a body vertex near the left hand/wrist region by max X? Use hand mesh vert?
# Simpler: measure DEF-upper_arm.L matrix change + body mesh bounding-box change after posing.
def measure():
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    ev = body.evaluated_get(dg)
    mw = ev.matrix_world
    pts = [mw @ v.co for v in list(ev.data.vertices)[:3000]]
    xs = [p.x for p in pts]; ys = [p.y for p in pts]; zs = [p.z for p in pts]
    return (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))
bpy.ops.object.mode_set(mode='POSE') if bpy.context.active_object != arm else None
bpy.context.view_layer.objects.active = arm
try:
    bpy.ops.object.mode_set(mode='POSE')
except Exception:
    pass
base = measure()
rep["base_bbox_sample"] = [round(x, 3) for x in base]
tests = {}
for bn, axis, ang in [("upper_arm_fk.L", 'X', 0.5), ("upper_arm_fk.L", 'Z', 0.5),
                      ("upper_arm_fk.L", 'Z', -0.5), ("upper_arm_fk.L", 'Y', 0.5),
                      ("upper_arm_ik.L", 'X', 0.5), ("DEF-upper_arm.L", 'Z', 0.5),
                      ("ORG-upper_arm.L", 'Z', 0.5)]:
    b = pb.get(bn)
    if not b:
        tests[f"{bn}:{axis}:{ang}"] = "no bone"; continue
    b.rotation_mode = 'XYZ'
    old = tuple(b.rotation_euler)
    e = list(old); e['XYZ'.index(axis)] += ang
    b.rotation_euler = e
    bpy.context.view_layer.update()
    bb = measure()
    delta = [round(bb[i] - base[i], 4) for i in range(6)]
    tests[f"{bn}:{axis}:{ang}"] = {"bbox_delta": delta, "def_rot": None}
    b.rotation_euler = old
    bpy.context.view_layer.update()
rep["movement_tests"] = tests
# modifier census on the main character meshes (render-cost drivers)
rep["modifiers"] = {}
for o in bpy.data.objects:
    if o.type == 'MESH' and o.parent == arm and not o.name.startswith("WGT-"):
        rep["modifiers"][o.name] = [{"type": m.type, "levels": getattr(m, 'levels', None),
                                     "render_levels": getattr(m, 'render_levels', None),
                                     "object": m.object.name if getattr(m, 'object', None) else None}
                                    for m in o.modifiers]
json.dump(rep, open(OUT, "w"), indent=1)
print("PROBE_DONE", OUT)
print(json.dumps(rep, indent=1)[:4000])
