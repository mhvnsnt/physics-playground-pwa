#!/usr/bin/env python3
"""Blender stills: Adri's real hand, baked hook_hands_w6 clip vs rest pose.
Run: xvfb-run -a env -u PYTHONPATH blender -b --python blender_stills.py
Renders (Workbench, 640x640): f210 AFTER (hook), f210 BEFORE (rest pose,
i.e. the shipped-mocap state: no finger animation), f000 AFTER, f390 AFTER.
Camera looks at the R hand from the palmar side.
"""
import bpy
import math
from mathutils import Vector

GLB = "/home/hatch/workspace/_ceiling-100-20261116/build/w6-hands/out/Adri_hook_hands_w6.glb"
OUT = "/home/hatch/workspace/_ceiling-100-20261116/build/w6-hands/out/blender_stills"

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB)
arm = None
for o in bpy.data.objects:
    if o.type == 'ARMATURE':
        arm = o
        break
print("armature:", arm.name if arm else None)
print("actions:", [a.name for a in bpy.data.actions])

scene = bpy.context.scene
scene.render.engine = 'BLENDER_WORKBENCH'
scene.render.resolution_x = 640
scene.render.resolution_y = 640
scene.render.fps = 30
scene.display.shading.light = 'STUDIO'
scene.display.shading.color_type = 'MATERIAL'
scene.display.shading.show_cavity = True

# R hand world position + palmar normal at rest.
bpy.context.view_layer.update()
pb = arm.pose.bones['DEF-hand.R']
hand_pos = arm.matrix_world @ pb.head
# palm normal in DEF-hand local = (-1, 0, 0) (see retarget_fingers.py)
mat = arm.matrix_world @ pb.matrix
palm_n = (mat.to_3x3() @ Vector((-1, 0, 0))).normalized()
print("hand_pos:", tuple(round(v, 3) for v in hand_pos),
      "palm_n:", tuple(round(v, 3) for v in palm_n))

cam_data = bpy.data.cameras.new("handcam")
cam_data.lens = 50
cam = bpy.data.objects.new("handcam", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam


def look_at(eye, target):
    cam.location = eye
    d = (target - eye).normalized()
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()


def reset_pose():
    """Force every pose bone back to rest (identity rotation, zero
    location offset, unit scale). Needed because removing the action
    alone does NOT reset already-evaluated pose transforms in-session
    (measured: f210_before rendered identical to f210_after)."""
    for pb in arm.pose.bones:
        try:
            pb.location = (0, 0, 0)
            pb.scale = (1, 1, 1)
            if pb.rotation_mode == 'QUATERNION':
                pb.rotation_quaternion = (1, 0, 0, 0)
            else:
                pb.rotation_euler = (0, 0, 0)
        except Exception:
            pass
    bpy.context.view_layer.update()


def render(tag, action_name, frame):
    if action_name is None:
        arm.animation_data.action = None
        reset_pose()
    else:
        arm.animation_data.action = bpy.data.actions[action_name]
    scene.frame_set(frame)
    bpy.context.view_layer.update()
    # re-read hand pos (pose may move it; fingers don't move the hand bone)
    pb2 = arm.pose.bones['DEF-hand.R']
    hp = arm.matrix_world @ pb2.head
    eye = hp + palm_n * 0.45 + Vector((0, 0, 0.06))
    look_at(eye, hp)
    scene.render.filepath = f"{OUT}/{tag}.png"
    bpy.ops.render.render(write_still=True)
    print("rendered", tag)


import os
os.makedirs(OUT, exist_ok=True)
render("f210_after", "hook_hands_w6", 211)
render("f210_before", None, 1)
render("f000_after", "hook_hands_w6", 1)
render("f390_after", "hook_hands_w6", 391)
print("DONE")
