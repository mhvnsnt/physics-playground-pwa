"""GLB matching check: phone copy vs original-first check. Stdlib only.

Usage:
    python3 tools/glb_match_check.py <glb> [<original_first_check.json>]

Parses the GLB JSON chunk (no Blender, no rendering) and reports:
  skin joints, animation channels and duration, images/textures,
  meshes, nodes, triangles. Duration is read from animation sampler
  input accessors, so a clip with channels but zero duration is NOT
  passed off as movement, and a model with no clip is NOT passed off
  as playing -- it is rest T-pose, reported as such.

Verdict:
  MATCH only if skin_joints > 0, animation channels > 0, duration > 0,
  and (when an original check is supplied) images match the packed
  image count. Otherwise MISMATCH, naming the exact field that differs.
  A texture MISMATCH means the copy is clay/procedural only, never
  "textured" -- it does not mean the original download was broken.
"""
import json
import struct
import sys


def read_glb(path):
    data = open(path, "rb").read()
    if data[:4] != b"glTF":
        raise ValueError("not a GLB file")
    json_len = struct.unpack("<I", data[12:16])[0]
    gltf = json.loads(data[20:20 + json_len])
    return data, gltf


def accessor_max_time(data, gltf, accessor_index):
    acc = gltf["accessors"][accessor_index]
    view = gltf["bufferViews"][acc["bufferView"]]
    # GLB binary chunk starts at 20 + json_len, padded to 4 bytes.
    json_len = struct.unpack("<I", data[12:16])[0]
    bin_start = 20 + ((json_len + 3) // 4) * 4 + 8
    off = bin_start + view.get("byteOffset", 0) + acc.get("byteOffset", 0)
    count = acc["count"]
    # Component type 5126 = float32, the normal sampler-input type.
    if acc.get("componentType") != 5126:
        return 0.0
    vals = struct.unpack_from("<%df" % count, data, off)
    return max(vals) if vals else 0.0


def check(path, original_path=None):
    data, gltf = read_glb(path)
    animations = gltf.get("animations", [])
    channels = sum(len(a.get("channels", [])) for a in animations)
    duration = 0.0
    for anim in animations:
        for sampler in anim.get("samplers", []):
            try:
                duration = max(duration,
                               accessor_max_time(data, gltf, sampler["input"]))
            except Exception:
                pass
    skins = gltf.get("skins", [])
    skin_joints = max((len(s.get("joints", [])) for s in skins), default=0)
    tris = 0
    for mesh in gltf.get("meshes", []):
        for prim in mesh.get("primitives", []):
            idx = prim.get("indices")
            if idx is not None:
                tris += gltf["accessors"][idx]["count"] // 3
    result = {
        "glb": path,
        "animations": [a.get("name") for a in animations],
        "animation_channels": channels,
        "animation_duration_seconds": duration,
        "skin_joints": skin_joints,
        "skins": len(skins),
        "meshes": len(gltf.get("meshes", [])),
        "nodes": len(gltf.get("nodes", [])),
        "images": len(gltf.get("images", [])),
        "textures": len(gltf.get("textures", [])),
        "materials": len(gltf.get("materials", [])),
        "triangles_from_indices": tris,
        "has_clip_playing": bool(channels and duration > 0),
        "is_rest_tpose_only": not bool(channels and duration > 0),
    }
    mismatches = []
    if not skin_joints:
        mismatches.append("skin_joints")
    if not channels or duration <= 0:
        mismatches.append("animation")
    if original_path:
        orig = json.load(open(original_path))
        packed = orig.get("images_after_pack", {}).get("packed", 0)
        if result["images"] != packed:
            mismatches.append("images: glb=%d original_packed=%d"
                              % (result["images"], packed))
    result["mismatches"] = mismatches
    result["verdict"] = "MATCH" if not mismatches else "MISMATCH"
    return result


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit("usage: glb_match_check.py <glb> [original_check.json]")
    result = check(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
    print("GLB_MATCH_JSON:" + json.dumps(result, indent=2))
