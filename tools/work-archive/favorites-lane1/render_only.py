import bpy, sys, os, json
def log(*a):
    print("STEP", *a, flush=True)
argv=sys.argv[sys.argv.index("--")+1:]
blend, outdir=argv[0], argv[1]
os.makedirs(outdir, exist_ok=True)
log("opening")
bpy.ops.wm.open_mainfile(filepath=blend)
log("opened", len(bpy.data.objects), len(bpy.data.images))
import mathutils
meshes=[o for o in bpy.data.objects if o.type=='MESH' and not o.hide_render]
log("visible_meshes", len(meshes))
mn=mathutils.Vector((1e9,)*3); mx=mathutils.Vector((-1e9,)*3)
for o in meshes:
    for c in o.bound_box:
        w=o.matrix_world @ mathutils.Vector(c)
        mn.x=min(mn.x,w.x); mn.y=min(mn.y,w.y); mn.z=min(mn.z,w.z)
        mx.x=max(mx.x,w.x); mx.y=max(mx.y,w.y); mx.z=max(mx.z,w.z)
center=(mn+mx)/2; maxdim=max((mx-mn).x,(mx-mn).y,(mx-mn).z)
log("bbox", list(center), maxdim)
bpy.ops.object.camera_add(location=center+mathutils.Vector((0,-maxdim*1.6, maxdim*0.35)))
cam=bpy.context.active_object
cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler()
bpy.context.scene.camera=cam
log("camera", list(cam.location))
if not [o for o in bpy.data.objects if o.type=='LIGHT']:
    bpy.ops.object.light_add(type='SUN', location=(5,-5,10)); bpy.context.active_object.data.energy=3
    log("lights_added")
sc=bpy.context.scene
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=8; sc.cycles.use_denoising=False
try: sc.cycles.threads=2
except Exception as e: log("threads_err", e)
sc.render.resolution_x=320; sc.render.resolution_y=427; sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG'; sc.render.filepath=os.path.join(outdir,"pass1_cycles.png")
log("rendering")
bpy.ops.render.render(write_still=True)
log("render_done", os.path.getsize(sc.render.filepath))
