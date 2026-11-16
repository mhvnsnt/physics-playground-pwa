#!/usr/bin/env python3
"""Decisive probe #3 (Blender 5.2 layered-action API): are the rig
props KEYFRAMED, and what does the driver actually see after a
frame_set? RUNS INSIDE BLENDER ONLY."""
import bpy


def main():
    arm = bpy.data.objects.get("tsuyu rig")
    pb = arm.pose.bones.get("properties")
    print("BEFORE prop: %r" % (pb["[Hero] Boots"],))
    ad = arm.animation_data
    print("arm animation_data: %s action: %s" % (
        ad is not None, ad.action.name if ad and ad.action else None))
    if ad and ad.action:
        try:
            for layer in ad.action.layers:
                for strip in layer.strips:
                    cb = strip.channelbag
                    if callable(cb):
                        cb = cb()
                    if cb is None:
                        continue
                    for fc in cb.fcurves:
                        if "properties" in fc.data_path:
                            print("FCURVE data_path=%r keys=%d" % (
                                fc.data_path, len(fc.keyframe_points)))
        except Exception as e:
            print("FCURVE-LISTING skipped: %r" % (e,))
    # Set prop True, then frame_set like the render does, and read the
    # EVALUATED prop (what the driver sees) + evaluated hide_render.
    pb["[Hero] Boots"] = True
    boots = bpy.data.objects.get("boots")
    boots.hide_render = False
    print("SET prop True, hide_render False")
    bpy.context.scene.frame_set(45)
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    ev_arm = arm.evaluated_get(deps)
    ev_pb = ev_arm.pose.bones.get("properties")
    print("EVAL prop after frame_set(45): %r" % (ev_pb["[Hero] Boots"],))
    print("EVAL boots hide_render after frame_set: %s" % (
        boots.evaluated_get(deps).hide_render,))


main()
