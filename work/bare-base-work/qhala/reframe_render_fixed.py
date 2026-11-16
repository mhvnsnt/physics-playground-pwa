import bpy, math
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/bare-base-work/qhala/qhala_bare.blend")
scene = bpy.context.scene
pts = []
for o in bpy.data.objects:
    if o.type == 'MESH' and not o.hide_render and not o.name.startswith("WGT") and not o.name.startswith("GZM_"):
        mw = o.matrix_world
        pts += [mw @ Vector(v) for v in o.bound_box]
mins = Vector((min(v.x for v in pts), min(v.y for v in pts), min(v.z for v in pts)))
maxs = Vector((max(v.x for v in pts), max(v.y for v in pts), max(v.z for v in pts)))
cen = (mins + maxs) / 2.0
width = maxs.x - mins.x
height = maxs.z - mins.z
print("BBOX min", mins, "max", maxs, "cen", cen, "width", width, "height", height)
cam = scene.camera
if cam is None:
    cd = bpy.data.cameras.new("BareCam")
    cam = bpy.data.objects.new("BareCam", cd)
    scene.collection.objects.link(cam)
    scene.camera = cam
if cam.data.type == 'PERSP':
    cam.data.angle = 0.6
fov = cam.data.angle
aspect = scene.render.resolution_x / max(1, scene.render.resolution_y)
dist_h = (height / 2.0) / math.tan(fov / 2.0)
dist_w = (width / 2.0) / (math.tan(fov / 2.0) * aspect)
dist = max(dist_h, dist_w) * 1.30
cam.location = cen + Vector((0, -dist, 0))
cam.rotation_euler = (cen - cam.location).to_track_quat('-Z', 'Y').to_euler()
print("CAM dist", dist, "loc", cam.location)
scene.render.filepath = "/home/hatch/workspace/bare-base-work/qhala/qhala_bare.png"
bpy.ops.render.render(write_still=True)
print("REFRAME_FIXED_DONE")
