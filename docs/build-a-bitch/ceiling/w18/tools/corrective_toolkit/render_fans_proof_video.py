"""Proof-video renders for Spec C Tool 3 (joints fans — knee/elbow).

Runs inside Blender 5.2 headless (under xvfb-run — bare -b aborts on
render, libEGL.so.1 missing):
  xvfb-run -a blender -b --python render_fans_proof_video.py -- \
      <Adri.glb> <toolkit_dir> <out_dir>

Builds the knee + elbow fans via the tool (Tool 3 ONLY — no Tool 1 keys,
so the fans' effect is attributable to the fans alone), then renders
side views (orthographic, along the measured hinge axis) at rest and at
full bend, fans OFF vs fans ON, plus an AXIAL knee view at 120 deg with
the rest cross-section ring overlaid (a thin annulus built from the rest
ray-star polygon, placed in the bent apex plane — the flesh should fill
it fans-on and fall inside it fans-off).  Records the primary-metric
area per render in <out_dir>/proof_metrics.json for the ffmpeg overlay.

Workbench engine (no GPU needed), 640x640 PNGs.
"""
import json
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

argv = sys.argv[sys.argv.index("--") + 1:]
GLB_PATH, TOOLKIT_DIR, OUT_DIR = argv
os.makedirs(OUT_DIR, exist_ok=True)

sys.path.insert(0, os.path.dirname(os.path.abspath(TOOLKIT_DIR.rstrip("/"))))
import corrective_toolkit  # noqa: E402
corrective_toolkit.register()
from corrective_toolkit import joints_fans as jf  # noqa: E402

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB_PATH)
mesh = bpy.data.objects["Adri Mesh"]
arm = bpy.data.objects["Adri Rig"]
for o in [o for o in bpy.data.objects
          if o.name not in ("Adri Mesh", "Adri Rig")]:
    bpy.data.objects.remove(o, do_unlink=True)

saved = jf.zero_all_pose(arm)
knee_entry, knee_rec = jf.build_fans(mesh, arm, "adri", "knee", "L")
elbow_entry, elbow_rec = jf.build_fans(mesh, arm, "adri", "elbow", "L")
jf.restore_all_pose(arm, saved)
print("BUILD DONE (knee + elbow fans)", flush=True)

scene = bpy.context.scene
scene.render.engine = "BLENDER_WORKBENCH"
scene.display.shading.light = "STUDIO"
scene.display.shading.color_type = "MATERIAL"
scene.display.shading.show_shadows = True
scene.display.shading.show_cavity = True
scene.display.shading.cavity_type = "BOTH"
scene.render.resolution_x = 640
scene.render.resolution_y = 640
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"

sun_data = bpy.data.lights.new("ProofSun", type="SUN")
sun_data.energy = 2.0
sun = bpy.data.objects.new("ProofSun", sun_data)
sun.rotation_euler = (math.radians(50), 0.0, math.radians(30))
scene.collection.objects.link(sun)

