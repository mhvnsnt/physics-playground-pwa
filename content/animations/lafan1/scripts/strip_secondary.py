#!/usr/bin/env python3
"""Keep ONLY the retarget-mapped primary channels in an injected clip.
retarget_inject.py appends SECONDARY_EXPAND channels (twist/finger/toe
propagation, incl. a sin-phase finger curl) that are NOT in the source BVH.
REAL-SOURCE-ONLY: the shipped clip must be pure retargeted mocap, so
secondaries are stripped here and the strip is recorded (channel counts
before/after). The animation extras 'mapped' dict names the primaries.
Usage: strip_secondary.py <in.glb> <out.glb>"""
import json, struct, sys
def load(p):
    b = open(p, 'rb').read(); assert b[:4] == b'glTF'
    o = 12; js = None; bin_ = None
    while o < len(b):
        L, t = struct.unpack_from('<II', b, o); c = b[o+8:o+8+L]
        if t == 0x4E4F534A: js = json.loads(c)
        elif t == 0x004E4942: bin_ = c
        o += 8 + L
    return js, bin_
def main():
    src, dst = sys.argv[1], sys.argv[2]
    js, bin_ = load(src)
    an = js['animations'][0]
    mapped = an.get('extras', {}).get('mapped', {})
    keep_nodes = set()
    for name in mapped.values():
        for i, n in enumerate(js['nodes']):
            if n.get('name') == name: keep_nodes.add(i)
    before = len(an['channels'])
    an['channels'] = [c for c in an['channels'] if c['target'].get('node') in keep_nodes]
    used = {c['sampler'] for c in an['channels']}
    an['samplers'] = [s for i, s in enumerate(an['samplers']) if i in used]
    # reindex samplers
    remap = {old: new for new, old in enumerate(sorted(used))}
    for c in an['channels']: c['sampler'] = remap[c['sampler']]
    an['extras']['secondary_stripped'] = True
    an['extras']['channels_before_strip'] = before
    jb = json.dumps(js, separators=(',', ':')).encode()
    while len(jb) % 4: jb += b' '
    binb = bin_ or b''
    total = 12 + 8 + len(jb) + 8 + len(binb)
    with open(dst, 'wb') as f:
        f.write(struct.pack('<III', 0x46546C67, 2, total))
        f.write(struct.pack('<II', len(jb), 0x4E4F534A)); f.write(jb)
        f.write(struct.pack('<II', len(binb), 0x004E4942)); f.write(binb)
    print(f'STRIP {src}: channels {before} -> {len(an["channels"])}, kept nodes {sorted(keep_nodes)}')
if __name__ == '__main__':
    main()
