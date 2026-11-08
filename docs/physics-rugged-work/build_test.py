import bpy, math, os
src="/home/hatch/workspace/physics-rugged-work/kiriko-test-src/Kiriko Blacked.blend"
bpy.ops.wm.open_mainfile(filepath=src)
# which armature drives body mesh?
mesh=bpy.data.objects.get("Kiriko Mesh")
print("MESH MODS:", [(m.type, m.name, getattr(m,'object',None).name if getattr(m,'object',None) else None) for m in mesh.modifiers])
print("MESH VERT GROUPS sample:", len(mesh.vertex_groups))
# append hook
hook_path="/home/hatch/workspace/browser_downloads/sess-1062573267/browser-download-20261103T175113.252892865Z-0-AnalHook_V1.0.0.blend"
with bpy.data.libraries.load(hook_path, link=False) as (src_data, dst_data):
    dst_data.objects=["Hook","AnalHook_Armature"]
for o in dst_data.objects:
    if o: bpy.context.collection.objects.link(o)
    print("APPENDED", o.name if o else None, o.type if o else None)
hook=bpy.data.objects["Hook"]; arm2=bpy.data.objects["AnalHook_Armature"]
print("HOOK scale before", list(hook.scale), "dims", list(hook.dimensions))
# parent hook mesh to its armature already? keep, scale both via empty parent
empty=bpy.data.objects.new("PropRoot", None)
bpy.context.collection.objects.link(empty)
hook.scale=(0.07,0.07,0.07); arm2.scale=(0.07,0.07,0.07)
hook.parent=empty; arm2.parent=empty
empty.scale=(0.12,0.12,0.12)
empty.rotation_euler=(math.radians(90),0,0)  # long axis Z -> Y
empty.location=(0.0,-0.30,1.02)
print("PROP transform: scale 0.12, rotX 90, loc (0,-0.30,1.02); world length ~", 1.6918*0.12)
# pose Kiriko: use Rigify armature if it drives mesh, else Genesis
rig_name=None
for m in mesh.modifiers:
    if m.type=='ARMATURE' and m.object: rig_name=m.object.name
print("DRIVING RIG:", rig_name)
rig=bpy.data.objects[rig_name] if rig_name else bpy.data.objects["Kiriko"]
bpy.context.view_layer.objects.active=rig
bpy.ops.object.mode_set(mode='POSE')
def rot(bone, axis, deg, frame):
    pb=rig.pose.bones.get(bone)
    if not pb: print("MISSING BONE", bone); return
    pb.rotation_mode='XYZ'
    v=[0,0,0]; v[axis]=math.radians(deg); pb.rotation_euler=v
    pb.keyframe_insert(data_path="rotation_euler", frame=frame)
# T-pose break: arms down/out, slight spine lean, knees soft, head tilt
# Rigify DEF bones
for frame, arm_deg, spine_deg, head_deg in [(1,0,0,0),(12,35,2,3),(24,45,4,5),(36,35,2,2),(48,20,0,0)]:
    rot("lShldrBend", 2, -arm_deg, frame); rot("rShldrBend", 2, arm_deg, frame)
    rot("lForearmBend", 0, -20, frame); rot("rForearmBend", 0, -20, frame)
    rot("chestUpper", 0, spine_deg, frame); rot("head", 1, head_deg, frame)
    rot("lThighBend", 0, 6, frame); rot("rThighBend", 0, -6, frame)
bpy.ops.object.mode_set(mode='OBJECT')
# expression shapekeys on body mesh
def sk(name, val, frame):
    if mesh.data.shape_keys and name in mesh.data.shape_keys.key_blocks:
        kb=mesh.data.shape_keys.key_blocks[name]; kb.value=val; kb.keyframe_insert(data_path="value", frame=frame)
    else: print("MISSING SK", name)
for frame, smile, brow, chest in [(1,0,0,0),(16,0.2,0.4,0.15),(30,0.6,0.1,0.3),(48,0.3,0.2,0.1)]:
    sk("eJCMSmileFullFace_HD_div2", smile, frame); sk("PHMBrowCompression_HD_div2", brow, frame); sk("pJCMChestFwd_35", chest, frame)
# prop sway
for frame, dy in [(1,0),(12,0.02),(24,-0.02),(36,0.02),(48,0)]:
    empty.location.y=-0.30+dy; empty.keyframe_insert(data_path="location", frame=frame)
# camera + lights
bpy.ops.object.camera_add(location=(1.4,-2.0,1.5), rotation=(math.radians(72),0,math.radians(35)))
cam=bpy.context.active_object; bpy.context.scene.camera=cam
bpy.ops.object.light_add(type='SUN', location=(2, -3, 4)); bpy.context.active_object.data.energy=3
bpy.ops.object.light_add(type='AREA', location=(-2, -2, 2)); bpy.context.active_object.data.energy=200
sc=bpy.context.scene
sc.render.engine='BLENDER_EEVEE'; sc.eevee.taa_render_samples=16
sc.render.resolution_x=480; sc.render.resolution_y=480; sc.render.resolution_percentage=100
sc.frame_start=1; sc.frame_end=48; sc.render.fps=24
sc.render.filepath="/home/hatch/workspace/physics-rugged-work/frames/kiriko_test_"
sc.render.image_settings.file_format='PNG'
out="/home/hatch/workspace/physics-rugged-work/kiriko_analhook_test.blend"
bpy.ops.wm.save_as_mainfile(filepath=out)
print("SAVED", out)
