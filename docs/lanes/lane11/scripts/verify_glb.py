"""Parse a GLB: animations, skins, meshes, images. No Blender load needed."""
import json, struct, sys
path, out = sys.argv[1], sys.argv[2]
data = open(path, 'rb').read()
ln = struct.unpack('<I', data[12:16])[0]
j = json.loads(data[20:20 + ln])
off = 20 + ln
blen = struct.unpack('<I', data[off:off + 4])[0]
bin_data = data[off + 8:off + 8 + blen]
nodes = j.get('nodes', [])
acc = j.get('accessors', [])
bv = j.get('bufferViews', [])
CT = {5120: ('b', 1), 5121: ('B', 1), 5122: ('h', 2), 5123: ('H', 2), 5125: ('I', 4), 5126: ('f', 4)}
def read_acc(ai):
    a = acc[ai]; view = bv[a['bufferView']]
    base = view.get('byteOffset', 0) + a.get('byteOffset', 0)
    f, sz = CT[a['componentType']]
    n = a['count'] * ({'SCALAR': 1, 'VEC3': 3, 'VEC4': 4}[a['type']])
    return struct.unpack('<' + f * n, bin_data[base:base + sz * n])
rep = {"file": path, "bytes": len(data), "nodes": len(nodes),
       "skins": [{"joints": len(s.get('joints', []))} for s in j.get('skins', [])],
       "meshes": [{"name": m.get('name'), "primitives": len(m.get('primitives', []))} for m in j.get('meshes', [])],
       "images": len(j.get('images', [])), "textures": len(j.get('textures', [])),
       "materials": len(j.get('materials', [])), "animations": []}
for anim in j.get('animations', []):
    chans = anim.get('channels', [])
    tranges = []
    for ch in chans:
        s = anim['samplers'][ch['sampler']]
        inp = read_acc(s['input'])
        if inp:
            tranges.append((min(inp), max(inp), len(inp)))
    rep["animations"].append({
        "name": anim.get('name'), "channels": len(chans),
        "time_min": round(min([t[0] for t in tranges]), 3) if tranges else None,
        "time_max": round(max([t[1] for t in tranges]), 3) if tranges else None,
        "max_keys": max([t[2] for t in tranges]) if tranges else 0,
        "targets": sorted(set(nodes[ch['target']['node']].get('name', '') for ch in chans))[:5],
    })
json.dump(rep, open(out, 'w'), indent=1)
print(json.dumps(rep, indent=1))
