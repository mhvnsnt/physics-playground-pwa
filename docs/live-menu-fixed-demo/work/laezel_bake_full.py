import bpy
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/live-menu-fixed-demo/work/laezel_extract/Lae'zel.blend")
# Keep EVERYTHING (rigs, drivers, pose, lights, camera) - only shrink textures + drop unused images.
def walk(nt, seen):
    for n in nt.nodes:
        if n.type=='TEX_IMAGE' and n.image: seen.add(n.image.name)
        if n.type=='GROUP' and n.node_tree: walk(n.node_tree, seen)
used=set()
for o in bpy.data.objects:
    if o.type=='MESH':
        for m in o.data.materials:
            if m and m.use_nodes: walk(m.node_tree, used)
for img in list(bpy.data.images):
    if img.name not in used:
        try: bpy.data.images.remove(img)
        except Exception: pass
print("LEFT", len(bpy.data.images), flush=True)
scaled=0
for img in list(bpy.data.images):
    try:
        w,h=img.size
        if w>1024 or h>1024:
            nw=int(w*1024/max(w,h)); nh=int(h*1024/max(w,h)); img.scale(nw,nh); img.pack(); scaled+=1
    except Exception as e:
        print("SCALE_FAIL", img.name, e, flush=True)
print("SCALED", scaled, "MAXIMG", max(max(i.size) for i in bpy.data.images), flush=True)
bpy.ops.wm.save_as_mainfile(filepath="/home/hatch/workspace/live-menu-fixed-demo/work/laezel_full_ready.blend")
print("FULL_BAKE_SAVED", flush=True)
