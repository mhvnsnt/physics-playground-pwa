import bpy, sys, mathutils
argv=sys.argv[sys.argv.index("--")+1:]
BLEND, FRAME, OUTPATH = argv[0], int(argv[1]), argv[2]
bpy.ops.wm.open_mainfile(filepath=BLEND)
sc=bpy.context.scene
for o in bpy.data.objects:
    if o.name.startswith('WGT'):
        try: o.hide_render=True
        except Exception: pass
meshes=[o for o in bpy.data.objects if o.type=='MESH' and len(o.data.polygons)>0 and not o.name.startswith('GZM')]
mins=[1e9]*3; maxs=[-1e9]*3
for o in meshes:
    for c in o.bound_box:
        wv=o.matrix_world @ mathutils.Vector(c)
        for i in range(3): mins[i]=min(mins[i],wv[i]); maxs[i]=max(maxs[i],wv[i])
cx,cy,cz=[(a+b)/2 for a,b in zip(mins,maxs)]; size=max(maxs[i]-mins[i] for i in range(3))
print("BBOX size", size, "center", (cx,cy,cz))
if not sc.camera:
    bpy.ops.object.camera_add(location=(cx, cy-size*1.7, cz+size*0.25)); cam=bpy.context.active_object; cam.data.lens=40
    d=mathutils.Vector((cx,cy,cz))-cam.location; cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); sc.camera=cam
sc.render.engine='BLENDER_WORKBENCH'
sc.display.shading.type='SOLID'; sc.display.shading.light='STUDIO'; sc.display.shading.color_type='MATERIAL'
sc.display.shading.show_backface_culling=False
sc.render.film_transparent=True
sc.render.resolution_x=480; sc.render.resolution_y=480; sc.render.image_settings.file_format='PNG'
sc.frame_set(FRAME); sc.render.filepath=OUTPATH; bpy.ops.render.render(write_still=True)
print("WB_DONE", FRAME, OUTPATH)
