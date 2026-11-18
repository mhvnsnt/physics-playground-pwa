#!/usr/bin/env python3
"""Rank LAFAN1 walk takes as feminine/natural walk candidates (Stream C).

Reads gait_all12_v*.json (measured, real mocap only). LAFAN1 states NO gender
for its 5 subjects, so ranking is by MEASURED gait markers, never by actor sex.
Feminine-gait markers used (comparative, from gait literature — narrower base,
greater pelvic sway/roll relative to stride, higher cadence, shorter steps,
more bent-arm carriage, smoother):
  sway/stride, pelvis roll, cadence ~115-135, step width 0.10-0.20 m,
  elbow range, arm swing 12-25 deg, low jerk, stride 0.6-0.9 m,
  speed 0.8-1.2 m/s, clearance 0.12-0.22 m, bob 0.04-0.08 m.
Each component scores 0..1; weighted sum is the feminine-natural score.
Only walk_valid takes are ranked; the rest are listed with their fail reason.
Baseline: median of the walk1 takes (walk1 = approved Kiriko base walk).
Usage: rank_walks.py gait_all12_v4.json [--out rank.json]
"""
import json, sys

def clamp(x, lo=0.0, hi=1.0):
    return max(lo, min(hi, x))

def band(x, lo, hi, fall):
    """1.0 inside [lo,hi], linear falloff to 0 over `fall` outside."""
    if lo <= x <= hi:
        return 1.0
    if x < lo:
        return clamp(1.0 - (lo - x) / fall)
    return clamp(1.0 - (x - hi) / fall)

def score_take(r):
    stride = abs(r['stride_m']) or 1e-6
    sps = r['pelvis_sway_m'] / stride  # sway per stride
    parts = {
        'sway_per_stride': clamp(sps / 0.30) * 2.0,
        'pelvis_roll': band(r['pelvis_roll_deg'], 10, 15, 12.5) * 1.5,
        'cadence': band(r['cadence_steps_min'], 115, 135, 55) * 1.0,
        'step_width': band(r['step_width_m'], 0.10, 0.20, 0.10) * 1.0,
        'elbow_range': clamp(r['elbow_flex_range_deg'] / 60.0) * 1.5,
        'arm_swing': band(r['arm_swing_deg'], 12, 25, 12) * 1.0,
        'smoothness': clamp(40.0 / max(r['pelvis_jerk_m_s3'], 1)) * 1.5,
        'stride': band(abs(r['stride_m']), 0.6, 0.9, 0.5) * 1.0,
        'speed': band(abs(r['speed_mps']), 0.8, 1.2, 0.5) * 0.5,
        'clearance': band(r['foot_clearance_m'], 0.12, 0.22, 0.10) * 0.5,
        'bob': band(r['vertical_bob_m'], 0.04, 0.08, 0.05) * 0.5,
    }
    total = sum(parts.values())
    return total, parts

def fail_reason(r):
    if r.get('window_fallback'):
        return 'no straight walking window found (turns/idle only at 180/120/90f)'
    why = []
    if not (70 <= r['cadence_steps_min'] <= 170):
        why.append(f"cadence {r['cadence_steps_min']}")
    if not (0.5 <= abs(r['stride_m']) <= 1.6):
        why.append(f"stride {r['stride_m']}")
    if not (0.7 <= abs(r['speed_mps']) <= 1.5):
        why.append(f"speed {r['speed_mps']}")
    if r['vertical_bob_m'] >= 0.12:
        why.append(f"bob {r['vertical_bob_m']}")
    if not (40 <= r['knee_flex_range_deg'] <= 75):
        why.append(f"knee {r['knee_flex_range_deg']}")
    if not (0.05 <= r['foot_clearance_m'] <= 0.25):
        why.append(f"clearance {r['foot_clearance_m']}")
    if r['pelvis_yaw_deg'] >= 20:
        why.append(f"yaw {r['pelvis_yaw_deg']}")
    if r['pelvis_roll_deg'] >= 20:
        why.append(f"roll {r['pelvis_roll_deg']}")
    if r['n_strikes'] < 6:
        why.append(f"strikes {r['n_strikes']}")
    return '; '.join(why) if why else 'fails walk_valid (see flags)'

def main():
    data = json.load(open(sys.argv[1]))
    out_path = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
    valid = [r for r in data if r['walk_valid']]
    invalid = [r for r in data if not r['walk_valid']]
    for r in valid:
        r['fem_score'], r['fem_parts'] = score_take(r)
    valid.sort(key=lambda r: -r['fem_score'])
    # baseline: median of walk1 takes (approved base walk), valid or not
    w1 = [r for r in data if r['file'].startswith('walk1_')]
    def med(key):
        v = sorted(r[key] for r in w1)
        return v[len(v) // 2]
    base = {k: med(k) for k in
            ['speed_mps', 'cadence_steps_min', 'stride_m', 'step_width_m',
             'pelvis_sway_m', 'pelvis_roll_deg', 'pelvis_yaw_deg', 'vertical_bob_m',
             'hip_flex_range_deg', 'knee_flex_range_deg', 'arm_swing_deg',
             'elbow_flex_range_deg', 'foot_clearance_m', 'pelvis_jerk_m_s3']}
    print(f"RANKED FEMININE/NATURAL CANDIDATES ({len(valid)}/{len(data)} walk_valid)")
    print(f"baseline = median of walk1 takes (approved Kiriko base walk)")
    for i, r in enumerate(valid, 1):
        print(f"#{i} {r['file']} score={r['fem_score']:.2f}/12.5 window={r['window']} "
              f"({r['window_frames']}f) speed={r['speed_mps']} cad={r['cadence_steps_min']} "
              f"stride={r['stride_m']} sway={r['pelvis_sway_m']} sway/stride="
              f"{r['pelvis_sway_m']/abs(r['stride_m']):.2f} roll={r['pelvis_roll_deg']} "
              f"arm={r['arm_swing_deg']} elbow={r['elbow_flex_range_deg']} "
              f"width={r['step_width_m']} jerk={r['pelvis_jerk_m_s3']}")
    print(f"\nNOT RANKED ({len(invalid)}):")
    for r in invalid:
        print(f"  - {r['file']} window={r['window']} ({r['window_frames']}f) "
              f"fallback={r.get('window_fallback')} :: {fail_reason(r)}")
    print(f"\nBASELINE walk1 median: speed={base['speed_mps']} cad={base['cadence_steps_min']} "
          f"stride={base['stride_m']} sway={base['pelvis_sway_m']} roll={base['pelvis_roll_deg']} "
          f"arm={base['arm_swing_deg']} elbow={base['elbow_flex_range_deg']} "
          f"jerk={base['pelvis_jerk_m_s3']}")
    if out_path:
        json.dump({'baseline_walk1_median': base,
                   'ranked': valid,
                   'not_ranked': [{**r, 'fail_reason': fail_reason(r)} for r in invalid]},
                  open(out_path, 'w'), indent=1)
        print(f"wrote {out_path}")

if __name__ == '__main__':
    main()
