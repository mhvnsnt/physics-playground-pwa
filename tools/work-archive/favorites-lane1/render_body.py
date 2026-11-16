import bpy, sys, os, mathutils
argv=sys.argv[sys.argv.index("--")+1:]
blend, outdir, bodyname = argv[0], argv[1], argv[2]
bpy.ops.wm.open_mainfile(filepath=blend)
body=bpy.data.objects[bodyname]
mn=mathutils.Vector((1e9,)*3); mx=mathutils.Vector((-1e9,)*3)
for c in body.bound_box:
    w=body.matrix_world @ mathutils.Vector(c)
    mn.x=min(mn.x,w.x); mn.y=min(mn.y,w.y); mn.z=min(mn.z,w.z)
    mx.x=max(mx.x,w.x); mx.y=max(mx.y,w.y); mx.z=max(mx.z,w.z)
center=(mn+mx)/2; maxdim=max((mx-mn).x,(mx-mn).y,(mx-mn).z)
print("BODY_BBOX", list(center), maxdim, flush=True)
bpy.ops.object.camera_add(location=center+mathutils.Vector((0,-maxdim*1.7, maxdim*0.3)))
cam=bpy.context.active_object; cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler()
bpy.context.scene.camera=cam
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=16; sc.cycles.use_denoising=False
sc.render.resolution_x=480; sc.render.resolution_y=640; sc.render.image_settings.file_format='PNG'; sc.render.filepath=os.path.join(outdir,"pass1_cycles_body.png")
bpy.ops.render.render(write_still=True)
print("BODY_RENDER_DONE", os.path.getsize(sc.render.filepath), flush=True)
