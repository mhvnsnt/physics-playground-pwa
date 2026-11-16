import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/real-model-demo-v2/_kiriko/Kiriko blacked/Kiriko Blacked.blend")
for mname in ["Torso-5","Face-3"]:
    m=bpy.data.materials.get(mname)
    print("MAT", mname, "use_nodes", m.use_nodes, flush=True)
    for n in m.node_tree.nodes:
        print("  NODE", n.type, n.name, flush=True)
    for l in m.node_tree.links:
        print("  LINK", l.from_node.name, "->", l.to_node.name, l.to_socket.name, flush=True)
