import bpy, json, math, os
from mathutils import Vector
W = "/home/hatch/workspace/blender-top3-work"

def build_chain():
    bpy.ops.object.mode_set(mode='OBJECT') if bpy.context.object else None
    bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete()
    bpy.ops.object.armature_add(enter_editmode=True)
    arm = bpy.context.object; arm.name = "TestChain"
    eb = arm.data.edit_bones
    eb[0].name = "tail_01"; eb[0].head = (0,0,0); eb[0].tail = (0,0,0.3)
    for i in range(2,6):
        b = eb.new(f"tail_0{i}"); b.head = (0,0,0.3*(i-1)); b.tail = (0,0,0.3*i)
        b.parent = eb[f"tail_0{i-1}"]; b.use_connect = True
    bpy.ops.object.mode_set(mode='POSE')
    bpy.ops.pose.select_all(action='SELECT')
    ns = {}
    exec(open(os.path.join(W, "setup_jiggle_bones.py")).read(), ns)
    ns['main']()
    return arm

def animate_and_record(arm):
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end, sc.render.fps = 1, 60, 24
    root = arm.pose.bones["tail_01"]; root.rotation_mode = 'XYZ'
    for fr, ang in ((1, 0.0), (20, math.radians(40))):
        sc.frame_set(fr); root.rotation_euler.x = ang
        root.keyframe_insert(data_path="rotation_euler", frame=fr)
    traj = {}
    for fr in range(1, 61):
        sc.frame_set(fr); bpy.context.view_layer.update()
        pb = arm.pose.bones["tail_05"]
        p = Vector(arm.matrix_world @ pb.tail)
        traj[fr] = [round(v,4) for v in p]
    return traj

bpy.ops.preferences.addon_enable(module='wiggle_2_ultimate')
print("ADDON_ENABLED", 'wiggle_2_ultimate' in bpy.context.preferences.addons)
arm = build_chain()
# manual build_list workaround attempt
import wiggle_2_ultimate as wig
wig.build_list()
lst = bpy.context.scene.wiggle.list
print("WIGGLE_LIST_LEN", len(lst))
for wo in lst:
    print("WIGGLE_LIST_OBJ", wo.name, [wb.name for wb in wo.list])
wig_traj = animate_and_record(arm)
print("WIG_TIP", {k: wig_traj[k] for k in (20,25,30,40,60)})
with open(os.path.join(W, "wiggle_swing_result2.json"), "w") as f:
    json.dump({"list_len": len(lst), "wig_tip": {str(k): wig_traj[k] for k in (20,25,30,40,60)},
               "full_traj": wig_traj}, f, indent=2)
