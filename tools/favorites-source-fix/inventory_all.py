#!/usr/bin/env python3
# Inventory ALL THREE originals in ONE Blender invocation (slot-efficient).
# Usage: blender --background --python inventory_all.py -- --jobs <jobs.json> --outdir <dir>
# jobs.json: [{"model": "qhala", "blend": "/abs/path.blend"}, ...]
# Opens each blend read-only (factory settings, no save), dumps inventory JSON.
import bpy, json, sys, os, resource, struct
def _rss_mb():
    return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 1)

argv = sys.argv[sys.argv.index('--') + 1:]
jobs_path = argv[argv.index('--jobs') + 1]
outdir = argv[argv.index('--outdir') + 1]
os.makedirs(outdir, exist_ok=True)
jobs = json.load(open(jobs_path))

def _file_image_size(path):
    """Read WxH from a PNG/JPEG file header WITHOUT loading pixels.
    (Blender's img.size loads the image into RAM — 73 x 4096px textures
    ballooned the inventory to a 3.9 GB peak and got it OOM-killed twice.)"""
    try:
        with open(path, 'rb') as f:
            head = f.read(2)
            if head == b'\xff\xd8':  # JPEG: scan for a SOF marker
                f.seek(2)
                while True:
                    b = f.read(1)
                    if not b or b != b'\xff':
                        return None
                    m = f.read(1)
                    if not m:
                        return None
                    if m in (b'\xd8', b'\x01') or 0xd0 <= m[0] <= 0xd7:
                        continue
                    if m in (b'\xc0', b'\xc1', b'\xc2', b'\xc3', b'\xc5',
                             b'\xc6', b'\xc7', b'\xc9', b'\xca', b'\xcb',
                             b'\xcd', b'\xce', b'\xcf'):
                        f.read(2)  # segment length (was the bug: skipped it)
                        f.read(1)  # precision
                        h, w = struct.unpack('>HH', f.read(4))
                        return [w, h]
                    ln = struct.unpack('>H', f.read(2))[0]
                    f.seek(ln - 2, 1)
            if head == b'\x89P':
                f.seek(16)
                w, h = struct.unpack('>II', f.read(8))
                return [w, h]
    except Exception:
        return None
    return None

def img_info(img):
    # NEVER touch img.size / img.pixels here: either loads the texture
    # into RAM. Size comes from the file header on disk instead.
    fp = img.filepath
    size, on_disk = [0, 0], False
    if fp:
        p = bpy.path.abspath(fp)
        if os.path.isfile(p):
            on_disk = True
            s = _file_image_size(p)
            if s:
                size = s
    return {'name': img.name, 'size': size,
            'packed': img.packed_file is not None,
            'filepath': fp, 'has_data': img.has_data, 'on_disk': on_disk}

for job in jobs:
    model, path = job['model'], job['blend']
    print('INVENTORY_OPEN', model, path, 'size', os.path.getsize(path), flush=True)
    bpy.ops.wm.open_mainfile(filepath=path)
    inv = {'model': model, 'blend': path, 'size_bytes': os.path.getsize(path)}
    inv['objects_total'] = len(bpy.data.objects)
    inv['actions'] = [{'name': a.name, 'frame_range': list(a.frame_range),
                       'fcurves': len(a.fcurves)} for a in bpy.data.actions]
    inv['armatures'] = []
    for ob in bpy.data.objects:
        if ob.type == 'ARMATURE':
            inv['armatures'].append({'name': ob.name, 'bones': len(ob.data.bones),
                                     'pose_bones': len(ob.pose.bones),
                                     'hidden': ob.hide_render})
    inv['meshes'] = []
    for ob in bpy.data.objects:
        if ob.type != 'MESH':
            continue
        print('INVENTORY_MESH', model, ob.name, 'verts', len(ob.data.vertices),
              'rss_mb', _rss_mb(), flush=True)
        me = ob.data
        sk = me.shape_keys
        keys = [k.name for k in sk.key_blocks] if sk else []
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
        # vertex-group weight summary: max weight per group (top 8).
        # SINGLE pass over vertices (2026-11-06 fix): the old code ran one
        # full vertex scan PER GROUP — O(groups x verts) bpy-wrapper churn
        # that ballooned RSS until the OOM killer SIGKILLed the run (rc=137
        # on both Adri and Kiriko inventories, 2026-11-06 01:18/01:23 UTC).
        vg_max = {}
        for v in me.vertices:
            for w in v.groups:
                if w.weight > vg_max.get(w.group, 0.0):
                    vg_max[w.group] = w.weight
        vg = [{'name': g.name, 'max_weight': round(vg_max.get(g.index, 0.0), 3)}
              for g in ob.vertex_groups]
        vg.sort(key=lambda x: -x['max_weight'])
        inv['meshes'].append({'name': ob.name, 'data_name': me.name,
                              'verts': len(me.vertices), 'polygons': len(me.polygons),
                              'shape_keys_total': len(keys),
                              'shape_keys': keys,
                              'modifiers': mods, 'materials': mats,
                              'hide_render': ob.hide_render,
                              'vertex_groups_top': vg[:8],
                              'vertex_groups_total': len(ob.vertex_groups)})
    inv['images_total'] = len(bpy.data.images)
    inv['images'] = [img_info(i) for i in bpy.data.images]
    inv['materials_total'] = len(bpy.data.materials)
    out = os.path.join(outdir, model + '_inventory.json')
    with open(out, 'w') as f:
        json.dump(inv, f, indent=1)
    print('INVENTORY_DONE', model, 'objects:', inv['objects_total'],
          'armatures:', [(a['name'], a['bones']) for a in inv['armatures']],
          'actions:', [a['name'] for a in inv['actions']],
          'meshes:', [(m['name'], m['verts'], 'keys=%d' % m['shape_keys_total']) for m in inv['meshes']],
          'images:', inv['images_total'], flush=True)
print('INVENTORY_ALL_DONE', flush=True)
