"""Project the v4an f63 anus assembly into the back-hips medium camera using
Blender's own world_to_camera_view (correct axes), so the white object in
frame_0063 can be identified and the height verified.
Usage: blender -t 2 --background <v4an.blend> --python project_anus_v4an.py
"""
import bpy, json, math
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

OUT = "/home/hatch/workspace/kimiko-v151-fix/project_anus_v4an.json"
scene = bpy.context.scene
body = bpy.data.objects["Kiriko Mesh"]
tube = bpy.data.objects["ANUS_CanalTube"]
rim = bpy.data.objects.get("ANUS_RimTorus")
ias = bpy.data.objects.get("ANUS_IAS_Ring")
eas = bpy.data.objects.get("ANUS_EAS_Ring")

scene.frame_set(1)
bpy.context.view_layer.update()
mw = body.matrix_world
vs = [mw @ Vector(c) for c in body.bound_box]
cy = sum(v.y for v in vs) / len(vs)
cz = 0.98
vfov = 2 * math.atan(18.0 / 50.0)
dist = (1.25 * 1.18) / (2 * math.tan(vfov / 2))
cam_data = bpy.data.cameras.new("ProjCam")
cam_data.lens = 50.0
cam = bpy.data.objects.new("ProjCam", cam_data)
scene.collection.objects.link(cam)
cam.location = (0.0, cy + dist, cz)
cam.rotation_euler = (Vector((0.0, cy, cz)) - cam.location).to_track_quat("-Z", "Y").to_euler()
scene.camera = cam
scene.render.resolution_x = 540
scene.render.resolution_y = 960
bpy.context.view_layer.update()

def px(p_world):
    ndc = world_to_camera_view(scene, cam, p_world)
    return (round(ndc.x * 540, 1), round((1.0 - ndc.y) * 960, 1))

def obj_centroid(obj, frame, n=None):
    scene.frame_set(frame)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    eo = obj.evaluated_get(dg)
    verts = eo.data.vertices
    sel = verts if n is None else verts[:n]
    pts = [eo.matrix_world @ v.co for v in sel]
    return Vector((sum(p.x for p in pts)/len(pts),
                   sum(p.y for p in pts)/len(pts),
                   sum(p.z for p in pts)/len(pts)))

rep = {"camera_loc": [round(v, 4) for v in cam.location]}
for frame in (1, 63):
    rep[f"f{frame}"] = {}
    tv = obj_centroid(tube, frame, n=16)
    rep[f"f{frame}"]["tube_verge_world"] = [round(v, 4) for v in tv]
    rep[f"f{frame}"]["tube_verge_px"] = px(tv)
    tc = obj_centroid(tube, frame)
    rep[f"f{frame}"]["tube_centroid_px"] = px(tc)
    if rim:
        rc = obj_centroid(rim, frame)
        rep[f"f{frame}"]["rim_centroid_world"] = [round(v, 4) for v in rc]
        rep[f"f{frame}"]["rim_centroid_px"] = px(rc)
    if ias:
        rep[f"f{frame}"]["ias_centroid_px"] = px(obj_centroid(ias, frame))
    if eas:
        rep[f"f{frame}"]["eas_centroid_px"] = px(obj_centroid(eas, frame))

with open(OUT, "w") as f:
    json.dump(rep, f, indent=1)
print(json.dumps(rep, indent=1))
