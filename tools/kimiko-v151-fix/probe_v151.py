#!/usr/bin/env python3
"""Probe for the v151 fix. RUNS INSIDE BLENDER ONLY.
Opens ONE .blend (arg --blend), dumps to stdout as JSON:
- action RETARGETED_TOP15_v151_kiriko: per-bone rotation_euler fcurve
  ranges (min/max/mean) + any jump > 3.0 rad between consecutive keys
- armature bone names matching breast/butt/glute/cheek/belly/abdom/mons/
  pelvis/hip/spine/chest
- mesh objects: name, vertex count, materials
- constraint mute states on the key body bones
- shape keys on the body mesh (count + names matching anus/genital)
Usage:
  blender --background <blend> --python probe_v151.py -- --out /tmp/probe.json
"""
import argparse, json, math, sys

import bpy


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:]
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True)
    return p.parse_args(argv)


def main():
    a = parse_args()
    out = {"blend": bpy.data.filepath, "objects": [], "armatures": [],
           "actions": {}, "anatomy_notes": []}
    for o in bpy.data.objects:
        if o.type == "MESH":
            mats = [m.name if m else None for m in o.data.materials]
            sk = []
            if o.data.shape_keys:
                sk = [kb.name for kb in o.data.shape_keys.key_blocks]
            out["objects"].append({
                "name": o.name, "verts": len(o.data.vertices),
                "materials": mats, "shape_keys": len(sk),
                "shape_key_names_sample": sk[:40],
                "has_anus_key": any("anus" in k.lower() or "anal" in k.lower()
                                    for k in sk)})
        if o.type == "ARMATURE":
            pb = o.pose.bones
            pat = ("breast", "butt", "glute", "cheek", "belly", "abdom",
                   "mons", "pelvis", "hip", "spine", "chest", "pubic")
            bones = [b.name for b in pb
                     if any(s in b.name.lower() for s in pat)]
            mutes = {}
            for b in pb:
                for c in b.constraints:
                    if c.type in ("COPY_TRANSFORMS", "COPY_LOCATION",
                                  "COPY_ROTATION", "STRETCH_TO", "IK"):
                        mutes.setdefault(b.name, []).append(
                            (c.name, c.type, bool(c.mute)))
            out["armatures"].append({"name": o.name, "bones_n": len(pb),
                                     "key_bones": bones,
                                     "constraint_mutes_sample":
                                         {k: v for k, v in list(mutes.items())[:12]}})
    # Action probe: EVALUATE the action per frame and read the pose bones.
    # (Blender 5.2 layered actions have no .fcurves; evaluation also
    # measures what the render actually shows, same meter as the Adri
    # 361-375 diagnosis: bones rotating >1 deg from frame 0.)
    for act in bpy.data.actions:
        if "RETARGETED_TOP15_v151" not in act.name:
            continue
        arm = None
        for o in bpy.data.objects:
            if o.type == "ARMATURE" and o.animation_data and \
                    o.animation_data.action is act:
                arm = o
                break
        if arm is None:
            arm = next((o for o in bpy.data.objects
                        if o.type == "ARMATURE"), None)
        if arm is None:
            continue
        lo, hi = int(act.frame_range[0]), int(act.frame_range[1])
        scene = bpy.context.scene
        per_bone = {}
        prev = {}
        n_moving = 0
        for f in range(lo, hi + 1):
            scene.frame_set(f)
            for pb in arm.pose.bones:
                e = pb.rotation_euler
                vals = (e.x, e.y, e.z)
                d = per_bone.setdefault(pb.name, {"min": [9e9] * 3,
                                                  "max": [-9e9] * 3,
                                                  "jumps": [],
                                                  "first": vals})
                for i in range(3):
                    d["min"][i] = min(d["min"][i], vals[i])
                    d["max"][i] = max(d["max"][i], vals[i])
                if pb.name in prev:
                    for i in range(3):
                        dv = abs(vals[i] - prev[pb.name][i])
                        if dv > 3.0:
                            d["jumps"].append((f, i, round(prev[pb.name][i], 3),
                                              round(vals[i], 3)))
                prev[pb.name] = vals
        for b, d in per_bone.items():
            d["min"] = [round(x, 3) for x in d["min"]]
            d["max"] = [round(x, 3) for x in d["max"]]
            d["range_deg"] = [round(math.degrees(d["max"][i] - d["min"][i]), 1)
                              for i in range(3)]
            d["jumps"] = d["jumps"][:6]
            if max(d["range_deg"]) > 1.0:
                n_moving += 1
            del d["first"]
        out["actions"][act.name] = {"frame_range": [lo, hi],
                                    "bones_n": len(per_bone),
                                    "bones_moving_gt_1deg": n_moving,
                                    "per_bone": per_bone}
    # anatomy: any mesh whose name suggests genitalia/anus
    for o in out["objects"]:
        n = o["name"].lower()
        if any(s in n for s in ("anus", "anal", "genital", "vagina", "pussy",
                                "labia", "crotch", "pubic", "mons")):
            out["anatomy_notes"].append(o["name"])
    json.dump(out, open(a.out, "w"), indent=1)
    print("PROBE_DONE " + a.out)


main()
