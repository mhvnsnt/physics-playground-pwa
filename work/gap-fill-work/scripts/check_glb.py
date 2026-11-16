# Pure-python GLB audit: no Blender needed. Parses JSON chunk + counts buffer.
# Usage: python3 check_glb.py <glb> [<glb> ...]
import sys, os, json, struct, hashlib

def audit(path):
    data = open(path, "rb").read()
    assert data[:4] == b"glTF", "not a GLB"
    jlen = struct.unpack("<I", data[12:16])[0]
    js = json.loads(data[20:20 + jlen])
    meshes = js.get("meshes", [])
    images = js.get("images", [])
    anims = js.get("animations", [])
    mats = js.get("materials", [])
    skins = js.get("skins", [])
    prims = sum(len(m.get("primitives", [])) for m in meshes)
    # image byte sizes via bufferViews
    views = js.get("bufferViews", [])
    img_bytes = 0
    for im in images:
        bv = im.get("bufferView")
        if bv is not None and bv < len(views):
            img_bytes += views[bv].get("byteLength", 0)
    return {
        "file": os.path.basename(path), "bytes": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
        "meshes": len(meshes), "primitives": prims,
        "mesh_names": [m.get("name") for m in meshes],
        "images": len(images), "image_bytes": img_bytes,
        "materials": len(mats), "animations": len(anims),
        "animation_names": [a.get("name") for a in anims],
        "skins": len(skins),
    }

if __name__ == "__main__":
    for p in sys.argv[1:]:
        try:
            print(json.dumps(audit(p)))
        except Exception as e:
            print(json.dumps({"file": os.path.basename(p), "error": str(e)}))
