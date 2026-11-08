"""Export a working .blend to GLB (original-faithful: no shapekey clearing, no mesh edits except caller fixes).
Usage: blender -b --python export_glb.py -- <working.blend> <out.glb> [extra_log_prefix]
Unhides all mesh/armature objects for export, keeps original actions (foreign clips are dropped
only because the source is the original blend, never by editing a shipped GLB)."""
import bpy, sys, os
argv = sys.argv[sys.argv.index("--")+1:]
SRC, OUT = argv[0], argv[1]
bpy.ops.wm.open_mainfile(filepath=SRC)
for o in bpy.data.objects:
    if o.type in ('MESH', 'ARMATURE'):
        o.hide_render = False
print("EXPORT ACTIONS", [(a.name, a.frame_range[:]) for a in bpy.data.actions])
print("EXPORT SHAPEKEYS", {o.name: len(o.data.shape_keys.key_blocks) for o in bpy.data.objects if o.type=='MESH' and o.data.shape_keys})
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_materials='EXPORT',
    export_image_format='AUTO', export_texcoords=True, export_normals=True, export_tangents=False,
    export_animations=True, export_skins=True, export_apply=True, export_force_sampling=True)
print("EXPORTED", OUT, os.path.getsize(OUT))
