import bpy, os
SRC = "/home/hatch/workspace/all-models-fix/astra/astra_work.blend"
OUT = "/home/hatch/workspace/all-models-fix/astra/astra_fixed.glb"
bpy.ops.wm.open_mainfile(filepath=SRC)
for o in bpy.data.objects:
    if o.type in ('MESH', 'ARMATURE'):
        o.hide_render = False
# Preserve the 3 original actions as NLA strips on Armature_Astra (working copy only):
# the exporter emits animations from NLA/active action; orphan actions alone export as 0.
arm = bpy.data.objects['Armature_Astra']
arm.animation_data_create()
for aname in ('Armature_Astra', 'Armature_Astra.001', 'PoseLib'):
    act = bpy.data.actions.get(aname)
    if act is None:
        print("MISSING ACTION", aname); continue
    track = arm.animation_data.nla_tracks.new()
    track.name = aname
    strip = track.strips.new(aname, int(act.frame_range[0]), act)
    strip.action = act
    print("NLA", aname, act.frame_range[:])
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_materials='EXPORT',
    export_image_format='AUTO', export_texcoords=True, export_normals=True, export_tangents=False,
    export_animations=True, export_skins=True, export_apply=False, export_force_sampling=True)
print("EXPORTED", OUT, os.path.getsize(OUT))
