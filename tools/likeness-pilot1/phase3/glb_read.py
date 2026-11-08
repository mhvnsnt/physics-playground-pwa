"""Minimal GLB reader (no dependency): parse the JSON chunk + BIN chunk,
return {mesh_name: (verts float32 Nx3, faces int32 Mx3, node transform)}.
Only handles POSITION (FLOAT vec3) + indices (UNSIGNED_SHORT/INT).
Used to measure Daldri's phone mesh (head anchors) without Blender.
"""
import json, struct, sys
import numpy as np


def read_glb(path):
    with open(path, "rb") as f:
        data = f.read()
    magic, ver, length = struct.unpack("<III", data[:12])
    assert magic == 0x46546C67, "not a GLB"
    off = 12
    js, binchunk = None, None
    while off < len(data):
        clen, ctype = struct.unpack("<II", data[off:off + 8])
        chunk = data[off + 8:off + 8 + clen]
        if ctype == 0x4E4F534A:
            js = json.loads(chunk)
        elif ctype == 0x004E4942:
            binchunk = chunk
        off += 8 + clen
    assert js is not None and binchunk is not None
    # node transforms (assume TRS or matrix; most are identity/TRS)
    def node_matrix(node):
        if "matrix" in node:
            m = np.array(node["matrix"], dtype=np.float64).reshape(4, 4).T
            return m
        m = np.eye(4)
        t = node.get("translation", [0, 0, 0])
        r = node.get("rotation", [0, 0, 0, 1])
        s = node.get("scale", [1, 1, 1])
        x, y, z, w = r
        R = np.array([
            [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
            [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
            [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
        m[:3, :3] = R * np.array(s)
        m[:3, 3] = t
        return m

    # scene graph: accumulate world matrices
    nodes = js["nodes"]
    world = [None] * len(nodes)
    def resolve(i, parent):
        m = node_matrix(nodes[i])
        w = parent @ m if parent is not None else m
        world[i] = w
        for ch in nodes[i].get("children", []):
            resolve(ch, w)
    for s in js.get("scenes", [{}])[0].get("nodes", []):
        resolve(s, None)
    # accessors
    def read_accessor(idx):
        acc = js["accessors"][idx]
        bv = js["bufferViews"][acc["bufferView"]]
        comp = {5126: ("f4", 4), 5123: ("u2", 2), 5125: ("u4", 4)}[acc["componentType"]]
        ncomp = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[acc["type"]]
        off2 = bv.get("byteOffset", 0) + acc.get("byteOffset", 0)
        stride = bv.get("byteStride", comp[1] * ncomp)
        raw = np.frombuffer(binchunk, dtype=comp[0], count=acc["count"] * ncomp,
                            offset=off2)
        if stride != comp[1] * ncomp:
            raw = raw.reshape(acc["count"], stride // comp[1])[:, :ncomp].ravel()
        return raw.reshape(acc["count"], ncomp)

    out = {}
    for ni, node in enumerate(nodes):
        if "mesh" not in node:
            continue
        mesh = js["meshes"][node["mesh"]]
        for pi, prim in enumerate(mesh["primitives"]):
            pos = read_accessor(prim["attributes"]["POSITION"]).astype(np.float64)
            if "indices" in prim:
                idx = read_accessor(prim["indices"]).ravel().astype(np.int32)
                faces = idx.reshape(-1, 3)
            else:
                faces = np.arange(len(pos), dtype=np.int32).reshape(-1, 3)
            w = world[ni]
            if w is not None:
                pos = pos @ w[:3, :3].T + w[:3, 3]
            name = node.get("name", mesh.get("name", "mesh%d" % ni))
            if len(mesh["primitives"]) > 1:
                name = "%s#%d" % (name, pi)
            out[name] = (pos.astype(np.float32), faces)
    return out


if __name__ == "__main__":
    d = read_glb(sys.argv[1])
    for name, (v, f) in sorted(d.items()):
        print(f"{name}: {len(v)} verts, {len(f)} faces, "
              f"bbox min {np.round(v.min(0), 3)} max {np.round(v.max(0), 3)}")
