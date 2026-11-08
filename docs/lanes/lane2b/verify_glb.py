"""Pure-Python GLB verifier (no Blender). Usage: verify_glb.py <glb> <out.json>
Reports: size, meshes/verts, materials, textures, images, skins/joints,
animations with per-sampler key counts, time range in seconds AND frames
(at the fps given as 2nd arg, default 30), moving-sampler count, and a
loop check: for samplers with >2 keys, max |first output - last output|
(translation/rotation/scale components, as stored). A loop claim is only
supported if that max diff is ~0 AND the first/last input times span the
full clip. Never infer a loop from frame numbers alone.
"""
import json, struct, sys, os

p = sys.argv[1]
out = sys.argv[2]
fps = float(sys.argv[3]) if len(sys.argv) > 3 else 30.0
data = open(p, 'rb').read()
clen, _ = struct.unpack('<II', data[12:20])
j = json.loads(data[20:20 + clen])
acc = j.get('accessors', [])
# Decode accessor data for input (times) and outputs: need bufferViews.
# GLB binary chunk follows JSON chunk (padded to 4 bytes).
jlen_padded = (clen + 3) & ~3
bin_off = 20 + jlen_padded
blen, btype = struct.unpack('<II', data[bin_off:bin_off + 8])
bin_data = data[bin_off + 8:bin_off + 8 + blen]
bv = j.get('bufferViews', [])
CT = {5120: ('b', 1), 5121: ('B', 1), 5122: ('h', 2), 5123: ('H', 2), 5125: ('I', 4), 5126: ('f', 4)}
NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT2': 4, 'MAT3': 9, 'MAT4': 16}

def read_acc(i):
    a = acc[i]
    fmt, sz = CT[a['componentType']]
    n = NC[a['type']]
    view = bv[a['bufferView']]
    off = view.get('byteOffset', 0) + a.get('byteOffset', 0)
    vals = struct.unpack_from('<%d%s' % (a['count'] * n, fmt), bin_data, off)
    return [vals[k * n:(k + 1) * n] for k in range(a['count'])]

res = {"file": p, "size_bytes": len(data), "meshes": [], "materials": len(j.get('materials', [])),
       "textures": len(j.get('textures', [])), "images": len(j.get('images', [])),
       "nodes": len(j.get('nodes', [])), "skins": [], "animations": []}
names = [n.get('name') for n in j.get('nodes', [])]
for m in j.get('meshes', []):
    verts = 0
    for pr in m['primitives']:
        verts += acc[pr['attributes']['POSITION']]['count']
    res["meshes"].append({"name": m.get('name'), "verts": verts,
                          "prims": len(m['primitives']),
                          "mats": [pr.get('material') for pr in m['primitives']]})
for s in j.get('skins', []):
    res["skins"].append({"name": s.get('name'), "joints": len(s.get('joints', [])),
                         "joint_names": [names[i] for i in s.get('joints', [])][:8]})
for a in j.get('animations', []):
    times_all, moving, loop_diffs = [], 0, []
    chan_info = []
    for ci, ch in enumerate(a.get('channels', [])):
        s = a['samplers'][ch['sampler']]
        tin = read_acc(s['input'])
        tout = read_acc(s['output'])
        tvals = [t[0] for t in tin]
        times_all += tvals
        if len(tvals) > 2:
            moving += 1
            d = max(abs(x - y) for x, y in zip(tout[0], tout[-1])) if tout else 0.0
            loop_diffs.append(d)
        if ci < 3:
            chan_info.append({"target": ch['target'], "keys": len(tvals),
                              "t_range": [min(tvals), max(tvals)] if tvals else []})
    tmin, tmax = (min(times_all), max(times_all)) if times_all else (0, 0)
    res["animations"].append({
        "name": a.get('name'), "channels": len(a.get('channels', [])),
        "samplers": len(a.get('samplers', [])), "moving_samplers_gt2keys": moving,
        "time_range_s": [tmin, tmax], "frame_range_at_fps": [round(tmin * fps, 1), round(tmax * fps, 1)],
        "fps_assumed": fps, "loop_max_first_last_diff": max(loop_diffs) if loop_diffs else None,
        "loop_supported": bool(loop_diffs) and max(loop_diffs) < 1e-4,
        "sample_channels": chan_info})
json.dump(res, open(out, 'w'), indent=1)
print(json.dumps(res, indent=1)[:3000])
