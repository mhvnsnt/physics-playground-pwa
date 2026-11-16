import bpy
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/qhala-complete-100/qhala_pass2_work.blend")
for o in bpy.data.objects:
    if o.type=='MESH':
        for m in o.modifiers:
            if m.type=='SUBSURF':
                m.levels=0; m.render_levels=0
                print("subsurf 0", o.name)
            if m.type=='CORRECTIVE_SMOOTH':
                m.show_render=False
for im in bpy.data.images:
    if im.size[0]>512 or im.size[1]>512:
        try: im.scale(512,512)
        except Exception as e: print("scale fail", im.name, e)
sc=bpy.context.scene
sc.render.use_simplify=True; sc.render.simplify_subdivision=0
bpy.ops.wm.save_mainfile(filepath="/home/hatch/workspace/qhala-complete-100/qhala_pass2_light.blend")
print("LIGHT COPY SAVED")
