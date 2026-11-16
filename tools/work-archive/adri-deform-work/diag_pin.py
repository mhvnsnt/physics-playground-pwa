"""Diagnose cloth pinning on the work blend + a controlled pin test.
Prints per sim: cloth settings, cache baked?, pin weight min/max/mean,
and a plane test: cloth plane with a pin group (weight 1 on 2 corners,
0 elsewhere), 24 frames — pinned corners must not fall."""
import bpy
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/adri-deform-work/adri_deform_work.blend")
for o in bpy.data.objects:
    if o.name.endswith("_sim"):
        for m in o.modifiers:
            if m.type == "CLOTH":
                s = m.settings
                print("CLOTH", o.name, "vg_mass=", s.vertex_group_mass,
                      "quality=", s.quality, "cache_baked=",
                      m.point_cache.is_baked if hasattr(m, "point_cache") else "?")
                vg = o.vertex_groups.get("pin")
                if vg:
                    ws = []
                    for v in o.data.vertices:
                        try:
                            ws.append(vg.weight(v.index))
                        except Exception:
                            ws.append(0.0)
                    print("  pin weights min", min(ws), "max", max(ws),
                          "mean", round(sum(ws)/len(ws), 3),
                          "n_weight1", sum(1 for w in ws if w >= 0.99),
                          "n_weight0", sum(1 for w in ws if w <= 0.01))
# controlled test: 1x1 plane, 10x10, pin group weight 1 on 2 corners
bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0, 0, 2.0))
pl = bpy.context.view_layer.objects.active
pl.name = "PinTestPlane"
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.subdivide(number_cuts=9)
bpy.ops.object.mode_set(mode="OBJECT")
vg = pl.vertex_groups.new(name="pin")
for v in pl.data.vertices:
    w = 1.0 if (v.co.x < -0.4 and v.co.y < -0.4) or (v.co.x > 0.4 and v.co.y > 0.4) else 0.0
    vg.add([v.index], w, "REPLACE")
mod = pl.modifiers.new("Cloth", "CLOTH")
mod.settings.vertex_group_mass = "pin"
mod.settings.quality = 5
scene = bpy.context.scene
scene.frame_set(1)
bpy.context.view_layer.update()
rest = {v.index: Vector(v.co) for v in pl.data.vertices}
bpy.ops.ptcache.bake_all(bake=True)
scene.frame_set(24)
dg = bpy.context.evaluated_depsgraph_get()
eo = dg.objects.get("PinTestPlane")
m = eo.to_mesh()
for i in (0, 10, 60, 120):
    d = (Vector(m.vertices[i].co) - rest[i]).length
    print("PINTEST vert", i, "rest", [round(v, 3) for v in rest[i]],
          "fr24", [round(v, 3) for v in m.vertices[i].co], "moved", round(d, 4))
eo.to_mesh_clear()
print("DIAG_DONE")
