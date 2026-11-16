# Auto Rig Pro (ARP) deform-bone config builder.
# Usage: make_config_arp.py <probe.json> <Model> <out.json>
import json, sys, re
probe, model, out = sys.argv[1], sys.argv[2], sys.argv[3]
data = json.load(open(probe))
arm = None
for a in data['armatures']:
    names = [b['name'] for b in a['bones']]
    if 'root.x' in names and 'spine_01.x' in names:
        arm = a
        break
assert arm, 'no ARP armature found'
names = set(b['name'] for b in arm['bones'])
def side(s):  # '.L' donor suffix -> arp lower suffix '.l'
    return '.' + s.lower()
M = {}
TW = []
spine = sorted([n for n in names if re.fullmatch(r'spine_\d+\.x', n)],
               key=lambda n: int(re.search(r'(\d+)', n).group(1)))
assert len(spine) >= 2, spine
DONOR_SPINE = ['DEF-hips', 'DEF-spine.001', 'DEF-spine.002', 'DEF-spine.003']
n = len(spine)
if n == 2:
    # shortest chain (Lestya): pelvis sway + top chest segment
    idx = [0, 1]
    DONOR_SPINE = ['DEF-hips', 'DEF-spine.003']
elif n == 3:
    # short chain (Baigo): skip the lowest donor segment
    idx = [0, 1, 2]
    DONOR_SPINE = ['DEF-hips', 'DEF-spine.002', 'DEF-spine.003']
else:
    idx = [0, round((n - 1) * 0.4), round((n - 1) * 0.72), n - 1]
    assert len(set(idx)) == 4, (spine, idx)
for tgt_i, don in zip(idx, DONOR_SPINE):
    M[spine[tgt_i]] = [don, 1.0]
M['neck.x'] = ['DEF-neck', 1.0]
M['head.x'] = ['DEF-head', 1.0]
if 'J_Bip_C_Head' in names:
    M['J_Bip_C_Head'] = ['DEF-head', 1.0]
for S in ('L', 'R'):
    s = side(S)
    M['shoulder' + s] = ['DEF-shoulder.' + S, 1.0]
    # ARP skin weights live on the *_stretch bones, not arm/thigh
    M['arm_stretch' + s] = ['DEF-upper_arm.' + S, 1.0]
    M['forearm_stretch' + s] = ['DEF-forearm.' + S, 1.0]
    if 'forearm_twist' + s in names:
        M['forearm_twist' + s] = ['DEF-forearm.' + S, 1.0]
        TW.append('forearm_twist' + s)
    M['hand' + s] = ['DEF-hand.' + S, 1.0]
    M['thigh_stretch' + s] = ['DEF-thigh.' + S, 1.0]
    M['leg_stretch' + s] = ['DEF-shin.' + S, 1.0]
    M['foot' + s] = ['DEF-foot.' + S, 1.0]
    if 'toes_01' + s in names:
        M['toes_01' + s] = ['DEF-toe.' + S, 1.0]
cfg = {
    'map': M,
    'ride': [],
    'twist_bones': TW,
    'hips_target': 'root.x',
    'armature': arm['name'],
    'clips': [['Idle_Loop', model + 'Idle'], ['Walk_Loop', model + 'Walk']],
    'keep': [a['name'] for a in data.get('actions', [])],
}
json.dump(cfg, open(out, 'w'), indent=1)
print(model, 'armature:', arm['name'], '| mapped:', len(M), '| spine samples:', [spine[i] for i in idx])
