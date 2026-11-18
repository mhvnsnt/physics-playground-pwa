"""Stream A step 14: fix daree-tools.blend the same way the v3 GLBs were fixed.
- Delete the three duplicate meshes by STRIPPED name (DAZ names carry padding
  spaces): T'AU (static body dupe), Mouth (static; keep Mouth.APPLIED),
  WaterCasteNeck (Genesis8Female.004 head shell, skinned to rig).
- Fix the rigged body's Face material to plain-PBR tan: unlink any image
  texture on Base Color (the black 'Mark' decal) and on Metallic/Roughness
  (the red FSLulsShadowShmr10a blush map miswired as metallicRoughness in the
  GLB), set Base Color factor [0.8, 0.68, 0.6, 1], Metallic 0, Roughness 0.5.
- Save to /tmp/streama-step14/daree-tools-fixed.blend. Original untouched.
Run: blender-5.2.3 -b --factory-startup -noaudio --python fix_tools.py
"""
import bpy, json, os

SRC = '/home/hatch/workspace/_ceiling-100-20261116/build/w17-rollout/tools/daree-tools.blend'
DST = '/tmp/streama-step14/daree-tools-fixed.blend'
SKIN = [0.8, 0.68, 0.6, 1.0]
DUPE_NAMES = {"T'AU", "Mouth", "WaterCasteNeck"}
DUPE_MESHES = {"Genesis8Female", "Genesis9Mouth", "Genesis8Female.004"}

os.makedirs(os.path.dirname(DST), exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=SRC)

# --- 1. Face material node-tree dump (before fix) ---
# Trace upstream from each BSDF input (up to 3 levels) so MIX /
# SEPARATE_COLOR chains reveal the TEX_IMAGE nodes behind them.
def trace(inp, depth=0, seen=None):
    if inp is None or depth > 3:
        return None
    if seen is None:
        seen = set()
    link = inp.links[0] if inp.links else None
    if link is None:
        v = inp.default_value
        return {"value": list(v) if hasattr(v, "__len__") else v}
    n = link.from_node
    if id(n) in seen:
        return {"from": n.type, "cycle": True}
    seen.add(id(n))
    d = {"from": n.type}
    if getattr(n, "image", None) is not None:
        d["image"] = n.image.name
    for sub in ("Color1", "Color2", "Color", "Image"):
        s = n.inputs.get(sub)
        if s is not None and s.links:
            d[sub] = trace(s, depth + 1, seen)
    return d

face = bpy.data.materials.get("Face")
tree_before = {}
if face is not None and face.use_nodes:
    bsdf = face.node_tree.nodes.get("Principled BSDF")
    if bsdf is not None:
        for inp_name in ("Base Color", "Metallic", "Roughness", "Normal"):
            tree_before[inp_name] = trace(bsdf.inputs.get(inp_name))
print("FACE-TREE-BEFORE " + json.dumps(tree_before), flush=True)

# --- 2. Delete dupes (stripped-name match; exact "Mouth" only) ---
deleted = []
for ob in list(bpy.data.objects):
    if ob.type == 'MESH' and ob.name.strip() in DUPE_NAMES:
        deleted.append({"name": ob.name, "mesh": ob.data.name,
                        "verts": len(ob.data.vertices)})
        bpy.data.objects.remove(ob, do_unlink=True)
# Remove their mesh datablocks if now unused (only the dupe mesh names).
# BUGFIX: capture the name BEFORE remove() — accessing m.name after the
# struct is removed raises ReferenceError (killed the 17:34 run).
removed_meshes = []
for m in list(bpy.data.meshes):
    if m.name in DUPE_MESHES and m.users == 0:
        mname = m.name
        bpy.data.meshes.remove(m)
        removed_meshes.append(mname)

# --- 3. Fix Face material (plain-PBR tan, mirrors v3 GLB fix) ---
face_after = {}
if face is not None and face.use_nodes:
    bsdf = face.node_tree.nodes.get("Principled BSDF")
    if bsdf is not None:
        # Unlink Base Color image texture (black 'Mark' decal) if linked.
        bc = bsdf.inputs.get("Base Color")
        if bc is not None:
            for link in list(bc.links):
                face.node_tree.links.remove(link)
            bc.default_value = tuple(SKIN)
        # Unlink Metallic / Roughness image textures (red blush-map risk).
        for inp_name, val in (("Metallic", 0.0), ("Roughness", 0.5)):
            inp = bsdf.inputs.get(inp_name)
            if inp is not None:
                for link in list(inp.links):
                    face.node_tree.links.remove(link)
                inp.default_value = val
        # Remove the known-bad texture nodes from the Face tree entirely so
        # no other socket can pull them in (black 'Mark' decal; red
        # FSLulsShadowShmr10a blush map). Other textures (normal etc.) stay.
        bad_removed = []
        for n in list(face.node_tree.nodes):
            if n.type == 'TEX_IMAGE' and n.image is not None \
                    and n.image.name in ("Mark", "FSLulsShadowShmr10a"):
                bad_removed.append(n.image.name)
                face.node_tree.nodes.remove(n)
        face_after = {
            "base_color": list(bsdf.inputs["Base Color"].default_value),
            "metallic": bsdf.inputs["Metallic"].default_value,
            "roughness": bsdf.inputs["Roughness"].default_value,
            "base_color_linked": len(bsdf.inputs["Base Color"].links),
            "metallic_linked": len(bsdf.inputs["Metallic"].links),
            "roughness_linked": len(bsdf.inputs["Roughness"].links),
            "bad_tex_nodes_removed": bad_removed,
        }
# Drop Face.001 if it lost all users when T'AU was deleted.
face001 = bpy.data.materials.get("Face.001")
face001_removed = False
if face001 is not None and face001.users == 0:
    bpy.data.materials.remove(face001)
    face001_removed = True

n_mesh = sum(1 for o in bpy.data.objects if o.type == 'MESH')
remaining_dupes = [o.name for o in bpy.data.objects
                   if o.type == 'MESH' and o.name.strip() in DUPE_NAMES]

bpy.ops.wm.save_as_mainfile(filepath=DST)
print("FIX-TOOLS-DONE " + json.dumps({
    "deleted": deleted, "removed_meshes": removed_meshes,
    "face_tree_before": tree_before, "face_after": face_after,
    "face001_removed": face001_removed,
    "n_mesh_objects": n_mesh, "remaining_dupes": remaining_dupes,
    "dst": DST}), flush=True)
print("DONE", flush=True)
