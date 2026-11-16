"""Proof-video renders for Spec C Tool 1 (knee bend before/after).

Runs inside Blender 5.2 headless:
  blender -b --python render_proof_video.py -- \
      <Adri.glb> <toolkit_dir> <out_dir>

Builds the 4-stage knee set via the operators (same build as the test),
then renders the left knee at 0/30/60/90/120 deg, side view (orthographic),
twice per angle: BEFORE (corrective drivers muted, keys 0) and AFTER
(drivers live).  Records the ray-star cross-section numbers per render in
<out_dir>/proof_metrics.json for the ffmpeg overlay step.

Workbench engine (no GPU needed), 640x640 PNGs.
"""
import json
import math
import os
import sys

import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
GLB_PATH, TOOLKIT_DIR, OUT_DIR = argv
os.makedirs(OUT_DIR, exist_ok=True)

sys.path.insert(0, os.path.dirname(os.path.abspath(TOOLKIT_DIR.rstrip("/"))))
import corrective_toolkit  # noqa: E402
corrective_toolkit.register()
from corrective_toolkit import corrective_keys as ck  # noqa: E402

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB_PATH)
mesh = bpy.data.objects["Adri Mesh"]
arm = bpy.data.objects["Adri Rig"]
for o in [o for o in bpy.data.objects
          if o.name not in ("Adri Mesh", "Adri Rig")]:
    bpy.data.objects.remove(o, do_unlink=True)

# build the knee set (operators, test sculpt) — the tool under proof.
# Start from a clean manifest: the operator appends and rejects duplicate
# morph names (correct — re-running must not silently double the set).
_proof_manifest = os.path.join(OUT_DIR, "proof-jcm.json")
if os.path.exists(_proof_manifest):
    os.remove(_proof_manifest)
bpy.ops.w18.build_corrective_set(
    mesh_name="Adri Mesh", armature_name="Adri Rig", model="adri",
    preset="knee", side="L", sculpt_mode="test_push", sculpt_mm=8.0,
    manifest_path=_proof_manifest)
print("BUILD DONE", flush=True)

# ---- camera: orthographic side view of the left knee (fixed target:

# ---- camera: orthographic side view of the left knee (fixed target:
# the knee joint itself does not translate when the shin bends)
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

cam_data = bpy.data.cameras.new("ProofCam")
cam_data.type = "ORTHO"
cam_data.ortho_scale = 0.5
cam = bpy.data.objects.new("ProofCam", cam_data)
scene.collection.objects.link(cam)
cam.location = (1.2, -0.05, 0.50)
target = Vector((0.14, -0.05, 0.50))
cam.rotation_euler = ((target - cam.location).to_track_quat("-Z", "Y")
                      .to_euler())
scene.camera = cam

# a sun for a little definition (Workbench STUDIO lights dominate, but the
# sun does no harm and helps if shading falls back)
sun_data = bpy.data.lights.new("ProofSun", type="SUN")
sun_data.energy = 2.0
sun = bpy.data.objects.new("ProofSun", sun_data)
sun.rotation_euler = (math.radians(50), 0.0, math.radians(30))
scene.collection.objects.link(sun)


def pose_bend(joint, signed_deg):
    pb = arm.pose.bones[joint]
    pb.rotation_mode = "XYZ"
    pb.rotation_euler = (math.radians(signed_deg), 0.0, 0.0)
    bpy.context.view_layer.update()


metrics = {"angles": {}}
for theta in (0, 30, 60, 90, 120):
    pose_bend("DEF-shin.L", -theta)
    star_live = ck.joint_ray_star(mesh, arm, "DEF-shin.L")
    # BEFORE: mute the drivers, force every key to 0
    muted = ck._mute_shape_key_drivers(mesh, True)
    for kb in mesh.data.shape_keys.key_blocks:
        kb.value = 0.0
    bpy.context.view_layer.update()
    star_off = ck.joint_ray_star(mesh, arm, "DEF-shin.L")
    scene.render.filepath = os.path.join(OUT_DIR, "knee_%03d_before.png" % theta)
    bpy.ops.render.render(write_still=True)
    # AFTER: drivers live again (re-pose to re-engage)
    ck._restore_driver_mute(muted)
    pose_bend("DEF-shin.L", -theta)
    scene.render.filepath = os.path.join(OUT_DIR, "knee_%03d_after.png" % theta)
    bpy.ops.render.render(write_still=True)
    metrics["angles"][theta] = {"before": star_off, "after": star_live}
    print("RENDERED angle %d before front=%.2f after front=%.2f"
          % (theta, star_off["front"], star_live["front"]), flush=True)

pose_bend("DEF-shin.L", 0.0)
with open(os.path.join(OUT_DIR, "proof_metrics.json"), "w") as f:
    json.dump(metrics, f, indent=2)
print("PROOF RENDERS DONE ->", OUT_DIR, flush=True)
