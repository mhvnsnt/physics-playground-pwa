"""Blender 5.2 layered-Action helpers (shared by the repivot scripts)."""
import bpy

def channelbag(action):
    """Return the channelbag of the first keyframe strip of the first layer."""
    for layer in action.layers:
        for strip in layer.strips:
            if strip.type == "KEYFRAME":
                for cb in strip.channelbags:
                    return cb
    return None

def fcurve_map(action):
    """{(data_path, array_index): FCurve} for the action's keyframe strip."""
    cb = channelbag(action)
    out = {}
    if cb is not None:
        for fc in cb.fcurves:
            out[(fc.data_path, fc.array_index)] = fc
    return out

def get_fc(action, data_path, index):
    return fcurve_map(action).get((data_path, index))

def count_fcurves(action):
    n = 0
    for layer in action.layers:
        for strip in layer.strips:
            if strip.type == "KEYFRAME":
                for cb in strip.channelbags:
                    n += len(cb.fcurves)
    return n

def copy_action(src, new_name):
    """Deep-copy an action (new channelbag with copied fcurves)."""
    dst = src.copy()
    dst.name = new_name
    return dst

def set_action_active(arm, action):
    arm.animation_data.action = action
    arm.animation_data.action_slot = action.slots[0] if action.slots else None
