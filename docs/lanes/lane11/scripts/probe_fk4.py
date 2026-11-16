"""Probe v4: is an assigned action / NLA swallowing manual poses? Verify AUTHORED keys.
Usage: blender -b -t 1 --python probe_fk4.py -- <work.blend> <out.json>
"""
import bpy, sys, json
argv = sys.argv[sys.argv.index("--") + 1:]
WORK, OUT = argv[0], argv[1]
bpy.ops.wm.open_mainfile(filepath=WORK)
arm = max((o for o in bpy.data.objects if o.type == 'ARMATURE'), key=lambda o: len(o.pose.bones))
body = next((o for o in bpy.data.objects if o.type == 'MESH' and o.name.endswith('.Body')), None)
pb = arm.pose.bones
rep = {}
ad = arm.animation_data
rep["anim_data_action"] = ad.action.name if ad and ad.action else None
rep["use_nla"] = ad.use_nla if ad else None
rep["nla_tracks"] = [t.name for t in ad.nla_tracks] if ad else []
def fc_count(act):
    try:
        return sum(len(s.channelbag.fcurves) for l in act.layers for s in l.strips)
    except Exception:
        try:
            return len(act.fcurves)
        except Exception:
            return -1
rep["actions"] = []
for a in bpy.data.actions:
    paths = set()
    try:
        for l in a.layers:
            for s in l.strips:
                for fc in s.channelbag.fcurves:
                    paths.add(fc.data_path)
    except Exception:
        pass
    rep["actions"].append({"name": a.name, "fcurves": fc_count(a),
                           "sample_paths": sorted(paths)[:6]})
# clear action + NLA, then rotate tweak and FK and measure mesh with fresh depsgraph
if ad:
    ad.action = None
    ad.use_nla = False
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode='POSE')
def mesh_track():
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    ev = body.evaluated_get(dg)
    mw = ev.matrix_world
    pts = [mw @ v.co for v in ev.data.vertices]
    xs = [q.x for q in pts]; ys = [q.y for q in pts]; zs = [q.z for q in pts]
    return [round(min(xs), 3), round(max(xs), 3), round(min(ys), 3),
            round(max(ys), 3), round(min(zs), 3), round(max(zs), 3)]
base = mesh_track()
rep["base_mesh"] = base
tests = {}
for bn, axis, ang in [("upper_arm_tweak.L", 'Z', 0.5), ("upper_arm_fk.L", 'Z', 0.5),
                      ("DEF-upper_arm.L", 'Z', 0.5), ("thigh_fk.L", 'X', -0.5),
                      ("thigh_tweak.L", 'X', -0.5)]:
    b = pb.get(bn)
    if not b:
        tests[bn] = "no bone"; continue
    b.rotation_mode = 'XYZ'
    old = tuple(b.rotation_euler)
    e = list(old); e['XYZ'.index(axis)] += ang
    b.rotation_euler = e
    bpy.context.view_layer.update()
    mesh = mesh_track()
    tests[bn] = {"mesh_delta": [round(mesh[i] - base[i], 4) for i in range(6)],
                 "rot_after_update": [round(x, 3) for x in b.rotation_euler]}
    b.rotation_euler = old
    bpy.context.view_layer.update()
rep["tests"] = tests
# now set AUTHORED_sit action, frame 37, and read back pose values + mesh
sit = bpy.data.actions.get("AUTHORED_sit")
if sit:
    ad.action = sit
    bpy.context.scene.frame_set(37)
    bpy.context.view_layer.update()
    rep["sit_frame37"] = {
        "thigh_fk_L_rot": [round(x, 3) for x in pb["thigh_fk.L"].rotation_euler] if "thigh_fk.L" in pb else None,
        "shin_fk_L_rot": [round(x, 3) for x in pb["shin_fk.L"].rotation_euler] if "shin_fk.L" in pb else None,
        "mesh": mesh_track()}
json.dump(rep, open(OUT, "w"), indent=1)
print("PROBE4_DONE")
print(json.dumps(rep, indent=1))
