# Blender-first Pond: start from the UV-fixed v2 working .blend, remove the
# second foreign crotch piece (Mesh0000_003, boots-textured, centroid at hip
# height, no foot weights - NOT foot boots), purge its orphan material/image,
# audit material->image mapping + UV layers + rig, then export a phone GLB
# with explicit settings. Originals untouched; this writes only to
# ~/workspace/blender-first-work/.
import bpy, json, os
OUT = "/home/hatch/workspace/blender-first-work"
SRC = "/home/hatch/workspace/pond-fix-work/pond_fixed_v2_work.blend"
bpy.ops.wm.open_mainfile(filepath=SRC)

def mesh_audit():
    out = {}
    for o in bpy.data.objects:
        if o.type != 'MESH':
            continue
        mats = []
        for slot in o.data.materials:
            if slot is None:
                mats.append(None); continue
            imgs = []
            if slot.use_nodes and slot.node_tree:
                for n in slot.node_tree.nodes:
                    if n.type == 'TEX_IMAGE' and n.image is not None:
                        imgs.append(n.image.name)
            mats.append({"material": slot.name, "images": imgs})
        uvs = {}
        for uv in o.data.uv_layers:
            us = [lp.uv[0] for lp in uv.data]; vs = [lp.uv[1] for lp in uv.data]
            uvs[uv.name] = {"loops": len(uv.data), "u": [round(min(us), 4), round(max(us), 4)],
                            "v": [round(min(vs), 4), round(max(vs), 4)],
                            "outside01": sum(1 for u, v in zip(us, vs) if u < 0 or u > 1 or v < 0 or v > 1)}
        out[o.name] = {"verts": len(o.data.vertices), "materials": mats, "uvs": uvs,
                       "vertex_groups": [g.name for g in o.vertex_groups]}
    return out

removed = []
for name in ["Mesh0000_003", "Icosphere"]:
    o = bpy.data.objects.get(name)
    if o:
        me = o.data if o.type == 'MESH' else None
        bpy.data.objects.remove(o, do_unlink=True)
        if me is not None and me.users == 0:
            bpy.data.meshes.remove(me)
        removed.append(name)
# Purge orphan materials/images (boots should become orphan now)
for m in list(bpy.data.materials):
    if m.users == 0:
        bpy.data.materials.remove(m)
for im in list(bpy.data.images):
    if im.users == 0:
        bpy.data.images.remove(im)
arms = [(o.name, len(o.data.bones)) for o in bpy.data.objects if o.type == 'ARMATURE']
report = {"source_blend": SRC, "removed": removed,
          "meshes": mesh_audit(),
          "materials_after": sorted(m.name for m in bpy.data.materials),
          "images_after": sorted(i.name for i in bpy.data.images),
          "armatures": arms}
blend_out = os.path.join(OUT, "pond_blenderfirst_work.blend")
bpy.ops.wm.save_as_mainfile(filepath=blend_out)
glb_out = os.path.join(OUT, "pond_blenderfirst.glb")
bpy.ops.export_scene.gltf(
    filepath=glb_out, export_format='GLB',
    export_copyright='', export_texcoords=True, export_normals=True,
    export_tangents=False, export_materials='EXPORT',
    export_animations=False, export_force_sampling=False,
    export_apply=False, export_yup=True,
    export_image_format='AUTO', export_draco_mesh_compression_enable=False,
)
report["blend_out"] = blend_out
report["glb_out"] = glb_out
report["glb_bytes"] = os.path.getsize(glb_out)
json.dump(report, open(os.path.join(OUT, "pond_blenderfirst_audit.json"), "w"), indent=1)
print(json.dumps(report, indent=1))
print("EXPORTED", glb_out, report["glb_bytes"])
