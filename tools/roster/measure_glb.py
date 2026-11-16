#!/usr/bin/env python3
"""Measure GLB files from real bytes: meshes, skins, joints, clips, and whether bones actually move."""
import json, struct, sys, os, subprocess
import numpy as np
CT={5120:np.int8,5121:np.uint8,5122:np.int16,5123:np.uint16,5125:np.uint32,5126:np.float32}
NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
def load(p):
    b=open(p,'rb').read()
    if b[:4]!=b'glTF': return None,None
    o=12;js=None;bin_=None
    while o<len(b):
        L,t=struct.unpack_from('<II',b,o);c=b[o+8:o+8+L]
        if t==0x4E4F534A: js=json.loads(c)
        elif t==0x004E4942: bin_=c
        o+=8+L
    return js,bin_
def acc(js,bin_,i):
    a=js['accessors'][i]
    if 'bufferView' not in a: return np.zeros((a['count'],NC[a['type']]))
    bv=js['bufferViews'][a['bufferView']]
    dt=CT[a['componentType']];n=NC[a['type']];off=bv.get('byteOffset',0)+a.get('byteOffset',0)
    st=bv.get('byteStride');isz=np.dtype(dt).itemsize*n
    if st and st!=isz:
        raw=np.frombuffer(bin_,np.uint8,a['count']*st,off).reshape(a['count'],st)[:,:isz].copy()
        return raw.view(dt).reshape(a['count'],n).astype(np.float64)
    return np.frombuffer(bin_,dt,a['count']*n,off).reshape(a['count'],n).astype(np.float64)
def measure(p):
    r={'path':p,'bytes':os.path.getsize(p)}
    try: js,bin_=load(p)
    except Exception as e: r['verdict']='PARSE_ERROR';r['error']=str(e);return r
    if js is None: r['verdict']='NOT_GLB';return r
    r.update(meshes=len(js.get('meshes',[])),images=len(js.get('images',[])),nodes=len(js.get('nodes',[])),
      skins=len(js.get('skins',[])),joints=max([len(s['joints']) for s in js.get('skins',[])] or [0]),
      generator=js.get('asset',{}).get('generator'))
    joints=set(j for s in js.get('skins',[]) for j in s['joints'])
    clips=[]
    for an in js.get('animations',[]):
        moving=set();dur=0;keys=0
        for ch in an['channels']:
            sm=an['samplers'][ch['sampler']];tn=ch['target'].get('node');path=ch['target']['path']
            if bin_ is None: continue
            t=acc(js,bin_,sm['input']);v=acc(js,bin_,sm['output'])
            dur=max(dur,float(t.max()) if len(t) else 0);keys=max(keys,len(t))
            if path in('rotation','translation') and len(v)>1 and float(np.ptp(v,axis=0).max())>1e-4:
                moving.add(tn)
        mj=len(moving&joints) if joints else len(moving)
        clips.append({'name':an.get('name'),'channels':len(an['channels']),'duration_s':round(dur,3),'max_keys':keys,
          'moving_nodes':len(moving),'moving_skin_joints':mj,'time_ok':bool(np.isfinite(dur) and 0<dur<600),'motion':'MOVES' if mj>=3 else ('FROZEN' if keys<=1 or mj==0 else 'BARELY')})
    r['animations']=len(clips);r['clips']=clips
    if not clips: r['verdict']='NO_CLIPS' if r['skins'] else 'STATIC_PROP'
    elif any(c['motion']=='MOVES' and c['time_ok'] for c in clips): r['verdict']='HAS_REAL_MOTION'
    elif any(c['motion']=='MOVES' for c in clips): r['verdict']='MOTION_BUT_BROKEN_TIMES'
    else: r['verdict']='FROZEN_CLIPS'
    return r
if __name__=='__main__':
    root=sys.argv[1];out=sys.argv[2]
    files=subprocess.check_output(['git','-C',root,'ls-files','-z','*.glb','*.gltf']).decode().split('\0')
    files=[f for f in files if f]
    res=[measure(os.path.join(root,f)) for f in files]
    for x in res: x['path']=os.path.relpath(x['path'],root)
    json.dump(res,open(out,'w'),indent=1)
    for x in res: print(f"{x.get('verdict'):16} {x['bytes']:>11} j{x.get('joints',0):<4} a{x.get('animations',0):<3} {x['path']}  {[ (c['name'],c['duration_s'],c['moving_skin_joints']) for c in x.get('clips',[])][:4]}")
