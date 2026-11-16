#!/usr/bin/env python3
"""Diagnose the frozen right knee in the 471 bake — RUNS INSIDE BLENDER.
Prints, for thigh/shin L/R: rotation_mode, evaluated rotation at 3 frames
in the W1 window, and the fcurve value range over 1868..2103.
"""
import bpy
import math

act = bpy.data.actions.get("RETARGETED_TOP15_v471_pond")
arm = bpy.data.objects.get("tsuyu rig")
pb = arm.pose.bones
scene = bpy.context.scene


def action_fcurves(act):
    fcs = []
    if hasattr(act, "layers"):
        for layer in act.layers:
            for strip in layer.strips:
                cb = getattr(strip, "channelbag", None)
                if cb is None:
                    continue
                if callable(cb):
                    try:
                        cb = cb()
                    except Exception:
                        continue
                try:
                    fcs.extend(cb.fcurves)
                except Exception:
                    pass
    if not fcs and hasattr(act, "fcurves"):
        try:
            fcs.extend(act.fcurves)
        except Exception:
            pass
    return fcs


ALL_FCS = action_fcurves(act)


def fcurve_range(data_path):
    vals = []
    for fc in ALL_FCS:
        if fc.data_path == data_path:
            vals = [kp.co[1] for kp in fc.keyframe_points
                    if 1868 <= kp.co[0] <= 2103]
    if not vals:
        return None
    return (round(min(vals), 3), round(max(vals), 3), len(vals))


for name in ("thigh.L", "thigh.R", "shin.L", "shin.R"):
    b = pb.get(name)
    print("BONE %s rotation_mode=%s" % (name, b.rotation_mode))
    for f in (1868, 1950, 2103):
        scene.frame_set(f)
        bpy.context.view_layer.update()
        if b.rotation_mode == "QUATERNION":
            print("  f%d quat=%s" % (f, tuple(round(v, 3) for v in b.rotation_quaternion)))
        else:
            print("  f%d euler=%s" % (f, tuple(round(math.degrees(v), 1) for v in b.rotation_euler)))
    for dp in ('pose.bones["%s"].rotation_euler' % name,
               'pose.bones["%s"].rotation_quaternion' % name):
        r = fcurve_range(dp)
        if r:
            print("  fcurve %s range=%s n=%d" % (dp, r[:2], r[2]))
