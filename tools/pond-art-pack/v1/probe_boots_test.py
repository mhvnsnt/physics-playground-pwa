#!/usr/bin/env python3
"""Focused test: set [Hero] Boots True + boots.hide_render False, then
print what the depsgraph actually evaluates. Also prints the boots
object's collections (a collection-level hide_render would beat the
object flag) and its mesh stats. RUNS INSIDE BLENDER ONLY."""
import bpy


def main():
    arm = None
    for o in bpy.data.objects:
        if o.type == "ARMATURE":
            arm = o
            break
    pb = arm.pose.bones.get("properties")
    print("BEFORE Boots prop: %r" % (pb["[Hero] Boots"],))
    pb["[Hero] Boots"] = True
    print("AFTER Boots prop: %r" % (pb["[Hero] Boots"],))
    boots = bpy.data.objects.get("boots")
    boots.hide_render = False
    print("boots hide_render raw: %s" % boots.hide_render)
    print("boots collections: %s" % (
        [(c.name, c.hide_render) for c in boots.users_collection],))
    print("boots mesh verts: %d faces: %d" % (
        len(boots.data.vertices), len(boots.data.polygons)))
    print("boots dimensions: %s" % (
        tuple(round(x, 2) for x in boots.dimensions),))
    print("boots materials: %s" % (
        [m.name if m else None for m in boots.data.materials],))
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    ev = boots.evaluated_get(deps)
    print("boots EVAL hide_render: %s" % ev.hide_render)
    print("boots EVAL mesh verts: %d" % len(ev.data.vertices))


main()
