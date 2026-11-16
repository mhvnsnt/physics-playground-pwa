import bpy
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/real-model-demo-v2/_laezel/Lae'zel.blend")
print("IMAGES_TOTAL", len(bpy.data.images), flush=True)
for im in bpy.data.images:
    info = {"name": im.name, "source": im.source, "packed": bool(im.packed_file),
            "size": list(im.size), "has_data": im.has_data, "filepath": im.filepath}
    if im.source == 'TILED':
        tiles = []
        for t in im.tiles:
            tiles.append({"number": t.number, "label": t.label, "has_image": bool(t.image) if hasattr(t, 'image') else None})
        info["tiles"] = tiles
    print("IMG", info, flush=True)
print("UDIM_DIAG_DONE", flush=True)
