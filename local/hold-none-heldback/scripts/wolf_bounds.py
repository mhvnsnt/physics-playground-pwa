import bpy, sys, json
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=sys.argv[sys.argv.index("--")+1])
for o in bpy.data.objects:
    if o.type=='MESH':
        mw=o.matrix_world
        pts=[mw @ Vector(c) for c in o.bound_box]
        xs=[p.x for p in pts]; ys=[p.y for p in pts]; zs=[p.z for p in pts]
        print(json.dumps({"mesh":o.name,"verts":len(o.data.vertices),"x":[round(min(xs),3),round(max(xs),3)],
          "y":[round(min(ys),3),round(max(ys),3)],"z":[round(min(zs),3),round(max(zs),3)]}), flush=True)
