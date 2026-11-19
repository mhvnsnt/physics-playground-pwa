#!/usr/bin/env python3
"""merge_caches.py — assembled render data from the physics base + pass6
caches + gaze ch + cheek corr. Idempotent: safe to re-run as caches grow;
always rebuilds from the physics base so merge order is deterministic."""
import json, os, sys

W = '/home/hatch/workspace/_mouth-tongue-physics-20261109/work'
P = W + '/probes'
CACHE_FILES = ['pass6_cache.json', 'pass6_cache_w1.json', 'pass6_cache_w2.json',
               'pass6_cache_w3.json', 'pass6_cache_w4.json', 'pass6_cache_w5.json',
               'pass6_cache_w6.json', 'pass6_cache_t0.json',
               'pass6_cache_t1.json', 'pass6_cache_t2.json',
               'pass6_cache_t3.json', 'pass6_cache_t4.json',
               'pass6_cache_t5.json', 'pass6_cache_t6.json',
               'pass6_cache_t7.json']

def load(p):
    return json.load(open(p)) if os.path.exists(p) else None

def cache_files():
    import glob
    return sorted(glob.glob(P + '/pass6_cache*.json'))

def main(out_p):
    base = json.load(open(W + '/render_data_physics.json'))
    frames = {f['i']: f for f in base['frames']}
    merged = merged_keys = 0
    for cf in cache_files():
        c = load(cf)
        if not c:
            continue
        for k, ent in c.items():
            fi = int(k)
            if fi not in frames:
                continue
            solved = ent['frame']
            frames[fi]['ch'] = solved.get('ch', frames[fi].get('ch', {}))
            frames[fi]['corr'] = solved.get('corr', {})
            merged += 1
    gaze = load(f'{P}/render_data_gaze_tmp.json')
    if gaze:
        for gf in gaze['frames']:
            fi = gf['i']
            if fi in frames:
                for k, v in gf['ch'].items():
                    if k.startswith('eyeLook') or k.startswith('txEye'):
                        frames[fi]['ch'][k] = v
                merged_keys += 1
    cheek = load(f'{P}/render_data_cheek_tmp.json')
    if cheek:
        for cf_ in cheek['frames']:
            fi = cf_['i']
            if fi in frames and 'corr' in cf_:
                frames[fi]['corr'] = cf_['corr']
    base['frames'] = [frames[i] for i in sorted(frames)]
    base['rebuild_stamp'] = dict(pass6_frames=merged, gaze_frames=merged_keys,
                                 sources=[os.path.basename(c)
                                          for c in cache_files()])
    json.dump(base, open(out_p, 'w'))
    print('merged pass6 frames:', merged, '| gaze frames:', merged_keys,
          '->', out_p)

if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else W + '/render_data_rebuilt6.json')
