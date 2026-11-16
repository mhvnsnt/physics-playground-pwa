import bpy, sys
argv=sys.argv[sys.argv.index("--")+1:]
blend, out = argv[0], argv[1]
bpy.ops.wm.open_mainfile(filepath=blend)
# Strip everything not needed for one rest-pose textured frame.
# Keep: BG3 Female Rig, BG3 Female body, hair, accessories, eye moisture.
keep_names={'BG3 Female Rig','BG3 Female','HAIR_GTY_F_Laezel_Mesh','HAIR_GTY_F_Laezel_Accessories_Mesh','BG3 Eye Moisture','Camera 1'}
for o in list(bpy.data.objects):
    if o.type=='MESH' and (o.name.endswith('.Shape') or o.name.startswith('WGT-') or o.name.startswith('WGT_')):
        bpy.data.objects.remove(o, do_unlink=True)
    elif o.type=='ARMATURE' and o.name not in ('BG3 Female Rig',):
        bpy.data.objects.remove(o, do_unlink=True)
    elif o.type=='MESH' and o.hide_render:
        bpy.data.objects.remove(o, do_unlink=True)
    elif o.name not in keep_names and o.type in ('MESH','ARMATURE','LIGHT','CAMERA','EMPTY'):
        # keep lights + camera 1; drop other empties/meshes
        if o.type=='CAMERA' and o.name!='Camera 1':
            bpy.data.objects.remove(o, do_unlink=True)
print("REMAINING", [(o.name,o.type) for o in bpy.data.objects], flush=True)
# Purge orphans (unused images/materials) to cut RAM
for _ in range(3):
    try: bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    except Exception as e: print("PURGE_SKIP", e, flush=True); break
sc=bpy.context.scene
print("CAMERA", sc.camera.name if sc.camera else None, "IMAGES_LEFT", len(bpy.data.images), flush=True)
scaled=0
for img in list(bpy.data.images):
    try:
        w,h=img.size
        if w>1024 or h>1024:
            nw=int(w*1024/max(w,h)); nh=int(h*1024/max(w,h)); img.scale(nw,nh); scaled+=1
    except Exception as e:
        print("SCALE_SKIP", img.name, e, flush=True)
print("SCALED_IMAGES", scaled, flush=True)
sc.render.engine='CYCLES'; sc.cycles.samples=8; sc.cycles.device='CPU'; sc.render.resolution_x=480; sc.render.resolution_y=480
sc.render.image_settings.file_format='PNG'
sc.render.filepath=out
bpy.ops.render.render(write_still=True)
print("LAEZEL_RENDER_DONE", out, flush=True)
