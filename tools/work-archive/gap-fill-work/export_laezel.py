# Lae'zel FEMALE textured phone GLB, from the working copy of the female blend.
# Prior landed GLB was clay because the old script used export_image_format='NONE'.
# This uses the proven settings: EXPORT / AUTO / texcoords / normals, tangents off,
# apply off, yup on. Textures at FULL size — no downscale, no textures1024 folder.
# Keep-set is filled in from inspect_laezel.py evidence (female objects only;
# the FUTA blend is a separate mode and nothing from it is used here).
# KEEP set is passed via env LAEZEL_KEEP (comma-separated object names).
import bpy, os, json, traceback
SRC = "/home/hatch/workspace/gap-fill-work/work/laezel/Lae'zel.blend"
OUT = "/home/hatch/workspace/gap-fill-work/blender-exports/stage/Laezel_textured_phone.glb"
keep = set(x for x in os.environ.get("LAEZEL_KEEP", "").split(",") if x)
assert keep, "LAEZEL_KEEP env var is empty — run inspect first"
log = open("/home/hatch/workspace/gap-fill-work/work/laezel_export.log", "w")
def L(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); log.write(s + "\n"); log.flush()
try:
    bpy.ops.wm.open_mainfile(filepath=SRC)
    removed = []
    for ob in list(bpy.data.objects):
        if ob.name not in keep:
            removed.append(ob.name)
            bpy.data.objects.remove(ob, do_unlink=True)
    L("kept:", sorted(keep))
    L("removed:", removed)
    L("meshes:", [o.name for o in bpy.data.objects if o.type == "MESH"])
    mats = {}
    for m in bpy.data.materials:
        imgs = []
        if m.use_nodes and m.node_tree:
            for n in m.node_tree.nodes:
                if n.type == "TEX_IMAGE" and n.image is not None:
                    imgs.append(n.image.name)
        mats[m.name] = imgs
    L("materials:", json.dumps(mats))
    L("images:", [(i.name, list(i.size), bool(i.packed_file)) for i in bpy.data.images])
    rigs = [o for o in bpy.data.objects if o.type == "ARMATURE"]
    L("armatures:", [(o.name, len(o.data.bones)) for o in rigs])
    L("actions:", [a.name for a in bpy.data.actions])
    # Attach the source action to the rig if present (as the old script did).
    for rig in rigs:
        for act in bpy.data.actions:
            if rig.name in act.name or "Scene" in act.name:
                if rig.animation_data is None:
                    rig.animation_data_create()
                rig.animation_data.action = act
                L("action assigned:", rig.name, act.name)
                break
    bpy.ops.export_scene.gltf(
        filepath=OUT, export_format="GLB", export_materials="EXPORT",
        export_image_format="AUTO", export_texcoords=True,
        export_normals=True, export_tangents=False, export_apply=False,
        export_yup=True, export_animations=True, export_force_sampling=True,
        export_frame_range=True)
    L("EXPORTED bytes:", os.path.getsize(OUT))
except Exception:
    L("FAILED"); L(traceback.format_exc())
L("DONE")
