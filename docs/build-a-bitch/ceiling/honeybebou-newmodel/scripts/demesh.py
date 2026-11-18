#!/usr/bin/env python3
"""De-meshopt a GLB: decode every EXT_meshopt_compression bufferView into
plain bytes so Blender 4.0.2 (no meshopt support) can import it.
Geometry is byte-identical after decode (meshopt is lossless).
In: /tmp/kiriko-main.glb  Out: /tmp/kiriko-demesh.glb
"""
import json, struct, sys
import meshopt

SRC = "/tmp/kiriko-main.glb"
DST = "/tmp/kiriko-demesh.glb"

data = open(SRC, "rb").read()
assert data[:4] == b"glTF"
jlen = struct.unpack("<I", data[12:16])[0]
j = json.loads(data[20:20 + jlen])
off = 20 + jlen
blen = struct.unpack("<I", data[off:off + 4])[0]
bin_data = data[off + 8:off + 8 + blen]

new_bin = bytearray()
n_decoded = 0
for bv in j.get("bufferViews", []):
    ext = (bv.get("extensions") or {}).pop("EXT_meshopt_compression", None)
    if ext is not None:
        # compressed bytes live in buffer 0 at ext.byteOffset/ext.byteLength;
        # the bufferView's own byteOffset/byteLength describe the DECODED
        # data in the virtual buffer 1 — NOT the source slice.
        src = bin_data[ext["byteOffset"]: ext["byteOffset"] + ext["byteLength"]]
        arr = meshopt.decode_gltf_buffer(
            src, ext["count"], ext["byteStride"], ext["mode"], ext.get("filter"))
        raw = arr.tobytes()
        assert len(raw) == ext["count"] * ext["byteStride"], (len(raw), ext)
        assert len(raw) == bv["byteLength"], (len(raw), bv["byteLength"])
        n_decoded += 1
    else:
        raw = bin_data[bv.get("byteOffset", 0): bv.get("byteOffset", 0) + bv["byteLength"]]
    # 4-byte align
    pad = (-len(new_bin)) % 4
    new_bin += b"\x00" * pad
    bv["buffer"] = 0
    bv["byteOffset"] = len(new_bin)
    bv["byteLength"] = len(raw)
    new_bin += raw

j["extensionsUsed"] = [e for e in j.get("extensionsUsed", []) if e != "EXT_meshopt_compression"]
j["extensionsRequired"] = [e for e in j.get("extensionsRequired", []) if e != "EXT_meshopt_compression"]
j["buffers"] = [{"byteLength": len(new_bin)}]

jbytes = json.dumps(j, separators=(",", ":")).encode()
jpad = (-len(jbytes)) % 4
jbytes += b" " * jpad
bpad = (-len(new_bin)) % 4
new_bin += b"\x00" * bpad
out = b"glTF" + struct.pack("<II", 2, 12 + 8 + len(jbytes) + 8 + len(new_bin))
out += struct.pack("<I", len(jbytes)) + b"JSON" + jbytes
out += struct.pack("<I", len(new_bin)) + b"BIN\x00" + bytes(new_bin)
open(DST, "wb").write(out)
print("decoded bufferViews:", n_decoded, "of", len(j["bufferViews"]))
print("wrote", DST, len(out), "bytes")
