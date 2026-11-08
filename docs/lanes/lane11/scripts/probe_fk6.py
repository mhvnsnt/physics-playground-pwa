"""Probe v6: force evaluation via frame_set; test torso / DEF-spine / DEF-thigh paths.
Usage: blender -b -t 1 --python probe_fk6.py -- <work.blend> <out.json>
"""
import bpy, sys, json
argv = sys.argv[sys.argv.index("--") + 1:]
WORK, OUT = argv[0], argv[1]
bpy.ops.wm.open_mainfile(filepath=WORK)
arm = max((o for o in bpy.data.objects if o.type == 'ARMATURE'), key=lambda o: len(o.pose.bones))
body = next((o for o in bpy.data.objects if o.type == 'MESH' and o.name.endswith('.Body')), None)
pb = arm.pose.bones
ad = arm.animation_data
if ad:
    ad.action = None
    ad.use_nla = False
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode='POSE')
sc = bpy.context.scene
def mesh_track():
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    ev = body.evaluated_get(dg)
    mw = ev.matrix_world
    pts = [mw @ v.co for v in ev.data.vertices]
    xs = [q.x for q in pts]; ys = [q.y for q in pts]; zs = [q.z for q in pts]
    return [round(min(xs), 3), round(max(xs), 3), round(min(ys), 3),
            round(max(ys), 3), round(min(zs), 3), round(max(zs), 3)]
def rotmat(bn):
    m = pb[bn].matrix.to_3x3()
    return [[round(m[r][c], 3) for c in range(3)] for r in range(3)]
def force_eval():
    f = sc.frame_current
    sc.frame_set(f + 1)
    sc.frame_set(f)
    bpy.context.view_layer.update()
base = mesh_track()
rep = {"base_mesh": base}
tests = {}
for bn, axis, ang in [("upper_arm_tweak.L", 'Z', 0.5),
                      ("torso", 'X', 0.3),
                      ("DEF-spine.002", 'X', 0.3),
                      ("DEF-thigh.L", 'X', -0.5),
                      ("hips", 'X', 0.0)]:
    b = pb.get(bn)
    if not b:
        tests[bn] = "no bone"; continue
    b.rotation_mode = 'XYZ'
    old = tuple(b.rotation_euler)
    e = list(old); e['XYZ'.index(axis)] += ang
    b.rotation_euler = e
    force_eval()
    mesh = mesh_track()
    tests[bn] = {"mesh_delta": [round(mesh[i] - base[i], 4) for i in range(6)],
                 "rotmat": rotmat(bn)}
    b.rotation_euler = old
    force_eval()
rep["tests"] = tests
json.dump(rep, open(OUT, "w"), indent=1)
print("PROBE6_DONE")
print(json.dumps(rep, indent=1))
