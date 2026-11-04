import bpy, json
path = "/home/hatch/workspace/real-model-demo-v2/_kiriko/Kiriko blacked/Kiriko Blacked.blend"
bpy.ops.wm.open_mainfile(filepath=path)
def walk(tree, depth, seen, acc):
    if tree is None or depth>4: return
    for n in tree.nodes:
        if n.type=='TEX_IMAGE':
            acc.append({"depth":depth,"node":n.name,"image":n.image.name if n.image else None,"filepath":n.image.filepath if n.image else None,"colorspace":n.image.colorspace_settings.name if n.image else None})
        elif n.type=='GROUP' and n.node_tree and n.node_tree.name not in seen:
            seen.add(n.node_tree.name)
            walk(n.node_tree, depth+1, seen, acc)
        elif n.type in ('BSDF_PRINCIPLED','BSDF_DIFFUSE','BSDF_GLOSSY','BSDF_TRANSPARENT','MIX_SHADER'):
            acc.append({"depth":depth,"shader_node":n.type,"node":n.name})
keep=["Kiriko Mesh","Kiriko Hair Mesh","Kiriko Eyebrowns Mesh","Genesis 8 Female Eyelashes Mesh"]
out={}
for mn in keep:
    o=bpy.data.objects[mn]
    for mat in o.data.materials:
        if not mat or mat.name in out: continue
        acc=[]
        walk(mat.node_tree,0,set(),acc)
        imgs={}
        for a in acc:
            if a.get("image"): imgs.setdefault(a["image"],[]).append(a)
        out[mat.name]={"all_images":sorted(imgs.keys()),"shader_nodes":[a for a in acc if a.get("shader_node")],"detail":acc}
with open("/home/hatch/workspace/all-done-100-work/blender/diag_groups.json","w") as f: json.dump(out,f,indent=2)
for k,v in out.items():
    print(k, "=>", v["all_images"], "| shaders:", [s["shader_node"] for s in v["shader_nodes"]][:6])
