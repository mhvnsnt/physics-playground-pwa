#!/usr/bin/env python3
"""Diagnose a GLB file without Blender: skins, joints, meshes, morphs, animations, images.
Writes JSON summary to stdout. Usage: python3 diagnose_glb.py <file.glb>"""
import json, struct, sys

def load_glb(path):
    with open(path, 'rb') as f:
        data = f.read()
    magic, version, length = struct.unpack('<III', data[:12])
    assert magic == 0x46546C67, 'not a GLB'
    clen, ctype = struct.unpack('<II', data[12:20])
    assert ctype == 0x4E4F534A, 'first chunk not JSON'
    js = json.loads(data[20:20+clen])
    return js, len(data)

def main(path):
    js, fsize = load_glb(path)
    out = {'file': path, 'size_bytes': fsize}
    out['asset'] = js.get('asset', {})
    nodes = js.get('nodes', [])
    meshes = js.get('meshes', [])
    skins = js.get('skins', [])
    anims = js.get('animations', [])
    images = js.get('images', [])
    out['counts'] = {
        'nodes': len(nodes), 'meshes': len(meshes), 'skins': len(skins),
        'animations': len(anims), 'images': len(images),
        'materials': len(js.get('materials', [])),
        'accessors': len(js.get('accessors', [])),
    }
    # skins: joint counts
    out['skins_detail'] = [{'joints': len(s.get('joints', [])), 'skeleton': s.get('skeleton')} for s in skins]
    # meshes: primitives, skinned?, morph targets, vertex counts
    md = []
    for mi, m in enumerate(meshes):
        prims = []
        for p in m.get('primitives', []):
            acc = js['accessors'][p['attributes']['POSITION']]
            prims.append({
                'verts': acc.get('count'),
                'skinned': 'JOINTS_0' in p.get('attributes', {}),
                'morph_targets': len(p.get('targets', [])),
                'material': p.get('material'),
            })
        md.append({'name': m.get('name'), 'primitives': prims, 'weights': m.get('weights')})
    out['meshes_detail'] = md
    # any mesh node with skin?
    skinned_nodes = [n.get('name') for n in nodes if 'skin' in n]
    out['skinned_nodes'] = skinned_nodes
    out['static_mesh_nodes'] = [n.get('name') for n in nodes if 'mesh' in n and 'skin' not in n]
    # animations: name, channels, duration estimate from max input accessor
    ad = []
    for a in anims:
        chans = len(a.get('channels', []))
        # max time: find samplers' input accessor max
        dur = None
        for s in a.get('samplers', []):
            acc = js['accessors'][s['input']]
            mx = acc.get('max', [None])[0]
            if mx is not None and (dur is None or mx > dur):
                dur = mx
        ad.append({'name': a.get('name'), 'channels': chans, 'duration_s': dur,
                   'samplers': len(a.get('samplers', []))})
    out['animations_detail'] = ad
    # node names sample (armature roots)
    out['node_names_sample'] = [n.get('name') for n in nodes[:12]]
    # images: names + mime
    out['images_detail'] = [{'name': i.get('name'), 'mime': i.get('mimeType'), 'bufferView': i.get('bufferView')} for i in images[:20]]
    out['images_total'] = len(images)
    print(json.dumps(out, indent=1))

if __name__ == '__main__':
    main(sys.argv[1])
