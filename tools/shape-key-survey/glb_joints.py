"""List joint (bone) names in a GLB's skins — cheap face-bone check for GLB-only models.
Usage: python3 glb_joints.py <glb> [<glb> ...]
"""
import json, struct, sys, os

FACE_KW = ["brow", "cheek", "eye", "iris", "pupil", "jaw", "lip", "mouth",
           "nose", "forehead", "ear", "tongue", "chin", "teeth", "nostril",
           "eyelid", "lash", "sclera", "cornea", "face", "head"]

def read_glb(path):
    with open(path, "rb") as f:
        data = f.read()
    magic, ver, length = struct.unpack("<III", data[:12])
    assert magic == 0x46546C67, "not a GLB"
    clen, ctype = struct.unpack("<II", data[12:20])
    return json.loads(data[20:20 + clen])

for path in sys.argv[1:]:
    try:
        js = read_glb(path)
    except Exception as e:
        print(f"{os.path.basename(path)}: ERROR {e}")
        continue
    nodes = js.get("nodes", [])
    skins = js.get("skins", [])
    joints = set()
    for s in skins:
        for j in s.get("joints", []):
            joints.add(nodes[j].get("name", f"node{j}"))
    face = sorted(j for j in joints
                  if "forearm" not in j.lower()
                  and any(k in j.lower() for k in FACE_KW))
    print(f"== {os.path.basename(path)}: {len(joints)} joints, {len(face)} face-ish")
    for j in face:
        print(f"    {j}")
