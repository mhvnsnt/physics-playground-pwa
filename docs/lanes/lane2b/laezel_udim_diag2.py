# Lightweight: read ONLY metadata (name/source/filepath/packed flag + tile numbers/labels).
# NEVER touch .size or .has_data here: those load 4096px pixel buffers and OOM this VM.
import bpy, json
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/real-model-demo-v2/_laezel/Lae'zel.blend")
out = []
for im in bpy.data.images:
    d = {"name": im.name, "source": im.source, "packed": bool(im.packed_file), "filepath": im.filepath}
    if im.source == 'TILED':
        d["tiles"] = [{"number": t.number, "label": t.label} for t in im.tiles]
    out.append(d)
    print("IMG", d, flush=True)
json.dump(out, open("/home/hatch/workspace/lane2b-work/laezel_udim_diag2.json", "w"), indent=1)
print("UDIM2_DONE", len(out), flush=True)
