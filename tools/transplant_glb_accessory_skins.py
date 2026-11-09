#!/usr/bin/env python3
"""Transplant accessory skins from a base GLB into a baked GLB.

Repairs the Blender glTF importer merging multiple scene-root accessory
rigs into one armature with collapsed root placements (measured on
Poppy: hair rig Root at glTF Y 2.574 and dick rig Root at Y 1.417 both
ended up under one Root at Y -0.213 after a bake round-trip).

The accessory meshes survive a bake with correct geometry/morphs/
weights — only their JOINTS_0 index space (merged skin order), the
skin binding, and the joint node hierarchies are wrong. This tool:
  1. remaps JOINTS_0 of the named accessory meshes from the merged
     skin's order into the base skin's order (bone identity by name),
  2. deletes the merged skin and its joint nodes from the baked file,
  3. copies the base skins' joint-node hierarchies + inverse bind
     matrices in verbatim,
  4. rebinds the accessory mesh nodes to the transplanted skins,
  5. retargets any animation channels that pointed at the removed
     joint nodes to the transplanted node of the same name/skin.

Usage: transplant.py baked.glb base.glb out.glb spec.json
spec: {"accessory": [{"base_skin_joints": 29, "meshes": ["HairMesh"],
                      "root_names": ["Root"]}, ...]}
A base skin is selected by joint count + mesh binding in the base file.
"""
import json
import struct
import sys
from copy import deepcopy

CT_SIZE = {5120: 1, 5121: 1, 5122: 2, 5123: 2, 5125: 4, 5126: 4}
TYPE_N = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}


def parse_glb(data):
    assert data[:4] == b'glTF'
    ln = struct.unpack('<I', data[12:16])[0]
    j = json.loads(data[20:20 + ln])
    off = 20 + ln
    bln, btype = struct.unpack('<I4s', data[off:off + 8])
    assert btype == b'BIN\x00'
    return j, bytearray(data[off + 8:off + 8 + bln])


def write_glb(j, binb):
    js = json.dumps(j, separators=(',', ':')).encode()
    js += b' ' * ((4 - len(js) % 4) % 4)
    binb = bytes(binb)
    binb += b'\x00' * ((4 - len(binb) % 4) % 4)
    total = 12 + 8 + len(js) + 8 + len(binb)
    return (b'glTF' + struct.pack('<II', 2, total)
            + struct.pack('<I', len(js)) + b'JSON' + js
            + struct.pack('<I', len(binb)) + b'BIN\x00' + binb)


def acc_bytes(j, binb, ai):
    a = j['accessors'][ai]
    bv = j['bufferViews'][a['bufferView']]
    start = (bv.get('byteOffset') or 0) + (a.get('byteOffset') or 0)
    n = a['count'] * TYPE_N[a['type']] * CT_SIZE[a['componentType']]
    return start, n, a


