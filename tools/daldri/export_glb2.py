import bpy
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/daldri-work/daldri_work.blend")
# Phone-only texture cap (working copy in memory only, master file untouched)
for im in bpy.data.images:
    if im.has_data and max(im.size)>1024:
        try: im.scale(1024,1024)
        except Exception as e: print("scale fail", im.name, e)
for o in bpy.data.objects:
    try: o.select_set(False)
    except Exception: pass
rig=bpy.data.objects['Daldri Rig']; rig.select_set(True)
count=0
for o in bpy.data.objects:
    if o.type=='MESH' and o.parent==rig and len(o.data.polygons)>0 and 'Icon' not in o.name:
        try: o.select_set(True); count+=1
        except Exception: pass
print("selected meshes", count)
bpy.context.view_layer.objects.active=rig
bpy.ops.export_scene.gltf(filepath="/home/hatch/workspace/daldri-work/daldri_phone.glb", export_format='GLB', use_selection=True, export_animations=True, export_force_sampling=False, export_frame_range=True, export_apply=False, export_yup=True)
print("GLB exported")
