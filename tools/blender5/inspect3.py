import bpy
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/local-models/primaries/golden-thumbs-feminine-humanoid-base-mesh.blend")
o=bpy.data.objects['Character']
print("modifiers:", [(m.type, m.name) for m in o.modifiers])
print("parent:", o.parent)
for v in o.data.vertices[:5]:
    print(v.index, tuple(v.co))
# check symmetry: for each vert, is there a vert at -x?
import math
coords=set((round(v.co.x,3),round(v.co.y,3),round(v.co.z,3)) for v in o.data.vertices)
mir=sum(1 for v in o.data.vertices if (-round(v.co.x,3),round(v.co.y,3),round(v.co.z,3)) in coords)
print("verts with mirrored counterpart:", mir, "of", len(o.data.vertices))
