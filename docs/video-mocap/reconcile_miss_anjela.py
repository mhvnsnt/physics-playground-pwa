#!/usr/bin/env python3
"""Reconcile Miss Anjela tiles 38-174 results into MASTER-INDEX.json.
- Backs up the index first. Never overwrites an existing video number.
- Tracked entries built from each folder's motion-notes JSON (all formats normalized).
- Failed entries built from chunk assignment files (tile/reel/video).
- Video 333 indexed as reel 1468037598494392 (identity-corrected, NOT tile 152).
- Tile 152 indexed with video=null (its reel failed; number 333 belongs to another reel).
Atomic write (temp + rename) + verification."""
import json, os, shutil

BASE = '/home/hatch/workspace/video-mocap'
IDX = '/home/hatch/workspace/mocap-library/MASTER-INDEX.json'

def notes_for(vid):
    p = os.path.join(BASE, f'video{vid}', f'video{vid}_motion_notes.json')
    return json.load(open(p)) if os.path.exists(p) else None

def canon(n):
    return n.get('canonical_reel') or n.get('canonical') or ''

def filefacts(n):
    f = n.get('file')
    if isinstance(f, dict):
        return f
    return {'bytes': n.get('bytes'), 'codec': n.get('codec'),
            'pixels': f"{n.get('width_px')}x{n.get('height_px')}" if n.get('width_px') else n.get('pixels'),
            'fps': n.get('fps'), 'duration_s': n.get('duration_s'),
            'frames': n.get('frames'), 'sha256': n.get('sha256')}

def lesson_of(n):
    l = n.get('lesson', '') or ''
    return l.split('.')[0][:160] if l else ''

def main():
    idx = json.load(open(IDX))
    vids = idx['videos']
    have = {v['video'] for v in vids if isinstance(v.get('video'), int)}
    before = len(vids)
    shutil.copy2(IDX, IDX + '.bak-2026-11-05')
    print('backup written; entries before:', before)

    tracked = []
    # chunk assignment files: (tile, reel, video)
    for fn in ('miss-anjela-chunk-38-71.json', 'miss-anjela-chunk-72-105.json',
               'miss-anjela-chunk-106-139.json', 'miss-anjela-chunk-140-174-revised.json'):
        for tile, reel, vid in json.load(open(os.path.join(BASE, fn))):
            d = os.path.join(BASE, f'video{vid}')
            if os.path.exists(os.path.join(d, 'FAILED.md')):
                continue
            n = notes_for(vid)
            if n is None:
                print(f'WARN: video {vid} has no motion notes, skipping index entry')
                continue
            tracked.append((tile, reel, vid, n))
    # tile 152 is NOT tracked (see IDENTITY-NOTE.md); video 333 handled below as non-tile
    tracked = [t for t in tracked if not (t[0] == 152 and t[2] == 333)]

    added_t = 0
    for tile, reel, vid, n in tracked:
        if vid in have:
            print(f'skip existing video {vid}')
            continue
        ff = filefacts(n)
        vids.append({
            'video': vid, 'share_url': None, 'canonical_url': canon(n),
            'owner': 'Miss Anjela', 'caption': '', 'status': 'TRACKED',
            'download_error': None,
            'motion_type_derived': lesson_of(n),
            'mp4': f'video{vid}/v{vid}.mp4', 'retarget_clips': [],
            'grid_tile': tile, 'page': 'Miss Anjela (profile 61574768731891)',
            'bytes': ff.get('bytes'), 'codec': ff.get('codec'), 'pixels': ff.get('pixels'),
            'fps': ff.get('fps'), 'duration_s': ff.get('duration_s'),
            'frames': ff.get('frames'), 'sha256': ff.get('sha256'),
        })
        have.add(vid); added_t += 1
    print('tracked added:', added_t)

    # non-tile video 333 (reel 1468037598494392)
    if 333 not in have:
        n = notes_for(333)
        ff = filefacts(n)
        vids.append({
            'video': 333, 'share_url': 'https://www.facebook.com/share/r/1EPUHSJatN/',
            'canonical_url': 'https://www.facebook.com/reel/1468037598494392/',
            'owner': 'Calypsodreamsss', 'caption': '', 'status': 'TRACKED',
            'download_error': None,
            'motion_type_derived': 'Indoor frontal posing/dance in place',
            'mp4': 'video333/v333.mp4', 'retarget_clips': [],
            'grid_tile': None, 'page': 'Miss Anjela (profile 61574768731891)',
            'note': 'IDENTITY-CORRECTED: not Miss Anjela tile 152 (see video333/IDENTITY-NOTE.md)',
            'bytes': ff.get('bytes'), 'codec': ff.get('codec'), 'pixels': ff.get('pixels'),
            'fps': ff.get('fps'), 'duration_s': ff.get('duration_s'),
            'frames': ff.get('frames'), 'sha256': ff.get('sha256'),
        })
        have.add(333); print('333 (non-tile) added')

    # failed entries
    failed = []
    for fn in ('miss-anjela-chunk-38-71.json', 'miss-anjela-chunk-72-105.json',
               'miss-anjela-chunk-106-139.json', 'miss-anjela-chunk-140-174-revised.json'):
        for tile, reel, vid in json.load(open(os.path.join(BASE, fn))):
            d = os.path.join(BASE, f'video{vid}')
            if os.path.exists(os.path.join(d, 'FAILED.md')):
                failed.append((tile, reel, vid))
    # tile 152: failed, unnumbered (333 belongs to another reel)
    failed.append((152, '955226590476760', None))
    added_f = 0
    for tile, reel, vid in failed:
        if vid is not None and vid in have:
            print(f'skip existing failed video {vid}')
            continue
        vids.append({
            'video': vid, 'share_url': None,
            'canonical_url': f'https://www.facebook.com/reel/{reel}/',
            'owner': 'Miss Anjela', 'caption': '', 'status': 'FAILED',
            'download_error': f'[facebook] {reel}: Cannot parse data',
            'motion_type_derived': '', 'mp4': None, 'retarget_clips': [],
            'grid_tile': tile, 'page': 'Miss Anjela (profile 61574768731891)',
        })
        if vid is not None:
            have.add(vid)
        added_f += 1
    print('failed added:', added_f)

    tmp = IDX + '.tmp'
    json.dump(idx, open(tmp, 'w'), indent=1)
    os.replace(tmp, IDX)
    # verify
    back = json.load(open(IDX))
    nums = [v['video'] for v in back['videos'] if isinstance(v.get('video'), int)]
    assert len(nums) == len(set(nums)), 'DUPLICATE video numbers!'
    print('entries after:', len(back['videos']), '| unique numbered:', len(set(nums)))
    new = [v for v in back['videos'] if v.get('page', '').startswith('Miss Anjela') and v.get('grid_tile') is not None]
    from collections import Counter
    print('Miss Anjela grid entries total:', len(new), Counter(v['status'] for v in new))

if __name__ == '__main__':
    main()
