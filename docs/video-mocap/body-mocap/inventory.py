import json, os, glob
BASE = os.path.expanduser('~/workspace')
idx = json.load(open(f'{BASE}/mocap-library/MASTER-INDEX.json'))
vids = idx['videos']
rows = []
for e in vids:
    n = e.get('video'); st = e.get('status')
    if not isinstance(n, int):
        print('SKIP non-int video entry:', e); continue
    d = f'{BASE}/video-mocap/video{n:03d}'
    mp4s = glob.glob(f'{d}/*.mp4')
    # exclude overlays
    mp4s = [m for m in mp4s if '/overlays/' not in m]
    rows.append({
        'video': n, 'status': st, 'owner': e.get('owner'),
        'mp4_on_disk': len(mp4s) > 0,
        'mp4': os.path.basename(mp4s[0]) if mp4s else None,
        'pose_csv': os.path.exists(f'{d}/v{n:03d}_pose.csv'),
        'body_params_csv': os.path.exists(f'{d}/v{n:03d}_body_params.csv'),
        'motion_notes': os.path.exists(f'{d}/video{n:03d}_motion_notes.json'),
        'body_regions_csv': os.path.exists(f'{d}/v{n:03d}_body_regions.csv'),
        'share_url': e.get('share_url'), 'canonical_url': e.get('canonical_url'),
    })
json.dump(rows, open(f'{BASE}/body-mocap/inventory.json','w'), indent=1)
from collections import Counter
tr = [r for r in rows if r['status']=='TRACKED']
fa = [r for r in rows if r['status']=='FAILED']
print('total entries:', len(rows))
print('TRACKED:', len(tr), 'FAILED:', len(fa))
print('TRACKED with mp4 on disk:', sum(1 for r in tr if r['mp4_on_disk']))
print('TRACKED without mp4:', sum(1 for r in tr if not r['mp4_on_disk']))
print('TRACKED with pose CSV:', sum(1 for r in tr if r['pose_csv']))
print('TRACKED with body_params CSV:', sum(1 for r in tr if r['body_params_csv']))
print('TRACKED with motion notes:', sum(1 for r in tr if r['motion_notes']))
print('TRACKED with body_regions CSV (new channels):', sum(1 for r in tr if r['body_regions_csv']))
print('TRACKED missing mp4:', [r['video'] for r in tr if not r['mp4_on_disk']][:40])
print('TRACKED missing pose CSV:', [r['video'] for r in tr if not r['pose_csv']][:40])
