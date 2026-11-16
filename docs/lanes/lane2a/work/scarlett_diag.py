import bpy, json, math
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath="/home/hatch/workspace/hold-none-work/src/Scarlett.glb")
body=None; arm=None
for o in bpy.data.objects:
    if o.type=='ARMATURE': arm=o
    if o.type=='MESH' and o.name.strip()=='Scarlett': body=o
print("ARM", arm.name, "bones", len(arm.data.bones), "scale", list(arm.scale))
print("BODY verts", len(body.data.vertices), "polys", len(body.data.polygons))
# all shapekey values on all meshes
for o in bpy.data.objects:
    if o.type=='MESH' and o.data.shape_keys:
        print("SKMESH", o.name, [(kb.name, round(kb.value,3)) for kb in o.data.shape_keys.key_blocks])
# depsgraph evaluation helper
def eval_verts(obj):
    dg=bpy.context.evaluated_depsgraph_get()
    eo=obj.evaluated_get(dg)
    return [v.co.copy() for v in eo.data.vertices]
def width_at(verts, zlo, zhi):
    xs=[v.x for v in verts if zlo<=v.z<=zhi]
    return (max(xs)-min(xs)) if xs else 0.0
def thigh_gap(verts):
    # inner-thigh gap: at z slices, min |x| among verts near front/back centre? Use: verts with z in 0.70..0.95 and |y|<0.10 (mid-depth), min |x| on each side
    left=[-v.x for v in verts if 0.70<=v.z<=0.95 and abs(v.y)<0.12 and v.x<0]
    right=[v.x for v in verts if 0.70<=v.z<=0.95 and abs(v.y)<0.12 and v.x>0]
    return (min(left)+min(right)) if left and right else None
sk=body.data.shape_keys
def setvals(d):
    for kb in sk.key_blocks:
        if kb.name in d: kb.value=d[kb.name]
    bpy.context.view_layer.update()
combos={
 "import_default": None,  # leave as imported
 "fixes_off_others_as_imported": {"JeansFix":0.0,"FlarePantsFix":0.0},
 "all_shapekeys_zero": {kb.name:0.0 for kb in sk.key_blocks if kb.name!='Basis'},
 "jeans_only": {kb.name:0.0 for kb in sk.key_blocks if kb.name!='Basis'},
 "flare_only": {kb.name:0.0 for kb in sk.key_blocks if kb.name!='Basis'},
 "both_fixes_only": {kb.name:0.0 for kb in sk.key_blocks if kb.name!='Basis'},
}
# set jeans_only etc.
combos["jeans_only"]["JeansFix"]=1.0
combos["flare_only"]["FlarePantsFix"]=1.0
combos["both_fixes_only"]["JeansFix"]=1.0; combos["both_fixes_only"]["FlarePantsFix"]=1.0
res={}
# capture import defaults first
res["import_values"]={kb.name:kb.value for kb in sk.key_blocks}
for name, vals in combos.items():
    if vals is not None: setvals(vals)
    else: bpy.context.view_layer.update()
    verts=eval_verts(body)
    zs=[v.z for v in verts]; xs=[v.x for v in verts]
    res[name]={
      "bbox_x":[min(xs),max(xs)], "bbox_z":[min(zs),max(zs)],
      "width_z0.80": width_at(verts,0.78,0.82), "width_z0.90": width_at(verts,0.88,0.92),
      "width_z0.70": width_at(verts,0.68,0.72), "width_z1.00": width_at(verts,0.98,1.02),
      "width_z1.30_chest": width_at(verts,1.28,1.32),
      "thigh_gap_mid": thigh_gap(verts),
      "active_values": {kb.name:kb.value for kb in sk.key_blocks},
    }
    print(name, json.dumps(res[name]))
with open("/home/hatch/workspace/lane2a-work/work/scarlett_diag.json","w") as f: json.dump(res,f,indent=1)
print("WROTE scarlett_diag.json")
