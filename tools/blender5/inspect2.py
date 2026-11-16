import bpy
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/local-models/primaries/golden-thumbs-feminine-humanoid-base-mesh.blend")
me=bpy.data.objects['Character'].data
def band(z0,z1):
    vs=[v.co for v in me.vertices if z0<=v.co.z<z1]
    if not vs: return
    print(f"z {z0}-{z1} n={len(vs)} x={min(v.x for v in vs):.3f}..{max(v.x for v in vs):.3f} y={min(v.y for v in vs):.3f}..{max(v.y for v in vs):.3f}")
for z0 in [0,0.2,0.4,0.6,0.8,1.0,1.2]:
    band(z0,z0+0.2)
# vertices with x approx 0
print("x<0.01:", sum(1 for v in me.vertices if abs(v.co.x)<0.01))
print("x>0.3:", sum(1 for v in me.vertices if v.co.x>0.3))
# print a few verts sorted by z desc
for v in sorted(me.vertices, key=lambda v: -v.co.z)[:10]:
    print("top", tuple(round(c,3) for c in v.co))
for v in sorted(me.vertices, key=lambda v: v.co.z)[:10]:
    print("bot", tuple(round(c,3) for c in v.co))
