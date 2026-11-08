"""Probe the v3an blend: list every ANUS object, its parenting, shape keys,
materials, modifiers, and location fcurves (Blender 5.x layered actions)."""
import bpy, json

def fcs(action):
    if action is None:
        return []
    try:
        return [(fc.data_path, len(fc.keyframe_points)) for fc in action.fcurves]
    except Exception:
        pass
    out = []
    try:
        for layer in action.layers:
            for strip in layer.strips:
                cb = getattr(strip, "channelbag", None)
                if cb:
                    for fc in cb.fcurves:
                        out.append((fc.data_path, len(fc.keyframe_points)))
    except Exception as e:
        out.append(("ERR:" + str(e), 0))
    return out

out = {}
for o in bpy.data.objects:
    if "ANUS" in o.name:
        d = {"type": o.type, "parent": o.parent.name if o.parent else None,
             "parent_type": o.parent_type, "parent_bone": o.parent_bone,
             "loc": [round(v, 4) for v in o.location],
             "hide_render": o.hide_render}
        if o.type == "MESH":
            d["verts"] = len(o.data.vertices)
            d["shape_keys"] = [k.name for k in o.data.shape_keys.key_blocks] if o.data.shape_keys else []
            d["materials"] = [m.name if m else None for m in o.data.materials]
            d["modifiers"] = [(m.name, m.type) for m in o.modifiers]
        if o.type == "LATTICE":
            d["points"] = len(o.data.points)
        if o.animation_data and o.animation_data.action:
            d["action"] = o.animation_data.action.name
            d["fcurves"] = fcs(o.animation_data.action)
        out[o.name] = d
print(json.dumps(out, indent=1))
rig = bpy.data.objects["Kiriko"]
print("--- rig action:", rig.animation_data.action.name if rig.animation_data and rig.animation_data.action else None)
if rig.animation_data and rig.animation_data.action:
    print("--- rig fcurves:", fcs(rig.animation_data.action))
sk = bpy.data.objects["Kiriko Mesh"].data.shape_keys
print("--- body shape-key action:", sk.animation_data.action.name if sk.animation_data and sk.animation_data.action else None)
# lattice modifiers on the body (the post-cloth openers)
body = bpy.data.objects["Kiriko Mesh"]
print("--- body modifiers:", [(m.name, m.type, getattr(m, "object", None).name if getattr(m, "object", None) else None) for m in body.modifiers])
