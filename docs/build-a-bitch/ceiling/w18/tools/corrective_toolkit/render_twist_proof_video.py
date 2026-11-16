"""Proof-video renders for Spec C Tool 2 (secondary controllers —
knee/elbow, Twist mode vs Tool 1 corrective keys).

Runs inside Blender 5.2 headless (under xvfb-run — bare -b aborts on
render, libEGL.so.1 missing):
  xvfb-run -a blender -b --python render_twist_proof_video.py -- \
      <Adri.glb> <toolkit_dir> <out_dir>

Builds Tool 1's knee+elbow set AND Tool 2's Twist controllers, then
renders side views (orthographic, along the measured hinge axis) at rest
and at full bend: corrective-only vs controllers-only vs both, with the
cross-section area (Tool 3's apex-polygon metric) recorded per render in
<out_dir>/proof_metrics.json for the ffmpeg overlay.  The comparison is
the acceptance test itself (Spec C.5 item 2) — same run, same joints,
same metric — so the video shows what the numbers say.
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
from corrective_toolkit import joints_fans as jf  # noqa: E402
from corrective_toolkit import secondary_controllers as sc  # noqa: E402

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB_PATH)
mesh = bpy.data.objects["Adri Mesh"]
arm = bpy.data.objects["Adri Rig"]
for o in [o for o in bpy.data.objects
          if o.name not in ("Adri Mesh", "Adri Rig")]:
    bpy.data.objects.remove(o, do_unlink=True)

saved = jf.zero_all_pose(arm)
bpy.ops.w18.build_corrective_set(
    mesh_name="Adri Mesh", armature_name="Adri Rig", model="adri",
    preset="knee", side="L", sculpt_mode="test_push", sculpt_mm=8.0,
    manifest_path="")
bpy.ops.w18.build_corrective_set(
    mesh_name="Adri Mesh", armature_name="Adri Rig", model="adri",
    preset="elbow", side="L", sculpt_mode="test_push", sculpt_mm=8.0,
    manifest_path="")
knee_entry, knee_rec = sc.build_controllers(mesh, arm, "adri", "knee",
                                            "L", mode="twist")
elbow_entry, elbow_rec = sc.build_controllers(mesh, arm, "adri", "elbow",
                                              "L", mode="twist")
jf.restore_all_pose(arm, saved)
print("BUILD DONE (Tool 1 knee+elbow + Tool 2 Twist knee+elbow)",
      flush=True)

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


def _set_sk_muted(mute):
    sk = mesh.data.shape_keys
    states = []
    if sk is not None and sk.animation_data is not None:
        for fc in sk.animation_data.drivers:
            states.append((fc, fc.mute))
            fc.mute = mute
    bpy.context.view_layer.update()
    return states


def _restore_sk(states):
    for fc, was in states:
        fc.mute = was
    bpy.context.view_layer.update()


def set_condition(rec, controllers_on, keys_live):
    """One of the four equivalence conditions, by name."""
    sc.set_controllers_active(mesh, arm, rec, controllers_on)
    if keys_live:
        # keys live: unmute all shape-key drivers
        sk = mesh.data.shape_keys
        if sk is not None and sk.animation_data is not None:
            for fc in sk.animation_data.drivers:
                fc.mute = False
        bpy.context.view_layer.update()
    else:
        _set_sk_muted(True)


def render_shot(name, entry, rec, angle_deg, controllers_on, keys_live):
    """Pose, measure the primary metric, render one PNG."""
    set_condition(rec, controllers_on, keys_live)
    token = jf.pose_child(arm, entry["child_bone"],
                          entry["bend_axis"], angle_deg)
    try:
        centre = joint_centre(entry)
        hinge = Vector(entry["hinge_axis"]).normalized()
        # camera on the OUTWARD side of the hinge axis (away from the
        # torso): the elbow's hinge points down-inward, so the + side
        # looks across the body at the hip; the - side looks in from
        # outside-above.
        body_ref = Vector((0.0, 0.0, 1.0))
        outward = hinge if hinge.dot(centre - body_ref) > 0.0 \
            else -hinge
        aim_cam(centre, outward, 0.5)
        meas = jf.measure_joint_volume(mesh, arm, entry, angle_deg,
                                       controllers_on)
        scene.render.filepath = os.path.join(OUT_DIR, name + ".png")
        bpy.ops.render.render(write_still=True)
    finally:
        jf.restore_pose_token(arm, token)
    # leave the rig in the both-on state for the next shot's setup
    sc.set_controllers_active(mesh, arm, rec, True)
    sk = mesh.data.shape_keys
    if sk is not None and sk.animation_data is not None:
        for fc in sk.animation_data.drivers:
            fc.mute = False
    bpy.context.view_layer.update()
    return {"polygon_mm2": meas["polygon"]["area_mm2"],
            "ray_mm2": meas["ray_star"]["area_mm2"],
            "plane": meas["plane"]}


metrics = {"shots": {}}
# (filename, entry, rec, angle, controllers_on, keys_live)
shots = [
    ("knee_000_corr", knee_entry, knee_rec, 0, False, True),
    ("knee_000_ctrl", knee_entry, knee_rec, 0, True, False),
    ("knee_120_corr", knee_entry, knee_rec, -120, False, True),
    ("knee_120_ctrl", knee_entry, knee_rec, -120, True, False),
    ("knee_120_both", knee_entry, knee_rec, -120, True, True),
    ("elbow_000_corr", elbow_entry, elbow_rec, 0, False, True),
    ("elbow_000_ctrl", elbow_entry, elbow_rec, 0, True, False),
    ("elbow_090_corr", elbow_entry, elbow_rec, -90, False, True),
    ("elbow_090_ctrl", elbow_entry, elbow_rec, -90, True, False),
    ("elbow_090_both", elbow_entry, elbow_rec, -90, True, True),
]
for name, entry, rec, angle, ctrl_on, keys_live in shots:
    metrics["shots"][name] = render_shot(name, entry, rec, angle,
                                          ctrl_on, keys_live)
    print("RENDERED %s poly=%s ray=%s"
          % (name, metrics["shots"][name]["polygon_mm2"],
             metrics["shots"][name]["ray_mm2"]), flush=True)

jf.restore_all_pose(arm, saved)
with open(os.path.join(OUT_DIR, "proof_metrics.json"), "w") as f:
    json.dump(metrics, f, indent=2)
print("PROOF RENDERS DONE ->", OUT_DIR, flush=True)
