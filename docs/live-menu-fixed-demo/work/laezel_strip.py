import bpy
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/live-menu-fixed-demo/work/laezel_extract/Lae'zel.blend")
keep={'BG3 Female','HAIR_GTY_F_Laezel_Mesh','HAIR_GTY_F_Laezel_Accessories_Mesh','BG3 Eye Moisture','Camera 1','*Free Light 1','*Free Light 2','*Free Light 3','*Free Light 4','*Free Light 5'}
for o in list(bpy.data.objects):
    if o.name not in keep:
        bpy.data.objects.remove(o, do_unlink=True)
for o in list(bpy.data.objects):
    if o.type=='MESH':
        # drop armature modifiers (bind/rest pose) and all shape keys + drivers
        for m in list(o.modifiers):
            if m.type=='ARMATURE':
                o.modifiers.remove(m)
        try: o.shape_key_clear()
        except Exception as e: print("SKIP_SK", o.name, e, flush=True)
    try: o.animation_data_clear()
    except Exception: pass
for _ in range(3):
    try: bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    except Exception: break
print("STRIPPED_OBJECTS", [(o.name,o.type) for o in bpy.data.objects], flush=True)
print("STRIPPED_IMAGES", len(bpy.data.images), flush=True)
bpy.ops.wm.save_as_mainfile(filepath="/home/hatch/workspace/live-menu-fixed-demo/work/laezel_stripped.blend")
print("STRIP_SAVED", flush=True)
