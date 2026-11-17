"""Inspect the Mae knee bone chain + JCM driver variables in a tools.blend.

Questions:
  (a) parent of leg_stretch.l / c_leg_stretch.l, constraints on leg_stretch.l
  (b) what each knee JCM key's driver reads (bone, transform_type,
      transform_space, expression) — LOCAL_SPACE on a bone whose local
      rotation never changes would mean the keys can never fire.
Usage:
  blender -b --factory-startup -noaudio --python probe_chain.py -- <blend> <out.json>
"""
import json
import sys

import bpy

argv = sys.argv[sys.argv.index("--") + 1:]
BLEND, OUT = argv[0], argv[1]

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.open_mainfile(filepath=BLEND)
mesh = bpy.data.objects.get("MaeOkyra_BaseModel")
arm = bpy.data.objects.get("rig")

out = {"blend": BLEND, "bones": {}, "jcm_drivers": {}}
for name in ("leg_stretch.l", "c_leg_stretch.l", "c_leg_fk.l",
             "c_thigh_stretch.l", "c_leg_twist.l"):
    b = arm.data.bones.get(name)
    pb = arm.pose.bones.get(name)
    if b is None:
        out["bones"][name] = None
        continue
    out["bones"][name] = {
        "parent": b.parent.name if b.parent else None,
        "constraints": [
            {"type": c.type,
             "subtarget": getattr(c, "subtarget", None),
             "target": c.target.name if getattr(c, "target", None) else None}
            for c in (pb.constraints if pb else [])],
    }

for kb in mesh.data.shape_keys.key_blocks:
    if "knee" in kb.name.lower() and kb.name.startswith("mae-okyra"):
        # find the driver fcurve for this key's value
        drv = None
        if mesh.data.shape_keys.animation_data is not None:
            for fc in mesh.data.shape_keys.animation_data.drivers:
                if fc.data_path == 'key_blocks["%s"].value' % kb.name:
                    drv = fc.driver
                    break
        if drv is None:
            out["jcm_drivers"][kb.name] = None
            continue
        out["jcm_drivers"][kb.name] = {
            "expression": drv.expression,
            "variables": [
                {"name": v.name, "type": v.type,
                 "targets": [
                     {"id": t.id.name if t.id else None,
                      "bone_target": getattr(t, "bone_target", None),
                      "transform_type": getattr(t, "transform_type", None),
                      "transform_space": getattr(t, "transform_space", None)}
                     for t in v.targets]}
                for v in drv.variables],
        }

print("CHAIN %s" % json.dumps(out, indent=1))
json.dump(out, open(OUT, "w"), indent=1)
