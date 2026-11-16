"""Decisive diagnostic on work3's baked cache (no re-bake): for frames
1/10/20/40/60/84, report the throat sim's bbox z-range and the displacement
of PINNED verts (weight >= 0.99) vs UNPINNED verts (weight <= 0.01) vs rest.
If pinned verts move, pinning is not engaging. If only inner verts fall,
the fabric is stretching. Writes to diag_pins.txt with explicit flush.
Usage: blender -b -t 1 -noaudio --python diag_pins.py"""
import bpy, os
from mathutils import Vector

W = "/home/hatch/workspace/adri-deform-work"
PROG = open(os.path.join(W, "diag_pins.txt"), "w")

def log(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    PROG.write(s + "\n"); PROG.flush()

log("START diag_pins")
bpy.ops.wm.open_mainfile(filepath=os.path.join(W, "adri_deform_work3.blend"),
                         load_ui=False)
log("OPENED")
scene = bpy.context.scene
sim = bpy.data.objects["Adri Mesh.throat_sim"]
pin = sim.vertex_groups["pin"]
weights = []
for v in sim.data.vertices:
    try:
        weights.append(pin.weight(v.index))
    except Exception:
        weights.append(0.0)
pinned = [i for i, w in enumerate(weights) if w >= 0.99]
unpinned = [i for i, w in enumerate(weights) if w <= 0.01]
log("PINNED", len(pinned), "UNPINNED", len(unpinned), "TOTAL", len(weights))
rest = [Vector(v.co) for v in sim.data.vertices]
for fr in (1, 10, 20, 40, 60, 84):
    scene.frame_set(fr)
    dg = bpy.context.evaluated_depsgraph_get()
    eo = dg.objects.get(sim.name)
    m = eo.to_mesh()
    pos = [Vector(v.co) for v in m.vertices]
    zs = [p.z for p in pos]
    dp = [(pos[i] - rest[i]).length for i in pinned] if pinned else [0]
    du = [(pos[i] - rest[i]).length for i in unpinned] if unpinned else [0]
    log(f"FRAME {fr} bbox_z [{min(zs):.3f}, {max(zs):.3f}] "
        f"pinned max={max(dp):.4f} mean={sum(dp)/len(dp):.4f} | "
        f"unpinned max={max(du):.4f} mean={sum(du)/len(du):.4f}")
    eo.to_mesh_clear()
log("DIAG_PINS_DONE")
PROG.close()
