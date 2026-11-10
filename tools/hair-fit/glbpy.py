import json,struct,numpy as np
CT={5120:np.int8,5121:np.uint8,5122:np.int16,5123:np.uint16,5125:np.uint32,5126:np.float32}
NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
NORM={5120:127,5121:255,5122:32767,5123:65535}
class G:
  def __init__(s,p):
    b=open(p,'rb').read();L=struct.unpack('<I',b[12:16])[0];s.j=json.loads(b[20:20+L]);s.b=b;s.bin0=20+L+8
    s.par={}
    for i,n in enumerate(s.j['nodes']):
      for c in n.get('children',[]): s.par[c]=i
    s.idx={n.get('name'):i for i,n in enumerate(s.j['nodes'])}
  def raw(s,bvi,off,ct,cnt,n,norm=False):
    bv=s.j['bufferViews'][bvi];dt=np.dtype(CT[ct]);st=bv.get('byteStride',dt.itemsize*n)
    o=s.bin0+bv.get('byteOffset',0)+off
    out=np.empty((cnt,n));
    a=np.frombuffer(s.b,dtype=np.uint8,count=st*(cnt-1)+dt.itemsize*n,offset=o)
    v=np.lib.stride_tricks.as_strided(np.frombuffer(a.tobytes()+b'\0'*8,dtype=dt) if True else None,shape=(cnt,n),strides=(st,dt.itemsize)) if st%dt.itemsize==0 else None
    v=v.astype(np.float64)
    if norm: v=np.maximum(v/NORM[ct],-1)
    return v
  def acc(s,i):
    a=s.j['accessors'][i];n=NC[a['type']]
    out=np.zeros((a['count'],n))
    if 'bufferView' in a: out=s.raw(a['bufferView'],a.get('byteOffset',0),a['componentType'],a['count'],n,a.get('normalized',False))
    if 'sparse' in a:
      sp=a['sparse'];ix=s.raw(sp['indices']['bufferView'],sp['indices'].get('byteOffset',0),sp['indices']['componentType'],sp['count'],1).astype(int)[:,0]
      vv=s.raw(sp['values']['bufferView'],sp['values'].get('byteOffset',0),a['componentType'],sp['count'],n,a.get('normalized',False))
      out=out.copy();out[ix]=vv
    return out
  def local(s,i):
    n=s.j['nodes'][i]
    if 'matrix' in n: return np.array(n['matrix']).reshape(4,4).T
    t=n.get('translation',[0,0,0]);q=n.get('rotation',[0,0,0,1]);sc=n.get('scale',[1,1,1])
    x,y,z,w=q;R=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
    M=np.eye(4);M[:3,:3]=R*np.array(sc);M[:3,3]=t;return M
  def world(s,i):
    M=s.local(i)
    while i in s.par: i=s.par[i];M=s.local(i)@M
    return M
  def mesh_world_positions(s,nodename,morph_defaults=True):
    ni=s.idx[nodename];n=s.j['nodes'][ni];m=s.j['meshes'][n['mesh']];P=[]
    for p in m['primitives']:
      X=s.acc(p['attributes']['POSITION'])
      if morph_defaults:
        for ti,t in enumerate(p.get('targets',[])):
          w=(m.get('weights') or [0]*99)[ti]
          if w and 'POSITION' in t: X=X+w*s.acc(t['POSITION'])
      if 'skin' in n:
        sk=s.j['skins'][n['skin']];I=s.acc(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
        K=s.world(sk['joints'][0])@I[0]
      else: K=s.world(ni)
      X=(K@np.c_[X,np.ones(len(X))].T).T[:,:3];P.append(X)
    return np.vstack(P)
