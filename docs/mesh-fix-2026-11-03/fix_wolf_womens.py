import bpy
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/hold-none-work/held-back/wolf_werewolf_rigged.blend")
rig=bpy.data.objects.get('rig')
print("RIG",rig, len(rig.data.bones) if rig else 0)
bpy.ops.import_scene.gltf(filepath="/home/hatch/workspace/hold-none-work/held-back/wolf-womens-src/source/the_wolf__rig_blender_womens_version.glb")
meshes=[o for o in bpy.data.objects if o.type=='MESH' and o.name!='WolfWerewolf' and not o.name.startswith('WGT-')]
print("WOMENS_MESHES",[(o.name,len(o.data.vertices)) for o in meshes])
for o in meshes:
    o.select_set(True)
bpy.context.view_layer.objects.active=rig
# parent with automatic weights (needs active rig, selected meshes)
bpy.ops.object.parent_set(type='ARMATURE_AUTO')
bpy.ops.wm.save_as_mainfile(filepath="/home/hatch/workspace/mesh-fix-2026-11-03/wolf_womens_rigged_TEST.blend")
