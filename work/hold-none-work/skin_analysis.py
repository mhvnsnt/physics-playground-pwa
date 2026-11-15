import bpy, sys, json, os

def clear():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    for coll in (bpy.data.meshes, bpy.data.armatures, bpy.data.actions,
                 bpy.data.images, bpy.data.materials):
        for x in list(coll):
            try:
                coll.remove(x)
            except Exception:
                pass

outdir = "/home/hatch/workspace/hold-none-work/skin-analysis"
os.makedirs(outdir, exist_ok=True)
report = {}
for label, path in (("scarlett", "/home/hatch/workspace/hold-none-work/src/Scarlett.glb"),
                    ("madelyn", "/home/hatch/workspace/hold-none-work/src/Madelyn.glb")):
    clear()
    bpy.ops.import_scene.gltf(filepath=path)
    entries = []
    for im in bpy.data.images:
        try:
            w, h = im.size[0], im.size[1]
            px = list(im.pixels[:]) if im.has_data else []
            n = len(px) // 4 if px else 0
            if n:
                # sample every 37th pixel for speed
                samp = px[0::37 * 4]
                rs = samp[0::4]; gs = samp[1::4]; bs = samp[2::4]; als = samp[3::4]
                m = len(rs)
                mean = (sum(rs) / m, sum(gs) / m, sum(bs) / m, sum(als) / m)
                # unique-ish: min/max
                mn = (min(rs), min(gs), min(bs)); mx = (max(rs), max(gs), max(bs))
                uniform = (mn == mx)
            else:
                mean = None; mn = None; mx = None; uniform = None
        except Exception as e:
            w = h = 0; mean = str(e); mn = mx = None; uniform = None
        safe = "".join(c if c.isalnum() or c in "._-" else "_" for c in im.name)[:60]
        png = os.path.join(outdir, f"{label}_{safe}.png")
        try:
            im.filepath_raw = png
            im.file_format = 'PNG'
            im.save()
            saved = os.path.getsize(png) if os.path.exists(png) else 0
        except Exception as e:
            saved = f"ERR {e}"
        entries.append({"name": im.name, "size": [w, h], "mean_rgba_sampled": mean,
                        "min_rgb": mn, "max_rgb": mx, "uniform_color": uniform,
                        "users": im.users, "saved_png_bytes": saved})
        print("IMG", label, im.name, [w, h], "mean", mean, "uniform", uniform)
    report[label] = entries
with open(os.path.join(outdir, "report.json"), "w") as f:
    json.dump(report, f, indent=2, default=str)
print("SKIN_ANALYSIS_DONE")
