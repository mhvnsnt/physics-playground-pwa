#!/usr/bin/env python3
"""Read-only probe: why didn't the boots (and maybe goggles) show in
Wave-1 shot 08? Prints, for the named objects: every driver on
hide_render (expression + variable targets), the current rig prop
values, and the EVALUATED hide_render after a view-layer update.
RUNS INSIDE BLENDER ONLY."""
import bpy


def main():
    for name in ("boots", "Body_google.dmx", "suit", "Penis", "Bulge"):
        o = bpy.data.objects.get(name)
        if o is None:
            print("PROBE %s: object not found" % name)
            continue
        print("PROBE %s hide_render=%s" % (name, o.hide_render))
        if o.animation_data:
            for d in o.animation_data.drivers:
                print("  driver data_path=%r expression=%r"
                      % (d.data_path, d.driver.expression))
                for v in d.driver.variables:
                    for t in v.targets:
                        print("    var %s -> id=%s data_path=%r" % (
                            v.name,
                            t.id.name if t.id is not None else None,
                            t.data_path))
        else:
            print("  no animation_data (no drivers)")
    for o in bpy.data.objects:
        if o.type == "ARMATURE":
            pb = o.pose.bones.get("properties")
            if pb is not None:
                print("PROPS %s" % ({k: pb[k] for k in pb.keys()},))
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    for name in ("boots", "Body_google.dmx", "suit", "Penis", "Bulge"):
        o = bpy.data.objects.get(name)
        if o is not None:
            ev = o.evaluated_get(deps)
            print("EVAL %s hide_render=%s" % (name, ev.hide_render))


main()
