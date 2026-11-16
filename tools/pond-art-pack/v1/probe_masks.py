#!/usr/bin/env python3
"""Read-only probe: which Mask modifier on the tsuyu body hides the feet?
RUNS INSIDE BLENDER ONLY. Prints each MASK modifier's name, vertex group,
and how many body verts that group holds. The foot group (~2,280 verts) is
the Bootshide one; the suit group is ~10,613 verts."""
import bpy


def main():
    body = bpy.data.objects.get("tsuyu")
    if body is None:
        print("PROBE no tsuyu mesh")
        return
    for m in body.modifiers:
        if m.type == "MASK":
            vg_name = m.vertex_group
            n = -1
            if vg_name and vg_name in body.vertex_groups:
                idx = body.vertex_groups[vg_name].index
                n = 0
                for v in body.data.vertices:
                    for g in v.groups:
                        if g.group == idx and g.weight > 0:
                            n += 1
                            break
            print("MASK name=%r vertex_group=%r verts=%d show_render=%s"
                  % (m.name, vg_name, n, m.show_render))
        elif m.name == "exposed vagina":
            print("ANATOMY_MOD name=%r type=%s show_render=%s"
                  % (m.name, m.type, m.show_render))
    for name in ("Penis", "Bulge"):
        o = bpy.data.objects.get(name)
        if o is not None:
            print("MESH %s hide_render=%s" % (name, o.hide_render))


main()
