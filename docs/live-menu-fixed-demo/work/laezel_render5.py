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
print("USED", len(used), flush=True)
removed=0
for img in list(bpy.data.images):
    if img.name not in used:
        try: bpy.data.images.remove(img); removed+=1
        except Exception as e: print("RM_SKIP", img.name, e, flush=True)
print("REMOVED_UNUSED", removed, "LEFT", len(bpy.data.images), flush=True)
scaled=0
for img in list(bpy.data.images):
    try:
        w,h=img.size
        if w>1024 or h>1024:
            nw=int(w*1024/max(w,h)); nh=int(h*1024/max(w,h)); img.scale(nw,nh); scaled+=1
    except Exception as e:
        print("SCALE_SKIP", img.name, e, flush=True)
print("SCALED", scaled, flush=True)
sc=bpy.context.scene
print("CAMERA", sc.camera.name if sc.camera else None, flush=True)
sc.render.engine='CYCLES'; sc.cycles.samples=8; sc.cycles.device='CPU'; sc.render.resolution_x=480; sc.render.resolution_y=480
sc.render.image_settings.file_format='PNG'
sc.render.filepath="/home/hatch/workspace/live-menu-fixed-demo/work/laezel_textured.png"
bpy.ops.render.render(write_still=True)
print("LAEZEL_RENDER_DONE", flush=True)
