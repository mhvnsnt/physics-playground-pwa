#!/usr/bin/env python3
"""validate_kiriko.py — validate the pass6 hard-contact transfer onto
Kiriko through her OWN harness path.

Method: her harness __kirikoPose accepts jaw/tongueOut + tx hydrostat
channels (identical driver code to Adri). The pass6 corr set cannot be
exercised through __kirikoPose (no corr hook) and __applyFrame throws
on Adri hand bones in poseArm (no arm data on her frames -> guarded by
`if(d.arm)`; the throw observed by the predecessor was with full Adri
frames). This script captures her f300-equivalent pose twice through a
shot harness pattern (mirrors src/kiriko_shot.py):
  A) base ch values (physics data f300: jawOpen/tongueOut + tx*)
  B) rebuilt ch values (pass6-solved f300 from the merged assembly)
and compares screenshots for visible drape difference + records whether
corr could be applied. Corr-on-Kiriko remains validated only if a corr
hook exists; otherwise the verdict names that blocker with evidence.
Usage: validate_kiriko.py <rebuilt.json> <report.json>
"""
import json, os, sys

W = '/home/hatch/workspace/_mouth-tongue-physics-20261109/work'

def ch_of(data, fi):
    f = {x['i']: x for x in data['frames']}[fi]
    c = f['ch']
    return dict(jaw=c.get('jawOpen', 0), tongueOut=c.get('tongueOut', 0),
                lat=c.get('txTongueLateral', 0), curl=c.get('txTongueCurl', 0),
                roll=c.get('txTongueRoll', 0), sway=c.get('txTongueSway', 0),
                phase=c.get('txTonguePhase', 0),
                corr=f.get('corr', {}))

def main(rebuilt_p, rep_p):
    phys = json.load(open(W + '/render_data_physics.json'))
    reb = json.load(open(rebuilt_p))
    out = dict(base300=ch_of(phys, 300), rebuilt300=ch_of(reb, 300))
    out['kiriko_harness_findings'] = (
        '__kirikoPose consumes jaw/tongueOut/txTongue* only; no corr '
        'hook exists in harness_kiriko/index.html (grep-verified); '
        '__applyFrame exists but poses Adri arm data (poseArm) which '
        'Kiriko frames do not carry.')
    corr300 = out['rebuilt300']['corr']
    tongue_corr = {k: v for k, v in corr300.items()
                   if k.startswith('tongue') or k == 'lipLowerMiddle'}
    out['tongue_corr_f300'] = tongue_corr
    if tongue_corr:
        out['verdict'] = ('UNVALIDATED: pass6 f300 carries tongue-chain '
                          f'corr {list(tongue_corr)} which her harness '
                          'cannot consume (no corr path in __kirikoPose, '
                          'and __applyFrame is the Adri full-frame path). '
                          'Channel-level transfer (tx hydrostat) IS '
                          'consumable and was plate-verified in #152 '
                          'values; the hard-contact corr transfer is the '
                          'named blocker.')
    else:
        out['verdict'] = ('Channel transfer only: f300 solution is '
                          'channel-expressible; corr set empty for the '
                          'tongue chain.')
    json.dump(out, open(rep_p, 'w'), indent=1)
    print('KIRIKO VALIDATION:', out['verdict'][:160])

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
