#!/usr/bin/env python3
"""Decisive probe #4: set the prop AFTER frame_set (the order the
fixed render will use), then read the EVALUATED prop + hide_render.
If EVAL prop is True, the fix works. If False, the keyframed value
wins on every depsgraph update and the fcurves must be muted/keyed
instead. RUNS INSIDE BLENDER ONLY."""
import bpy


def main():
    arm = bpy.data.objects.get("tsuyu rig")
    pb = arm.pose.bones.get("properties")
    boots = bpy.data.objects.get("boots")
    bpy.context.scene.frame_set(45)
    pb["[Hero] Boots"] = True
    boots.hide_render = False
    print("SET-AFTER-FRAME prop base: %r" % (pb["[Hero] Boots"],))
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    ev_pb = arm.evaluated_get(deps).pose.bones.get("properties")
    print("EVAL prop: %r" % (ev_pb["[Hero] Boots"],))
    print("EVAL boots hide_render: %s" % (
        boots.evaluated_get(deps).hide_render,))


main()
