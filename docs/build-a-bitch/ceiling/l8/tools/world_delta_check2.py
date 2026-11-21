#!/usr/bin/env python3
"""W11-style per-frame world-delta check, mode-aware (fixes v1).
Mean-frame retarget: Q_tgt(t) = M * Q_src(t)  -> Q_tgt*inv(Q_src) constant (LEFT product).
World-frame retarget: Q_tgt(t) = Q_src(t) * C  -> inv(Q_src)*Q_tgt constant (RIGHT product).
v1 checked only the LEFT product, so world-frame clips scored 157-180 deg (an artifact:
the LEFT product of a world-frame transfer is a conjugation that varies over the swing).
v2 checks BOTH and reports the constant one. Exact transfer => ~0.000 deg on the right product.
Usage: world_delta_check2.py <source_mixamo.glb> <target_clip.glb> [--out JSON]"""
import json, sys
import numpy as np
sys.path.insert(0, '/home/hatch/workspace/_ceiling-100-20261116/build/w11-lafan1-adri')
from measure_adri import load, sample_rot, qmul, node_local
from world_delta_check import world_quats, qinv, angle_deg
SRC = {'hips':'mixamorig:Hips','spine1':'mixamorig:Spine','spine2':'Spine1',
 'chest':'Spine2','neck':'mixamorig:Neck','head':'mixamorig:Head',
 'shoulder.L':'mixamorig:LeftShoulder','upperarm.L':'mixamorig:LeftArm',
 'forearm.L':'mixamorig:LeftForeArm','hand.L':'mixamorig:LeftHand',
 'thigh.L':'mixamorig:LeftUpLeg','shin.L':'mixamorig:LeftLeg','foot.L':'mixamorig:LeftFoot',
 'shoulder.R':'mixamorig:RightShoulder','upperarm.R':'mixamorig:RightArm',
 'forearm.R':'mixamorig:RightForeArm','hand.R':'mixamorig:RightHand',
 'thigh.R':'mixamorig:RightUpLeg','shin.R':'mixamorig:RightLeg','foot.R':'mixamorig:RightFoot'}

def main():
    src, tgt = sys.argv[1], sys.argv[2]
    out = sys.argv[sys.argv.index('--out')+1] if '--out' in sys.argv else None
    sjs, sb = load(src); tjs, tb = load(tgt)
    sanim = sjs['animations'][0]
    tanim = next((x for x in tjs['animations'] if 'retarget_noamp' in x.get('name','')), None) or \
            next((x for x in tjs['animations'] if 'LAFAN1' in x.get('name','')), tjs['animations'][0])
    mapped = tanim.get('extras', {}).get('mapped', {})
    sname = {n.get('name'): i for i, n in enumerate(sjs['nodes'])}
    tname = {n.get('name'): i for i, n in enumerate(tjs['nodes'])}
    _, srot = sample_rot(sjs, sb, sanim, set(sjs['skins'][0]['joints']))
    _, trot = sample_rot(tjs, tb, tanim, set(tjs['skins'][0]['joints']))
    res = {'source': src, 'target': tgt, 'animation': tanim.get('name'), 'bones': {}}
    worst_left = worst_right = 0.0
    for role, tgt_name in mapped.items():
        si = sname.get(SRC.get(role, role)); ti = tname.get(tgt_name)
        if si is None or ti is None:
            res['bones'][role] = {'error': f'src={si} tgt={ti}'}; continue
        sq = world_quats(sjs, srot, si); tq = world_quats(tjs, trot, ti)
        n = min(len(sq), len(tq)); sq, tq = sq[:n], tq[:n]
        left = qmul(tq, qinv(sq))
        right = qmul(qinv(sq), tq)
        dl = angle_deg(left, np.tile(left[0], (n, 1)))
        dr = angle_deg(right, np.tile(right[0], (n, 1)))
        res['bones'][role] = {'left_max_deg': round(float(dl.max()), 4), 'right_max_deg': round(float(dr.max()), 4)}
        worst_left = max(worst_left, float(dl.max())); worst_right = max(worst_right, float(dr.max()))
    res['worst_left_max_deg'] = round(worst_left, 4)
    res['worst_right_max_deg'] = round(worst_right, 4)
    res['mode'] = 'left(mean-frame)' if worst_left <= worst_right else 'right(world-frame)'
    res['worst_max_deg'] = round(min(worst_left, worst_right), 4)
    print(json.dumps(res, indent=1)[:1500])
    if out:
        json.dump(res, open(out, 'w'), indent=1); print('wrote', out)

if __name__ == '__main__':
    main()
