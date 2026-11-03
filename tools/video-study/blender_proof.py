"""blender_proof.py - BVH retarget proof inside Blender (bpy).

Imports a BVH produced by study.py onto an armature in Blender, adds a
ground plane + sun + camera, and renders two proof frames (Workbench
engine, bone display = octahedral) so the retargeted motion can be
eyeballed outside the pipeline that produced it.

Run (headless needs an X server for libEGL on this VM - use xvfb-run):
  xvfb-run -a env -u PYTHONPATH <blender> -b --python blender_proof.py -- \
      --bvh ../../data/video-study/v5/v5.bvh --out ../../data/video-study/v5/proof \
      --frames 25,55
"""
import argparse, math, os, sys

import bpy
from mathutils import Vector


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--bvh", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--frames", default="25,55", help="comma-separated BVH frame numbers")
    return ap.parse_args(argv)


def main():
    a = parse_args()
    os.makedirs(a.out, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_anim.bvh(filepath=os.path.abspath(a.bvh),
                            axis_forward="-Z", axis_up="Y", update_scene_fps=True)
    arm = next(o for o in bpy.context.scene.objects if o.type == "ARMATURE")
    arm.data.display_type = "OCTAHEDRAL"
    arm.show_in_front = True
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.display.shading.light = "STUDIO"
    scene.display.shading.color_type = "RANDOM"
    scene.render.resolution_x = 480
    scene.render.resolution_y = 640
    scene.render.image_settings.file_format = "PNG"

    # ground plane under the armature's bounding box
    bb = [arm.matrix_world @ Vector(c) for c in arm.bound_box]
    xs = [v.x for v in bb]; ys = [v.y for v in bb]; zs = [v.z for v in bb]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    size = max(max(xs) - min(xs), max(ys) - min(ys), 2.0) * 2.2
    bpy.ops.mesh.primitive_plane_add(size=size, location=(cx, cy, 0))
    bpy.ops.object.light_add(type="SUN", location=(cx + 3, cy - 4, 6))
    cam_data = bpy.data.cameras.new("cam")
    cam = bpy.data.objects.new("cam", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam

    root_bone = arm.pose.bones.get("Hips")
    for f in [int(x) for x in a.frames.split(",") if x.strip()]:
        scene.frame_set(f)
        bpy.context.view_layer.update()
        head = arm.matrix_world @ root_bone.head if root_bone else Vector((cx, cy, 1))
        dist = size * 0.95
        ang = math.radians(35)
        cam.location = (head.x + dist * math.sin(ang), head.y - dist * math.cos(ang),
                        head.z + size * 0.18)
        direction = Vector(head) - Vector(cam.location)
        cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = os.path.join(os.path.abspath(a.out),
                                             f"blender_f{f}.png")
        bpy.ops.render.render(write_still=True)
        print(f"PROOF rendered frame {f} -> {scene.render.filepath}")


if __name__ == "__main__":
    main()
