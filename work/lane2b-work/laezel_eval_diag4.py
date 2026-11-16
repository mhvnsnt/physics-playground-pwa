import bpy
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/lane2b-work/laezel_working.blend")
rig = bpy.data.objects["BG3 Female Rig"]
print("POSE_POSITION", rig.data.pose_position, flush=True)
mesh = bpy.data.objects["BG3 Female"]
for m in mesh.modifiers:
    print("MOD", m.type, m.name, "obj=", getattr(m, 'object', None).name if getattr(m, 'object', None) else None, flush=True)
act = bpy.data.actions["BG3 Female Rig.001|Scene"]
if rig.animation_data is None: rig.animation_data_create()
rig.animation_data.action = act
print("ASSIGNED", rig.animation_data.action.name, flush=True)
# raw fcurve check for ShldrBend rotation: print first fcurve data_path + evaluate at frames
for layer in act.layers:
    for strip in layer.strips:
        for cb in strip.channelbags:
            for fc in cb.fcurves:
                if 'ShldrBend' in fc.data_path and 'rotation' in fc.data_path:
                    print("FC", fc.data_path, fc.array_index, "eval1", round(fc.evaluate(1),4), "eval75", round(fc.evaluate(75),4), "eval250", round(fc.evaluate(250),4), flush=True)
                    break
            break
        break
sc = bpy.context.scene
for fr in (1, 75, 150, 250, 501):
    sc.frame_set(fr)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    ev = rig.evaluated_get(dg)
    row = {}
    for name in ("hip", "Hand.L", "ThighBend.L"):
        pb = ev.pose.bones.get(name)
        w = ev.matrix_world @ pb.matrix.translation
        row[name] = [round(w.x, 4), round(w.y, 4), round(w.z, 4)]
    pb2 = rig.pose.bones["ShldrBend.L"]
    row["ShldrBend.L_quat"] = [round(v, 4) for v in pb2.rotation_quaternion]
    print("EVAL4", fr, row, flush=True)
print("EVAL4_DONE", flush=True)
