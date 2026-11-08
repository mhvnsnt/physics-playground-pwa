import bpy
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/physics-rugged-work/kiriko_analhook_test.blend")
sc=bpy.context.scene
sc.render.use_simplify=True; sc.render.simplify_subdivision_render=0
sc.render.resolution_x=320; sc.render.resolution_y=320
sc.cycles.samples=8; sc.cycles.use_denoising=True
sc.frame_start=1; sc.frame_end=32
for o in bpy.data.objects:
    if o.type=='MESH':
        for m in o.modifiers:
            if m.type=='SUBSURF': m.render_levels=0
bpy.ops.wm.save_mainfile()
print("simplified 320px 8sp 32f")
