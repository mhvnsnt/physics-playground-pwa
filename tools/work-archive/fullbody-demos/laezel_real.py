import bpy, os, mathutils
glb="/home/hatch/workspace/real-model-demo-v2/laezel_real.glb"; out="/home/hatch/workspace/fullbody-demos/laezel"; os.makedirs(out,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=glb)
arm=next((o for o in bpy.data.objects if o.type=='ARMATURE'),None); meshes=[o for o in bpy.data.objects if o.type=='MESH']
print("ARM", arm.name if arm else None, len(arm.data.bones) if arm else 0, "MESHES", [(m.name,len(m.data.vertices)) for m in meshes])
if arm and arm.animation_data and arm.animation_data.action: print("ACTION", arm.animation_data.action.name, arm.animation_data.action.frame_range)
bpy.ops.object.light_add(type='SUN',location=(2,-2,5)); bpy.context.active_object.data.energy=3
mins=[1e9]*3; maxs=[-1e9]*3
for o in meshes:
    for c in o.bound_box:
        w=o.matrix_world@mathutils.Vector(c)
        for i in range(3): mins[i]=min(mins[i],w[i]); maxs[i]=max(maxs[i],w[i])
cx,cy,cz=[(a+b)/2 for a,b in zip(mins,maxs)]; size=max(maxs[i]-mins[i] for i in range(3))
bpy.ops.object.camera_add(location=(cx,cy-size*1.7,cz+size*0.25)); cam=bpy.context.active_object; cam.data.lens=40
d=mathutils.Vector((cx,cy,cz))-cam.location; cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); bpy.context.scene.camera=cam
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=8; sc.cycles.device='CPU'; sc.render.resolution_x=480; sc.render.resolution_y=480; sc.render.image_settings.file_format='PNG'
# Pass1 rest frame 1
sc.frame_set(1); sc.render.filepath=os.path.join(out,"laezel_pass1_tpose.png"); bpy.ops.render.render(write_still=True); print("PASS1_DONE")
# Pass2 sampled real clip frames
for fr in range(1,152,10):
    sc.frame_set(fr); sc.render.filepath=os.path.join(out,f"frame_{fr:04d}.png"); bpy.ops.render.render(write_still=True); print("FRAME",fr)
print("DONE")
