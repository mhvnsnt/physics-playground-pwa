import bpy, math, os, json
D="/home/hatch/workspace/all-models-fix/spooki"
bpy.ops.wm.open_mainfile(filepath=D+"/spooki_work.blend")
arm=bpy.data.objects.get("Armature")
bpy.context.view_layer.objects.active=arm
# ensure an action
act=bpy.data.actions.new(name="AUTHORED_idle_spooki")
arm.animation_data_create(); arm.animation_data.action=act
pb=arm.pose.bones
def key(bone, path, val, frame):
    if bone in pb:
        pb[bone].keyframe_insert(data_path=path, frame=frame)
        # set value after insert? Instead set then insert below; handled by caller order
    return
def setkey(bone, attr, val, frame):
    b=pb.get(bone)
    if not b: return False
    setattr(b, attr, val) if attr!="rotation_euler" else None
    if attr=="rotation_euler": b.rotation_euler=val
    elif attr=="location": b.location=val
    b.keyframe_insert(data_path=attr, frame=frame)
    return True
# reset pose first (clear transforms on all pose bones at frame 1 via keying current rest)
for f in [1,16,31]:
    pass
# Idle 31 frames, loop closes (frame 31 = frame 1 values)
# root bob: location z (root bone local) - use arm object location? root bone location in pose space
import math
for f in range(1,32):
    t=(f-1)/30.0*2*math.pi
    bob=0.25*math.sin(t)
    sway=0.03*math.sin(t)
    armrot=0.06*math.sin(t)
    setkey("root","location",(0,0,bob),f)
    setkey("control-torso","rotation_euler",(sway*0.5,0,sway),f)
    setkey("control-chest","rotation_euler",(0.02*math.sin(t),0,0),f)
    setkey("shoulder.L","rotation_euler",(armrot,0,0.02*math.sin(t)),f)
    setkey("shoulder.R","rotation_euler",(-armrot,0,-0.02*math.sin(t)),f)
    setkey("control-hand.l","rotation_euler",(0,0,0.05*math.sin(t)),f)
    setkey("control-hand.r","rotation_euler",(0,0,-0.05*math.sin(t)),f)
    # blink frames 12-15: eyelash controls rotate down briefly
    blink=0.0
    if f in (12,13,14): blink=-0.6
    elif f==15: blink=-0.3
    setkey("control-eyelashe.l","rotation_euler",(blink,0,0),f)
    setkey("control-eyelashe.r","rotation_euler",(blink,0,0),f)
    # jaw subtle
    setkey("control-jaw","rotation_euler",(0.03*math.sin(t+1.0),0,0),f)
sc=bpy.context.scene; sc.frame_start=1; sc.frame_end=31
bpy.ops.wm.save_as_mainfile(filepath=D+"/spooki_idle.blend")
out=D+"/spooki_fixed_idle.glb"
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_materials='EXPORT',
    export_image_format='AUTO', export_texcoords=True, export_normals=True, export_tangents=False,
    export_animations=True, export_skins=True, export_apply=True, export_force_sampling=True)
print("IDLE EXPORTED", out, os.path.getsize(out))
