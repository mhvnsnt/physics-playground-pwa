# Lae'zel FEMALE textured phone GLB — from the working copy of the female blend.
# Keep-set decided from lean inspect evidence (work/laezel_lean.json):
#  INCLUDE (female character, her own blend, no FUTA content, no substitutions):
#   "BG3 Female Rig" (417-bone rig), "BG3 Female" (body), "BG3 Eye Moisture",
#   "Lae'zel Hair Rig", "HAIR_GTY_F_Laezel_Mesh", "HAIR_GTY_F_Laezel_Accessories_Mesh"
#  EXCLUDE (recorded, not lost — originals untouched):
#   Clothing Rig + underwear/pants/footwear meshes (outfit pieces; the landed
#   phone model is the bare base, as the prior file was),
#   all *.Shape bone-shape widgets, curves, Camera 1, lights.
# Textures at FULL size (export_image_format AUTO, no downscale, no textures1024).
# Morphs: export_morph=False for this phone export (v4). The body mesh
# carries 237 shape keys; expanding them across ~40 UDIM-split primitives
# OOM-killed the v3 export (exit 137) at 'Splitting UDIM tiles'. Morphs are
# NOT silently dropped: they are recorded as owed in REPORT.md, and a
# full-morph retry belongs in a quiet window. Textures stay FULL size.
# Animation: the full clip "BG3 Female Rig.001|Scene", frames 1-501 at 30 fps
# (per wiring notes + the motion-fix direction: full clip, not the 1-150 excerpt).
# Memory: the full inspect OOM'd (exit 137) iterating ALL materials/images, so
# this script removes non-keep objects + purges orphans FIRST, then exports,
# and logs only image names (never image pixel/size queries before export).
import bpy, os, json, traceback

SRC = "/home/hatch/workspace/gap-fill-work/work/laezel/Lae'zel.blend"
OUT = "/home/hatch/workspace/gap-fill-work/blender-exports/stage/Laezel_textured_phone.glb"
KEEP = {"BG3 Female Rig", "BG3 Female", "BG3 Eye Moisture",
        "Lae'zel Hair Rig", "HAIR_GTY_F_Laezel_Mesh", "HAIR_GTY_F_Laezel_Accessories_Mesh"}
log = open("/home/hatch/workspace/gap-fill-work/work/laezel_export4.log", "w")
def L(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); log.write(s + "\n"); log.flush()

try:
    bpy.ops.wm.open_mainfile(filepath=SRC)
    L("loaded:", SRC, "objects:", len(bpy.data.objects))
    removed = []
    for ob in list(bpy.data.objects):
        if ob.name not in KEEP:
            removed.append((ob.name, ob.type))
            bpy.data.objects.remove(ob, do_unlink=True)
    L("removed:", len(removed), removed)
    # Purge orphans so removed meshes/materials/images actually free memory.
    try:
        for _ in range(3):
            bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    except Exception as e:
        L("orphan purge note:", e)
    L("kept meshes:", [(o.name, len(o.data.vertices) if o.type == "MESH" else None) for o in bpy.data.objects if o.type == "MESH"])
    L("kept armatures:", [(o.name, len(o.data.bones)) for o in bpy.data.objects if o.type == "ARMATURE"])
    for o in bpy.data.objects:
        if o.type == "MESH" and o.data.shape_keys:
            L("shape keys:", o.name, len(o.data.shape_keys.key_blocks))
    # Material -> image NAME audit only (no pixel/size access).
    mats = {}
    for m in bpy.data.materials:
        imgs = []
        if m.node_tree:
            for n in m.node_tree.nodes:
                if n.type == "TEX_IMAGE" and n.image is not None:
                    imgs.append(n.image.name)
        mats[m.name] = imgs
    L("materials:", json.dumps(mats))
    L("image names:", [i.name for i in bpy.data.images])

    # ---- RELINK pass (v3): the glTF exporter loads UDIM tiles FROM DISK
    # even when the tiled image is packed ("unhappy UDIM" path), so packed
    # TILED images must ALSO be repointed. v2 wrongly skipped all packed
    # images, which is why GTY_1001 still failed. Packed FILE images are
    # left alone (exporter encodes them from packed data). Unpacked FILE
    # images missing from disk are logged, not guessed.
    import glob as _glob
    TEXDIR = "/home/hatch/workspace/gap-fill-work/work/laezel/textures"
    _by_base = {}
    for _p in _glob.glob(TEXDIR + "/*"):
        _by_base.setdefault(os.path.basename(_p), _p)
    relinked, missing = [], []
    for img in bpy.data.images:
        fp = img.filepath or ""
        if not fp:
            continue
        if img.source == "TILED":
            base = os.path.basename(fp)
            tiles = [base.replace("<UDIM>", t) for t in ("1001", "1002", "1003", "1004")]
            have = [t for t in tiles if t in _by_base]
            img.filepath = "//textures/" + base
            relinked.append((img.name, base, f"tiles on disk: {have}"))
            continue
        if img.packed_file:
            continue
        if os.path.exists(bpy.path.abspath(fp)):
            continue
        base = os.path.basename(fp)
        if base in _by_base:
            img.filepath = "//textures/" + base
            relinked.append((img.name, base, "//textures/"))
        else:
            missing.append((img.name, base, "no such basename in textures/"))
    L("relinked:", json.dumps(relinked))
    L("missing-after-relink:", json.dumps(missing))
    rig = bpy.data.objects.get("BG3 Female Rig")
    act = bpy.data.actions.get("BG3 Female Rig.001|Scene")
    L("rig:", rig.name if rig else None, "action:", act.name if act else None)
    if rig is not None and act is not None:
        if rig.animation_data is None:
            rig.animation_data_create()
        rig.animation_data.action = act
        L("action assigned to rig")
    bpy.context.scene.frame_start = 1
    bpy.context.scene.frame_end = 501
    bpy.context.scene.render.fps = 30
    bpy.ops.export_scene.gltf(
        filepath=OUT, export_format="GLB", export_materials="EXPORT",
        export_image_format="AUTO", export_texcoords=True,
        export_normals=True, export_tangents=False, export_apply=False,
        export_yup=True, export_animations=True, export_force_sampling=True,
        export_frame_range=True, export_morph=False)
    L("EXPORTED bytes:", os.path.getsize(OUT))
except Exception:
    L("FAILED"); L(traceback.format_exc())
L("DONE")
