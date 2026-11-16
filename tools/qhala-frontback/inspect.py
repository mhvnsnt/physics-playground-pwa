import bpy, re
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/qhala-complete-100/qhala_pass2_v03.blend")
rig = bpy.data.objects.get('qhala_rig')
print("RIG:", rig is not None, "bones:", len(rig.pose.bones) if rig else 0)
pat = re.compile(r'finger|thumb|toe|foot|ankle|wrist|forearm|upperarm|elbow|shoulder|jaw|tongue|eye|brow|lip|mouth|cheek|nose', re.I)
for b in rig.pose.bones:
    if pat.search(b.name):
        print("BONE", b.name, "rot_mode", b.rotation_mode, "rot", tuple(round(v,3) for v in b.rotation_euler) if b.rotation_mode=='XYZ' else '', "loc", tuple(round(v,3) for v in b.location))
print("CAMERAS:", [o.name for o in bpy.data.objects if o.type=='CAMERA'])
print("ACTIVE_CAM:", bpy.context.scene.camera.name if bpy.context.scene.camera else None)
print("ACTIONS:", [a.name for a in bpy.data.actions])
print("FRAME:", bpy.context.scene.frame_start, bpy.context.scene.frame_end, bpy.context.scene.render.fps)
print("ENGINE:", bpy.context.scene.render.engine, "RES:", bpy.context.scene.render.resolution_x, bpy.context.scene.render.resolution_y)
print("WORLD:", bpy.context.scene.world.name if bpy.context.scene.world else None)
for o in bpy.data.objects:
    if o.type=='MESH' and o.data.shape_keys:
        print("SHAPEKEY_OBJ", o.name, [k.name for k in o.data.shape_keys.key_blocks][:40])
