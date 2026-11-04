import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/real-model-demo-v2/_kiriko/Kiriko blacked/Kiriko Blacked.blend")
m=bpy.data.materials.get("Torso-5")
for n in m.node_tree.nodes:
    if n.type=='GROUP' and 'LIE' in n.name:
        print("GROUPNODE", n.name, "-> tree", n.node_tree.name, flush=True)
        for nn in n.node_tree.nodes:
            extra=""
            if nn.type=='TEX_IMAGE' and nn.image: extra=" image="+nn.image.name
            print("   ", nn.type, nn.name, extra, flush=True)
        print("   group outputs:", [o.name for o in n.node_tree.nodes if o.type=='GROUP_OUTPUT'], flush=True)
        # what does the group output socket connect from?
        for l in n.node_tree.links:
            if l.to_node.type=='GROUP_OUTPUT':
                print("   OUTLINK", l.from_node.name, "->", l.to_socket.name, flush=True)
