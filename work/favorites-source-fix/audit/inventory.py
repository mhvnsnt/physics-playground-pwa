#!/usr/bin/env python3
# Blender inventory of an original .blend — FAST, read-only, no renders.
# Usage: blender --background <blend> --python inventory.py -- --out <json>
# Opens the file as-is, dumps objects/armatures/actions/shapekeys/images/modifiers.
import bpy, json, sys, os

argv = sys.argv[sys.argv.index('--') + 1:]
out_path = argv[argv.index('--out') + 1]

def img_info(img):
    return {'name': img.name, 'size': list(img.size), 'packed': img.packed_file is not None,
            'filepath': img.filepath, 'has_data': img.has_data}

inv = {'blend': bpy.data.filepath, 'size_bytes': os.path.getsize(bpy.data.filepath)}
inv['objects_total'] = len(bpy.data.objects)
inv['actions'] = [{'name': a.name, 'frame_range': list(a.frame_range),
                   'fcurves': len(a.fcurves)} for a in bpy.data.actions]
inv['armatures'] = []
for ob in bpy.data.objects:
    if ob.type == 'ARMATURE':
        inv['armatures'].append({'name': ob.name, 'bones': len(ob.data.bones),
                                 'pose_bones': len(ob.pose.bones),
                                 'hidden': ob.hide_render,
                                 'bone_names_sample': [b.name for b in ob.data.bones[:8]]})
inv['meshes'] = []
for ob in bpy.data.objects:
    if ob.type != 'MESH':
        continue
    me = ob.data
    sk = me.shape_keys
    keys = []
    if sk:
        keys = [{'name': k.name, 'value': round(k.value, 3)} for k in sk.key_blocks]
    mods = [{'name': m.name, 'type': m.type,
             'object': m.object.name if getattr(m, 'object', None) else None,
             'vertex_group': getattr(m, 'vertex_group', '')} for m in ob.modifiers]
    mats = []
    for slot in ob.material_slots:
        if slot.material is None:
            continue
        imgs = []
        if slot.material.use_nodes:
            for n in slot.material.node_tree.nodes:
                if n.type == 'TEX_IMAGE' and n.image is not None:
                    imgs.append(img_info(n.image))
        mats.append({'name': slot.material.name, 'images': imgs})
    inv['meshes'].append({'name': ob.name, 'verts': len(me.vertices),
                          'polygons': len(me.polygons),
                          'shape_keys_total': len(keys),
                          'shape_keys_sample': [k['name'] for k in keys[:6]],
                          'shape_keys_all': [k['name'] for k in keys],
                          'modifiers': mods, 'materials': mats,
                          'hide_render': ob.hide_render,
                          'vertex_groups': len(ob.vertex_groups)})
inv['images_total'] = len(bpy.data.images)
inv['images'] = [img_info(i) for i in bpy.data.images]
inv['materials_total'] = len(bpy.data.materials)
with open(out_path, 'w') as f:
    json.dump(inv, f, indent=1)
print('INVENTORY DONE', out_path, 'objects:', inv['objects_total'],
      'armatures:', [(a['name'], a['bones']) for a in inv['armatures']],
      'actions:', [a['name'] for a in inv['actions']],
      'meshes:', len(inv['meshes']), 'images:', inv['images_total'])
