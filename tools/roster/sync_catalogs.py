#!/usr/bin/env python3
"""Write measured truth into content/models.json (+ models-data.js) and content/on-disk-models.json.
Records facts only. Never marks a character unplayable or swaps it; frozen/no-clip rigs point at the source-first fix."""
import json,os
T={x['path']:x for x in json.load(open('docs/roster-truth-2026-11-05.json'))}
FIX='WORKING-METHOD.md: re-export from the original blend, or retarget a real clip onto this rig in Blender 5.2; no JS breathing/guard'
def meas(p):
    x=T.get(p)
    if not x: return {'verdict':'FILE_NOT_IN_REPO'}
    d={'verdict':x['verdict'],'bytes':x['bytes'],'joints':x.get('joints',0),'meshes':x.get('meshes',0),'images':x.get('images',0),
       'clips':[{'name':c['name'],'duration_s':c['duration_s'],'moving_joints':c['moving_skin_joints'],'motion':c['motion']} for c in x.get('clips',[])],
       'measured':'2026-11-05 tools/roster/measure_glb.py'}
    if x['verdict'] in('FROZEN_CLIPS','NO_CLIPS','MOTION_BUT_BROKEN_TIMES') and x.get('joints',0)>20: d['fix']=FIX
    return d
m=json.load(open('content/models.json'));have=set()
for e in m['models']:
    if e.get('kind')=='glb':
        p=os.path.normpath(e['base']+e['file']);have.add(p);e['measured']=meas(p)
for p,x in sorted(T.items()):
    if p in have or not (p.startswith('content/props') or p.startswith('content/scenes') or p.startswith('examples/toys')): continue
    m['models'].append({'name':os.path.basename(p)[:-4],'kind':'glb','base':os.path.dirname(p)+'/','file':os.path.basename(p),
      'source':'local','category':'prop','license':'see folder notes / docs (not restated here)','notes':'Prop added to catalog 2026-11-05 from disk measurement.','measured':meas(p)})
json.dump(m,open('content/models.json','w'),indent=2,ensure_ascii=False)
open('content/models-data.js','w').write('/* generated from content/models.json — do not hand-edit. */\nwindow.MODELS_DATA = '+json.dumps(m['models'],indent=2,ensure_ascii=False)+';\n')
o=json.load(open('content/on-disk-models.json'))
ex={os.path.basename(os.path.dirname(p)).replace('-',''):p for p in T if p.startswith('examples/')}
for k in('held_back','menu_wired'):
    for e in o[k]:
        p=ex.get(e.get('id','').replace('-','').replace('_',''))
        if not p and e.get('phone_glb'): p=next((q for q in T if q.endswith('/'+e['phone_glb'])),None)
        e['repo_status_2026_11_05']={'in_repo':p,**meas(p)} if p else {'in_repo':None,'note':'no matching examples/ folder on 2026-11-05'}
o['measured_2026_11_05']='Per-file truth: docs/roster-truth-2026-11-05.json. held_back/menu_wired entries now carry repo_status_2026_11_05; several held_back phone GLBs ARE in examples/ now.'
json.dump(o,open('content/on-disk-models.json','w'),indent=2,ensure_ascii=False)
print(len(m['models']))