cam_data = bpy.data.cameras.new("ProofCam")
cam_data.type = "ORTHO"
cam_data.ortho_scale = 0.5
cam = bpy.data.objects.new("ProofCam", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam


def aim_cam(target_m, direction_m, ortho_scale=0.5):
    """Place the ortho camera 1.2 m from the target along direction."""
    cam_data.ortho_scale = ortho_scale
    cam.location = target_m + Vector(direction_m).normalized() * 1.2
    cam.rotation_euler = ((target_m - cam.location).to_track_quat("-Z", "Y")
                          .to_euler())
    bpy.context.view_layer.update()


def joint_centre(entry):
    return Vector((entry["centre_mm"][0] / 1000.0,
                   entry["centre_mm"][1] / 1000.0,
                   entry["centre_mm"][2] / 1000.0))


def posed_child_dir(entry):
    pb = arm.pose.bones[entry["child_bone"]]
    q = (arm.matrix_world @ pb.matrix).to_quaternion()
    d = q @ Vector((0.0, 1.0, 0.0))
    return (mesh.matrix_world.inverted().to_3x3() @ d).normalized()


# ---- rest cross-section ring (annulus from the rest ray-star polygon) --
# Built once in the rest apex plane (== limb plane at rest); re-aimed into
# the bent apex plane for the axial shots.  Inner/outer = rest star x
# 0.97 / 1.03 — a thin band at the rest boundary, so the flesh shows
# through its hole.
knee_centre = joint_centre(knee_entry)
knee_hinge = Vector(knee_entry["hinge_axis"]).normalized()
knee_limb = Vector(knee_entry["limb_dir"]).normalized()
rest_star = jf.ray_star_area(mesh, knee_centre, knee_limb,
                             u_hint=knee_hinge)
_nrm, _u, _v = jf._slice_basis(knee_limb, knee_hinge)
n_rays = len(rest_star["dists_mm"])
ring_verts = []
for i, d in enumerate(rest_star["dists_mm"]):
    a = 2.0 * math.pi * i / n_rays
    direction = _u * math.cos(a) + _v * math.sin(a)
    ring_verts.append(direction * (d * 1.03 / 1000.0))
    ring_verts.append(direction * (d * 0.97 / 1000.0))
ring_faces = []
for i in range(n_rays):
    a, b = 2 * i, 2 * ((i + 1) % n_rays)
    ring_faces.append((a, b, b + 1, a + 1))
ring_mesh = bpy.data.meshes.new("RestRingMesh")
ring_mesh.from_pydata(ring_verts, [], ring_faces)
ring_mesh.update()
ring_mat = bpy.data.materials.new("RestRingMat")
ring_mat.diffuse_color = (1.0, 0.08, 0.08, 1.0)
ring_mesh.materials.append(ring_mat)
ring = bpy.data.objects.new("RestRing", ring_mesh)
scene.collection.objects.link(ring)
ring.location = knee_centre
ring.rotation_euler = Matrix(( _u, _v, _nrm)).transposed().to_euler()
ring.hide_render = True
print("RING BUILT rest mean r %.1f mm, %d rays"
      % (rest_star["mean_r_mm"], n_rays), flush=True)


def set_fans(on):
    for rec in (knee_rec, elbow_rec):
        jf.set_fans_active(mesh, arm, rec, on)


def render_shot(name, entry, angle_deg, fans_on, view):
    """Pose, measure the primary metric, render one PNG. Returns metrics."""
    set_fans(fans_on)
    token = jf.pose_child(arm, entry["child_bone"],
                          entry["bend_axis"], angle_deg)
    try:
        centre = joint_centre(entry)
        hinge = Vector(entry["hinge_axis"]).normalized()
        limb = Vector(entry["limb_dir"]).normalized()
        if view == "side":
            ring.hide_render = True
            # camera on the OUTWARD side of the hinge axis (away from the
            # torso): the elbow's hinge points down-inward, so the + side
            # looks across the body at the hip; the - side looks in from
            # outside-above.
            body_ref = Vector((0.0, 0.0, 1.0))
            outward = hinge if hinge.dot(centre - body_ref) > 0.0 \
                else -hinge
            aim_cam(centre, outward, 0.5)
        else:  # axial: camera along the bent apex tangent, ring shown
            tangent = (limb + posed_child_dir(entry)).normalized()
            nrm, u, v = jf._slice_basis(tangent, hinge)
            ring.hide_render = False
            # the ring floats 80 mm toward the camera from the apex
            # plane: the leg's bulk on the camera side would otherwise
            # occlude it, and the ring is a VISUAL reference (the rest
            # outline, face-on) — the flesh behind it fills it fans-on
            # and falls short of it fans-off.
            ring.location = centre + tangent * 0.08
            ring.rotation_euler = Matrix((u, v, nrm)).transposed() \
                .to_euler()
            aim_cam(centre, tangent, 0.3)
        meas = jf.measure_joint_volume(mesh, arm, entry, angle_deg,
                                       fans_on)
        scene.render.filepath = os.path.join(OUT_DIR, name + ".png")
        bpy.ops.render.render(write_still=True)
    finally:
        jf.restore_pose_token(arm, token)
    set_fans(True)
    return {"polygon_mm2": meas["polygon"]["area_mm2"],
            "ray_mm2": meas["ray_star"]["area_mm2"],
            "plane": meas["plane"]}


metrics = {"shots": {}}
shots = [
    # (filename, entry, angle, view)
    ("knee_000_off", knee_entry, 0, "side"),
    ("knee_000_on", knee_entry, 0, "side"),
    ("knee_120_off", knee_entry, -120, "side"),
    ("knee_120_on", knee_entry, -120, "side"),
    ("knee_120_axial_off", knee_entry, -120, "axial"),
    ("knee_120_axial_on", knee_entry, -120, "axial"),
    ("elbow_000_off", elbow_entry, 0, "side"),
    ("elbow_000_on", elbow_entry, 0, "side"),
    ("elbow_090_off", elbow_entry, -90, "side"),
    ("elbow_090_on", elbow_entry, -90, "side"),
]
for name, entry, angle, view in shots:
    fans_on = name.endswith("_on")
    metrics["shots"][name] = render_shot(name, entry, angle, fans_on, view)
    print("RENDERED %s poly=%s ray=%s"
          % (name, metrics["shots"][name]["polygon_mm2"],
             metrics["shots"][name]["ray_mm2"]), flush=True)

jf.restore_all_pose(arm, saved)
with open(os.path.join(OUT_DIR, "proof_metrics.json"), "w") as f:
    json.dump(metrics, f, indent=2)
print("PROOF RENDERS DONE ->", OUT_DIR, flush=True)
