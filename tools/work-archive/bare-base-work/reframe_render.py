import bpy
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/bare-base-work/qhala/qhala_bare.blend")
scene = bpy.context.scene
pts = []
for o in bpy.data.objects:
    if o.type == 'MESH' and not o.hide_render and not o.name.startswith("WGT") and not o.name.startswith("GZM_"):
        mw = o.matrix_world; pts += [mw @ Vector(v) for v in o.bound_box]
cen = sum(pts, Vector())/len(pts)
size = max(max(v.x for v in pts)-min(v.x for v in pts), max(v.y for v in pts)-min(v.y for v in pts), max(v.z for v in pts)-min(v.z for v in pts))
print("BBOX cen", cen, "size", size)
cam = scene.camera
if cam is None:
    cd = bpy.data.cameras.new("BareCam"); cam = bpy.data.objects.new("BareCam", cd); scene.collection.objects.link(cam); scene.camera = cam
cam.location = cen + Vector((0, -size*1.7, size*0.30))
cam.rotation_euler = (cen - cam.location).to_track_quat('-Z','Y').to_euler()
if cam.data.type == 'PERSP': cam.data.angle = 0.6
scene.render.filepath = "/home/hatch/workspace/bare-base-work/qhala/qhala_bare.png"
bpy.ops.render.render(write_still=True)
print("REFRAME_RENDER_DONE")
