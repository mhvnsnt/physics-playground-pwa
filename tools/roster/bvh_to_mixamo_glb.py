#!/usr/bin/env python3
"""Convert a study/mocap BVH to Mixamo-named GLB for tools/roster/retarget_inject.py.

Blender 5.2: run via
  blender --background --python tools/roster/bvh_to_mixamo_glb.py -- \\
    data/video-study/v5/v5.bvh /tmp/v5_mixamo.glb [max_frames]

Then:
  python3 tools/roster/retarget_inject.py /tmp/v5_mixamo.glb STUDY_v5_bvh \\
    examples/kiriko/Kiriko_full.glb examples/kiriko/Kiriko_study_v5.glb \\
    --fps 30 --name STUDY_v5_bvh --drop-frozen

Does NOT overwrite Qhala_complete or source hero GLBs — always write a sibling *_study_*.glb.
"""
import bpy, sys, os

def main():
  argv = sys.argv[sys.argv.index("--")+1:]
  bvh_path, out_path = argv[:2]
  max_frames = int(argv[2]) if len(argv) > 2 else 0  # 0 = full clip
  bpy.ops.wm.read_factory_settings(use_empty=True)
  bpy.ops.import_anim.bvh(
    filepath=os.path.abspath(bvh_path), axis_forward="-Z", axis_up="Y",
    update_scene_fps=True, update_scene_duration=True, global_scale=0.01)
  arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
  # study.py BVH names → Mixamo so retarget_inject MAP hits Genesis/Rigify/DEF-bip
  rename = {
    "Hips": "mixamorig:Hips",
    "Spine": "mixamorig:Spine",
    "Chest": "mixamorig:Spine2",  # maps to 'chest' job
    "Neck": "mixamorig:Neck",
    "Head": "mixamorig:Head",
    "LeftShoulder": "mixamorig:LeftShoulder",
    "LeftArm": "mixamorig:LeftArm",
    "LeftForeArm": "mixamorig:LeftForeArm",
    "LeftHand": "mixamorig:LeftHand",
    "RightShoulder": "mixamorig:RightShoulder",
    "RightArm": "mixamorig:RightArm",
    "RightForeArm": "mixamorig:RightForeArm",
    "RightHand": "mixamorig:RightHand",
    "LeftUpLeg": "mixamorig:LeftUpLeg",
    "LeftLeg": "mixamorig:LeftLeg",
    "LeftFoot": "mixamorig:LeftFoot",
    "LeftToeBase": "mixamorig:LeftToeBase",
    "RightUpLeg": "mixamorig:RightUpLeg",
    "RightLeg": "mixamorig:RightLeg",
    "RightFoot": "mixamorig:RightFoot",
    "RightToeBase": "mixamorig:RightToeBase",
  }
  bpy.context.view_layer.objects.active = arm
  bpy.ops.object.mode_set(mode="EDIT")
  eb = arm.data.edit_bones
  for old, new in rename.items():
    if old in eb:
      eb[old].name = new
  bpy.ops.object.mode_set(mode="OBJECT")
  act = arm.animation_data.action if arm.animation_data else None
  f0, f1 = 1, 120
  if act:
    act.name = "STUDY_v5_bvh"
    fr = act.frame_range
    f0 = int(fr[0])
    f1 = int(fr[1]) if max_frames <= 0 else min(int(fr[1]), f0 + max_frames - 1)
  bpy.context.scene.frame_start = f0
  bpy.context.scene.frame_end = f1
  print("RANGE", f0, f1)
  bpy.ops.export_scene.gltf(
    filepath=os.path.abspath(out_path), export_format="GLB",
    export_animations=True, export_force_sampling=True, export_skins=True)
  print("WROTE", out_path, os.path.getsize(out_path))
  print("BONES", [b.name for b in arm.pose.bones])

if __name__ == "__main__":
  main()
