import bpy, mathutils
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/live-menu-fixed-demo/work/laezel_full_ready.blend")
sc=bpy.context.scene
cam=sc.camera
print("CAMLOC", tuple(cam.location), flush=True)
# Front fill light at the camera, aimed at the character, so the textured skin reads clearly.
bpy.ops.object.light_add(type='AREA', location=(cam.location.x, cam.location.y, cam.location.z+1.0))
fill=bpy.context.active_object; fill.data.energy=800; fill.data.size=3.0
target=mathutils.Vector((0,0,1.0))
d=target-fill.location; fill.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
print("FILL", tuple(fill.location), fill.data.energy, flush=True)
sc.render.engine='CYCLES'; sc.cycles.samples=8; sc.cycles.device='CPU'; sc.render.resolution_x=480; sc.render.resolution_y=480
sc.render.image_settings.file_format='PNG'
sc.render.filepath="/home/hatch/workspace/live-menu-fixed-demo/work/laezel_textured_fill.png"
bpy.ops.render.render(write_still=True)
print("LAEZEL_FILL_DONE", flush=True)
