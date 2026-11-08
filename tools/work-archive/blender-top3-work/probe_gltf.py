import bpy
rna = bpy.ops.export_scene.gltf.get_rna_type()
names = [p.identifier for p in rna.properties]
print("GLTF_PROPS_SELECT", [n for n in names if 'select' in n.lower()])
print("GLTF_PROPS_SKIN", [n for n in names if 'skin' in n.lower() or 'deform' in n.lower() or 'bone' in n.lower()])
print("GLTF_PROPS_ALL_COUNT", len(names))
fb = bpy.ops.export_scene.fbx.get_rna_type()
print("FBX_SELECT", [p.identifier for p in fb.properties if 'select' in p.identifier.lower()])
