"""Mae knee patch, step 2: restore the served GLB's leg-bone weights onto the
tools blend's base-mesh fold verts (undoing the fan build's re-weighting).

Loads the knee-fix tools blend + mae_glb_fold_weights.json (step 1).
Frame check: the tools build rotated all objects about Z (object-level), so
the blend's world frame differs from the GLB frame by a Z-rotation. The
script fits that rotation (1-D least squares over the fold set, same vertex
indices) and requires residual < 0.2 mm — proving the vertex indices
correspond — then applies the JSON weights by index, with a KD-tree
position fallback if the fit fails.
For each repaired vert: all current groups are removed, the JSON groups are
added (normalised to sum 1.0). Fan-bone weight is removed from the fold
verts; the fan groups stay on the outer joint surface, untouched.
Saves a NEW blend (never overwrites the PR #223 blend) + a patch report JSON.
Usage: blender -b --factory-startup -noaudio --python apply_knee_weight_patch.py -- <TOOLS_BLEND> <WEIGHTS_JSON> <OUT_BLEND> <OUT_REPORT_JSON>
"""
import bpy, json, sys, os, math
from mathutils import Vector, Matrix, kdtree

argv = sys.argv[sys.argv.index("--") + 1:]
TOOLS_BLEND, WEIGHTS_JSON, OUT_BLEND, OUT_REPORT = argv
wj = json.load(open(WEIGHTS_JSON))
entries = wj["verts"]
print("PATCH entries: %d (source %s)" % (len(entries), wj["source_glb"]))

bpy.ops.wm.open_mainfile(filepath=TOOLS_BLEND)
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
for pb in arm.pose.bones:
    pb.matrix_basis = Matrix.Identity(4)
bpy.context.view_layer.update()
base = bpy.data.objects["MaeOkyra_BaseModel"]
print("PATCH blend base verts: %d (GLB: %d)" % (len(base.data.vertices), wj["base_verts"]))
mw = base.matrix_world
blend_world = [mw @ v.co for v in base.data.vertices]

# fit Rz(theta): blend_world[i] ~= Rz(theta) @ json_pos[i]
import math as _math
def rz(theta):
    c, s = _math.cos(theta), _math.sin(theta)
    return ((c, -s, 0.0), (s, c, 0.0), (0.0, 0.0, 1.0))
def resid(theta):
    R = rz(theta)
    tot = 0.0
    for e in entries[::5]:
        p = e["pos"]
        rp = (R[0][0]*p[0] + R[0][1]*p[1], R[1][0]*p[0] + R[1][1]*p[1], p[2])
        b = blend_world[e["idx"]]
        tot += (rp[0]-b.x)**2 + (rp[1]-b.y)**2 + (rp[2]-b.z)**2
    return _math.sqrt(tot / max(1, len(entries[::5])))
best = min(((resid(t), t) for t in [math.radians(d * 0.5) for d in range(-720, 721)]))
# refine around best
th0 = best[1]
for step in (0.05, 0.01, 0.002):
    cand = [(resid(th0 + math.radians(d * step)), th0 + math.radians(d * step))
            for d in range(-10, 11)]
    best = min(cand)
    th0 = best[1]
print("PATCH frame fit: theta=%.3f deg residual=%.5f m" % (math.degrees(best[1]), best[0]))
INDEX_OK = best[0] < 0.0002
print("PATCH index correspondence:", "VERIFIED" if INDEX_OK else "FAILED — using position fallback")

R = rz(best[1])
kd = None
if not INDEX_OK:
    kd = kdtree.KDTree(len(blend_world))
    for i, w in enumerate(blend_world):
        kd.insert(w, i)
    kd.balance()

def groups_of(vert):
    return {base.vertex_groups[g.group].name: round(g.weight, 4)
            for g in vert.groups if g.weight > 0.0}

repaired = []
unmatched = []
for e in entries:
    if INDEX_OK:
        bi = e["idx"]
        p = e["pos"]
        rp = Vector((R[0][0]*p[0] + R[0][1]*p[1], R[1][0]*p[0] + R[1][1]*p[1], p[2]))
        if (rp - blend_world[bi]).length > 0.0005:
            unmatched.append([e["idx"], round((rp - blend_world[bi]).length, 5)])
            continue
    else:
        p = e["pos"]
        rp = Vector((R[0][0]*p[0] + R[0][1]*p[1], R[1][0]*p[0] + R[1][1]*p[1], p[2]))
        _, bi, d = kd.find(rp)
        if d > 0.0005:
            unmatched.append([e["idx"], round(d, 5)])
            continue
    v = base.data.vertices[bi]
    before = groups_of(v)
    # remove all current groups on this vert
    for g in list(v.groups):
        base.vertex_groups[g.group].remove([bi])
    # add the JSON groups, normalised
    tot = sum(e["groups"].values())
    for name, w in e["groups"].items():
        vg = base.vertex_groups.get(name)
        if vg is None:
            vg = base.vertex_groups.new(name=name)
        vg.add([bi], w / tot, 'REPLACE')
    after = groups_of(v)
    repaired.append({"glb_idx": e["idx"], "blend_idx": bi, "before": before, "after": after})

print("PATCH repaired verts: %d, unmatched: %d" % (len(repaired), len(unmatched)))
if unmatched:
    print("PATCH unmatched (first 10):", unmatched[:10])
fan_removed = sum(1 for r in repaired if any("fan" in k for k in r["before"]))
print("PATCH verts that had fan weight removed: %d" % fan_removed)

# verify rest gap tight->base for the repaired set (should stay ~0.0012 m)
tight = bpy.data.objects["MaeOkyra_TightUndie"]
tw = [tight.matrix_world @ v.co for v in tight.data.vertices]
kd2 = kdtree.KDTree(len(tw))
for i, w in enumerate(tw):
    kd2.insert(w, i)
kd2.balance()
gaps = []
for r in repaired:
    _, _, d = kd2.find(blend_world[r["blend_idx"]])
    gaps.append(d)
gaps.sort()
print("PATCH rest gap base(repaired)->tight: n=%d mean=%.5f max=%.5f" % (
    len(gaps), sum(gaps)/len(gaps) if gaps else 0, gaps[-1] if gaps else 0))

os.makedirs(os.path.dirname(OUT_BLEND), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
print("PATCH saved", OUT_BLEND)
report = {"source_blend": TOOLS_BLEND, "weights_json": WEIGHTS_JSON,
          "frame_theta_deg": round(math.degrees(best[1]), 3),
          "frame_residual_m": round(best[0], 6),
          "index_verified": INDEX_OK,
          "repaired": len(repaired), "unmatched": len(unmatched),
          "fan_weight_removed_verts": fan_removed,
          "rest_gap_mean_m": round(sum(gaps)/len(gaps), 5) if gaps else None,
          "rest_gap_max_m": round(gaps[-1], 5) if gaps else None,
          "verts": repaired}
with open(OUT_REPORT, "w") as f:
    json.dump(report, f, indent=1)
print("PATCH-DONE", OUT_REPORT)
