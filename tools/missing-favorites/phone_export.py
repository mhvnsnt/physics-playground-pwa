import bpy, os, sys
# Run on a COPY of qhala_FIXED.blend, never on the master or the original.
# Usage: blender --background <phone_copy.blend> --python phone_export.py
# Assumes fix_all.py has already run on the master.

# 1) Head: drop Subsurf + Shrinkwrap + CorrectiveSmooth for export, to test
#    whether any of them is what triggers the old glTF "not valid" warning.
#    (First export with only Subsurf/Shrinkwrap removed still warned, so
#    CorrectiveSmooth is the next suspect; if the warning persists, it is
#    reported with that exact test, not hidden.)
head = bpy.data.objects['qhala_head']
for mod in list(head.modifiers):
    if mod.type in ('SUBSURF', 'SHRINKWRAP', 'CORRECTIVE_SMOOTH'):
        print("phone: removing head modifier", mod.type, mod.name)
        head.modifiers.remove(mod)
# Delete WGT control shapes in the phone copy only (they are rig controls,
# not character geometry; one stray WGT mesh slipped into the first fixed GLB).
for o in list(bpy.data.objects):
    if o.name.startswith('WGT'):
        print("phone: deleting WGT control object", o.name)
        bpy.data.objects.remove(o, do_unlink=True)
print("phone head modifiers now:", [(m.type, m.name) for m in head.modifiers])

# 1b) Brows, lashes and eyes: their shapekeys are NOT exported anyway
#     (0 morph targets for them in the GLB, while body has 34 and head 36),
#     so in the phone copy only, clear their shapekeys and then apply
#     Mirror/Subsurf/Mask once by hand. Otherwise the exporter applies the
#     modifier stack a second time on top of the already evaluated mesh,
#     doubling them exactly (Cube 62->124, Cube.002 106->212,
#     Tiny Eye 193/385->386/770 in the first fixed GLB). Body, head,
#     tongue and claws keep their shapekeys and are left alone here.
bpy.ops.object.select_all(action='DESELECT')
for oname in ['qhala_eyebrows', 'qhala_eyelashes', 'qhala_TinyEye']:
    o = bpy.data.objects.get(oname)
    if not o:
        print("phone: missing", oname); continue
    if o.data.shape_keys:
        print("phone: clearing shapekeys for", oname, len(o.data.shape_keys.key_blocks))
        o.shape_key_clear()
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    for m in list(o.modifiers):
        if m.type == 'ARMATURE':
            continue
        print("phone: applying", m.type, "for", oname)
        try:
            bpy.ops.object.modifier_apply(modifier=m.name)
        except Exception as e:
            print("phone: could not apply", m.name, "on", oname, e)
    o.select_set(False)
bpy.ops.object.select_all(action='DESELECT')

# 2) Clean empty vertex groups on body + head (phone copy only)
for oname in ['qhala_body', 'qhala_head']:
    o = bpy.data.objects[oname]
    me = o.data
    removed = []
    for g in list(o.vertex_groups):
        has = False
        for v in me.vertices:
            for gr in v.groups:
                if gr.group == g.index and gr.weight > 0:
                    has = True; break
            if has: break
        if not has:
            gname = g.name
            o.vertex_groups.remove(g); removed.append(gname)
    print(f"phone: {oname} empty groups removed: {len(removed)}")

# 3) Downscale big pictures to 2048 for phone (master keeps 4096)
for im in bpy.data.images:
    if im.size[0] > 2048 or im.size[1] > 2048:
        print(f"phone: downscale {im.name} {list(im.size)} -> 2048")
        try:
            im.scale(2048, 2048)
        except Exception as e:
            print("  downscale failed:", e)
    # eye baked images (if present) are already 512, leave them

# 4) Eye materials for phone: if bake images exist, use them; otherwise fall back to
#    flat sampled colours set by the caller script (see phone_eyes.py). This script
#    only reports what the eye materials currently are.
for mname in ['Tiny Iris 1.3 (Cat Default Constrict)', 'Tiny Sclera 1.3 (Cat Default Constrict)']:
    m = bpy.data.materials.get(mname)
    print("phone eye mat:", mname, "nodes:", [(n.type, n.name) for n in m.node_tree.nodes] if m and m.node_tree else None)

bpy.ops.wm.save_mainfile()
out = "/home/hatch/workspace/missing-favorites-work/qhala/qhala_phone_fixed.glb"
print("phone: exporting GLB to", out)
bpy.ops.export_scene.gltf(
    filepath=out,
    export_format='GLB',
    export_yup=True,
    export_apply=True,
    export_texcoords=True,
    export_normals=True,
    export_materials='EXPORT',
    export_image_format='AUTO',
    export_cameras=False,
    export_lights=False,
    export_animations=False,
    export_morph=True,
    export_skins=True,
)
print("phone: export done, size", os.path.getsize(out))