def main():
    baked_f, base_f, out_f, spec_f = sys.argv[1:5]
    spec = json.load(open(spec_f))
    bj, bbin = parse_glb(open(baked_f, 'rb').read())
    sj, sbin = parse_glb(open(base_f, 'rb').read())

    # ---- resolve base accessory skins + their mesh bindings -------------
    accs = []  # {skin(base idx), joints_names, meshes, root_old_names}
    for entry in spec['accessory']:
        want = entry['base_skin_joints']
        cands = [i for i, s in enumerate(sj['skins']) if len(s['joints']) == want]
        assert cands, f'no base skin with {want} joints'
        si = cands[0]
        names = [sj['nodes'][jn].get('name') for jn in sj['skins'][si]['joints']]
        accs.append({'base_skin': si, 'names': names,
                     'meshes': entry['meshes'], 'name_set': set(names)})
    # sanity: accessory name sets are disjoint except shared root names
    # identify the merged skin in the baked file: a skin whose joint-name
    # set covers an accessory set but is larger / differently ordered
    merged_idx = None
    merged_names = None
    union = set()
    for a in accs:
        union |= a['name_set']
    for i, s in enumerate(bj.get('skins', [])):
        names = [bj['nodes'][jn].get('name') for jn in s['joints']]
        if union and union.issubset({n for n in names} | {n.rstrip('0123456789').rstrip('.') if n else n for n in names}):
            pass
        # merged = contains accessory bones (Hair/Dick style names) and
        # is NOT identical to any single base accessory/main skin
        if any(n in union for n in names) and len(names) != 425:
            if any(n and ('Hair.' in n or n.startswith('Dick') or n.startswith('Balls')) for n in names):
                merged_idx, merged_names = i, names
    assert merged_idx is not None, 'merged accessory skin not found in baked file'
    print('merged skin:', merged_idx, 'joints:', len(merged_names))
    merged_nodes = set(bj['skins'][merged_idx]['joints'])

    # name normalization for merged bones: second root 'Root.001' -> 'Root'
    def norm(n):
        return 'Root' if n in ('Root.001', 'Root.002') else n

    # which accessory does a merged bone belong to? Ownership is decided
    # by the baked node HIERARCHY: walk each merged joint up to its root
    # joint; a subtree belongs to the accessory whose name set contains
    # any of its bone names (roots themselves may share the name 'Root').
    _parent = {}
    for i, nd in enumerate(bj['nodes']):
        for c in nd.get('children', []):
            _parent[c] = i
    _merged_list = bj['skins'][merged_idx]['joints']
    _merged_set = set(_merged_list)

    def _root_of(jn):
        while _parent.get(jn) in _merged_set:
            jn = _parent[jn]
        return jn

    _subtree = {}
    for jn in _merged_list:
        _subtree.setdefault(_root_of(jn), []).append(jn)
    _shared = set()
    for k, a in enumerate(accs):
        for k2, a2 in enumerate(accs):
            if k2 > k:
                _shared |= a['name_set'] & a2['name_set']
    _root_owner = {}
    for root, members in _subtree.items():
        names = {norm(bj['nodes'][m].get('name')) for m in members} - _shared
        hits = [k for k, a in enumerate(accs) if names & a['name_set']]
        assert len(hits) == 1, (root, hits)
        _root_owner[root] = hits[0]
    _bone_owner = {}
    for jn in _merged_list:
        _bone_owner[bj['nodes'][jn].get('name')] = _root_owner[_root_of(jn)]

    def owner_of(mname):
        return _bone_owner[mname]

    # ---- 1. remap JOINTS_0 on accessory meshes --------------------------
    node_by_name = {}
    for i, n in enumerate(bj['nodes']):
        if 'mesh' in n:
            node_by_name.setdefault(n.get('name'), []).append(i)
    for k, a in enumerate(accs):
        target_order = a['names']
        for mesh_name in a['meshes']:
            for ni in node_by_name.get(mesh_name, []):
                mesh = bj['meshes'][bj['nodes'][ni]['mesh']]
                for prim in mesh['primitives']:
                    ja = prim['attributes'].get('JOINTS_0')
                    if ja is None:
                        continue
                    start, nbytes, acc = acc_bytes(bj, bbin, ja)
                    ct = acc['componentType']
                    fmt = '<H' if ct == 5123 else '<B'
                    sz = CT_SIZE[ct]
                    root_idxs = {jn for jn in _merged_list
                                 if _root_of(jn) == jn}
                    for vi in range(acc['count'] * 4):
                        off = start + vi * sz
                        old = struct.unpack_from(fmt, bbin, off)[0]
                        if _merged_list[old] in root_idxs:
                            # Root weights collapsed onto one merged bone
                            # by name; semantically they belong to THIS
                            # mesh's own rig root.
                            new = target_order.index('Root')
                        else:
                            mname = merged_names[old]
                            assert owner_of(mname) == k, (mesh_name, mname)
                            new = target_order.index(norm(mname))
                        struct.pack_into(fmt, bbin, off, new)
                print('remapped JOINTS_0:', mesh_name, '-> base skin', a['base_skin'])

    # ---- 2/3. remove merged joint nodes, transplant base hierarchies ----
    removed = {}   # old baked node idx -> (acc idx, base name)
    for jn in merged_nodes:
        nm = bj['nodes'][jn].get('name')
        removed[jn] = (owner_of(nm), norm(nm))

    keep_nodes = [i for i in range(len(bj['nodes'])) if i not in merged_nodes]
    remap = {old: new for new, old in enumerate(keep_nodes)}
    new_nodes = [deepcopy(bj['nodes'][i]) for i in keep_nodes]
    for nd in new_nodes:
        if 'children' in nd:
            nd['children'] = [remap[c] for c in nd['children'] if c not in merged_nodes]
        if 'skin' in nd and nd['skin'] == merged_idx:
            del nd['skin']  # accessory mesh nodes get rebound below
    # scene roots
    for sc in bj['scenes']:
        sc['nodes'] = [remap[i] for i in sc['nodes'] if i not in merged_nodes]
    # skins: drop merged, remap joint indices of survivors
    new_skins = []
    skin_remap = {}
    for i, s in enumerate(bj['skins']):
        if i == merged_idx:
            continue
        skin_remap[i] = len(new_skins)
        ns = deepcopy(s)
        ns['joints'] = [remap[j] for j in s['joints']]
        if 'skeleton' in ns and ns['skeleton'] in remap:
            ns['skeleton'] = remap[ns['skeleton']]
        new_skins.append(ns)
    for nd in new_nodes:
        if 'skin' in nd and nd['skin'] in skin_remap:
            nd['skin'] = skin_remap[nd['skin']]
    bj['nodes'] = new_nodes
    bj['skins'] = new_skins

    # transplant: append base joint nodes for each accessory skin
    transplanted = {}  # (acc idx, base name) -> new node idx
    new_skin_idx = {}
    for k, a in enumerate(accs):
        sskin = sj['skins'][a['base_skin']]
        base_joints = sskin['joints']
        idx_map = {}
        for bjnt in base_joints:
            idx_map[bjnt] = len(bj['nodes'])
            nd = deepcopy(sj['nodes'][bjnt])
            bj['nodes'].append(nd)
            transplanted[(k, sj['nodes'][bjnt].get('name'))] = idx_map[bjnt]
        joint_set = set(base_joints)
        for bjnt in base_joints:
            nd = bj['nodes'][idx_map[bjnt]]
            if 'children' in nd:
                nd['children'] = [idx_map[c] for c in nd['children'] if c in joint_set]
        # roots: joints whose parent within the set doesn't exist
        childset = set()
        for bjnt in base_joints:
            for c in sj['nodes'][bjnt].get('children', []):
                if c in joint_set:
                    childset.add(c)
        for sc in bj['scenes']:
            for bjnt in base_joints:
                if bjnt not in childset:
                    sc['nodes'].append(idx_map[bjnt])
        # IBM accessor copy
        s0, n0, _ = acc_bytes(sj, sbin, sskin['inverseBindMatrices'])
        pad = (4 - len(bbin) % 4) % 4
        bbin.extend(b'\x00' * pad)
        new_bv = len(bj['bufferViews'])
        bj['bufferViews'].append({'buffer': 0, 'byteOffset': len(bbin), 'byteLength': n0})
        bbin.extend(sbin[s0:s0 + n0])
        new_acc = len(bj['accessors'])
        bj['accessors'].append({'bufferView': new_bv, 'componentType': 5126,
                                'count': len(base_joints), 'type': 'MAT4'})
        ns = {'joints': [idx_map[j] for j in base_joints],
              'inverseBindMatrices': new_acc}
        if 'name' in sskin:
            ns['name'] = sskin['name']
        new_skin_idx[k] = len(bj['skins'])
        bj['skins'].append(ns)
    bj['buffers'][0]['byteLength'] = len(bbin)

    # ---- 4. rebind accessory mesh nodes ---------------------------------
    for k, a in enumerate(accs):
        for mesh_name in a['meshes']:
            for nd in bj['nodes']:
                if nd.get('name') == mesh_name and 'mesh' in nd:
                    nd['skin'] = new_skin_idx[k]
                    print('rebound', mesh_name, '-> skin', new_skin_idx[k])

    # ---- 5. retarget animation channels off removed nodes ---------------
    for anim in bj.get('animations', []):
        for ch in anim['channels']:
            t = ch['target']
            if t['node'] in removed:
                key = removed[t['node']]
                t['node'] = transplanted[key]
            elif t['node'] in remap:
                t['node'] = remap[t['node']]
    print('transplant done ->', out_f)
    open(out_f, 'wb').write(write_glb(bj, bbin))


if __name__ == '__main__':
    main()
