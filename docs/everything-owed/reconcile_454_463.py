import json, hashlib, csv, os, re, shutil, copy

IDX = 'mocap-library/MASTER-INDEX.json'
BAK = 'mocap-library/MASTER-INDEX.json.bak-2026-11-05-reconcile-454-463'
shutil.copy2(IDX, BAK)
print('backup:', BAK)
d = json.load(open(IDX))
videos = d['videos']
existing_nums = {v['video'] for v in videos}
existing_reels = {v.get('canonical_url') for v in videos}
print('before:', len(videos))

def sha_size(path):
    h = hashlib.sha256()
    n = 0
    with open(path,'rb') as f:
        for chunk in iter(lambda: f.read(1<<20), b''):
            h.update(chunk); n += len(chunk)
    return h.hexdigest(), n

def det_count(path):
    try:
        rows = list(csv.DictReader(open(path)))
        det = sum(1 for r in rows if r.get('detected') in ('1','True','true'))
        return len(rows), det
    except FileNotFoundError:
        return None, None

def counts_for(vnum, vdir):
    out = {}
    mapping = {
        'pose': f'v{vnum}_pose.csv',
        'face_mesh': f'v{vnum}_face_mesh.csv',
        'face_blendshapes': f'v{vnum}_face_blendshapes.csv',
        'eyes_lips': f'v{vnum}_eyes_lips.csv',
        'hands': f'v{vnum}_hands.csv',
        'body_params': f'v{vnum}_body_params.csv',
    }
    for key, fn in mapping.items():
        total, det = det_count(os.path.join(vdir, fn))
        if total is None:
            out[key] = None
        else:
            out[key] = f'{det}/{total}'
    return out

# extract JSON lines from INDEX-UPDATE.md code blocks
def extract_entries(path):
    txt = open(path).read()
    m = re.search(r'```json\n(.*?)```', txt, re.S)
    if not m: raise SystemExit(f'no json block in {path}')
    entries = []
    for line in m.group(1).strip().splitlines():
        line = line.strip()
        if line.startswith('{'):
            entries.append(json.loads(line))
    return entries

new_entries = []
for path in ['video-mocap/batch-2026-11-05-7fb/INDEX-UPDATE.md',
             'video-mocap/batch-4-links-20261105/INDEX-UPDATE.md']:
    es = extract_entries(path)
    print(path, '->', len(es), 'entries:', [e['video'] for e in es])
    new_entries.extend(es)

print('total new:', len(new_entries))
# verify + refresh from disk for TRACKED
for e in new_entries:
    v = e['video']
    assert v not in existing_nums, f'video {v} ALREADY in index!'
    assert e.get('canonical_url') not in existing_reels, f'reel dup {v}'
    if e.get('status') == 'TRACKED':
        vdir = f'video-mocap/video{v}'
        mp4 = os.path.join(vdir, e['mp4'])
        s, n = sha_size(mp4)
        if s != e.get('sha256') or n != e.get('size_bytes'):
            print(f'  video {v}: sha/size MISMATCH index-update vs disk — using disk values (sha {s[:12]}.. size {n})')
            e['sha256'] = s; e['size_bytes'] = n
        else:
            print(f'  video {v}: sha/size verified on disk')
        c = counts_for(v, vdir)
        tc = e.get('track_counts', {})
        changed = {}
        for k, val in c.items():
            if val is None: continue
            old = tc.get(k)
            # compare numeric prefix
            if old is not None and old.split('/')[0] != val.split('/')[0]:
                changed[k] = (old, val)
        if changed:
            print(f'  video {v}: count changes vs INDEX-UPDATE: {changed} — using disk values')
            for k,(old,val) in changed.items():
                tc[k] = val
        # body regions backfill note
        if os.path.exists(os.path.join(vdir, f'v{v}_body_regions.csv')):
            e['notes'] = (e.get('notes','') + ' Body-region channels backfilled (v{}_body_regions.csv).'.format(v)).strip()
        e['track_counts'] = tc
        e['pose_rows'] = c['pose'].split('/')[1] if c.get('pose') else e.get('pose_rows')

videos.extend(new_entries)
# sort? prior jobs appended at end; keep append order (no sort) to match convention
tracked = sum(1 for v in videos if v.get('status')=='TRACKED')
failed = sum(1 for v in videos if v.get('status')=='FAILED')
print('after:', len(videos), 'tracked:', tracked, 'failed:', failed)
d['notes'] = d.get('notes','') + ' Reconciliation 2026-11-05 (everything-owed sweep): appended 454-463 (7fb batch 454-460 + 4-link batch 461-463): 6 TRACKED (454,455,456,457,459,462), 4 FAILED (458,460,461,463). Counts for 454 refreshed from disk post lock-on fix (pose 542/547). Folders 376-389 NOT appended (deliberate: second numbering of the same 15 reels as 361-375, see RECONCILIATION-376plus-NOTE.md).'
json.dump(d, open(IDX,'w'), indent=1)
print('wrote', IDX)
# verify by reload
d2 = json.load(open(IDX))
vs = d2['videos']
print('reload:', len(vs), 'tracked:', sum(1 for v in vs if v.get('status')=='TRACKED'), 'failed:', sum(1 for v in vs if v.get('status')=='FAILED'))
nums = [v['video'] for v in vs]
print('dup video numbers:', [n for n in set(nums) if nums.count(n) > 1])
print('454-463 present:', sorted([n for n in nums if 454 <= n <= 463]))
