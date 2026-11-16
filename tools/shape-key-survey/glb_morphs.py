"""Count morph targets in shipped GLBs (no Blender needed).
Prints per-GLB: mesh name, primitive target count, target names if present.
Usage: python3 glb_morphs.py <glb path> [<glb path> ...]
"""
import json, struct, sys, os

def read_glb(path):
    with open(path, "rb") as f:
        data = f.read()
    magic, ver, length = struct.unpack("<III", data[:12])
    assert magic == 0x46546C67, "not a GLB"
    clen, ctype = struct.unpack("<II", data[12:20])
    js = json.loads(data[20:20 + clen])
    return js

for path in sys.argv[1:]:
    try:
        js = read_glb(path)
    except Exception as e:
        print(f"{os.path.basename(path)}: ERROR {e}")
        continue
    print(f"== {os.path.basename(path)} ({round(os.path.getsize(path)/1048576,1)} MB)")
    for mi, m in enumerate(js.get("meshes", [])):
        for pi, prim in enumerate(m.get("primitives", [])):
            tg = prim.get("targets", [])
            names = prim.get("extras", {}).get("targetNames", [])
            print(f"  mesh[{mi}] {m.get('name')} prim[{pi}]: {len(tg)} morph targets")
            for n in names:
                print(f"      - {n}")
