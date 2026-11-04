import bpy, os, sys
SRC="/home/hatch/workspace/real-model-demo-v2/_kiriko/Kiriko blacked/Kiriko Blacked.blend"
TEX="/home/hatch/workspace/kiriko-phone-local/phone_textures"
OUT="/home/hatch/workspace/kiriko-phone-local/kiriko_phone_textured.usd"
bpy.ops.wm.open_mainfile(filepath=SRC)
def img(name):
    p=os.path.join(TEX,name)
    for im in bpy.data.images:
        if os.path.basename(im.filepath)==name: return im
    return bpy.data.images.load(p, check_existing=True)
def make(name, color=None, normal=None, rough=0.6, blend=None, cutoff=None, base_rgb=None):
    mat=bpy.data.materials.new(name="PHONE_"+name)
    mat.use_nodes=True
    nt=mat.node_tree; nt.nodes.clear()
    bsdf=nt.nodes.new('ShaderNodeBsdfPrincipled')
    out=nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
    bsdf.inputs['Roughness'].default_value=rough
    if base_rgb is not None: bsdf.inputs['Base Color'].default_value=base_rgb
    if color:
        n=nt.nodes.new('ShaderNodeTexImage'); n.image=img(color); n.image.colorspace_settings.name='sRGB'
        nt.links.new(n.outputs['Color'], bsdf.inputs['Base Color'])
        if name in ("HairA-1","HairB-1"): nt.links.new(n.outputs['Alpha'], bsdf.inputs['Alpha'])
    if normal:
        n=nt.nodes.new('ShaderNodeTexImage'); n.image=img(normal); n.image.colorspace_settings.name='Non-Color'
        nm=nt.nodes.new('ShaderNodeNormalMap')
        nt.links.new(n.outputs['Color'], nm.inputs['Color']); nt.links.new(nm.outputs['Normal'], bsdf.inputs['Normal'])
    if blend:
        try: mat.blend_method=blend
        except Exception: pass
    if cutoff is not None:
        try: mat.alpha_threshold=cutoff
        except Exception: pass
    return mat
M={}
def reg(o,**kw): M[o]=make(o,**kw)
for o,kw in [("Torso-5",dict(color="body_D.jpg")),("Face-3",dict(color="face_D.jpg")),("Lips-3",dict(color="face_D.jpg",rough=0.5)),("Teeth-3",dict(color="mouth_D.jpg",rough=0.4)),("Ears-3",dict(color="face_D.jpg")),("Legs-3",dict(color="legs_D.jpg")),("EyeSocket-3",dict(color="face_D.jpg")),("Mouth-3",dict(color="mouth_D.jpg",rough=0.4)),("Arms-4",dict(color="arms_D.jpg")),("Pupils-3",dict(color="eyes_D.jpg",normal="eyes_N.png",rough=0.3)),("EyeMoisture-4",dict(rough=0.05,blend='BLEND',base_rgb=(1,1,1,0.25))),("Fingernails-3",dict(color="arms_D.jpg",rough=0.4)),("Cornea-3",dict(rough=0.05,blend='BLEND',base_rgb=(1,1,1,0.2))),("Irises-3",dict(color="eyes_D.jpg",normal="eyes_N.png",rough=0.3)),("Sclera-3",dict(color="eyes_D.jpg",rough=0.3)),("Toenails-3",dict(color="legs_D.jpg",rough=0.4)),("Torso-6",dict(color="body_D.jpg")),("Gen-1",dict(color="body_D.jpg")),("AP_Anus-1",dict(color="body_D.jpg")),("Torso-8",dict(color="body_D.jpg")),("Arms-6",dict(color="arms_D.jpg")),("Main-1",dict(color="hair_D.jpg",normal="hair_N.png",rough=0.5)),("Bow-1",dict(color="base_D.jpg",normal="base_N.png",rough=0.5)),("HairA-1",dict(color="hairA_RGBA.png",normal="hair_N.png",rough=0.5,blend='HASHED',cutoff=0.5)),("HairB-1",dict(color="hairB_RGBA.png",normal="hair_N.png",rough=0.5,blend='HASHED',cutoff=0.5)),("Layer1-1",dict(base_rgb=(0.12,0.07,0.04,1.0))),("Layer2-1",dict(base_rgb=(0.12,0.07,0.04,1.0))),("EyeMoisture-5",dict(rough=0.05,blend='BLEND',base_rgb=(1,1,1,0.25))),("Eyelashes-1",dict(color="eyelashes_D.jpg",rough=0.5))]:
    reg(o,**kw)
for mn in ["Kiriko Mesh","Kiriko Hair Mesh","Kiriko Eyebrowns Mesh","Genesis 8 Female Eyelashes Mesh"]:
    o=bpy.data.objects[mn]
    for i,slot in enumerate(o.data.materials):
        if slot and slot.name in M: o.data.materials[i]=M[slot.name]
arm=bpy.data.objects["Kiriko"]; arm.hide_set(False); arm.hide_render=False
bpy.ops.object.select_all(action='DESELECT')
for n in ["Kiriko Mesh","Kiriko Hair Mesh","Kiriko Eyebrowns Mesh","Genesis 8 Female Eyelashes Mesh","Kiriko"]:
    bpy.data.objects[n].select_set(True)
print("USD_EXPORTING", OUT)
try:
    bpy.ops.wm.usd_export(filepath=OUT, selected_objects_only=True, export_animation=False, export_materials=True, export_armatures=True, export_shapekeys=False, export_uvmaps=True, export_normals=True, generate_preview_surface=True, export_textures_mode='PACK', relative_paths=True)
    print("USD_EXPORT_OK")
except Exception as e:
    print("USD_EXPORT_FAIL", type(e).__name__, e)
    # fallback: default texture mode
    try:
        bpy.ops.wm.usd_export(filepath=OUT, selected_objects_only=True, export_animation=False, export_materials=True, export_armatures=True, export_shapekeys=False, export_uvmaps=True, export_normals=True, generate_preview_surface=True)
        print("USD_EXPORT_OK_FALLBACK")
    except Exception as e2:
        print("USD_EXPORT_FAIL2", type(e2).__name__, e2)
import glob
for f in sorted(glob.glob("/home/hatch/workspace/kiriko-phone-local/kiriko_phone_textured.usd*")):
    print("USD_FILE", f, os.path.getsize(f))
print("USD_DIR", sorted(glob.glob("/home/hatch/workspace/kiriko-phone-local/*usd*")), sorted(glob.glob("/home/hatch/workspace/kiriko-phone-local/textures*")))
