"""Ray-cast the TARGET anus position from the f63 medium frame.

The medium frame (render_lowmem_gpu_v2_back.py back-hips camera, 540x960,
50mm) shows the anus at pixel (262.7, 535.3); the visible cleft runs
y~440..600, so the anatomical target (0.82 down the cleft, lower end,
just above the perineum) is y~571. Cast a ray from the camera through
pixel (262.7, 571) at frame 63 and take the skin hit point as the target
anus position. Express the shift in the PELVIS BONE's local frame so it
is pose-consistent across the clip, then convert to the world delta at
frame 1 (where the fix script applies the move).
"""
import bpy, json, math
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

OUT = "/home/hatch/workspace/kimiko-v151-fix/target_raycast.json"
PX, PY = 262.7, 571.0        # target pixel in the f63 medium frame
PX_CUR, PY_CUR = 262.7, 535.3  # current anus pixel (sanity check)
W, H = 540, 960
rig = bpy.data.objects["Kiriko"]
body = bpy.data.objects["Kiriko Mesh"]
scene = bpy.context.scene
scene.render.resolution_x = W
scene.render.resolution_y = H

# --- medium camera, exactly as render_lowmem_gpu_v2_back.py, EXCEPT the
# aim x: the bound_box centre x (-0.1727) is the REST-mesh bound-box
# centre, but the medium frame has the anus at x=262.7 (near centre), so
# its camera aims at the model's midline. Verify by projecting the f63
# anus: it must land at (262.7, 535.3). We set cx to the frame-1 anus
# centroid x (the model's midline) and check the projection below. ---
scene.frame_set(1)
bpy.context.view_layer.update()
mw = body.matrix_world
vs = [mw @ Vector(c) for c in body.bound_box]
cy = sum(v.y for v in vs) / len(vs)
cz = 0.98
# cx = world midline x=0: the f63 anus projects to (262.7, 535.3) only when
# the camera aims at x=0 (the rig/world midline), not at the f1 anus x
# (0.0404, which puts the f63 anus at pixel 291). Verified by projection.
cx = 0.0
vfov = 2 * math.atan(18.0 / 50.0)
dist = (1.25 * 1.18) / (2 * math.tan(vfov / 2))
cam_data = bpy.data.cameras.new("RayCam")
cam_data.lens = 50.0
cam = bpy.data.objects.new("RayCam", cam_data)
scene.collection.objects.link(cam)
cam.location = (cx, cy + dist, cz)
cam.rotation_euler = (Vector((cx, cy, cz)) - cam.location).to_track_quat("-Z", "Y").to_euler()
scene.camera = cam
rep = {"camera_location": [round(v, 4) for v in cam.location],
       "camera_aim": [round(cx, 4), round(cy, 4), cz],
       "camera_distance": round(dist, 4)}
print("CAM", rep["camera_location"], "aim", rep["camera_aim"])

def ray_for_pixel(px, py):
    """Ray (origin, direction) in world space through image pixel (px, py).
    Built analytically from the camera view frame: view_frame corners are
    [TR, BR, BL, TL] in camera local space (x=right, y=up, z=-focal), so
    we take the half-extents rather than assuming a corner order."""
    corners = cam_data.view_frame(scene=scene)
    half_w = max(c.x for c in corners)
    half_h = max(c.y for c in corners)
    zf = corners[0].z  # negative (focal plane in front of the camera)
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

# --- frame 63: ray-cast the target pixel + the current pixel ---
scene.frame_set(63)
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
C63 = anus_centroid_world(63)
rep["anus_centroid_f63_world"] = [round(v, 4) for v in C63]
_ndc = world_to_camera_view(scene, cam, C63)
rep["anus_f63_projection_px"] = [round(_ndc.x * W, 1), round((1 - _ndc.y) * H, 1)]
print("F63 ANUS projects to pixel", rep["anus_f63_projection_px"],
      "(measured 262.7, 535.3)")
for label, (px, py) in (("target", (PX, PY)), ("current", (PX_CUR, PY_CUR))):
    origin, direction = ray_for_pixel(px, py)
    hit, loc, normal, index, obj, matrix = scene.ray_cast(dg, origin, direction)
    rep[label] = {"pixel": [px, py], "hit": hit,
                  "location_world": [round(v, 4) for v in loc] if hit else None,
                  "object": obj.name if hit and obj else None,
                  "face_index": index if hit else None,
                  "normal_world": [round(v, 3) for v in normal] if hit else None}
    print(label.upper(), "hit:", hit, "loc:", [round(v, 4) for v in loc] if hit else None,
          "obj:", obj.name if hit and obj else None)
    if hit and label == "target":
        rep["shift_world_f63_m"] = [round(v, 5) for v in (loc - C63)]
        rep["shift_world_f63_mm"] = round((loc - C63).length * 1000, 1)
        # pelvis bone local shift (pose-consistent)
        bone_mat = rig.matrix_world @ rig.pose.bones["pelvis"].matrix
        # bone pose matrix in world at f63: use the evaluated pose bone
        pb = rig.pose.bones["pelvis"]
        bone_world = rig.matrix_world @ pb.matrix
        D_bone = bone_world.inverted().to_3x3() @ (loc - C63)
        rep["shift_bone_local_m"] = [round(v, 5) for v in D_bone]
        rep["shift_bone_local_mm"] = round(D_bone.length * 1000, 1)
        # world delta at frame 1 (where the fix applies the move)
        scene.frame_set(1)
        bpy.context.view_layer.update()
        pb1 = rig.pose.bones["pelvis"]
        bone_world_1 = rig.matrix_world @ pb1.matrix
        D_world_1 = bone_world_1.to_3x3() @ D_bone
        rep["shift_world_f1_m"] = [round(v, 5) for v in D_world_1]
        rep["shift_world_f1_mm"] = round(D_world_1.length * 1000, 1)
        rep["target_world"] = [round(v, 4) for v in loc]
        print("SHIFT f63 mm:", rep["shift_world_f63_mm"], "bone-local mm:",
              rep["shift_bone_local_mm"], "world@f1 mm:", rep["shift_world_f1_mm"])

with open(OUT, "w") as f:
    json.dump(rep, f, indent=1)
print(json.dumps(rep, indent=1))
