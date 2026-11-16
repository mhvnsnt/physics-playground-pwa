import bpy, json, sys
path = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=path)
out={"file":path,"objects":[],"meshes":{},"images":[],"materials":[],"armatures":{},"actions":[],"collections":[],"world":None}
for o in bpy.data.objects:
    out["objects"].append({"name":o.name,"type":o.type,"hide":o.hide_get(),"hide_render":o.hide_render,"parent":o.parent.name if o.parent else None,"mods":[m.type for m in o.modifiers] if o.type=='MESH' else []})
for m in bpy.data.meshes:
    sk=list(m.shape_keys.key_blocks.keys()) if m.shape_keys else []
    out["meshes"][m.name]={"verts":len(m.vertices),"polys":len(m.polygons),"shapekeys":sk,"n_shapekeys":len(sk),"uv_layers":[u.name for u in m.uv_layers],"vertex_groups":len(m.vertices) and len([g for g in bpy.data.objects if False]) or 0}
    # vertex groups are on objects, not meshes; count via first object using mesh
    vg=set()
    for o in bpy.data.objects:
        if o.type=='MESH' and o.data==m:
            vg.update(g.name for g in o.vertex_groups)
    out["meshes"][m.name]["vertex_groups"]=sorted(vg)
    out["meshes"][m.name]["n_vertex_groups"]=len(vg)
    # materials slots
    mats=[]
    for o in bpy.data.objects:
        if o.type=='MESH' and o.data==m:
            mats=[s.material.name if s.material else None for s in o.material_slots]
    out["meshes"][m.name]["materials"]=mats
for im in bpy.data.images:
    out["images"].append({"name":im.name,"size":(im.size[0],im.size[1]),"packed":bool(im.packed_file),"filepath":im.filepath,"has_data":bool(im.pixels) if im.size[0]*im.size[1]<2000000 else "skip_pixels"})
for mat in bpy.data.materials:
    nodes=[]
    if mat.use_nodes and mat.node_tree:
        for n in mat.node_tree.nodes:
            if n.type=='TEX_IMAGE':
                nodes.append(n.image.name if n.image else None)
    out["materials"].append({"name":mat.name,"use_nodes":mat.use_nodes,"images":nodes})
for a in bpy.data.armatures:
    out["armatures"][a.name]={"bones":len(a.bones)}
for act in bpy.data.actions:
    out["actions"].append(act.name)
for c in bpy.data.collections:
    out["collections"].append({"name":c.name,"objects":[o.name for o in c.objects]})
print("JSONOUT:"+json.dumps(out,indent=1))
