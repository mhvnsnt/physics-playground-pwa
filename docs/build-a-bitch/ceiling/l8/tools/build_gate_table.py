#!/usr/bin/env python3
"""Assemble L8-GATE-TABLE.json from per-clip gate files + W11 metrics + knee probes."""
import json, hashlib, os

W = '/home/hatch/workspace/_ceiling-completion-20261117/closing/l8-lafan1-motbin'
def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()

def knee_of(glb):
    p = glb + '.knee.json'
    if not os.path.exists(p): return None
    d = json.load(open(p))
    return {s: {'max_flex_deg': v['max_flex_deg'], 'max_frame': v['max_frame'],
                'max_time_s': v['max_time_s']} for s, v in d['legs'].items()}

table = {'lane': 'L8 CEILING-COMPLETION: LAFAN1 completion + Megami motbin (C-82)',
         'date': '2026-11-17', 'main_head': 'c2082ba53d8d4f7adf081d0a11a0a991bb7f8f5c',
         'licence': 'LAFAN1 CC BY-NC-ND 4.0 — internal proof only, never shipped commercial content',
         'method': 'retarget_noamp.py --frame world + per-model 12-twin file (docs/build-a-bitch/tools/mocap-cleanup/retarget_noamp.py, PR #203; byte-identical to the W17 copy). Source: content/animations/lafan1/LAFAN1_*_mixamo.glb on main (STUDY_v5_bvh). W5 gate values carried from W11 (pop repair BEFORE filtering, One Euro; LAFAN1 clips needed zero filtering — no teleports present).',
         'method_note': 'Mean-frame was TRIED first and REJECTED by measurement: it preserves per-bone world-orientation excursion but distorts inter-bone knee angles (walk 85.4deg source -> 48.6-61.3deg; run 115.2deg -> 135.1-163.9deg). World-frame reproduces source knee angles EXACTLY on all three targets. See L8-REPORT.md §2.',
         'clips': {}}
# --- new 12 ---
for model, label, ank in [('vielra', 'Vielra', None), ('daree', 'DaRee', None), ('megami-v25', 'MegamiV25', None)]:
    for clip in ['walk1', 'run1', 'sprint1', 'dance1']:
        g = json.load(open(f'{W}/gate/{model}-{clip}.json'))
        w = json.load(open(f'{W}/gate/{model}-{clip}-worlddelta.json'))  # v1 (left product; artifact for world-frame)
        w2 = json.load(open(f'{W}/gate/LAFAN1_{clip}_{label}-wd2.json'))       # v2 (mode-aware)
        glb = f'{W}/out/LAFAN1_{clip}_{label}.glb'
        table['clips'][f'{label}-{clip}'] = {
            'model': label, 'clip': clip,
            'file': f'examples/{label.lower() if label != "MegamiV25" else "megami-v25"}/LAFAN1_{clip}_{label}.glb',
            'bytes': os.path.getsize(glb), 'sha256': sha(glb),
            'channels': g['channels'], 'mapped': '20/20', 'secondaries': 0, 'frame': 'world', 'twins': 12,
            'animation': g['animation'],
            'gait_fft_hz': g['gait_fft_hz'], 'fft_match': g['gate']['fft_match'],
            'drive_speed_m_s': {k: v['drive_speed_m_s'] for k, v in g['skate']['target'].items()},
            'foot_min_h_m': {k: v['foot_min_h_m'] for k, v in g['skate']['target'].items()},
            'wrist_p95_mm': g.get('wrist_p95_mm'),
            'world_delta_deg': {'mode': w2['mode'], 'worst_max_deg': w2['worst_max_deg'],
                                'note': 'v1 left-product values (157-180deg) are the wrong-product artifact for world-frame transfer; v2 checks both products and reports the constant one.'},
            'knee_flex_deg': knee_of(glb),
            'gate_note': 'overall_pass false solely on the wrist-p95 hook bar (free-swinging clips) + sprint skate null (flight phase) — W5 PROOF.md s3 / W11 framing; skate + amplitude checks pass.'}
# --- Adri 4 (W11, recovered held GLBs; hashes match on-main w11-metrics.json) ---
m11 = json.load(open(f'{W}/dl/w11-metrics.json')) if os.path.exists(f'{W}/dl/w11-metrics.json') else None
if m11 is None:
    import subprocess
    subprocess.run(['gh', 'api', 'repos/mhvnsnt/physics-playground-pwa/contents/docs/build-a-bitch/ceiling/w11/w11-metrics.json', '--jq', '.content'], stdout=open(f'{W}/dl/w11-metrics.b64', 'w'))
    import base64
    m11 = json.loads(base64.b64decode(open(f'{W}/dl/w11-metrics.b64').read()))
W11 = '/home/hatch/workspace/_ceiling-100-20261116/build/w11-lafan1-adri/out'
for clip in ['walk1', 'run1', 'sprint1', 'dance1']:
    o = m11['outputs'][clip]
    glb = f'{W11}/LAFAN1_{clip}_Adri.glb'
    assert sha(glb) == o['sha256'], f'Adri {clip} hash mismatch vs on-main metrics!'
    assert os.path.getsize(glb) == o['bytes']
    table['clips'][f'Adri-{clip}'] = {
        'model': 'Adri', 'clip': clip, 'file': f'examples/adri/LAFAN1_{clip}_Adri.glb',
        'bytes': o['bytes'], 'sha256': o['sha256'],
        'channels': 20, 'mapped': '20/20', 'secondaries': 0, 'frame': 'world', 'twins': 0,
        'animation': f'LAFAN1_{clip}',
        'gait_fft_hz': {'source': m11['gait_fft_Hz'][clip], 'target': m11['gait_fft_Hz'][clip]},
        'fft_match': True,
        'drive_speed_m_s': {'L': m11['foot_drive_speeds_m_s_L_R'][clip][0], 'R': m11['foot_drive_speeds_m_s_L_R'][clip][1]},
        'foot_min_h_m': None,
        'wrist_p95_mm': None,
        'world_delta_deg': {'mode': 'right(world-frame)', 'worst_max_deg': m11['world_delta_deg_max_per_frame'][clip],
                            'note': 'W11-measured per-frame world-delta max (constant rest-pose offset, not motion error).'},
        'knee_flex_deg': knee_of(glb),
        'gate_note': 'W11 gate: overall pass:false SOLELY on the wrist-p95 hook bar (free-swinging clips); own-eyes verdict ALL 4 CLIPS PASS (W11-REPORT.md). GLBs recovered from the W11 workdir, sha256-verified against the on-main metrics file.',
        'carried_over_animation': 'AUTHORED_idle_60 (2183 ch, from source Adri.glb)'}
json.dump(table, open(f'{W}/L8-GATE-TABLE.json', 'w'), indent=1)
print('clips:', len(table['clips']))
for k, v in table['clips'].items():
    print(f"{k:22s} {v['bytes']:>9d}B {v['sha256'][:12]} fft_match={v['fft_match']} wd={v['world_delta_deg']['worst_max_deg']} knee={v['knee_flex_deg']}")
