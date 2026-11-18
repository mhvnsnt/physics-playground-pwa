"""Stream A step 14, fix #2: neutralize the Face specular tint in the tools blend.
Works from /tmp/streama-step14/daree-tools-fixed.blend (dupes already gone)
and saves /tmp/streama-step14/daree-tools-fixed2.blend.
Face BSDF -> plain PBR (mirrors the v3 GLB fix):
  Base Color [0.8, 0.68, 0.6, 1] (already tan — keep), Metallic 0, Roughness 0.5
  Specular Tint [1,1,1,1]  (was [0.929, 2.766, 5.0] — THE blue face)
  Specular IOR Level 0.5, unlinked (was G8-map alpha via MATH)
  Coat Weight 0.0, Coat Roughness 0.03, Coat Normal unlinked
  Normal map (skin-5_normal) KEPT — legitimate detail, not a defect.
  Orphaned nodes removed: MIX, VERTEX_COLOR, SonkSweatBump TEX_IMAGEs,
  G8 TEX_IMAGE + MATH, and the MAPPING/UVMAP/SEPARATE_COLOR nodes that
  only fed the removed chains.
Run: blender-5.2.4 -b --factory-startup -noaudio --python fix_tools2.py
"""
import bpy, json, os

SRC = '/tmp/streama-step14/daree-tools-fixed.blend'
DST = '/tmp/streama-step14/daree-tools-fixed2.blend'
bpy.ops.wm.open_mainfile(filepath=SRC)

face = bpy.data.materials.get("Face")
after = {}
removed = []
if face is not None and face.use_nodes:
    nt = face.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    if bsdf is not None:
        # Unlink + neutralize specular / coat inputs.
        for inp_name, val in (("Specular IOR Level", 0.5),
                              ("Coat Weight", 0.0),
                              ("Coat Roughness", 0.03)):
            inp = bsdf.inputs.get(inp_name)
            if inp is not None:
                for lk in list(inp.links):
                    nt.links.remove(lk)
                inp.default_value = val
        # Coat Normal unlink.
        cn = bsdf.inputs.get("Coat Normal")
        if cn is not None:
            for lk in list(cn.links):
                nt.links.remove(lk)
        # Specular Tint -> neutral white (THE fix).
        st = bsdf.inputs.get("Specular Tint")
        if st is not None:
            for lk in list(st.links):
                nt.links.remove(lk)
            st.default_value = (1.0, 1.0, 1.0, 1.0)
        # Base Color / Metallic / Roughness stay as fixed in v1.
        after = {
            "base_color": list(bsdf.inputs["Base Color"].default_value),
            "metallic": bsdf.inputs["Metallic"].default_value,
            "roughness": bsdf.inputs["Roughness"].default_value,
            "specular_tint": list(bsdf.inputs["Specular Tint"].default_value),
            "specular_ior": bsdf.inputs["Specular IOR Level"].default_value,
            "coat_weight": bsdf.inputs["Coat Weight"].default_value,
        }
    # Remove orphaned nodes: anything not (BSDF, Output, or feeding Normal).
    # Normal chain = NORMAL_MAP node + its TEX_IMAGE (skin-5_normal) +
    # that image's MAPPING/UVMAP. Everything else goes.
    keep = set()
    if bsdf is not None:
        keep.add(bsdf)
        out = nt.nodes.get("Material Output")
        if out is not None:
            keep.add(out)
        nrm = bsdf.inputs.get("Normal")
        if nrm is not None and nrm.links:
            nm = nrm.links[0].from_node
            keep.add(nm)
            for inp in nm.inputs:
                if inp.links:
                    src = inp.links[0].from_node
                    keep.add(src)
                    for inp2 in src.inputs:
                        if inp2.links:
                            keep.add(inp2.links[0].from_node)
    for n in list(nt.nodes):
        if n not in keep:
            removed.append(n.type + ":" + (n.image.name if getattr(n, "image", None) else ""))
            nt.nodes.remove(n)

bpy.ops.wm.save_as_mainfile(filepath=DST)
print("FIX2-TOOLS-DONE " + json.dumps({
    "face_after": after, "removed_nodes": removed,
    "dst": DST, "dst_bytes": os.path.getsize(DST)}), flush=True)
print("DONE", flush=True)
