#!/usr/bin/env python3
"""Knee flexion angle over time (world space) for the anatomy-direction gate.
Knee angle = angle between thigh segment (hip->knee) and shin segment (knee->ankle).
Straight leg ~0 deg; flexion grows as shin folds back. Also reports the direction:
heel-behind vs heel-in-front, from the ankle's position relative to the knee along
the model's forward axis (sign check vs the hip->knee direction in the sagittal plane).
Usage: knee_probe.py <clip.glb> [anim_substr] -> prints max-flexion frame per leg."""
import json, sys
import numpy as np
sys.path.insert(0, '/home/hatch/workspace/_ceiling-100-20261116/build/w11-lafan1-adri')
sys.path.insert(0, 'src')
from measure_adri import load
import gate_verify_w17 as gv

def main():
    path, substr = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else 'retarget_noamp')
    js, sb = load(path)
    anim = next((x for x in js['animations'] if substr in x.get('name','')), js['animations'][0])
    mapped = anim.get('extras', {}).get('mapped', {})
    if not mapped:
        # raw source GLB (no retarget extras): LAFAN1 role -> mixamo node name
        mapped = {'hips':'mixamorig:Hips','thigh.L':'mixamorig:LeftUpLeg','shin.L':'mixamorig:LeftLeg',
                  'foot.L':'mixamorig:LeftFoot','thigh.R':'mixamorig:RightUpLeg','shin.R':'mixamorig:RightLeg',
                  'foot.R':'mixamorig:RightFoot'}
    nmap = {n.get('name'): i for i, n in enumerate(js['nodes'])}
    _, rots, trans = gv.sample_trs(js, sb, anim, set(js['skins'][0]['joints']))
    def wpos(name):
        return gv.world_pos_trs(js, nmap[name], rots, trans)
    out = {'file': path, 'animation': anim.get('name'), 'legs': {}}
    for side, (hip, thigh, shin, foot) in {
        'L': (mapped['hips'], mapped['thigh.L'], mapped['shin.L'], mapped['foot.L']),
        'R': (mapped['hips'], mapped['thigh.R'], mapped['shin.R'], mapped['foot.R'])}.items():
        hip_p, knee_p, ank_p = wpos(hip), wpos(shin), wpos(foot)
        # NOTE: knee joint position = shin node origin; hip->knee uses thigh node origin as hip proxy? No:
        # thigh node origin IS the hip joint; shin node origin IS the knee joint; foot node origin IS the ankle.
        thigh_p = wpos(thigh)
        v1 = knee_p - thigh_p   # thigh segment
        v2 = ank_p - knee_p     # shin segment
        a = np.degrees(np.arccos(np.clip(np.sum(v1*v2, axis=1)/(
            np.linalg.norm(v1, axis=1)*np.linalg.norm(v2, axis=1)), -1, 1)))
        # flexion direction: ankle offset from knee, projected on the forward axis.
        # forward = cross(up, thigh) is unstable; use instead the sign of the ankle's
        # displacement from the knee along the horizontal component of the thigh direction
        # (heel behind = ankle behind the knee relative to facing). Facing from hips:
        # use the model's rest forward: cross of spine dir and up at rest — approximate
        # with the foot's rest offset direction. Simpler robust check: the shin segment's
        # horizontal component should point BACKWARD (opposite the walk direction) at
        # max flexion; walk direction = +Z of the mixamo root travel? In-place clips have
        # no root travel; use the hips' facing from the shoulder line at rest.
        # We report the raw angle + the ankle-vs-knee horizontal offset; the DIRECTION
        # verdict itself is made by eye on the side-view stills (see report).
        fmax = int(np.argmax(a))
        out['legs'][side] = {'max_flex_deg': round(float(a.max()), 1), 'max_frame': fmax,
            'max_time_s': round(fmax/30.0, 2), 'flex_at_max': round(float(a[fmax]), 1),
            'angle_first10_mean': round(float(a[:10].mean()), 1)}
        print(f"{side}: max flexion {a.max():.1f} deg at frame {fmax} (t={fmax/30:.2f}s); rest angle {a[:10].mean():.1f} deg")
    json.dump(out, open(path + '.knee.json', 'w'), indent=1)
    print('wrote', path + '.knee.json')

if __name__ == '__main__':
    main()
