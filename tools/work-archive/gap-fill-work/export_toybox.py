# Gap-fill Toybox phone GLBs — ONE Blender process, items processed SEQUENTIALLY.
# Originals untouched: each .blend is copied to the work dir and only the copy is opened.
# Proven Blender-first export settings (blender-first-work/REPORT.md):
#   export_format GLB, export_materials EXPORT, export_image_format AUTO,
#   export_texcoords True, export_normals True, export_tangents False,
#   export_apply False, export_yup True, NO Draco/meshopt.
# Static props: export_animations False unless the source has actions.
import bpy, os, sys, shutil, json, traceback

SRC_DIR = "/home/hatch/workspace/browser_downloads/sess-1547372171"
WORK = "/home/hatch/workspace/gap-fill-work/work/toybox"
STAGE = "/home/hatch/workspace/gap-fill-work/blender-exports/stage"
os.makedirs(WORK, exist_ok=True)
os.makedirs(STAGE, exist_ok=True)

# (stage name, original filename) — verified against the download set on disk.
ITEMS = [
    ("BaseballBat", "browser-download-20261104T021603.750672365Z-61-BaseballBatBall_D5NUc1s.blend"),
    ("BenWa", "browser-download-20261104T021423.851346275Z-60-BenWaBalls_V1.0.0.blend"),
    ("CokeBottle", "browser-download-20261104T021810.399205495Z-62-CokeBottle_V1.0.0.blend"),
    ("CokeCan", "browser-download-20261104T021954.453146819Z-63-CokeCan_1_0_0.blend"),
    ("Corncob", "browser-download-20261104T022139.561410630Z-64-Corncob_V1_0_2.blend"),
    ("DoggyDong", "browser-download-20261104T015007.164658960Z-48-DoggyDong_V1_0_1.blend"),
    ("DoubleEnder", "browser-download-20261104T022258.294189728Z-65-DoubleEnder_1_0_0.blend"),
    ("FloorDildo", "browser-download-20261104T022406.451923929Z-66-FloorDildo_V1_0_1.blend"),
    ("HairBrush", "browser-download-20261104T022527.052606039Z-67-Brush_V1.0.0.blend"),
    ("HorseDilder", "browser-download-20261104T022644.152498085Z-68-HorseDilder_V1_0_0.blend"),
    ("LubeTube", "browser-download-20261104T022800.087592263Z-69-LubeTube_V1_0_0.blend"),
    ("MagicWand", "browser-download-20261104T023107.052764590Z-70-MagicWand_1_0_1.blend"),
    ("Sharpie", "browser-download-20261104T023243.756957326Z-71-Sharpie_V1_0_0.blend"),
]

log = open("/home/hatch/workspace/gap-fill-work/work/toybox_export.log", "w")
def L(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    log.write(s + "\n"); log.flush()

results = []
for name, fname in ITEMS:
    src = os.path.join(SRC_DIR, fname)
    try:
        if not os.path.exists(src):
            L(f"RESULT {name} MISSING-ORIGINAL {fname}")
            results.append({"item": name, "source": fname, "status": "MISSING-ORIGINAL"})
            continue
        work_blend = os.path.join(WORK, name + "_work.blend")
        shutil.copyfile(src, work_blend)
        bpy.ops.wm.open_mainfile(filepath=work_blend)
        # Working-copy cleanup only: drop rig widgets, cameras, lights (phone GLB = geometry).
        removed = []
        for ob in list(bpy.data.objects):
            if ob.name.startswith("WGT-") or ob.name.startswith("WDGT") or ob.type in ("CAMERA", "LIGHT"):
                removed.append(ob.name)
                bpy.data.objects.remove(ob, do_unlink=True)
        meshes = [o for o in bpy.data.objects if o.type == "MESH"]
        mats = {}
        for m in bpy.data.materials:
            imgs = []
            if m.use_nodes and m.node_tree:
                for n in m.node_tree.nodes:
                    if n.type == "TEX_IMAGE" and n.image is not None:
                        imgs.append(n.image.name)
            mats[m.name] = imgs
        actions = [a.name for a in bpy.data.actions]
        L(f"ITEM {name} src={fname} src_bytes={os.path.getsize(src)} "
          f"meshes={[o.name for o in meshes]} removed={removed} "
          f"materials={mats} actions={actions} images={[i.name for i in bpy.data.images]}")
        out = os.path.join(STAGE, name + "_phone.glb")
        has_anim = len(actions) > 0
        bpy.ops.export_scene.gltf(
            filepath=out, export_format="GLB", export_materials="EXPORT",
            export_image_format="AUTO", export_texcoords=True,
            export_normals=True, export_tangents=False, export_apply=False,
            export_yup=True, export_animations=has_anim,
            export_force_sampling=has_anim, export_frame_range=has_anim)
        L(f"RESULT {name} EXPORTED bytes={os.path.getsize(out)}")
        results.append({"item": name, "source": fname,
                        "source_bytes": os.path.getsize(src), "status": "EXPORTED",
                        "meshes": [o.name for o in meshes], "materials": mats,
                        "actions": actions, "out_bytes": os.path.getsize(out)})
    except Exception:
        L(f"RESULT {name} FAILED")
        L(traceback.format_exc())
        results.append({"item": name, "source": fname, "status": "FAILED",
                        "error": traceback.format_exc()[-2000:]})

with open("/home/hatch/workspace/gap-fill-work/work/toybox_export.json", "w") as f:
    json.dump(results, f, indent=1)
L("DONE")
