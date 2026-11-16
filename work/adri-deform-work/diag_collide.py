"""Collision test: cloth plane (pinned corners) + a sphere with Collision
dropping onto it; plus prop mesh stats from the work blend."""
import bpy
from mathutils import Vector
# --- prop stats from work blend
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/adri-deform-work/adri_deform_work.blend")
prop = bpy.data.objects.get("Prop_DoubleEnder")
print("PROP modifiers:", [(m.type, m.name) for m in prop.modifiers])
print("PROP verts", len(prop.data.vertices), "polys", len(prop.data.polygons),
      "is_manifold_check:")
import bmesh
bm = bmesh.new(); bm.from_mesh(prop.data)
nonman = sum(1 for e in bm.edges if not e.is_manifold)
print("  non-manifold edges:", nonman, "of", len(bm.edges))
bm.free()
# rear sim free verts vs shaft at frame 168
scene = bpy.context.scene
scene.frame_set(168)
rear = bpy.data.objects.get("Adri Mesh.rear_sim")
vg = rear.vertex_groups.get("pin")
near = 0
for v in rear.data.vertices:
    try:
        w = vg.weight(v.index)
    except Exception:
        w = 0.0
    if w > 0.01:
        continue
    co = rear.matrix_world @ v.co
    # distance from shaft axis (x=-0.019, z=0.91, y 0.158..0.498)
    import math
    dx = co.x - (-0.019); dz = co.z - 0.91
    if abs(dx) < 0.05 and abs(dz) < 0.05 and 0.10 < co.y < 0.30:
        near += 1
        print("  FREE vert near shaft:", v.index, [round(c, 3) for c in co])
print("FREE verts near shaft at f168:", near)
# --- controlled collision test in a fresh scene
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0, 0, 0))
pl = bpy.context.view_layer.objects.active
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.subdivide(number_cuts=9)
bpy.ops.object.mode_set(mode="OBJECT")
vg = pl.vertex_groups.new(name="pin")
for v in pl.data.vertices:
    w = 1.0 if abs(v.co.x) > 0.4 and abs(v.co.y) > 0.4 else 0.0
    vg.add([v.index], w, "REPLACE")
mod = pl.modifiers.new("Cloth", "CLOTH")
mod.settings.vertex_group_mass = "pin"
mod.settings.quality = 5
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.2, location=(0, 0, 0.5))
sp = bpy.context.view_layer.objects.active
sp.name = "Ball"
col = sp.modifiers.new("Collision", "COLLISION")
col.settings.thickness_outer = 0.02
sp.location = (0, 0, 0.5)
sp.keyframe_insert(data_path="location", frame=1)
sp.location = (0, 0, -0.05)
sp.keyframe_insert(data_path="location", frame=24)
scene = bpy.context.scene
scene.frame_start = 1; scene.frame_end = 24
bpy.ops.ptcache.bake_all(bake=True)
scene.frame_set(24)
dg = bpy.context.evaluated_depsgraph_get()
eo = dg.objects.get(pl.name)
m = eo.to_mesh()
centre = [Vector(v.co) for v in m.vertices]
print("COLLTEST centre vert z at f24:", round(min(c.z for c in centre), 4),
      "max disp down:", round(min(c.z for c in centre), 4))
eo.to_mesh_clear()
print("COLL_DIAG_DONE")
