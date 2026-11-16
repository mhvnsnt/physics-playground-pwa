#!/usr/bin/env python3
"""List-only inspect: print every object (name, type) + scene frame range.
No render, no save, no modification. Run: blender -b <blend> --python list_objects.py"""
import bpy
print("SCENE", bpy.context.scene.name, "frames",
      bpy.context.scene.frame_start, bpy.context.scene.frame_end,
      "fps", bpy.context.scene.render.fps, flush=True)
for o in bpy.data.objects:
    print("OBJ", repr(o.name), o.type, flush=True)
print("WORLDS", [w.name for w in bpy.data.worlds], flush=True)
print("CAMERAS", [o.name for o in bpy.data.objects if o.type == 'CAMERA'], flush=True)
print("LIGHTS", [o.name for o in bpy.data.objects if o.type == 'LIGHT'], flush=True)
print("IMAGES", len(bpy.data.images), "maxsize",
      max((max(i.size[0], i.size[1]) for i in bpy.data.images if i.size[0]), default=0), flush=True)
print("DONE_LIST", flush=True)
