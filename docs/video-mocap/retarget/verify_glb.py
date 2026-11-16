#!/usr/bin/env python3
"""Verify a retargeted GLB: RETARGETED animation present, arm bones vary.

Reads the GLB JSON + BIN chunks (no Blender needed), finds the animation
whose name starts with RETARGETED, and for each target node reports the
output accessor min/max range. A bone whose rotation range is ~0 across
the clip did not move (the old arms-at-rest bug); a real full-body clip
must show non-zero range on shoulder/elbow (arm) bones as well as hips/legs.
Usage: python3 verify_glb.py <glb> [<glb> ...]
"""
import struct, json, sys

def load(path):
    with open(path, "rb") as f:
        data = f.read()
    clen, _ = struct.unpack("<II", data[12:20])
    j = json.loads(data[20:20 + clen])
    boff = 20 + clen + 8
    return j, data[boff:]

def acc_range(j, bin_data, ai):
    """Return (per-component temporal range, count).

    Rotation samplers are VEC4 quaternions: flattening all components
    would fake a range even for a perfectly static bone (component
    spread, not motion). So range is max over components of
    (max over time - min over time) for that component.
    """
    a = j["accessors"][ai]
    bv = j["bufferViews"][a["bufferView"]]
    off = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    comp = {5126: ("f", 4), 5123: ("H", 2), 5125: ("I", 4)}[a["componentType"]]
    cnt = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]
    fmt = "<" + comp[0] * (a["count"] * cnt)
    vals = struct.unpack(fmt, bin_data[off:off + struct.calcsize(fmt)])
    per_comp = 0.0
    for c in range(cnt):
        col = vals[c::cnt]
        per_comp = max(per_comp, max(col) - min(col))
    return per_comp, a["count"]

def verify(path):
    j, bin_data = load(path)
    nodes = j.get("nodes", [])
    out = {"glb": path}
    for anim in j.get("animations", []):
        if not anim["name"].startswith("RETARGETED"):
            continue
        out["animation"] = anim["name"]
        out["channels"] = len(anim["channels"])
        # time range from first sampler input (SCALAR: per-component = overall)
        trange, tcount = acc_range(j, bin_data, anim["samplers"][0]["input"])
        out["time_s_range"] = round(trange, 3)
        out["sampler_frames"] = tcount
        # also recover absolute time min/max for the report
        a0 = j["accessors"][anim["samplers"][0]["input"]]
        bv0 = j["bufferViews"][a0["bufferView"]]
        off0 = bv0.get("byteOffset", 0) + a0.get("byteOffset", 0)
        tvals = struct.unpack("<" + "f" * a0["count"],
                              bin_data[off0:off0 + 4 * a0["count"]])
        out["time_s"] = [round(min(tvals), 3), round(max(tvals), 3)]
        bones = {}
        for ch in anim["channels"]:
            node = nodes[ch["target"]["node"]]
            name = node.get("name", f"node{ch['target']['node']}")
            if ch["target"]["path"] != "rotation":
                continue
            s = anim["samplers"][ch["sampler"]]
            rng, _ = acc_range(j, bin_data, s["output"])
            bones[name] = round(rng, 4)
        out["rotation_range_by_bone"] = bones
        arm = {k: v for k, v in bones.items()
               if any(s in k for s in ("Shldr", "Forearm", "shoulder", "upper_arm", "forearm"))}
        out["arm_bones_range"] = arm
        out["arms_move"] = bool(arm) and any(v > 0.01 for v in arm.values())
    return out

if __name__ == "__main__":
    for p in sys.argv[1:]:
        print(json.dumps(verify(p), indent=1))
