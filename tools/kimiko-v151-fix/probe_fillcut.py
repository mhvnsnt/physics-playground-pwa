"""Probe: exact fill+cut from fix_height_v2, with evaluated subdivided
vertex counts at each step, to find where the +1 comes from."""
import bpy, bmesh
from mathutils import Vector

MM = 1000.0
body = bpy.data.objects["Kiriko Mesh"]
me = body.data
mw = body.matrix_world
rig = bpy.data.objects["Kiriko"]

def eval_count():
    deps = bpy.context.evaluated_depsgraph_get()
    ev = body.evaluated_get(deps)
    return len(ev.to_mesh().vertices)

print("EVAL COUNT (v3an baseline):", eval_count())
print("BASE VERTS:", len(me.vertices), "FACES:", len(me.polygons))

# rest frame (same as fix script)
saved = rig.animation_data.action if rig.animation_data and rig.animation_data.action else None
if saved:
    rig.animation_data.action = None
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='POSE')
bpy.ops.pose.select_all(action='SELECT')
bpy.ops.pose.transforms_clear()
bpy.ops.object.mode_set(mode='OBJECT')
bpy.context.scene.frame_set(1)
bpy.context.view_layer.update()
def bone_head(n):
    return rig.matrix_world @ rig.pose.bones[n].head
P = bone_head("pelvis")
neck = bone_head("neckLower")
U = (neck - P).normalized()
DELTA = -U * 0.043
print("U:", tuple(round(v, 4) for v in U), "DELTA:", tuple(round(v, 5) for v in DELTA))

anus_idx = me.materials.find("AP_Anus-1")
anus_faces = [p for p in me.polygons if p.material_index == anus_idx]
C_local = Vector((sum(p.center.x for p in anus_faces) / len(anus_faces),
                  sum(p.center.y for p in anus_faces) / len(anus_faces),
                  sum(p.center.z for p in anus_faces) / len(anus_faces)))
DELTA_LOCAL = mw.inverted().to_3x3() @ DELTA
C_NEW_local = C_local + DELTA_LOCAL
print("C_local:", tuple(round(v, 4) for v in C_local))
print("C_NEW_local:", tuple(round(v, 4) for v in C_NEW_local))

bm = bmesh.new()
bm.from_mesh(me)
bm.faces.ensure_lookup_table()
bm.edges.ensure_lookup_table()
bm.verts.ensure_lookup_table()
bedges = [e for e in bm.edges if len(e.link_faces) == 1]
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
def loop_centre(loop):
    vs = {v for e in loop for v in e.verts}
    c = Vector((0, 0, 0))
    for v in vs:
        c += v.co
    return c / len(vs)
anus_loop = None
for l in loops:
    if (loop_centre(l) - C_local).length < 0.015:
        anus_loop = l
print("ANUS LOOP edges:", len(anus_loop))
filled = bmesh.ops.holes_fill(bm, edges=anus_loop)
for f in filled["faces"]:
    f.material_index = anus_idx
print("FILL: faces added:", len(filled["faces"]), "bm verts:", len(bm.verts), "bm faces:", len(bm.faces))
# how many faces are within 5mm of C_NEW_local?
near = [f for f in bm.faces if (f.calc_center_median() - C_NEW_local).length < 0.005]
print("FACES within 5mm of C_NEW_local:", len(near),
      "materials:", {me.materials[f.material_index].name: sum(1 for g in near if g.material_index == f.material_index) for f in near})
# also check 8mm and 12mm radii
for r in (0.008, 0.012, 0.020):
    n2 = [f for f in bm.faces if (f.calc_center_median() - C_NEW_local).length < r]
    print(f"  faces within {r*1000:.0f}mm:", len(n2))
# nearest face to C_NEW_local
allf = sorted(bm.faces, key=lambda f: (f.calc_center_median() - C_NEW_local).length)[:5]
for f in allf:
    print("  nearest face centre:", tuple(round(v, 4) for v in f.calc_center_median()),
          "dist mm:", round((f.calc_center_median() - C_NEW_local).length * 1000, 2),
          "mat:", me.materials[f.material_index].name)
cut_faces = near
for f in cut_faces:
    bmesh.ops.delete(bm, geom=[f], context='FACES')
print("CUT: removed", len(cut_faces), "faces; bm verts:", len(bm.verts), "bm faces:", len(bm.faces))
bm.to_mesh(me)
bm.free()
me.update()
print("AFTER EDIT base verts:", len(me.vertices), "faces:", len(me.polygons))
print("EVAL COUNT (after fill+cut):", eval_count())
