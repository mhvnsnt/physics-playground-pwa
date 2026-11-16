#!/usr/bin/env python3
"""Parse every retarget GLB: meshes, skins+joints, animations+channels+time range, images, materials.
Writes retarget/parse_log.json. Pure python (no Blender)."""
import json, struct, os, glob, sys
BASE = os.path.dirname(os.path.abspath(__file__))

def parse(path):
    data = open(path, 'rb').read()
    assert data[:4] == b'glTF'
    off = 12; j = None
    while off < len(data):
        clen, ctype = struct.unpack('<II', data[off:off+8])
        if ctype == 0x4E4F534A:
            j = json.loads(data[off+8:off+8+clen])
        off += 8 + clen
    acc = j.get('accessors', []) or []
    anims = []
    for a in j.get('animations', []) or []:
        chans = a.get('channels', []) or []
        samps = a.get('samplers', []) or []
        tmax = 0.0
        for s in samps:
            inp = acc[s['input']] if s.get('input') is not None and s['input'] < len(acc) else {}
            mx = (inp.get('max') or [0])
            if mx and mx[0] > tmax: tmax = mx[0]
        anims.append({"name": a.get('name'), "channels": len(chans), "samplers": len(samps),
                      "time_max_s": round(tmax, 3)})
    skins = [{"joints": len(s.get('joints', []))} for s in j.get('skins', []) or []]
    return {"file": os.path.basename(path), "size_bytes": len(data),
            "size_mb": round(len(data)/1048576, 2), "mesh_count": len(j.get('meshes', []) or []),
            "meshes": [m.get('name') for m in j.get('meshes', []) or []],
            "node_count": len(j.get('nodes', []) or []), "skins": skins,
            "animations": anims, "image_count": len(j.get('images', []) or []),
            "texture_count": len(j.get('textures', []) or []),
            "material_count": len(j.get('materials', []) or [])}

out = []
for p in sorted(glob.glob(os.path.join(BASE, "retarget", "*-retarget.glb"))):
    try:
        o = parse(p); out.append(o); print(o["file"], o["size_mb"], "MB", o["animations"], o["skins"], flush=True)
    except Exception as e:
        out.append({"file": os.path.basename(p), "error": str(e)}); print("FAIL", p, e, flush=True)
json.dump(out, open(os.path.join(BASE, "retarget", "parse_log.json"), "w"), indent=1)
print("parsed", len(out))
