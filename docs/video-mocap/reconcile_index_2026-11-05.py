#!/usr/bin/env python3
"""Index reconciliation 2026-11-05 (restart job) — append/update ONLY the owed
entries listed below. Never overwrites the Anjela merge, never touches
owner/caption fields except for the newly added entries' own values, never
touches video 155 (stays FAILED, owed to its own job) or video 165
(quarantined FAILED) or video 167 (FAILED, browser route owed).
Before writing: copies pre-write MASTER-INDEX.json/.md into
~/workspace/index-backups/2026-11-05/ and verifies the copies by hash.
"""
import json, os, shutil, hashlib, re, sys

IDX = '/home/hatch/workspace/mocap-library/MASTER-INDEX.json'
MD = '/home/hatch/workspace/mocap-library/MASTER-INDEX.md'
BAKDIR = '/home/hatch/workspace/index-backups/2026-11-05'
BASE = '/home/hatch/workspace/video-mocap'

def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()

def seg(folder):
    d = json.load(open(os.path.join(BASE, folder, 'segments.json')))
    return [{'start_frame': s['start_frame'], 'end_frame': s['end_frame'],
             'label': s['label']} for s in d['segments']]

def main():
    d = json.load(open(IDX))
    vs = d['videos']
    by_num = {}
    for v in vs:
        if isinstance(v, dict) and isinstance(v.get('video'), int):
            by_num[v['video']] = v
    before_total, before_tr, before_fa = len(vs), sum(1 for v in vs if v.get('status') == 'TRACKED'), sum(1 for v in vs if v.get('status') == 'FAILED')
    print(f"BEFORE: {before_total} entries, {before_tr} TRACKED, {before_fa} FAILED")

    # --- 1. Flip 163/164/166 FAILED -> TRACKED in place (entries already exist) ---
    flips = {
        163: dict(mp4='video163/v163.mp4', size_bytes=2767590,
                  sha256='a44ef72623c80ba0f9784c3864e41448cfaf82dc195a1a335be79c66af4212fe',
                  frames=837, duration_s=33.55, fps=25.0,
                  track_counts={'pose': '757/837', 'face_mesh': '3/837',
                                'face_blendshapes': '3/837 (no tongue column)',
                                'eyes_lips': '3/837', 'hands': '21/837',
                                'body_params': '837 rows'},
                  motion_label='FEMALE single-subject, garage bent-over posing/movement on bars, front-to-side turn',
                  report='video163/REPORT.md', notes='video163/video163_motion_notes.json'),
        164: dict(mp4='video164/v164.mp4', size_bytes=9993186,
                  sha256='9b8f689b0893a6ad7d0b75dde6e2d91b3e0e401fba74d6b4f9fef9a046899869',
                  frames=1770, duration_s=59.14, fps=30.0,
                  track_counts={'pose': '1770/1770', 'face_mesh': '0/1770',
                                'face_blendshapes': '0/1770 (no tongue column)',
                                'eyes_lips': '0/1770', 'hands': '260/1770',
                                'body_params': '1770 rows'},
                  motion_label='FEMALE single-subject, rear-view mini-trampoline bounce/step with hip sway, pink room',
                  report='video164/REPORT.md', notes='video164/video164_motion_notes.json'),
        166: dict(mp4='video166/v166.mp4', size_bytes=2974697,
                  sha256='f22c2df2b2a01559240922805ab1c1375a87e7e764fe9625c3132f766332bec9',
                  frames=574, duration_s=19.2, fps=30.0,
                  track_counts={'pose': '488/574', 'face_mesh': '16/574',
                                'face_blendshapes': '16/574 (no tongue column)',
                                'eyes_lips': '16/574', 'hands': '88/574',
                                'body_params': '574 rows'},
                  motion_label='FEMALE single-subject, bent-over bars posing with hip movement, pink room',
                  report='video166/REPORT.md', notes='video166/video166_motion_notes.json'),
    }
    for n, upd in flips.items():
        v = by_num.get(n)
        assert v is not None and v['status'] == 'FAILED', f"163-166 precondition failed for {n}"
        v['status'] = 'TRACKED'
        v.update(upd)
        v['segments'] = seg(f'video{n}')
        print(f"flipped {n} -> TRACKED")

    # --- 2. Append 171, 250, 211-218 (must be absent) ---
    new_entries = []
    e171 = {"video": 171, "share_url": "https://www.facebook.com/share/r/19xtmrf6ns/",
            "canonical_url": "https://www.facebook.com/reel/3245392315646869/",
            "owner": None, "caption": None, "status": "TRACKED",
            "download_error": "[facebook] 3245392315646869: Cannot parse data",
            "recovered_via": "FDown.vn public link box (parent browser job, no login, no private-video tool)",
            "mp4": "video171/v171.mp4", "size_bytes": 2195338,
            "sha256": "e10d3e38af5ccbeca0d5096d878765e4ae2a05def4d32bd9642b4fb75553626e",
            "frames": 468, "duration_s": 15.671, "fps": 30.0,
            "track_counts": {"pose": "229/468", "face_mesh": "45/468",
                            "face_blendshapes": "45/468 (no tongue column)",
                            "eyes_lips": "45/468", "hands": "132/468 (23 two-hand, 109 one-hand)",
                            "body_params": "468 rows", "selfie_mask": "399/468"},
            "motion_label": "TWO-PART COMPILATION: part 1 woman outdoors rear close-up bent over, red car behind; part 2 man in construction gear dancing/gesturing",
            "segments": seg('video171'),
            "segment_note": "CORRECTION FLAGGED: video171/REPORT.md estimated the part boundary at ~frames 305/310; frame checks (f230 woman, f234 man) + ffmpeg scene detection (cut at frame 233, threshold 0.4) place it at 233. Index uses 233; REPORT.md not edited.",
            "retarget_clips": [], "report": "video171/REPORT.md",
            "notes": "video171/video171_motion_notes.json"}
    new_entries.append(e171)
    e250 = {"video": 250, "share_url": "https://www.facebook.com/share/r/1EJ1kxDdQw/",
            "canonical_url": "https://www.facebook.com/reel/1453891306717644/",
            "owner": "Melissa Coleman", "caption": "", "status": "TRACKED",
            "download_error": None, "mp4": "video250/v250.mp4", "size_bytes": 1069580,
            "sha256": "070c8f51a8aa88ba6a42814d3e4c14254d8025b2b1b7c809ed50507cf2b16633",
            "frames": 325, "duration_s": 10.833, "fps": 30.0,
            "track_counts": {"pose": "325/325", "face_mesh": "325/325",
                            "face_blendshapes": "325/325 (no tongue column)",
                            "eyes_lips": "325/325", "hands": "1/325",
                            "body_params": "325 rows"},
            "motion_label": "FEMALE single-subject, indoor rear/side posing with over-shoulder look, turn to front at end",
            "segments": seg('video250'),
            "retarget_clips": [], "report": "video250/REPORT.md",
            "notes": "video250/video250_motion_notes.json"}
    new_entries.append(e250)
    # 211-218: verbatim JSON from resume211_218_INDEX-UPDATE.md, plus segments/report paths
    txt = open(os.path.join(BASE, 'resume211_218_INDEX-UPDATE.md')).read()
    block = txt.split('```json')[1].split('```')[0]
    entries211 = [json.loads(line) for line in block.strip().splitlines() if line.strip()]
    assert [e['video'] for e in entries211] == [211, 212, 213, 214, 215, 216, 217, 218], "211-218 parse mismatch"
    for e in entries211:
        if e['status'] == 'TRACKED':
            e['segments'] = seg(f"video{e['video']}")
            e['report'] = f"video{e['video']}/REPORT.md"
            e['notes'] = f"video{e['video']}/video{e['video']}_motion_notes.json"
        new_entries.append(e)
    for e in new_entries:
        assert e['video'] not in by_num, f"duplicate append {e['video']}"
        vs.append(e)
        print(f"appended {e['video']} {e['status']}")

    # --- 3. Guards: 155/165/167 untouched, 333 untouched, no PRTY fields changed ---
    assert by_num[155]['status'] == 'FAILED'
    assert by_num[165]['status'] == 'FAILED'
    assert by_num[167]['status'] == 'FAILED'
    assert by_num[333]['status'] == 'TRACKED' and by_num[333]['sha256'] == 'e47199916dc6663436a5273b9a51bd89aa9c1ad1efa21f5ac6698824c4f8691d'
    prty_before = sum(1 for v in vs if v.get('owner') == 'PRTY DEPT.')
    print(f"PRTY entries after (must be 41, unchanged): {prty_before}")
    assert prty_before == 41

    after_total = len(vs)
    after_tr = sum(1 for v in vs if v.get('status') == 'TRACKED')
    after_fa = sum(1 for v in vs if v.get('status') == 'FAILED')
    print(f"AFTER: {after_total} entries, {after_tr} TRACKED, {after_fa} FAILED")
    assert after_total == before_total + 10  # 171,250 + 8x 211-218; 163/164/166 are flips, not appends
    assert after_tr == before_tr + 12  # 3 flips + 9 tracked appends (171,250,211,213,214,215,216,217,218)
    assert after_fa == before_fa - 2  # 212 appended FAILED (+1) minus 3 flips (-3)
    d['notes'] = (d.get('notes', '') +
                  ' Reconciliation 2026-11-05 (restart job): flipped 163/164/166 FAILED->TRACKED; '
                  'appended 171, 250, 211-218 (212 FAILED); 333 already present (identity-corrected) not re-added; '
                  'Anjela 39 tracked already merged (215->351) not re-added; 155/165/167 untouched.')

    # --- 4. Backup pre-write copies, then write ---
    os.makedirs(BAKDIR, exist_ok=True)
    for src in (IDX, MD):
        dst = os.path.join(BAKDIR, os.path.basename(src) + '.pre-recon-2026-11-05')
        shutil.copy2(src, dst)
        assert sha(src) == sha(dst), f"backup hash mismatch {src}"
        print(f"backup verified: {dst} sha256={sha(dst)[:16]}...")
    # Also preserve the Anjela pre-merge backup if present
    premerge = '/home/hatch/workspace/mocap-library/MASTER-INDEX.json.bak-2026-11-05'
    if os.path.isfile(premerge):
        dst = os.path.join(BAKDIR, 'MASTER-INDEX.json.bak-2026-11-05')
        shutil.copy2(premerge, dst)
        assert sha(premerge) == sha(dst)
        print(f"backup verified: {dst}")
    with open(IDX, 'w') as f:
        json.dump(d, f, indent=2)
    # MD: update totals line + append reconciliation note (preserve all else)
    md = open(MD).read()
    md_new, nsub = re.subn(r'Totals: [^\n]*',
        f'Totals: {after_total} entries — {after_tr} tracked, {after_fa} failed (reconciled 2026-11-05 from JSON; previous totals line was stale at 215/175/40). JSON counts are authoritative.',
        md, count=1)
    assert nsub == 1
    md_new += (f'\n\n## Reconciliation note — restart job (2026-11-05)\n'
               f'Before: {before_total} entries — {before_tr} tracked, {before_fa} failed. '
               f'After: {after_total} entries — {after_tr} tracked, {after_fa} failed. '
               f'Flipped 163/164/166 FAILED->TRACKED (tracked this job, 6 CSVs + REPORT + motion-notes + segments.json each). '
               f'Appended 171 (RECOVERED.md), 250 (INDEX-UPDATE.md), 211–218 (resume211_218_INDEX-UPDATE.md, 212 FAILED). '
               f'Video 333 already present and identity-corrected — not re-added. Anjela 39 tracked already merged (215->351, 136 grid entries: 39 tracked / 97 failed) — not re-added. '
               f'Video 155 stays FAILED (owed to its own job). Video 165 stays FAILED/quarantined (2h25m animated drama, identity unconfirmed, PROBE.md untouched). '
               f'Video 167 stays FAILED (720p FDown transfers returned unknown outcome twice, no file; 360p/browser-takeover route owed to a browser-task agent). '
               f'Owner/caption corruption flag carried forward unchanged: 41 entries still carry owner "PRTY DEPT." + canonical reel 2146447042923797 — preserved as-is, audit owed to a separate job. '
               f'Segment splits (ffmpeg scene detection, threshold 0.4): 163/164/166/250/211/213/214/215/216/217/218 single-segment; 171 two segments, cut at frame 233 (corrects the ~305 estimate in video171/REPORT.md, which was not edited). '
               f'Library-wide sweep results: ~/workspace/video-mocap/segment-split-coverage-2026-11-05.json. '
               f'Pre-write backups: ~/workspace/index-backups/2026-11-05/ (verified by SHA-256). /tmp index backups were NOT found in /tmp at check time, so no /tmp move was possible; the in-library pre-merge backup was preserved into the dated folder instead.\n')
    with open(MD, 'w') as f:
        f.write(md_new)
    # verify re-read
    d2 = json.load(open(IDX))
    assert len(d2['videos']) == after_total
    assert sum(1 for v in d2['videos'] if v.get('status') == 'TRACKED') == after_tr
    print("RECONCILIATION VERIFIED on re-read.")

if __name__ == '__main__':
    main()
