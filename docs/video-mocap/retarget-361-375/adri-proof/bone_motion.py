import json, struct, numpy as np, sys

def load(p):
    with open(p,'rb') as f:
        f.read(12); clen,ctype=struct.unpack('<II',f.read(8)); js=json.loads(f.read(clen))
        blen,btype=struct.unpack('<II',f.read(8)); bindata=f.read(blen)
    return js,bindata
def read_acc(js,bindata,idx):
    acc=js['accessors'][idx]; bv=js['bufferViews'][acc['bufferView']]
    off=bv.get('byteOffset',0)+acc.get('byteOffset',0)
    comp={5126:'f4',5123:'u2',5125:'u4'}[acc['componentType']]
    ncomp={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[acc['type']]
    return np.frombuffer(bindata,dtype=comp,count=acc['count']*ncomp,offset=off).reshape(acc['count'],ncomp).astype(np.float64)
def quat_to_mat(q):
    x,y,z,w=q.T
    return np.stack([
        1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w),
        2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w),
        2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)],axis=-1).reshape(-1,3,3)

def bone_rotation_motion(path):
    js,bindata=load(path)
    nodes=js['nodes']
    anim=[a for a in js['animations'] if a['name'].startswith('RETARGETED')][0]
    results={}
    for ch in anim['channels']:
        if ch['target']['path']!='rotation': continue
        ni=ch['target']['node']; name=nodes[ni].get('name','?')
        s=anim['samplers'][ch['sampler']]
        vals=read_acc(js,bindata,s['output'])
        R=quat_to_mat(vals)
        # angle of R(t) vs R(0): trace-based, sign-invariant
        M=np.einsum('tij,jk->tik', R, R[0].T)
        tr=np.trace(M,axis1=1,axis2=2)
        ang=np.degrees(np.arccos(np.clip((tr-1)/2,-1,1)))
        # max step-to-step angle
        M2=np.einsum('tij,tji->t', R[1:], R[:-1])
        tr2=M2  # einsum already returned trace(R(t+1) @ R(t).T)
        step=np.degrees(np.arccos(np.clip((tr2-1)/2,-1,1)))
        results[name]=(ang.max(), step.max(), ang.mean())
    # translation motion for root-ish nodes
    trans={}
    for ch in anim['channels']:
        if ch['target']['path']!='translation': continue
        ni=ch['target']['node']; name=nodes[ni].get('name','?')
        s=anim['samplers'][ch['sampler']]
        vals=read_acc(js,bindata,s['output'])
        trans[name]=(np.ptp(vals,axis=0), np.linalg.norm(vals-vals[0],axis=1).max())
    return results, trans

for path in sys.argv[1:]:
    res,tr=bone_rotation_motion(path)
    moving=sorted(((v[0],k,v[1],v[2]) for k,v in res.items() if v[0]>1.0), reverse=True)
    print(f"== {path.split('/')[-1]}: {len(res)} rotation channels, {len(moving)} bones rotate >1 deg from frame 0")
    for mx,name,step,mean in moving[:25]:
        print(f"   {name}: max {mx:.1f} deg from start, max step {step:.1f}, mean {mean:.1f}")
    print("   translation ranges (top by max displacement from start):")
    for name,(rng,mx) in sorted(tr.items(), key=lambda kv:-kv[1][1])[:8]:
        print(f"   {name}: range {np.round(rng,3)} max disp {mx:.3f} m")
