"""Verify a GLB: meshes, images, materials, skins, animations, morph targets, animation channel targets. Usage: python3 verify_glb.py file.glb"""
import struct, json, sys, hashlib, os
p = sys.argv[1]
with open(p,'rb') as f:
    data = f.read()
assert data[:4] == b'glTF', data[:4]
ver, length = struct.unpack('<II', data[4:12])
clen, ctype = struct.unpack('<II', data[12:20])
j = json.loads(data[20:20+clen])
print("file", p, "bytes", len(data), "sha256", hashlib.sha256(data).hexdigest())
print("meshes", len(j.get('meshes',[])))
for m in j.get('meshes',[]):
    for pr in m.get('primitives',[]):
        print("  mesh", m.get('name'), "targets", len(pr.get('targets',[])), "attrs", sorted(pr.get('attributes',{}).keys()))
print("images", len(j.get('images',[])), [i.get('name') for i in j.get('images',[])])
print("materials", len(j.get('materials',[])), [mt.get('name') for mt in j.get('materials',[])])
print("skins", [(s.get('name'), len(s.get('joints',[]))) for s in j.get('skins',[])])
print("animations", len(j.get('animations',[])))
nodes = j.get('nodes',[])
for a in j.get('animations',[]):
    chans = []
    for c in a.get('channels',[]):
        tgt = c.get('target',{})
        node = nodes[tgt.get('node')] if tgt.get('node') is not None and tgt.get('node') < len(nodes) else {}
        chans.append((node.get('name'), tgt.get('path')))
    print("  anim", a.get('name'), "channels", len(chans), chans[:12])
