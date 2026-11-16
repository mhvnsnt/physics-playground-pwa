import json, struct, sys, os
def parse(path):
    data=open(path,'rb').read()
    magic,ver,length=struct.unpack('<III',data[:12])
    assert magic==0x46546C67, magic
    clen,ctype=struct.unpack('<II',data[12:20])
    j=json.loads(data[20:20+clen])
    out={'file':path,'bytes':len(data),'scenes':len(j.get('scenes',[])),'nodes':len(j.get('nodes',[])),
    'meshes':[],'skins':[],'animations':[],'images':len(j.get('images',[])),'materials':len(j.get('materials',[])),'textures':len(j.get('textures',[])),
    'accessors':len(j.get('accessors',[]))}
    for m in j.get('meshes',[]):
        prims=[]
        for p in m.get('primitives',[]):
            prims.append({'attrs':list(p.get('attributes',{}).keys()),'material':p.get('material'),'targets':len(p.get('targets',[]))})
        out['meshes'].append({'name':m.get('name'),'primitives':prims})
    for s in j.get('skins',[]):
        out['skins'].append({'joints':len(s.get('joints',[])),'skeleton':s.get('skeleton')})
    # accessor helper for animation input ranges
    acc=j.get('accessors',[])
    bufviews=j.get('bufferViews',[])
    # need buffer data for min/max already in accessor
    for a in j.get('animations',[]):
        chans=[]
        for c in a.get('channels',[]):
            s=a['samplers'][c['sampler']]
            inp=acc[s['input']] if s['input']<len(acc) else {}
            outp=acc[s['output']] if s['output']<len(acc) else {}
            chans.append({'target_node':c['target'].get('node'),'path':c['target'].get('path'),'interp':s.get('interpolation'),
                          'in_count':inp.get('count'),'in_min':inp.get('min'),'in_max':inp.get('max'),'out_count':outp.get('count'),'out_type':outp.get('type')})
        out['animations'].append({'name':a.get('name'),'channels':len(chans),'samplers':len(a.get('samplers',[])),'detail':chans})
    # node names for targets
    nodes=j.get('nodes',[])
    for a in out['animations']:
        for c in a['detail']:
            n=c['target_node']
            c['target_name']=nodes[n].get('name') if n is not None and n<len(nodes) else None
    print(json.dumps(out,indent=1))
    return out
for p in sys.argv[1:]:
    print('='*80); parse(p)
