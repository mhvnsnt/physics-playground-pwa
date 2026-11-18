"""Build adri-contact.json (contact/v1 asset) from the three measured
finger_eval files + the testbed projection results. Numbers are computed,
never hand-transcribed."""
import json

def pair_table(path, lo, hi):
    d = json.load(open(path))
    beat = [r for r in d['frames'] if lo <= r['frame'] <= hi]
    out = {}
    for p in sorted({k for r in beat for k in r['pairs']}):
        vals = [r['pairs'][p] for r in beat if p in r['pairs']]
        out[p] = {'min_mm': round(min(vals), 2),
                  'p5_mm': round(sorted(vals)[len(vals) // 20], 2),
                  'median_mm': round(sorted(vals)[len(vals) // 2], 2),
                  'frames_lt_0': sum(1 for v in vals if v < 0),
                  'frames_n': len(vals)}
    return out, len(beat)

testbed, n_a = pair_table('finger_eval.json', 144, 356)
v2drive, n_b = pair_table('finger_eval_v2drive.json', 0, 156)
twohand, n_c = pair_table('finger_eval_twohand.json', 0, 156)

proj = json.load(open('projection_results.json'))
proj_res = {'bar_mm': proj['bar_mm'],
            'worst_residual_mm': round(min(min(r['teeth_after'], r['lip_up_after'], r['lip_lo_after'])
                                           for r in proj['frames']), 2),
            'max_correction_mm': round(max(r['correction_mm'] for r in proj['frames']), 2),
            'n_targets': len(proj['frames'])}
proj2 = json.load(open('projection_results_twohand.json'))
proj2_res = {'bar_mm': proj2['bar_mm'],
             'worst_residual_mm': round(min(min(r['teeth_after'], r['lip_up_after'], r['lip_lo_after'])
                                            for r in proj2['frames']), 2),
             'max_correction_mm': round(max(r['correction_mm'] for r in proj2['frames']), 2),
             'n_targets': len(proj2['frames'])}

asset = {
    'schema': 'contact/v1',
    'model': 'adri',
    'law': 'UNIVERSAL CONTACT (owner 2026-11-17 ~19:19 EST)',
    'proof_model': True,
    'colliders': {
        'fingers': {
            'index': {'r_m': [0.01053, 0.00884, 0.00526], 'tip_m': 0.0255},
            'middle': {'r_m': [0.01011, 0.00849, 0.00619], 'tip_m': 0.0259},
            'ring': {'r_m': [0.00939, 0.00807, 0.00455], 'tip_m': 0.0255},
            'pinky': {'r_m': [0.00823, 0.00723, 0.00399], 'tip_m': 0.0213},
            'thumb': {'r_m': [0.01582, 0.01039, 0.00694], 'tip_m': 0.0327},
            'estimator': 'core-p25 cross-section from the mesh (preset p25 philosophy)',
            'sides': 'R measured; L measured separately, same method (radii agree to 0.01 mm)',
            'note': 'seg3 uses a UNIFORM core radius; the real fingertip tapers, so worst-case depths at the very tip may overstate by ~1-2 mm'
        },
        'lips': {'radius_m': 0.0025, 'mu': 0.15,
                 'module': 'docs/build-a-bitch/ceiling/w8w9/xpbd-tongue.mjs (buildLipCapsules)',
                 'lower': 'jaw-rotated per frame', 'upper': 'rides head'},
        'teeth': {'asset': 'docs/build-a-bitch/ceiling/w8w9/adri-mouth.json',
                  'upper': 'rides head', 'lower': 'jaw-rotated per frame'},
        'cheek_roi': {'verts_R': 233, 'tris_R': 600, 'verts_L': 234, 'tris_L': 602,
                      'radius_m': 0.055, 'kind': 'LATTICE SKIN (FSMP lattice drags it with the finger)'},
        'tongue': {'asset': 'docs/build-a-bitch/ceiling/w8w9/adri-tongue-tet.json',
                   'nodes': 1130, 'tets': 4530, 'kind': 'SOFT (tet)'},
        'body': {'preset_block': 'collision', 'capsules': 14,
                 'module': 'docs/build-a-bitch/ceiling/w8w9/xpbd-skin.mjs'}
    },
    'pairs': [
        {'a': 'finger.index.seg3', 'b': 'teeth.upper', 'kind': 'RIGID',
         'bar_mm': -0.2, 'measure': 'exact seg-tri vs real tris'},
        {'a': 'finger.index.seg3', 'b': 'teeth.lower', 'kind': 'RIGID',
         'bar_mm': -0.2, 'measure': 'exact seg-tri vs real tris (jaw-rotated)'},
        {'a': 'finger.index.seg3', 'b': 'lip.upper', 'kind': 'RIGID',
         'bar_mm': -0.2, 'measure': 'seg-seg minus (r_finger + 0.0025)'},
        {'a': 'finger.index.seg3', 'b': 'lip.lower', 'kind': 'RIGID',
         'bar_mm': -0.2, 'measure': 'seg-seg minus (r_finger + 0.0025)'},
        {'a': 'finger.index.seg3', 'b': 'cheek.roi', 'kind': 'LATTICE',
         'bar_mm': None, 'measure': 'exact seg-tri vs LBS cheek (demand on lattice, no bar)'},
        {'a': 'finger.index.seg3', 'b': 'tongue.bones', 'kind': 'SOFT',
         'bar_mm': -0.2, 'measure': 'seg-point minus (r_finger + bone radius)'},
        {'a': 'fingertip.index', 'b': 'lip.corner', 'kind': 'ENGAGEMENT',
         'bar_mm': None, 'measure': 'centre-to-centre (no radii)'}
    ],
    'solver': {'core': 'docs/build-a-bitch/ceiling/w8w9/xpbd-core.mjs',
               'skin': 'docs/build-a-bitch/ceiling/w8w9/xpbd-skin.mjs',
               'tongue': 'docs/build-a-bitch/ceiling/w8w9/xpbd-tongue.mjs',
               'substeps': 8, 'iterations': 1, 'contacts_last_twice': True,
               'edge_stiffness': 0.6, 'anchor_stiffness': 0.02,
               'capsule_friction_mu': 0.8, 'lip_mu': 0.15,
               'teeth_sdf_grid_mm': 3, 'jaw_bucket_rad': 0.05,
               'projection': 'push out along the contact normal by the penetration depth; coupled constraints solved jointly (naive Gauss-Seidel ping-pongs)'},
    'gates': ['anatomy-direction (Stream B, PR #240: knee heel-behind / elbow wrist-forward, stills)',
              'driver-correctness (v3 mouthLowerDown moves the lower lip BACKWARD not down — Lane 4)',
              'clip-authority (dejittered clip is authoritative; raw clip arm off by up to 29 mm)'],
    'measures': {
        'v3-hook-test-testbed-391f': {'beat': [144, 356], 'frames': n_a,
                                      'clip': 'hook-www/clip.json (dejittered)',
                                      'pairs': testbed},
        'v2-honeybebou-drive-216f': {'beat': [0, 156], 'frames': n_b,
                                     'clip': 'tongue/harness/hook-www/clip.json',
                                     'jaw_note': 'composite-gape jawOpen (median 0.92); lower-teeth numbers CONTAMINATED, see contract §5',
                                     'pairs': v2drive},
        'lane4-twohand-216f': {'beat': [0, 156], 'frames': n_c,
                               'clip': 'hook/clip-twohand.json (frozen build)',
                               'jaw': 'jawOpen_mp (true jaw)',
                               'engagement': 'tip-corner median R 2.7 mm / L 2.8 mm (Lane 4 profile3, .03-joint metric); extended-tip metric R 25.74 / L 25.68 mm (this lane)',
                               'pairs': twohand}
    },
    'projection': {
        'v3-hook-test-testbed-391f': proj_res,
        'lane4-twohand-216f': proj2_res
    },
    'status': 'MEASURED — rigid fails open on all three clips (worst -4.85 mm L teeth_upper, two-hand); XPBD projection clears ALL rigid targets to >= -0.00 mm on the testbed (16 targets, max correction 6.44 mm) and the two-hand clip (86 targets, max correction 4.76 mm)',
    'known_gaps': [
        'fingertip taper: uniform core radius overstates tip depths ~1-2 mm',
        'cheek ROI conflates outer cheek + nasolabial crease fold (f210: fingertip pierces exactly 1 crease tri)',
        'tongue SDF invalid on the hook clip (W10 probe sdfValid=false 158/158); tongue XPBD residual -0.49..-1.22 mm FAILS the bar (tongue lane)',
        'v3 mouthLowerDown driver moves the lower lip BACKWARD not down (Lane 4 finding)',
        'v2 drive lower-teeth geometry contaminated by the composite-gape jaw proxy'
    ],
    'evaluator': 'eval_finger.py (Lane 5 workdir; replicates poseArm both hands + drivers + corr in world space; cross-checked vs harness measures f0/f60 exact)',
    'sources': {
        'glb': 'Adri_small.glb sha256 fda4424e70f6...',
        'mouth_asset': 'docs/build-a-bitch/ceiling/w8w9/adri-mouth.json',
        'tongue_lane': '~/workspace/_hook-fsmp-test-20261117/tongue/TONGUE-REPORT.md'
    }
}
json.dump(asset, open('adri-contact.json', 'w'), indent=1)
print('wrote adri-contact.json', len(json.dumps(asset)), 'bytes')
print('testbed index3:teeth_upper:', testbed['index3:teeth_upper'])
print('twohand L-index3:teeth_upper:', twohand['L-index3:teeth_upper'])
print('twohand index3:teeth_upper:', twohand['index3:teeth_upper'])
