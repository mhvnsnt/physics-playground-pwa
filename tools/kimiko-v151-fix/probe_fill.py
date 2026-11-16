"""Probe: does holes_fill add a vertex? Load v3an, count body verts, apply
the exact fill + cut from fix_height_v2, recount after each step."""
import bpy, bmesh
from mathutils import Vector

me = bpy.data.objects["Kiriko Mesh"].data
print("VERTS BEFORE:", len(me.vertices), "FACES:", len(me.polygons))
anus_idx = me.materials.find("AP_Anus-1")
bm = bmesh.new()
bm.from_mesh(me)
bm.faces.ensure_lookup_table()
bm.edges.ensure_lookup_table()
bm.verts.ensure_lookup_table()
print("BM VERTS:", len(bm.verts), "BM FACES:", len(bm.faces))
anus_faces = [p for p in me.polygons if p.material_index == anus_idx]
C_local = Vector((sum(p.center.x for p in anus_faces) / len(anus_faces),
                  sum(p.center.y for p in anus_faces) / len(anus_faces),
                  sum(p.center.z for p in anus_faces) / len(anus_faces)))
print("C_local:", tuple(round(v, 4) for v in C_local), "anus faces:", len(anus_faces))

bedges = [e for e in bm.edges if len(e.link_faces) == 1]
print("BOUNDARY EDGES:", len(bedges))
emap = {}
for e in bedges:
    for v in e.verts:
        emap.setdefault(v.index, []).append(e)
seen = set()
loops = []
for e in bedges:
    if e.index in seen:
        continue
    loop = [e]
    seen.add(e.index)
    for v in e.verts:
        cur_v = v
        while True:
            nxt = [x for x in emap.get(cur_v.index, []) if x.index not in seen]
            if not nxt:
                break
            ne = nxt[0]
            seen.add(ne.index)
            loop.append(ne)
            cur_v = ne.other_vert(cur_v)
    loops.append(loop)
print("LOOPS:", [(len(l), len({v.index for e in l for v in e.verts})) for l in loops])

def loop_centre(loop):
    vs = {v for e in loop for v in e.verts}
    c = Vector((0, 0, 0))
    for v in vs:
        c += v.co
    return c / len(vs)

anus_loop = None
for l in loops:
    print("loop centre:", tuple(round(v, 4) for v in loop_centre(l)),
          "dist to C:", round((loop_centre(l) - C_local).length * 1000, 2), "mm")
    if (loop_centre(l) - C_local).length < 0.015:
        anus_loop = l
print("ANUS LOOP edges:", len(anus_loop) if anus_loop else None)

# fill with holes_fill, count verts before/after
n_before = len(bm.verts)
filled = bmesh.ops.holes_fill(bm, edges=anus_loop)
print("HOLES_FILL: faces added:", len(filled["faces"]), "verts before:", n_before, "after:", len(bm.verts))
# try the alternative: triangle_fill on a fresh bmesh
bm2 = bmesh.new()
bm2.from_mesh(me)
bm2.faces.ensure_lookup_table()
bm2.edges.ensure_lookup_table()
bm2.verts.ensure_lookup_table()
bedges2 = [e for e in bm2.edges if len(e.link_faces) == 1]
emap2 = {}
for e in bedges2:
    for v in e.verts:
        emap2.setdefault(v.index, []).append(e)
seen2 = set()
loops2 = []
for e in bedges2:
    if e.index in seen2:
        continue
    loop = [e]
    seen2.add(e.index)
    for v in e.verts:
        cur_v = v
        while True:
            nxt = [x for x in emap2.get(cur_v.index, []) if x.index not in seen2]
            if not nxt:
                break
            ne = nxt[0]
            seen2.add(ne.index)
            loop.append(ne)
            cur_v = ne.other_vert(cur_v)
    loops2.append(loop)
al2 = None
for l in loops2:
    if (loop_centre(l) - C_local).length < 0.015:
        al2 = l
n_before2 = len(bm2.verts)
filled2 = bmesh.ops.triangle_fill(bm2, use_beauty=True, use_dissolve=False, edges=al2)
print("TRIANGLE_FILL: faces added:", len(filled2["faces"]), "verts before:", n_before2, "after:", len(bm2.verts))
