import json, os, glob
BASE = os.path.expanduser('~/workspace')
idx = json.load(open(f'{BASE}/mocap-library/MASTER-INDEX.json'))
# candidate file locations per video number
fm = glob.glob(f'{BASE}/video-mocap/face-mocap/v*_*.csv') + glob.glob(f'{BASE}/video-mocap/face-mocap/v*_*.json')
bf = glob.glob(f'{BASE}/backfill-work/reports/video*_*.json') + glob.glob(f'{BASE}/backfill-work/reports/video*_*.md')
root_mp4 = glob.glob(f'{BASE}/video-mocap/*.mp4')
rows = json.load(open(f'{BASE}/body-mocap/inventory.json'))
by_n = {r['video']: r for r in rows}
# map face-mocap files to video numbers
import re
fm_by_n = {}
for p in fm:
    m = re.match(r'v(\d{3})_', os.path.basename(p))
    if m: fm_by_n.setdefault(int(m.group(1)), []).append(p)
bf_by_n = {}
for p in bf:
    m = re.match(r'video(\d{3})_', os.path.basename(p))
    if m: bf_by_n.setdefault(int(m.group(1)), []).append(p)
# motion notes: which videos have one anywhere in the two trees?
notes = {}
for p in glob.glob(f'{BASE}/video-mocap/video*/video*_motion_notes.json'):
    m = re.search(r'video(\d{3})_motion_notes', p)
    if m: notes[int(m.group(1))] = p
for p in glob.glob(f'{BASE}/backfill-work/reports/video*_motion_notes.json'):
    m = re.search(r'video(\d{3})_motion_notes', p)
    if m: notes.setdefault(int(m.group(1)), p)
for r in rows:
    n = r['video']
    r['face_mocap_files'] = len(fm_by_n.get(n, []))
    r['backfill_report_files'] = len(bf_by_n.get(n, []))
    r['motion_notes_path'] = notes.get(n)
    # pose csv anywhere?
    r['pose_csv_anywhere'] = r['pose_csv'] or (n in fm_by_n and any('_pose' in os.path.basename(p) or 'bodyparams' in os.path.basename(p) for p in fm_by_n[n]))
tr = [r for r in rows if r['status']=='TRACKED']
print('TRACKED:', len(tr))
print('TRACKED with mp4 in videoNNN/:', sum(1 for r in tr if r['mp4_on_disk']))
print('TRACKED with face-mocap files:', sum(1 for r in tr if r['face_mocap_files']>0))
print('TRACKED with backfill reports:', sum(1 for r in tr if r['backfill_report_files']>0))
print('TRACKED with motion notes anywhere:', sum(1 for r in tr if r['motion_notes_path']))
print('TRACKED with NO mp4 in dir AND NO face-mocap files:', sum(1 for r in tr if not r['mp4_on_disk'] and r['face_mocap_files']==0))
print('those:', [r['video'] for r in tr if not r['mp4_on_disk'] and r['face_mocap_files']==0][:60])
print('root mp4s:', [os.path.basename(p) for p in root_mp4])
json.dump(rows, open(f'{BASE}/body-mocap/inventory.json','w'), indent=1)
