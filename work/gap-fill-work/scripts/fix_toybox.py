# Toybox fix pass — ONE Blender process, items SEQUENTIALLY, working copies only.
# Fixes proven by inspection (see REPORT):
#  Sharpie: WGT.* widget meshes leaked into v1 GLB (prefix rule missed "WGT.");
#           Sharpie_Grip texture lost (surface was a node GROUP, image unlinked).
#  DoggyDong: rubber texture lost (surface was a node GROUP, not Principled).
#  CokeBottle: MetalLid image node existed but was unlinked from Principled.
#  FloorDildo: DeformTest action unassigned; assign ONLY if exactly one
#           armature owns the FK-Bone bones it animates.
# Material fixes follow the Blender-first rule: the texture must reach a
# Principled BSDF Base Color for the glTF exporter to ship it. Originals
# untouched: fresh copies from the download set are made first.
import bpy, os, shutil, json, traceback

SRC_DIR = "/home/hatch/workspace/browser_downloads/sess-1547372171"
WORK = "/home/hatch/workspace/gap-fill-work/work/toybox"
STAGE = "/home/hatch/workspace/gap-fill-work/blender-exports/stage"
log = open("/home/hatch/workspace/gap-fill-work/work/toybox_fix.log", "w")
def L(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); log.write(s + "\n"); log.flush()

def principled_link(mat, image_name):
    """Link an existing TEX_IMAGE node's Color to a Principled Base Color
    feeding Material Output. Returns what was done."""
    nt = mat.node_tree
    img_node = None
    for n in nt.nodes:
        if n.type == "TEX_IMAGE" and n.image is not None and n.image.name == image_name:
            img_node = n; break
    if img_node is None:
        return f"NO-IMAGE-NODE {image_name}"
    out = None
    for n in nt.nodes:
        if n.type == "OUTPUT_MATERIAL":
            out = n; break
    princ = None
    for n in nt.nodes:
        if n.type == "BSDF_PRINCIPLED":
            princ = n; break
    if princ is None:
        princ = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(img_node.outputs["Color"], princ.inputs["Base Color"])
    nt.links.new(princ.outputs["BSDF"], out.inputs["Surface"])
    return f"LINKED {image_name} -> Principled Base Color (mat {mat.name})"

def clean_widgets():
    removed = []
    for ob in list(bpy.data.objects):
        if ob.name.startswith("WGT") or ob.name.startswith("WDGT") or ob.type in ("CAMERA", "LIGHT"):
            removed.append(ob.name)
            bpy.data.objects.remove(ob, do_unlink=True)
    return removed

def export(out, has_anim):
    bpy.ops.export_scene.gltf(
        filepath=out, export_format="GLB", export_materials="EXPORT",
        export_image_format="AUTO", export_texcoords=True,
        export_normals=True, export_tangents=False, export_apply=False,
        export_yup=True, export_animations=has_anim,
        export_force_sampling=has_anim, export_frame_range=has_anim)

# --- Sharpie ---
try:
    shutil.copyfile(os.path.join(SRC_DIR, "browser-download-20261104T023243.756957326Z-71-Sharpie_V1_0_0.blend"),
                    os.path.join(WORK, "Sharpie_work.blend"))
    bpy.ops.wm.open_mainfile(filepath=os.path.join(WORK, "Sharpie_work.blend"))
    L("Sharpie removed:", clean_widgets())
    L("Sharpie grip:", principled_link(bpy.data.materials["Sharpie_Grip"], "SharpieBodyBake"))
    out = os.path.join(STAGE, "Sharpie_phone.glb")
    export(out, False)
    L("Sharpie RE-EXPORTED bytes:", os.path.getsize(out))
except Exception:
    L("Sharpie FIX FAILED"); L(traceback.format_exc())

# --- DoggyDong ---
try:
    shutil.copyfile(os.path.join(SRC_DIR, "browser-download-20261104T015007.164658960Z-48-DoggyDong_V1_0_1.blend"),
                    os.path.join(WORK, "DoggyDong_work.blend"))
    bpy.ops.wm.open_mainfile(filepath=os.path.join(WORK, "DoggyDong_work.blend"))
    L("DoggyDong removed:", clean_widgets())
    L("DoggyDong rubber:", principled_link(bpy.data.materials["rubber"], "DoggyDong.Diffuse"))
    out = os.path.join(STAGE, "DoggyDong_phone.glb")
    export(out, False)
    L("DoggyDong RE-EXPORTED bytes:", os.path.getsize(out))
except Exception:
    L("DoggyDong FIX FAILED"); L(traceback.format_exc())

# --- CokeBottle ---
try:
    shutil.copyfile(os.path.join(SRC_DIR, "browser-download-20261104T021810.399205495Z-62-CokeBottle_V1.0.0.blend"),
                    os.path.join(WORK, "CokeBottle_work.blend"))
    bpy.ops.wm.open_mainfile(filepath=os.path.join(WORK, "CokeBottle_work.blend"))
    L("CokeBottle removed:", clean_widgets())
    L("CokeBottle MetalLid:", principled_link(bpy.data.materials["MetalLid"], "CokeTexture2K.png"))
    out = os.path.join(STAGE, "CokeBottle_phone.glb")
    export(out, False)
    L("CokeBottle RE-EXPORTED bytes:", os.path.getsize(out))
except Exception:
    L("CokeBottle FIX FAILED"); L(traceback.format_exc())

# --- FloorDildo ---
try:
    shutil.copyfile(os.path.join(SRC_DIR, "browser-download-20261104T022406.451923929Z-66-FloorDildo_V1_0_1.blend"),
                    os.path.join(WORK, "FloorDildo_work.blend"))
    bpy.ops.wm.open_mainfile(filepath=os.path.join(WORK, "FloorDildo_work.blend"))
    L("FloorDildo removed:", clean_widgets())
    act = bpy.data.actions.get("RIG.DeformTest.RIG-Armature.CloudFK")
    owners = []
    for ob in bpy.data.objects:
        if ob.type == "ARMATURE" and any(b.name == "FK-Bone" for b in ob.data.bones):
            owners.append(ob.name)
    L("FloorDildo FK-Bone owners:", owners)
    has_anim = False
    if act is not None and len(owners) == 1:
        rig = bpy.data.objects[owners[0]]
        if rig.animation_data is None:
            rig.animation_data_create()
        rig.animation_data.action = act
        has_anim = True
        L("FloorDildo action assigned to:", owners[0])
    else:
        L("FloorDildo action NOT assigned (ambiguous or missing owner)")
    out = os.path.join(STAGE, "FloorDildo_phone.glb")
    export(out, has_anim)
    L("FloorDildo RE-EXPORTED bytes:", os.path.getsize(out), "has_anim:", has_anim)
except Exception:
    L("FloorDildo FIX FAILED"); L(traceback.format_exc())

L("FIX_DONE")
