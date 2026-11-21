#!/usr/bin/env python3
"""L3h: merge the 12 per-chunk vielra-gnm-track.json files into one track.

Usage: python3 merge_gnm_chunks.py <chunk_dir> <out_path>
  chunk_dir holds vielra-gnm-track-fXXXX-YYYY.json (12 files).
  Each chunk file has meta + frames[] with 'frame', 't', 'weights', 'measured'.
Output: single track with frames sorted by frame, summary + jaw gate recomputed
over the full 192 frames (same rules as render_vielra.py).
"""
import json, sys, os, glob

chunk_dir, out_path = sys.argv[1], sys.argv[2]
files = sorted(glob.glob(os.path.join(chunk_dir, 'vielra-gnm-track-f*.json')))
assert len(files) >= 1, f'no chunk files found in {chunk_dir}'
# chunks may be 16-frame (12 files) or 8-frame (24 files); either way the
# union must cover 0..191 contiguously with no overlap.
all_frames = []
meta = None
for f in files:
    d = json.load(open(f))
    if meta is None:
        meta = dict(d.get('meta', {}))
    all_frames.extend(d['frames'])
all_frames.sort(key=lambda fr: fr['frame'])
assert [fr['frame'] for fr in all_frames] == list(range(192)), \
    'frames are not exactly 0..191'
jaw_vals = [(fr['weights'].get('jawOpen', 0), fr['measured']['jawOpen_mm'])
            for fr in all_frames]
hi = [mm for (jo, mm) in jaw_vals if jo > 0.5]
summary = {
    'frames': len(all_frames),
    'max_jawOpen_applied': max(jo for jo, _ in jaw_vals),
    'max_jawOpen_measured_mm': max(mm for _, mm in jaw_vals),
    'mean_measured_mm_at_jawOpen_gt_0.5': (sum(hi) / len(hi)) if hi else None,
    'frames_jawOpen_gt_0.5': len(hi),
    'jaw_direction_gate': 'PASS' if hi and (sum(hi) / len(hi)) > 0 else 'FAIL',
    'note': 'jaw direction gate: chin must move DOWN (-Z) when jawOpen>0.5',
}
meta['frames'] = len(all_frames)
meta['summary'] = summary
meta['chunks_merged'] = [os.path.basename(f) for f in files]
out = {'meta': meta, 'fps': 30, 'frames': all_frames}
with open(out_path, 'w') as f:
    json.dump(out, f)
print('MERGED', len(all_frames), 'frames ->', out_path)
print('SUMMARY', json.dumps(summary))
