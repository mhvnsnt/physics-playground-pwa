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
        # cut render subdivision 2 -> 1 on the body (480px frame, negligible visual change, big BVH saving)
        for mod in o.modifiers:
            if mod.type=='SUBSURF' and getattr(mod,'render_levels',0)>1:
                mod.render_levels=1; print("SUBSURF_CUT", o.name, flush=True)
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
            nw=int(w*1024/max(w,h)); nh=int(h*1024/max(w,h)); img.scale(nw,nh); scaled+=1
    except Exception as e:
        print("SCALE_SKIP", img.name, e, flush=True)
print("SCALED", scaled, flush=True)
# Repack scaled images so the saved file itself is light
for img in list(bpy.data.images):
    try:
        if img.packed_file is None: img.pack()
    except Exception: pass
bpy.ops.wm.save_as_mainfile(filepath="/home/hatch/workspace/live-menu-fixed-demo/work/laezel_render_ready.blend")
print("BAKE_SAVED", flush=True)
