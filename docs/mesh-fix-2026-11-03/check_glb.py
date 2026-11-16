import bpy, sys, json, os
path=sys.argv[sys.argv.index('--')+1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=path)
meshes=[o for o in bpy.data.objects if o.type=='MESH']
arms=[o for o in bpy.data.objects if o.type=='ARMATURE']
skins=[]
for o in meshes:
    for m in o.modifiers:
        if m.type=='ARMATURE': skins.append((o.name,m.object.name if m.object else None))
print("GLB_OK",path,"meshes",[(o.name,len(o.data.vertices)) for o in meshes],"arms",[(o.name,len(o.data.bones)) for o in arms],"skinmods",skins,"actions",[a.name for a in bpy.data.actions])
