import bpy
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete()
bpy.ops.object.armature_add(enter_editmode=True)
arm = bpy.context.object
arm.name = "TestChain"
eb = arm.data.edit_bones
eb[0].name = "tail_01"; eb[0].head=(0,0,0); eb[0].tail=(0,0,0.3)
for i in range(2,6):
    b = eb.new(f"tail_0{i}")
    b.head=(0,0,0.3*(i-1)); b.tail=(0,0,0.3*i); b.parent=eb[f"tail_0{i-1}"]
    b.use_connect=True
bpy.ops.object.mode_set(mode='POSE')
bpy.ops.pose.select_all(action='SELECT')
print("CHAIN_BONES", [b.name for b in bpy.context.selected_pose_bones])
