"""Stream A step 14, fix #3: mirror the v3 GLB fix EXACTLY on the tools blend.
Works from /tmp/streama-step14/daree-tools-fixed2.blend, saves fixed3.
Prints the Face tree's ACTIVE node first (Workbench TEXTURE displays the
active texture as the color — the normal map skin-5_normal is the suspect).
Then: Face BSDF -> plain PBR {tan, metallic 0, roughness 0.5, specular
tint white, specular IOR 0.5, coat 0} with ALL texture nodes removed
(including the Normal chain), exactly like the v3 GLB Face mats 16+27.
Run: blender-5.2.4 -b --factory-startup -noaudio --python fix_tools3.py
"""
import bpy, json, os

SRC = '/tmp/streama-step14/daree-tools-fixed2.blend'
DST = '/tmp/streama-step14/daree-tools-fixed3.blend'
bpy.ops.wm.open_mainfile(filepath=SRC)

face = bpy.data.materials.get("Face")
active = None
after = {}
removed = []
if face is not None and face.use_nodes:
    nt = face.node_tree
    act = nt.nodes.active
    active = {"type": act.type,
              "image": act.image.name if getattr(act, "image", None) else None} \
        if act is not None else None
    bsdf = nt.nodes.get("Principled BSDF")
    if bsdf is not None:
        # Unlink EVERYTHING from the BSDF (incl. Normal), then set plain values.
        for inp in list(bsdf.inputs):
            for lk in list(inp.links):
                nt.links.remove(lk)
        bsdf.inputs["Base Color"].default_value = (0.8, 0.68, 0.6, 1.0)
        bsdf.inputs["Metallic"].default_value = 0.0
        bsdf.inputs["Roughness"].default_value = 0.5
        bsdf.inputs["Specular Tint"].default_value = (1.0, 1.0, 1.0, 1.0)
        bsdf.inputs["Specular IOR Level"].default_value = 0.5
        bsdf.inputs["Coat Weight"].default_value = 0.0
        after = {
            "base_color": list(bsdf.inputs["Base Color"].default_value),
            "metallic": bsdf.inputs["Metallic"].default_value,
            "roughness": bsdf.inputs["Roughness"].default_value,
            "specular_tint": list(bsdf.inputs["Specular Tint"].default_value),
            "normal_linked": len(bsdf.inputs["Normal"].links),
        }
    # Remove every node except BSDF + Output (plain PBR, zero textures).
    keep = {bsdf, nt.nodes.get("Material Output")}
    for n in list(nt.nodes):
        if n not in keep:
            removed.append(n.type + ":" + (n.image.name if getattr(n, "image", None) else ""))
            nt.nodes.remove(n)

bpy.ops.wm.save_as_mainfile(filepath=DST)
print("FIX3-TOOLS-DONE " + json.dumps({
    "active_node_before": active, "face_after": after,
    "removed_nodes": removed, "dst": DST,
    "dst_bytes": os.path.getsize(DST)}), flush=True)
print("DONE", flush=True)
