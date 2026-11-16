#!/usr/bin/env python3
"""Decisive probe #5: keyframe the prop at the render frame (in-memory
only, blend is never saved), then read the EVALUATED prop + hide_render.
If EVAL prop is True and boots hide is False, this is the fix for the
Wave-1 boots shot (and the same pattern for Wave-2 anatomy props).
RUNS INSIDE BLENDER ONLY."""
import bpy


def main():
    arm = bpy.data.objects.get("tsuyu rig")
    pb = arm.pose.bones.get("properties")
    boots = bpy.data.objects.get("boots")
    bpy.context.scene.frame_set(45)
    pb["[Hero] Boots"] = True
    pb.keyframe_insert(data_path='["[Hero] Boots"]', frame=45)
    boots.hide_render = False
    print("KEYED Boots=True at frame 45")
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    ev_pb = arm.evaluated_get(deps).pose.bones.get("properties")
    print("EVAL prop: %r" % (ev_pb["[Hero] Boots"],))
    print("EVAL boots hide_render: %s" % (
        boots.evaluated_get(deps).hide_render,))


main()
