# Re-export check: import source GLB, export GLB (no compression), for re-parsing.
import bpy, sys, os
inp=sys.argv[sys.argv.index('--')+1]; outp=sys.argv[sys.argv.index('--')+2]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=inp)
# cap textures for RAM on export? Keep as imported (Tobi textures <=2048, fine)
bpy.ops.export_scene.gltf(filepath=outp, export_format='GLB', export_animations=True, export_force_sampling=True)
print('EXPORTED', outp, os.path.getsize(outp))
