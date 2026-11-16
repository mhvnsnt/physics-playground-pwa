#!/usr/bin/env python3
# Face close-up still from the saved adri_motion.blend (301, renders fine).
# Validates face_axis 1 / face_scale 0.35 (PROVISIONAL for the 301 + 454
# bakes): frame 400 = browInnerUp peak 0.7203 in the source (frame 399).
# If the brow visibly raises and the lips read right, the axis is correct;
# if the face twists, re-bake with --face-axis 0 (Kiriko 151 measured 0).
# Opens the saved blend (action set, rotation modes fixed, constraints
# muted) — renders ONE close-up still, no GLB, no full-body frames.
# Run under the guarded claim (run_face_closeup.sh), solo Blender only.
import bpy, os, sys, math
import mathutils

OUT = "/home/hatch/workspace/favorites-source-fix/proof/adri301"
BLEND = os.path.join(OUT, "adri_motion.blend")
FRAME = 400

_mp = "/home/hatch/workspace/favorites-source-fix/exports/motion_proof.py"
_src = open(_mp).read()
_src = _src[:_src.index("def main(")]
exec(compile(_src, _mp, "exec"), globals())

bpy.ops.wm.open_mainfile(filepath=BLEND)
arm = bpy.data.objects.get("Adri Rig")
print("FACE action=", arm.animation_data.action.name if arm.animation_data and arm.animation_data.action else None, flush=True)

scene = bpy.context.scene
setup_bright_scene(scene, 480, 640, 128)
scene.render.fps = 30
scene.render.image_settings.file_format = "PNG"
scene.frame_set(FRAME)

# head world position at this frame (evaluated pose)
deps = bpy.context.evaluated_depsgraph_get()
ev = arm.evaluated_get(deps)
head = ev.pose.bones.get("head") or ev.pose.bones.get("DEF-head")
hw = arm.matrix_world @ head.matrix.translation if head else mathutils.Vector((0, 0, 1.6))
# face is on the -Y side (front); camera 0.45 m in front, slightly above
cam_data = bpy.data.cameras.new("FaceCloseup")
cam_data.lens = 50
cam = bpy.data.objects.new("FaceCloseup", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam
cam.location = (hw.x, hw.y - 0.45, hw.z + 0.03)
direction = mathutils.Vector((hw.x, hw.y, hw.z)) - cam.location
cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
print("FACE head_world=", [round(v, 3) for v in hw], "cam=", [round(v, 3) for v in cam.location], flush=True)
scene.render.filepath = os.path.join(OUT, "face_closeup_400.png")
bpy.ops.render.render(write_still=True)
print("FACE_DONE", flush=True)
