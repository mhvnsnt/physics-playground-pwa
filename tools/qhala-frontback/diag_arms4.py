import bpy
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/qhala-frontback-work/qhala_frontback.blend")
sc = bpy.context.scene
rig = bpy.data.objects['qhala_rig']
sc.frame_set(73)
deps = bpy.context.evaluated_depsgraph_get()
deps.update()
eval_rig = rig.evaluated_get(deps)
print("IK_FK upperarm_l =", rig.pose.bones['bip_UpperArm_parent_l'].get('IK_FK'))
print("IK_FK upperarm_r =", rig.pose.bones['bip_UpperArm_parent_r'].get('IK_FK'))
for nm in ('DEF-bip_UpperArm_l', 'DEF-bip_lowerArm_l', 'DEF-bip_hand_l',
           'ORG-bip_UpperArm_l', 'ORG-bip_lowerArm_l', 'ORG-bip_hand_l',
           'bip_UpperArm_ik_l', 'bip_lowerArm_ik_l', 'bip_UpperArm_fk_l', 'bip_lowerArm_fk_l',
           'bip_hand_ik_l', 'bip_UpperArm_ik_target_l'):
    pb = eval_rig.pose.bones.get(nm)
    if not pb:
        print("MISSING", nm); continue
    m = rig.matrix_world @ pb.matrix
    h = m.translation
    t = m @ Vector((0, pb.length, 0)) if pb.length else h
    print(f"BONE {nm} head=({h.x:.3f},{h.y:.3f},{h.z:.3f}) tail=({t.x:.3f},{t.y:.3f},{t.z:.3f})")
# ORG constraint drivers + evaluated influence
for nm in ('ORG-bip_UpperArm_l', 'ORG-bip_lowerArm_l', 'ORG-bip_hand_l'):
    pb = rig.pose.bones.get(nm)
    for c in pb.constraints:
        drv = None
        try:
            drv = c.driver_add('influence').driver
            info = f"expr={drv.expression!r} vars={[(v.name, v.targets[0].data_path if v.targets else '') for v in drv.variables]}"
        except Exception as e:
            info = f"nodriver({e})"
        print(f"ORGCONS {nm} {c.type} -> {c.subtarget} infl={c.influence:.3f} {info}")
# pelvis/spine reference: find names
for pb in rig.pose.bones:
    ln = pb.name.lower()
    if 'pelvis' in ln or ln.endswith('spine') or 'spine1' in ln or 'collar_l' in ln:
        h = (rig.matrix_world @ pb.matrix).translation
        print(f"REF {pb.name} ({h.x:.3f},{h.y:.3f},{h.z:.3f})")
# hand_ik + pole keyframes via layered-action API
act = rig.animation_data.action
print("ACTION", act.name, "slots", [s.name for s in act.slots] if hasattr(act, 'slots') else '?')
for layer in act.layers:
    for strip in layer.strips:
        for slot in getattr(act, 'slots', []):
            try:
                bag = strip.channelbag(slot)
            except Exception:
                continue
            for fc in bag.fcurves:
                dp = fc.data_path
                if 'hand_ik' in dp or 'ik_target' in dp:
                    print("FC", dp, fc.array_index,
                          [(round(k.co[0]), round(k.co[1], 4)) for k in fc.keyframe_points])
# finger bone rotations at 73 vs 1
for fr in (1, 73):
    sc.frame_set(fr)
    deps = bpy.context.evaluated_depsgraph_get(); deps.update()
    er = rig.evaluated_get(deps)
    vals = []
    for nm in ('bip_index_0_l', 'bip_index_1_l', 'bip_index_2_l', 'bip_middle_0_l', 'bip_hand_fk_l'):
        pb = er.pose.bones.get(nm)
        if pb:
            q = pb.rotation_quaternion
            vals.append(f"{nm}=({q.x:.3f},{q.y:.3f},{q.z:.3f},{q.w:.3f})")
    print(f"FINGERS frame {fr}:", " ".join(vals))
print("DIAG4_DONE")
