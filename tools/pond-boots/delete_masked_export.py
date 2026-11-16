import bpy
D = "/home/hatch/workspace/pond-boots-work"
bpy.ops.wm.open_mainfile(filepath=D + "/pond_boots_export.blend")
log = open(D + "/mask_apply.log", "w")
def L(*a):
    s=" ".join(str(x) for x in a); print(s, flush=True); log.write(s+"\n"); log.flush()
GROUPS = {'tsuyu': ['suit hide','Bootshide','expose vagina'], 'suit': ['boots hide','expose vagina']}
for name, groups in GROUPS.items():
    o = bpy.data.objects[name]
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True)
    before = len(o.data.vertices)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='DESELECT')
    for g in groups:
        o.vertex_groups.active_index = o.vertex_groups[g].index
        bpy.ops.object.vertex_group_select()
        L(name, "selected group", g)
    bpy.ops.mesh.delete(type='VERT')
    bpy.ops.object.mode_set(mode='OBJECT')
    L(name, "verts before", before, "after", len(o.data.vertices),
      "shape keys kept:", len(o.data.shape_keys.key_blocks) if o.data.shape_keys else 0)
    # remove now-empty Mask modifiers
    for m in list(o.modifiers):
        if m.type == 'MASK':
            mn = m.name
            o.modifiers.remove(m); L(name, "removed mask modifier", mn)
bpy.ops.wm.save_mainfile(filepath=D + "/pond_boots_export.blend")
CHAR = {"Body_belt.dmx","Body_google.dmx","Body_mask.dmx","boots","gloves","Hair","suit","tsuyu"}
arm = bpy.data.objects['tsuyu rig']
bpy.ops.object.select_all(action='DESELECT')
for n in CHAR: bpy.data.objects[n].select_set(True)
arm.select_set(True)
bpy.context.view_layer.objects.active = arm
bpy.context.scene.frame_set(1)
bpy.ops.export_scene.gltf(
    filepath=D + "/pond_boots.glb", export_format='GLB',
    export_materials='EXPORT', export_image_format='AUTO',
    export_texcoords=True, export_normals=True, export_tangents=False,
    export_animations=True, export_frame_range=True, export_force_sampling=True,
    export_skins=True, use_selection=True, export_yup=True)
L("re-exported GLB with masked verts deleted in export copy")
