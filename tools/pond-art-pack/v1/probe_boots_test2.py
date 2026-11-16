#!/usr/bin/env python3
"""Decisive probe #2: is the [Hero] Boots prop KEYFRAMED (so frame_set
clobbers it), and which armature does the driver actually read?
RUNS INSIDE BLENDER ONLY."""
import bpy


def main():
    print("ARMATURES: %s" % (
        [o.name for o in bpy.data.objects if o.type == "ARMATURE"],))
    arm = bpy.data.objects.get("tsuyu rig")
    print("arm tsuyu rig found: %s" % (arm is not None,))
    pb = arm.pose.bones.get("properties")
    print("BEFORE prop: %r" % (pb["[Hero] Boots"],))
    # Is the prop animated? Look for fcurves on the properties bone.
    if arm.animation_data and arm.animation_data.action:
        for fc in arm.animation_data.action.fcurves:
            if "Boots" in fc.data_path or "properties" in fc.data_path:
                print("FCURVE data_path=%r keyframes=%d" % (
                    fc.data_path, len(fc.keyframe_points)))
    else:
        print("arm has no animation_data/action")
    # Also check the ACTION on the object itself / NLA.
    print("arm anim_data: %s" % (arm.animation_data,))
    pb["[Hero] Boots"] = True
    print("AFTER SET prop: %r" % (pb["[Hero] Boots"],))
    boots = bpy.data.objects.get("boots")
    boots.hide_render = False
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    print("EVAL before frame_set hide_render: %s" % (
        boots.evaluated_get(deps).hide_render,))
    bpy.context.scene.frame_set(45)
    print("AFTER frame_set(45) prop: %r" % (pb["[Hero] Boots"],))
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    print("EVAL after frame_set hide_render: %s" % (
        boots.evaluated_get(deps).hide_render,))


main()
