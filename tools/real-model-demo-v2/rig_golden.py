import bpy
bpy.ops.preferences.addon_enable(module="rigify")
import bpy
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/local-models/primaries/golden-thumbs-feminine-humanoid-base-mesh.blend")
mesh = bpy.data.objects.get("CharacterMesh")
if mesh is None:
    mesh = [o for o in bpy.data.objects if o.type=='MESH'][0]
print("MESH|", mesh.name, "dims", tuple(round(v,3) for v in mesh.dimensions), "loc", tuple(round(v,3) for v in mesh.location))
bpy.ops.object.armature_human_metarig_add()
metarig = bpy.context.active_object
print("METARIG|", metarig.name, "bones", len(metarig.data.bones), "dims", tuple(round(v,3) for v in metarig.dimensions))
# fit: scale metarig so its height matches mesh height (mesh origin assumed at feet? report only)
scale = mesh.dimensions.z / metarig.dimensions.z if metarig.dimensions.z else 1
metarig.scale = (scale, scale, scale)
bpy.context.view_layer.objects.active = metarig
bpy.ops.object.mode_set(mode='OBJECT')
try:
    bpy.ops.pose.rigify_generate()
    rig = bpy.context.active_object
    print("RIG|", rig.name if rig else None, "bones", len(rig.data.bones) if rig and rig.data else 0)
    # parent with automatic weights
    bpy.ops.object.select_all(action='DESELECT')
    mesh.select_set(True); rig.select_set(True)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.parent_set(type='ARMATURE_AUTO')
    # proper count: groups with at least one non-zero weight
    cnt = 0
    for vg in mesh.vertex_groups:
        idx = vg.index
        if any(v.groups and any(g.group==idx and g.weight>0 for g in v.groups) for v in mesh.data.vertices):
            cnt += 1
    print("WEIGHTS|total_groups", len(mesh.vertex_groups), "nonempty_groups", cnt)
    bpy.ops.export_scene.gltf(filepath="/home/hatch/workspace/real-model-demo-v2/goldentumbs_rig_test.glb", export_format='GLB', export_animations=False)
    print("RIG_EXPORT_DONE")
except Exception as e:
    print("RIG_FAIL|", type(e).__name__, e)
