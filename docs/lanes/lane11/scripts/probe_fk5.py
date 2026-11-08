"""Probe v5: full rotation matrices through the chain + MCH constraints.
Usage: blender -b -t 1 --python probe_fk5.py -- <work.blend> <out.json>
"""
import bpy, sys, json
argv = sys.argv[sys.argv.index("--") + 1:]
WORK, OUT = argv[0], argv[1]
bpy.ops.wm.open_mainfile(filepath=WORK)
arm = max((o for o in bpy.data.objects if o.type == 'ARMATURE'), key=lambda o: len(o.pose.bones))
pb = arm.pose.bones
rep = {}
def cons(bn):
    b = pb.get(bn)
    if not b: return None
    return [{"type": c.type, "target": c.target.name if getattr(c, 'target', None) else None,
             "subtarget": getattr(c, 'subtarget', ''), "influence": round(c.influence, 3),
             "muted": c.mute} for c in b.constraints]
for bn in ["MCH-upper_arm_tweak.L", "MCH-thigh_tweak.L", "MCH-upper_arm_parent.L",
           "MCH-thigh_parent.L", "upper_arm_tweak.L", "DEF-upper_arm.L", "ORG-upper_arm.L"]:
    rep["constraints_" + bn] = cons(bn)
ad = arm.animation_data
if ad:
    ad.action = None
    ad.use_nla = False
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode='POSE')
def rotmat(bn):
    b = pb[bn]
    m = b.matrix.to_3x3()
    return [[round(m[r][c], 3) for c in range(3)] for r in range(3)]
def euler(bn):
    b = pb[bn]
    return [round(x, 3) for x in b.rotation_euler]
base = {bn: rotmat(bn) for bn in ["DEF-upper_arm.L", "upper_arm_tweak.L", "ORG-upper_arm.L",
                                  "MCH-upper_arm_tweak.L", "upper_arm_fk.L", "upper_arm_ik.L"]}
rep["base_rotmats"] = base
# rotate tweak Z 0.5, read chain
b = pb["upper_arm_tweak.L"]
b.rotation_mode = 'XYZ'
old = tuple(b.rotation_euler)
b.rotation_euler = (old[0], old[1], old[2] + 0.5)
bpy.context.view_layer.update()
rep["after_tweak_Z"] = {
    "tweak_euler": euler("upper_arm_tweak.L"),
    "def_rotmat": rotmat("DEF-upper_arm.L"),
    "org_rotmat": rotmat("ORG-upper_arm.L"),
    "mch_tweak_rotmat": rotmat("MCH-upper_arm_tweak.L"),
    "def_euler": euler("DEF-upper_arm.L"),
}
b.rotation_euler = old
bpy.context.view_layer.update()
# rotate FK Z 0.5, read chain
b = pb["upper_arm_fk.L"]
b.rotation_mode = 'XYZ'
old = tuple(b.rotation_euler)
b.rotation_euler = (old[0], old[1], old[2] + 0.5)
bpy.context.view_layer.update()
rep["after_fk_Z"] = {
    "fk_euler": euler("upper_arm_fk.L"),
    "org_rotmat": rotmat("ORG-upper_arm.L"),
    "org_euler": euler("ORG-upper_arm.L"),
    "tweak_rotmat": rotmat("upper_arm_tweak.L"),
    "def_rotmat": rotmat("DEF-upper_arm.L"),
}
b.rotation_euler = old
bpy.context.view_layer.update()
json.dump(rep, open(OUT, "w"), indent=1)
print("PROBE5_DONE")
print(json.dumps(rep, indent=1))
