"""Pack ALL textures into the v4an blend (Blender File > External Data >
Pack Resources), verify, and save as the packed v4an (overwriting the
unpacked v4an — v4an is this fix's new file; v3an is never touched).
Verification: every image packed, zero external absolute paths remaining,
and the blend still opens. The f63 spot render WITHOUT --tex-dir is the
final proof (run separately with render_spot_anus.py, no --tex-dir).
Run: blender -t 2 --background <v4an-unpacked.blend> --python pack_textures_v4an.py
"""
import bpy, json, os

SRC = "/home/hatch/workspace/models-do-top15/out/v151-kiriko-v4an.blend"
OUT = "/home/hatch/workspace/kimiko-v151-fix/pack_v4an.json"
TEX_DIRS = ["/home/hatch/workspace/real-model-demo-v2/_kiriko/Kiriko blacked/textures"]

# RELINK FIRST: the blend's images point at absolute
# /home/hatch/workspace/all-models-fix/kiriko/textures/... paths that do
# not exist on this machine (the real files live in TEX_DIRS). pack_all
# can only pack a file it can find, so relink by basename first —
# exactly the render scripts' relink. Without this, pack_all reports
# "Unable to pack file, source path ... not found" for those images.
def relink():
    found, missing = [], []
    for im in bpy.data.images:
        if im.has_data or not im.filepath:
            continue
        base = os.path.basename(im.filepath)
        for d in TEX_DIRS:
            cand = os.path.join(d, base)
            if os.path.isfile(cand):
                im.filepath = cand
                found.append(base)
                break
        else:
            missing.append(base)
    return found, missing

found, missing = relink()
print(f"RELINKED {len(found)} images, still missing {len(missing)}: {missing[:5]}", flush=True)
rep = {"source": SRC}

# count images before
imgs_before = [(im.name, im.filepath, bool(im.packed_file)) for im in bpy.data.images]
rep["images_before"] = len(imgs_before)
rep["packed_before"] = sum(1 for _, _, p in imgs_before if p)
rep["external_before"] = [n for n, fp, p in imgs_before if fp and fp.startswith("/") and not p]
print(f"IMAGES: {len(imgs_before)} total, {rep['packed_before']} already packed, "
      f"{len(rep['external_before'])} external absolute paths")

# pack everything
bpy.ops.file.pack_all()
bpy.context.view_layer.update()

# verify
def _packed_size(im):
    try:
        pf = im.packed_file
        if pf is None:
            return 0
        return len(pf.data)
    except Exception:
        return 0

imgs_after = [(im.name, im.filepath, bool(im.packed_file), _packed_size(im))
              for im in bpy.data.images]
rep["images_after"] = len(imgs_after)
rep["packed_after"] = sum(1 for _, _, p, _ in imgs_after if p)
rep["unpacked_after"] = [n for n, fp, p, _ in imgs_after if not p]
rep["external_absolute_remaining"] = [n for n, fp, p, _ in imgs_after
                                      if fp and fp.startswith("/")]
rep["packed_bytes_total"] = sum(s for _, _, _, s in imgs_after)
print(f"AFTER PACK: {rep['packed_after']}/{rep['images_after']} packed, "
      f"unpacked: {rep['unpacked_after']}, "
      f"external absolute remaining: {rep['external_absolute_remaining']}, "
      f"packed bytes: {rep['packed_bytes_total']}")

# save (overwrite v4an with the packed version)
bpy.ops.wm.save_as_mainfile(filepath=SRC)
rep["saved"] = SRC
rep["size_bytes"] = os.path.getsize(SRC)
with open(OUT, "w") as f:
    json.dump(rep, f, indent=1)
print("PACK DONE ->", SRC, "size:", rep["size_bytes"])
print(json.dumps(rep, indent=1))
