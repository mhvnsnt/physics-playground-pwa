"""No-render sim check: loads work blend, prints per sim mesh the bbox and
mean/max displacement of evaluated verts vs the STORED rest mesh (sim.data),
plus prop location, at frames 1/48/84/168/204. Usage:
blender -b --python eval_sim.py -- <work.blend>"""
import bpy, sys
from mathutils import Vector
blend = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.open_mainfile(filepath=blend)
scene = bpy.context.scene
sims = [o for o in bpy.data.objects if o.name.endswith("_sim")]
prop = bpy.data.objects.get("Prop_DoubleEnder")
for sim in sims:
    rest = [Vector(v.co) for v in sim.data.vertices]
    print("SIM", sim.name, "n", len(rest))
    for fr in (1, 48, 84, 168, 204):
        scene.frame_set(fr)
        dg = bpy.context.evaluated_depsgraph_get()
        eo = dg.objects.get(sim.name)
        m = eo.to_mesh()
        cur = [Vector(v.co) for v in m.vertices]
        ds = [(cur[i] - rest[i]).length for i in range(min(len(rest), len(cur)))]
        xs = [c.x for c in cur]; ys = [c.y for c in cur]; zs = [c.z for c in cur]
        print("  fr", fr, "max", round(max(ds), 4), "mean", round(sum(ds)/len(ds), 4),
              "bbox y", round(min(ys), 3), round(max(ys), 3),
              "z", round(min(zs), 3), round(max(zs), 3))
        eo.to_mesh_clear()
    # prop location at same frames
for fr in (1, 48, 84, 121, 168, 204):
    scene.frame_set(fr)
    print("PROP fr", fr, [round(v, 3) for v in prop.location],
          "rot", [round(v, 2) for v in prop.rotation_euler])
print("EVAL_DONE")
