import bpy, json, os
src="/home/hatch/workspace/real-model-demo-v2/_laezel/Lae'zel.blend"
bpy.ops.wm.open_mainfile(filepath=src)
print("LOADED objects:", len(bpy.data.objects), "images:", len(bpy.data.images), "mats:", len(bpy.data.materials), "actions:", len(bpy.data.actions), flush=True)
keep = {"BG3 Female Rig", "BG3 Female", "BG3 Eye Moisture"}
for ob in list(bpy.data.objects):
    if ob.name not in keep:
        try: bpy.data.objects.remove(ob, do_unlink=True)
        except Exception as e: print("RMERR", ob.name, e)
info={"kept":[]}
for ob in bpy.data.objects:
    d={"name":ob.name,"type":ob.type}
    if ob.type=='ARMATURE': d["bones"]=len(ob.data.bones)
    if ob.type=='MESH':
        d["verts"]=len(ob.data.vertices); d["polys"]=len(ob.data.polygons)
        d["materials"]=[m.name if m else None for m in ob.data.materials]
    info["kept"].append(d)
    print("KEPT", d, flush=True)
rig=bpy.data.objects.get("BG3 Female Rig")
if rig:
    print("RIGACTION", rig.animation_data.action.name if rig.animation_data and rig.animation_data.action else None, flush=True)
for act in bpy.data.actions:
    try: fr=list(act.frame_range)
    except: fr=[0,0]
    print("ACTION", act.name, fr, flush=True)
# material image-node inventory for kept meshes only, no pixel loads
for ob in bpy.data.objects:
    if ob.type!='MESH': continue
    for m in ob.data.materials:
        if not m or not m.node_tree: continue
        for n in m.node_tree.nodes:
            if n.type=='TEX_IMAGE':
                im=n.image
                print("TEXNODE", ob.name, m.name, n.name, "image=", im.name if im else None, "packed=", bool(im.packed_file) if im else None, "filepath=", im.filepath if im else None, flush=True)
json.dump(info, open("/home/hatch/workspace/lane2b-work/laezel_kept.json","w"), indent=1)
bpy.ops.wm.save_as_mainfile(filepath="/home/hatch/workspace/lane2b-work/laezel_working.blend")
print("SAVED_WORKING", os.path.getsize("/home/hatch/workspace/lane2b-work/laezel_working.blend"), flush=True)
