#!/usr/bin/env python3
"""Kiriko Genesis-vs-Rigify probe (models-do-top15, clip 151). RUNS INSIDE
BLENDER ONLY, NO RENDER. Prints, for Kiriko Mesh: which armature(s) skin
it (ARMATURE modifiers), vertex-group name samples, shape keys; for each
armature: bone count, body-map presence, IK constraints, face-bone presence.
Usage:
  blender --background kiriko_work.blend --python probe_kiriko.py
"""
import json

import bpy

GENESIS_MAP = {
    "hips": "hip", "spine": "abdomenLower", "chest": "chestUpper",
    "neck": "neckLower", "head": "head",
    "shoulder_L": "lCollar", "shoulder_R": "rCollar",
    "upperArm_L": "lShldrBend", "upperArm_R": "rShldrBend",
    "lowerArm_L": "lForearmBend", "lowerArm_R": "rForearmBend",
    "upperLeg_L": "lThighBend", "upperLeg_R": "rThighBend",
    "lowerLeg_L": "lShin", "lowerLeg_R": "rShin",
    "foot_L": "lFoot", "foot_R": "rFoot"}
FACE_GENESIS = ["lowerJaw", "lEyelidUpper", "rEyelidUpper", "lLipCorner",
                "rLipCorner", "LipUpperMiddle", "LipLowerMiddle",
                "lBrowInner", "rBrowInner", "lEye", "rEye",
                "lLipUpperInner", "lLipLowerInner", "lCheekUpper"]
FACE_RIGIFY = ["eyelidUpper.L", "eyelidUpper.R", "lipCorner.L",
               "lipCorner.R", "lipUpperMiddle", "lipLowerMiddle",
               "browInner.L", "browInner.R", "eye.L", "eye.R",
               "lowerJaw", "cheekUpper.L"]

out = {"armatures": {}, "meshes": {}}
for o in bpy.data.objects:
    if o.type == "ARMATURE":
        pb = o.pose.bones
        ik = [(b.name, c.name) for b in pb for c in b.constraints
              if c.type == "IK"]
        out["armatures"][o.name] = {
            "bones": len(o.data.bones),
            "genesis_body_map": {k: (v in pb) for k, v in GENESIS_MAP.items()},
            "genesis_face": {b: (b in pb) for b in FACE_GENESIS},
            "rigify_face": {b: (b in pb) for b in FACE_RIGIFY},
            "ik_constraints": ik}
    if o.type == "MESH" and o.name in (
            "Kiriko Mesh", "Kiriko Hair Mesh", "Kiriko Eyebrowns Mesh",
            "Genesis 8 Female Eyelashes Mesh", "PS Panty Mesh", "Mask"):
        mods = [(m.type, m.name,
                 getattr(m, "object", None).name
                 if getattr(m, "object", None) else None)
                for m in o.modifiers]
        vgs = sorted(g.name for g in o.vertex_groups)
        sk = [kb.name for kb in o.data.shape_keys.key_blocks] \
            if o.data.shape_keys else []
        out["meshes"][o.name] = {
            "verts": len(o.data.vertices),
            "modifiers": mods,
            "vertex_groups": len(vgs),
            "vg_sample_genesis": [g for g in vgs
                                  if g in set(GENESIS_MAP.values())],
            "vg_sample_rigify_face": [g for g in vgs if g in FACE_RIGIFY],
            "shape_keys": sk,
            "hide_render": o.hide_render}
print("KIRIKO_PROBE " + json.dumps(out))
