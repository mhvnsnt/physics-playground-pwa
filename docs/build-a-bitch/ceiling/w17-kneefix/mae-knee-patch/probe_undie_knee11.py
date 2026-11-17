"""Mae knee black-patch probe 11: dump EVERY base vert that still carries
knee-fan weight in the PATCHED blend (the 189-vert patch only covered the
0.20 m back zone; fan groups hold ~730 vert-assignments).

Usage: blender -b --factory-startup -noaudio --python probe_undie_knee11.py -- <PATCH_BLEND> <OUT_JSON>
"""
import bpy, json, sys

argv = sys.argv[sys.argv.index("--") + 1:]
BLEND, OUT = argv
bpy.ops.wm.open_mainfile(filepath=BLEND)
base = bpy.data.objects["MaeOkyra_BaseModel"]
mesh = base.data
fan_prefix = "mae-okyra_fan_c_leg_stretch.l_"
fan_groups = {g.name: g.index for g in base.vertex_groups
              if g.name.startswith(fan_prefix)}
print("PROBE11 knee fan groups:", sorted(fan_groups))
verts = []
for v in mesh.vertices:
    fw = {}
    for gname, gi in fan_groups.items():
        try:
            w = base.vertex_groups[gi].weight(v.index)
        except RuntimeError:
            w = 0.0
        if w > 0.001:
            fw[gname] = round(w, 4)
    if fw:
        # also record the current leg-bone weights on this vert
        leg = {}
        for g in base.vertex_groups:
            if g.name.startswith("c_") or g.name.startswith("leg_"):
                try:
                    w = g.weight(v.index)
                except RuntimeError:
                    w = 0.0
                if w > 0.001:
                    leg[g.name] = round(w, 4)
        verts.append({"idx": v.index,
                      "pos": [round(c, 5) for c in v.co],
                      "fan": fw, "leg": leg})
print("PROBE11 base verts still carrying KNEE fan weight:", len(verts))
# distribution by fan group
from collections import Counter
c = Counter()
for v in verts:
    for g in v["fan"]:
        c[g] += 1
print("PROBE11 per-group counts:", dict(c))
# position bbox of the remaining fan verts
xs = [v["pos"][0] for v in verts]; ys = [v["pos"][1] for v in verts]; zs = [v["pos"][2] for v in verts]
print("PROBE11 bbox x[%.3f, %.3f] y[%.3f, %.3f] z[%.3f, %.3f]" % (
    min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)))
json.dump({"blend": BLEND, "n": len(verts), "verts": verts}, open(OUT, "w"), indent=1)
print("PROBE11-DONE", OUT)
