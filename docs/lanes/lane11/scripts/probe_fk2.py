"""Probe v2: find what actually drives Jessy's DEF bones (tweak chain + drivers).
Usage: blender -b -t 1 --python probe_fk2.py -- <work.blend> <out.json>
Tracks a real arm vertex (max DEF-upper_arm.L weight) + full-mesh bbox.
"""
import bpy, sys, json
argv = sys.argv[sys.argv.index("--") + 1:]
WORK, OUT = argv[0], argv[1]
bpy.ops.wm.open_mainfile(filepath=WORK)
arm = max((o for o in bpy.data.objects if o.type == 'ARMATURE'), key=lambda o: len(o.pose.bones))
body = next((o for o in bpy.data.objects if o.type == 'MESH' and o.name.endswith('.Body')), None)
pb = arm.pose.bones
rep = {}
def cons(bn):
    b = pb.get(bn)
    if not b: return None
    out = []
    for c in b.constraints:
        d = {"type": c.type, "target": c.target.name if getattr(c, 'target', None) else None,
             "subtarget": getattr(c, 'subtarget', ''), "influence": round(c.influence, 3)}
        out.append(d)
    return out
for bn in ["upper_arm_tweak.L", "upper_arm_tweak.L.001", "thigh_tweak.L", "thigh_tweak.L.001",
           "forearm_tweak.L", "ORG-upper_arm.L", "ORG-thigh.L", "hand_ik.L", "foot_ik.L"]:
    rep["constraints_" + bn] = cons(bn)
# drivers on the armature
drivers = []
if arm.animation_data:
    for fc in arm.animation_data.drivers:
        drivers.append({"path": fc.data_path, "expr": fc.driver.expression if fc.driver else None})
rep["drivers"] = drivers[:60]
rep["driver_count"] = len(drivers)
# arm vertex: max weight in DEF-upper_arm.L
gi = body.vertex_groups["DEF-upper_arm.L"].index
best, bestw = None, -1
for v in body.data.vertices:
    for g in v.groups:
        if g.group == gi and g.weight > bestw:
            best, bestw = v.index, g.weight
rep["arm_vertex"] = {"index": best, "weight": bestw}
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode='POSE')
def track():
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    ev = body.evaluated_get(dg)
    mw = ev.matrix_world
    p = mw @ ev.data.vertices[best].co
    pts = [mw @ v.co for v in ev.data.vertices]
    xs = [q.x for q in pts]; ys = [q.y for q in pts]; zs = [q.z for q in pts]
    return {"arm_vert": [round(p.x, 4), round(p.y, 4), round(p.z, 4)],
            "bbox": [round(min(xs), 3), round(max(xs), 3), round(min(ys), 3),
                     round(max(ys), 3), round(min(zs), 3), round(max(zs), 3)]}
base = track()
rep["base"] = base
tests = {}
def rot_test(bn, axis, ang):
    b = pb.get(bn)
    if not b:
        return "no bone"
    b.rotation_mode = 'XYZ'
    old = tuple(b.rotation_euler)
    e = list(old); e['XYZ'.index(axis)] += ang
    b.rotation_euler = e
    r = track()
    b.rotation_euler = old
    bpy.context.view_layer.update()
    return {"arm_vert_delta": [round(r["arm_vert"][i] - base["arm_vert"][i], 4) for i in range(3)],
            "bbox_delta": [round(r["bbox"][i] - base["bbox"][i], 4) for i in range(6)]}
for bn, axis, ang in [("upper_arm_fk.L", 'Z', 0.5), ("upper_arm_fk.L", 'X', 0.5),
                      ("upper_arm_ik.L", 'Z', 0.5), ("upper_arm_tweak.L", 'Z', 0.5),
                      ("upper_arm_tweak.L", 'X', 0.5), ("ORG-upper_arm.L", 'Z', 0.5),
                      ("DEF-upper_arm.L", 'Z', 0.5), ("thigh_fk.L", 'X', -0.5),
                      ("thigh_tweak.L", 'X', -0.5), ("DEF-thigh.L", 'X', -0.5)]:
    tests[f"{bn}:{axis}:{ang}"] = rot_test(bn, axis, ang)
# IK location test: move hand_ik
b = pb.get("hand_ik.L")
if b:
    old = tuple(b.location)
    b.location = (old[0], old[1] + 0.3, old[2])
    r = track()
    tests["hand_ik.L:locY+0.3"] = {"arm_vert_delta": [round(r["arm_vert"][i] - base["arm_vert"][i], 4) for i in range(3)]}
    b.location = old
    bpy.context.view_layer.update()
rep["tests"] = tests
json.dump(rep, open(OUT, "w"), indent=1)
print("PROBE2_DONE")
print(json.dumps(rep, indent=1))
