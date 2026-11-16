import json, struct, sys, math
def load(path):
    data=open(path,'rb').read()
    clen,ctype=struct.unpack('<II',data[12:20])
    j=json.loads(data[20:20+clen]); off=20+clen
    # chunk2
    blen,btype=struct.unpack('<II',data[off:off+8]); bin_data=data[off+8:off+8+blen]
    return j,bin_data
def read_acc(j,bin_data,idx):
    a=j['accessors'][idx]; bv=j['bufferViews'][a['bufferView']]
    base=bv.get('byteOffset',0)+a.get('byteOffset',0)
    fmt={5120:'b',5121:'B',5122:'h',5123:'H',5125:'I',5126:'f'}[a['componentType']]
    comp={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
    stride=bv.get('byteStride',comp*struct.calcsize(fmt))
    vals=[]
    for i in range(a['count']):
        o=base+i*stride
        vals.append(struct.unpack_from('<'+fmt*comp, bin_data, o))
    return vals
for path in sys.argv[1:]:
    j,bin_data=load(path)
    nodes=j.get('nodes',[])
    print('='*70); print(path, 'nodes',len(nodes),'skins',[len(s['joints']) for s in j.get('skins',[])],'images',len(j.get('images',[])),'materials',len(j.get('materials',[])),'meshes',len(j.get('meshes',[])))
    for anim in j.get('animations',[]):
        print('ANIM',anim.get('name'),'channels',len(anim['channels']))
        for c in anim['channels']:
            s=anim['samplers'][c['sampler']]
            times=read_acc(j,bin_data,s['input']); outs=read_acc(j,bin_data,s['output'])
            t=c['target']; name=nodes[t['node']].get('name') if t.get('node') is not None else None
            if t['path']=='rotation':
                q0=outs[0]
                maxang=0
                for q in outs:
                    dot=abs(sum(a*b for a,b in zip(q0,q))); dot=min(1,dot); ang=2*math.degrees(math.acos(dot))
                    maxang=max(maxang,ang)
                print(f"  {name} rotation max_dev_from_first={maxang:.2f}deg keys={len(outs)} t={times[0][0]:.3f}..{times[-1][0]:.3f}")
            elif t['path']=='translation':
                xs=[o[0] for o in outs]; ys=[o[1] for o in outs]; zs=[o[2] for o in outs]
                print(f"  {name} translation range x{max(xs)-min(xs):.4f} y{max(ys)-min(ys):.4f} z{max(zs)-min(zs):.4f} keys={len(outs)}")
            else:
                # scale or weights
                flat=[v for o in outs for v in o]
                print(f"  {name} {t['path']} range {min(flat):.4f}..{max(flat):.4f} keys={len(outs)}")
