"""Compile head_inventory.json from the probe JSONs in raw_heads/."""
import json, os, glob

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(BASE, "raw_heads")
IN_BASIS = ["Daldri", "Adri", "Kimiko", "Pond", "Jessy", "Laezel", "Megami",
            "Astra", "Scarlett", "BuildABod", "Conduit", "Chunli", "Melanie",
            "Kasumi"]
EXCLUDED = {
    "Qhala": "head extracted (4,666 verts, groups cut) but the wrap FAILED: "
             "her cobra hood/crest drags the template's back-of-head verts "
             "into long spikes. Excluded from the PCA basis.",
    "Rahkasa": "z-cut caught a hood/helmet + eyeball geometry (cut radius "
               "1.09 in her 9-unit scale); no clean face head. Excluded.",
    "Roku": "standalone 'H_twinhead_LOD0' is an 873-vert low-poly blob with "
            "no discernible face. Excluded.",
    "Ann": "file unloadable in Blender 5.2: open_mainfile raises RuntimeError "
           "(ShapeKey KEKey.* invalid 'from' pointers); library-load fallback "
           "also fails. No head extracted.",
}
FACE_BONE_HINTS = ("head", "face", "jaw", "eye", "brow", "nose", "lip",
                   "cheek", "forehead", "chin", "tongue", "ear", "neck")

inv = {}
for path in sorted(glob.glob(os.path.join(RAW, "*_probe.json"))):
    d = json.load(open(path))
    model = d["model"]
    if model.startswith("Megami_"):
        continue
    hs = d.get("head_source", {})
    meshes = {m["name"]: m for m in d["meshes"]}
    # face shape keys on the head mesh
    face_keys = []
    if hs.get("mesh") in meshes:
        keys = meshes[hs["mesh"]].get("shape_keys", [])
        face_keys = [k for k in keys if any(
            s in k.lower() for s in ("smile", "blink", "brow", "lip", "mouth",
                                     "jaw", "cheek", "eye", "frown", "grin",
                                     "pucker", "suck", "face", "nose"))]
    # face bones
    face_bones = 0
    for arm, bones in d.get("bone_names", {}).items():
        face_bones += sum(1 for b in bones
                          if any(h in b.lower() for h in FACE_BONE_HINTS))
    entry = {
        "model": model,
        "source": d["source"],
        "head_mesh": hs.get("mesh"),
        "method": hs.get("method"),
        "head_verts": hs.get("verts"),
        "head_faces": hs.get("faces"),
        "head_height_m": hs.get("height_m"),
        "head_width_m": hs.get("width_m"),
        "head_depth_m": hs.get("depth_m"),
        "shape_keys_total": len(meshes.get(hs.get("mesh"), {}).get("shape_keys", [])),
        "face_shape_keys": face_keys[:20],
        "face_bones": face_bones,
        "in_basis": model in IN_BASIS,
        "excluded_reason": EXCLUDED.get(model),
    }
    inv[model] = entry

# Megami's head came from probe2 (box cut on Mesh_19) — patch it in
p2 = json.load(open(os.path.join(RAW, "Megami_probe2.json")))
inv["Megami"] = {
    "model": "Megami",
    "source": p2["source"],
    "head_mesh": "Mesh_19 (GLB body, box cut z 1.56-1.73)",
    "method": "box cut from GLB body mesh Mesh_19 (Mesh_1's head was only "
              "134 verts; Mesh_13/14 are hair; Mesh_12 is glasses)",
    "head_verts": p2["head_verts"],
    "head_faces": p2["head_faces"],
    "head_height_m": round(p2["bbox_max"][2] - p2["bbox_min"][2], 4),
    "head_width_m": round(p2["bbox_max"][0] - p2["bbox_min"][0], 4),
    "head_depth_m": round(p2["bbox_max"][1] - p2["bbox_min"][1], 4),
    "shape_keys_total": 0,
    "face_shape_keys": [],
    "face_bones": 52,
    "in_basis": True,
    "excluded_reason": None,
}
# Pond's head came from probe2 box cut too — patch the numbers
p2p = json.load(open(os.path.join(RAW, "Pond_probe2.json")))
inv["Pond"].update({
    "head_mesh": "tsuyu (box cut)",
    "method": "box cut x[-0.27,0.27] y[-0.38,0.20] z[3.36,4.06] — her rig has "
              "no 'head' bone (head bone is 'Face', 0.06 units, too small to "
              "cut by) and the groups cut caught only the face front",
    "head_verts": p2p["head_verts"],
    "head_faces": p2p["head_faces"],
})
# Qhala's head came from probe2 groups cut
p2q = json.load(open(os.path.join(RAW, "Qhala_probe2.json")))
inv["Qhala"].update({
    "head_mesh": "qhala_head (groups cut, original mesh)",
    "method": "dominant-vertex-group cut on the ORIGINAL (rest-pose) mesh: "
              "DEF-bip_head / DEF-jaw / eye / eyelid / lip / cheek / nose "
              "groups; hood groups excluded",
    "head_verts": p2q["head_verts"],
    "head_faces": p2q["head_faces"],
})
# Ann never produced a probe file — record the failure
inv["Ann"] = {
    "model": "Ann",
    "source": "/home/hatch/workspace/browser_downloads/sess-1454347494/"
              "browser-download-20261103T011724.902650108Z-15-Ann_v1.11_Public.blend",
    "head_mesh": None, "method": None, "head_verts": None, "head_faces": None,
    "head_height_m": None, "head_width_m": None, "head_depth_m": None,
    "shape_keys_total": None, "face_shape_keys": [], "face_bones": None,
    "in_basis": False, "excluded_reason": EXCLUDED["Ann"],
}

with open(os.path.join(BASE, "head_inventory.json"), "w") as f:
    json.dump({"models": inv,
               "in_basis_count": sum(1 for v in inv.values() if v["in_basis"]),
               "total_probed": len(inv)}, f, indent=1)
print(f"wrote head_inventory.json: {len(inv)} models, "
      f"{sum(1 for v in inv.values() if v['in_basis'])} in basis")
for m, e in inv.items():
    print(f"  {m}: verts={e['head_verts']} keys={e['shape_keys_total']} "
          f"face_bones={e['face_bones']} in_basis={e['in_basis']}")
