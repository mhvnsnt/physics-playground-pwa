#!/usr/bin/env python3
"""Prop timeline probe: what are the rig props' EVALUATED values at
frames 1/45/92 (no modifications)? This shows what the bake keyframed
them to — the values any render recipe must fight if it wants different
ones. RUNS INSIDE BLENDER ONLY."""
import bpy


def main():
    arm = bpy.data.objects.get("tsuyu rig")
    boots = bpy.data.objects.get("boots")
    penis = bpy.data.objects.get("Penis")
    bulge = bpy.data.objects.get("Bulge")
    for frame in (1, 45, 92):
        bpy.context.scene.frame_set(frame)
        bpy.context.view_layer.update()
        deps = bpy.context.evaluated_depsgraph_get()
        ev_pb = arm.evaluated_get(deps).pose.bones.get("properties")
        print("FRAME %d props: %s" % (
            frame, {k: ev_pb[k] for k in ev_pb.keys()}))
        print("  EVAL boots hide=%s penis hide=%s bulge hide=%s" % (
            boots.evaluated_get(deps).hide_render,
            penis.evaluated_get(deps).hide_render,
            bulge.evaluated_get(deps).hide_render))


main()
