#!/usr/bin/env python3
# Dump node trees for named materials (args after --).
import bpy, sys
path = sys.argv[sys.argv.index('--') + 1]
names = sys.argv[sys.argv.index('--') + 2:] or ['EyeMoisture-5', 'Eyelashes-1', 'Layer1-1', 'Layer2-1']
bpy.ops.wm.open_mainfile(filepath=path)
for name in names:
    m = bpy.data.materials.get(name)
    if m is None:
        print('PROBE_MAT', name, 'MISSING', flush=True)
        continue
    print('PROBE_MAT', name, 'use_nodes=', m.use_nodes, flush=True)
    nt = m.node_tree
    for n in nt.nodes:
        extra = ''
        if n.type == 'GROUP':
            extra = ' group=' + n.node_tree.name
        if n.type == 'TEX_IMAGE':
            extra = ' img=' + (n.image.name if n.image else None)
        print('  NODE', n.type, repr(n.name), extra, flush=True)
    for l in nt.links:
        print('  LINK', repr(l.from_node.name), l.from_socket.name, '->',
              repr(l.to_node.name), l.to_socket.name, flush=True)
print('PROBE_DONE', flush=True)
