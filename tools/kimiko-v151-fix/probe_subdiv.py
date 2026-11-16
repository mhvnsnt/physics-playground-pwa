"""Probe: subdivide + shape keys + SurfaceDeform re-bind safety.
Load v3an, subdivide the 2 coarse faces near the px550 rest target,
check: vertex count, shape-key integrity (all keys still have the right
number of verts and evaluate), SurfaceDeform re-bind works, no errors.
This validates the subdivision step before fix_height_v2 runs it.
"""
import bpy, bmesh
from mathutils import Vector

body = bpy.data.objects["Kiriko Mesh"]
me = body.data
print("VERTS BEFORE:", len(me.vertices), "FACES:", len(me.polygons))
print("SHAPE KEYS:", len(me.shape_keys.key_blocks) if me.shape_keys else 0)
# count verts in the first few shape keys
if me.shape_keys:
    for kb in me.shape_keys.key_blocks[:3]:
        print("  key", kb.name, "verts:", len(kb.data))

C_NEW = Vector((-0.0006, 0.1214, 0.9258))
bm = bmesh.new()
bm.from_mesh(me)
bm.faces.ensure_lookup_table()
bm.edges.ensure_lookup_table()
bm.verts.ensure_lookup_table()
near = [f for f in bm.faces if (f.calc_center_median() - C_NEW).length < 0.012]
print("FACES within 12mm of new centre:", len(near))
edges = set()
for f in near:
    for e in f.edges:
        edges.add(e)
print("EDGES to subdivide:", len(edges))
res = bmesh.ops.subdivide_edges(bm, edges=list(edges), cuts=9, use_grid_fill=True)
print("SUBDIVIDE done. new verts:", len(bm.verts), "new faces:", len(bm.faces))
print("  geom_inner verts:", len([g for g in res.get("geom_inner", []) if isinstance(g, bmesh.types.BMVert)]))
bm.to_mesh(me)
bm.free()
me.update()
print("VERTS AFTER:", len(me.vertices), "FACES:", len(me.polygons))
if me.shape_keys:
    bad = []
    for kb in me.shape_keys.key_blocks:
        if len(kb.data) != len(me.vertices):
            bad.append(kb.name)
    print("SHAPE KEYS with wrong vert count:", len(bad), bad[:5])
    print("SHAPE KEYS total:", len(me.shape_keys.key_blocks))
# try evaluating (frame 1) and re-binding one SurfaceDeform
scene = bpy.context.scene
scene.frame_set(1)
bpy.context.view_layer.update()
deps = bpy.context.evaluated_depsgraph_get()
ev = body.evaluated_get(deps)
print("EVAL verts:", len(ev.to_mesh().vertices))
# re-bind the pelvis_rear SurfaceDeform (the one covering the anus region)
bpy.context.view_layer.objects.active = body
for m in body.modifiers:
    if m.type == 'SURFACE_DEFORM':
        print("SD", m.name, "bound before:", m.is_bound, "target:", m.target.name if m.target else None)
        break
m = [x for x in body.modifiers if x.type == 'SURFACE_DEFORM' and x.name == 'SurfaceDeform_pelvis_rear'][0]
body.modifiers.active = m
try:
    bpy.ops.object.surfacedeform_unbind(modifier=m.name)
    print("UNBIND ok, bound now:", m.is_bound)
    bpy.ops.object.surfacedeform_bind(modifier=m.name)
    print("RE-BIND ok, bound now:", m.is_bound)
except Exception as e:
    print("RE-BIND FAILED:", e)
scene.frame_set(1)
bpy.context.view_layer.update()
ev2 = body.evaluated_get(bpy.context.evaluated_depsgraph_get())
print("EVAL verts after re-bind:", len(ev2.to_mesh().vertices))
