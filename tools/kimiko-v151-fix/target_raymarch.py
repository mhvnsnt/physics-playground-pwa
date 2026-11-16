"""March along the camera ray through a pixel, collecting EVERY hit on the
Kiriko Mesh (skipping the hidden cloth-sim meshes). The anus sits at the
BOTTOM of the intergluteal cleft, so the DEEPEST hit along the ray (the
farthest from the camera) is the cleft-bottom skin where the anus belongs.
Camera: medium back-hips camera, aim x=0 (verified: f63 anus projects to
262.6, 536.7 vs measured 262.7, 535.3).
"""
import bpy, json, math
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

OUT = "/home/hatch/workspace/kimiko-v151-fix/target_raymarch.json"
W, H = 540, 960
rig = bpy.data.objects["Kiriko"]
body = bpy.data.objects["Kiriko Mesh"]
scene = bpy.context.scene
scene.render.resolution_x = W
scene.render.resolution_y = H

scene.frame_set(1)
bpy.context.view_layer.update()
mw = body.matrix_world
vs = [mw @ Vector(c) for c in body.bound_box]
cy = sum(v.y for v in vs) / len(vs)
cz = 0.98
cx = 0.0
vfov = 2 * math.atan(18.0 / 50.0)
dist = (1.25 * 1.18) / (2 * math.tan(vfov / 2))
cam_data = bpy.data.cameras.new("MarchCam")
cam_data.lens = 50.0
cam = bpy.data.objects.new("MarchCam", cam_data)
scene.collection.objects.link(cam)
cam.location = (cx, cy + dist, cz)
cam.rotation_euler = (Vector((cx, cy, cz)) - cam.location).to_track_quat("-Z", "Y").to_euler()
scene.camera = cam

def ray_for_pixel(px, py):
    corners = cam_data.view_frame(scene=scene)
    half_w = max(c.x for c in corners)
    half_h = max(c.y for c in corners)
    zf = corners[0].z
    ndc_x = (px / W) * 2.0 - 1.0
    ndc_y = 1.0 - (py / H) * 2.0
    d_cam = Vector((ndc_x * half_w, ndc_y * half_h, zf)).normalized()
    d_world = (cam.matrix_world.to_3x3() @ d_cam).normalized()
    return cam.matrix_world.translation.copy(), d_world

def anus_centroid_world(frame):
    scene.frame_set(frame)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    eo = body.evaluated_get(dg)
    idx = eo.data.materials.find("AP_Anus-1")
    pts = [eo.matrix_world @ p.center for p in eo.data.polygons
           if p.material_index == idx]
    return Vector((sum(v.x for v in pts) / len(pts),
                   sum(v.y for v in pts) / len(pts),
                   sum(v.z for v in pts) / len(pts)))

scene.frame_set(63)
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
C63 = anus_centroid_world(63)
rep = {"anus_f63_world": [round(v, 4) for v in C63]}
print("F63 anus:", [round(v, 4) for v in C63])

def march(px, py, label):
    origin, direction = ray_for_pixel(px, py)
    hits = []
    o = origin
    for _ in range(12):
        hit, loc, normal, index, obj, matrix = scene.ray_cast(dg, o, direction)
        if not hit:
            break
        # skip the hidden cloth-sim meshes (not in the render)
        if obj is not None and obj.name.endswith("_sim"):
            o = loc + direction * 0.002
            continue
        d = (loc - origin).length
        hits.append({"dist_m": round(d, 4),
                     "loc": [round(v, 4) for v in loc],
                     "object": obj.name if obj else None,
                     "normal": [round(v, 3) for v in normal]})
        o = loc + direction * 0.002
    rep[label] = {"pixel": [px, py], "hits": hits}
    print(label, "pixel", px, py, "->", len(hits), "skin hits")
    for h in hits:
        print("   d", h["dist_m"], "loc", h["loc"], h["object"])
    return hits

cur = march(262.7, 535.3, "current_pixel")
tgt = march(262.7, 571.0, "target_pixel")
# the target anus position = deepest hit on the target ray
if tgt:
    deep = tgt[-1]
    rep["target_deepest"] = deep
    rep["shift_world_f63_m"] = [round(v, 5) for v in
                                (Vector(deep["loc"]) - C63)]
    rep["shift_world_f63_mm"] = round((Vector(deep["loc"]) - C63).length * 1000, 1)
    print("TARGET DEEPEST:", deep["loc"], "shift mm:", rep["shift_world_f63_mm"])
    # bone-local shift (pose-consistent)
    pb = rig.pose.bones["pelvis"]
    bone_world = rig.matrix_world @ pb.matrix
    D_bone = bone_world.inverted().to_3x3() @ (Vector(deep["loc"]) - C63)
    rep["shift_bone_local_m"] = [round(v, 5) for v in D_bone]
    rep["shift_bone_local_mm"] = round(D_bone.length * 1000, 1)
    scene.frame_set(1)
    bpy.context.view_layer.update()
    pb1 = rig.pose.bones["pelvis"]
    bone_world_1 = rig.matrix_world @ pb1.matrix
    D_world_1 = bone_world_1.to_3x3() @ D_bone
    rep["shift_world_f1_m"] = [round(v, 5) for v in D_world_1]
    rep["shift_world_f1_mm"] = round(D_world_1.length * 1000, 1)
    print("SHIFT bone-local mm:", rep["shift_bone_local_mm"],
          "world@f1 mm:", rep["shift_world_f1_mm"])

with open(OUT, "w") as f:
    json.dump(rep, f, indent=1)
print(json.dumps(rep, indent=1))
