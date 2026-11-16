#!/usr/bin/env python3
"""Decisive probe #6: list the fcurves on the rig-props bone properly
(Blender 5.2 slot API) + test keyframe_insert's return value.
RUNS INSIDE BLENDER ONLY."""
import bpy


def main():
    arm = bpy.data.objects.get("tsuyu rig")
    ad = arm.animation_data
    action = ad.action
    print("action: %s slots: %d" % (action.name, len(action.slots)))
    for layer in action.layers:
        for strip in layer.strips:
            print("strip type=%s" % (strip.type,))
            for slot in action.slots:
                try:
                    cb = strip.channelbag(slot)
                except Exception as e:
                    print("  channelbag err: %r" % (e,))
                    continue
                if cb is None:
                    print("  channelbag None for slot")
                    continue
                for fc in cb.fcurves:
                    if "properties" in fc.data_path:
                        vals = [(round(kp.co.x, 1), round(kp.co.y, 2))
                                for kp in fc.keyframe_points]
                        print("FCURVE %r keys=%s" % (fc.data_path, vals))
    # keyframe_insert return value + fcurve count before/after
    pb = arm.pose.bones.get("properties")
    bpy.context.scene.frame_set(45)
    pb["[Hero] Boots"] = True
    ok = pb.keyframe_insert(data_path='["[Hero] Boots"]', frame=45)
    print("keyframe_insert returned: %r" % (ok,))
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    ev_pb = arm.evaluated_get(deps).pose.bones.get("properties")
    print("EVAL prop after keyframe_insert: %r" % (ev_pb["[Hero] Boots"],))


main()
