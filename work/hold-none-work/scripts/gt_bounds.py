import bpy, json
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/local-models/primaries/golden-thumbs-feminine-humanoid-base-mesh.blend")
for o in bpy.data.objects:
    if o.type=='MESH':
        vs=[o.matrix_world @ v.co for v in o.data.vertices]
        print(json.dumps({"mesh":o.name,"loc":list(o.location),"verts":len(vs),
          "x":[round(min(v.x for v in vs),3),round(max(v.x for v in vs),3)],
          "y":[round(min(v.y for v in vs),3),round(max(v.y for v in vs),3)],
          "z":[round(min(v.z for v in vs),3),round(max(v.z for v in vs),3)]}), flush=True)
