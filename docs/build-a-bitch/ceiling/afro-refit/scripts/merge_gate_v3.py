import json, sys
W = '/home/hatch/workspace/_afro-refit-20261110/work'
P = '/home/hatch/workspace/_afro-refit-20261110/proof/megami-afro-v3'
segs = []
for s in [0, 40, 80, 120]:
    segs += json.load(open(f'{W}/measures-v3-seg{s}.json'))
segs.sort(key=lambda m: m['frame'])
assert len(segs) == 160 and [m['frame'] for m in segs] == list(range(160)), f'coverage broken: {len(segs)}'
json.dump(segs, open(f'{P}/measures-after.json', 'w'), indent=1)
json.dump(segs, open(f'{P}/measures/measures-v3-merged.json', 'w'), indent=1)
v2 = json.load(open('/home/hatch/workspace/_afro-refit-20261110/proof/megami-afro-v2/measures-after.json'))
def win(ms, a, b):
    w = [m for m in ms if a <= m['frame'] <= b]
    mi = max(w, key=lambda m: m['inside']); mp = max(w, key=lambda m: m['maxPenM'])
    return dict(maxInside=mi['inside'], maxInsideFrame=mi['frame'], maxPenMm=round(mp['maxPenM']*1000, 1),
                maxPenFrame=mp['frame'],
                meanInside=round(sum(m['inside'] for m in w)/len(w), 1))
rows = {}
for name, (a, b) in {'settled(0)': (0, 0), 'turn(25-65)': (25, 65), 'sway(115-150)': (115, 150),
                     'run(0-159)': (0, 159), 'final(159)': (159, 159)}.items():
    rows[name] = {'v2': win(v2, a, b), 'v3': win(segs, a, b)}
gate = {'frames': 160,
        'maxInsideAnyFrame': max(m['inside'] for m in segs),
        'maxPenMmAnyFrame': round(max(m['maxPenM'] for m in segs)*1000, 2),
        'framesWithPenetration': sum(1 for m in segs if m['inside'] > 0),
        'maxHardResidual': max((m['mass']['hardResidual'] if m.get('mass') else 0) for m in segs),
        'maxTouched': max((m['mass']['touched'] if m.get('mass') else 0) for m in segs),
        'maxDispMm': round(max((m['mass']['maxDispM'] if m.get('mass') else 0) for m in segs)*1000, 1),
        'tris50Note': 'per-frame measures carry no tris50 (same as v2); tris evidence = diag dumps at f44/f133 + settled node test'}
summary = {'gate': gate, 'windows': rows}
json.dump(summary, open(f'{P}/summary-after.json', 'w'), indent=1)
json.dump(summary, open(f'{W}/gate-v3.json', 'w'), indent=1)
print(json.dumps(summary, indent=1))
