import bpy, json
bpy.ops.wm.read_factory_settings(use_empty=True)
path="/home/hatch/workspace/hold-none-work/held-back/wetness/Wetness Shader node group only.blend"
with bpy.data.libraries.load(path) as (src, dst):
    print("NODE_GROUPS_IN_FILE", src.node_groups, flush=True)
    dst.node_groups=list(src.node_groups)
for ng in bpy.data.node_groups:
    def sock(i):
        dv=getattr(i,'default_value',None)
        try: dv=list(dv)
        except Exception: pass
        return {"name":i.name,"socket_type":getattr(i,'socket_type',None),"in_out":getattr(i,'in_out',None),"default":dv}
    items=[sock(i) for i in ng.interface.items_tree if getattr(i,'item_type',None)=='SOCKET']
    print(json.dumps({"group":ng.name,"sockets":items,"nodes":len(ng.nodes),"links":len(ng.links)}), flush=True)
mat=bpy.data.materials.new("WetnessTest")
mat.use_nodes=True
nt=mat.node_tree
ws=[g for g in bpy.data.node_groups if g.name=="Wetness Shader"][0]
grp=nt.nodes.new("ShaderNodeGroup"); grp.node_tree=ws
out=nt.nodes.get("Material Output")
nt.links.new(grp.outputs[0], out.inputs[0])
print("WETNESS_TEST_LINKED Wetness Shader -> Material Output; group inputs settable via grp.inputs[i].default_value", flush=True)
