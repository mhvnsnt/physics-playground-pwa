#!/usr/bin/env python3
"""Bone applier for Kiriko (inside Blender).
Drives the RIGIFY control armature (object *RIGIFY*), NOT the deform bones:
Kiriko's deform bones carry COPY_TRANSFORMS from Kiriko_RIGIFY, so keyframing
deform bones directly is overridden. Amplitudes are calibrated approximations
for a face test, judged from test renders — not exact retarget values.
Usage:
  blender -b kiriko_bare.blend --python apply_face_bones.py -- \
    --timeline face_timeline.json --out kiriko_face.blend
Signs: jaw rotation negative-X drops the jaw (verified on frame 368 test);
eye yaw/pitch and brow/lip directions are the test-calibrated values in
the code comments. Tongue bones (tongue01-04) receive NO keys — the timeline
has no tongue channel, so the tongue stays still (stated limitation).
"""
import argparse, json, sys
import bpy

argv = sys.argv[sys.argv.index("--") + 1:]
ap = argparse.ArgumentParser()
ap.add_argument("--timeline", required=True)
ap.add_argument("--out", required=True)
args = ap.parse_args(argv)

data = json.load(open(args.timeline))
rig = next(o for o in bpy.data.objects if o.type == "ARMATURE" and "RIGIFY" in o.name)
print("RIG ARMATURE", rig.name)
pb = rig.pose.bones

def bone(name):
    return pb.get(name)

def set_rot(name, axis, value, frame):
    b = bone(name)
    if b is None:
        return
    b.rotation_mode = "XYZ"
    b.rotation_euler[axis] = value
    b.keyframe_insert("rotation_euler", frame=frame)

def set_loc(name, axis, value, frame, rest):
    b = bone(name)
    if b is None:
        return
    b.location[axis] = rest[name][axis] + value
    b.keyframe_insert("location", frame=frame)

# rest locations for lip bones (recorded at frame 1, before any keys)
rest = {}
for n in ["lipCorner.L", "lipCorner.R", "lipUpperMiddle", "lipLowerMiddle"]:
    b = bone(n)
    if b is not None:
        rest[n] = tuple(b.location)

for fr in data["frames"]:
    f = fr["frame"] + 1
    bs = fr["blendshapes"]
    jaw = bs.get("jawOpen", 0)
    set_rot("lowerJaw", 0, -jaw * 0.7, f)
    # eyes: yaw from out-in, pitch from up-down (per side)
    for side, out_c, in_c in [("L", "eyeLookOutLeft", "eyeLookInLeft"),
                              ("R", "eyeLookOutRight", "eyeLookInRight")]:
        yaw = (bs.get(out_c, 0) - bs.get(in_c, 0)) * 0.4
        pitch = (bs.get("eyeLookUpLeft" if side == "L" else "eyeLookUpRight", 0)
                 - bs.get("eyeLookDownLeft" if side == "L" else "eyeLookDownRight", 0)) * 0.3
        set_rot(f"eye.{side}", 2, yaw if side == "L" else -yaw, f)
        set_rot(f"eye.{side}", 0, -pitch, f)
    # eyelids close with blink
    for side in ["L", "R"]:
        blink = bs.get(f"eyeBlink{'Left' if side == 'L' else 'Right'}", 0)
        set_rot(f"eyelidUpper.{side}", 0, blink * 0.6, f)
        set_rot(f"eyelidLower.{side}", 0, -blink * 0.3, f)
    # brows: inner/outer up = negative-X rotation (raise); down = positive
    for side in ["L", "R"]:
        up_in = bs.get("browInnerUp", 0)
        up_out = bs.get(f"browOuterUp{'Left' if side == 'L' else 'Right'}", 0)
        down = bs.get(f"browDown{'Left' if side == 'L' else 'Right'}", 0)
        set_rot(f"browInner.{side}", 0, -up_in * 0.3 + down * 0.3, f)
        set_rot(f"browMid.{side}", 0, -up_in * 0.2 + down * 0.2, f)
        set_rot(f"browOuter.{side}", 0, -up_out * 0.3 + down * 0.3, f)
    # lips: pucker pulls corners inward + lips forward; smile pulls corners out/up
    pucker = bs.get("mouthPucker", 0)
    smile_l = bs.get("mouthSmileLeft", 0)
    smile_r = bs.get("mouthSmileRight", 0)
    if "lipCorner.L" in rest:
        set_loc("lipCorner.L", 0, pucker * 0.012 - smile_l * 0.010, f, rest)
        set_loc("lipCorner.R", 0, -pucker * 0.012 + smile_r * 0.010, f, rest)
        set_loc("lipCorner.L", 2, smile_l * 0.008, f, rest)
        set_loc("lipCorner.R", 2, smile_r * 0.008, f, rest)
    if "lipUpperMiddle" in rest:
        set_loc("lipUpperMiddle", 1, -pucker * 0.010, f, rest)
    if "lipLowerMiddle" in rest:
        set_loc("lipLowerMiddle", 1, -pucker * 0.010, f, rest)
        set_loc("lipLowerMiddle", 2, -jaw * 0.010, f, rest)

scene = bpy.context.scene
scene.render.fps = data["fps"]
scene.frame_start = 1
scene.frame_end = data["frames"][-1]["frame"] + 1
bpy.ops.wm.save_as_mainfile(filepath=args.out)
print(f"saved {args.out} frames 1-{scene.frame_end} (tongue: no keys, still by design)")
