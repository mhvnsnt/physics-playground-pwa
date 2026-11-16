#!/usr/bin/env python3
"""Audit GLB animation channels by VALUE VARIANCE (not just track existence).

For every animation clip in a .glb, per channel:
  - reads the sampler output accessor (the actual keyframe values)
  - computes the per-component range (max-min) of the keyed values
  - classifies the target node: MOVING / TRACKED-BUT-FLAT / (nodes with no
    channel at all are listed as UNTRACKED)
  - for rotation channels that are FLAT, reports whether the flat value
    equals the node's rest (bind) rotation -- i.e. the arm was exported
    frozen at bind pose.

Usage:
  python3 audit_glb_anim_variance.py <file.glb|https://url> [...]
Output: JSON on stdout (one object per file), human summary on stderr.

Pure stdlib. Thresholds: rotation component range > 0.02 or translation
range > 0.002 or scale range > 0.02 counts as MOVING.
"""
import json, math, struct, sys, urllib.request

CT = {5120: ('b', 1), 5121: ('B', 1), 5122: ('h', 2), 5123: ('H', 2),
      5125: ('I', 4), 5126: ('f', 4)}
NCOMP = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}
ROT_EPS, TRANS_EPS, SCALE_EPS = 0.02, 0.002, 0.02


def load_glb(src):
    if src.startswith('http://') or src.startswith('https://'):
        import subprocess, tempfile, os
        with tempfile.NamedTemporaryFile(suffix='.glb', delete=False) as tf:
            tmp = tf.name
        try:
            hdr = tmp + '.hdr'
            subprocess.run(['curl', '-sL', '--retry', '3', '-A',
                            'Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 Chrome/120 Safari/537.36',
                            '-D', hdr, '-o', tmp, src], check=True)
            ctype = 'model/gltf-binary'
            with open(hdr) as hf:
                for line in hf:
                    if line.lower().startswith('content-type:'):
                        ctype = line.split(':', 1)[1].strip()
            with open(tmp, 'rb') as f:
                return f.read(), ctype
        finally:
            for p in (tmp, tmp + '.hdr'):
                if os.path.exists(p): os.unlink(p)
    with open(src, 'rb') as f:
        return f.read(), 'model/gltf-binary'


def parse_glb(data):
    magic, version, length = struct.unpack_from('<III', data, 0)
    if magic != 0x46546C67:
        raise ValueError('not a GLB (magic %08x) -- likely an HTML error page' % magic)
    off = 12
    gltf = binchunk = None
    while off < length:
        clen, ctype = struct.unpack_from('<II', data, off)
        chunk = data[off + 8: off + 8 + clen]
        if ctype == 0x4E4F534A:
            gltf = json.loads(chunk.decode('utf-8'))
        elif ctype == 0x004E4942:
            binchunk = chunk
        off += 8 + clen
    return gltf, binchunk


def accessor_values(gltf, binchunk, ai):
    acc = gltf['accessors'][ai]
    if 'bufferView' not in acc:
        # Sparse / unbacked accessor: glTF defines its values as zero.
        return [(0.0,) * NCOMP[acc['type']] for _ in range(acc['count'])], acc
    bv = gltf['bufferViews'][acc['bufferView']]
    start = bv.get('byteOffset', 0) + acc.get('byteOffset', 0)
    fmt, sz = CT[acc['componentType']]
    ncomp = NCOMP[acc['type']]
    count = acc['count']
    stride = bv.get('byteStride') or sz * ncomp
    vals = []
    for i in range(count):
        base = start + i * stride
        vals.append(struct.unpack_from('<' + fmt * ncomp, binchunk, base))
    return vals, acc


