#!/usr/bin/env python3
"""Face-timeline applier v2 (Blender, run inside Blender) — Adri 143 fix.

v1 bug it fixes (measured, see DIAGNOSIS-V2.md): v1 keyed every `_div2`
shape key at min(1.0, 2x value). A _div2 key at 1.0 is only HALF the
Daz morph, so v1 could never open the jaw more than halfway — the
render showed the jaw moving but the mouth staying shut, lips moving
on their own, teeth sliding behind closed lips, and blinks that never
closed the eye (blink keys likewise capped at half). v2 keys _div2
keys at 2x value with a 2.0 cap (default), i.e. the full documented
compensation. Non-div2 keys stay capped at 1.0.

Usage (Blender 5.x):
  blender -b adri_face.blend --python apply_face_timeline_v2.py -- \
    --timeline face_timeline_v2.json --mapping adri_mapping.json \
    --out adri_face_v2.blend --object "Adri Mesh" \
    --div2-scale 2.0 --div2-cap 2.0 --report bake_v2.json
Notes:
- The input blend is the v1-baked working copy (adri_face.blend). Its
  shape-key keyframes are OVERWRITTEN at the same 457 frames by
  keyframe_insert, so no stale keys survive; the drivers were already
  removed in v1 (this script still removes any it finds, working-copy
  only — the original bare blend is never touched).
- The output is a NEW file; the input blend is left untouched.
- Blink conditioning lives in the timeline file itself
  (build_timeline_v2.py), not here.
"""
import argparse, json, sys
import bpy

argv = sys.argv[sys.argv.index("--") + 1:]
ap = argparse.ArgumentParser()
ap.add_argument("--timeline", required=True)
ap.add_argument("--mapping", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--object", required=True)
ap.add_argument("--div2-scale", type=float, default=2.0)
ap.add_argument("--div2-cap", type=float, default=2.0)
ap.add_argument("--report", default="")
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
keyed_max = {}
for fr in frames:
    scene.frame_set(fr["frame"] + 1)
    for ch, keynames in mapping.items():
        if isinstance(keynames, str):
            keynames = [keynames]
        v = fr["blendshapes"].get(ch, 0.0)
        for keyname in keynames:
            if keyname not in keys:
                continue
            if keyname.endswith("_div2"):
                vv = min(args.div2_cap, v * args.div2_scale)
            else:
                vv = min(1.0, v)
            keys[keyname].value = max(0.0, vv)
            keys[keyname].keyframe_insert("value", frame=fr["frame"] + 1)
            keyed_max[keyname] = max(keyed_max.get(keyname, 0.0), vv)
bpy.ops.wm.save_as_mainfile(filepath=args.out)
print(f"saved {args.out} frames {scene.frame_start}-{scene.frame_end} "
      f"mapped={len(mapping) - len(missing)}/{len(mapping)} "
      f"div2_scale={args.div2_scale} div2_cap={args.div2_cap}")
if args.report:
    rep = {"out": args.out, "timeline": args.timeline,
           "div2_scale": args.div2_scale, "div2_cap": args.div2_cap,
           "frames": [frames[0]["frame"] + 1, frames[-1]["frame"] + 1],
           "missing_keys": missing,
           "keyed_max": {k: round(v, 3) for k, v in sorted(keyed_max.items())},
           "keys_at_cap": sorted(k for k, v in keyed_max.items()
                                 if v >= args.div2_cap - 1e-9)}
    json.dump(rep, open(args.report, "w"), indent=2)
    print("REPORT", args.report, "keys_at_cap:", len(rep["keys_at_cap"]))
