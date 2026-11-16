#!/usr/bin/env python3
"""Generic face-timeline applier (Blender, run inside Blender).
Usage (Blender 5.x):
  blender -b <model.blend> --python apply_face_timeline.py -- \
    --timeline face_timeline.json --mapping mapping.json --out out.blend \
    --object "Adri Mesh" --div2-scale 2.0
mapping.json: {"blendshape_channel": "shape_key_name", ...} — edit per model.
Only shape-key targets are handled here (Adri, Qhala). Bone targets
(Kiriko) use apply_face_bones.py instead.
For each sampled frame in the timeline, every mapped shape key gets a
keyframe at that frame with the (optionally scaled, clamped 0..1) value.
Scene fps is set to the timeline fps (30); frame range = timeline range.
"""
import argparse, json, sys
import bpy

argv = sys.argv[sys.argv.index("--") + 1:]
ap = argparse.ArgumentParser()
ap.add_argument("--timeline", required=True)
ap.add_argument("--mapping", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--object", required=True)
ap.add_argument("--div2-scale", type=float, default=1.0)
args = ap.parse_args(argv)

data = json.load(open(args.timeline))
mapping = json.load(open(args.mapping))
ob = bpy.data.objects[args.object]
sk = ob.data.shape_keys
assert sk, f"{args.object} has no shape keys"
keys = {k.name: k for k in sk.key_blocks}
flat = [x for v in mapping.values() for x in (v if isinstance(v, list) else [v])]
missing = [v for v in flat if v not in keys]
# Daz rigs drive every shape key with a driver, which overrides keyframes.
# In this WORKING COPY only (original blend untouched), remove the drivers
# for mapped keys so the baked timeline actually drives them.
if sk.animation_data and sk.animation_data.drivers:
    targets = {f'key_blocks["{n}"].value' for n in flat}
    for d in list(sk.animation_data.drivers):
        if d.data_path in targets:
            sk.animation_data.drivers.remove(d)
    print("drivers removed for mapped keys")
print("MAPPING missing keys:", missing)
scene = bpy.context.scene
scene.render.fps = data["fps"]
frames = data["frames"]
scene.frame_start = frames[0]["frame"] + 1  # Blender frames are 1-based
scene.frame_end = frames[-1]["frame"] + 1
for fr in frames:
    scene.frame_set(fr["frame"] + 1)
    for ch, keynames in mapping.items():
        if isinstance(keynames, str):
            keynames = [keynames]
        v = fr["blendshapes"].get(ch, 0.0)
        for keyname in keynames:
            if keyname not in keys:
                continue
            vv = min(1.0, v * args.div2_scale) if keyname.endswith("_div2") else v
            keys[keyname].value = max(0.0, min(1.0, vv))
            keys[keyname].keyframe_insert("value", frame=fr["frame"] + 1)
bpy.ops.wm.save_as_mainfile(filepath=args.out)
print(f"saved {args.out} frames {scene.frame_start}-{scene.frame_end} mapped={len(mapping)-len(missing)}/{len(mapping)}")
