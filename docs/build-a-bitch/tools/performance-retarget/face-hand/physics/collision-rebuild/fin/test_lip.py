import json, sys, time
sys.path.insert(0, 'src2')
import pass5, pass6
data = json.load(open('render_data_physics.json'))
cfg = dict(data.get('cfg') or {}); cfg.update(pass5.CFGX)
f = {x['i']: x for x in data['frames']}[300]
t0 = time.time()
solved, rep = pass6.solve_frame(f, cfg)
print('f300 RESULT', rep['PASS'], rep['final'], 'secs %.0f' % (time.time()-t0))
print('corr keys:', list(solved.get('corr', {}).keys()))
