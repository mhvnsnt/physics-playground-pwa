import bpy, sys
bpy.ops.wm.open_mainfile(filepath=sys.argv[-1])
rig=bpy.data.objects['qhala_rig']
for pat in ['root','hips','bip_spine','head','bip_UpperArm_ik_target','bip_hip_ik_target','eyetarget','eyebrow_master','lip_upper_master','lip_lower_master','tongue00-master','bip_tail01-master']:
    print(pat, [b.name for b in rig.pose.bones if pat in b.name][:12])
for oname in ['qhala_body','qhala_head','qhala_eyebrows','qhala_eyelashes','qhala_TinyEye']:
    o=bpy.data.objects[oname]
    sk=o.data.shape_keys.key_blocks if o.data.shape_keys else []
    print(oname, "shapekeys:", [k.name for k in sk])
    print("  pose? location", tuple(o.location), "parent", o.parent.name if o.parent else None)
print("scene fps", bpy.context.scene.render.fps, "res", bpy.context.scene.render.resolution_x, bpy.context.scene.render.resolution_y, "engine", bpy.context.scene.render.engine)
print("world", bpy.context.scene.world.name if bpy.context.scene.world else None)
print("camera", bpy.context.scene.camera.name if bpy.context.scene.camera else None)
# rig properties bone
pb=rig.pose.bones.get('Facerig Properties')
if pb: print("Facerig props:", [k for k in pb.keys() if not k.startswith('_')][:40])
