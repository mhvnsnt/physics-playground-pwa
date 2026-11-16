import bpy
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/live-menu-fixed-demo/work/laezel_stripped.blend")
def walk(nt, seen):
    for n in nt.nodes:
        if n.type=='TEX_IMAGE' and n.image: seen.add(n.image.name)
        if n.type=='GROUP' and n.node_tree: walk(n.node_tree, seen)
used=set()
for o in bpy.data.objects:
    if o.type=='MESH':
        for m in o.data.materials:
            if m and m.use_nodes: walk(m.node_tree, used)
        for mod in o.modifiers:
            if mod.type=='SUBSURF' and getattr(mod,'render_levels',0)>1:
                mod.render_levels=1
for img in list(bpy.data.images):
    if img.name not in used:
        try: bpy.data.images.remove(img)
        except Exception: pass
scaled=0; failed=[]
for img in list(bpy.data.images):
    try:
        w,h=img.size
        if w>1024 or h>1024:
            nw=int(w*1024/max(w,h)); nh=int(h*1024/max(w,h))
            img.scale(nw,nh)
            img.pack()  # force re-pack of the SCALED pixels (previously skipped for already-packed images)
            scaled+=1
            print("SCALED_OK", img.name, (w,h), "->", tuple(img.size), flush=True)
    except Exception as e:
        failed.append(img.name); print("SCALE_FAIL", img.name, e, flush=True)
print("SCALED_COUNT", scaled, "FAILED", failed, flush=True)
print("MAXIMG_NOW", max(max(i.size) for i in bpy.data.images), flush=True)
bpy.ops.wm.save_as_mainfile(filepath="/home/hatch/workspace/live-menu-fixed-demo/work/laezel_render_ready2.blend")
print("BAKE2_SAVED", flush=True)
