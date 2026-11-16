import bpy, re
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/qhala-frontback-work/qhala_frontback.blend")
sc = bpy.context.scene
sc.frame_set(73)
print("ACTIONS:", [a.name for a in bpy.data.actions])
for act in bpy.data.actions:
    print("ACTION", act.name, "range", act.frame_range)
rig = None
for o in bpy.data.objects:
    if o.type == 'ARMATURE':
        print("ARMATURE", o.name, "bones", len(o.data.bones))
        rig = o
print("RIG", rig.name if rig else None)
bpy.context.view_layer.objects.active = rig
# world matrices need depsgraph update
deps = bpy.context.evaluated_depsgraph_get()
deps.update()
pat = re.compile(r'(shoulder|upper.?arm|upperarm|elbow|forearm|lower.?arm|wrist|hand|arm.*ik|ik.*arm)', re.I)
for pb in rig.pose.bones:
    if pat.search(pb.name):
        m = rig.matrix_world @ pb.matrix
        head = m.translation
        tail = m @ Vector((0, pb.length, 0)) if pb.length else head
        cons = [(c.type, getattr(c, 'target', None).name if getattr(c, 'target', None) else None,
                 getattr(c, 'subtarget', '')) for c in pb.constraints]
        print(f"BONE {pb.name} parent={pb.parent.name if pb.parent else None} head=({head.x:.3f},{head.y:.3f},{head.z:.3f}) tail=({tail.x:.3f},{tail.y:.3f},{tail.z:.3f}) rot_mode={pb.rotation_mode} quat={tuple(round(v,3) for v in pb.rotation_quaternion)} cons={cons}")
# keyframed arm-related fcurves in the active action
act = rig.animation_data.action if rig.animation_data else None
print("RIG_ACTION", act.name if act else None)
if act:
    for fc in act.fcurves:
        if pat.search(fc.data_path):
            print("FC", fc.data_path, "keys", len(fc.keyframe_points), [round(k.co[0]) for k in fc.keyframe_points])
# hip/shoulder reference points
for nm in ('bip_pelvis', 'bip_spine', 'bip_spine1', 'bip_neck', 'bip_head'):
    pb = rig.pose.bones.get(nm)
    if pb:
        h = (rig.matrix_world @ pb.matrix).translation
        print(f"REF {nm} ({h.x:.3f},{h.y:.3f},{h.z:.3f})")
print("DIAG_DONE")