def audit(src):
    data, ctype = load_glb(src)
    out = {'source': src, 'bytes': len(data), 'content_type': ctype}
    try:
        gltf, binchunk = parse_glb(data)
    except Exception as e:
        out['error'] = str(e)
        return out
    ext = gltf.get('extensionsUsed') or []
    if 'EXT_meshopt_compression' in ext:
        # The binary chunk holds meshopt-COMPRESSED buffers; the plain
        # offsets in bufferViews point into the DECODED fallback buffer.
        # Reading the raw chunk as floats yields garbage that mimics
        # motion (this bug shipped a wrong 'corrupt time track' claim
        # for Ryusan/Tobi on 2026-11-08 — their clips are fine).
        # Refuse to guess: decode first (gltf-transform + MeshoptDecoder)
        # or read the accessor min/max, never the raw bytes.
        out['error'] = 'EXT_meshopt_compression: raw-byte audit invalid for this file — decode with meshopt first'
        out['meshopt'] = True
        out['clips'] = []
        for anim in gltf.get('animations', []):
            mx = 0.0
            for smp in anim.get('samplers', []):
                acc = gltf['accessors'][smp['input']]
                if acc.get('max'):
                    mx = max(mx, acc['max'][0])
            out['clips'].append({'name': anim.get('name', '(unnamed)'),
                                 'channel_count': len(anim.get('channels', [])),
                                 'duration_s_from_accessor_minmax': mx,
                                 'summary': {'note': 'meshopt — variance not measured from raw bytes'}})
        return out
    nodes = gltf.get('nodes', [])
    names = [n.get('name', 'node%d' % i) for i, n in enumerate(nodes)]
    out['node_count'] = len(nodes)
    out['clips'] = []
    for anim in gltf.get('animations', []):
        clip = {'name': anim.get('name', '(unnamed)'), 'channel_count': len(anim.get('channels', [])),
                'nodes': {}}
        dur = 0.0
        for ch in anim.get('channels', []):
            sampler = anim['samplers'][ch['sampler']]
            times, _ = accessor_values(gltf, binchunk, sampler['input'])
            tvals = [t[0] for t in times]
            dur = max(dur, max(tvals) if tvals else 0.0)
            vals, acc = accessor_values(gltf, binchunk, sampler['output'])
            node_i = ch['target']['node']
            path = ch['target']['path']
            ncomp = len(vals[0]) if vals else 0
            ranges = [max(v[c] for v in vals) - min(v[c] for v in vals) for c in range(ncomp)] if vals else []
            eps = ROT_EPS if path == 'rotation' else TRANS_EPS if path == 'translation' else SCALE_EPS
            moving = any(r > eps for r in ranges)
            rec = clip['nodes'].setdefault(names[node_i], {'paths': {}})
            entry = {'range': [round(r, 5) for r in ranges], 'moving': moving, 'keys': len(vals)}
            if path == 'rotation' and vals and not moving:
                q0 = vals[0]
                rest = nodes[node_i].get('rotation', [0, 0, 0, 1])
                entry['flat_value'] = [round(x, 4) for x in q0]
                entry['rest_rotation'] = [round(x, 4) for x in rest]
                entry['flat_equals_bind'] = all(abs(q0[c] - rest[c]) < 1e-3 for c in range(4))
            rec['paths'][path] = entry
        clip['duration_s'] = round(dur, 3)
        tracked = set(clip['nodes'])
        arm_like = [n for n in names if any(k in n.lower() for k in
                    ('arm', 'shoulder', 'clavicle', 'elbow', 'hand', 'forearm'))]
        def node_state(n):
            if n not in tracked:
                return 'UNTRACKED'
            return 'MOVING' if any(p['moving'] for p in clip['nodes'][n]['paths'].values()) else 'TRACKED-BUT-FLAT'
        clip['summary'] = {
            'tracked_nodes': len(tracked),
            'moving_nodes': sum(1 for n in tracked if node_state(n) == 'MOVING'),
            'flat_nodes': sum(1 for n in tracked if node_state(n) == 'TRACKED-BUT-FLAT'),
            'untracked_nodes': len(names) - len(tracked),
            'arm_nodes': {n: node_state(n) for n in arm_like},
        }
        out['clips'].append(clip)
    return out


if __name__ == '__main__':
    results = [audit(s) for s in sys.argv[1:]]
    for r in results:
        if 'error' in r:
            print('%s: ERROR %s' % (r['source'], r['error']), file=sys.stderr)
            continue
        for c in r.get('clips', []):
            s = c['summary']
            print('%s clip=%s dur=%ss ch=%s tracked=%d moving=%d flat=%d untracked=%d' % (
                r['source'].split('/')[-1], c['name'], c['duration_s'], c['channel_count'],
                s['tracked_nodes'], s['moving_nodes'], s['flat_nodes'], s['untracked_nodes']),
                file=sys.stderr)
            flat_arms = [n for n, st in s['arm_nodes'].items() if st != 'MOVING']
            print('  arm nodes NOT moving: %s' % (flat_arms or 'none'), file=sys.stderr)
    print(json.dumps(results, indent=1))
