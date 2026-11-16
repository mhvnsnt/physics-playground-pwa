import bpy, os, sys
# args after -- : out_path morph(0/1) meshopt(0/1) draco(0/1)
argv=sys.argv[sys.argv.index("--")+1:]
OUT=argv[0]; MORPH=argv[1]=="1"; MESHOPT=argv[2]=="1"; DRACO=argv[3]=="1"
SRC="/home/hatch/workspace/real-model-demo-v2/_kiriko/Kiriko blacked/Kiriko Blacked.blend"
TEX="/home/hatch/workspace/kiriko-phone-local/phone_textures"
bpy.ops.wm.open_mainfile(filepath=SRC)
def img(name):
    p=os.path.join(TEX,name)
    # reuse if already loaded with same path
    for im in bpy.data.images:
        if im.filepath==p or os.path.basename(im.filepath)==name: return im
    return bpy.data.images.load(p, check_existing=True)
def make(name, color=None, normal=None, alpha_img=None, rough=0.6, metallic=0.0, blend=None, cutoff=None, base_rgb=None):
    mat=bpy.data.materials.new(name="PHONE_"+name)
    mat.use_nodes=True
    nt=mat.node_tree; nt.nodes.clear()
    bsdf=nt.nodes.new('ShaderNodeBsdfPrincipled')
    out=nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
    bsdf.inputs['Roughness'].default_value=rough
    bsdf.inputs['Metallic'].default_value=metallic
    if base_rgb is not None:
        bsdf.inputs['Base Color'].default_value=base_rgb
    if color:
        n=nt.nodes.new('ShaderNodeTexImage'); n.image=img(color); n.image.colorspace_settings.name='sRGB'
        nt.links.new(n.outputs['Color'], bsdf.inputs['Base Color'])
        if alpha_img=="SAME":
            nt.links.new(n.outputs['Alpha'], bsdf.inputs['Alpha'])
    if normal:
        n=nt.nodes.new('ShaderNodeTexImage'); n.image=img(normal); n.image.colorspace_settings.name='Non-Color'
        nm=nt.nodes.new('ShaderNodeNormalMap')
        nt.links.new(n.outputs['Color'], nm.inputs['Color'])
        nt.links.new(nm.outputs['Normal'], bsdf.inputs['Normal'])
    if blend:
        try: mat.blend_method=blend
        except Exception as e: print("blend set fail", name, e)
    if cutoff is not None:
        try: mat.alpha_threshold=cutoff
        except Exception as e: print("cutoff fail", name, e)
    return mat
M={}
def reg(orig, **kw): M[orig]=make(orig, **kw)
reg("Torso-5", color="body_D.jpg", rough=0.6)
reg("Face-3", color="face_D.jpg", rough=0.6)
reg("Lips-3", color="face_D.jpg", rough=0.5)
reg("Teeth-3", color="mouth_D.jpg", rough=0.4)
reg("Ears-3", color="face_D.jpg", rough=0.6)
reg("Legs-3", color="legs_D.jpg", rough=0.6)
reg("EyeSocket-3", color="face_D.jpg", rough=0.6)
reg("Mouth-3", color="mouth_D.jpg", rough=0.4)
reg("Arms-4", color="arms_D.jpg", rough=0.6)
reg("Pupils-3", color="eyes_D.jpg", normal="eyes_N.png", rough=0.3)
reg("EyeMoisture-4", rough=0.05, blend='BLEND', base_rgb=(1,1,1,0.25))
reg("Fingernails-3", color="arms_D.jpg", rough=0.4)
reg("Cornea-3", rough=0.05, blend='BLEND', base_rgb=(1,1,1,0.2))
reg("Irises-3", color="eyes_D.jpg", normal="eyes_N.png", rough=0.3)
reg("Sclera-3", color="eyes_D.jpg", rough=0.3)
reg("Toenails-3", color="legs_D.jpg", rough=0.4)
reg("Torso-6", color="body_D.jpg", rough=0.6)
reg("Gen-1", color="body_D.jpg", rough=0.6)
reg("AP_Anus-1", color="body_D.jpg", rough=0.6)
reg("Torso-8", color="body_D.jpg", rough=0.6)
reg("Arms-6", color="arms_D.jpg", rough=0.6)
reg("Main-1", color="hair_D.jpg", normal="hair_N.png", rough=0.5)
reg("Bow-1", color="base_D.jpg", normal="base_N.png", rough=0.5)
reg("HairA-1", color="hairA_RGBA.png", normal="hair_N.png", alpha_img="SAME", rough=0.5, blend='HASHED', cutoff=0.5)
reg("HairB-1", color="hairB_RGBA.png", normal="hair_N.png", alpha_img="SAME", rough=0.5, blend='HASHED', cutoff=0.5)
reg("Layer1-1", rough=0.6, base_rgb=(0.12,0.07,0.04,1.0))
reg("Layer2-1", rough=0.6, base_rgb=(0.12,0.07,0.04,1.0))
reg("EyeMoisture-5", rough=0.05, blend='BLEND', base_rgb=(1,1,1,0.25))
reg("Eyelashes-1", color="eyelashes_D.jpg", rough=0.5)
keep_meshes=["Kiriko Mesh","Kiriko Hair Mesh","Kiriko Eyebrowns Mesh","Genesis 8 Female Eyelashes Mesh"]
missing=[]
for mn in keep_meshes:
    o=bpy.data.objects.get(mn)
    if not o: missing.append(mn); continue
    for i,slot in enumerate(o.data.materials):
        if slot and slot.name in M:
            o.data.materials[i]=M[slot.name]
        elif slot:
            print("UNMAPPED material slot", mn, slot.name)
print("PHONE_MATS", len(M), "missing_meshes", missing)
# FIX: Genesis armature is hidden in the source file (hide=True); the glTF exporter
# skips hidden armatures, which is why the first textured export had 0 skins.
# Unhide it in-memory only (source .blend is never saved).
_arm=bpy.data.objects.get("Kiriko")
if _arm:
    _arm.hide_set(False); _arm.hide_render=False
    print("GENESIS_UNHIDDEN", _arm.hide_get(), _arm.hide_render)
bpy.ops.object.select_all(action='DESELECT')
for name in keep_meshes+["Kiriko"]:
    o=bpy.data.objects.get(name)
    if o: o.select_set(True)
    else: print("SELECT MISSING", name)
print("EXPORTING", OUT, "morph", MORPH, "meshopt", MESHOPT, "draco", DRACO)
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', use_selection=True, export_yup=True, export_apply=False,
    export_texcoords=True, export_normals=True, export_skins=True, export_animations=False,
    export_morph=MORPH, export_morph_normal=MORPH, export_morph_tangent=False,
    export_image_format='AUTO',
    export_meshopt_compression_enable=MESHOPT, export_draco_mesh_compression_enable=DRACO)
print("EXPORTED", OUT, os.path.getsize(OUT) if os.path.exists(OUT) else "NO FILE")
