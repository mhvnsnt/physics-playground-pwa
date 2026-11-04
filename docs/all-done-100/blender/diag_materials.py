import bpy, json, os
path = "/home/hatch/workspace/real-model-demo-v2/_kiriko/Kiriko blacked/Kiriko Blacked.blend"
bpy.ops.wm.open_mainfile(filepath=path)
keep_meshes = ["Kiriko Mesh","Kiriko Hair Mesh","Kiriko Eyebrowns Mesh","Genesis 8 Female Eyelashes Mesh"]
out={"materials":{},"images_total":len(bpy.data.images)}
for mname in keep_meshes:
    o=bpy.data.objects.get(mname)
    if not o: out[mname]="MISSING"; continue
    out[mname]=[]
    for slot in o.data.materials:
        if not slot: out[mname].append(None); continue
        mat=slot
        info={"name":mat.name,"use_nodes":mat.use_nodes,"node_types":{},"output_links":[],"image_nodes":[]}
        if mat.use_nodes and mat.node_tree:
            for n in mat.node_tree.nodes:
                info["node_types"][n.type]=info["node_types"].get(n.type,0)+1
                if n.type=='TEX_IMAGE':
                    try: info["image_nodes"].append({"node":n.name,"image":n.image.name if n.image else None,"filepath":n.image.filepath if n.image else None})
                    except Exception as e: info["image_nodes"].append({"node":n.name,"err":str(e)})
            for l in mat.node_tree.links:
                if l.to_node.type=='OUTPUT_MATERIAL':
                    info["output_links"].append({"from":l.from_node.type,"from_name":l.from_node.name,"socket":l.from_socket.name})
        out[mname].append(info)
        # store summary per material name once
        out["materials"][mat.name]=info
with open("/home/hatch/workspace/all-done-100-work/blender/diag_materials.json","w") as f: json.dump(out,f,indent=2)
print("DIAG_DONE meshes:", {k: (len(v) if isinstance(v,list) else v) for k,v in out.items() if k in keep_meshes})
for name,info in out["materials"].items():
    print(name, "| nodes:", info["node_types"], "| out:", info["output_links"], "| imgs:", [i.get("image") for i in info["image_nodes"]][:4])
