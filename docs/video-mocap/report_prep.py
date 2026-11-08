#!/usr/bin/env python3
"""Report-prep helper for Miss Anjela takeover videos.
For each video number given: ffprobe facts + sha256, CSV detected counts,
blendshape medians (top 8 by median), ffmpeg scene cuts, frame-check JPGs.
Writes videoNNN/report_prep.json. Content description is filled by the agent
after viewing the frame checks — nothing is invented here."""
import csv, hashlib, json, os, subprocess, sys

BASE = '/home/hatch/workspace/video-mocap'

def ffprobe(mp4):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries',
                        'stream=codec_name,width,height,r_frame_rate',
                        '-show_entries', 'format=size,duration',
                        '-of', 'json', mp4], capture_output=True, text=True)
    d = json.loads(r.stdout) if r.stdout.strip() else {}
    v = next((s for s in d.get('streams', []) if s.get('width')), {})
    fps = 0
    if v.get('r_frame_rate'):
        a, b = v['r_frame_rate'].split('/')
        fps = float(a) / float(b) if float(b) else 0
    return {'codec': v.get('codec_name'), 'w': v.get('width'), 'h': v.get('height'),
            'fps': round(fps, 3), 'duration': round(float(d.get('format', {}).get('duration', 0)), 3),
            'bytes': int(d.get('format', {}).get('size', 0))}

def sha(mp4):
    h = hashlib.sha256()
    with open(mp4, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()

def count_csv(path, det_col='detected'):
    rows = 0; det = 0
    with open(path, newline='') as f:
        for r in csv.DictReader(f):
            rows += 1
            v = r.get(det_col, '')
            if v in ('1', 'True', 'true', '1.0'):
                det += 1
    return rows, det

def blend_medians(path):
    import statistics
    cols = {}
    with open(path, newline='') as f:
        rd = csv.DictReader(f)
        for r in rd:
            for k, v in r.items():
                if k in ('frame',):
                    continue
                try:
                    cols.setdefault(k, []).append(float(v))
                except (TypeError, ValueError):
                    pass
    med = {k: round(statistics.median(v), 4) for k, v in cols.items() if v}
    top = sorted(med.items(), key=lambda kv: -kv[1])[:8]
    return {'columns': len(med), 'top_medians': top, 'has_tongue': any('tongue' in k.lower() for k in med)}

def scene_cuts(mp4, thresh=0.4):
    r = subprocess.run(['ffmpeg', '-i', mp4, '-filter:v',
                        f"select='gt(scene,{thresh})',showinfo", '-f', 'null', '-'],
                       capture_output=True, text=True)
    frames = []
    for line in (r.stderr or '').splitlines():
        if 'showinfo' in line and ' n:' in line:
            for part in line.split():
                if part.startswith('n:') and part[2:].isdigit():
                    frames.append(int(part[2:]))
    return frames

def frames_for(mp4, nframes, outdir, tag):
    os.makedirs(outdir, exist_ok=True)
    idxs = sorted(set([0, nframes // 4, nframes // 2, (3 * nframes) // 4, max(0, nframes - 1)]))
    picks = []
    for i in idxs:
        out = os.path.join(outdir, f'{tag}_f{i:04d}.jpg')
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', mp4, '-vf',
                        f"select='eq(n\\,{i})'", '-vframes', '1', out],
                       capture_output=True)
        if os.path.exists(out):
            picks.append((i, out))
    return picks

def main():
    for vid in sys.argv[1:]:
        d = os.path.join(BASE, f'video{vid}')
        # prefer the tracked input: original mp4 (h264 copy only if AV1 original was untrackable)
        mp4 = os.path.join(d, f'v{vid}.mp4')
        facts = ffprobe(mp4)
        # frame count from pose csv rows
        counts = {}
        for name, col in [('pose', 'detected'), ('face_mesh', 'detected'),
                          ('face_blendshapes', 'detected'), ('eyes_lips', 'detected'),
                          ('hands', 'detected'), ('body_params', 'detected')]:
            p = os.path.join(d, f'v{vid}_{name}.csv')
            if os.path.exists(p):
                try:
                    counts[name] = count_csv(p, col)
                except Exception as e:
                    counts[name] = ('ERR', str(e))
        blend = {}
        bp = os.path.join(d, f'v{vid}_face_blendshapes.csv')
        if os.path.exists(bp):
            try:
                blend = blend_medians(bp)
            except Exception as e:
                blend = {'ERR': str(e)}
        nframes = counts.get('pose', (0, 0))[0]
        cuts = scene_cuts(mp4)
        picks = frames_for(mp4, nframes, os.path.join(d, 'frames'), 'check')
        out = {'video': int(vid), 'facts': facts, 'sha256': sha(mp4),
               'counts_rows_detected': counts, 'blend': blend,
               'scene_cut_frames_gt0.4': cuts, 'frame_checks': picks}
        with open(os.path.join(d, 'report_prep.json'), 'w') as f:
            json.dump(out, f, indent=1)
        print(vid, facts, 'frames(rows)=', nframes, 'cuts=', cuts, 'checks=', len(picks), flush=True)

if __name__ == '__main__':
    main()
